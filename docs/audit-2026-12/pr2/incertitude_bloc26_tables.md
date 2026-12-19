# Résultats générés (graine 20261219, 2000 réplications, blocs de 26 tirages)

Chaque cellule : médiane [intervalle à 95 % par percentiles]. Généré par `tools/incertitude_r7.py`, ne pas éditer à la main.

## 1. Validation hors échantillon, table ré-estimée à chaque réplique

| Quantité | Point (données réelles) | Bootstrap imbriqué | Intervalle basique |
|---|---|---|---|
| R2 hors échantillon, numéros | 0.554 | 0.515 [0.471 ; 0.550] | [0.557 ; 0.636] |
| Pente de calibration, numéros | 0.953 | 0.904 [0.847 ; 0.962] | [0.943 ; 1.058] |
| Calibration du décile le moins joué | 1.100 | 1.096 [1.033 ; 1.161] | [1.039 ; 1.166] |
| R2 hors échantillon, étoiles | 0.387 | 0.364 [0.312 ; 0.413] | [0.360 ; 0.462] |
| Pente de calibration, étoiles | 0.845 | 0.816 [0.750 ; 0.880] | [0.810 ; 0.940] |

## 2. Univers de 17 et de 33 paires, mêmes tirages de test (popularité observée de la paire tirée, 1 = moyenne)

| Groupe de paires | Tirages (point) | Point | Bootstrap imbriqué | Rapport à la moyenne de toutes les paires (utilisé pour l'économie) |
|---|---|---|---|---|
| 17 paires les moins jouées (ancien univers) | 217 | 0.800 | 0.801 [0.793 ; 0.809] | 0.792 [0.781 ; 0.803] |
| paires 18 à 33 (ajoutées quand l'univers passe à 33) | 192 | 0.925 | 0.917 [0.905 ; 0.930] | 0.907 [0.890 ; 0.926] |
| 33 paires les moins jouées (univers actuel) | 409 | 0.859 | 0.855 [0.847 ; 0.864] | 0.846 [0.835 ; 0.858] |
| 34 autres paires | 421 | 1.154 | 1.155 [1.138 ; 1.172] | 1.142 [1.130 ; 1.155] |
| toutes les paires (vaudrait 1 sans bruit) | 830 | 1.009 | 1.011 [0.998 ; 1.024] | 1 par construction |

Part des réplications où l'univers de 17 paires est moins populaire que celui de 33 : 1.000.

## 3. Popularité des numéros de l'univers du moteur selon six estimateurs (1 = grille uniforme)

| Estimateur | Médiane [IC 95 %] |
|---|---|
| E1_R7_brut | 0.668 [0.653 ; 0.683] |
| E2_calibre_decile1 | 0.733 [0.687 ; 0.777] |
| E3_plancher_moteur | 0.785 [0.785 ; 0.785] |
| E4_plateau_converti | 0.731 [0.673 ; 0.788] |
| E5_extrapolation_log | 0.730 [0.691 ; 0.767] |
| E6_plateau_brut_borne_haute | 0.851 [0.786 ; 0.915] |

Corrélation de Pearson entre estimateurs sur les réplications (E3, constant, exclu). Les estimateurs partagent les mêmes données et les mêmes hypothèses, ils ne sont pas indépendants.

| | E1_R7_brut | E2_calibre_decile1 | E4_plateau_converti | E5_extrapolation_log | E6_plateau_brut_borne_haute |
|---|---|---|---|---|---|
| E1_R7_brut | 1.00 | 0.38 | 0.03 | 0.17 | 0.03 |
| E2_calibre_decile1 | 0.38 | 1.00 | 0.39 | 0.73 | 0.42 |
| E4_plateau_converti | 0.03 | 0.39 | 1.00 | 0.65 | 0.99 |
| E5_extrapolation_log | 0.17 | 0.73 | 0.65 | 1.00 | 0.66 |
| E6_plateau_brut_borne_haute | 0.03 | 0.42 | 0.99 | 0.66 | 1.00 |

## 4. Gain de partage du jackpot face à une grille uniforme (jackpot seul)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.374 [0.361 ; 0.387] | 0.39 [0.38 ; 0.40] | 0.78 [0.75 ; 0.81] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.327 [0.293 ; 0.361] | 0.34 [0.30 ; 0.38] | 0.68 [0.61 ; 0.75] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.288 [0.280 ; 0.295] | 0.30 [0.29 ; 0.31] | 0.60 [0.58 ; 0.61] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.328 [0.286 ; 0.371] | 0.34 [0.30 ; 0.39] | 0.68 [0.60 ; 0.77] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.328 [0.299 ; 0.358] | 0.34 [0.31 ; 0.37] | 0.68 [0.62 ; 0.75] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.240 [0.191 ; 0.289] | 0.25 [0.20 ; 0.30] | 0.50 [0.40 ; 0.60] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 2.895 [2.794 ; 2.997] | 3.01 [2.91 ; 3.12] | 6.02 [5.81 ; 6.23] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 2.524 [2.259 ; 2.790] | 2.63 [2.35 ; 2.90] | 5.25 [4.70 ; 5.80] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 2.220 [2.160 ; 2.279] | 2.31 [2.25 ; 2.37] | 4.62 [4.49 ; 4.74] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 2.530 [2.207 ; 2.872] | 2.63 [2.30 ; 2.99] | 5.26 [4.59 ; 5.97] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 2.537 [2.310 ; 2.770] | 2.64 [2.40 ; 2.88] | 5.28 [4.80 ; 5.76] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 1.846 [1.473 ; 2.227] | 1.92 [1.53 ; 2.32] | 3.84 [3.06 ; 4.63] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 4.869 [4.699 ; 5.042] | 5.06 [4.89 ; 5.24] | 10.13 [9.77 ; 10.49] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 4.244 [3.796 ; 4.692] | 4.41 [3.95 ; 4.88] | 8.83 [7.90 ; 9.76] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 3.730 [3.629 ; 3.830] | 3.88 [3.77 ; 3.98] | 7.76 [7.55 ; 7.97] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 4.254 [3.709 ; 4.830] | 4.42 [3.86 ; 5.02] | 8.85 [7.72 ; 10.05] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 4.265 [3.882 ; 4.659] | 4.44 [4.04 ; 4.85] | 8.87 [8.08 ; 9.69] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 3.100 [2.472 ; 3.743] | 3.22 [2.57 ; 3.89] | 6.45 [5.14 ; 7.79] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 7.005 [6.760 ; 7.255] | 7.29 [7.03 ; 7.55] | 14.57 [14.06 ; 15.09] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 6.104 [5.458 ; 6.749] | 6.35 [5.68 ; 7.02] | 12.70 [11.35 ; 14.04] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 5.363 [5.218 ; 5.507] | 5.58 [5.43 ; 5.73] | 11.15 [10.85 ; 11.45] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 6.118 [5.333 ; 6.949] | 6.36 [5.55 ; 7.23] | 12.72 [11.09 ; 14.45] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 6.133 [5.582 ; 6.702] | 6.38 [5.81 ; 6.97] | 12.76 [11.61 ; 13.94] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 4.456 [3.551 ; 5.381] | 4.63 [3.69 ; 5.60] | 9.27 [7.39 ; 11.19] |

## 5. Coût du passage de 17 à 33 paires (positif = le 33 rapporte moins)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.032 [0.026 ; 0.038] | 0.03 [0.03 ; 0.04] | 0.07 [0.05 ; 0.08] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.034 [0.028 ; 0.041] | 0.04 [0.03 ; 0.04] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.037 [0.031 ; 0.044] | 0.04 [0.03 ; 0.05] | 0.08 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.034 [0.028 ; 0.041] | 0.04 [0.03 ; 0.04] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.034 [0.028 ; 0.041] | 0.04 [0.03 ; 0.04] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.040 [0.033 ; 0.048] | 0.04 [0.03 ; 0.05] | 0.08 [0.07 ; 0.10] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 0.248 [0.207 ; 0.294] | 0.26 [0.21 ; 0.31] | 0.52 [0.43 ; 0.61] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 0.269 [0.222 ; 0.320] | 0.28 [0.23 ; 0.33] | 0.56 [0.46 ; 0.67] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 0.287 [0.239 ; 0.340] | 0.30 [0.25 ; 0.35] | 0.60 [0.50 ; 0.71] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 0.269 [0.222 ; 0.322] | 0.28 [0.23 ; 0.33] | 0.56 [0.46 ; 0.67] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 0.268 [0.222 ; 0.320] | 0.28 [0.23 ; 0.33] | 0.56 [0.46 ; 0.66] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 0.309 [0.255 ; 0.370] | 0.32 [0.27 ; 0.38] | 0.64 [0.53 ; 0.77] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 0.418 [0.349 ; 0.497] | 0.44 [0.36 ; 0.52] | 0.87 [0.73 ; 1.03] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 0.454 [0.375 ; 0.541] | 0.47 [0.39 ; 0.56] | 0.95 [0.78 ; 1.12] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 0.485 [0.403 ; 0.573] | 0.50 [0.42 ; 0.60] | 1.01 [0.84 ; 1.19] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 0.454 [0.374 ; 0.543] | 0.47 [0.39 ; 0.56] | 0.94 [0.78 ; 1.13] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 0.453 [0.375 ; 0.539] | 0.47 [0.39 ; 0.56] | 0.94 [0.78 ; 1.12] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 0.521 [0.430 ; 0.623] | 0.54 [0.45 ; 0.65] | 1.08 [0.89 ; 1.30] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 0.604 [0.504 ; 0.717] | 0.63 [0.52 ; 0.75] | 1.26 [1.05 ; 1.49] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 0.655 [0.541 ; 0.780] | 0.68 [0.56 ; 0.81] | 1.36 [1.13 ; 1.62] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 0.698 [0.582 ; 0.826] | 0.73 [0.60 ; 0.86] | 1.45 [1.21 ; 1.72] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 0.654 [0.540 ; 0.783] | 0.68 [0.56 ; 0.81] | 1.36 [1.12 ; 1.63] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 0.653 [0.541 ; 0.778] | 0.68 [0.56 ; 0.81] | 1.36 [1.13 ; 1.62] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 0.750 [0.619 ; 0.897] | 0.78 [0.64 ; 0.93] | 1.56 [1.29 ; 1.87] |

## 5 bis. Référence « grille de popularité moyenne » contre référence hétérogène (estimateur E5, indépendance)

Gain moteur moins référence, en centimes par grille. « Moyenne » : grille de popularité 1 (calcul des tables 4 à 6). « Hétérogène » : espérance sur la distribution des popularités, grille tirée uniformément dans l'univers du moteur contre dans toutes les grilles.

| Scénario | Gain, référence moyenne | Gain, référence hétérogène | Écart (centimes) | Écart relatif (%) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | 0.328 [0.299 ; 0.358] | 0.326 [0.298 ; 0.356] | -0.002 [-0.002 ; -0.002] | -0.56 [-0.64 ; -0.49] |
| jackpot 100 M, ventes 29 M | 2.537 [2.310 ; 2.770] | 2.514 [2.289 ; 2.746] | -0.022 [-0.026 ; -0.020] | -0.88 [-1.02 ; -0.77] |
| jackpot 150 M, ventes 33 M | 4.265 [3.882 ; 4.659] | 4.221 [3.842 ; 4.614] | -0.043 [-0.049 ; -0.037] | -1.00 [-1.15 ; -0.87] |
| jackpot 200 M, ventes 36 M | 6.133 [5.582 ; 6.702] | 6.065 [5.519 ; 6.632] | -0.067 [-0.076 ; -0.058] | -1.08 [-1.24 ; -0.95] |

Sensibilité à la dispersion supposée des popularités (écart relatif en %, exposants de calibration multipliés par 0,5 puis par 2) :

| Scénario | dispersion x0,5 | dispersion x1 | dispersion x2 |
|---|---|---|---|
| jackpot 20 M, ventes 18 M | -0.14 [-0.16 ; -0.12] | -0.56 [-0.64 ; -0.49] | -2.28 [-2.63 ; -1.99] |
| jackpot 100 M, ventes 29 M | -0.22 [-0.26 ; -0.19] | -0.88 [-1.02 ; -0.77] | -3.57 [-4.11 ; -3.11] |
| jackpot 150 M, ventes 33 M | -0.25 [-0.29 ; -0.22] | -1.00 [-1.15 ; -0.87] | -4.02 [-4.63 ; -3.51] |
| jackpot 200 M, ventes 36 M | -0.27 [-0.31 ; -0.24] | -1.08 [-1.24 ; -0.95] | -4.35 [-5.01 ; -3.80] |

## 6. Sensibilité à la dépendance numéros/étoiles (estimateur E5)

| Scénario | gamma | Gain (centimes/grille) | Coût du 33 (centimes/grille) | Popularité des 33 paires |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | -2.0 | 0.382 [0.347 ; 0.418] | 0.060 [0.055 ; 0.066] | 0.762 [0.745 ; 0.779] |
| jackpot 20 M, ventes 18 M | -1.0 | 0.356 [0.324 ; 0.389] | 0.048 [0.043 ; 0.054] | 0.804 [0.790 ; 0.817] |
| jackpot 20 M, ventes 18 M | -0.5 | 0.342 [0.312 ; 0.374] | 0.041 [0.036 ; 0.048] | 0.825 [0.813 ; 0.837] |
| jackpot 20 M, ventes 18 M | +0.0 | 0.328 [0.299 ; 0.358] | 0.034 [0.028 ; 0.041] | 0.846 [0.835 ; 0.858] |
| jackpot 20 M, ventes 18 M | +0.5 | 0.314 [0.287 ; 0.343] | 0.027 [0.021 ; 0.034] | 0.868 [0.856 ; 0.880] |
| jackpot 20 M, ventes 18 M | +1.0 | 0.301 [0.274 ; 0.328] | 0.019 [0.012 ; 0.026] | 0.890 [0.876 ; 0.904] |
| jackpot 20 M, ventes 18 M | +1.5 | 0.287 [0.262 ; 0.312] | 0.010 [0.002 ; 0.019] | 0.912 [0.896 ; 0.929] |
| jackpot 20 M, ventes 18 M | +2.0 | 0.272 [0.249 ; 0.296] | 0.001 [-0.008 ; 0.011] | 0.935 [0.915 ; 0.955] |
| jackpot 20 M, ventes 18 M | emp | 0.312 [0.285 ; 0.342] | 0.026 [0.019 ; 0.034] | 0.871 [0.858 ; 0.883] |
| jackpot 100 M, ventes 29 M | -2.0 | 2.957 [2.684 ; 3.238] | 0.473 [0.432 ; 0.516] | 0.762 [0.745 ; 0.779] |
| jackpot 100 M, ventes 29 M | -1.0 | 2.749 [2.500 ; 3.008] | 0.377 [0.334 ; 0.424] | 0.804 [0.790 ; 0.817] |
| jackpot 100 M, ventes 29 M | -0.5 | 2.643 [2.405 ; 2.890] | 0.324 [0.281 ; 0.372] | 0.825 [0.813 ; 0.837] |
| jackpot 100 M, ventes 29 M | +0.0 | 2.537 [2.310 ; 2.770] | 0.268 [0.222 ; 0.320] | 0.846 [0.835 ; 0.858] |
| jackpot 100 M, ventes 29 M | +0.5 | 2.428 [2.214 ; 2.652] | 0.209 [0.160 ; 0.263] | 0.868 [0.856 ; 0.880] |
| jackpot 100 M, ventes 29 M | +1.0 | 2.320 [2.117 ; 2.531] | 0.147 [0.092 ; 0.205] | 0.890 [0.876 ; 0.904] |
| jackpot 100 M, ventes 29 M | +1.5 | 2.211 [2.020 ; 2.410] | 0.081 [0.019 ; 0.144] | 0.912 [0.896 ; 0.929] |
| jackpot 100 M, ventes 29 M | +2.0 | 2.100 [1.922 ; 2.287] | 0.011 [-0.059 ; 0.082] | 0.935 [0.915 ; 0.955] |
| jackpot 100 M, ventes 29 M | emp | 2.413 [2.201 ; 2.641] | 0.202 [0.145 ; 0.265] | 0.871 [0.858 ; 0.883] |
| jackpot 150 M, ventes 33 M | -2.0 | 4.974 [4.513 ; 5.449] | 0.799 [0.729 ; 0.872] | 0.762 [0.745 ; 0.779] |
| jackpot 150 M, ventes 33 M | -1.0 | 4.623 [4.203 ; 5.061] | 0.637 [0.564 ; 0.716] | 0.804 [0.790 ; 0.817] |
| jackpot 150 M, ventes 33 M | -0.5 | 4.444 [4.043 ; 4.861] | 0.548 [0.475 ; 0.629] | 0.825 [0.813 ; 0.837] |
| jackpot 150 M, ventes 33 M | +0.0 | 4.265 [3.882 ; 4.659] | 0.453 [0.375 ; 0.539] | 0.846 [0.835 ; 0.858] |
| jackpot 150 M, ventes 33 M | +0.5 | 4.082 [3.721 ; 4.459] | 0.353 [0.271 ; 0.443] | 0.868 [0.856 ; 0.880] |
| jackpot 150 M, ventes 33 M | +1.0 | 3.899 [3.557 ; 4.255] | 0.248 [0.156 ; 0.346] | 0.890 [0.876 ; 0.904] |
| jackpot 150 M, ventes 33 M | +1.5 | 3.715 [3.393 ; 4.051] | 0.136 [0.032 ; 0.243] | 0.912 [0.896 ; 0.929] |
| jackpot 150 M, ventes 33 M | +2.0 | 3.529 [3.229 ; 3.844] | 0.018 [-0.099 ; 0.138] | 0.935 [0.915 ; 0.955] |
| jackpot 150 M, ventes 33 M | emp | 4.056 [3.698 ; 4.441] | 0.340 [0.244 ; 0.447] | 0.871 [0.858 ; 0.883] |
| jackpot 200 M, ventes 36 M | -2.0 | 7.156 [6.492 ; 7.842] | 1.154 [1.053 ; 1.259] | 0.762 [0.745 ; 0.779] |
| jackpot 200 M, ventes 36 M | -1.0 | 6.650 [6.045 ; 7.281] | 0.919 [0.814 ; 1.033] | 0.804 [0.790 ; 0.817] |
| jackpot 200 M, ventes 36 M | -0.5 | 6.392 [5.814 ; 6.993] | 0.790 [0.685 ; 0.907] | 0.825 [0.813 ; 0.837] |
| jackpot 200 M, ventes 36 M | +0.0 | 6.133 [5.582 ; 6.702] | 0.653 [0.541 ; 0.778] | 0.846 [0.835 ; 0.858] |
| jackpot 200 M, ventes 36 M | +0.5 | 5.869 [5.350 ; 6.413] | 0.509 [0.390 ; 0.639] | 0.868 [0.856 ; 0.880] |
| jackpot 200 M, ventes 36 M | +1.0 | 5.605 [5.114 ; 6.119] | 0.357 [0.225 ; 0.499] | 0.890 [0.876 ; 0.904] |
| jackpot 200 M, ventes 36 M | +1.5 | 5.341 [4.877 ; 5.825] | 0.196 [0.047 ; 0.350] | 0.912 [0.896 ; 0.929] |
| jackpot 200 M, ventes 36 M | +2.0 | 5.073 [4.640 ; 5.526] | 0.026 [-0.143 ; 0.199] | 0.935 [0.915 ; 0.955] |
| jackpot 200 M, ventes 36 M | emp | 5.832 [5.317 ; 6.387] | 0.491 [0.352 ; 0.644] | 0.871 [0.858 ; 0.883] |

Estimation empirique de gamma : 0.562 [0.387 ; 0.738] ; pente de la paire : 0.790 [0.734 ; 0.840] ; effet direct des numéros : -0.004 [-0.039 ; 0.031].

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
