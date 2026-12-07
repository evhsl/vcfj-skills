"""Tests hors ligne des scripts originaux VCFJ."""
import csv
from datetime import date
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ORIGINAUX = Path(__file__).resolve().parents[1] / "skills" / "original"


def executer(skill, programme, *arguments):
    chemin = ORIGINAUX / skill / "scripts" / programme
    return subprocess.run(
        [sys.executable, str(chemin), *map(str, arguments)],
        capture_output=True, text=True, check=False,
    )


def csv_ecrire(chemin, *lignes):
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        csv.writer(fichier).writerows(lignes)


class EcheanceTests(unittest.TestCase):
    def test_fin_de_mois_et_changement_annee(self):
        for depart, mois, attendu in [
            ("2024-01-31", 1, "2024-02-29"),
            ("2025-01-31", 1, "2025-02-28"),
            ("2026-12-31", 2, "2027-02-28"),
        ]:
            with self.subTest(depart=depart):
                resultat = executer("suivi-cada", "echeance.py", depart, mois)
                self.assertEqual(resultat.returncode, 0)
                self.assertEqual(resultat.stdout.strip(), attendu)

    def test_date_invalide_et_debordement(self):
        for depart in ("2026-02-30", date.max.isoformat()):
            with self.subTest(depart=depart):
                resultat = executer("suivi-cada", "echeance.py", depart, 1)
                self.assertEqual(resultat.returncode, 2)
                self.assertEqual(resultat.stdout, "")


class ArchivesTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.entree = Path(dossier.name) / "entree.csv"
        self.journal = Path(dossier.name) / "journal.csv"

    def test_autorisation_doublons_et_reprise(self):
        def url(chemin):
            return "https://example.org/" + chemin

        csv_ecrire(
            self.entree, ("url", "autorisation"),
            *[(url(p), "publique-autorisee") for p in (
                "clos", "clos#ancre", "attente", "erreur", "incertain", "nouveau", "nouveau#ancre",
            )],
            (url("interne"), "non"),
        )
        csv_ecrire(
            self.journal, ("url", "etat", "reessayer_apres_utc"),
            (url("clos"), "a-verifier", ""),
            (url("clos"), "capture-verifiee", ""),
            (url("attente"), "a-reessayer", "2999-01-01T12:00:00Z"),
            (url("erreur"), "a-reessayer", "2000-01-01T12:00:00Z"),
            (url("incertain"), "a-verifier", ""),
        )
        avant = self.journal.read_bytes()
        resultat = executer("archivage-preuves", "file_archives.py", self.entree, self.journal)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertEqual(list(csv.reader(resultat.stdout.splitlines())), [
            ["url", "action"], [url("erreur"), "soumettre"],
            [url("incertain"), "verifier-soumission"], [url("nouveau"), "soumettre"],
        ])
        self.assertEqual(self.journal.read_bytes(), avant)

    def test_lot_invalide_ne_produit_pas_de_file_partielle(self):
        csv_ecrire(self.entree, ("url", "autorisation"),
                   ("https://example.org/ok", "publique-autorisee"),
                   ("https://user@example.org/secret", "publique-autorisee"))
        resultat = executer("archivage-preuves", "file_archives.py", self.entree, self.journal)
        self.assertEqual(resultat.returncode, 2)
        self.assertEqual(resultat.stdout, "")


if __name__ == "__main__":
    unittest.main()
