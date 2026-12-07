# LME à Trith-Saint-Léger

Étude de cas arrêtée au 7 décembre 2026. **Question de départ** : quelle société exploite l’aciérie citée dans la question parlementaire de 2022 et que permettent de vérifier les registres publics ?

## Société, établissements et exploitation

| Objet | Statut | Pièce et repère |
| --- | --- | --- |
| Laminés Marchands Européens – LME, SIREN `568801013` | Unité légale active, SAS, activité principale de sidérurgie. Sirene indique le 1er janvier 1956 pour la création de l’unité légale. Le RNE indique une immatriculation le 20 août 1956. Ces dates ne datent pas la construction de l’usine. | [Annuaire des entreprises](https://annuaire-entreprises.data.gouv.fr/entreprise/568801013) et [attestation RNE, p. 1](https://data.inpi.fr/export/companies?format=pdf&ids=%5B568801013%5D) |
| Siège et établissement principal, SIRET `56880101300018` | Le SIRET et l’adresse du 2 rue Émile Zola correspondent à l’aciérie et au laminoir référencés dans Géorisques sous le code AIOT `0007000851`. La fiche ICPE indique un site en exploitation avec titre. | [RNE, p. 3](https://data.inpi.fr/export/companies?format=pdf&ids=%5B568801013%5D) et [Géorisques](https://www.georisques.gouv.fr/risques/installations/donnees/details/0007000851) |
| Établissement secondaire, SIRET `56880101300026` | Établissement du lieu-dit L’Étang, fermé le 16 juin 2017 selon Sirene et le RNE. Cette fermeture porte sur ce SIRET. | [Établissement secondaire dans Sirene](https://annuaire-entreprises.data.gouv.fr/etablissement/56880101300026) et [RNE, p. 3–4](https://data.inpi.fr/export/companies?format=pdf&ids=%5B568801013%5D) |
| Mandataires | L’attestation du 7 décembre 2026 mentionne Antonio Beltrame comme président du conseil d’administration et Carlo Beltrame comme directeur général et administrateur. Les qualités sont celles enregistrées dans la pièce. | [RNE, p. 1–2](https://data.inpi.fr/export/companies?format=pdf&ids=%5B568801013%5D) |

## Relations entre sociétés

- **Absorption établie.** Le BODACC du 21 novembre 2013 publie le *projet* d’absorption de LME Trith (SIREN `444642946`) par LME (SIREN `568801013`). L’observation RNE n° 28, inscrite le 4 mars 2014, mentionne ensuite l’approbation du traité le 30 décembre 2013 avec effet rétroactif au 1er janvier 2013. Conserver ces trois catégories de dates dans la chronologie. [BODACC A, annonce n° 623](https://www.bodacc.fr/telechargements/COMMERCIALES/PDF/A/BODACC-A_20130224_0001_p000.pdf#page=48) · [RNE, p. 4](https://data.inpi.fr/export/companies?format=pdf&ids=%5B568801013%5D)
- **Rattachement au groupe documenté.** La DREAL présente LME comme relevant du groupe italien Beltrame. Le groupe présente lui-même LME et le site français dans sa documentation. Les pièces consultées ne précisent pas la chaîne actuelle de détention ni le pourcentage détenu par chaque entité. [Rapport DREAL, p. 2](https://georisques.gouv.fr/webappReport/ws/installations/inspection/evLb1cGvoVcSUhAg3ayHIMYt49VA7agU#page=2) · [Documentation du groupe](https://gruppobeltrame.com/download/)

## Comptes et annonces

| Exercice clos | Parution BODACC | Pièce vérifiée |
| --- | --- | --- |
| 31 décembre 2024 | 8 juillet 2026 | [Annonce C202601281378](https://www.bodacc.fr/pages/annonces-commerciales-detail/?q.id=id:C202601281378) |
| 31 décembre 2025 | 17 juillet 2026 | [Annonce C202601341211](https://www.bodacc.fr/pages/annonces-commerciales-detail/?q.id=id:C202601341211) |

La requête dans l’API officielle de la DILA a confirmé les deux notices et leur type « Comptes annuels et rapports ». Les états financiers complets n’ont pas été contrôlés pour cette fiche. Aucun montant ni calcul de variation n’est repris. Pour reproduire la vérification des notices, ouvrir l’[API officielle BODACC](https://bodacc-datadila.opendatasoft.com/explore/dataset/annonces-commerciales/api/), appliquer le filtre `registre='568801013'`, puis relever `id`, `dateparution` et la date de clôture dans `depot`.

## Portée pour une enquête

La [question parlementaire de septembre 2022](https://questions.assemblee-nationale.fr/q16/16-1371QE.htm) documente une inquiétude formulée par son auteur. Le statut administratif du site se vérifie dans Géorisques et ses rapports d’inspection. Pour reconstituer des arrêts temporaires, des baisses de production ou des changements d’effectifs, rechercher des pièces datées sur chacun de ces événements. Ce cas ne documente pas une ouverture industrielle.
