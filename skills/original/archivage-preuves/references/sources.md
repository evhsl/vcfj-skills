- [Internet Archive, Save Page Now](https://archivesupport.zendesk.com/hc/en-us/articles/360001513491-Save-Pages-in-the-Wayback-Machine) — interface de capture d'une page. La disponibilité dépend de la source. Pour une automatisation, utiliser exclusivement un accès explicitement documenté et autorisé, avec quota et conditions du compte courant ; à défaut, interface. N'infère pas une API à partir d'un formulaire.
- [archive.today](https://archive.ph/) — vérifier directement la disponibilité et les modalités avant toute utilisation. Si elles ne peuvent être établies ou si un contrôle interactif apparaît, ne pas automatiser.
- [Berkeley Protocol, OHCHR et Human Rights Center](https://humanrights.berkeley.edu/publications/berkeley-protocol-on-digital-open-source-investigations/) et [GIJN](https://gijn.org/fr/histoires/francais-outils-enqueter/) — références méthodologiques sur la conservation et le recours aux archives. Un lien d'archive seul ne prouve ni l'auteur ni l'intégrité de la publication d'origine.
- Python 3, hors ligne : `python scripts/file_archives.py urls.csv journal.csv` écrit la file en CSV sur stdout. Par défaut, le script ne soumet rien. Il ne vérifie pas la confidentialité du contenu distant et le mode hors ligne ne modifie aucun registre.

## Soumissions Wayback SPN2

- [Documentation publique SPN2](https://archive.org/details/spn-2-public-api-page-docs), [copie du brouillon](https://gist.github.com/pedronavf/cab59e66387290467fcd84d2245455a8) et [conditions Internet Archive](https://archive.org/about/terms). POST `https://web.archive.org/save`, paramètre `url`, puis lecture du statut via `GET /save/status/{job_id}`, format JSON. Le compte et ses [clés S3](https://archive.org/account/s3.php) sont nécessaires. Vérifier les conditions et le quota de son compte avant utilisation.
- Sous Linux ou macOS avec Python 3, configurer localement `VCFJ_IA_ACCESS_KEY` et `VCFJ_IA_SECRET_KEY`. Exemple : `python3 scripts/file_archives.py urls.csv wayback.csv --wayback --etapes 30`. Une étape correspond à une soumission ou à une lecture du statut. Sans `--wayback`, la file est préparée hors ligne. Pour une simple liste, la convertir vers le modèle CSV puis autoriser chaque ligne après examen. Une seule tâche Wayback est suivie à la fois par journal.
- L'intervalle local est au minimum de 30 secondes. L'augmenter si le prestataire l'exige. Un 429 reporte la prochaine tentative selon Retry-After (ou l'intervalle local en son absence) et arrête l'exécution. En cas de réponse ambiguë après le POST, contrôler l'historique avant toute nouvelle requête. [Incident de soumission SPN2](https://github.com/internetarchive/wayback/issues/297).
- La soumission transmet l'URL à un prestataire public et peut créer une capture publique. Vérifier aussi les redirections connues et les paramètres de l'URL avant de l'approuver. Ne pas utiliser de matériaux sous embargo ou d'URL avec des jetons d'accès. Examiner le rendu de toute capture rapportée par le prestataire.
- Pour archive.today, traiter les entrées manuellement uniquement quand les modalités applicables le permettent. L'interface automatisée de soumission n'a pas été établie.

## Consigner une capture locale existante

Exporter par exemple une page en HTML ou PDF avec un outil autorisé et vérifier le rendu. Placer le fichier dans le dossier du journal, ou dans un sous-dossier. Indiquer l’URL dans le CSV d’entrée puis lancer, depuis le dossier du skill :

```sh
python3 scripts/file_archives.py urls.csv dossier/journal.csv \
  --copie-locale dossier/page.pdf --url https://example.org/article \
  --capture-utc 2026-12-07T10:30:00+01:00
```

Le mode local consigne le chemin relatif, le SHA-256 et la date de capture déclarée, convertie en UTC. Il n’effectue aucune requête réseau. Il écrit l’état terminal `copie-locale` ; résoudre d’abord tout envoi Wayback incertain ou en cours. Conserver la capture et le journal ensemble. L’empreinte porte sur les octets du fichier fourni. Conserver à part l’outil et sa version, le contexte de collecte et la vérification du passage visé.

Pour une pièce confidentielle, tenir un lot et un journal locaux à accès restreint. Réserver la mention `publique-autorisee` aux URL autorisées à être transmises. Le mode local accepte une ligne portant `non` dans la colonne `autorisation`.

Après une copie de sauvegarde ou un transfert entre journalistes, vérifier le lot hors ligne :

```sh
python3 scripts/file_archives.py dossier/journal.csv --verifier-copies
```

Le rapport JSON indique l’état de chaque entrée locale du journal et renvoie le code de sortie 1 si une copie manque, diffère ou ne peut pas être contrôlée. Un rapport `"copies": []` signifie qu’aucune preuve locale n’est répertoriée. La vérification lit le journal et les fichiers existants. Elle compare l’empreinte au journal et suppose que ce dernier a été conservé de façon fiable.

## Rechercher une capture existante

L’[API Wayback Availability](https://archive.org/help/wayback_api.php) répond en JSON à un GET sur `https://archive.org/wayback/available`. Le script cherche la capture que le service signale comme la plus proche de la date demandée. Elle peut être antérieure ou postérieure à cette date. Une réponse vide signifie qu’aucune capture n’a été signalée par cette requête. En cas de limitation ou d’erreur HTTP, arrêter les requêtes et suivre les indications du service.

Conserver les deux scripts du dossier `scripts/` ensemble. Exemple testé le 7 décembre 2026 avec la requête publique suivante :

```sh
python3 scripts/chercher_capture.py --url-publique-autorisee https://example.org/ --date 2020-01-01
```

Le service a signalé une capture du 31 décembre 2019 à 07:15:56 UTC. Le script renvoie un lien en HTTPS et l’état `capture-a-controler`. Comparer l’URL, la date et le passage visible avant de citer cette capture. La recherche transmet l’URL au service, sans clé, soumission d’une nouvelle capture ou modification du journal. N’utiliser que des URL dont cette transmission est autorisée.
