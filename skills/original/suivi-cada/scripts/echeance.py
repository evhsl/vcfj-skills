"""Calcule un repère calendaire, sans qualifier une échéance juridique."""
import argparse
from calendar import monthrange
from datetime import date

def ajouter_mois(depart: date, mois: int) -> date:
    annee, index = divmod(depart.year * 12 + depart.month - 1 + mois, 12)
    return date(annee, index + 1, min(depart.day, monthrange(annee, index + 1)[1]))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("depart", type=date.fromisoformat)
    parser.add_argument("mois", type=int, choices=(1, 2))
    args = parser.parse_args()
    try:
        print(ajouter_mois(args.depart, args.mois).isoformat())
    except (ValueError, OverflowError) as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()
