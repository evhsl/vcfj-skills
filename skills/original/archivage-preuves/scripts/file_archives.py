"""Prépare un lot d’archives et soumet les URL autorisées à Wayback sur demande."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import fcntl
from hashlib import sha256
import ipaddress
import json
import os
import re
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urldefrag, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

TERMINAUX = {"capture-verifiee", "refusee", "copie-locale", "capture-a-controler", "echec-prestataire"}
ETATS = TERMINAUX | {"a-verifier", "a-reessayer", "soumise"}
COLONNES = ("url", "etat", "reessayer_apres_utc", "tentative_utc", "prestataire",
            "http", "url_archive", "capture_utc", "preuve", "sha256", "limite", "job_id")
BASE = "https://web.archive.org"
JOB = re.compile(r"[A-Za-z0-9_-]{1,128}")



def lignes(chemin, colonnes):
    with chemin.open(encoding="utf-8-sig", newline="") as fichier:
        lecteur = csv.DictReader(fichier)
        if not set(colonnes) <= set(lecteur.fieldnames or ()):
            raise ValueError(f"{chemin}: colonnes requises {', '.join(colonnes)}")
        for ligne in lecteur:
            if None in ligne or any(ligne[c] is None for c in colonnes):
                raise ValueError(f"{chemin}: ligne CSV invalide {lecteur.line_num}")
            yield ligne


def url_publique_candidate(texte):
    url = texte.strip()
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError("Espacement ou caractère de contrôle dans une URL")
    url = urldefrag(url).url
    morceaux = urlsplit(url)
    if morceaux.scheme not in {"http", "https"} or not morceaux.hostname or morceaux.username is not None:
        raise ValueError("URL HTTP(S) absolue sans identifiants requise")
    return url


def lire_etats(journal):
    etats = {}
    if journal.exists():
        for ligne in lignes(journal, ("url", "etat", "reessayer_apres_utc")):
            url = url_publique_candidate(ligne["url"])
            etat = ligne["etat"]
            if etat not in ETATS:
                raise ValueError(f"État inconnu : {etat}")
            reprise = None
            if etat == "a-reessayer" or ligne["reessayer_apres_utc"]:
                reprise = datetime.fromisoformat(ligne["reessayer_apres_utc"].replace("Z", "+00:00"))
                if reprise.utcoffset() is None:
                    raise ValueError("Horodatage de reprise sans fuseau")
            etats[url] = etat, reprise, ligne.get("job_id", "")
    return etats

def url_approuvees(entree):
    examinees = set()
    for ligne in lignes(entree, ("url", "autorisation")):
        if ligne["autorisation"] != "publique-autorisee":
            continue
        url = url_publique_candidate(ligne["url"])
        if url in examinees:
            continue
        examinees.add(url)
        yield url


def file_active(entree, journal, maintenant):
    etats = lire_etats(journal)
    actions = {"a-verifier": "verifier-soumission", "soumise": "suivre-soumission"}
    return [
        (url, actions.get(etat, "soumettre"))
        for url in url_approuvees(entree)
        for etat, reprise, _ in [etats.get(url, ("nouvelle", None, ""))]
        if etat not in TERMINAUX and (reprise is None or reprise <= maintenant)
    ]


def verifier_url_distante(url):
    hote = urlsplit(url).hostname.rstrip(".").lower()
    try:
        ip = ipaddress.ip_address(hote)
    except ValueError:
        if "." not in hote or hote.endswith((".localhost", ".local", ".internal")):
            raise ValueError("Nom d'hôte public requis") from None
    else:
        if not ip.is_global:
            raise ValueError("Adresse IP publique requise")


class SansRedirection(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Wayback:
    def __init__(self, access, secret, opener=None):
        if not all(re.fullmatch(r"[A-Za-z0-9]+", key) for key in (access, secret)):
            raise ValueError("Renseigner VCFJ_IA_ACCESS_KEY et VCFJ_IA_SECRET_KEY")
        self.headers = {"Accept": "application/json", "Authorization": f"LOW {access}:{secret}",
                        "User-Agent": "VCFJ-Skills/1.0 (Wayback archival client)"}
        self.opener = opener or build_opener(SansRedirection())

    def requete(self, chemin, donnees=None):
        data = urlencode(donnees).encode("ascii") if donnees is not None else None
        req = Request(BASE + chemin, data=data, headers=self.headers)
        with self.opener.open(req, timeout=30) as reponse:
            contenu = reponse.read(65537)
        if len(contenu) > 65536:
            raise ValueError("Réponse SPN2 trop volumineuse")
        resultat = json.loads(contenu)
        if not isinstance(resultat, dict):
            raise ValueError("Réponse SPN2 inattendue")
        return resultat

    def soumettre(self, url):
        resultat = self.requete("/save", {"url": url})
        job = resultat.get("job_id")
        if not isinstance(job, str) or not JOB.fullmatch(job):
            raise ValueError("Réponse SPN2 sans identifiant de tâche valide")
        return job

    def statut(self, job):
        if not JOB.fullmatch(job):
            raise ValueError("Identifiant de tâche invalide")
        return self.requete("/save/status/" + job)


def attendre_apres(entete, maintenant, minimum):
    if entete:
        try:
            cible = (maintenant + timedelta(seconds=int(entete)) if entete.isascii() and entete.isdecimal()
                     else parsedate_to_datetime(entete))
            if cible.tzinfo is not None:
                return max(maintenant + minimum, cible)
        except (ValueError, TypeError, OverflowError):
            pass
    return maintenant + minimum


def journaliser(fichier, url, etat, maintenant, *, prestataire="wayback-spn2", **champs):
    writer = csv.DictWriter(fichier, fieldnames=COLONNES)
    fichier.seek(0, os.SEEK_END)
    if not fichier.tell():
        writer.writeheader()
    writer.writerow(dict(url=url, etat=etat, tentative_utc=maintenant.isoformat(),
                         prestataire=prestataire, **champs))
    fichier.flush()
    os.fsync(fichier.fileno())


def ouvrir_etats(fichier, journal):
    fcntl.flock(fichier, fcntl.LOCK_EX | fcntl.LOCK_NB)
    fichier.seek(0)
    entete = next(csv.reader(fichier), None)
    if entete is not None and tuple(entete) != COLONNES:
        raise ValueError("Journal incompatible : utiliser l’en-tête du modèle Wayback")
    return lire_etats(journal) if entete is not None else {}


def empreinte_copie(copie):
    with copie.open("rb") as source:
        avant = os.fstat(source.fileno())
        digest = sha256()
        while bloc := source.read(1024 * 1024):
            digest.update(bloc)
        apres = os.fstat(source.fileno())
    if (avant.st_size, avant.st_mtime_ns) != (apres.st_size, apres.st_mtime_ns):
        raise ValueError("Copie modifiée pendant le calcul")
    return digest.hexdigest()


def enregistrer_copie(entree, journal, url, copie, capture, maintenant):
    url = url_publique_candidate(url)
    if not any(url_publique_candidate(ligne["url"]) == url
               for ligne in lignes(entree, ("url", "autorisation"))):
        raise ValueError("URL absente du lot")
    if capture.utcoffset() is None or capture > maintenant:
        raise ValueError("Date de capture passée ou présente avec fuseau explicite requise")
    copie = copie.resolve(strict=True)
    journal_resolu = journal.resolve()
    chemin_relatif = copie.relative_to(journal_resolu.parent)
    if not copie.is_file() or copie in {entree.resolve(), journal_resolu}:
        raise ValueError("La copie doit être un fichier distinct dans le dossier du journal")
    empreinte = empreinte_copie(copie)
    if not copie.stat().st_size:
        raise ValueError("Copie vide")
    with journal.open("a+", encoding="utf-8", newline="") as fichier:
        etats = ouvrir_etats(fichier, journal)
        etat = etats.get(url, ("nouvelle", None, ""))[0]
        if etat not in {"nouvelle", "a-reessayer", "refusee", "echec-prestataire"}:
            raise ValueError("État existant à résoudre avant d’enregistrer une copie locale")
        journaliser(fichier, url, "copie-locale", maintenant, prestataire="local",
                     preuve="./" + chemin_relatif.as_posix(), sha256=empreinte,
                     capture_utc=capture.astimezone(timezone.utc).isoformat(),
                     limite="Horodatage fourni par le collecteur")
    return empreinte


def verifier_copies(journal):
    dossier = journal.resolve().parent
    controle = []
    with journal.open(encoding="utf-8", newline="") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_SH | fcntl.LOCK_NB)
        for ligne in lignes(journal, ("url", "etat", "preuve", "sha256")):
            if ligne["etat"] != "copie-locale":
                continue
            preuve = ligne["preuve"]
            attendue = ligne["sha256"]
            resultat = {"url": ligne["url"], "preuve": preuve, "sha256_attendu": attendue}
            chemin = Path(preuve)
            if (not preuve or chemin.is_absolute() or ".." in chemin.parts
                    or not re.fullmatch(r"[a-f0-9]{64}", attendue)):
                resultat["etat"] = "entree-invalide"
            else:
                try:
                    copie = (dossier / chemin).resolve(strict=True)
                    if not copie.is_relative_to(dossier) or not copie.is_file() or copie == journal.resolve():
                        raise ValueError("Chemin de preuve invalide")
                    obtenue = empreinte_copie(copie)
                    resultat["sha256_obtenu"] = obtenue
                    resultat["etat"] = "intacte" if obtenue == attendue else "empreinte-differente"
                except FileNotFoundError:
                    resultat["etat"] = "fichier-manquant"
                except (OSError, ValueError, RuntimeError):
                    resultat["etat"] = "fichier-inverifiable"
            controle.append(resultat)
    return controle


def executer_wayback(entree, journal, client, intervalle, maintenant):
    urls = list(url_approuvees(entree))
    for url in urls:
        verifier_url_distante(url)
    if not urls:
        return "Aucune URL approuvée", False
    # Verrouille le journal pendant la sélection, la requête et l’écriture.
    with journal.open("a+", encoding="utf-8", newline="") as fichier:
        etats = ouvrir_etats(fichier, journal)
        if any(etat == "a-verifier" for etat, _, _ in etats.values()):
            return "Lot suspendu : vérifier la soumission incertaine dans le journal", False
        if any(reprise and reprise > maintenant for _, reprise, _ in etats.values()):
            return "Lot suspendu jusqu’au prochain créneau du journal", False
        suivies = [(url, job) for url, (etat, _, job) in etats.items() if etat == "soumise"]
        if suivies:
            url, job = suivies[0]
            if url not in urls:
                return "Lot suspendu : l’URL soumise ne figure plus dans les entrées approuvées", False
        else:
            url = next((u for u in urls if etats.get(u, ("nouvelle", None, ""))[0] not in TERMINAUX), None)
            if url is None:
                return "Lot terminé : aucune URL à soumettre", False
            job = ""
        prochain = (maintenant + intervalle).isoformat()
        if not job:
            journaliser(fichier, url, "a-verifier", maintenant)
        try:
            if not job:
                job = client.soumettre(url)
                journaliser(fichier, url, "soumise", maintenant, job_id=job, reessayer_apres_utc=prochain)
                return "Soumission acceptée, contrôle du statut à la prochaine exécution", True
            resultat = client.statut(job)
        except HTTPError as erreur:
            reprise = attendre_apres(erreur.headers.get("Retry-After"), maintenant, intervalle)
            if erreur.code == 429 or job:
                etat = "soumise" if job else "a-reessayer"
            else:
                etat = "a-verifier"
            journaliser(fichier, url, etat, maintenant, job_id=job, http=erreur.code,
                         reessayer_apres_utc=reprise.isoformat())
            return f"Lot suspendu après HTTP {erreur.code}", False
        except (URLError, TimeoutError, ValueError):
            journaliser(fichier, url, "soumise" if job else "a-verifier", maintenant,
                         job_id=job, reessayer_apres_utc=prochain, limite="Réponse indisponible ou inattendue")
            return "Lot suspendu après réponse indisponible ou inattendue", False

        statut = resultat.get("status")
        if statut == "error":
            journaliser(fichier, url, "echec-prestataire", maintenant, job_id=job, reessayer_apres_utc=prochain)
            return "Échec déclaré par Wayback, à examiner dans le journal", True
        if statut == "success":
            horodatage = resultat.get("timestamp")
            cible = resultat.get("original_url")
            if isinstance(horodatage, str) and re.fullmatch(r"[0-9]{14}", horodatage) and cible == url:
                try:
                    capture = datetime.strptime(horodatage, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                except ValueError:
                    capture = None
                if capture:
                    lien = BASE + "/web/" + horodatage + "/" + quote(url, safe=":/?&=+;%@,[]!$'()*~-._")
                    journaliser(fichier, url, "capture-a-controler", maintenant, job_id=job,
                                 url_archive=lien, capture_utc=capture.isoformat(), reessayer_apres_utc=prochain)
                    return "Capture signalée par Wayback, vérifier le rendu avant de la citer", True
            journaliser(fichier, url, "a-verifier", maintenant, job_id=job,
                         limite="Horodatage ou URL d’origine à contrôler")
            return "Lot suspendu : réponse de capture à contrôler", False
        journaliser(fichier, url, "soumise", maintenant, job_id=job, reessayer_apres_utc=prochain)
        return "Capture en attente", True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entree", type=Path, nargs="?")
    parser.add_argument("journal", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--wayback", action="store_true", help="Effectuer une étape réseau sur le lot autorisé")
    mode.add_argument("--copie-locale", type=Path, help="Enregistrer une capture déjà conservée, hors ligne")
    mode.add_argument("--verifier-copies", action="store_true", help="Comparer les fichiers locaux à leurs empreintes")
    parser.add_argument("--url", help="URL de la capture locale, présente dans le CSV")
    parser.add_argument("--capture-utc", type=datetime.fromisoformat, help="Date de capture ISO 8601 avec fuseau")
    parser.add_argument("--intervalle", type=int, default=30, help="Secondes entre deux requêtes (minimum 30)")
    parser.add_argument("--etapes", type=int, default=1, help="Nombre maximum de requêtes Wayback (1 à 100)")
    args = parser.parse_args()
    if args.copie_locale is not None and (not args.url or args.capture_utc is None):
        parser.error("--copie-locale requiert --url et --capture-utc")
    if args.copie_locale is None and (args.url is not None or args.capture_utc is not None):
        parser.error("--url et --capture-utc s’emploient avec --copie-locale")
    if not 1 <= args.etapes <= 100:
        parser.error("--etapes doit être compris entre 1 et 100")
    if args.intervalle < 30:
        parser.error("--intervalle doit être d’au moins 30 secondes")
    if not args.verifier_copies and args.entree is None:
        parser.error("Le CSV d’entrée est requis pour la préparation ou la collecte")
    if args.entree is not None and args.entree.resolve() == args.journal.resolve():
        parser.error("Le CSV d’entrée et le journal doivent être distincts")
    try:
        if args.verifier_copies:
            controles = verifier_copies(args.journal)
            print(json.dumps({"copies": controles}, ensure_ascii=False, indent=2))
            if any(copie["etat"] != "intacte" for copie in controles):
                raise SystemExit(1)
            return
        maintenant = datetime.now(timezone.utc)
        if args.copie_locale is not None:
            print(enregistrer_copie(args.entree, args.journal, args.url, args.copie_locale,
                                     args.capture_utc, maintenant))
            return
        if args.wayback:
            client = Wayback(os.getenv("VCFJ_IA_ACCESS_KEY", ""), os.getenv("VCFJ_IA_SECRET_KEY", ""))
            for index in range(args.etapes):
                if index:
                    time.sleep(args.intervalle)
                message, continuer = executer_wayback(args.entree, args.journal, client,
                                                      timedelta(seconds=args.intervalle),
                                                      datetime.now(timezone.utc))
                print(message, flush=True)
                if not continuer:
                    break
            return
        file = file_active(args.entree, args.journal, maintenant)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    sortie = csv.writer(sys.stdout)
    sortie.writerow(("url", "action"))
    sortie.writerows(file)


if __name__ == "__main__":
    main()
