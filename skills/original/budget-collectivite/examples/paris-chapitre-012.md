# Paris, charges de personnel du budget principal en 2023 et 2024

Contrôle effectué le 7 décembre 2026. **Périmètre comptable** : dépenses de fonctionnement du budget principal de la Ville de Paris, chapitre 012 hors chapitres 016 et 017, tableau « Balance générale – dépenses », II D1, tome 1 des comptes administratifs. Les budgets annexes sont exclus. Les montants sont nominaux. Le poste porte le même code et le même intitulé aux deux exercices. Les éventuels transferts de charges au sein du poste n’ont pas été retraités.

| Exercice | Crédits ouverts | Mandats émis | Charges rattachées | Restes à réaliser | Crédits sans emploi |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 2 637 500 847,42 € | 2 599 284 112,12 € | 272 906,84 € | 3 871,06 € | 37 939 957,40 € |
| 2024 | 2 789 608 130,02 € | 2 762 403 232,69 € | 328 019,99 € | 6 315,17 € | 26 870 562,17 € |

Sources : [CA 2023, tome 1, p. 25 imprimée / p. 27 PDF](https://cdn.paris.fr/paris/2024/07/03/ca-2023-budget-general-compte-sur-chiffres-et-annexes-tome-1-e0HP.pdf#page=27) et [CA 2024, tome 1, p. 26 imprimée / p. 28 PDF](https://cdn.paris.fr/paris/2025/06/25/ca-bg-2024-tome-1-lBAL.pdf#page=28).

Les **mandats émis** augmentent de **163,12 M€ (+6,28 %)**. Ils représentent 98,55 % des crédits ouverts en 2023 et 99,02 % en 2024. Les crédits ouverts agrègent les autorisations indiquées dans l’en-tête du compte administratif, dont le budget primitif, le budget supplémentaire et les décisions modificatives. Le ratio compare les mandats à cette enveloppe finale, avant prise en compte des rattachements et des restes à réaliser. Pour chaque exercice, l’équation suivante se vérifie au centime : crédits ouverts − mandats − charges rattachées − restes à réaliser = crédits sans emploi.

Cette lecture porte sur un chapitre budgétaire précis. Pour publier un chiffre sur la masse salariale totale de la Ville ou sur les effets d’une politique de recrutement, il faut vérifier le périmètre de l’indicateur, les autres chapitres et les éventuels transferts.

## Reproduire

Télécharger les PDF depuis les liens ci-dessus. Pour les fichiers nommés `2023.pdf` et `2024.pdf` :

```sh
pdftotext -layout -f 27 -l 27 2023.pdf 2023.txt
pdftotext -layout -f 28 -l 28 2024.pdf 2024.txt
rg 'Charges de personnel et frais assimilés' 2023.txt 2024.txt
```

[CSV des valeurs relevées](paris-chapitre-012.csv) : séparateur point-virgule, valeurs en euros avec point décimal et code chapitre à lire comme texte. Calculer en décimal exact puis arrondir uniquement à l’affichage.

| Document téléchargé | SHA-256 |
| --- | --- |
| CA 2023, tome 1 | f1d2182860911074e4cb2955f052a9265f1a85485257ebe3c47e52c226ed73d5 |
| CA 2024, tome 1 | e0559519bafcecefdb323110f4b10d1687725633b7171cbcee4227860834465c |

### Vérifier le CSV avec le script local

Depuis le dossier du skill, exécuter :

```sh
python3 scripts/comparer_comptes.py examples/paris-chapitre-012.csv \
  --chapitre 012 --base 2023 --compare 2024
```

Le rapport JSON indique la page PDF, les montants en euros, l’écart de réconciliation et le ratio mandats sur crédits pour chaque exercice. Si un exercice présente un écart comptable, la variation est laissée vide et la commande renvoie le code 1. Une base nulle ou négative permet de calculer la variation en euros. Le pourcentage reste indisponible.

Ce contrôle s’applique aux relevés construits avec les colonnes de cet exemple et le même sens comptable. Pour chaque chapitre et exercice, utiliser une seule ligne, saisir les montants en euros avec un point décimal et vérifier le périmètre dans les PDF avant la comparaison.

Pour analyser plusieurs chapitres d’un même relevé, répéter l’option `--chapitre`. Le rapport retourne les chapitres dans l’ordre demandé. Il conserve les variations vérifiées lorsqu’un autre chapitre présente un écart ou un exercice manquant. Dans les deux cas, la commande renvoie le code 1. Les erreurs de structure du CSV et les lignes dupliquées interrompent l’analyse.
