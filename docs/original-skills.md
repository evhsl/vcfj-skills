# Originaux VCFJ pour le journalisme en France

Les 13 méthodes sont dans `skills/original/`, sous licence MIT (Evann Hislers / VCFJ Skills). Pour chaque dossier, ouvrir d'abord `SKILL.md`, puis charger la référence et les modèles selon la mission. Les références externes demeurent sous leurs licences propres. Les statuts sont déterminés par le champ `reviewStatus` dans les métadonnées.

| Lot | Skills | Sources et dépendances |
| --- | --- | --- |
| Accès et droit | demande-cada, suivi-cada, recherche-legifrance | CRPA, CADA, CJA, Légifrance et PISTE. Une demande et son justificatif alimentent le suivi. Python pour les repères calendaires. |
| Données et registres | recherche-opendata, fiche-entreprise, fiche-elu, marches-publics, budget-collectivite, immobilier-dvf | data.gouv.fr, INSEE, Eurostat, INPI, BODACC, RNE, HATVP, chambres parlementaires, DECP, BOAMP, OFGL, DVF. Le périmètre et les identifiants vérifiés servent aux rapprochements. |
| Collecte, preuves et édition | telechargement-media, archivage-preuves, charte-maison, detox-style-ia | Autorisation documentée, FFprobe, Wayback, Berkeley Protocol, chartes fournies, Code de rédaction interinstitutionnel. Python pour la file d'archives. |

## Validation du 7 décembre 2026

Les références institutionnelles ont servi à revoir la méthode et les conditions d'accès documentées. Les contrôles ci-dessous utilisent des pièces fictives, sauf les consultations documentaires et les collectes publiques signalées. Ils ne mesurent pas la couverture des jeux de données ni la disponibilité des services.

| Skill | Cas de vérification |
| --- | --- |
| demande-cada | Brouillon de demande des actes d’engagement TRILIB et relance, à partir de l’avis BOAMP et de la doctrine CADA sur les marchés signés. |
| suivi-cada | Chronologie réelle du CE n° 432832 et simulation des repères calendaires, avec distinction entre refus initial, avis et décision contestée. |
| recherche-legifrance | Cas réel : comparaison des versions 2016 de L311-1 du CRPA, acte modificatif et Conseil d’État n° 432832. Vérification du refus de 2017, des motifs et du dispositif. |
| recherche-opendata | Recherche réelle sur data.gouv.fr, téléchargement auprès de l’Insee et profil du CSV du COG 2026 pour les collectivités et territoires d’outre-mer. Manifeste de provenance et comparaison de l’empreinte du catalogue lorsqu’elle est fournie. Contrôles de lignes et de clés sur cas fictifs. |
| fiche-entreprise | Cas LME à Trith-Saint-Léger : recoupement Sirene, RNE, Géorisques et API BODACC. Vérification des établissements, de l’absorption et de deux avis de dépôt. États financiers complets hors validation. |
| fiche-elu | Cas réel sur Sébastien Chenu : recoupement identité/mandat, déclaration HATVP, résolution collective, vote nominatif, questions écrites et intervention orale de procédure. |
| marches-publics | Cas réel TRILIB à Paris : quatre lignes DECP rapprochées de deux lots BOAMP, divergence de titulaire conservée et plafond total de 250 M€ vérifié. Rapport de concentration sur plafonds réconciliés, avec tests des répétitions et groupements, et suivi des titulaires par année de notification. |
| budget-collectivite | Cas réel : extraction et réconciliation du chapitre 012 dans les comptes administratifs 2023 et 2024 du budget principal parisien. Comparaison des crédits et des mandats sur le poste, sans retraitement des transferts éventuels. Vérification du relevé et comparaison automatisées par le script local. |
| immobilier-dvf | Cas réel Meudon 2025 sur la partition géolocalisée des Hauts-de-Seine. 645 mutations identifiées, 24 retenues par le filtre prudent des ventes d’appartements à une ligne, puis 18 dans un rayon de 1 km autour de l’hôtel de ville. Tests hors ligne des actes multicommunes, lots multiples et valeurs invalides. |
| telechargement-media | WAV généré localement et collecte HTTPS publique de deux fichiers Wikimedia Commons, un audio Ogg Vorbis de 9 036 octets et une vidéo WebM VP9/Opus de 1 033 907 octets. Le collecteur conserve l’original, l’autorisation, les métadonnées FFprobe et le SHA-256. |
| archivage-preuves | Déduplication et reprises testées hors ligne. Le mode Wayback SPN2 traite un lot avec journal persistant, limite de débit et suspension sur réponse ambiguë. L’enregistrement d’une copie locale conserve son empreinte et sa date déclarée sans envoi réseau. Une vérification hors ligne signale les fichiers modifiés, manquants ou invérifiables. La recherche de captures existantes a été vérifiée sur l’API publique Wayback. La soumission authentifiée réelle reste à vérifier. Archive.today se traite manuellement lorsque ses modalités le permettent. |
| charte-maison | Brève fictive complète, deux chartes contradictoires. Sélection par rubrique, traitement d’une rubrique inconnue et contrôle de la citation et des données. |
| detox-style-ia | Brève fictive complète avant/après, relevé de conservation des dates, chiffres, négations, attributions et conditions. |

Exécuter `npm test`, `npm run catalog:check`, `npm run audit -- --strict` et `python3 -B -m unittest discover -s scripts -p originals_test.py`.

Les API nécessitant un compte et les traitements de données massifs n'ont pas été exécutés. Les scripts sont des ressources à examiner puis à exécuter localement selon la mission. Le serveur MCP les fournit comme texte avec leur provenance.

## Contrôles sur chaque pull request

Le workflow de validation lance les tests Python hors ligne, avec FFprobe disponible pour le test de collecte de médias. Le test d’intégration de `npm test` démarre le serveur MCP local via stdio et vérifie le catalogue des créations originales, compare les instructions et les ressources approuvées aux fichiers du dépôt, puis contrôle que les outils refusent l’accès aux skills en attente et à leurs ressources. Le code est récupéré sous forme de texte. Les tests ne soumettent aucune capture et ne nécessitent aucune clé d’API.
