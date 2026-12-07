## File d'entrée

CSV avec colonnes `url,autorisation`. Inscrire `publique-autorisee` seulement après contrôle de la page, de ses paramètres et des conditions de transmission. Une recapture délibérée exige un nouveau lot et un journal distinct.

## Journal append-only par lot

Colonnes CSV obligatoires `url,etat,reessayer_apres_utc`. États : `a-verifier` pour une tentative dont l'issue est inconnue, `a-reessayer` après erreur temporaire, `capture-verifiee`, `refusee` ou `copie-locale` pour clore l'URL. Horodatage UTC ISO 8601 avec décalage explicite pour les reprises temporaires. Ajouter les colonnes `tentative_utc,prestataire,http,url_archive,capture_utc,preuve,sha256,limite`. Réutiliser exactement l'URL présente dans la file. Écrire la ligne `a-verifier` avant une soumission et conserver une seule file active par lot. Remplacer l'état en ajoutant une ligne, sans effacer l'historique.
