"""Tests hors ligne des scripts originaux VCFJ."""
from argparse import ArgumentTypeError
import csv
from email.message import Message
import hashlib
from datetime import date, datetime, timedelta, timezone
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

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

    def test_copie_locale_enregistre_l_empreinte_et_clot_la_file(self):
        url = "https://example.org/article"
        csv_ecrire(self.entree, ("url", "autorisation"), (url, "publique-autorisee"))
        preuve = self.journal.parent / "page.html"
        preuve.write_bytes(b"<p>Capture de test</p>")
        args = (self.entree, self.journal, "--copie-locale", preuve,
                "--url", url, "--capture-utc", "2026-01-01T10:00:00+01:00")
        resultat = executer("archivage-preuves", "file_archives.py", *args)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        empreinte = hashlib.sha256(preuve.read_bytes()).hexdigest()
        self.assertEqual(resultat.stdout.strip(), empreinte)
        with self.journal.open(newline="") as journal:
            ligne = next(csv.DictReader(journal))
        self.assertEqual((ligne["etat"], ligne["prestataire"], ligne["preuve"], ligne["sha256"]),
                         ("copie-locale", "local", "./page.html", empreinte))
        self.assertEqual(ligne["capture_utc"], "2026-01-01T09:00:00+00:00")
        resultat = executer("archivage-preuves", "file_archives.py", self.entree, self.journal)
        self.assertEqual(list(csv.reader(resultat.stdout.splitlines())), [["url", "action"]])

    def test_verification_des_copies_intactes_modifiees_et_manquantes(self):
        url = "https://example.org/article"
        csv_ecrire(self.entree, ("url", "autorisation"), (url, "non"))
        preuve = self.journal.parent / "page.html"
        preuve.write_bytes(b"capture originale")
        enregistrement = executer("archivage-preuves", "file_archives.py", self.entree, self.journal,
                                  "--copie-locale", preuve, "--url", url,
                                  "--capture-utc", "2026-01-01T10:00:00+01:00")
        self.assertEqual(enregistrement.returncode, 0, enregistrement.stderr)
        historique = self.journal.read_bytes()
        for attendu, code in (("intacte", 0), ("empreinte-differente", 1), ("fichier-manquant", 1)):
            with self.subTest(attendu=attendu):
                resultat = executer("archivage-preuves", "file_archives.py",
                                    self.journal, "--verifier-copies")
                self.assertEqual(resultat.returncode, code, resultat.stderr)
                self.assertEqual(json.loads(resultat.stdout)["copies"][0]["etat"], attendu)
                self.assertEqual(self.journal.read_bytes(), historique)
                if attendu == "intacte":
                    preuve.write_bytes(b"")
                elif attendu == "empreinte-differente":
                    preuve.unlink()

    def test_verification_refuse_un_chemin_hors_du_dossier(self):
        csv_ecrire(self.journal, ("url", "etat", "preuve", "sha256"),
                   ("https://example.org/article", "copie-locale", "../secret.html", "0" * 64))
        resultat = executer("archivage-preuves", "file_archives.py", self.journal, "--verifier-copies")
        self.assertEqual(resultat.returncode, 1)
        self.assertEqual(json.loads(resultat.stdout)["copies"][0]["etat"], "entree-invalide")

    def test_copie_locale_refuse_une_date_sans_fuseau(self):
        url = "https://example.org/article"
        csv_ecrire(self.entree, ("url", "autorisation"), (url, "non"))
        preuve = self.journal.parent / "page.html"
        preuve.write_bytes(b"capture")
        resultat = executer("archivage-preuves", "file_archives.py", self.entree, self.journal,
                            "--copie-locale", preuve, "--url", url, "--capture-utc", "2026-01-01T10:00:00")
        self.assertEqual(resultat.returncode, 2)
        self.assertFalse(self.journal.exists())

    def test_lot_invalide_ne_produit_pas_de_file_partielle(self):
        csv_ecrire(self.entree, ("url", "autorisation"),
                   ("https://example.org/ok", "publique-autorisee"),
                   ("https://user@example.org/secret", "publique-autorisee"))
        resultat = executer("archivage-preuves", "file_archives.py", self.entree, self.journal)
        self.assertEqual(resultat.returncode, 2)
        self.assertEqual(resultat.stdout, "")


class WaybackTests(unittest.TestCase):
    def setUp(self):
        ArchivesTests.setUp(self)
        script = ORIGINAUX / "archivage-preuves/scripts/file_archives.py"
        spec = spec_from_file_location("file_archives", script)
        self.module = module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.url = "https://example.org/article"
        csv_ecrire(self.entree, ("url", "autorisation"), (self.url, "publique-autorisee"),
                   ("https://example.org/interne", "non"))
        self.opener = Mock()
        self.client = self.module.Wayback("access", "secret", opener=self.opener)
        self.date = datetime(2026, 12, 7, tzinfo=timezone.utc)

    def avancer(self, secondes=0):
        self.module.executer_wayback(self.entree, self.journal, self.client,
                                     timedelta(seconds=30), self.date + timedelta(seconds=secondes))

    def repondre(self, reponse):
        self.opener.open.return_value = io.BytesIO(json.dumps(reponse).encode())

    def test_soumission_et_reprise_jusqu_a_capture_a_controler(self):
        self.repondre({"job_id": "job-01"})
        self.avancer()
        req = self.opener.open.call_args.args[0]
        self.assertEqual(req.full_url, "https://web.archive.org/save")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.data, b"url=https%3A%2F%2Fexample.org%2Farticle")
        self.avancer(29)
        self.assertEqual(self.opener.open.call_count, 1)
        self.repondre({"status":"pending"})
        self.avancer(30)
        self.assertEqual(self.opener.open.call_args.args[0].full_url,
                         "https://web.archive.org/save/status/job-01")
        self.repondre({"status":"success", "timestamp":"20261207000045", "original_url":self.url})
        self.avancer(60)
        self.avancer(120)
        self.assertEqual(self.opener.open.call_count, 3)
        contenu = self.journal.read_text()
        self.assertIn("capture-a-controler", contenu)
        self.assertIn("https://web.archive.org/web/20261207000045/" + self.url, contenu)
        self.assertNotIn("secret", contenu)

    def test_429_bloque_jusqu_au_retry_after(self):
        self.opener.open.side_effect = HTTPError("", 429, "", {"Retry-After":"120"}, None)
        self.avancer()
        self.opener.open.side_effect = None
        self.repondre({"job_id":"job-retry"})
        self.avancer(119)
        self.assertEqual(self.opener.open.call_count, 1)
        self.avancer(120)
        self.assertEqual(self.opener.open.call_count, 2)

    def test_timeout_post_ne_renvoie_aucune_url(self):
        self.opener.open.side_effect = URLError("timeout")
        self.avancer()
        self.avancer(600)
        self.assertEqual(self.opener.open.call_count, 1)
        self.assertIn("a-verifier", self.journal.read_text())

    def test_ip_privee_et_journal_incompatible_refuses_avant_envoi(self):
        csv_ecrire(self.entree, ("url", "autorisation"), ("http://127.0.0.1/", "publique-autorisee"))
        with self.assertRaises(ValueError):
            self.avancer()
        csv_ecrire(self.entree, ("url", "autorisation"), (self.url, "publique-autorisee"))
        csv_ecrire(self.journal, ("url", "etat", "reessayer_apres_utc"))
        with self.assertRaises(ValueError):
            self.avancer()
        self.opener.open.assert_not_called()


class MediaTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.destination = Path(dossier.name) / "collecte"
        script = ORIGINAUX / "telechargement-media/scripts/collecter_media.py"
        spec = spec_from_file_location("collecter_media", script)
        self.module = module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.connexion = Mock()

    def collecter(self, contenu, mime="audio/wav", longueur=None, limite=4096):
        reponse = io.BytesIO(contenu)
        reponse.status = 200
        reponse.headers = Message()
        reponse.headers["Content-Type"] = mime
        if longueur is not None:
            reponse.headers["Content-Length"] = str(longueur)
        self.connexion.open.return_value = reponse
        return self.module.collecter("https://example.org/son.wav", "https://example.org/fiche",
                                     "Exemple autorisé", self.destination, limite, self.connexion)

    @unittest.skipUnless(shutil.which("ffprobe"), "FFprobe nécessaire")
    def test_collecte_conserve_les_octets_et_le_manifeste(self):
        source = io.BytesIO()
        with wave.open(source, "wb") as audio:
            audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
            audio.writeframes(b"\x00" * 160)
        contenu = source.getvalue()
        resultat = self.collecter(contenu, longueur=len(contenu))
        self.assertEqual((self.destination / "original.wav").read_bytes(), contenu)
        self.assertEqual(resultat["sha256"], hashlib.sha256(contenu).hexdigest())
        self.assertEqual(resultat["metadonnees"]["streams"][0]["codec_type"], "audio")
        self.assertEqual(json.loads((self.destination / "manifeste.json").read_text()), resultat)
        with self.assertRaises(FileExistsError):
            self.collecter(contenu)
        self.assertEqual(self.connexion.open.call_count, 1)

    def test_rejette_html_troncature_et_depassement(self):
        for contenu, options in [
            (b"<html>", {"mime":"text/html"}),
            (b"audio", {"longueur":8}),
            (b"audio", {"limite":4}),
        ]:
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    self.collecter(contenu, **options)
                self.assertFalse(self.destination.exists())

    def test_refuse_identifiants_jetons_et_fragments(self):
        for url in ("http://example.org/a", "https://user@example.org/a", "https://example.org/a?token=x",
                    "https://example.org/a#t=10"):
            with self.subTest(url=url):
                with self.assertRaises(ArgumentTypeError):
                    self.module.url_https(url)


class OpenDataTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.csv = Path(dossier.name) / "donnees.csv"
        script = ORIGINAUX / "recherche-opendata/scripts/donnees_ouvertes.py"
        spec = spec_from_file_location("donnees_ouvertes", script)
        self.module = module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_profil_preserve_les_codes_et_distingue_les_anomalies(self):
        contenu = "zone;code;valeur\nA;001;0\nA;001; \nA;1;2\nA;;NA\nB;001;3\nX;1\n"
        self.csv.write_text(contenu, encoding="utf-8-sig")
        rapport = self.module.profiler(self.csv, ";", "utf-8-sig", ["zone", "code"])
        self.assertEqual(rapport["lignes_regulieres"], 5)
        self.assertEqual(rapport["lignes_irregulieres"], 1)
        self.assertEqual(rapport["cellules_vides"], {"zone":0,"code":1,"valeur":1})
        self.assertEqual(rapport["cles_incompletes"], 1)
        self.assertEqual(rapport["lignes_en_exces_sur_cle"], 1)
        self.assertEqual(rapport["sha256"], hashlib.sha256(self.csv.read_bytes()).hexdigest())

    def test_tracer_verifie_empreinte_et_appartenance_au_jeu(self):
        self.csv.write_bytes(b"code\n001\n")
        ressource_id = "4dc66b58-f442-4d7c-9a5c-17f434c8f144"
        empreinte = hashlib.sha1(self.csv.read_bytes()).hexdigest()
        ressource = {"id": ressource_id,
                     "url": "https://example.org/donnees.csv",
                     "checksum": {"type": "sha1", "value": empreinte.upper()}}
        fiche = {"id": "test", "title": "Jeu de test", "license": "fr-lo",
                 "organization": {"name": "Producteur"}, "resources": [ressource]}
        with patch.object(self.module, "lire_catalogue", return_value=fiche) as lire:
            resultat = self.module.tracer(self.csv, "test", ressource_id)
            lire.assert_called_once_with("https://www.data.gouv.fr/api/1/datasets/test/")
            self.assertEqual(resultat["empreinte_catalogue"]["statut"], "conforme")
            self.assertEqual(resultat["licence_declaree"], "fr-lo")
            self.assertEqual(resultat["sha256"], hashlib.sha256(self.csv.read_bytes()).hexdigest())
            self.csv.write_bytes(b"code\n002\n")
            self.assertEqual(self.module.tracer(self.csv, "test", ressource_id)
                             ["empreinte_catalogue"]["statut"], "different")
            ressource["checksum"] = None
            self.assertEqual(self.module.tracer(self.csv, "test", ressource_id)
                             ["empreinte_catalogue"]["statut"], "non-verifiable")
            with self.assertRaises(ValueError):
                self.module.tracer(self.csv, "test", "588a3089-a903-4ff3-bc42-0e497fa18d0d")

    def test_refuse_entete_ambigue_et_cle_absente(self):
        self.csv.write_text("code,code\n1,2\n")
        with self.assertRaises(ValueError):
            self.module.profiler(self.csv, ",", "utf-8", [])
        self.csv.write_text("code,valeur\n1,2\n")
        with self.assertRaises(ValueError):
            self.module.profiler(self.csv, ",", "utf-8", ["region"])
        rapport = self.module.profiler(self.csv, ",", "utf-8", [])
        self.assertIsNone(rapport["lignes_en_exces_sur_cle"])


class DVFTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.csv = Path(dossier.name) / "dvf.csv"
        script = ORIGINAUX / "immobilier-dvf/scripts/agreger_dvf.py"
        spec = spec_from_file_location("agreger_dvf", script)
        self.module = module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_exclut_mutation_multiligne_apres_regroupement_et_lots_multiples(self):
        en_tete = ("id_mutation", "date_mutation", "code_commune", "nature_mutation",
                   "type_local", "valeur_fonciere", "surface_reelle_bati", "nombre_lots")
        csv_ecrire(
            self.csv, en_tete,
            ("A", "2025-01-01", "92048", "Vente", "Appartement", "100000", "50", "1"),
            ("B", "2025-12-31", "92048", "Vente", "Appartement", "160000", "40", "1"),
            ("C", "2025-02-01", "92048", "Vente", "Appartement", "700000", "50", "1"),
            ("C", "2025-02-01", "92073", "Vente", "Dépendance", "700000", "", "1"),
            ("D", "2025-03-01", "92048", "Vente", "Appartement", "900000", "80", "2"),
            ("E", "2025-04-01", "92048", "Vente", "Appartement", "Infinity", "20", "1"),
            ("", "2025-05-01", "92048", "Vente", "Appartement", "3000", "10", "0"),
        )
        resultat = self.module.agreger(self.csv, "92048", date(2025, 1, 1), date(2025, 12, 31), "Appartement")
        self.assertEqual(resultat["mutations_identifiees"], 5)
        self.assertEqual(resultat["lignes_sans_identifiant"], 1)
        self.assertEqual(resultat["mutations_retenues"], 2)
        self.assertEqual(resultat["exclusions"],
                         {"plusieurs_lignes": 1, "nature_ou_type": 0, "lots": 1, "prix_ou_surface": 1})
        self.assertEqual(resultat["prix_m2_median_eur"], "3000.00")
        self.assertEqual((resultat["prix_m2_q1_eur"], resultat["prix_m2_q3_eur"]), ("2500.00", "3500.00"))

    def test_rayon_inclusif_coordonnees_et_perimetre_communal(self):
        en_tete = ("id_mutation", "date_mutation", "code_commune", "nature_mutation",
                   "type_local", "valeur_fonciere", "surface_reelle_bati", "nombre_lots",
                   "latitude", "longitude")
        def ligne(identifiant, commune, latitude, longitude):
            return (identifiant, "2025-01-01", commune, "Vente", "Appartement",
                    "100000", "50", "1", latitude, longitude)
        csv_ecrire(self.csv, en_tete,
                   ligne("A", "92048", "0", "0.001"), ligne("B", "92048", "0", "0.002"),
                   ligne("C", "92048", "", "2"), ligne("D", "92048", "91", "0"),
                   ligne("E", "92073", "0", "0"))
        centre = (0, 0)
        rayon = self.module.distance_metres(centre, (0, 0.001))
        self.assertAlmostEqual(rayon, 111.195, places=2)
        debut = fin = date(2025, 1, 1)
        options = dict(centre=centre, rayon_m=rayon)
        communal = self.module.agreger(self.csv, "92048", debut, fin, "Appartement", **options)
        self.assertEqual(communal["mutations_retenues"], 1)
        self.assertEqual(communal["exclusions"]["hors_rayon"], 1)
        self.assertEqual(communal["exclusions"]["coordonnees_absentes_ou_invalides"], 2)
        rayon_seul = self.module.agreger(self.csv, None, debut, fin, "Appartement", **options)
        self.assertEqual(rayon_seul["mutations_retenues"], 2)
        self.assertEqual(rayon_seul["lignes_source_periode"], 5)
        for mauvaises_options in ({"centre": centre}, {"centre": centre, "rayon_m": float("inf")},
                                  {"centre": (0, 181), "rayon_m": 100}):
            with self.assertRaises(ValueError):
                self.module.agreger(self.csv, "92048", debut, fin, "Appartement", **mauvaises_options)

    def test_refuse_source_sans_identifiant(self):
        csv_ecrire(self.csv, ("date_mutation", "code_commune"), ("2025-01-01", "92048"))
        with self.assertRaises(ValueError):
            self.module.agreger(self.csv, "92048", date(2025, 1, 1), date(2025, 12, 31), "Maison")


class WaybackDisponibiliteTests(unittest.TestCase):
    def setUp(self):
        script = ORIGINAUX / "archivage-preuves/scripts/chercher_capture.py"
        spec = spec_from_file_location("chercher_capture", script)
        self.module = module_from_spec(spec)
        with patch.object(sys, "path", [str(script.parent), *sys.path]):
            spec.loader.exec_module(self.module)
        self.connexion = Mock()

    def repondre(self, contenu):
        self.connexion.open.return_value = io.BytesIO(json.dumps(contenu).encode())

    def test_recherche_en_lecture_seule_et_lien_a_controler(self):
        self.repondre({"archived_snapshots": {"closest": {
            "available": True, "status": "200", "timestamp": "20191231071556",
            "url": "http://web.archive.org/web/20191231071556/https://example.org/",
        }}})
        resultat = self.module.chercher("https://example.org/", date(2020, 1, 1), self.connexion)
        requete = self.connexion.open.call_args.args[0]
        self.assertEqual(requete.get_method(), "GET")
        self.assertTrue(requete.full_url.startswith("https://archive.org/wayback/available?"))
        self.assertIn("timestamp=20200101000000", requete.full_url)
        self.assertIsNone(requete.get_header("Authorization"))
        self.assertEqual(resultat["etat"], "capture-a-controler")
        self.assertEqual(resultat["capture_utc"], "2019-12-31T07:15:56+00:00")
        self.assertTrue(resultat["url_archive"].startswith("https://web.archive.org/"))

    def test_absence_signalee_et_reponse_malformee_distinctes(self):
        self.repondre({"archived_snapshots": {}})
        self.assertEqual(self.module.chercher("https://example.org/", connexion=self.connexion)["etat"],
                         "aucune-capture-signalee")
        self.repondre({"message": "erreur"})
        with self.assertRaises(ValueError):
            self.module.chercher("https://example.org/", connexion=self.connexion)

    def test_refuse_url_avec_parametres_avant_la_requete(self):
        with self.assertRaises(ValueError):
            self.module.chercher("https://example.org/?token=test", connexion=self.connexion)
        self.connexion.open.assert_not_called()


class MarchesTests(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.csv = Path(dossier.name) / "lots.csv"
        self.entete = "acheteur_siret;lot_valide;plafond_eur;titulaire_siren;attribution;source\n"

    def test_concentration_repetitions_et_plafond_du_groupement(self):
        acheteur = "12345678900001"
        lots = [f"{acheteur};{n};100.01;{n:09};unique;avis {n}\n" for n in range(1, 7)]
        self.csv.write_text(self.entete + "".join(lots) + lots[0].replace("avis 1", "DECP")
                            + f"{acheteur};7;300.00;;groupement;avis 7\n")
        resultat = executer("marches-publics", "concentration.py", self.csv)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        rapport = json.loads(resultat.stdout)
        self.assertEqual(rapport["lots_distincts"], 7)
        self.assertEqual(rapport["repetitions"], 1)
        self.assertNotIn("titulaires_recurrents", rapport)
        self.assertEqual(rapport["plafonds_totaux_eur"], "900.06")
        self.assertEqual(rapport["non_ventiles"]["groupement"]["plafonds_eur"], "300.00")
        self.assertEqual(rapport["part_top5_sur_plafonds_ventiles_pct"], "83.33")
        self.assertEqual(rapport["part_top5_sur_tous_les_plafonds_pct"], "55.56")
        self.assertEqual(rapport["titulaires"][0]["siren"], "000000001")

    def test_recurrence_sur_annees_distinctes_et_lots_dedupliques(self):
        self.csv.write_text(self.entete.rstrip() + ";annee_notification\n"
            + "12345678900001;1;100;000000001;unique;avis;2025\n"
            + "12345678900001;1;100;000000001;unique;DECP;2025\n"
            + "12345678900001;2;110;000000001;unique;avis;2024\n"
            + "12345678900001;3;120;000000002;unique;avis;2024\n"
            + "12345678900001;4;130;;groupement;avis;2026\n")
        resultat = executer("marches-publics", "concentration.py", self.csv)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        rapport = json.loads(resultat.stdout)
        self.assertEqual(rapport["annees_observees"], [2024, 2025, 2026])
        self.assertEqual(rapport["titulaires_recurrents"], 1)
        titulaire = rapport["titulaires"][0]
        self.assertTrue(titulaire["recurrent"])
        self.assertEqual(titulaire["par_annee"], [
            {"annee": 2024, "lots": 1, "plafonds_eur": "110.00"},
            {"annee": 2025, "lots": 1, "plafonds_eur": "100.00"},
        ])
        self.assertFalse(rapport["titulaires"][1]["recurrent"])

    def test_refuse_annee_manquante_ou_incompatible(self):
        origine = self.entete.rstrip() + ";annee_notification\n" + "12345678900001;1;100;000000001;unique;avis;2025\n"
        for annee, message in (("", "Année de notification invalide"), ("2024", "Versions incompatibles")):
            with self.subTest(annee=annee):
                self.csv.write_text(origine + f"12345678900001;1;100;000000001;unique;DECP;{annee}\n")
                resultat = executer("marches-publics", "concentration.py", self.csv)
                self.assertEqual(resultat.returncode, 1)
                self.assertIn(message, resultat.stderr)

    def test_refuse_deux_plafonds_incompatibles_pour_un_lot(self):
        self.csv.write_text(self.entete
            + "12345678900001;1;100;000000001;unique;avis\n"
            + "12345678900001;1;110;000000001;unique;DECP\n")
        resultat = executer("marches-publics", "concentration.py", self.csv)
        self.assertEqual(resultat.returncode, 1)
        self.assertEqual(resultat.stdout, "")
        self.assertIn("Versions incompatibles", resultat.stderr)


class BudgetTests(unittest.TestCase):
    def comparer(self, chemin):
        return executer("budget-collectivite", "comparer_comptes.py", chemin,
                        "--chapitre", "012", "--base", "2023", "--compare", "2024")

    def test_compare_le_releve_parisien(self):
        chemin = ORIGINAUX / "budget-collectivite/examples/paris-chapitre-012.csv"
        resultat = self.comparer(chemin)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        rapport = json.loads(resultat.stdout)
        self.assertEqual(rapport["chapitre"], "012")
        self.assertEqual(rapport["variation_mandats"], {"ecart_eur": "163119120.57", "pct": "6.28"})
        self.assertTrue(all(exercice["reconcilie"] for exercice in rapport["exercices"]))

    def test_lot_de_chapitres_conserve_les_resultats_valides(self):
        exemple = ORIGINAUX / "budget-collectivite/examples/paris-chapitre-012.csv"
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier) / "chapitres.csv"
            fichier.write_text(exemple.read_text()
                + "2023;011;27;EUR;10;9;0;0;1\n"
                + "2024;011;28;EUR;10;8;0;0;1\n"
                + "2024;014;28;EUR;10;9;0;0;1\n")
            resultat = executer("budget-collectivite", "comparer_comptes.py", fichier,
                                "--chapitre", "012", "--chapitre", "011", "--chapitre", "014",
                                "--base", "2023", "--compare", "2024")
        self.assertEqual(resultat.returncode, 1, resultat.stderr)
        chapitre_012, chapitre_011, chapitre_014 = json.loads(resultat.stdout)["chapitres"]
        self.assertEqual(chapitre_012["variation_mandats"]["pct"], "6.28")
        self.assertEqual(chapitre_011["exercices"][1]["ecart_reconciliation_eur"], "1.00")
        self.assertIsNone(chapitre_011["variation_mandats"])
        self.assertEqual(chapitre_014["exercices_manquants"], ["2023"])

    def test_ecart_de_reconciliation_et_base_nulle(self):
        chemin = ORIGINAUX / "budget-collectivite/examples/paris-chapitre-012.csv"
        entete = chemin.read_text().splitlines()[0]
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier) / "controle.csv"
            base = entete + "\n2023;012;1;EUR;0;0;0;0;0\n"
            fichier.write_text(base + "2024;012;2;EUR;10;9;0;0;0\n")
            resultat = self.comparer(fichier)
            self.assertEqual(resultat.returncode, 1)
            rapport = json.loads(resultat.stdout)
            self.assertIsNone(rapport["variation_mandats"])
            self.assertEqual(rapport["exercices"][1]["ecart_reconciliation_eur"], "1.00")
            fichier.write_text(base + "2024;012;2;EUR;10;9;0;0;1\n")
            resultat = self.comparer(fichier)
            self.assertEqual(resultat.returncode, 0, resultat.stderr)
            self.assertEqual(json.loads(resultat.stdout)["variation_mandats"],
                             {"ecart_eur": "9.00", "pct": None})


if __name__ == "__main__":
    unittest.main()
