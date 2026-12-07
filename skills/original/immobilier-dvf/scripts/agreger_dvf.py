"""Calcule des agrégats communaux ou dans un rayon sur des ventes DVF géolocalisées à une ligne."""
import argparse
from collections import Counter
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import gzip
import json
from math import asin, cos, isfinite, radians, sin, sqrt
from pathlib import Path
import re
from statistics import median, quantiles

COLONNES = {"id_mutation", "date_mutation", "code_commune", "nature_mutation",
            "type_local", "valeur_fonciere", "surface_reelle_bati", "nombre_lots"}


def lignes(chemin, colonnes=COLONNES):
    ouvrir = gzip.open if chemin.suffix == ".gz" else open
    with ouvrir(chemin, "rt", encoding="utf-8-sig", newline="") as fichier:
        lecteur = csv.DictReader(fichier, strict=True)
        noms = lecteur.fieldnames or []
        if not colonnes <= set(noms) or len(noms) != len(set(noms)):
            raise ValueError("En-tête DVF géolocalisé absent, incomplet ou dupliqué")
        for ligne in lecteur:
            if None in ligne or any(ligne[c] is None for c in colonnes):
                raise ValueError(f"Ligne CSV irrégulière : {lecteur.line_num}")
            yield ligne


def nombre_positif(texte):
    try:
        valeur = Decimal(texte)
    except InvalidOperation:
        return None
    return valeur if valeur.is_finite() and valeur > 0 else None


def euros(valeur):
    return str(valeur.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def coordonnees_valides(latitude, longitude):
    return -90 <= latitude <= 90 and -180 <= longitude <= 180


def distance_metres(origine, cible):
    lat1, lon1 = map(radians, origine)
    lat2, lon2 = map(radians, cible)
    a = sin((lat2 - lat1) / 2)**2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2)**2
    return 2 * 6371008.8 * asin(sqrt(min(1, max(0, a))))


def point_dvf(ligne):
    try:
        latitude, longitude = float(ligne["latitude"]), float(ligne["longitude"])
    except (ValueError, TypeError):
        return None
    return (latitude, longitude) if coordonnees_valides(latitude, longitude) else None


def agreger(chemin, commune, debut, fin, local, *, centre=None, rayon_m=None):
    if (centre is None) != (rayon_m is None):
        raise ValueError("Indiquer ensemble le centre et le rayon")
    if centre is not None and (not coordonnees_valides(*centre) or not isfinite(rayon_m) or rayon_m <= 0):
        raise ValueError("Coordonnées ou rayon invalides")
    if commune is None and centre is None:
        raise ValueError("Indiquer une commune ou un rayon")
    colonnes = COLONNES | {"latitude", "longitude"} if centre is not None else COLONNES
    candidates = {}
    lignes_perimetre = lignes_sans_identifiant = 0
    for ligne in lignes(chemin, colonnes):
        if commune is not None and ligne["code_commune"] != commune:
            continue
        if not debut <= date.fromisoformat(ligne["date_mutation"]) <= fin:
            continue
        lignes_perimetre += 1
        identifiant = ligne["id_mutation"].strip()
        if identifiant:
            candidates.setdefault(identifiant, ligne)
        else:
            lignes_sans_identifiant += 1

    occurrences = Counter()
    # Compter aussi les lignes du même acte hors de la commune ou de la période.
    if candidates:
        for ligne in lignes(chemin):
            identifiant = ligne["id_mutation"].strip()
            if identifiant in candidates:
                occurrences[identifiant] += 1

    exclusions = Counter(dict.fromkeys(("plusieurs_lignes", "nature_ou_type", "lots", "prix_ou_surface"), 0))
    if centre is not None:
        exclusions.update({"coordonnees_absentes_ou_invalides": 0, "hors_rayon": 0})
    valeurs = []
    prix_m2 = []
    for identifiant, ligne in candidates.items():
        if occurrences[identifiant] != 1:
            exclusions["plusieurs_lignes"] += 1
            continue
        if ligne["nature_mutation"] != "Vente" or ligne["type_local"] != local:
            exclusions["nature_ou_type"] += 1
            continue
        if ligne["nombre_lots"] not in {"0", "1"}:
            exclusions["lots"] += 1
            continue
        valeur = nombre_positif(ligne["valeur_fonciere"])
        surface = nombre_positif(ligne["surface_reelle_bati"])
        if valeur is None or surface is None:
            exclusions["prix_ou_surface"] += 1
            continue
        if centre is not None:
            point = point_dvf(ligne)
            if point is None:
                exclusions["coordonnees_absentes_ou_invalides"] += 1
                continue
            if distance_metres(centre, point) > rayon_m:
                exclusions["hors_rayon"] += 1
                continue
        valeurs.append(valeur)
        prix_m2.append(valeur / surface)

    quartiles = quantiles(prix_m2, n=4, method="inclusive") if len(prix_m2) >= 2 else None
    resultat = {
        "commune": commune, "debut_inclus": debut.isoformat(), "fin_incluse": fin.isoformat(),
        "type_local": local,
        "lignes_sans_identifiant": lignes_sans_identifiant, "mutations_identifiees": len(candidates),
        "exclusions": dict(exclusions), "mutations_retenues": len(valeurs),
        "prix_median_eur": euros(median(valeurs)) if valeurs else None,
        "prix_m2_median_eur": euros(median(prix_m2)) if prix_m2 else None,
        "prix_m2_q1_eur": euros(quartiles[0]) if quartiles else None,
        "prix_m2_q3_eur": euros(quartiles[2]) if quartiles else None,
    }
    if commune is not None:
        resultat["lignes_commune"] = lignes_perimetre
    else:
        resultat["lignes_source_periode"] = lignes_perimetre
    if centre is not None:
        resultat["rayon"] = {"latitude": centre[0], "longitude": centre[1], "metres": rayon_m}
    return resultat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", type=Path)
    parser.add_argument("--commune", help="Code INSEE sur cinq caractères")
    parser.add_argument("--centre", nargs=2, type=float, metavar=("LAT", "LON"),
                        help="Latitude puis longitude du centre en degrés WGS84")
    parser.add_argument("--rayon-m", type=float, help="Rayon maximal en mètres")
    parser.add_argument("--debut", required=True, type=date.fromisoformat)
    parser.add_argument("--fin", required=True, type=date.fromisoformat)
    parser.add_argument("--type", choices=("Maison", "Appartement"), required=True)
    args = parser.parse_args()
    if args.fin < args.debut or (args.commune is not None and
                                not re.fullmatch(r"(?:[0-9]{2}|2[AB])[0-9]{3}", args.commune)):
        parser.error("Code commune ou période invalide")
    try:
        resultat = agreger(args.fichier, args.commune, args.debut, args.fin, args.type,
                            centre=args.centre, rayon_m=args.rayon_m)
    except (OSError, EOFError, ValueError, csv.Error, InvalidOperation) as erreur:
        parser.exit(1, f"Analyse interrompue : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
