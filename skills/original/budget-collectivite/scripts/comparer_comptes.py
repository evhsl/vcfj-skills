"""Contrôle et compare deux exercices pour les chapitres demandés à partir d'un relevé CSV."""
import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
import re

MONTANTS = ("credits_ouverts", "mandats_emis", "charges_rattachees",
            "restes_a_realiser", "credits_sans_emploi")
COLONNES = {"exercice", "chapitre", "page_pdf", "unite", *MONTANTS}


def lire_chapitres(fichier, chapitres, exercices):
    releve = {chapitre: {} for chapitre in chapitres}
    with fichier.open(encoding="utf-8-sig", newline="") as source:
        lecteur = csv.DictReader(source, delimiter=";", strict=True)
        colonnes = lecteur.fieldnames or []
        if not COLONNES <= set(colonnes) or len(colonnes) != len(set(colonnes)):
            raise ValueError("En-tête CSV incomplet ou ambigu")
        for ligne in lecteur:
            numero = lecteur.line_num
            if None in ligne or any(ligne[c] is None for c in COLONNES):
                raise ValueError(f"Ligne CSV irrégulière : {numero}")
            chapitre = ligne["chapitre"]
            if chapitre not in releve or ligne["exercice"] not in exercices:
                continue
            lignes = releve[chapitre]
            exercice = ligne["exercice"]
            if exercice in lignes:
                raise ValueError(f"Plusieurs lignes pour le chapitre {chapitre} en {exercice}")
            if ligne["unite"] != "EUR" or not re.fullmatch(r"[1-9][0-9]*", ligne["page_pdf"]):
                raise ValueError(f"Devise ou page PDF invalide : ligne {numero}")
            if any(not re.fullmatch(r"-?[0-9]{1,14}(?:\.[0-9]{1,2})?", ligne[c]) for c in MONTANTS):
                raise ValueError(f"Montant invalide ou absent : ligne {numero}")
            lignes[exercice] = (int(ligne["page_pdf"]), {c: Decimal(ligne[c]) for c in MONTANTS})
    return releve


def pourcentage(numerateur, base):
    return f"{100 * numerateur / base:.2f}" if base > 0 else None


def comparer_chapitre(lignes, chapitre, base, compare):
    absents = [annee for annee in (base, compare) if annee not in lignes]
    if absents:
        return {"chapitre": chapitre, "exercices_manquants": absents, "variation_mandats": None}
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


def comparer_plusieurs(fichier, chapitres, base, compare):
    if not all(re.fullmatch(r"[1-9][0-9]{3}", annee) for annee in (base, compare)) or base >= compare:
        raise ValueError("Indiquer deux exercices distincts, du plus ancien au plus récent")
    if len(set(chapitres)) != len(chapitres):
        raise ValueError("Chaque chapitre doit être demandé une seule fois")
    releve = lire_chapitres(fichier, chapitres, (base, compare))
    return [comparer_chapitre(lignes, chapitre, base, compare) for chapitre, lignes in releve.items()]


def comparer(fichier, chapitre, base, compare):
    rapport, = comparer_plusieurs(fichier, [chapitre], base, compare)
    if "exercices_manquants" in rapport:
        raise ValueError("Chapitre absent pour au moins un exercice demandé")
    return rapport


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", type=Path)
    parser.add_argument("--chapitre", action="append", required=True, help="Chapitre à contrôler, option répétable")
    parser.add_argument("--base", required=True)
    parser.add_argument("--compare", required=True)
    args = parser.parse_args()
    try:
        if len(args.chapitre) == 1:
            resultat = comparer(args.fichier, args.chapitre[0], args.base, args.compare)
            rapports = [resultat]
        else:
            rapports = comparer_plusieurs(args.fichier, args.chapitre, args.base, args.compare)
            resultat = {"base": args.base, "compare": args.compare, "chapitres": rapports}
    except (OSError, ValueError, csv.Error) as erreur:
        parser.exit(1, f"Contrôle interrompu : {erreur}\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
    if any(rapport["variation_mandats"] is None for rapport in rapports):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
