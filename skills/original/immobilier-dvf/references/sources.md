- [DVF, DGFiP](https://www.data.gouv.fr/datasets/donnees-de-valeurs-foncieres) — fichiers et conditions de réutilisation. La fenêtre est glissante ; vérifier millésime, dates extrêmes et territoires exclus (notamment Alsace-Moselle et Mayotte selon la fiche). Suivre les liens de ressources et documenter leurs licences.
- [Explorateur DVF](https://explore.data.gouv.fr/fr/immobilier?onglet=faq) — consultation d'un échantillon et limites. Pour le rayon, utiliser uniquement les coordonnées documentées ou faire le travail localement dans QGIS avec des données géographiques publiques.
- Préférer un export partitionné à un enchaînement de requêtes, vérifier la documentation des dérivés pour les clés et géométries, et garder le millésime brut.

## Filtrer par rayon dans le script local

Sur un CSV DVF géolocalisé ou sa version `.csv.gz`, ajouter `--centre LAT LON --rayon-m METRES`. Les colonnes `latitude` et `longitude` du fichier doivent être en WGS84. La [documentation du producteur](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/) les définit comme les coordonnées du centre de parcelle. La distance de Haversine est calculée en mètres. Le rayon est inclusif et s’applique après les vérifications sur la mutation. Les exclusions géographiques comptent les ventes autrement admissibles.

Le centre est fourni par l’utilisateur ou relevé auprès d’une source géographique, dont l’adresse et la précision doivent être consignées. Si `--commune` est également fourni, le rayon est intersecté avec cette commune. Sans `--commune`, l’analyse porte sur le rayon dans les limites du fichier fourni. Choisir une partition couvrant toutes les communes visées et vérifier les limites départementales. Le script ne géocode pas d’adresse.
