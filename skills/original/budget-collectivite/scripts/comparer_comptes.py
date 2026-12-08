"""Contrôle et compare deux exercices du même chapitre à partir d'un relevé CSV."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
import re

MONTANTS = ("credits_ouverts", "mandats_emis", "charges_rattachees",
            "restes_a_realiser", "credits_sans_emploi")
COLONNES = {"exercice", "chapitre", "page_pdf", "unite", *MONTANTS}


def lire_chapitre(fichier, chapitre, exercices):
    lignes = {}
    with fichier.open(encoding="utf-8-sig", newline="") as source:
        lecteur = csv.DictReader(source, delimiter=";", strict=True)
        colonnes = lecteur.fieldnames or []
        if not COLONNES <= set(colonnes) or len(colonnes) != len(set(colonnes)):
            raise ValueError("En-tête CSV incomplet ou ambigu")
        for ligne in lecteur:
            numero = lecteur.line_num
            if None in ligne or any(ligne[c] is None for c in COLONNES):
                raise ValueError(f"Ligne CSV irrégulière : {numero}")
            if ligne["chapitre"] != chapitre or ligne["exercice"] not in exercices:
                continue
            exercice = ligne["exercice"]
            if exercice in lignes:
                raise ValueError(f"Plusieurs lignes pour le chapitre {chapitre} en {exercice}")
            if ligne["unite"] != "EUR" or not re.fullmatch(r"[1-9][0-9]*", ligne["page_pdf"]):
                raise ValueError(f"Devise ou page PDF invalide : ligne {numero}")
            if any(not re.fullmatch(r"-?[0-9]{1,14}(?:\.[0-9]{1,2})?", ligne[c]) for c in MONTANTS):
                raise ValueError(f"Montant invalide ou absent : ligne {numero}")
            lignes[exercice] = (int(ligne["page_pdf"]), {c: Decimal(ligne[c]) for c in MONTANTS})
    if set(lignes) != set(exercices):
        raise ValueError("Chapitre absent pour au moins un exercice demandé")
    return lignes


def pourcentage(numerateur, base):
    return f"{100 * numerateur / base:.2f}" if base > 0 else None


def comparer(fichier, chapitre, base, compare):
    if not all(re.fullmatch(r"[1-9][0-9]{3}", annee) for annee in (base, compare)) or base >= compare:
        raise ValueError("Indiquer deux exercices distincts, du plus ancien au plus récent")
    lignes = lire_chapitre(fichier, chapitre, (base, compare))
    exercices = []
    for annee in (base, compare):
        page, montants = lignes[annee]
        credits, mandats, rattachements, restes, sans_emploi = (montants[c] for c in MONTANTS)
        ecart = credits - mandats - rattachements - restes - sans_emploi
        exercices.append({
            "exercice": annee, "page_pdf": page,
            "montants_eur": {c: f"{v:.2f}" for c, v in montants.items()},
            "ecart_reconciliation_eur": f"{ecart:.2f}",
            "reconcilie": ecart == 0,
            "mandats_sur_credits_ouverts_pct": pourcentage(mandats, credits),
        })
    montant_base = lignes[base][1]["mandats_emis"]
    delta = lignes[compare][1]["mandats_emis"] - montant_base
    resultat = {"chapitre": chapitre, "exercices": exercices, "variation_mandats": None}
    if all(exercice["reconcilie"] for exercice in exercices):
        resultat["variation_mandats"] = {"ecart_eur": f"{delta:.2f}", "pct": pourcentage(delta, montant_base)}
    return resultat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", type=Path)
    parser.add_argument("--chapitre", required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--compare", required=True)
    args = parser.parse_args()
    try:
        resultat = comparer(args.fichier, args.chapitre, args.base, args.compare)
    except (OSError, ValueError, csv.Error) as erreur:
        parser.exit(1, f"Contrôle interrompu : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    if resultat["variation_mandats"] is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
