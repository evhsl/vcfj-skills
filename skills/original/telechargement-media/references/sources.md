France • sources consultées le 7 décembre 2026.

- [Code de la propriété intellectuelle, L122-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006278911/) — vérifier le fondement de la reproduction et de la diffusion, ainsi que les conditions de la plateforme ; contrôler toute exception invoquée dans le code applicable.
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — outil optionnel (code source sous Unlicense, distributions avec licences tierces selon la version) pour médias dont le téléchargement est expressément permis ; pas de contournement. Pour un lien direct autorisé, le navigateur suffit.
- [FFprobe](https://ffmpeg.org/ffprobe.html) — outil local, sortie JSON, version et licence de la distribution à relever. Exemple sur un fichier local de confiance : `ffprobe -v error -show_format -show_streams -of json ./original.mp4`. Calcule l'empreinte avec `sha256sum ./original.mp4`.
- Aucun jeton requis pour un lien direct public. Pour une plateforme, vérifier ses conditions et limites propres ; un 429 impose d'attendre selon les indications du service.

## Collecte reproductible d'un fichier direct

Python 3 et FFprobe dans le PATH. Depuis le dossier du skill, exemple testé sur [un fichier Wikimedia Commons placé dans le domaine public par son auteur, Dvortygirl](https://commons.wikimedia.org/wiki/File:En-us-hello.ogg) :

```sh
python3 scripts/collecter_media.py \
  --media https://upload.wikimedia.org/wikipedia/commons/5/52/En-us-hello.ogg \
  --publication https://commons.wikimedia.org/wiki/File:En-us-hello.ogg \
  --autorisation 'Dvortygirl, mise à disposition dans le domaine public selon la fiche Wikimedia Commons' \
  --destination ./collecte-hello
```

Le dossier de destination doit être nouveau. Le manifeste JSON reprend les URL, la déclaration d'autorisation, l'heure UTC, le type MIME, la taille et le SHA-256, ainsi que les en-têtes HTTP et métadonnées multimédias disponibles. Vérifier séparément l'exactitude des métadonnées de la source. Pour déclarer la collecte complète, vérifier la présence du manifeste et l'empreinte de l'original. Les métadonnées incorporées peuvent être sensibles. Contrôler leur contenu avant de diffuser le manifeste.

Le collecteur est prévu pour un fichier HTTPS direct, sans redirection ni paramètres d'accès. Le contenu HTML, les playlists et le téléchargement à partir de pages de plateformes sont hors de son périmètre. Pour un lien redirigé, contrôler séparément la destination et l'autorisation, puis utiliser le lien direct confirmé. La taille maximale par défaut est de 128 Mio, modifiable via `--max-mio`.

Second cas réel vérifié : [Item Creation.webm, ONyerhovwo, CC0 1.0](https://commons.wikimedia.org/wiki/File:Item_Creation.webm). Le fichier direct a été collecté par le script. FFprobe a identifié les pistes VP9 et Opus et une seconde lecture du fichier a reproduit son SHA-256.
