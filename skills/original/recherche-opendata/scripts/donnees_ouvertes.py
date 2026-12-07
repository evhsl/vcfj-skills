"""Recherche le catalogue data.gouv.fr ou contrôle un CSV conservé localement."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import new as hachage
import io
import json
from pathlib import Path
import re
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CATALOGUE = "https://www.data.gouv.fr/api/1/datasets/"


def lire_catalogue(url):
    requete = Request(url, headers={"Accept": "application/json", "User-Agent": "VCFJ-Skills/1.0"})
    with urlopen(requete, timeout=30) as reponse:
        return json.load(reponse)


def chercher(termes, page, taille):
    url = CATALOGUE + "?" + urlencode({"q": termes, "page": page, "page_size": taille})
    resultat = lire_catalogue(url)
    jeux = []
    for jeu in resultat["data"]:
        organisation = jeu.get("organization") or {}
        jeux.append({
            "id": jeu["id"], "titre": jeu["title"], "fiche": jeu.get("page"),
            "organisation": organisation.get("name"), "licence": jeu.get("license"),
            "couverture_temporelle_declaree": jeu.get("temporal_coverage"),
            "ressources": [
                {"id": r["id"], "titre": r["title"], "url": r.get("url"),
                 "format_declare": r.get("format")}
                for r in jeu.get("resources", [])
            ],
        })
    return {"requete": url, "page": page, "suivante": bool(resultat.get("next_page")),
            "total_declare": resultat.get("total"), "consultation_utc": datetime.now(timezone.utc).isoformat(),
            "jeux": jeux}


def empreintes(fichier, algorithmes):
    calculs = {nom: hachage(nom) for nom in algorithmes}
    taille = 0
    while bloc := fichier.read(1024 * 1024):
        for calcul in calculs.values():
            calcul.update(bloc)
        taille += len(bloc)
    return {nom: calcul.hexdigest() for nom, calcul in calculs.items()}, taille


def tracer(fichier, jeu_id, ressource_id):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,199}", jeu_id):
        raise ValueError("Identifiant ou slug de jeu invalide")
    if not re.fullmatch(r"[a-f0-9-]{36}", ressource_id):
        raise ValueError("Identifiant de ressource invalide")
    api = CATALOGUE + jeu_id + "/"
    jeu = lire_catalogue(api)
    ressource = next((r for r in jeu.get("resources", []) if r.get("id") == ressource_id), None)
    if ressource is None:
        raise ValueError("Ressource absente de la fiche du jeu")
    declaree = ressource.get("checksum") or {}
    algo, valeur = declaree.get("type"), declaree.get("value")
    longueur = {"sha1": 40, "sha256": 64, "sha512": 128}.get(algo) if isinstance(algo, str) else None
    comparable = longueur is not None and isinstance(valeur, str) and bool(
        re.fullmatch(rf"[a-fA-F0-9]{{{longueur}}}", valeur)
    )
    with fichier.open("rb") as brut:
        hashes, taille = empreintes(brut, {"sha256", algo} if comparable else {"sha256"})
    statut = "non-verifiable"
    if comparable:
        statut = "conforme" if hashes[algo] == valeur.lower() else "different"
    return {
        "consultation_utc": datetime.now(timezone.utc).isoformat(),
        "fiche_api": api, "jeu_id": jeu["id"], "titre": jeu["title"], "fiche": jeu.get("page"),
        "organisation": (jeu.get("organization") or {}).get("name"), "licence_declaree": jeu.get("license"),
        "ressource_id": ressource_id, "titre_ressource": ressource.get("title"),
        "url_ressource_declaree": ressource.get("url"),
        "derniere_modification_declaree": ressource.get("last_modified"),
        "fichier_local": fichier.name, "octets": taille, "sha256": hashes["sha256"],
        "empreinte_catalogue": {"algorithme": algo, "valeur": valeur, "statut": statut},
    }


def profiler(fichier, separateur, encodage, colonnes_cle):
    with fichier.open("rb") as brut:
        hashes, taille = empreintes(brut, {"sha256"})
        brut.seek(0)
        texte = io.TextIOWrapper(brut, encoding=encodage, newline="")
        lignes = csv.reader(texte, delimiter=separateur, strict=True)
        colonnes = next(lignes, [])
        if not colonnes or any(not nom.strip() for nom in colonnes) or len(set(colonnes)) != len(colonnes):
            raise ValueError("En-tête absent, vide ou dupliqué")
        if len(set(colonnes_cle)) != len(colonnes_cle) or set(colonnes_cle) - set(colonnes):
            raise ValueError("Colonnes de clé invalides ou absentes de l’en-tête")
        indices = [colonnes.index(nom) for nom in colonnes_cle]
        manquantes = Counter(dict.fromkeys(colonnes, 0))
        cles = Counter()
        valides = irregulieres = cles_incompletes = 0
        for ligne in lignes:
            if len(ligne) != len(colonnes):
                irregulieres += 1
                continue
            valides += 1
            manquantes.update(nom for nom, valeur in zip(colonnes, ligne) if not valeur.strip())
            if indices:
                cle = tuple(ligne[i] for i in indices)
                if any(not valeur.strip() for valeur in cle):
                    cles_incompletes += 1
                else:
                    cles[cle] += 1
    return {
        "fichier": fichier.name, "sha256": hashes["sha256"], "octets": taille,
        "separateur": separateur, "encodage": encodage, "colonnes": colonnes,
        "lignes_regulieres": valides, "lignes_irregulieres": irregulieres,
        "cellules_vides": dict(manquantes), "colonnes_cle": colonnes_cle,
        "cles_incompletes": cles_incompletes if indices else None,
        "cles_distinctes_repetees": sum(n > 1 for n in cles.values()) if indices else None,
        "lignes_en_exces_sur_cle": sum(n - 1 for n in cles.values()) if indices else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commandes = parser.add_subparsers(dest="commande", required=True)
    recherche = commandes.add_parser("chercher")
    recherche.add_argument("termes")
    recherche.add_argument("--page", type=int, default=1)
    recherche.add_argument("--taille", type=int, default=5)
    profil = commandes.add_parser("profiler")
    profil.add_argument("csv", type=Path)
    profil.add_argument("--separateur", choices=(",", ";", "\t", "|"), default=",")
    profil.add_argument("--encodage", default="utf-8-sig")
    profil.add_argument("--cle", nargs="+", default=[])
    trace = commandes.add_parser("tracer")
    trace.add_argument("fichier", type=Path)
    trace.add_argument("--jeu", required=True, help="Identifiant ou slug data.gouv.fr")
    trace.add_argument("--ressource", required=True, help="Identifiant de la ressource déclarée")
    args = parser.parse_args()
    try:
        if args.commande == "chercher":
            if args.page < 1 or not 1 <= args.taille <= 20 or not args.termes.strip():
                parser.error("Indiquer des termes, une page positive et une taille de 1 à 20")
            resultat = chercher(args.termes, args.page, args.taille)
        elif args.commande == "tracer":
            resultat = tracer(args.fichier, args.jeu, args.ressource)
        else:
            resultat = profiler(args.csv, args.separateur, args.encodage, args.cle)
    except (OSError, ValueError, LookupError, csv.Error, URLError) as erreur:
        parser.exit(1, f"Contrôle interrompu : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    if args.commande == "tracer" and resultat["empreinte_catalogue"]["statut"] == "different":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
