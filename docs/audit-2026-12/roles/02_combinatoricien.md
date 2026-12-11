# Rapport du combinatoricien : univers, couverture, doublons, plafonds

Base : copie `audit_wt` (HEAD détaché, chantiers 1 à 3 en index), table `output/popularite.json`. Scripts et sorties : `rapports/combi/` (`univers.py`, `loto_extra.py`, `etoiles.py`, `star_rng.py`). Aucun fichier du dépôt modifié.
Étiquettes : CALCULÉ EXACT (énumération complète ou formule), MESURÉ (données), SIMULÉ, SUPPOSÉ. Gravité : bloquant / à corriger / mineur.

## Constats

**1. Univers EuroMillions : 188 214 grilles (8,9 % de C(50,5), pas 10 %). CALCULÉ EXACT. Mineur.**
Le décile brut compte 211 876 grilles ; le filtre `shape_penalty == 0` (qsc_euromillions.py:247-258, 321-333) en retire environ 23 700. Le chiffre de simulation_partage.json (`taille_univers_grilles` 188214) est exact. En revanche run_qsc.py:359 et 401 affichent « 10 % des grilles les moins jouées » alors que la part réelle est 8,9 %. Écart d'affichage, sans effet sur le tirage.

**2. Structure : concentration forte sur les numéros hauts. CALCULÉ EXACT. À corriger (décision à prendre, pas un bug).**
Fréquence d'un numéro dans une grille de l'univers : de 1,05 % (le 7) à 28,0 % (le 36), contre 10 % en uniforme. 13 numéros dépassent 15 % (34, 36, 37, 40, 41, 42, 43, 45, 46, 47, 48, 49, 50). 5 numéros sont sous 2 % (7, 11, 12, 13, 17), 18 sous 5 %. Une grille contient en moyenne 3,54 numéros > 31 ; 51 % des grilles en ont 4 ou 5, et aucune n'en a moins de 2.
Vérification de simulation_partage.json : min 0,995 % et max 27,6 % contre 1,05 % et 28,0 % exacts (le plafond de recouvrement aplatit très légèrement). « 4 numéros sous 2 % » est à corriger en 5 : le 17 est à 1,97 % exact (2,09 % simulé).

**3. Conséquence sur la corrélation et la variance. CALCULÉ EXACT. Mineur (information, pas de bug).**
Recouvrement moyen de deux grilles indépendantes de l'univers : 0,805 numéro (Σf²), contre 0,50 en uniforme. Conditionné au plafond ≤ 2 : 0,767. Pour un tirage fixé, la covariance entre les nombres de numéros trouvés par deux grilles vaut 0,0918·ov − 0,0459 (hypergéométrique), soit 0,0245 en moyenne au lieu de 0. Variance du total de numéros trouvés : +5,9 % pour 2 grilles, +11,9 % pour 3, +17,8 % pour 4 (1,95 contre 1,65). C'est un effet réel mais modeste, et il ne touche que les rangs bas. Il n'y a aucun effet sur le jackpot : deux grilles distinctes ne peuvent pas le gagner ensemble.
Le vrai risque est ailleurs : toutes les grilles dépendent des mêmes numéros hauts. Si R7 se trompe sur ces numéros, toutes se trompent ensemble (SUPPOSÉ, déjà noté en chantier 3). Le chantier 1 mesure une pente de 0,95 [0,90 ; 1,01] pour les numéros, donc ce risque est faible aujourd'hui.

**4. Une concentration peut-être inutile : le plateau 0,785. SUPPOSÉ (non vérifié par moi). À corriger, à tester.**
Le commentaire qsc_euromillions.py:289-292 dit que la popularité mesurée reste à 0,78-0,80 du quantile 2 % au quantile 30 %. Si c'est vrai, un univers plus large donne le même partage mesuré avec moins de concentration. Exact pour les univers plus larges (après filtre de forme) :

| Quantile | Grilles | Numéro max | Numéros > 15 % | Numéros < 2 % | Recouvrement moyen de 2 grilles |
|---|---|---|---|---|---|
| 10 % (actuel) | 188 214 | 28,0 % | 13 | 5 | 0,805 |
| 20 % | 382 724 | 23,3 % | 12 | 1 | 0,69 |
| 30 % | 579 160 | 20,4 % | 9 | 0 | 0,63 |

Conséquence (calculé exact) : toute grille de l'univers actuel a un produit R7 ≤ 0,941⁵ = 0,735, donc sous le plancher 0,785. L'affichage la compte donc à 0,785 pour toutes (moyenne exacte 0,785). Le gain de partage affiché (+3,5 %) ne distingue aucune grille de l'univers : seule compte l'appartenance au décile. À arbitrer par le statisticien avec le chantier 1 ; je ne recommande pas de changer sans cette mesure.

**5. Plafond max_ov = 2 : il ne contraint presque rien. CALCULÉ EXACT (matrice 188 214 x 188 214 complète). Mineur.**
Loi du recouvrement entre deux grilles distinctes de l'univers : 0 numéro 37,8 % ; 1 numéro 45,5 % ; 2 numéros 14,9 % ; 3 numéros 1,65 % ; 4 numéros 0,058 % ; 5 numéros 0. Fraction de l'univers compatible avec une grille donnée : 98,3 % en moyenne, minimum 95,2 % (179 117 grilles), maximum 99,1 %. Le plafond écarte donc 1,7 % des paires. La simulation (38,6 / 46,1 / 15,3 %) est cohérente avec la loi exacte renormalisée (38,5 / 46,3 / 15,2 %). Pour le Loto : 98,2 % compatible (échantillon de 1 500 grilles, exact par ligne, minimum 95,8 %).

**6. Le repli après 10 000 essais ne peut pas se déclencher. CALCULÉ EXACT. Mineur (code mort).**
`tries` est cumulé sur tout le run (qsc_euromillions.py:484-487, loto/qsc_loto.py:329-335), jamais remis à zéro. Au plus 13 grilles sont demandées (n ≤ 4, plus 4 déjà figées, plus 5 de marge, run_qsc.py:509). Une grille doit être compatible avec au plus 12 autres : probabilité d'acceptation par essai ≥ 0,42 en borne grossière (1 − 12·0,048). Atteindre 10 000 essais imposerait une grille à plus de 770 essais, soit une probabilité inférieure à 1e-100. Le repli, qui accepterait un doublon ou un recouvrement ≥ 3, est inatteignable avec ces univers. Il ne servirait que si l'univers devenait minuscule.

**7. Doublon exact entre tirages : faible. CALCULÉ EXACT. Mineur.**
Graine = date du tirage (qsc_core.py:61), donc runs indépendants. Probabilité qu'une grille (5 numéros) soit rejouée à l'identique : 1/188 214 par paire.
- Entre deux tirages successifs (4 + 4 grilles au maximum) : 16/188 214 = 8,5e-5.
- Sur l'année, au maximum 208 grilles (520 €/2,50 €) : P(au moins un doublon de 5 numéros) = 10,8 %. Avec la paire d'étoiles identique : 0,67 %. Sur les 74 grilles déjà jouées en 2026 (185 € d'EuroMillions, d'après la sortie Loto du 12/12) : 1,4 %.
- Loto, 156 grilles par an (1 par tirage) : 6,8 % ; 14,9 % avec 236 grilles.
Un doublon double la mise sur la même grille. Il ne change pas l'espérance par euro et il est sans gravité. Les « sans doublon » du brief s'appliquent au run seulement : c'est le cas (0 doublon sur 5 000 runs simulés). Rien à corriger.

**8. Étoiles : 17 paires, répétition évitable dans tous les cas. CALCULÉ EXACT. Correct.**
Le run demande au plus n + figées + 5 = 13 paires distinctes (run_qsc.py:509) ; 13 ≤ 17, et ≤ 33 dans la branche `audit/ch2-etoiles-moitie`. « Sans répétition » est donc toujours satisfiable aujourd'hui. Il ne le devient plus que pour une demande ponctuelle de plus de 8 grilles environ (n + 5 > 17 avec figées) : le repli `or stars_u` réutilise alors des paires sans erreur.
Chiffres de analyse_etoiles.json vérifiés : l'étoile 12 est dans 11 paires sur 17, soit 64,7 % ; 6 étoiles sont sous 8 % (5,9 %) ; avec 33 paires, 12, 11 et 10 sont à 33,3 %, aucune étoile sous 8 % (minimum 9,1 %). Le script rejoué donne une sortie identique à l'octet. La perte de 0,004 € par grille est recalculée à la main (1,01866 contre 1,01458 €) : correcte. Pas de paire à égalité à la frontière du quart ou de la moitié.
Écart signalé : les fréquences d'étoiles de simulation_partage.json (10 : 28,6 % ; 12 : 65,3 %) s'écartent de l'exact (29,4 % ; 64,7 %) de 0,8 et 0,6 point, soit environ 2,9 écarts-types sur 5 000 tirages. Sur 40 000 tirages avec trois autres plages de graines, on retrouve l'exact à 0,1 point près (10 : 29,4 % ; 12 : 64,7 %). C'est un hasard d'échantillon, pas un défaut d'aléa. Mineur : citer les valeurs exactes dans le chantier 2.

**9. Loto : univers 172 067 grilles (9,0 %), Chance sur 3 valeurs. CALCULÉ EXACT. À corriger (même nature que 2 et 3).**
Le Chance est tiré parmi {1, 10, 2}, soit 33,3 % chacun contre 10 % (x3,3), comme annoncé en chantier 2. Numéros : maximum 30,1 % (le 46), 13 numéros > 15 %, 6 sous 2 % (5, 7, 10, 11, 12, 13), recouvrement moyen 0,82. « Sans répétition » est satisfiable pour n ≤ 3. Pour n = 4 (jackpot ≥ 200 M€) elle ne l'est pas, par construction (qsc_loto.py:245-247 : `max(3, ceil(0,3·10))` = 3). Le repli gère le cas sans erreur. En pratique le palier ne se produit jamais : le maximum historique est 30 M€ (message du run Loto) et la règle donne 1 grille. Le Loto ne joue donc qu'une grille par tirage, et le problème de répétition est théorique.
Loto : doublons annuels de 6,8 % pour 156 grilles (voir 7).

## Ce qui est correct

- Tirage uniforme dans l'univers : confirmé (fréquences exactes de étoiles et recouvrements cohérents avec la simulation).
- Reproductibilité : `simulation_partage.py` et `analyse_etoiles.py` rejoués, sorties identiques.
- Chiffres de partage de simulation_partage.json : popularité brute 0,5201 et plancher 0,6078 (exact) contre 0,5206 et 0,6079 (simulé) ; hasard 0,9967 et 1,0094 (exact) ; parts du jackpot 0,979 / 0,948 / 0,899 et hasard 0,965 / 0,915 / 0,841 recalculées avec (1 − e^−λ)/λ. Tous exacts à l'arrondi.
- Budget : 208 grilles EuroMillions ou 236 Loto au maximum ; la règle de mise ne dépend pas de ces univers.

## Non vérifié

- La popularité mesurée des paires d'étoiles (0,790, 0,851...) : je n'ai vérifié que la valeur en euros à partir de ces entrées, pas les entrées (`popularite.paires_etoiles_directes`).
- Le plateau 0,78-0,80 de la popularité mesurée entre les quantiles 2 % et 30 % (constat 4) : repris du commentaire du code, non rejoué.
- La compatibilité d'une grille avec 3 autres déjà tirées : borne grossière (constat 6), pas énumération.
- Le nombre réel de grilles jouées par an : l'historique du registre n'a pas été exploité, seuls les maxima de budget.
