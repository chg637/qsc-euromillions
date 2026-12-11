# Audit QSC - rôle économiste comportemental

Données : uniquement `euromillions_PRIZES.csv`/`MASTER.csv` (1 625 tirages 2011-2026, 1 244 hors échantillon 2014-2026) et `loto/*.csv` (2 845 tirages). Méthode de `tools/validation_r7.py` : modèle exact en produit de poids, y = log(W3/W2), W5/W2 observé/prédit, table réestimée chaque année sur le passé, bootstrap sur les tirages (IC 95 %, graine 20261211). Les IC ignorent l'incertitude de modèle et l'autocorrélation : légèrement optimistes. Aucun fichier du dépôt modifié. Rien ici ne change la probabilité de gagner : seul le partage du jackpot est en jeu.
Scripts : `/tmp/claude-0/s/051607016442/scratchpad/rapports/eco/` (`eco_em.py` ~3 min, `eco_loto.py`, `eco_extra.py`, sorties `.json`), rejeu : `cd` dans ce dossier puis `python3 -B eco_em.py` etc.
Unité : rho = popularité relative d'un numéro (1 = moyen), pente 0,259 (Loto 0,260) comme le moteur.

## 1. Ce que les données permettent de mesurer

Limite structurelle : on n'observe jamais une grille précise, seulement des effets moyens sur la combinaison tirée et sur le pool européen entier (EuroMillions) ou les joueurs FDJ (Loto). Pas de jackpot EuroMillions dans le dépôt (seulement un proxy par les reports ; le Loto fournit le jackpot réel depuis 2017).

| # | Constat | Étiquette | Intérêt |
|---|---|---|---|
| 1 | Dates : rho moyen 1-31 moins 32-50 = **+0,173** [0,164 ; 0,184] ; marche nette à 31/32 : +0,106 [0,087 ; 0,123]. Stable : 0,166 / 0,175 / 0,180 (2011-15, 16-20, 21-26). Loto : +0,262 [0,250 ; 0,273], identique sur les deux ères. Un seul indicateur "<=31" explique R² hors échantillon 0,43 sur 0,55 (table complète). | MESURÉ | Confirme la logique du moteur |
| 2 | Mois (1-12) contre jours (13-31) : +0,038 [0,026 ; 0,050] en EuroMillions, +0,089 [0,075 ; 0,103] au Loto. Effet mois en baisse possible (0,057 puis 0,034 puis 0,028, IC qui se recouvrent). 1-9 est moins joué que 10-12 (-0,051 [-0,072 ; -0,031]) : inexpliqué. | MESURÉ | Anecdotique (déjà dans la table) |
| 3 | Porte-bonheur : 7 est le numéro le plus joué (rho 1,185 [1,151 ; 1,221]), +0,104 [0,071 ; 0,141] au-dessus de son groupe 1-12 ; 13 : 1,148 [1,120 ; 1,177], +0,103 [0,074 ; 0,133] au-dessus de 13-31 ; 17 : +0,088, 23 : +0,061, 11 : +0,052 ; 3 est sous-joué (-0,048). Loto : 7 = 1,27 [1,23 ; 1,30], 13 = 1,24 [1,22 ; 1,27], stables entre ères. Seuls 7 et 13 étaient prévus d'avance ; les autres sont exploratoires. | MESURÉ | Correct : déjà dans R7 (le 7 n'apparaît que dans 1 % des grilles de l'univers) |
| 4 | Géométrie du bulletin 5x10 (disposition SUPPOSÉE, connaissance générale non vérifiée) : après retrait de l'effet dates, bord moins intérieur = -0,027 [-0,033 ; -0,021], colonnes 1/10 -0,032, colonne 6 (6, 16...46) -0,045. Amplitude 5 à 6 fois plus faible que les dates. | MESURÉ | Anecdotique : additif par numéro, donc déjà dans R7 |
| 5 | Récence : les numéros du tirage précédent ne sont pas rejoués (rho -0,008 [-0,021 ; +0,006]) ; ni ceux des 10 derniers tirages (-0,003 [-0,012 ; +0,005]) ; ni les numéros "en retard" (20+ tirages : +0,001 [-0,011 ; +0,014]) ; ni le jour ou le mois du tirage (-0,002 [-0,031 ; +0,026]). Gain hors échantillon nul. | MESURÉ (absence d'effet, tolérance environ 2 %) | Rien à ajouter |
| 6 | Fêtes (45 tirages du 20/12 au 2/1, 9 veilles) : décalage de niveau -0,002 [-0,015 ; +0,010], pente non distinguable de 0 ; ventes proxy x1,00 (x1,13 les veilles). Puissance faible. | MESURÉ (sans signal) | Anecdotique |
| 7 | Jackpot EuroMillions (proxy : reports) : les ventes proxy (W2) montent de 0,83 (0 report) à 1,40 (11 reports), corrélation 0,53 ; mais l'intensité des préférences (pente de calibration) ne suit pas : 0,96 / 0,98 / 1,04 / 0,83 selon 0 / 1-2 / 3-5 / 6+ reports ; par tercile de ventes 0,79 / 1,07 / 0,94 (contraste haut-bas +0,15 [0,03 ; 0,28]). Effet dates : 0,14 (ventes basses) contre 0,18 (hautes). | MESURÉ, non cohérent | À ne pas exploiter |
| 8 | Jackpot Loto (réel, 2019-2026, n = 1 242) : pente 1,00 [0,91 ; 1,09] à 3 M, 0,85 [0,69 ; 1,01] à 15 M et plus ; contraste >= 9 M moins <= 3 M = -0,12 [-0,26 ; -0,0001]. Effet dates 0,287 -> 0,257. Donc les gros jackpots diluent plutôt la structure "humaine" (SUPPOSÉ : tickets aléatoires), à l'inverse de l'hypothèse de départ ; signe opposé au proxy EuroMillions, limite de significativité. | MESURÉ, fragile | Hypothèse réfutée au Loto, non tranchée en EuroMillions |

Conséquence chiffrée (SIMULÉ, arithmétique sur les chiffres mesurés) : puisque les ventes montent avec les reports (x1,7 entre 0 et 11 reports), l'avantage de partage du moteur croît avec le jackpot (+1,5 % à 10 M de grilles, +3,6 % à 25 M, +7,2 % à 50 M, repris du chantier 1). La règle de mise par palier est donc cohérente.

## 2. `shape_penalty` : bons motifs ? motifs absents ? (W5/W2 hors échantillon, 1 244 tirages ; 19 motifs testés, donc seuls les écarts à |z| > 3 résistent à la multiplicité)

| Motif | n tirages | observé / R7 | Dans l'univers moteur (uniforme) | Verdict |
|---|---|---|---|---|
| tous <= 31 (pénalisé) | 103 | **1,19** [1,12 ; 1,27] | 0 % (8 %) | MESURÉ, correct |
| >= 3 multiples de 5 (pénalisé) | 64 | 0,98 [0,89 ; 1,08] | 0 % (4,6 %) | MESURÉ : non étayé, anecdotique |
| suite de 3 (pénalisée) | 30 | **0,87** [0,78 ; 0,97] | 0 % (2,1 %) | MESURÉ : signe inverse (moins joué), n faible ; anecdotique |
| même unité, progression arithmétique | 0 | non testable | 0 % | jamais tiré, non vérifiable |
| un numéro par ligne ("étalé") | 47 | **1,31** [1,15 ; 1,52] | 0,1 % (4,9 %) | MESURÉ, absent du moteur mais déjà évité de fait |
| tous pairs ou tous impairs | 64 | **1,21** [1,10 ; 1,35] | 4,9 % (5,1 %) | MESURÉ (z ~ 3,3, marginal après 19 tests), non évité : à tester |
| au moins une paire consécutive | 417 | **0,85** [0,82 ; 0,89] | 45 % (35 %) | MESURÉ, favorable ; profite déjà au moteur |
| >= 4 dans la même dizaine | 21 | 0,80 [0,69 ; 0,93] | 5,5 % (2,1 %) | MESURÉ, n faible, favorable |
| 5 numéros sur le bord | 30 | 0,89 [0,79 ; 0,995] | 5,8 % (3,4 %) | faible, non retenu |
| >= 4 numéros <= 31, somme basse ou haute, contient 7 ou 13 | 94 à 424 | 0,95 à 1,01 | - | pas d'écart : correctement expliqué par la table |

Lecture (SUPPOSÉ pour le mécanisme) : les joueurs "étalent" leurs numéros sur le bulletin et évitent les voisins ; les grilles groupées sont moins jouées que ne le prédit le produit de poids. Si une grille groupée se comporte comme les combinaisons tirées (transfert SUPPOSÉ, non mesurable sur une grille précise), imposer une paire consécutive ferait passer la popularité des numéros de 0,739 à environ 0,63 et le gain de partage à 25 M de +3,6 % à environ +4,4 % (SIMULÉ). Gain modeste, hypothèse de transfert fragile, aucun changement recommandé sans PR dédiée. Le moteur est correct sur le motif dominant (dates) ; les pénalités multiples de 5 et suites n'ont pas de support mesuré mais coûtent peu (l'univers compte 188 214 grilles, 8,9 % des combinaisons).

Composition de l'univers (MESURÉ, directement sur les grilles) : 90 % ont une somme >= 150 (24 % au hasard), 74 % des numéros viennent des deux dernières lignes. Conséquence déjà connue du chantier 3 : risque corrélé si R7 se trompait sur les numéros hauts ; la stabilité temporelle de l'effet dates (point 1) rassure.

## 3. Risque de course (SUPPOSÉ, qualitatif, aucune donnée du dépôt ne le mesure)

- Si d'autres joueurs tiraient au hasard dans la même zone du "moins joué", la popularité de cette zone monterait et l'avantage s'éroderait puis s'inverserait. Ordre de grandeur arithmétique, hypothèses : adoptants uniformes sur les 188 214 grilles (densité x11,3 contre une grille aléatoire), popularité de base 0,739 : l'avantage disparaît dès que les adoptants dépassent environ 2,5 % des grilles (600 000 à 25 M de ventes).
- Risque réel faible à court terme : la stratégie vise seulement les dates et numéros hauts, et l'effet dates est stable depuis 15 ans. Mais le moteur réestime R7 sur l'historique complet à poids égaux : il réagirait avec retard à une dérive. Un suivi de l'écart d'effet dates sur fenêtre glissante (déjà possible avec `eco_em.py`) est la mesure d'alerte. Intérêt : à tester (suivi), pas à corriger.

## Ce qui est correct

Pénalité "tous <= 31", numéros porte-bonheur et géométrie (déjà dans la table par numéro), absence d'effet de récence et de fêtes, règle de mise par palier (les ventes montent avec le jackpot, donc le partage espéré aussi). Aucune correction à faire sur la sortie du moteur.

## Non vérifié

Disposition réelle du bulletin 5x10 (connaissance générale, non vérifiée) ; géométrie du Loto (disposition inconnue, non testée) ; vendredi 13 (trop peu de tirages) ; jackpot EuroMillions réel (absent du dépôt, proxy par reports et W2) ; part de grilles aléatoires (Flash) par tirage ; popularité d'une grille précise ; comportement FDJ contre pool européen ; étoiles porte-bonheur ou en mois (non testées ici). Les "z" des motifs sont des approximations sur bootstrap à 95 %, pas des p-valeurs corrigées. Aucune référence bibliographique citée.
