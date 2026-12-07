## File d'entrée

CSV avec colonnes `url,autorisation`. Inscrire `publique-autorisee` seulement après contrôle de la page, de ses paramètres et des conditions de transmission. Une recapture délibérée exige un nouveau lot et un journal distinct.

## Journal append-only par lot

Colonnes CSV obligatoires `url,etat,reessayer_apres_utc`. États : `a-verifier` pour une tentative dont l'issue est inconnue, `a-reessayer` après erreur temporaire, `capture-verifiee`, `refusee` ou `copie-locale` pour clore l'URL. Horodatage UTC ISO 8601 avec décalage explicite pour les reprises temporaires. Ajouter les colonnes `tentative_utc,prestataire,http,url_archive,capture_utc,preuve,sha256,limite`. Réutiliser exactement l'URL présente dans la file. Écrire la ligne `a-verifier` avant une soumission et conserver une seule file active par lot. Remplacer l'état en ajoutant une ligne, sans effacer l'historique.

## Journal pour le mode Wayback

Créer un journal distinct par lot, avec l'en-tête exact ci-dessous, ou laisser le script créer le fichier. Les états supplémentaires sont `soumise` (tâche enregistrée), `capture-a-controler` (URL rapportée par Wayback) et `echec-prestataire` (échec déclaré). Renseigner une nouvelle ligne `capture-verifiee` après comparaison du rendu avec la preuve attendue. Pour une soumission incertaine, vérifier l'historique du compte et les captures disponibles. Ajouter une ligne `a-reessayer` uniquement après avoir établi que la tentative peut être relancée.

```csv
url,etat,reessayer_apres_utc,tentative_utc,prestataire,http,url_archive,capture_utc,preuve,sha256,limite,job_id
```
