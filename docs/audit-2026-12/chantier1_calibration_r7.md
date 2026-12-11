# Chantier 1 : calibration de la table R7 (rôle : statisticien)

Script : `tools/validation_r7.py` (numpy, hors pipeline). Sortie : `validation_r7.json`.
Rejeu : `python3 tools/validation_r7.py` (2 s, graine 20261211, sortie identique à l'octet d'un rejeu à l'autre).

## Données et licence

Uniquement les fichiers déjà dans le dépôt : `euromillions_MASTER.csv` et `euromillions_PRIZES.csv` (gagnants par rang, source API pedromealha, déjà utilisée par le moteur). 1 625 tirages exploitables du 2011-05-10 au 2026-12-04 (rang 2+0 présent). Aucune source nouvelle, donc aucun point de licence à signaler. Les données officielles FDJ en ligne, qui exigeraient un compte, n'ont pas été utilisées.

## Méthode

R7 est estimé sur ces mêmes gagnants. Les confronter à eux-mêmes serait circulaire. Toutes les mesures sont donc **hors échantillon** : table estimée sur les tirages d'avant l'année Y avec le code de production (`popularite.fit_numbers`, `fit_stars`), évaluée sur l'année Y, puis les résultats sont cumulés (fenêtre croissante, 2014 à 2026). Intervalles à 95 % par bootstrap sur les tirages.

## Mesuré

| Test | Résultat |
|---|---|
| Numéros tirés → log(W3/W2), R² hors échantillon | **0,554** [0,515 ; 0,590] sur 1 244 tirages ; entre 0,41 et 0,67 selon l'année |
| Pente de calibration (1 = parfait) | **0,95** [0,90 ; 1,01] |
| Erreur quadratique moyenne | R7 0,046 ; constante 0,069 ; proxy UK 0,136 |
| Permutation (200 mélanges) | R² du bruit au plus 0,047 contre 0,58 observé ; z maximal 13,7 contre 3,5 (q95 du bruit) |
| Stabilité 2011-2018 contre 2019-2026 | corrélation des effets 0,944 (plafond dû au bruit : 0,962) |
| Écart entre les deux moitiés | χ² = 74,6 pour 49 ddl (seuil 5 % : 66,3) : léger écart au-delà du bruit, pas de rupture |
| Étoiles, R² hors échantillon | **0,386** [0,324 ; 0,444] |
| Étoiles, pente de calibration | **0,84** [0,77 ; 0,92] : les effets d'étoiles de R7 sont environ 16 % trop forts |
| Paires d'étoiles de l'univers (17 moins jouées) | popularité observée **0,80** contre **1,08** pour les autres (rapport 0,74 [0,73 ; 0,75]) ; R7 prédisait 0,69 |

Le proxy UK de repli n'a aucune valeur prédictive sur l'EuroMillions (R² hors échantillon de -2,85, pire qu'une constante).

## Mesuré : popularité de la combinaison tirée (W5/W2)

Calibration = observé / prédit par R7 hors échantillon (1 = R7 exact). Le ratio est normalisé par W2, qui dépend aussi des numéros tirés : seul ce rapport s'interprète.

- Décile des combinaisons les moins jouées selon R7 : **1,10** [1,04 ; 1,16]. R7 surestime donc d'environ 10 % l'avantage des grilles les moins jouées.
- Déciles 2 à 10 : de 0,86 à 1,04, tous compatibles avec 1 sauf le 8e (0,86 [0,81 ; 0,92]), cohérent avec un écart du hasard sur dix comparaisons.
- Tirages composés uniquement de numéros ≤ 31 (dates) : 1,19 [1,12 ; 1,27] (103 tirages). Ces grilles sont plus jouées que ne le dit le modèle par numéro. Le moteur les exclut déjà (`shape_penalty`).
- Multiples de 5 (n = 64) et suites de 3 (n = 30) : pas d'écart décelable avec cet échantillon.
- Aucun motif pénalisé (n = 1 058) : 0,96 [0,93 ; 0,98], donc légèrement moins jouées que prévu.

## Mesuré : linéarisation

La formule b = 0,259 x (ρ - 1) est comparée au modèle exact (produit de poids, polynômes symétriques) sur la table en vigueur : erreur quadratique 0,0073 pour un effet d'écart-type 0,053, soit environ 2 % de la variance de l'effet. Biais moyen -0,003. Les ρ de la table vont de 0,83 à 1,18, dans le domaine validé [0,5 ; 2]. Linéarisation correcte.

## Supposé

- Numéros et étoiles sont choisis indépendamment sur une grille.
- Le joueur choisit chaque numéro avec une probabilité proportionnelle à ρ (produit de poids). Les motifs de forme (dates) y échappent, comme le test ci-dessus le montre.
- Le pool européen entier se comporte comme celui qu'on observe. On ne distingue pas les joueurs FDJ.
- Les ventes par tirage (10, 25 ou 50 M de grilles) ne sont pas mesurées.

## Partage du jackpot corrigé (mesure, avec les hypothèses ci-dessus)

Popularité des numéros des grilles du moteur : 0,672 selon R7, **0,739** [0,698 ; 0,780] après correction par le facteur mesuré. Le plancher d'affichage v4.5 (0,785) est juste au-dessus de cet intervalle : prudent, non contredit. Popularité mesurée des paires d'étoiles de l'univers : 0,80.

Gain de part du jackpot contre une grille purement aléatoire, si la grille gagne :

| Ventes supposées | Gain central | Intervalle |
|---|---|---|
| 10 M | +1,5 % | [+1,3 ; +1,6] |
| 25 M | **+3,6 %** | [+3,3 ; +3,9] |
| 50 M | +7,2 % | [+6,6 ; +7,8] |

Cela recoupe la simulation du chantier 3 (+3,5 % à 25 M). L'intervalle ne couvre que l'incertitude du facteur de calibration, pas celle des ventes.

## Conclusion

R7 est bien calibré hors échantillon pour les numéros (pente 0,95) et reste stable dans le temps. Il surestime légèrement l'avantage des grilles les moins jouées (d'environ 10 %) et d'environ 16 % l'ampleur des effets d'étoiles. Le gain de partage reste modeste (de +1,5 % à +7 % selon les ventes) et ne change rien à la probabilité de gagner.

## Limites

- On observe la popularité des combinaisons tirées, jamais celle d'une grille précise choisie volontairement. L'extrapolation aux grilles du moteur suppose que les combinaisons tirées au hasard représentent bien les combinaisons du bas de l'échelle.
- Les motifs rares (suites, progressions) manquent d'effectifs.
- Les tirages sont supposés indépendants pour les intervalles ; une dérive lente du comportement n'est pas exclue (χ² entre moitiés).

## Recommandation

1. **Ne rien changer à R7 ni à la sortie du moteur.** La méthode est correcte à la précision mesurée.
2. Chantier 2 : tenir compte de la pente d'étoiles 0,84 (réduction des effets d'étoiles) en évaluant les correctifs.
3. Chantier 5 : le repli sur le proxy UK est inutilisable sur l'EuroMillions ; remplacer par la dernière table R7 validée serait plus sûr.

## Impact sur la sortie du moteur

Aucun.
