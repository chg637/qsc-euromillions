# Chantier 5 : repli du moteur, proxy UK ou dernière table R7 gelée

Script : `tools/validation_repli.py` (numpy, hors pipeline, déterministe, aucun tirage aléatoire, environ 4 min). Sortie : `validation_repli.json`.
Données : `euromillions_MASTER.csv` et `euromillions_PRIZES.csv` uniquement, aucune source nouvelle.

## Constat

Quand l'estimation R7 du run échoue (fichier de gagnants absent ou trop court), le moteur retombait sur le proxy UK Lotto. Le chantier 1 a montré que ce proxy n'a aucune valeur prédictive sur l'EuroMillions. Ce chantier mesure ce que vaut, à la place, une table R7 gelée dans le dépôt, et jusqu'à quel âge elle reste utile.

## Mesuré, hors échantillon

Table estimée sur les tirages d'avant l'année F (code de production, `fit_numbers` et `fit_stars`), puis gelée et évaluée sur l'année F+k, pour F de 2014 à 2025. R² hors échantillon contre la moyenne d'entraînement (1 = parfait, 0 = pas mieux qu'une constante).

| Âge de la table | Numéros, R² table gelée | Numéros, R² proxy UK | Étoiles, R² table gelée | Étoiles, R² proxy UK |
|---|---|---|---|---|
| 0 an | 0,561 | -2,84 | 0,385 | -0,30 |
| 1 an | 0,553 | -2,85 | 0,389 | -0,33 |
| 2 ans | 0,549 | -2,82 | 0,386 | -0,34 |
| 3 ans | 0,524 | -2,95 | 0,383 | -0,34 |
| 5 ans | 0,528 | -2,83 | 0,351 | -0,41 |
| 8 ans | 0,508 | -3,12 | n.d. | n.d. |
| 10 ans | 0,468 | -4,14 | n.d. | n.d. |

Une table gelée perd environ 0,01 de R² par an sur les numéros et reste à 0,5 après 8 ans. Le proxy UK est pire qu'une constante à tous les âges, pour les numéros comme pour les étoiles. Les âges élevés reposent sur peu de tables et de tirages (98 tirages à 11 ans) : à lire comme un ordre de grandeur.

## Mesuré, effet sur les grilles du moteur

On construit l'univers impopulaire (les 10 % de grilles les moins jouées) avec trois tables : la table gelée à l'âge k, le proxy UK, et une table fraîche. On les juge toutes avec la table fraîche (estimée sur tout ce qui précède l'année de test). Popularité moyenne des grilles de l'univers (1 = grille moyenne, plus bas = mieux) :

| Âge | Univers table gelée | Univers proxy UK | Univers table fraîche | Avantage conservé, gelée | Avantage conservé, proxy UK |
|---|---|---|---|---|---|
| 1 an | 0,922 | 0,932 | 0,922 | 99,6 % | 86,5 % |
| 3 ans | 0,923 | 0,932 | 0,922 | 99,0 % | 87,0 % |
| 5 ans | 0,924 | 0,932 | 0,922 | 98,1 % | 87,2 % |

L'écart est modeste sur les grilles : le proxy UK garde quand même 86 à 87 % de l'avantage, parce que les numéros bas et les dates sont réellement les plus joués. Le gain du repli gelé porte surtout sur les étoiles, sur les chiffres affichés (popularité, « joueurs attendus ») et sur le fait de ne plus dépendre d'un modèle sans valeur prédictive.

## Supposé

- La table fraîche sert de vérité de référence pour la dernière mesure. Elle est elle-même bruitée (le bruit est de l'ordre de ±0,03 par numéro).
- La table gelée n'est jamais écrite par le pipeline : un rafraîchissement est un acte volontaire (`tools/geler_table_r7.py`).
- Pour les étoiles, l'intercept de prédiction est recalé sur l'entraînement : on mesure le classement des étoiles, pas le niveau.

## Ce que change la PR

- `popularite_gelee.json` : table R7 complète (50 numéros, 12 étoiles), gagnants jusqu'au 2026-12-08, identique à `output/popularite.json` du run.
- `popularite.estimate` : si le fichier de gagnants manque ou est trop court, renvoie cette table (source « R7 gelée au 2026-12-08 (repli) »). Le proxy UK ne sert plus qu'en dernier recours, si la table gelée manque ou est illisible.
- `run_qsc.py` : `popularite.estimee` reste false dans ce cas, et deux clés sont ajoutées seulement alors (`repli_gele`, `gelee_jusqu_au`) ; texte du tableau de bord et du résumé adaptés. Sortie d'un run normal inchangée.
- `tools/geler_table_r7.py` (rafraîchir le repli) et `tools/validation_repli.py` (cette mesure).

## Limites

- Le repli ne se déclenche presque jamais en production : le fichier de gagnants est versionné et fait 1 600+ tirages. C'est une assurance, pas une amélioration de la sortie courante.
- Le Loto a le même type de repli (proxy propre à ce jeu) : non traité, il demande sa propre mesure.
- Aucun contrôle de péremption : une table gelée très ancienne est utilisée sans alerte autre que sa date dans la source. À 8 ans elle reste à R² 0,5.

## Recommandation

Fusionner. Rafraîchir `popularite_gelee.json` environ une fois par an avec `python3 tools/geler_table_r7.py`.

## Impact sur la sortie du moteur

Aucun sur un run normal : golden 4/4 inchangé, sans mise à jour des références.
