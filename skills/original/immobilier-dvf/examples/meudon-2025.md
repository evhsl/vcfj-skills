# Meudon en 2025 : regrouper les mutations avant de calculer les prix

Contrôle effectué le 7 décembre 2026 à partir des [DVF géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/), dérivé documenté des données DGFiP. Code INSEE `92048`. Période du 1er janvier au 31 décembre 2025, bornes incluses. Le fichier départemental couvre les Hauts-de-Seine.

| Étape | Effectif |
| --- | ---: |
| Lignes observées à Meudon dans la période | 1 620 |
| Identifiants de mutation distincts | 645 |
| Mutations écartées car l’identifiant figure sur plusieurs lignes dans le fichier | 455 |
| Mutations restantes écartées selon la nature ou le type de local | 151 |
| Mutations restantes écartées selon le nombre de lots | 15 |
| Mutations restantes écartées pour prix ou surface absents ou non positifs | 0 |
| Mutations retenues | 24 |

La règle, volontairement restrictive, retient les mutations de nature « Vente » et de type « Appartement », avec une seule ligne dans le fichier, zéro ou un lot déclaré et un prix ainsi qu’une surface positifs. Le calcul du prix au m² divise la valeur foncière par la surface réelle du bâti pour chaque mutation retenue, puis calcule la médiane des ratios. Le premier et le troisième quartile utilisent une interpolation linéaire inclusive.

Dans ce sous-ensemble, le prix médian est de **205 000 €** et le prix médian au m² de **5 595,57 €**, avec un intervalle interquartile de **4 787,50 à 6 186,21 €/m²**. Les 24 ventes sélectionnées ne décrivent pas l’ensemble du marché des appartements. Le filtre écarte notamment des ventes avec dépendances ou plusieurs locaux. Les lignes absentes du fichier départemental restent hors contrôle, y compris d’éventuels éléments d’une mutation situés hors du département.

## Reproduire

Depuis le dossier du skill, télécharger le fichier et lancer le script local :

```sh
curl -fLSs 'https://files.data.gouv.fr/geo-dvf/latest/csv/2025/departements/92.csv.gz' -o 92-2025.csv.gz
sha256sum 92-2025.csv.gz
python3 scripts/agreger_dvf.py 92-2025.csv.gz \
  --commune 92048 --debut 2025-01-01 --fin 2025-12-31 --type Appartement
```

SHA-256 de l’extrait compressé analysé : `9d555ba6f36c9b96c1fd2df2540c0187352c7e0d6ca7be35a96c420f714ac1fc`. Le lien `latest` peut être renouvelé. Conserver l’extrait brut analysé et sa date de téléchargement. Les identifiants de mutation servent à grouper les lignes au sein d’une livraison. Pour éviter de compter plusieurs fois le même acte, ne pas concaténer différentes livraisons d’un même millésime.

Le script produit uniquement des agrégats. Avant réutilisation, consulter les [conditions de diffusion DGFiP](https://www.data.gouv.fr/datasets/donnees-de-valeurs-foncieres).

## Dans un rayon de 1 km autour de l’hôtel de ville

La [Ville de Meudon](https://data.meudon.fr/explore/dataset/services-municipaux/) publie le point `48.812255, 2.239880` pour l’hôtel de ville. Sur le même fichier :

```sh
python3 scripts/agreger_dvf.py 92-2025.csv.gz \
  --commune 92048 --debut 2025-01-01 --fin 2025-12-31 --type Appartement \
  --centre 48.812255 2.239880 --rayon-m 1000
```

Le filtre porte ici sur l’intersection du rayon et du code commune. Sur les 24 ventes déjà retenues, six se trouvent hors du rayon. Aucune des 24 n’a de coordonnées absentes ou invalides. Les **18 ventes** restantes ont un prix médian de **200 000 €** et un prix médian au m² de **5 272,32 €**. Le calcul utilise les coordonnées WGS84 du centre cadastral de chaque parcelle, avec une distance sphérique approximative. Contrôler les cas proches de la limite si leur inclusion change l’analyse. Les résultats décrivent les ventes retenues par les filtres de l’exemple.
