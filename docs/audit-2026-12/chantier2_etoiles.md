# Chantier 2 : biais de l'univers d'étoiles (rôles : combinatoricien et statisticien)

Script : `tools/analyse_etoiles.py` (stdlib, calcul exact, aucun tirage aléatoire). Sortie : `analyse_etoiles.json`.
Rejeu : `python3 tools/analyse_etoiles.py`. Vérification par simulation avec le vrai `draw_grids` (5 000 tirages x 4 grilles, graine 20261211).

## Constat

**Calculé exact.** Le moteur garde le quart des 66 paires d'étoiles les moins jouées selon R7 (17 paires) et tire uniformément dedans. Onze de ces 17 paires contiennent le 12.

| | Statu quo (17 paires) | Uniforme (66 paires) |
|---|---|---|
| Fréquence de l'étoile 12 | **64,7 %** (simulation : 65,3 %) | 16,7 % |
| Étoiles jouées moins de 8 % du temps | 6 sur 12 | 0 |
| Nombre effectif de paires | 17 | 66 |

C'est un effet de construction, pas une erreur de R7 : le 12 est bien l'étoile la moins jouée (ρ = 0,73), et les paires de l'univers le sont réellement hors échantillon (chantier 1 : 0,80 contre 1,08).

**Mesuré.** La popularité des 66 paires, mesurée directement sur les gagnants par rang (pool à 12 étoiles, depuis septembre 2016), est corrélée à 0,83 avec le produit des ρ de R7.

**Ce que ça rapporte, et ce que ça coûte de s'en passer (supposé : ventes de 25 M de grilles, numéros et étoiles indépendants, jackpot de 150 M€).** Jouer des étoiles purement au hasard plutôt que le quart le moins joué fait perdre 1,4 % de part de jackpot en cas de gain, soit **0,014 € par grille**, 0,55 % de la mise de 2,50 €. Le biais d'étoiles pèse donc très peu en euros et beaucoup en concentration.

## Options chiffrées

Popularité mesurée de la paire (1 = paire moyenne) ; perte en € par grille contre le statu quo, au jackpot de 150 M€.

| Option | Étoile max | Étoile 12 | Étoiles < 8 % | Paires effectives | Popularité mesurée | Perte €/grille |
|---|---|---|---|---|---|---|
| 0. Statu quo : quart, 17 paires | 64,7 % | 64,7 % | 6 | 17 | 0,790 | 0 |
| 1. **Moitié, 33 paires** | 33,3 % | 33,3 % | 0 | 33 | 0,851 | **0,004** |
| 2. Toutes les paires (hasard) | 16,7 % | 16,7 % | 0 | 66 | 1,000 | 0,014 |
| 3a. Quart équilibré, étoile dans au plus 5 paires | 29,4 % | 29,4 % | 5 | 17 | 0,892 | 0,007 |
| 3b. Quart équilibré, au plus 4 paires | 23,5 % | 23,5 % | 2 | 17 | 0,937 | 0,010 |
| 3c. Quart équilibré, au plus 3 paires | 17,6 % | 17,6 % | 0 | 17 | 1,062 | 0,018 |
| 4a. Tirage incliné (poids = popularité^-2,36), étoile max 30 % | 30,0 % | 30,0 % | 0 | 60 | 0,928 | 0,009 |
| 4b. Tirage incliné (poids = popularité^-1,57), étoile max 25 % | 25,0 % | 25,0 % | 0 | 63 | 0,953 | 0,011 |

Lecture :
- L'option 3c est pire que le hasard (popularité 1,06) : forcer l'équilibre à partir du classement R7 retient des paires qui, mesurées, sont plus jouées que la moyenne.
- Les options 3 (même taille d'univers) ne règlent pas le problème sans perdre l'avantage ; les options 4 le règlent mais exigent de changer la fonction de tirage, pas seulement l'univers.
- La perte annuelle reste négligeable : même en jouant tout le budget (208 grilles), l'option 1 coûte au plus 0,8 € par an en espérance, l'option 2 au plus 2,9 €.

## Recommandation : option 1, moitié des paires (33 sur 66)

- Elle divise par deux la concentration (12 : 65 % à 33 %), soit deux fois la fréquence uniforme, du même ordre que les numéros, et ne laisse aucune étoile sous 8 %.
- Elle conserve le principe du moteur : tirage uniforme dans un univers de paires peu jouées, déterminé par la table R7, sans intervention humaine.
- Elle ne change qu'une constante (`bonus_quantile` de l'EuroMillions) : pas de nouvelle fonction de tirage, risque de régression minimal.
- Coût : 0,004 € par grille, soit 0,16 % de la mise. Aucun effet sur la probabilité de gagner.
- Elle reste compatible avec l'écart de calibration mesuré (pente d'étoiles 0,84) : l'avantage résiduel est de +1,0 % de part de jackpot au lieu de +1,4 %.

Si la décision préfère éliminer toute dépendance à R7 pour les étoiles, l'option 2 (hasard pur) coûte 0,014 € par grille et supprime le biais.

## Réserves après relecture du statisticien

- Les popularités « mesurées » par option n'ont pas d'intervalle : elles reposent sur environ 8 tirages par paire (près de 520 tirages à 12 étoiles pour 66 paires), et le classement des paires est établi sur les mêmes données (biais de sélection en échantillon). Le fait que l'option 3c soit « pire que le hasard » en est le symptôme.
- Les écarts entre options en euros (0,004 à 0,014 € par grille) sont du même ordre que l'incertitude de la popularité d'étoile (pente de calibration 0,84). Ils servent à comparer les options entre elles, pas à annoncer un gain.
- Cela ne change pas la recommandation : l'option 1 reste la plus simple, et son coût est négligeable même si l'avantage des étoiles était nul.

## Mesuré, simulé, supposé

- **Mesuré :** popularité des paires, corrélation 0,83 avec R7.
- **Calculé exact, confirmé par simulation :** fréquences d'étoiles de chaque option.
- **Supposé :** ventes (25 M), jackpot (150 M€), indépendance numéros/étoiles. Les euros ne servent qu'à comparer les options entre elles.

## Hors périmètre, à signaler

Le Loto a la même construction : le numéro Chance est tiré uniformément parmi les 3 moins joués sur 10, soit 33 % chacun contre 10 % en uniforme (3,3 fois). À analyser dans un chantier à part si vous le souhaitez ; je n'y touche pas.

## Impact sur la sortie du moteur

Cette PR : aucun (analyse seulement). L'option recommandée, appliquée dans une PR de code séparée, change les paires d'étoiles de toutes les grilles et met à jour les références du golden.
