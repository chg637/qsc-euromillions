# Chantier 3 : Monte-Carlo du partage du jackpot

Script : `tools/simulation_partage.py` (stdlib, graine fixée). Sortie : `simulation_partage.json`.
Rejeu : `python3 tools/simulation_partage.py` (2 s). Paramètres par défaut : 5 000 tirages simulés, 4 grilles par tirage (palier maximal), graine 20261211, table `output/popularite.json`.
Aucun fichier du moteur n'est modifié : impact sur la sortie du moteur = aucun.

## Ce qui est simulé (exact, indépendant de tout modèle de joueurs)

Précision après relecture : l'univers compte 188 214 grilles, soit 8,9 % de C(50,5) et non 10 % (les grilles à motif pénalisé en sont exclues). Fréquences exactes : de 1,05 % (le 7) à 28,0 % (le 36).

20 000 grilles produites par `draw_grids`.

| Mesure | Résultat | Attendu si uniforme |
|---|---|---|
| Fréquence d'un numéro | de 1,0 % (le 7) à 27,6 % (le 36) | 10 % |
| Numéros sous 2 % / au-dessus de 15 % | 4 / 13 (calcul exact après relecture du combinatoricien : 5 / 13, les numéros 7, 11, 12, 13, 17 ; le 17 est à 2,09 % en simulation, écart d'échantillon) | 0 / 0 |
| Plus fréquents | 36, 48, 46, 41, 49, 47 (21 à 28 %) | 10 % |
| Moins fréquents | 7, 12, 13, 11, 17, 9 (1 à 2 %) | 10 % |
| Fréquence de l'étoile 12 | **65,3 %** | 16,7 % |
| Étoiles 10 et 11 | 28,6 % et 23,4 % | 16,7 % |
| Étoiles 2, 3, 5, 7, 8, 9 | 5,8 à 6,1 % | 16,7 % |
| Paires d'étoiles | 17 paires, chacune 5,6 à 6,1 % | 66 paires à 1,5 % |
| Recouvrement entre deux grilles d'un tirage (0 / 1 / 2 numéros) | 38,6 % / 46,1 % / 15,3 % | plafond respecté (jamais 3) |
| Doublon de grille ou de paire d'étoiles dans un tirage | 0 sur 5 000 | |

Lecture :
- Le tirage est bien uniforme dans l'univers. La concentration vient de l'univers lui-même : il ne contient que des grilles faites de numéros hauts (> 31) et de peu de petits numéros.
- Le biais d'étoiles est confirmé et chiffré : l'étoile 12 apparaît dans 11 des 17 paires, donc dans 65 % des grilles.
- La concentration sur les numéros hauts est assumée par la méthode (dates de naissance). Mais si la table R7 se trompe sur ces numéros, toutes les grilles se trompent ensemble : les risques sont corrélés. C'est à valider au chantier 1.

## Ce qui est supposé (repose sur la table R7, pas sur une mesure de cette simulation)

Part du jackpot reçue si la grille gagne, E[1/(1+K)] avec K les autres gagnants (loi de Poisson), popularité d'affichage (plancher 0,785 sur les numéros) :

| Ventes supposées par tirage | Moteur | Grille purement aléatoire | Écart relatif |
|---|---|---|---|
| 10 M de grilles | 0,979 | 0,965 | +1,4 % |
| 25 M (défaut) | 0,948 | 0,915 | +3,5 % |
| 50 M | 0,899 | 0,841 | +6,9 % |

Popularité moyenne d'une grille (1 = grille moyenne) : moteur 0,521 en produit brut, 0,608 avec le plancher d'affichage (v4.5), contre 1,009 pour une grille aléatoire. Le plancher, mesuré en v4.5, empêche de surestimer l'avantage.

Ce gain porte sur la part du jackpot, jamais sur la probabilité de gagner. Il ne s'applique qu'à l'événement « la grille gagne le jackpot » (1 chance sur 139 838 160). Les ventes par tirage sont une hypothèse (sensibilité ci-dessus). Précision apportée après relecture : elles se déduisent des gagnants (N ≈ W2 / 0,0670), médiane 22 M de grilles en 2026 et 30 à 41 M après 8 reports ou plus ; 25 M est donc le bon ordre de grandeur. La popularité du bas de l'échelle est aussi probablement plus proche de 0,85 que des valeurs ci-dessus (chantier 1, section « Corrections après relecture »), ce qui ramène le gain à environ +2,8 % à 25 M.

## Mesuré

Rien dans ce rapport n'est « mesuré » : la mesure de la popularité des grilles relève du chantier 1.
