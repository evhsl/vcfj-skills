- [API data.gouv.fr, jeux de données](https://guides.data.gouv.fr/guide-data.gouv.fr/readme-1/reference/datasets) — catalogue REST, lecture publique, JSON, pagination, ressources dont les formats et licences varient. Base documentée /api/1/ ; utiliser le lien ressource de la fiche. Pour des exports massifs, préférer le téléchargement à une série de requêtes.
- [Métadonnées INSEE](https://www.data.gouv.fr/dataservices/api-metadonnees-1) — chercher la nomenclature et le millésime ; vérifier les modalités d'accès de chaque API dans sa fiche, ou télécharger depuis la publication.
- [Eurostat, API Statistics et SDMX](https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-introduction) — API publiques, formats selon service dont JSON-stat et SDMX ; filtrer dimensions et codes, archiver l'extrait daté pour reproduire une analyse après révision.
- Portails locaux : relever licence, provenance et éventuels quotas fiche par fiche. Lorsque la limite n'est pas publiée, préférer les exports, ralentir sur 429 et suivre Retry-After. Aucun service payant requis. Pour CSV/JSON, Python standard suffit ; pour tableurs, LibreOffice permet une inspection locale.
- [Guide GIJN du journalisme de données](https://gijn.org/resource/data-journalism-the-gijn-collection/) — méthodes de collecte, de préparation et de contrôle en rédaction.

## Exemple reproductible : communes d’outre-mer du COG 2026

Depuis le dossier du skill, avec Python 3 et curl :

```sh
python3 scripts/donnees_ouvertes.py chercher "code officiel geographique" > recherche.json
curl --fail --location --max-time 60 \
  'https://www.insee.fr/fr/statistiques/fichier/8740222/v_commune_comer_2026.csv' \
  --output communes.csv
python3 scripts/donnees_ouvertes.py profiler communes.csv --cle COM_COMER > profil.json
```

L’export de recherche restitue la page interrogée, la licence déclarée, l’organisation et les ressources. Chercher le jeu Insee `58c984b088ee386cdb1261f3` si l’ordre du catalogue change. La ressource exacte est `f47969be-310d-4871-b6c4-6005dbf46a00` dans la [fiche du Code officiel géographique](https://www.data.gouv.fr/datasets/code-officiel-geographique-1). L’Insee décrit ce fichier comme la liste des communes des collectivités et territoires français d’outre-mer au 1er janvier 2026. Vérifier la définition de `NATURE_ZONAGE` avant tout agrégat territorial.

Contrôle effectué le 7 décembre 2026 : 8 012 octets, 95 lignes régulières, aucune ligne irrégulière ni clé `COM_COMER` incomplète ou répétée. SHA-256 `9ca82ec1104c9a2307ad368ab40e47afa801137845901ca844bb700dc8d7c9d8`. Ce résultat décrit le fichier collecté. La présence d’une ligne dans le CSV ne suffit pas à en faire une commune comparable au sens statistique.

Le profil CSV travaille hors ligne avec un séparateur et un encodage explicites (`--separateur ';'`, `--encodage` si nécessaire). Il conserve les codes sous forme textuelle et compte les chaînes vides ou composées d’espaces. Les valeurs sentinelles comme `NA`, les types, la portée géographique et les ruptures entre millésimes se vérifient avec le dictionnaire du producteur. Une clé de plusieurs colonnes se passe avec `--cle colonne1 colonne2`. La mémoire utilisée pour les doublons croît avec le nombre de clés distinctes.

## Consigner la provenance d’un fichier local

Après avoir téléchargé un fichier depuis la ressource déclarée, conserver la fiche, le fichier brut et le manifeste dans le dossier d’enquête :

```sh
python3 scripts/donnees_ouvertes.py tracer communes.csv \
  --jeu 58c984b088ee386cdb1261f3 \
  --ressource f47969be-310d-4871-b6c4-6005dbf46a00 > provenance.json
```

La commande consulte la [fiche du jeu via l’API de data.gouv.fr](https://guides.data.gouv.fr/api-de-data.gouv.fr/reference/datasets), vérifie que l’identifiant de ressource figure dans la fiche et calcule le SHA-256 du fichier local. L’empreinte déclarée dans le catalogue est comparée lorsqu’elle a un format SHA-1, SHA-256 ou SHA-512 reconnu. En cas d’écart, le manifeste indique `different` et la commande renvoie le code de sortie 1. Sans empreinte exploitable, elle indique `non-verifiable`. Dans ce cas, conserver le relevé du téléchargement pour établir le lien avec la source : l’empreinte locale identifie le fichier analysé.
