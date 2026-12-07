"""Conserve un fichier audio ou vidéo issu d'un lien HTTPS direct autorisé."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FORMATS = "ogg,wav,flac,mp3,aac,mov,mp4,m4a,matroska,webm,mpeg,mpegts,avi"
EXTENSION = re.compile(r"[A-Za-z0-9]{1,8}")


class SansRedirection(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def url_https(url):
    try:
        morceaux = urlsplit(url)
        port = morceaux.port
    except ValueError:
        raise argparse.ArgumentTypeError("URL HTTPS absolue requise") from None
    if (morceaux.scheme != "https" or not morceaux.hostname or morceaux.username is not None
            or port not in (443, None) or morceaux.fragment or morceaux.query
            or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)):
        raise argparse.ArgumentTypeError("URL HTTPS directe, sans identifiants, paramètres ou fragment requise")
    return url


def analyser(fichier):
    with fichier.open("rb") as source:
        resultat = subprocess.run(
            ["ffprobe", "-v", "error", "-protocol_whitelist", "pipe", "-format_whitelist", FORMATS,
             "-show_format", "-show_streams", "-of", "json", "-i", "pipe:0"],
            stdin=source, capture_output=True, check=True, timeout=30,
        )
    infos = json.loads(resultat.stdout)
    if not any(flux.get("codec_type") in {"audio", "video"} for flux in infos.get("streams", [])):
        raise ValueError("Aucune piste audio ou vidéo reconnue")
    infos.get("format", {}).pop("filename", None)
    return infos


def telecharger(url, fichier, limite, connexion):
    requete = Request(url, headers={"Accept-Encoding": "identity", "User-Agent": "VCFJ-Skills/1.0"})
    digest = hashlib.sha256()
    taille = 0
    with connexion.open(requete, timeout=30) as reponse, fichier.open("wb") as sortie:
        if reponse.status != 200 or reponse.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Réponse HTTP non intégrale ou encodage de transport inattendu")
        type_mime = reponse.headers.get_content_type()
        if not type_mime.startswith(("audio/", "video/")) and type_mime not in {
            "application/octet-stream", "application/ogg", "application/mp4",
        }:
            raise ValueError("Type MIME non reconnu comme média")
        longueur = reponse.headers.get("Content-Length")
        if longueur is not None:
            longueur = int(longueur)
            if not 0 < longueur <= limite:
                raise ValueError("Taille déclarée hors limite")
        while bloc := reponse.read(65536):
            taille += len(bloc)
            if taille > limite:
                raise ValueError("Taille téléchargée hors limite")
            sortie.write(bloc)
            digest.update(bloc)
        if not taille or (longueur is not None and longueur != taille):
            raise ValueError("Fichier vide ou téléchargement incomplet")
        return {
            "octets": taille, "sha256": digest.hexdigest(), "type_mime": type_mime,
            "etag": reponse.headers.get("ETag"), "last_modified": reponse.headers.get("Last-Modified"),
        }


def collecter(media, publication, autorisation, destination, limite, connexion=None):
    if not autorisation.strip():
        raise ValueError("Indiquer la preuve d'autorisation")
    if destination.exists():
        raise FileExistsError("Le dossier de destination existe déjà")
    extension = Path(urlsplit(media).path).suffix[1:].lower()
    nom = "original." + (extension if EXTENSION.fullmatch(extension) else "bin")
    connexion = connexion or build_opener(SansRedirection())
    with TemporaryDirectory(prefix="vcfj-media-", dir=destination.parent) as temp:
        dossier = Path(temp)
        brut = dossier / nom
        http = telecharger(media, brut, limite, connexion)
        collecte = datetime.now(timezone.utc).isoformat()
        metadonnees = analyser(brut)
        version = subprocess.run(["ffprobe", "-version"], capture_output=True,
                                 check=True, text=True, timeout=5).stdout.splitlines()[0]
        manifeste = {
            "schema": 1, "publication": publication, "url_fichier": media,
            "autorisation": autorisation, "collecte_utc": collecte, "fichier": nom,
            "role": "original_collecte", "outil": version, **http, "metadonnees": metadonnees,
        }
        fiche = dossier / "manifeste.json"
        fiche.write_text(json.dumps(manifeste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        destination.mkdir(mode=0o700)
        try:
            brut.replace(destination / nom)
            fiche.replace(destination / fiche.name)
        except OSError:
            shutil.rmtree(destination)
            raise
    return manifeste


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media", type=url_https, required=True)
    parser.add_argument("--publication", type=url_https, required=True)
    parser.add_argument("--autorisation", required=True, help="Référence et périmètre de l'autorisation vérifiée")
    parser.add_argument("--destination", type=Path, required=True, help="Nouveau dossier dans un répertoire existant")
    parser.add_argument("--max-mio", type=int, default=128)
    args = parser.parse_args()
    if args.max_mio < 1:
        parser.error("--max-mio doit être positif")
    try:
        collecter(args.media, args.publication, args.autorisation,
                  args.destination, args.max_mio * 1024**2)
    except HTTPError as erreur:
        parser.exit(1, f"Collecte arrêtée (HTTP {erreur.code}). Vérifier le lien direct et les modalités d'accès.\n")
    except (URLError, OSError, ValueError, subprocess.SubprocessError) as erreur:
        parser.exit(1, f"Collecte arrêtée ({type(erreur).__name__}). Vérifier le média, sa taille et FFprobe.\n")
    print(args.destination / "manifeste.json")


if __name__ == "__main__":
    main()
