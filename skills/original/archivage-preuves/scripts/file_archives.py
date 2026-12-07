"""Construit une file de reprises à partir d'URL publiques préapprouvées."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import sys
from urllib.parse import urldefrag, urlsplit

TERMINAUX = {"capture-verifiee", "refusee", "copie-locale"}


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


def file_active(entree, journal, maintenant):
    etats = {}
    if journal.exists():
        for ligne in lignes(journal, ("url", "etat", "reessayer_apres_utc")):
            url = url_publique_candidate(ligne["url"])
            etat = ligne["etat"]
            if etat not in TERMINAUX | {"a-verifier", "a-reessayer"}:
                raise ValueError(f"État inconnu : {etat}")
            reprise = None
            if etat == "a-reessayer":
                reprise = datetime.fromisoformat(ligne["reessayer_apres_utc"].replace("Z", "+00:00"))
                if reprise.utcoffset() is None:
                    raise ValueError("Horodatage de reprise sans fuseau")
            etats[url] = etat, reprise

    file = []
    examinees = set()
    for ligne in lignes(entree, ("url", "autorisation")):
        if ligne["autorisation"] != "publique-autorisee":
            continue
        url = url_publique_candidate(ligne["url"])
        if url in examinees:
            continue
        examinees.add(url)
        etat, reprise = etats.get(url, ("nouvelle", None))
        if etat not in TERMINAUX and (reprise is None or reprise <= maintenant):
            action = "verifier-soumission" if etat == "a-verifier" else "soumettre"
            file.append((url, action))
    return file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entree", type=Path)
    parser.add_argument("journal", type=Path)
    args = parser.parse_args()
    try:
        file = file_active(args.entree, args.journal, datetime.now(timezone.utc))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    sortie = csv.writer(sys.stdout)
    sortie.writerow(("url", "action"))
    sortie.writerows(file)


if __name__ == "__main__":
    main()
