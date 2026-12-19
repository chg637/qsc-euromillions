# Résultats générés (graine 20261219, 2000 réplications, blocs de 0 tirages)

Chaque cellule : médiane [intervalle à 95 % par percentiles]. Généré par `tools/incertitude_r7.py`, ne pas éditer à la main.

## 1. Validation hors échantillon, table ré-estimée à chaque réplique

| Quantité | Point (données réelles) | Bootstrap imbriqué | Intervalle basique |
|---|---|---|---|
| R2 hors échantillon, numéros | 0.554 | 0.523 [0.477 ; 0.565] | [0.542 ; 0.630] |
| Pente de calibration, numéros | 0.953 | 0.905 [0.850 ; 0.965] | [0.940 ; 1.055] |
| Calibration du décile le moins joué | 1.100 | 1.095 [1.023 ; 1.167] | [1.033 ; 1.177] |
| R2 hors échantillon, étoiles | 0.387 | 0.369 [0.295 ; 0.437] | [0.337 ; 0.479] |
| Pente de calibration, étoiles | 0.845 | 0.820 [0.732 ; 0.917] | [0.773 ; 0.959] |

## 2. Univers de 17 et de 33 paires, mêmes tirages de test (popularité observée de la paire tirée, 1 = moyenne)

| Groupe de paires | Tirages (point) | Point | Bootstrap imbriqué | Rapport à la moyenne de toutes les paires (utilisé pour l'économie) |
|---|---|---|---|---|
| 17 paires les moins jouées (ancien univers) | 217 | 0.800 | 0.799 [0.790 ; 0.809] | 0.793 [0.778 ; 0.807] |
| paires 18 à 33 (ajoutées quand l'univers passe à 33) | 192 | 0.925 | 0.922 [0.908 ; 0.938] | 0.914 [0.897 ; 0.932] |
| 33 paires les moins jouées (univers actuel) | 409 | 0.859 | 0.857 [0.847 ; 0.867] | 0.850 [0.837 ; 0.863] |
| 34 autres paires | 421 | 1.154 | 1.153 [1.135 ; 1.171] | 1.143 [1.128 ; 1.158] |
| toutes les paires (vaudrait 1 sans bruit) | 830 | 1.009 | 1.008 [0.994 ; 1.023] | 1 par construction |

Part des réplications où l'univers de 17 paires est moins populaire que celui de 33 : 1.000.

## 3. Popularité des numéros de l'univers du moteur selon six estimateurs (1 = grille uniforme)

| Estimateur | Médiane [IC 95 %] |
|---|---|
| E1_R7_brut | 0.669 [0.655 ; 0.683] |
| E2_calibre_decile1 | 0.732 [0.681 ; 0.782] |
| E3_plancher_moteur | 0.785 [0.785 ; 0.785] |
| E4_plateau_converti | 0.725 [0.661 ; 0.791] |
| E5_extrapolation_log | 0.728 [0.684 ; 0.771] |
| E6_plateau_brut_borne_haute | 0.844 [0.769 ; 0.922] |

Corrélation de Pearson entre estimateurs sur les réplications (E3, constant, exclu). Les estimateurs partagent les mêmes données et les mêmes hypothèses, ils ne sont pas indépendants.

| | E1_R7_brut | E2_calibre_decile1 | E4_plateau_converti | E5_extrapolation_log | E6_plateau_brut_borne_haute |
|---|---|---|---|---|---|
| E1_R7_brut | 1.00 | 0.30 | 0.00 | 0.14 | 0.01 |
| E2_calibre_decile1 | 0.30 | 1.00 | 0.47 | 0.79 | 0.51 |
| E4_plateau_converti | 0.00 | 0.47 | 1.00 | 0.69 | 0.99 |
| E5_extrapolation_log | 0.14 | 0.79 | 0.69 | 1.00 | 0.71 |
| E6_plateau_brut_borne_haute | 0.01 | 0.51 | 0.99 | 0.71 | 1.00 |

## 4. Gain de partage du jackpot face à une grille uniforme (jackpot seul)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.372 [0.358 ; 0.384] | 0.39 [0.37 ; 0.40] | 0.77 [0.74 ; 0.80] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.325 [0.286 ; 0.362] | 0.34 [0.30 ; 0.38] | 0.68 [0.59 ; 0.75] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.285 [0.277 ; 0.294] | 0.30 [0.29 ; 0.31] | 0.59 [0.58 ; 0.61] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.330 [0.281 ; 0.378] | 0.34 [0.29 ; 0.39] | 0.69 [0.58 ; 0.79] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.327 [0.295 ; 0.362] | 0.34 [0.31 ; 0.38] | 0.68 [0.61 ; 0.75] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.242 [0.185 ; 0.298] | 0.25 [0.19 ; 0.31] | 0.50 [0.39 ; 0.62] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 2.877 [2.768 ; 2.974] | 2.99 [2.88 ; 3.09] | 5.98 [5.76 ; 6.19] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 2.508 [2.207 ; 2.798] | 2.61 [2.29 ; 2.91] | 5.22 [4.59 ; 5.82] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 2.203 [2.134 ; 2.270] | 2.29 [2.22 ; 2.36] | 4.58 [4.44 ; 4.72] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 2.547 [2.167 ; 2.928] | 2.65 [2.25 ; 3.04] | 5.30 [4.51 ; 6.09] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 2.526 [2.274 ; 2.798] | 2.63 [2.37 ; 2.91] | 5.25 [4.73 ; 5.82] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 1.867 [1.426 ; 2.302] | 1.94 [1.48 ; 2.39] | 3.88 [2.97 ; 4.79] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 4.839 [4.654 ; 5.004] | 5.03 [4.84 ; 5.20] | 10.07 [9.68 ; 10.41] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 4.217 [3.708 ; 4.707] | 4.39 [3.86 ; 4.89] | 8.77 [7.71 ; 9.79] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 3.701 [3.586 ; 3.814] | 3.85 [3.73 ; 3.97] | 7.70 [7.46 ; 7.93] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 4.282 [3.641 ; 4.925] | 4.45 [3.79 ; 5.12] | 8.91 [7.57 ; 10.24] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 4.247 [3.822 ; 4.705] | 4.42 [3.97 ; 4.89] | 8.83 [7.95 ; 9.79] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 3.136 [2.393 ; 3.868] | 3.26 [2.49 ; 4.02] | 6.52 [4.98 ; 8.05] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 6.962 [6.695 ; 7.199] | 7.24 [6.96 ; 7.49] | 14.48 [13.93 ; 14.97] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 6.064 [5.331 ; 6.770] | 6.31 [5.54 ; 7.04] | 12.61 [11.09 ; 14.08] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 5.321 [5.155 ; 5.484] | 5.53 [5.36 ; 5.70] | 11.07 [10.72 ; 11.41] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 6.159 [5.235 ; 7.085] | 6.41 [5.44 ; 7.37] | 12.81 [10.89 ; 14.74] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 6.108 [5.495 ; 6.769] | 6.35 [5.71 ; 7.04] | 12.70 [11.43 ; 14.08] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 4.507 [3.438 ; 5.562] | 4.69 [3.58 ; 5.78] | 9.38 [7.15 ; 11.57] |

## 5. Coût du passage de 17 à 33 paires (positif = le 33 rapporte moins)

Centimes par grille, puis euros par an pour 104 grilles/an (1 par tirage) et 208 grilles/an (budget 520 EUR tout en EuroMillions).

| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | E1_R7_brut | 0.033 [0.027 ; 0.040] | 0.03 [0.03 ; 0.04] | 0.07 [0.06 ; 0.08] |
| jackpot 20 M, ventes 18 M | E2_calibre_decile1 | 0.036 [0.030 ; 0.044] | 0.04 [0.03 ; 0.05] | 0.08 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E3_plancher_moteur | 0.039 [0.032 ; 0.047] | 0.04 [0.03 ; 0.05] | 0.08 [0.07 ; 0.10] |
| jackpot 20 M, ventes 18 M | E4_plateau_converti | 0.036 [0.029 ; 0.044] | 0.04 [0.03 ; 0.05] | 0.07 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E5_extrapolation_log | 0.036 [0.030 ; 0.044] | 0.04 [0.03 ; 0.05] | 0.08 [0.06 ; 0.09] |
| jackpot 20 M, ventes 18 M | E6_plateau_brut_borne_haute | 0.042 [0.034 ; 0.051] | 0.04 [0.03 ; 0.05] | 0.09 [0.07 ; 0.11] |
| jackpot 100 M, ventes 29 M | E1_R7_brut | 0.262 [0.214 ; 0.314] | 0.27 [0.22 ; 0.33] | 0.54 [0.44 ; 0.65] |
| jackpot 100 M, ventes 29 M | E2_calibre_decile1 | 0.285 [0.232 ; 0.344] | 0.30 [0.24 ; 0.36] | 0.59 [0.48 ; 0.72] |
| jackpot 100 M, ventes 29 M | E3_plancher_moteur | 0.303 [0.248 ; 0.363] | 0.32 [0.26 ; 0.38] | 0.63 [0.52 ; 0.76] |
| jackpot 100 M, ventes 29 M | E4_plateau_converti | 0.281 [0.226 ; 0.344] | 0.29 [0.24 ; 0.36] | 0.59 [0.47 ; 0.72] |
| jackpot 100 M, ventes 29 M | E5_extrapolation_log | 0.282 [0.232 ; 0.342] | 0.29 [0.24 ; 0.36] | 0.59 [0.48 ; 0.71] |
| jackpot 100 M, ventes 29 M | E6_plateau_brut_borne_haute | 0.323 [0.260 ; 0.394] | 0.34 [0.27 ; 0.41] | 0.67 [0.54 ; 0.82] |
| jackpot 150 M, ventes 33 M | E1_R7_brut | 0.442 [0.361 ; 0.530] | 0.46 [0.38 ; 0.55] | 0.92 [0.75 ; 1.10] |
| jackpot 150 M, ventes 33 M | E2_calibre_decile1 | 0.481 [0.392 ; 0.580] | 0.50 [0.41 ; 0.60] | 1.00 [0.82 ; 1.21] |
| jackpot 150 M, ventes 33 M | E3_plancher_moteur | 0.511 [0.419 ; 0.613] | 0.53 [0.44 ; 0.64] | 1.06 [0.87 ; 1.27] |
| jackpot 150 M, ventes 33 M | E4_plateau_converti | 0.475 [0.382 ; 0.581] | 0.49 [0.40 ; 0.60] | 0.99 [0.79 ; 1.21] |
| jackpot 150 M, ventes 33 M | E5_extrapolation_log | 0.477 [0.391 ; 0.578] | 0.50 [0.41 ; 0.60] | 0.99 [0.81 ; 1.20] |
| jackpot 150 M, ventes 33 M | E6_plateau_brut_borne_haute | 0.545 [0.438 ; 0.664] | 0.57 [0.46 ; 0.69] | 1.13 [0.91 ; 1.38] |
| jackpot 200 M, ventes 36 M | E1_R7_brut | 0.638 [0.522 ; 0.766] | 0.66 [0.54 ; 0.80] | 1.33 [1.08 ; 1.59] |
| jackpot 200 M, ventes 36 M | E2_calibre_decile1 | 0.693 [0.565 ; 0.837] | 0.72 [0.59 ; 0.87] | 1.44 [1.18 ; 1.74] |
| jackpot 200 M, ventes 36 M | E3_plancher_moteur | 0.737 [0.604 ; 0.883] | 0.77 [0.63 ; 0.92] | 1.53 [1.26 ; 1.84] |
| jackpot 200 M, ventes 36 M | E4_plateau_converti | 0.685 [0.551 ; 0.837] | 0.71 [0.57 ; 0.87] | 1.42 [1.15 ; 1.74] |
| jackpot 200 M, ventes 36 M | E5_extrapolation_log | 0.688 [0.564 ; 0.833] | 0.72 [0.59 ; 0.87] | 1.43 [1.17 ; 1.73] |
| jackpot 200 M, ventes 36 M | E6_plateau_brut_borne_haute | 0.786 [0.632 ; 0.956] | 0.82 [0.66 ; 0.99] | 1.63 [1.31 ; 1.99] |

## 5 bis. Référence « grille de popularité moyenne » contre référence hétérogène (estimateur E5, indépendance)

Gain moteur moins référence, en centimes par grille. « Moyenne » : grille de popularité 1 (calcul des tables 4 à 6). « Hétérogène » : espérance sur la distribution des popularités, grille tirée uniformément dans l'univers du moteur contre dans toutes les grilles.

| Scénario | Gain, référence moyenne | Gain, référence hétérogène | Écart (centimes) | Écart relatif (%) |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | 0.327 [0.295 ; 0.362] | 0.325 [0.293 ; 0.360] | -0.002 [-0.002 ; -0.002] | -0.57 [-0.67 ; -0.49] |
| jackpot 100 M, ventes 29 M | 2.526 [2.274 ; 2.798] | 2.504 [2.253 ; 2.775] | -0.023 [-0.026 ; -0.020] | -0.90 [-1.05 ; -0.77] |
| jackpot 150 M, ventes 33 M | 4.247 [3.822 ; 4.705] | 4.205 [3.781 ; 4.662] | -0.043 [-0.050 ; -0.037] | -1.01 [-1.19 ; -0.87] |
| jackpot 200 M, ventes 36 M | 6.108 [5.495 ; 6.769] | 6.042 [5.431 ; 6.701] | -0.067 [-0.077 ; -0.058] | -1.10 [-1.29 ; -0.95] |

Sensibilité à la dispersion supposée des popularités (écart relatif en %, exposants de calibration multipliés par 0,5 puis par 2) :

| Scénario | dispersion x0,5 | dispersion x1 | dispersion x2 |
|---|---|---|---|
| jackpot 20 M, ventes 18 M | -0.14 [-0.17 ; -0.12] | -0.57 [-0.67 ; -0.49] | -2.31 [-2.72 ; -1.98] |
| jackpot 100 M, ventes 29 M | -0.23 [-0.26 ; -0.19] | -0.90 [-1.05 ; -0.77] | -3.62 [-4.25 ; -3.11] |
| jackpot 150 M, ventes 33 M | -0.26 [-0.30 ; -0.22] | -1.01 [-1.19 ; -0.87] | -4.08 [-4.78 ; -3.50] |
| jackpot 200 M, ventes 36 M | -0.28 [-0.32 ; -0.24] | -1.10 [-1.29 ; -0.95] | -4.41 [-5.18 ; -3.79] |

## 6. Sensibilité à la dépendance numéros/étoiles (estimateur E5)

| Scénario | gamma | Gain (centimes/grille) | Coût du 33 (centimes/grille) | Popularité des 33 paires |
|---|---|---|---|---|
| jackpot 20 M, ventes 18 M | -2.0 | 0.382 [0.342 ; 0.422] | 0.062 [0.056 ; 0.068] | 0.765 [0.744 ; 0.784] |
| jackpot 20 M, ventes 18 M | -1.0 | 0.355 [0.319 ; 0.392] | 0.050 [0.044 ; 0.057] | 0.807 [0.791 ; 0.821] |
| jackpot 20 M, ventes 18 M | -0.5 | 0.341 [0.307 ; 0.377] | 0.043 [0.037 ; 0.051] | 0.828 [0.815 ; 0.842] |
| jackpot 20 M, ventes 18 M | +0.0 | 0.327 [0.295 ; 0.362] | 0.036 [0.030 ; 0.044] | 0.850 [0.837 ; 0.863] |
| jackpot 20 M, ventes 18 M | +0.5 | 0.313 [0.282 ; 0.346] | 0.029 [0.022 ; 0.037] | 0.872 [0.858 ; 0.886] |
| jackpot 20 M, ventes 18 M | +1.0 | 0.299 [0.270 ; 0.331] | 0.021 [0.013 ; 0.030] | 0.894 [0.878 ; 0.910] |
| jackpot 20 M, ventes 18 M | +1.5 | 0.285 [0.258 ; 0.315] | 0.012 [0.003 ; 0.022] | 0.916 [0.898 ; 0.935] |
| jackpot 20 M, ventes 18 M | +2.0 | 0.271 [0.245 ; 0.298] | 0.003 [-0.007 ; 0.014] | 0.939 [0.918 ; 0.961] |
| jackpot 20 M, ventes 18 M | emp | 0.312 [0.281 ; 0.344] | 0.028 [0.020 ; 0.037] | 0.873 [0.856 ; 0.890] |
| jackpot 100 M, ventes 29 M | -2.0 | 2.952 [2.645 ; 3.272] | 0.487 [0.440 ; 0.536] | 0.765 [0.744 ; 0.784] |
| jackpot 100 M, ventes 29 M | -1.0 | 2.741 [2.462 ; 3.037] | 0.391 [0.343 ; 0.444] | 0.807 [0.791 ; 0.821] |
| jackpot 100 M, ventes 29 M | -0.5 | 2.634 [2.367 ; 2.918] | 0.339 [0.290 ; 0.395] | 0.828 [0.815 ; 0.842] |
| jackpot 100 M, ventes 29 M | +0.0 | 2.526 [2.274 ; 2.798] | 0.282 [0.232 ; 0.342] | 0.850 [0.837 ; 0.863] |
| jackpot 100 M, ventes 29 M | +0.5 | 2.418 [2.177 ; 2.677] | 0.223 [0.169 ; 0.288] | 0.872 [0.858 ; 0.886] |
| jackpot 100 M, ventes 29 M | +1.0 | 2.309 [2.083 ; 2.554] | 0.160 [0.100 ; 0.232] | 0.894 [0.878 ; 0.910] |
| jackpot 100 M, ventes 29 M | +1.5 | 2.198 [1.989 ; 2.429] | 0.094 [0.025 ; 0.173] | 0.916 [0.898 ; 0.935] |
| jackpot 100 M, ventes 29 M | +2.0 | 2.087 [1.889 ; 2.303] | 0.025 [-0.053 ; 0.112] | 0.939 [0.918 ; 0.961] |
| jackpot 100 M, ventes 29 M | emp | 2.411 [2.168 ; 2.663] | 0.221 [0.155 ; 0.291] | 0.873 [0.856 ; 0.890] |
| jackpot 150 M, ventes 33 M | -2.0 | 4.966 [4.447 ; 5.506] | 0.823 [0.744 ; 0.905] | 0.765 [0.744 ; 0.784] |
| jackpot 150 M, ventes 33 M | -1.0 | 4.609 [4.140 ; 5.109] | 0.661 [0.579 ; 0.750] | 0.807 [0.791 ; 0.821] |
| jackpot 150 M, ventes 33 M | -0.5 | 4.430 [3.979 ; 4.909] | 0.572 [0.489 ; 0.666] | 0.828 [0.815 ; 0.842] |
| jackpot 150 M, ventes 33 M | +0.0 | 4.247 [3.822 ; 4.705] | 0.477 [0.391 ; 0.578] | 0.850 [0.837 ; 0.863] |
| jackpot 150 M, ventes 33 M | +0.5 | 4.065 [3.658 ; 4.501] | 0.376 [0.285 ; 0.486] | 0.872 [0.858 ; 0.886] |
| jackpot 150 M, ventes 33 M | +1.0 | 3.880 [3.500 ; 4.294] | 0.270 [0.169 ; 0.392] | 0.894 [0.878 ; 0.910] |
| jackpot 150 M, ventes 33 M | +1.5 | 3.693 [3.341 ; 4.083] | 0.159 [0.042 ; 0.292] | 0.916 [0.898 ; 0.935] |
| jackpot 150 M, ventes 33 M | +2.0 | 3.507 [3.173 ; 3.870] | 0.043 [-0.089 ; 0.189] | 0.939 [0.918 ; 0.961] |
| jackpot 150 M, ventes 33 M | emp | 4.052 [3.644 ; 4.477] | 0.372 [0.261 ; 0.491] | 0.873 [0.856 ; 0.890] |
| jackpot 200 M, ventes 36 M | -2.0 | 7.145 [6.397 ; 7.925] | 1.188 [1.074 ; 1.307] | 0.765 [0.744 ; 0.784] |
| jackpot 200 M, ventes 36 M | -1.0 | 6.630 [5.953 ; 7.352] | 0.954 [0.836 ; 1.083] | 0.807 [0.791 ; 0.821] |
| jackpot 200 M, ventes 36 M | -0.5 | 6.371 [5.721 ; 7.063] | 0.825 [0.705 ; 0.961] | 0.828 [0.815 ; 0.842] |
| jackpot 200 M, ventes 36 M | +0.0 | 6.108 [5.495 ; 6.769] | 0.688 [0.564 ; 0.833] | 0.850 [0.837 ; 0.863] |
| jackpot 200 M, ventes 36 M | +0.5 | 5.845 [5.259 ; 6.474] | 0.542 [0.411 ; 0.700] | 0.872 [0.858 ; 0.886] |
| jackpot 200 M, ventes 36 M | +1.0 | 5.579 [5.030 ; 6.175] | 0.389 [0.244 ; 0.565] | 0.894 [0.878 ; 0.910] |
| jackpot 200 M, ventes 36 M | +1.5 | 5.310 [4.803 ; 5.871] | 0.229 [0.061 ; 0.421] | 0.916 [0.898 ; 0.935] |
| jackpot 200 M, ventes 36 M | +2.0 | 5.041 [4.560 ; 5.564] | 0.061 [-0.128 ; 0.272] | 0.939 [0.918 ; 0.961] |
| jackpot 200 M, ventes 36 M | emp | 5.827 [5.238 ; 6.439] | 0.537 [0.377 ; 0.708] | 0.873 [0.856 ; 0.890] |

Estimation empirique de gamma : 0.527 [0.315 ; 0.745] ; pente de la paire : 0.793 [0.736 ; 0.852] ; effet direct des numéros : -0.009 [-0.049 ; 0.030].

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
