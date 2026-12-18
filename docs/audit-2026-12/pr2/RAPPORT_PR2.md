# PR 2 : incertitude de R7 et du gain de partage du jackpot (analyse seule)

Aucun changement du moteur, du registre, des règles de mise, des workflows ni des tâches planifiées. Cette PR ajoute un script (`tools/incertitude_r7.py`) et ses sorties (`docs/audit-2026-12/pr2/`). Rien de ce qui suit n'a de lien avec la probabilité de gagner, qui reste inchangée : seul le partage du jackpot est en jeu.

## Recommandation

**Ne rien changer au moteur à la suite de cette analyse.** Les résultats confirment le choix actuel (univers de 33 paires, popularité d'affichage des numéros autour de 0,73 à 0,79) et ramènent l'enjeu à son ordre de grandeur réel.

- Le gain de partage du jackpot face à une grille uniforme vaut de **0,3 centime par grille (jackpot de 20 M€) à 6 centimes (jackpot de 200 M€)**, soit de 0,3 à 6,4 € par an sur 104 grilles et de 0,7 à 12,8 € sur 208 grilles. Contre une perte espérée de 0,5 à 1,9 € par grille, c'est un effet réel mais petit, à ne jamais présenter autrement.
- Passer de 17 à 33 paires coûte **0,03 centime par grille à 20 M€ et 0,65 centime à 200 M€** (intervalle à 95 % : 0,54 à 0,78). Cela fait au plus 1,4 € par an sur 208 grilles, pour deux fois moins de concentration sur l'étoile 12. Le choix de la v4.7 tient.
- La crainte d'une popularité des numéros « autour de 0,85 » (plateau mesuré par le statisticien) vient d'un changement d'unité : 0,85 est exprimé en W5/W2, pas en popularité de la grille. Converti, le même plateau vaut **0,73 [0,67 ; 0,79]**, ce qui retrouve le 0,739 du chantier 1. Cette conversion suppose que la normalisation par W2 du modèle est exacte ; si elle ne l'était pas, 0,85 reste la borne haute (estimateur E6), qui divise le gain par 1,4 environ.
- La dépendance entre numéros et étoiles existe dans les données (gamma estimé à +0,56 [0,39 ; 0,74]) et va dans le sens prudent : elle réduit le gain d'environ 5 % et le coût du 33 d'un quart. Elle ne le fait pas disparaître.

## Ce que chaque demande a produit

### 1. Bootstrap imbriqué, 2 000 réplications

À chaque réplique et pour chaque année de test (fenêtre croissante, comme `validation_r7.py`) : rééchantillonnage en blocs de 26 tirages consécutifs de l'entraînement, **ré-estimation complète de la table R7** (numéros et étoiles), évaluation sur un test rééchantillonné. Variante par tirages indépendants fournie (`incertitude_bloc0.*`), mêmes conclusions.

| Quantité | Point | Bootstrap imbriqué (blocs) |
|---|---|---|
| R2 hors échantillon, numéros | 0,554 | 0,515 [0,471 ; 0,550] |
| Pente de calibration, numéros | 0,953 | 0,904 [0,847 ; 0,962] |
| Calibration du décile le moins joué | 1,100 | 1,096 [1,033 ; 1,161] |
| Pente de calibration, étoiles | 0,845 | 0,816 [0,750 ; 0,880] |

Lecture : **la ré-estimation de la table élargit peu les intervalles**. Largeur par rapport à ceux publiés au chantier 1 : +8 % pour la pente des numéros (0,115 contre 0,106), +4 % pour le R2 des numéros, +5 % pour le décile bas. Pour la pente des étoiles, la largeur baisse de 18 % avec les blocs (0,130 contre 0,159) et monte de 16 % avec des tirages indépendants (0,185) : les blocs et les tirages indépendants ne s'accordent pas sur ce point, ce qui signale un intervalle d'étoiles peu précis, pas un résultat. Les conclusions qualitatives du chantier 1 tiennent.

**Le point réel se trouve au bord haut des intervalles de performance du R2 et de la pente des numéros** (0,554 contre un maximum de 0,550 ; 0,953 contre 0,962). C'est un biais connu de ce bootstrap : un échantillon rééchantillonné contient des tirages en double, donc moins d'information, donc des tables plus bruitées et un R2 hors échantillon plus bas. Il faut lire la largeur, pas la position ; l'intervalle « basique » (2 x point moins les percentiles) est donné dans les tables à titre de contrepoint. En conséquence, la pente des numéros ressort sous 1 dans ce bootstrap (0,904 [0,847 ; 0,962]) alors que l'intervalle publié contenait 1 : R7 surestime légèrement l'amplitude des écarts entre numéros, de 5 à 10 %, sans changer leur classement. La pente des étoiles est sous 1 dans les deux lectures (point 0,845), soit une surestimation de 15 à 20 %.

### 2. Validation chronologique des univers de 17 et de 33 paires, mêmes tirages

Le classement des paires vient de la table estimée sur le passé seul ; les deux univers sont évalués sur les mêmes 830 tirages de test (2019 à 2026). Popularité observée de la paire tirée, rapportée à la moyenne de toutes les paires :

| Groupe | Tirages | Popularité relative |
|---|---|---|
| 17 paires les moins jouées | 217 | 0,792 [0,781 ; 0,803] |
| paires 18 à 33 (ajoutées par le passage à 33) | 192 | 0,907 [0,890 ; 0,926] |
| 33 paires les moins jouées | 409 | 0,846 [0,835 ; 0,858] |
| 34 autres paires | 421 | 1,142 [1,130 ; 1,155] |

L'univers de 17 paires est moins populaire que celui de 33 dans 100 % des réplications. Les paires ajoutées restent nettement sous la moyenne (0,91), donc l'élargissement n'a pas dilué l'avantage jusqu'à zéro. Ce chiffre recoupe l'option 1 du chantier 2 (0,851 mesuré, 0,846 ici).

### 3. Intervalle de confiance du différentiel économique 17 contre 33

Coût du passage de 17 à 33 paires, en centimes par grille, estimateur E5, indépendance numéros/étoiles (gamma = 0) :

| Scénario | Centimes par grille | EUR/an (104 grilles) | EUR/an (208 grilles) |
|---|---|---|---|
| jackpot 20 M, ventes 18 M | 0,034 [0,028 ; 0,041] | 0,04 | 0,07 |
| jackpot 100 M, ventes 29 M | 0,268 [0,222 ; 0,320] | 0,28 | 0,56 |
| jackpot 150 M, ventes 33 M | 0,453 [0,375 ; 0,539] | 0,47 | 0,94 |
| jackpot 200 M, ventes 36 M | 0,653 [0,541 ; 0,778] | 0,68 | 1,36 |

L'intervalle exclut 0 dans tous les scénarios : la différence est réelle mais minuscule. Elle ne varie presque pas selon l'estimateur de popularité des numéros (voir 5).

### 4. Sensibilité à la dépendance entre numéros et étoiles

Modèle : la loi de la paire sachant les numéros est inclinée par theta = 1 + gamma x log(popularité des numéros), normalisée (gamma = 0 : indépendance, hypothèse du moteur). Estimation empirique par régression sur les 830 tirages de test, avec témoin (numéros permutés) qui redonne gamma = 0 [-0,20 ; +0,18] : l'estimation +0,56 n'est donc pas un artefact du calcul.

Résultats à jackpot de 100 M€ (ventes 29 M), estimateur E5 :

| gamma | Gain (centimes/grille) | Coût du 33 (centimes/grille) |
|---|---|---|
| -2 | 2,96 [2,68 ; 3,24] | 0,47 [0,43 ; 0,52] |
| 0 | 2,54 [2,31 ; 2,77] | 0,27 [0,22 ; 0,32] |
| +0,56 (empirique) | 2,41 [2,20 ; 2,64] | 0,20 [0,15 ; 0,27] |
| +2 | 2,10 [1,92 ; 2,29] | 0,01 [-0,06 ; 0,08] |

À partir de gamma = +2 (dépendance forte, deux fois l'estimation empirique et loin de son intervalle), le coût du 33 s'annule. Le gain de partage reste positif dans toute la plage testée.

**Limite à lire avec le chiffre.** La régression utilise la population des tickets ayant au moins 2 bons numéros, pas celle des tickets portant les 5 numéros. Un gamma positif y a une explication naturelle : sur des numéros peu populaires, cette population contient une plus grande part de grilles tirées au hasard par la machine, dont la paire d'étoiles est uniforme. La même dilution joue pour les grilles complètes, donc l'estimation est pertinente, mais elle n'est pas une mesure directe au niveau de la grille complète.

### 5. Incertitude de l'extrapolation de la popularité des combinaisons complètes

Popularité des numéros de l'univers du moteur (1 = grille uniforme), six estimateurs, chacun avec la table ré-estimée à chaque réplique :

| Estimateur | Médiane [IC 95 %] |
|---|---|
| E1, R7 brut (produit des poids) | 0,668 [0,653 ; 0,683] |
| E2, calibré par le décile bas (repris du chantier 1) | 0,733 [0,687 ; 0,777] |
| E3, plancher d'affichage du moteur | 0,785 |
| E4, plateau mesuré (2 à 20 % les moins joués), converti en popularité de la grille | 0,731 [0,673 ; 0,788] |
| E5, extrapolation log-log de la courbe de calibration jusqu'à l'univers | 0,730 [0,691 ; 0,767] |
| E6, plateau brut en unités W5/W2, borne haute | 0,851 [0,786 ; 0,915] |

Les estimateurs E2, E4 et E5, obtenus de trois façons différentes, tombent sur 0,73. Le 0,85 de E6 ne mesure pas la popularité de la grille mais W5/W2, et W2 est lui-même plus bas quand les numéros tirés sont peu populaires (pour une grille de l'univers, la popularité prédite vaut 0,76 sur l'échelle W5/W2 et 0,67 sur l'échelle du produit des poids). La conversion suppose que la normalisation par W2 du modèle R7 est correcte ; la calibration de log(W3/W2) à 0,90 [0,85 ; 0,96] va dans ce sens sans le prouver, d'où la conservation de E6 comme borne haute.

Traduction en gain à jackpot de 100 M€ : E1 2,90, E2 2,52, E5 2,54, E3 2,22, E6 1,85 centimes par grille. L'incertitude d'extrapolation vaut donc environ plus ou moins 0,5 centime autour de 2,5, de même ordre que l'incertitude d'échantillonnage (plus ou moins 0,23).

### 6. Présentation en centimes par grille et en euros par an

Voir `incertitude_bloc26_tables.md` (tables 4 à 6, générées par le script, aucune retranscription à la main). Gain de partage face à une grille uniforme, estimateur E5, gamma = 0 :

| Scénario | Centimes par grille | EUR/an (104 grilles) | EUR/an (208 grilles) |
|---|---|---|---|
| jackpot 20 M, ventes 18 M | 0,33 [0,30 ; 0,36] | 0,34 | 0,68 |
| jackpot 100 M, ventes 29 M | 2,54 [2,31 ; 2,77] | 2,64 | 5,28 |
| jackpot 150 M, ventes 33 M | 4,27 [3,88 ; 4,66] | 4,44 | 8,87 |
| jackpot 200 M, ventes 36 M | 6,13 [5,58 ; 6,70] | 6,38 | 12,76 |

## Hypothèses explicites

- **Partage du jackpot (supposé).** Autres gagnants du rang 1 suivant une loi de Poisson de moyenne ventes x probabilité x popularité ; part reçue (1 - exp(-lambda)) / lambda. Seule la composante jackpot est comptée : les gains parimutuels des autres rangs sont ignorés (la prise en compte de leur partage ajouterait un gain, pas une perte).
- **Ventes (mesurées par W2 / 0,0670, 0,0670 étant supposé).** Médianes depuis 2024 : 18 M à 0 report, 29 M à 8-11 reports, 36 M à 12 reports et plus (table 7 des tables générées).
- **Jackpot (supposé).** Il n'est pas dans les CSV. L'association 100 M avec 29 M de ventes, 150 M avec 33 M et 200 M avec 36 M est une hypothèse : seul le nombre de reports est mesuré.
- **Grilles par an (supposé).** 104 (une par tirage, plancher de la v4.7) et 208 (budget de 520 euros entièrement en EuroMillions) ; les paliers de 2 à 4 grilles dépendent du jackpot et ne sont pas modélisés ici.
- **Univers de numéros** : table ré-estimée à chaque réplique sur l'ensemble de l'échantillon, 10 % les moins populaires hors motifs pénalisés, comme le moteur ; la popularité prédite R7 de l'univers est estimée sur 300 de ses grilles (graine fixée).
- **Indépendance numéros/étoiles** : gamma = 0 par défaut, puis sensibilité.

## Limites

- Les intervalles de performance hors échantillon sont décalés vers le bas par construction (voir 1) ; les intervalles économiques le sont très peu, parce que la popularité des paires observée sur les tirages de test n'en dépend presque pas.
- Le jackpot réel de chaque tirage n'est pas disponible, donc la relation jackpot / ventes reste un scénario.
- L'effet « machine » (grilles tirées au hasard par les points de vente) n'est pas séparé de l'effet « joueurs humains » : seul leur mélange est observé.
- Estimation de gamma : population des tickets à au moins 2 bons numéros, voir 4.
- `docs/audit-2026-12/validation_r7.json` est antérieur aux deux derniers tirages ; je ne l'ai pas régénéré dans cette PR (le script `--verifie` rejoue `validation_r7.py` sur les données actuelles et le retrouve à 1e-9 près).

## Rejeu

```
python3 tools/incertitude_r7.py --verifie                                   # contrôles de cohérence (quelques secondes)
python3 tools/incertitude_r7.py --reps 2000 --bloc 26 --seed 20261219       # résultat principal (environ 80 s sur 2 coeurs)
python3 tools/incertitude_r7.py --reps 2000 --bloc 0  --seed 20261219       # variante par tirages indépendants
```

Les sorties (`incertitude_bloc26.json`, `incertitude_bloc0.json` et les tables Markdown générées) sont déterministes pour une graine donnée, quel que soit le nombre de processus.

## Contrôles effectués

- Le ridge numpy du script reproduit `popularite.fit_numbers` et `fit_stars` à 1e-14 près.
- Le masque vectorisé des motifs pénalisés égale `shape_penalty == 0` sur 30 000 grilles tirées au hasard.
- Le point (sans rééchantillonnage) égale `validation_r7.py` rejoué sur les données actuelles à 1e-9 près pour sept quantités.
- Témoin de la régression de dépendance : gamma = 0 sur numéros permutés.
- Aucun fichier de production modifié (`git diff origin/main --stat` ne liste que `tools/incertitude_r7.py` et `docs/audit-2026-12/pr2/`).

## Pour la contre-expertise

Points à attaquer en priorité : la conversion de unités de E4 (hypothèse sur la normalisation par W2), la paramétrisation de la dépendance (inclinaison de la loi de la paire), le choix de blocs de 26 tirages, et le lien jackpot / ventes des scénarios. La structure du script permet de remplacer chacun sans toucher au reste.
