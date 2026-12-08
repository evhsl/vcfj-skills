"""Calcule la concentration à partir d'une table de plafonds réconciliés."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
from pathlib import Path
import re

COLONNES = {"acheteur_siret", "lot_valide", "plafond_eur", "titulaire_siren", "attribution", "source"}


def centimes(texte):
    if not re.fullmatch(r"[0-9]{1,14}(?:\.[0-9]{1,2})?", texte):
        raise ValueError("Plafond en euros positif ou nul, avec point décimal et deux décimales au plus")
    return int(Decimal(texte) * 100)


def euros(montant):
    return f"{montant // 100}.{montant % 100:02d}"


def part(numerateur, denominateur):
    return f"{Decimal(numerateur) * 100 / denominateur:.2f}" if denominateur else None


def lire_lots(chemin):
    lots = {}
    lignes = 0
    with chemin.open(encoding="utf-8-sig", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=";", strict=True)
        colonnes = lecteur.fieldnames or []
        if not COLONNES <= set(colonnes) or len(colonnes) != len(set(colonnes)):
            raise ValueError("En-tête CSV incomplet ou ambigu")
        suivi_annuel = "annee_notification" in colonnes
        for ligne in lecteur:
            numero = lecteur.line_num
            if None in ligne or any(ligne[c] is None for c in COLONNES):
                raise ValueError(f"Ligne CSV irrégulière : {numero}")
            acheteur, lot, siren, attribution = (
                ligne[c].strip() for c in ("acheteur_siret", "lot_valide", "titulaire_siren", "attribution")
            )
            if not re.fullmatch(r"[0-9]{14}", acheteur) or not lot or not ligne["source"].strip():
                raise ValueError(f"Acheteur, lot ou source manquant ou invalide : ligne {numero}")
            if (attribution == "unique" and not re.fullmatch(r"[0-9]{9}", siren)
                    or attribution in {"groupement", "inconnu"} and siren
                    or attribution not in {"unique", "groupement", "inconnu"}):
                raise ValueError(f"Attribution ou SIREN invalide : ligne {numero}")
            try:
                plafond = centimes(ligne["plafond_eur"].strip())
            except ValueError as erreur:
                raise ValueError(f"Ligne {numero} : {erreur}") from erreur
            annee = None
            if suivi_annuel:
                annee_brute = (ligne["annee_notification"] or "").strip()
                if not re.fullmatch(r"[0-9]{4}", annee_brute) or annee_brute == "0000":
                    raise ValueError(f"Année de notification invalide : ligne {numero}")
                annee = int(annee_brute)
            cle = (acheteur, lot)
            valeur = (plafond, siren, attribution, annee)
            if cle in lots and lots[cle] != valeur:
                raise ValueError(f"Versions incompatibles pour le lot {lot} de {acheteur}")
            lots[cle] = valeur
            lignes += 1
    return lots, lignes, suivi_annuel


def calculer(chemin):
    lots, lignes, suivi_annuel = lire_lots(chemin)
    plafonds, nombres = Counter(), Counter()
    non_ventiles = Counter({"groupement": 0, "inconnu": 0})
    nombres_non_ventiles = Counter({"groupement": 0, "inconnu": 0})
    annees_observees = set()
    lots_par_annee = Counter()
    plafonds_par_annee = Counter()
    for plafond, siren, attribution, annee in lots.values():
        if annee is not None:
            annees_observees.add(annee)
        if attribution == "unique":
            plafonds[siren] += plafond
            nombres[siren] += 1
            if annee is not None:
                lots_par_annee[siren, annee] += 1
                plafonds_par_annee[siren, annee] += plafond
        else:
            non_ventiles[attribution] += plafond
            nombres_non_ventiles[attribution] += 1
    classement = sorted(plafonds, key=lambda siren: (-plafonds[siren], siren))
    total_ventile = sum(plafonds.values())
    top5 = sum(plafonds[siren] for siren in classement[:5])
    total = total_ventile + sum(non_ventiles.values())
    resultat = {
        "lignes": lignes, "lots_distincts": len(lots), "repetitions": lignes - len(lots),
        "plafonds_totaux_eur": euros(total), "plafonds_ventiles_eur": euros(total_ventile),
        "part_ventilee_pct": part(total_ventile, total),
        "non_ventiles": {
            attribution: {"lots": nombres_non_ventiles[attribution], "plafonds_eur": euros(plafond)}
            for attribution, plafond in non_ventiles.items()
        },
        "titulaires_uniques": len(classement),
        "part_top5_sur_plafonds_ventiles_pct": part(top5, total_ventile),
        "part_top5_sur_tous_les_plafonds_pct": part(top5, total),
        "titulaires": [
            {"siren": siren, "lots": nombres[siren], "plafonds_eur": euros(plafonds[siren])}
            for siren in classement
        ],
    }
    if suivi_annuel:
        par_titulaire = defaultdict(list)
        for (siren, annee), nombre in sorted(lots_par_annee.items()):
            par_titulaire[siren].append({
                "annee": annee, "lots": nombre,
                "plafonds_eur": euros(plafonds_par_annee[siren, annee]),
            })
        for titulaire in resultat["titulaires"]:
            exercices = par_titulaire[titulaire["siren"]]
            titulaire["par_annee"] = exercices
            titulaire["recurrent"] = len(exercices) >= 2
        resultat["annees_observees"] = sorted(annees_observees)
        resultat["titulaires_recurrents"] = sum(len(exercices) >= 2 for exercices in par_titulaire.values())
    return resultat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", type=Path)
    args = parser.parse_args()
    try:
        resultat = calculer(args.fichier)
    except (OSError, ValueError, csv.Error) as erreur:
        parser.exit(1, f"Calcul interrompu : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
