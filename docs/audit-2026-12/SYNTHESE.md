# Synthèse de l'audit QSC (décembre 2026)

Aucune prédiction, aucune promesse de gain. Les trois seuls leviers : moins partager le jackpot, perdre moins par euro, ne jamais livrer une erreur à la place d'un résultat.
Statuts : MESURÉ (données réelles) · SIMULÉ · SUPPOSÉ · CALCULÉ EXACT.

## Prouvé
- Le moteur respecte sa règle de mise et son budget : 30 tests de propriétés, bornes exactes, jamais de dépassement sur 4 000 combinaisons aléatoires (CALCULÉ, PR 27).
- R7 prédit la popularité des numéros hors échantillon : R² 0,55 [0,52 ; 0,59], pente de calibration 0,95 [0,90 ; 1,01] (MESURÉ, PR 28). Il est calibré à 10-15 % près, pas exact : les déciles s'écartent du hasard (χ² 41,9 pour 10 ddl).
- Les étoiles du moteur sont très concentrées : l'étoile 12 apparaît dans 64,7 % des grilles contre 16,7 % en uniforme, 17 paires sur 66 (CALCULÉ EXACT, confirmé par simulation, PR 29).
- Les ventes sont estimables à partir des gagnants du rang 2 : 194 gagnants de jackpot observés pour 193,6 prédits (MESURÉ, relecteur adverse).
- Sept pannes sur 30 donnaient un résultat faux ou aucun résultat ; elles sont corrigées sans toucher à la méthode (29 tests, PR 33).

## Supposé
- Gain de partage du jackpot : environ +3,5 % à 25 M€ de ventes (SIMULÉ, PR 26) ; +3,8 % à +5,3 % (25 à 35 M€) selon le relecteur, avec une popularité mesurée de 0,707 [0,66 ; 0,75] sur les tirages tombés dans l'univers du moteur. Suppose que la popularité passée se transfère aux grilles jouées demain.
- L'avantage disparaît si environ 2,5 % des grilles vendues sont jouées dans le même univers de 188 214 grilles (SUPPOSÉ).
- Étoiles : l'option « moitié des paires » (PR 30) réduit la concentration, mais l'avantage des étoiles s'érode (ρ de l'étoile 12 : 0,68, 0,74, 0,77 sur trois tiers de l'ère) ; l'écart avec le statu quo fond à environ 0,003 € par grille. Le hasard pur est le candidat de moindre regret (+0,009 €/grille). À trancher par Charles, gain faible dans tous les cas.

## À mesurer
- Le jackpot réel manque dans les fichiers : le gain total (environ 0,037 € par grille, 1,5 % de la mise) est invérifiable par les résultats. Il faudrait environ 49 M de grilles pour détecter 0,04 €/grille (PR 31). Le registre à l'avance prouve le fonctionnement, pas le gain.
- Effet « paire consécutive » (0,84 sur les combinaisons tirées) : non démontré dans l'univers du moteur (rapport ≈ 0,93, compatible avec 1, n = 60 et 73). Si transféré : deux fois l'enjeu des options d'étoiles.
- Pente du modèle : 0,225 en exact contre 0,259 utilisée. Le classement des grilles change à peine (corrélation 0,9988), donc la sortie ne change pas ; les popularités affichées (0,672) sont à revoir (0,635 exact).
- Concentration des numéros (jusqu'à 28 % pour le 36) et numéro Chance du Loto (3 valeurs sur 10 à 33 %) : même construction, non traité.

## Classement par gain espéré
1. Garder l'univers R7 actuel (+3,5 à 5 % du jackpot si partagé, SUPPOSÉ). Rien à changer.
2. Corriger l'affichage des popularités (pente 0,225) : aucun effet sur les grilles.
3. Étoiles : décision à deux, gain de 0,003 à 0,009 € par grille, FRAGILE.
4. Garde-fous de fiabilité (PR 33) : évitent de perdre le quart de l'avantage si R7 est absente ; effet les jours de panne seulement.
5. Tester la paire consécutive : enjeu possible, preuve absente.

## Pull requests
26 simulation, 27 tests, 28 calibration R7, 29 analyse des étoiles, 30 étoiles (méthode, ne pas fusionner avant décision), 31 registre, 32 CLAUDE.md, 33 garde-fous, 34 rapports des rôles. Aucune fusion, aucun cron, aucun secret touché.
