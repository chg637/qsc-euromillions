# Comparaison des procédures de bootstrap

Généré par `python3 tools/incertitude_r7.py --compare`. Médiane [IC 95 %] et largeur de l'intervalle.

| Quantité | blocs, indépendants par fenêtre (procédure principale) | blocs, réalisation conjointe | tirages indépendants | Largeur relative (blocs, réalisation conjointe / tirages indépendants contre blocs, indépendants par fenêtre (procédure principale)) |
|---|---|---|---|---|
| Popularité relative des 17 paires | 0.792 [0.781 ; 0.803] (largeur 0.021) | 0.794 [0.778 ; 0.810] (largeur 0.032) | 0.793 [0.778 ; 0.807] (largeur 0.029) | 1.50 / 1.33 |
| Popularité relative des 33 paires | 0.846 [0.835 ; 0.858] (largeur 0.022) | 0.850 [0.836 ; 0.864] (largeur 0.028) | 0.850 [0.837 ; 0.863] (largeur 0.025) | 1.27 / 1.14 |
| gamma empirique | 0.562 [0.387 ; 0.738] (largeur 0.351) | 0.503 [0.285 ; 0.719] (largeur 0.435) | 0.527 [0.315 ; 0.745] (largeur 0.430) | 1.24 / 1.23 |
| Pente de calibration, numéros | 0.904 [0.847 ; 0.962] (largeur 0.115) | 0.909 [0.842 ; 0.967] (largeur 0.125) | 0.905 [0.850 ; 0.965] (largeur 0.115) | 1.09 / 1.01 |
| Pente de calibration, étoiles | 0.816 [0.750 ; 0.880] (largeur 0.130) | 0.830 [0.734 ; 0.929] (largeur 0.195) | 0.820 [0.732 ; 0.917] (largeur 0.185) | 1.50 / 1.43 |
| Popularité E5 des numéros de l'univers | 0.730 [0.691 ; 0.767] (largeur 0.076) | 0.727 [0.685 ; 0.766] (largeur 0.082) | 0.728 [0.684 ; 0.771] (largeur 0.087) | 1.08 / 1.15 |
| Coût du 33 contre 17, centimes par grille, jackpot 100 M, ventes 29 M, E5 | 0.268 [0.222 ; 0.320] (largeur 0.097) | 0.280 [0.212 ; 0.351] (largeur 0.139) | 0.282 [0.232 ; 0.342] (largeur 0.111) | 1.43 / 1.13 |
| Gain de partage, centimes par grille, jackpot 100 M, ventes 29 M, E5 | 2.537 [2.310 ; 2.770] (largeur 0.460) | 2.541 [2.278 ; 2.798] (largeur 0.520) | 2.526 [2.274 ; 2.798] (largeur 0.524) | 1.13 / 1.14 |
| Coût du 33 contre 17, centimes par grille, jackpot 150 M, ventes 33 M, E5 | 0.453 [0.375 ; 0.539] (largeur 0.164) | 0.472 [0.358 ; 0.592] (largeur 0.235) | 0.477 [0.391 ; 0.578] (largeur 0.187) | 1.43 / 1.14 |
| Gain de partage, centimes par grille, jackpot 150 M, ventes 33 M, E5 | 4.265 [3.882 ; 4.659] (largeur 0.777) | 4.271 [3.829 ; 4.706] (largeur 0.877) | 4.247 [3.822 ; 4.705] (largeur 0.883) | 1.13 / 1.14 |
| Coût du 33 contre 17, centimes par grille, jackpot 200 M, ventes 36 M, E5 | 0.653 [0.541 ; 0.778] (largeur 0.236) | 0.681 [0.516 ; 0.854] (largeur 0.339) | 0.688 [0.564 ; 0.833] (largeur 0.269) | 1.43 / 1.14 |
| Gain de partage, centimes par grille, jackpot 200 M, ventes 36 M, E5 | 6.133 [5.582 ; 6.702] (largeur 1.120) | 6.143 [5.505 ; 6.769] (largeur 1.264) | 6.108 [5.495 ; 6.769] (largeur 1.274) | 1.13 / 1.14 |
