# Chantier 6 : repli du Loto, proxy ou dernière table gelée

Script : `tools/validation_repli_loto.py` (numpy, hors pipeline, déterministe, environ 2 min). Sortie : `validation_repli_loto.json`.
Données : `loto/loto_MASTER.csv` et `loto/loto_PRIZES.csv` uniquement. Même protocole que le chantier 5 (EuroMillions) : table estimée sur les tirages d'avant l'année F (code de production), gelée, évaluée sur l'année F+k, F de 2012 à 2025.

## Constat

Quand l'estimation du run échoue (fichier de gagnants absent ou trop court), le Loto retombait sur un proxy UK adapté à 1-49 et sur un proxy du numéro Chance. Contrairement à l'EuroMillions, ce proxy a une certaine valeur sur les numéros, mais il est mauvais sur la Chance.

## Mesuré, hors échantillon

R² hors échantillon contre la moyenne d'entraînement (0 = pas mieux qu'une constante).

| Âge de la table | Numéros, table gelée | Numéros, proxy | Chance, table gelée | Chance, proxy |
|---|---|---|---|---|
| 0 an | 0,598 | -0,50 | 0,929 | 0,352 |
| 1 an | 0,599 | -0,54 | 0,924 | 0,356 |
| 3 ans | 0,605 | -0,54 | 0,907 | 0,330 |
| 5 ans | 0,609 | -0,50 | 0,894 | 0,305 |
| 8 ans | 0,612 | -0,44 | n.d. | n.d. |
| 12 ans | 0,608 | -0,43 | n.d. | n.d. |

Sur les numéros, la table gelée ne vieillit pas de façon décelable jusqu'à 12 ans (R² entre 0,58 et 0,62), et le proxy est pire qu'une constante à tous les âges. Sur la Chance, la table gelée perd environ 0,01 de R² par an (0,93 à 0,89 en 5 ans) ; le proxy reste autour de 0,3 à 0,4. Les âges élevés reposent sur peu de tables (147 tirages à 14 ans pour les numéros, 147 à 6 ans pour la Chance).

## Mesuré, effet sur le moteur

Même méthode que le chantier 5 : l'univers (les 10 % de grilles les moins jouées ; les 3 numéros Chance les moins joués) est construit avec la table gelée, le proxy ou une table fraîche, puis jugé avec la table fraîche. Avantage conservé = (1 - x) / (1 - fraîche).

| Âge | Univers numéros, gelée | Univers numéros, proxy | Chance retenue, gelée | Chance retenue, proxy |
|---|---|---|---|---|
| 1 an | 99,7 % | 82,4 % | 100 % | 54,7 % |
| 3 ans | 99,4 % | 82,4 % | 100 % | 53,9 % |
| 5 ans | 99,1 % | 82,3 % | 100 % | 53,0 % |

Ici l'écart est net sur la Chance : le proxy ne garde que la moitié de l'avantage, parce qu'il surestime des numéros comme le 7 et sous-estime les moins joués. Sur les numéros l'écart est de 17 points.

## Supposé

- La table fraîche sert de référence ; elle est bruitée. Les échantillons de l'analyse moteur sont petits (7 tables pour les numéros à 0-1 an, 1 à 3 pour la Chance à 5 ans) : à lire comme un ordre de grandeur.
- L'intercept de prédiction est recalé sur l'entraînement : on mesure le classement, pas le niveau.
- Le Loto n'a pas, ici, de validation hors échantillon de sa table fraîche elle-même (équivalent du chantier 1) : les R² ci-dessus la mesurent indirectement (une table gelée de 0,60 est une borne basse de la table fraîche).

## Ce que change la PR

- `loto/popularite_gelee.json` : table complète (49 numéros, 10 Chance), gagnants jusqu'au 2026-12-09, identique à `loto/output/popularite.json`.
- `popularite_loto.estimate` : repli sur cette table (source « table gelée au 2026-12-09 (repli) ») ; le proxy ne sert plus qu'en dernier recours.
- `run_loto.py` : `estimee` reste false dans ce cas, `repli_gele` et `gelee_jusqu_au` apparaissent seulement alors ; textes adaptés. Sortie d'un run normal inchangée (golden 4/4).
- `tools/geler_table_loto.py` (rafraîchir le repli), `tools/validation_repli_loto.py`, 7 tests (126/126).

## Limites

- Le repli ne se déclenche presque jamais en production : le fichier de gagnants est versionné (2 845 tirages). C'est une assurance.
- Pas de contrôle de péremption autre que la date dans la source.

## Recommandation

Fusionner. Rafraîchir `loto/popularite_gelee.json` environ une fois par an avec `python3 tools/geler_table_loto.py`.

## Impact sur la sortie du moteur

Aucun sur un run normal : golden 4/4 inchangé, Loto 126/126, EuroMillions inchangé.
