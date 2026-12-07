# TRILIB à Paris : quatre lignes DECP et deux lots attribués

Vérification effectuée le 7 décembre 2026. **Périmètre** : les deux lots de la procédure TRILIB notifiés le 18 mars 2025 par la Ville de Paris (SIRET `21750001600019`).

## Relevé des lignes

| Lot | Identifiant DECP | Source amont indiquée | SIRET du titulaire indiqué | Montant déclaré | Durée déclarée |
| --- | --- | --- | --- | ---: | ---: |
| 1 | 2025S01581 | ATEXO | 77815194401229 | 50 M€ | 72 mois |
| 1 | 2025S015810000 | AIFE_VILLE-DE-PARIS | 77815194401229 | 50 M€ | 91 mois |
| 2 | 2025S01582 | ATEXO | 41302718641302 | 200 M€ | 72 mois |
| 2 | 2025S015820000 | AIFE_VILLE-DE-PARIS | 53375321600068 | 200 M€ | 84 mois |

Requêter les [DECP du ministère](https://data.economie.gouv.fr/explore/assets/decp-2022-marches-valides/) en filtrant par SIRET acheteur, puis relever les quatre identifiants. Conserver en particulier les champs `source`, `datepublicationdonnees`, `titulaire_id_1`, `dureemois` et `montant`. Les enregistrements ATEXO affichent une publication des données le 23 mars 2025. Les lignes AIFE affichent le 26 octobre 2026.

## Contrôle par l’avis d’attribution

L’[avis BOAMP n° 25-30809](https://www.boamp.fr/pages/avis/?q=idweb:25-30809), publié le 20 mars 2025, contient les références longues dans les résultats. Le lot 1 est attribué à **Sulo France**, avec un plafond de 50 M€ et une offre reçue. Le lot 2 est attribué à **Polyceja**, avec un plafond de 200 M€ et deux offres reçues. Pour le lot 2, l’avis indique le SIRET `53375321600027`, différent du SIRET de la ligne AIFE, mais appartenant au même SIREN `533753216`. La ligne ATEXO indique un autre SIREN, `413027186`. Conserver cette divergence dans le relevé et attribuer le lot à Polyceja **selon l’avis**.

Le rapprochement des lignes courtes avec les références longues est propre à ce dossier. Il s’appuie sur l’acheteur, l’intitulé et l’objet du lot, la date de notification, le montant et les références longues de l’avis. Il ne justifie pas une règle générique de suppression des zéros finaux. Les durées déclarées divergent et ne sont pas arbitrées ici.

**Résultat sur ce périmètre** : l’addition brute des quatre lignes donne 500 M€. L’avis établit deux lots et un **plafond total de 250 M€** pour la procédure. Les paiements effectifs ne figurent pas dans ces pièces.

## Reproduire les requêtes

```sh
curl --compressed -fsSG 'https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/decp-2022-marches-valides/records' \
  --data-urlencode "where=acheteur_id='21750001600019' and id in ('2025S01581','2025S015810000','2025S01582','2025S015820000')" \
  --data 'limit=20' -o trilib-decp.json

curl --compressed -fsSG 'https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records' \
  --data-urlencode "where=idweb='25-30809'" --data 'limit=1' -o trilib-boamp.json
```

Dans la réponse BOAMP, `donnees` contient le formulaire eForms sérialisé en JSON. Consulter le résultat de l’avis, les références des contrats et les organisations lauréates. Les deux exports sont vivants : conserver l’extrait daté si le rapprochement sert à une publication.
