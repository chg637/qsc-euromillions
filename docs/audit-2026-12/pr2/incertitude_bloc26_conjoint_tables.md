# Résultats générés (graine 20261219, 2000 réplications, blocs de 26 tirages)

Chaque cellule : médiane [intervalle à 95 % par percentiles]. Généré par `tools/incertitude_r7.py`, ne pas éditer à la main.

## 1. Validation hors échantillon, table ré-estimée à chaque réplique

| Quantité | Point (données réelles) | Bootstrap imbriqué | Intervalle basique |
|---|---|---|---|
| R2 hors échantillon, numéros | 0.554 | 0.519 [0.465 ; 0.562] | [0.545 ; 0.642] |
| Pente de calibration, numéros | 0.953 | 0.909 [0.842 ; 0.967] | [0.938 ; 1.063] |
| Calibration du décile le moins joué | 1.100 | 1.088 [1.023 ; 1.158] | [1.041 ; 1.177] |
| R2 hors échantillon, étoiles | 0.387 | 0.375 [0.312 ; 0.431] | [0.343 ; 0.462] |
| Pente de calibration, étoiles | 0.845 | 0.830 [0.734 ; 0.929] | [0.761 ; 0.956] |

## 2. Univers de 17 et de 33 paires, mêmes tirages de test (popularité observée de la paire tirée, 1 = moyenne)

| Groupe de paires | Tirages (point) | Point | Bootstrap imbriqué | Rapport à la moyenne de toutes les paires (utilisé pour l'économie) |
|---|---|---|---|---|
| 17 paires les moins jouées (ancien univers) | 217 | 0.800 | 0.799 [0.787 ; 0.811] | 0.794 [0.778 ; 0.810] |
| paires 18 à 33 (ajoutées quand l'univers passe à 33) | 192 | 0.925 | 0.923 [0.902 ; 0.938] | 0.916 [0.895 ; 0.937] |
| 33 paires les moins jouées (univers actuel) | 409 | 0.859 | 0.856 [0.843 ; 0.868] | 0.850 [0.836 ; 0.864] |
| 34 autres paires | 421 | 1.154 | 1.153 [1.132 ; 1.171] | 1.144 [1.129 ; 1.160] |
| toutes les paires (vaudrait 1 sans bruit) | 830 | 1.009 | 1.007 [0.992 ; 1.021] | 1 par construction |

Part des réplications où l'univers de 17 paires est moins populaire que celui de 33 : 1.000.

## 3. Popularité des numéros de l'univers du moteur selon six estimateurs (1 = grille uniforme)

| Estimateur | Médiane [IC 95 %] |
|---|---|
| E1_R7_brut | 0.668 [0.654 ; 0.684] |
| E2_calibre_decile1 | 0.727 [0.682 ; 0.775] |
| E3_plancher_moteur | 0.785 [0.785 ; 0.785] |
| E4_plateau_converti | 0.723 [0.659 ; 0.789] |
| E5_extrapolation_log | 0.727 [0.685 ; 0.766] |
| E6_plateau_brut_borne_haute | 0.840 [0.766 ; 0.915] |

Corrélation de Pearson entre estimateurs sur les réplications (E3, constant, exclu). Les estimateurs partagent les mêmes données et les mêmes hypothèses, ils ne sont pas indépendants.

| | E1_R7_brut | E2_calibre_decile1 | E4_plateau_converti | E5_extrapolation_log | E6_plateau_brut_borne_haute |
|---|---|---|---|---|---|
| E1_R7_brut | 1.00 | 0.26 | 0.02 | 0.18 | -0.02 |
| E2_calibre_decile1 | 0.26 | 1.00 | 0.43 | 0.78 | 0.46 |
| E4_plateau_converti | 0.02 | 0.43 | 1.00 | 0.67 | 0.99 |
| E5_extrapolation_log | 0.18 | 0.78 | 0.67 | 1.00 | 0.68 |
| E6_plateau_brut_borne_haute | -0.02 | 0.46 | 0.99 | 0.68 | 1.00 |

## 4. Gain de partage du jackpot face à une grille uniforme (jackpot seul)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.372 [0.356 ; 0.386] | 0.39 [0.37 ; 0.40] | 0.77 [0.74 ; 0.80] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.329 [0.288 ; 0.363] | 0.34 [0.30 ; 0.38] | 0.68 [0.60 ; 0.75] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.285 [0.275 ; 0.295] | 0.30 [0.29 ; 0.31] | 0.59 [0.57 ; 0.61] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.331 [0.281 ; 0.380] | 0.34 [0.29 ; 0.40] | 0.69 [0.59 ; 0.79] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.329 [0.295 ; 0.362] | 0.34 [0.31 ; 0.38] | 0.68 [0.61 ; 0.75] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.244 [0.187 ; 0.299] | 0.25 [0.19 ; 0.31] | 0.51 [0.39 ; 0.62] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 2.876 [2.756 ; 2.987] | 2.99 [2.87 ; 3.11] | 5.98 [5.73 ; 6.21] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 2.538 [2.226 ; 2.807] | 2.64 [2.31 ; 2.92] | 5.28 [4.63 ; 5.84] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 2.200 [2.124 ; 2.275] | 2.29 [2.21 ; 2.37] | 4.58 [4.42 ; 4.73] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 2.555 [2.170 ; 2.939] | 2.66 [2.26 ; 3.06] | 5.32 [4.51 ; 6.11] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 2.541 [2.278 ; 2.798] | 2.64 [2.37 ; 2.91] | 5.28 [4.74 ; 5.82] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 1.883 [1.440 ; 2.310] | 1.96 [1.50 ; 2.40] | 3.92 [2.99 ; 4.81] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 4.838 [4.635 ; 5.025] | 5.03 [4.82 ; 5.23] | 10.06 [9.64 ; 10.45] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 4.267 [3.741 ; 4.721] | 4.44 [3.89 ; 4.91] | 8.88 [7.78 ; 9.82] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 3.697 [3.569 ; 3.824] | 3.84 [3.71 ; 3.98] | 7.69 [7.42 ; 7.95] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 4.296 [3.647 ; 4.944] | 4.47 [3.79 ; 5.14] | 8.94 [7.59 ; 10.28] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 4.271 [3.829 ; 4.706] | 4.44 [3.98 ; 4.89] | 8.88 [7.96 ; 9.79] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 3.164 [2.417 ; 3.883] | 3.29 [2.51 ; 4.04] | 6.58 [5.03 ; 8.08] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 6.960 [6.667 ; 7.230] | 7.24 [6.93 ; 7.52] | 14.48 [13.87 ; 15.04] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 6.137 [5.378 ; 6.791] | 6.38 [5.59 ; 7.06] | 12.76 [11.19 ; 14.13] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 5.315 [5.131 ; 5.498] | 5.53 [5.34 ; 5.72] | 11.05 [10.67 ; 11.44] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 6.179 [5.243 ; 7.113] | 6.43 [5.45 ; 7.40] | 12.85 [10.91 ; 14.79] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 6.143 [5.505 ; 6.769] | 6.39 [5.72 ; 7.04] | 12.78 [11.45 ; 14.08] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 4.547 [3.472 ; 5.582] | 4.73 [3.61 ; 5.81] | 9.46 [7.22 ; 11.61] |

## 5. Coût du passage de 17 à 33 paires (positif = le 33 rapporte moins)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.033 [0.025 ; 0.041] | 0.03 [0.03 ; 0.04] | 0.07 [0.05 ; 0.09] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.036 [0.027 ; 0.045] | 0.04 [0.03 ; 0.05] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.039 [0.029 ; 0.048] | 0.04 [0.03 ; 0.05] | 0.08 [0.06 ; 0.10] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.036 [0.027 ; 0.045] | 0.04 [0.03 ; 0.05] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.036 [0.027 ; 0.045] | 0.04 [0.03 ; 0.05] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.041 [0.031 ; 0.052] | 0.04 [0.03 ; 0.05] | 0.09 [0.06 ; 0.11] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 0.259 [0.194 ; 0.324] | 0.27 [0.20 ; 0.34] | 0.54 [0.40 ; 0.67] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 0.280 [0.211 ; 0.349] | 0.29 [0.22 ; 0.36] | 0.58 [0.44 ; 0.73] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 0.300 [0.226 ; 0.377] | 0.31 [0.24 ; 0.39] | 0.62 [0.47 ; 0.78] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 0.278 [0.209 ; 0.351] | 0.29 [0.22 ; 0.36] | 0.58 [0.43 ; 0.73] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 0.280 [0.212 ; 0.351] | 0.29 [0.22 ; 0.37] | 0.58 [0.44 ; 0.73] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 0.320 [0.240 ; 0.402] | 0.33 [0.25 ; 0.42] | 0.66 [0.50 ; 0.84] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 0.437 [0.327 ; 0.548] | 0.45 [0.34 ; 0.57] | 0.91 [0.68 ; 1.14] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 0.473 [0.356 ; 0.589] | 0.49 [0.37 ; 0.61] | 0.98 [0.74 ; 1.22] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 0.506 [0.382 ; 0.636] | 0.53 [0.40 ; 0.66] | 1.05 [0.79 ; 1.32] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 0.470 [0.352 ; 0.592] | 0.49 [0.37 ; 0.62] | 0.98 [0.73 ; 1.23] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 0.472 [0.358 ; 0.592] | 0.49 [0.37 ; 0.62] | 0.98 [0.74 ; 1.23] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 0.539 [0.404 ; 0.676] | 0.56 [0.42 ; 0.70] | 1.12 [0.84 ; 1.41] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 0.630 [0.472 ; 0.790] | 0.66 [0.49 ; 0.82] | 1.31 [0.98 ; 1.64] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 0.683 [0.513 ; 0.849] | 0.71 [0.53 ; 0.88] | 1.42 [1.07 ; 1.77] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 0.730 [0.550 ; 0.916] | 0.76 [0.57 ; 0.95] | 1.52 [1.14 ; 1.91] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 0.678 [0.508 ; 0.854] | 0.70 [0.53 ; 0.89] | 1.41 [1.06 ; 1.78] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 0.681 [0.516 ; 0.854] | 0.71 [0.54 ; 0.89] | 1.42 [1.07 ; 1.78] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 0.776 [0.581 ; 0.974] | 0.81 [0.60 ; 1.01] | 1.61 [1.21 ; 2.03] |

## 5 bis. Référence « grille de popularité moyenne » contre référence hétérogène (estimateur E5, indépendance)

Gain moteur moins référence, en centimes par grille. « Moyenne » : grille de popularité 1 (calcul des tables 4 à 6). « Hétérogène » : espérance sur la distribution des popularités, grille tirée uniformément dans l'univers du moteur contre dans toutes les grilles.

| Scénario | Gain, référence moyenne | Gain, référence hétérogène | Écart (centimes) | Écart relatif (%) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | 0.329 [0.295 ; 0.362] | 0.327 [0.293 ; 0.360] | -0.002 [-0.002 ; -0.002] | -0.57 [-0.67 ; -0.49] |
| jackpot 100 M, ventes 29 M | 2.541 [2.278 ; 2.798] | 2.518 [2.256 ; 2.772] | -0.023 [-0.027 ; -0.020] | -0.90 [-1.05 ; -0.77] |
| jackpot 150 M, ventes 33 M | 4.271 [3.829 ; 4.706] | 4.228 [3.786 ; 4.657] | -0.043 [-0.051 ; -0.037] | -1.02 [-1.19 ; -0.87] |
| jackpot 200 M, ventes 36 M | 6.143 [5.505 ; 6.769] | 6.075 [5.438 ; 6.693] | -0.068 [-0.079 ; -0.058] | -1.11 [-1.29 ; -0.95] |

Sensibilité à la dispersion supposée des popularités (écart relatif en %, exposants de calibration multipliés par 0,5 puis par 2) :

| Scénario | dispersion x0,5 | dispersion x1 | dispersion x2 |
|---|---|---|---|
| jackpot 20 M, ventes 18 M | -0.14 [-0.17 ; -0.12] | -0.57 [-0.67 ; -0.49] | -2.33 [-2.74 ; -1.98] |
| jackpot 100 M, ventes 29 M | -0.23 [-0.26 ; -0.19] | -0.90 [-1.05 ; -0.77] | -3.65 [-4.28 ; -3.10] |
| jackpot 150 M, ventes 33 M | -0.26 [-0.30 ; -0.22] | -1.02 [-1.19 ; -0.87] | -4.11 [-4.81 ; -3.50] |
| jackpot 200 M, ventes 36 M | -0.28 [-0.32 ; -0.24] | -1.11 [-1.29 ; -0.95] | -4.45 [-5.21 ; -3.78] |

## 6. Sensibilité à la dépendance numéros/étoiles (estimateur E5)

| Scénario | gamma | Gain (centimes/grille) | Coût du 33 (centimes/grille) | Popularité des 33 paires |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | -2.0 | 0.383 [0.344 ; 0.422] | 0.062 [0.054 ; 0.070] | 0.764 [0.743 ; 0.785] |
| jackpot 20 M, ventes 18 M | -1.0 | 0.356 [0.320 ; 0.392] | 0.050 [0.041 ; 0.058] | 0.806 [0.790 ; 0.824] |
| jackpot 20 M, ventes 18 M | -0.5 | 0.343 [0.308 ; 0.377] | 0.043 [0.035 ; 0.052] | 0.828 [0.813 ; 0.844] |
| jackpot 20 M, ventes 18 M | +0.0 | 0.329 [0.295 ; 0.362] | 0.036 [0.027 ; 0.045] | 0.850 [0.836 ; 0.864] |
| jackpot 20 M, ventes 18 M | +0.5 | 0.315 [0.283 ; 0.346] | 0.028 [0.019 ; 0.038] | 0.872 [0.858 ; 0.887] |
| jackpot 20 M, ventes 18 M | +1.0 | 0.301 [0.270 ; 0.331] | 0.020 [0.011 ; 0.030] | 0.895 [0.879 ; 0.910] |
| jackpot 20 M, ventes 18 M | +1.5 | 0.286 [0.257 ; 0.315] | 0.011 [0.001 ; 0.022] | 0.918 [0.900 ; 0.935] |
| jackpot 20 M, ventes 18 M | +2.0 | 0.272 [0.244 ; 0.299] | 0.002 [-0.009 ; 0.014] | 0.940 [0.921 ; 0.961] |
| jackpot 20 M, ventes 18 M | emp | 0.315 [0.284 ; 0.345] | 0.028 [0.018 ; 0.038] | 0.873 [0.857 ; 0.889] |
| jackpot 100 M, ventes 29 M | -2.0 | 2.966 [2.658 ; 3.269] | 0.484 [0.420 ; 0.547] | 0.764 [0.743 ; 0.785] |
| jackpot 100 M, ventes 29 M | -1.0 | 2.756 [2.470 ; 3.038] | 0.389 [0.324 ; 0.456] | 0.806 [0.790 ; 0.824] |
| jackpot 100 M, ventes 29 M | -0.5 | 2.649 [2.374 ; 2.919] | 0.336 [0.270 ; 0.405] | 0.828 [0.813 ; 0.844] |
| jackpot 100 M, ventes 29 M | +0.0 | 2.541 [2.278 ; 2.798] | 0.280 [0.212 ; 0.351] | 0.850 [0.836 ; 0.864] |
| jackpot 100 M, ventes 29 M | +0.5 | 2.432 [2.181 ; 2.677] | 0.219 [0.148 ; 0.294] | 0.872 [0.858 ; 0.887] |
| jackpot 100 M, ventes 29 M | +1.0 | 2.321 [2.081 ; 2.557] | 0.156 [0.082 ; 0.235] | 0.895 [0.879 ; 0.910] |
| jackpot 100 M, ventes 29 M | +1.5 | 2.209 [1.981 ; 2.433] | 0.089 [0.009 ; 0.173] | 0.918 [0.900 ; 0.935] |
| jackpot 100 M, ventes 29 M | +2.0 | 2.096 [1.884 ; 2.308] | 0.019 [-0.067 ; 0.107] | 0.940 [0.921 ; 0.961] |
| jackpot 100 M, ventes 29 M | emp | 2.430 [2.189 ; 2.666] | 0.220 [0.142 ; 0.295] | 0.873 [0.857 ; 0.889] |
| jackpot 150 M, ventes 33 M | -2.0 | 4.989 [4.470 ; 5.501] | 0.818 [0.710 ; 0.924] | 0.764 [0.743 ; 0.785] |
| jackpot 150 M, ventes 33 M | -1.0 | 4.635 [4.153 ; 5.111] | 0.657 [0.547 ; 0.770] | 0.806 [0.790 ; 0.824] |
| jackpot 150 M, ventes 33 M | -0.5 | 4.454 [3.991 ; 4.910] | 0.567 [0.456 ; 0.683] | 0.828 [0.813 ; 0.844] |
| jackpot 150 M, ventes 33 M | +0.0 | 4.271 [3.829 ; 4.706] | 0.472 [0.358 ; 0.592] | 0.850 [0.836 ; 0.864] |
| jackpot 150 M, ventes 33 M | +0.5 | 4.087 [3.665 ; 4.502] | 0.370 [0.250 ; 0.496] | 0.872 [0.858 ; 0.887] |
| jackpot 150 M, ventes 33 M | +1.0 | 3.900 [3.497 ; 4.300] | 0.263 [0.138 ; 0.396] | 0.895 [0.879 ; 0.910] |
| jackpot 150 M, ventes 33 M | +1.5 | 3.712 [3.329 ; 4.091] | 0.150 [0.014 ; 0.292] | 0.918 [0.900 ; 0.935] |
| jackpot 150 M, ventes 33 M | +2.0 | 3.521 [3.164 ; 3.879] | 0.032 [-0.113 ; 0.181] | 0.940 [0.921 ; 0.961] |
| jackpot 150 M, ventes 33 M | emp | 4.085 [3.679 ; 4.483] | 0.371 [0.239 ; 0.498] | 0.873 [0.857 ; 0.889] |
| jackpot 200 M, ventes 36 M | -2.0 | 7.178 [6.429 ; 7.917] | 1.181 [1.025 ; 1.334] | 0.764 [0.743 ; 0.785] |
| jackpot 200 M, ventes 36 M | -1.0 | 6.667 [5.971 ; 7.354] | 0.948 [0.790 ; 1.110] | 0.806 [0.790 ; 0.824] |
| jackpot 200 M, ventes 36 M | -0.5 | 6.406 [5.738 ; 7.064] | 0.818 [0.659 ; 0.986] | 0.828 [0.813 ; 0.844] |
| jackpot 200 M, ventes 36 M | +0.0 | 6.143 [5.505 ; 6.769] | 0.681 [0.516 ; 0.854] | 0.850 [0.836 ; 0.864] |
| jackpot 200 M, ventes 36 M | +0.5 | 5.878 [5.269 ; 6.476] | 0.533 [0.360 ; 0.715] | 0.872 [0.858 ; 0.887] |
| jackpot 200 M, ventes 36 M | +1.0 | 5.608 [5.027 ; 6.184] | 0.379 [0.199 ; 0.570] | 0.895 [0.879 ; 0.910] |
| jackpot 200 M, ventes 36 M | +1.5 | 5.337 [4.784 ; 5.882] | 0.216 [0.021 ; 0.421] | 0.918 [0.900 ; 0.935] |
| jackpot 200 M, ventes 36 M | +2.0 | 5.061 [4.547 ; 5.577] | 0.046 [-0.163 ; 0.260] | 0.940 [0.921 ; 0.961] |
| jackpot 200 M, ventes 36 M | emp | 5.874 [5.289 ; 6.448] | 0.535 [0.345 ; 0.718] | 0.873 [0.857 ; 0.889] |

Estimation empirique de gamma : 0.503 [0.285 ; 0.719] ; pente de la paire : 0.800 [0.715 ; 0.898] ; effet direct des numéros : -0.014 [-0.063 ; 0.028].

## 7. Ventes estimées (W2 / 0,0670, SUPPOSÉ) selon le nombre de reports

| Période | Reports | Tirages | Médiane (M) | P10 | P90 |
|---|---|---|---|---|---|
| depuis_2020 | 0 report | 117 | 18.1 | 14.9 | 27.0 |
| depuis_2020 | 1-3 | 285 | 22.0 | 16.3 | 28.3 |
| depuis_2020 | 4-7 | 207 | 24.1 | 18.3 | 39.5 |
| depuis_2020 | 8-11 | 89 | 31.6 | 23.2 | 45.6 |
| depuis_2020 | 12+ | 27 | 37.1 | 30.4 | 58.6 |
| depuis_2024 | 0 report | 42 | 17.9 | 14.7 | 25.3 |
| depuis_2024 | 1-3 | 105 | 21.3 | 15.8 | 27.4 |
| depuis_2024 | 4-7 | 89 | 23.8 | 18.2 | 38.1 |
| depuis_2024 | 8-11 | 49 | 29.3 | 21.3 | 35.8 |
| depuis_2024 | 12+ | 23 | 36.1 | 30.3 | 55.6 |
