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
| Écart entre les deux moitiés | χ² = 74,6 pour 49 ddl. Corrigé après relecture : sous permutation de l'appartenance aux moitiés (500 tirages) p = 0,08, donc **aucune dérive démontrée** (le seuil 66,3 codé en dur est mal étalonné) |
| Étoiles, R² hors échantillon | **0,386** [0,324 ; 0,444] |
| Étoiles, pente de calibration | **0,84** [0,77 ; 0,92] : les effets d'étoiles de R7 sont environ 16 % trop forts |
| Paires d'étoiles de l'univers (17 moins jouées) | popularité observée **0,80** contre **1,08** pour les autres (rapport 0,74 [0,73 ; 0,75]) ; R7 prédisait 0,69 |

Le proxy UK de repli n'a aucune valeur prédictive sur l'EuroMillions (R² hors échantillon de -2,85, pire qu'une constante).

## Mesuré : popularité de la combinaison tirée (W5/W2)

Calibration = observé / prédit par R7 hors échantillon (1 = R7 exact). Le ratio est normalisé par W2, qui dépend aussi des numéros tirés : seul ce rapport s'interprète.

- Décile des combinaisons les moins jouées selon R7 : **1,10** [1,04 ; 1,16]. R7 surestime donc d'environ 10 % l'avantage des grilles les moins jouées.
- Déciles 2 à 10 : de 0,86 à 1,04. **Corrigé après relecture** : ils ne sont pas tous compatibles avec 1. Avec les intervalles publiés, χ² = 41,9 pour 10 ddl ; le 8e décile (0,86 [0,81 ; 0,92]) est à z ≈ -4,9. R7 est calibré à 10-15 % près, pas exactement. Ma première rédaction attribuait ce 8e décile au hasard : c'était faux.
- Tirages composés uniquement de numéros ≤ 31 (dates) : 1,19 [1,12 ; 1,27] (103 tirages). Ces grilles sont plus jouées que ne le dit le modèle par numéro. Le moteur les exclut déjà (`shape_penalty`).
- Multiples de 5 (n = 64) et suites de 3 (n = 30) : pas d'écart décelable avec cet échantillon.
- Aucun motif pénalisé (n = 1 058) : 0,96 [0,93 ; 0,98], donc légèrement moins jouées que prévu.

## Mesuré : linéarisation

La formule b = 0,259 x (ρ - 1) est comparée au modèle exact (produit de poids, polynômes symétriques) sur la table en vigueur : erreur quadratique 0,0073 pour un effet d'écart-type 0,053, soit environ 2 % de la variance de l'effet. Biais moyen -0,003. Les ρ de la table vont de 0,83 à 1,18, dans le domaine validé [0,5 ; 2]. Linéarisation correcte.

## Supposé

- Numéros et étoiles sont choisis indépendamment sur une grille.
- Le joueur choisit chaque numéro avec une probabilité proportionnelle à ρ (produit de poids). Les motifs de forme (dates) y échappent, comme le test ci-dessus le montre.
- Le pool européen entier se comporte comme celui qu'on observe. On ne distingue pas les joueurs FDJ.
- Les ventes ne sont pas observées directement, mais se déduisent des gagnants : N ≈ W2 / 0,0670 (suppose une popularité moyenne des numéros tirés proche de 1). **Corrigé après relecture** : médiane 22 M de grilles en 2026 (13 à 42 M), 30 à 41 M après 8 reports ou plus ; l'hypothèse de 25 M et la grille 10 / 25 / 50 M restent des scénarios, mais 25 M est bien l'ordre de grandeur.

## Partage du jackpot corrigé (mesure, avec les hypothèses ci-dessus)

Popularité des numéros des grilles du moteur : 0,672 selon R7, **0,739** [0,698 ; 0,780] après correction par le facteur mesuré. Le plancher d'affichage v4.5 (0,785) est juste au-dessus de cet intervalle : prudent, non contredit. Popularité mesurée des paires d'étoiles de l'univers : 0,80.

Gain de part du jackpot contre une grille purement aléatoire, si la grille gagne :

| Ventes supposées | Gain central | Intervalle |
|---|---|---|
| 10 M | +1,5 % | [+1,3 ; +1,6] |
| 25 M | **+3,6 %** | [+3,3 ; +3,9] |
| 50 M | +7,2 % | [+6,6 ; +7,8] |

Cela recoupe la simulation du chantier 3 (+3,5 % à 25 M). L'intervalle ne couvre que l'incertitude du facteur de calibration, pas celle des ventes.

## Corrections après relecture du statisticien

Le rôle statisticien (rapport séparé) a relu ce document. Ses corrections, vérifiées :

1. **La popularité corrigée de 0,739 est une extrapolation.** Elle vaut 0,672 (moyenne R7 de l'univers du moteur) x 1,10 (calibration du décile le plus bas). Or l'univers du moteur est hors de la plage observée : le 1er centile des combinaisons tirées est à 0,713 de popularité prédite, et le bas de l'échelle plafonne autour de 0,85, au-dessus du plancher v4.5 (0,785). Avec 0,85, le gain de partage tombe de +3,6 % à environ +2,8 % (25 M de ventes). La fourchette honnête est donc de **+2,8 % à +3,6 %** à 25 M, et jusqu'à environ +5 % à 35 M de ventes (jackpots après de longues séries de reports, donc ceux où le moteur joue). Le plancher v4.5 n'est pas contredit, il est même plus proche de la réalité que 0,739.
2. **Les intervalles de ce rapport sont trop étroits** : le bootstrap rééchantillonne les tirages de test sans refaire l'estimation de la table. Un bootstrap imbriqué élargit l'intervalle du décile le plus bas de 12 à 31 %. Lire les intervalles ci-dessus comme des minima.
3. **Le test d'indépendance numéros/étoiles n'a pas été fait** : les résidus des deux modèles sont corrélés tirage par tirage (r = -0,17), ce qui indique un facteur commun au tirage. L'indépendance au niveau d'une grille reste supposée.
4. **Vérifié correct** : `draw_grids` (acceptation 98 %, jamais de recouvrement supérieur à 2, le repli après 10 000 essais est inatteignable mais silencieux), le walk-forward et la statistique max du backtest, la linéarisation, la normalisation par W2.

## Conclusion

R7 est calibré hors échantillon pour les numéros à 10-15 % près (pente 0,95) et aucune dérive n'est démontrée. Il surestime légèrement l'avantage des grilles les moins jouées (d'environ 10 %) et d'environ 16 % l'ampleur des effets d'étoiles. Le gain de partage reste modeste (de +1,5 % à +7 % selon les ventes ; +2,8 % à +3,6 % à 25 M après correction) et ne change rien à la probabilité de gagner.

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
