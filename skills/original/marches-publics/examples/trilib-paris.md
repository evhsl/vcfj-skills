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

## Calculer après rapprochement

Depuis le dossier du skill, exécuter :

```sh
python3 scripts/concentration.py examples/trilib-plafonds.csv
```

Le [CSV réconcilié](trilib-plafonds.csv) reprend les deux lots et les SIREN des titulaires d’après l’avis d’attribution. Le rapport donne 250 M€ de plafonds sur deux lots. La part des cinq premiers atteint mécaniquement 100 % avec deux titulaires. Cet exemple vérifie le calcul sur une seule procédure.

Pour une enquête plus large, fournir un CSV UTF‑8 séparé par des points-virgules, regroupant des plafonds en euros comparables dans un périmètre explicite. Remplir `acheteur_siret`, `lot_valide`, `plafond_eur` (point décimal), `attribution` et `source`. Pour une attribution `unique`, renseigner `titulaire_siren`. Pour un `groupement` ou un titulaire `inconnu`, laisser le SIREN vide. Écarter en amont les montants de nature inconnue ou ceux qui relèvent d’un plafond commun à plusieurs lots et ne peuvent pas être ventilés. Conserver ces exclusions dans le relevé d’enquête.

Les répétitions concordantes sur la clé acheteur–lot comptent pour un seul lot. Les versions incompatibles interrompent le calcul pour arbitrage. Le rapport distingue le total ventilé par titulaire, le plafond non ventilé et les parts des cinq premiers sur les deux dénominateurs. Ces parts mesurent la répartition des plafonds retenus.

La colonne facultative `annee_notification` active la ventilation annuelle. Si elle est présente, renseigner l’année pour chaque lot, à partir de la date de notification retenue dans le rapprochement. Le rapport indique les années observées, les lots et plafonds par année pour chaque SIREN, et les titulaires actifs sur au moins deux années distinctes. Les groupements et titulaires inconnus restent non attribués. Vérifier la couverture des exercices avant de comparer ces séries et conserver un périmètre d’acheteurs stable. Sur TRILIB, les deux notifications datent de 2025 et aucun titulaire récurrent n’est observable à l’échelle de cette seule procédure.
