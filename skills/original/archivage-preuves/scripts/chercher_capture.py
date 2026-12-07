"""Recherche une capture existante de l'URL publique explicitement fournie."""
import argparse
from datetime import date, datetime, timezone
import json
import re
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit, urlunsplit
from urllib.request import Request, build_opener

from file_archives import SansRedirection, url_publique_candidate, verifier_url_distante

API = "https://archive.org/wayback/available"


def lire_disponibilite(contenu):
    donnees = json.loads(contenu)
    if not isinstance(donnees, dict) or not isinstance(donnees.get("archived_snapshots"), dict):
        raise ValueError("Format de réponse Wayback inattendu")
    captures = donnees["archived_snapshots"]
    if not captures:
        return {"etat": "aucune-capture-signalee"}
    capture = captures.get("closest")
    if not isinstance(capture, dict) or capture.get("available") is not True:
        raise ValueError("Capture Wayback non exploitable")
    horodatage = capture.get("timestamp")
    lien = capture.get("url")
    if not isinstance(horodatage, str) or not re.fullmatch(r"[0-9]{14}", horodatage):
        raise ValueError("Horodatage Wayback invalide")
    if not isinstance(lien, str) or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in lien):
        raise ValueError("Lien de capture Wayback invalide")
    morceaux = urlsplit(lien)
    if (morceaux.scheme not in {"http", "https"} or morceaux.netloc != "web.archive.org"
            or not morceaux.path.startswith(f"/web/{horodatage}/")):
        raise ValueError("Lien de capture Wayback inattendu")
    capture_utc = datetime.strptime(horodatage, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    return {
        "etat": "capture-a-controler",
        "capture_utc": capture_utc.isoformat(),
        "url_archive": urlunsplit(morceaux._replace(scheme="https")),
        "statut_source": capture.get("status"),
    }


def chercher(url, date_reference=None, connexion=None):
    url = url_publique_candidate(url)
    verifier_url_distante(url)
    if urlsplit(url).query:
        raise ValueError("Fournir une URL publique sans paramètres")
    params = {"url": url}
    if date_reference is not None:
        params["timestamp"] = date_reference.isoformat().replace("-", "") + "000000"
    requete = Request(API + "?" + urlencode(params),
                      headers={"Accept": "application/json", "User-Agent": "VCFJ-Skills/1.0"})
    connexion = connexion or build_opener(SansRedirection())
    with connexion.open(requete, timeout=30) as reponse:
        contenu = reponse.read(65537)
    if len(contenu) > 65536:
        raise ValueError("Réponse Wayback trop volumineuse")
    return {"url": url, "date_reference_utc": date_reference.isoformat() if date_reference else None,
            "consultation_utc": datetime.now(timezone.utc).isoformat(),
            **lire_disponibilite(contenu)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url-publique-autorisee", required=True,
                        help="URL publique dont la transmission à Internet Archive est autorisée")
    parser.add_argument("--date", type=date.fromisoformat, help="Date de référence à minuit UTC")
    args = parser.parse_args()
    try:
        resultat = chercher(args.url_publique_autorisee, args.date)
    except (OSError, URLError, ValueError) as erreur:
        parser.exit(1, f"Recherche Wayback interrompue : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
