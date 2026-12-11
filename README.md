# QSC EuroMillions v4.0

> ⚠️ Claude ne prédit pas les tirages. Le hasard est sans mémoire. Aucune analyse ne garantit un gain. EV nette structurellement négative (de −1,9 € par grille à 17 M€ de jackpot à −0,5 € au plafond de 250 M€). Les écarts backtestés sont du bruit statistique, mesuré comme tel — méthodologie documentée, pas un oracle.

Pipeline de sélection de grilles parmi les moins jouées (tirage uniforme dans l'univers impopulaire, diagnostic backtest publié pour mémoire, registre en euros, mise sous budget), exécuté automatiquement par GitHub Actions le matin de chaque tirage (mardi, vendredi — 08:10 Paris). La tâche Claude « QSC EuroMillions v4.0 — Tirage jour (mar/ven) » lit `output/latest.json` et le restitue ; si le run GitHub a été sauté, elle rejoue le pipeline versionné elle-même (sans écrire dans le dépôt).

## Lancer

Un seul point d'entrée pour les deux jeux (EuroMillions et Loto) :

```
python3 qsc.py jeux                       # jeux connus (fiches dans qsc_games.py)
python3 qsc.py run euromillions [options] # run du tirage du jour
python3 qsc.py run loto [options]
python3 qsc.py update loto [options]      # mise à jour des tirages
python3 qsc.py test                       # tests des deux jeux + golden
```

`qsc.py` n'est qu'un aiguilleur : il lance les scripts existants (`run_qsc.py`, `loto/run_loto.py`, `update_*`) dans le même dossier que les workflows et leur transmet les options telles quelles. Les workflows de production n'en dépendent pas encore.

## Contenu

| Fichier | Rôle |
|---|---|
| `euromillions_MASTER.csv` | Historique complet des tirages (`date;n1..n5;e1;e2`), mis à jour par l'Action. Source : [API pedromealha](https://euromillions.api.pedromealha.dev/). |
| `euromillions_PRIZES.csv` | Gagnants par rang à chaque tirage (`date;w5_2;…;w1_2`), append-only, même source. Sert à estimer la popularité (R7). |
| `popularite.py` | R7 : popularité relative des numéros et étoiles estimée sur les gagnants par rang (ratio 3 num./2 num., 2 ét./1 ét.), stdlib. |
| `qsc_euromillions.py` | Module : univers impopulaire (décile le moins populaire des C(50,5) sous la table R7, repli table R7 gelée), **tirage uniforme par seed** dans cet univers (A1), règle de mise 1/2/3/4 grilles sous budget annuel de 520 € (A2), 6 selectors backtestés en walk-forward step 1 à titre de diagnostic (null hypergéométrique exacte + max-statistic), étoiles par ère de pool 9/11/12, checklist. Plus de porteur, de rotation ni de consensus depuis l'audit du 04/11/2026. Les versions antérieures (v36 à v39) sont rangées dans `archive/`. |
| `test_euromillions.py` | Tests unitaires (`python3 test_euromillions.py`). |
| `tools/bilan_registre.py` | Hors pipeline (stdlib, lecture seule) : bilan en euros du registre par jeu et par régime, puissance statistique du registre. |
| `tools/analyse_etoiles.py` | Hors pipeline (stdlib) : biais de l'univers d'étoiles, options de correctif chiffrées. Rejeu : `python3 tools/analyse_etoiles.py` ; rapport `docs/audit-2026-12/chantier2_etoiles.md`. |
| `tools/validation_r7.py` | Hors pipeline (numpy) : validation de R7 hors échantillon (R², pente de calibration, stabilité, linéarisation, combinaison tirée, étoiles). Rejeu : `python3 tools/validation_r7.py` ; rapport dans `docs/audit-2026-12/chantier1_calibration_r7.md`. |
| `tools/check_r7_bornes.py`, `tools/r7_bornes.json` | CI (`.github/workflows/r7-validation.yml`, chaque PR) : rejoue `validation_r7.py` et échoue si la pente de calibration ou le R² hors échantillon sortent des bornes mesurées. Stdlib, numpy installé par le workflow. |
| `tools/simulation_partage.py` | Hors pipeline (stdlib) : Monte-Carlo du partage du jackpot, 5 000 tirages simulés, graine fixée. Rejeu : `python3 tools/simulation_partage.py` ; résultats dans `docs/audit-2026-12/`. |
| `tools/calibration_r7.py` | Hors pipeline (numpy) : calibration des pentes de `popularite.py` et contrôle croisé. |
| `popularite_gelee.json`, `tools/geler_table_r7.py`, `tools/validation_repli.py` | Repli du moteur : dernière table R7 gelée (remplace le proxy UK quand l'estimation du run échoue), son script de rafraîchissement et la mesure hors échantillon de son vieillissement (`docs/audit-2026-12/chantier5_repli_r7.md`). |
| `update_master.py` | Refresh append-only du CSV depuis l'API, refus d'écrire si l'intégrité casse, alimente `euromillions_PRIZES.csv`, conserve les réponses annuelles dans `output/api_cache/` (montants par rang), écrit `output/api_meta.json`. |
| `run_qsc.py` | Pipeline complet : jackpot officiel lu sur fdj.fr (repli estimation API), registre rapproché en euros, tirage des grilles → `output/latest.json`, `output/latest.html`, `output/registre.csv`, `output/history/<date>.json`. |
| `.github/workflows/qsc.yml` | Trois crons mar/ven (06:10, 09:10, 12:40 UTC) avec garde d'idempotence + `workflow_dispatch` (inputs `jackpot_meur`, `n_grilles`). |
| `PROMPT_tache_cloud_euromillions.md` | Prompt de la tâche Claude cloud (lecteur + fallback). |
| `RAPPORT_application_v40.md` | Application de l'audit du 04/11/2026 (sélection uniforme, mise sous budget, registre en euros). Les rapports antérieurs (v36 à v39) sont dans `archive/`. |

## Sorties publiées

- `output/latest.json` — grilles du jour, mise et budget, jackpot officiel, popularité, diagnostic backtest, registre rapproché en euros, `chat_summary` prêt à coller.
- `output/popularite.json` — table de popularité en vigueur pour le run (source, ρ par numéro/étoile, incertitudes).
- `output/latest.html` — tableau de bord autonome (grilles, mise, popularité R7, cumul protocole-vs-hasard en euros et partage observé, diagnostic, lexique).
- `output/registre.csv` — registre append-only : chaque grille jouée, rapprochée au run suivant avec le tirage réel, le rang atteint, le gain réel et les gagnants observés vs attendus.

## Lancer en local

```bash
python3 test_euromillions.py
python3 update_master.py            # ~15 s, dépend de l'API
python3 run_qsc.py [--jackpot 95] [--no-fdj]   # ~30 s (5 000 simulations null)
```

## Registre d'évaluation à l'avance et ce qu'il peut prouver

`output/registre.csv` (EuroMillions) et `loto/output/registre.csv` (Loto) sont les registres d'évaluation à l'avance. Chaque grille y est écrite par le run du jour **avant** le tirage (ligne sans résultat, `run_date` inférieure ou égale à `draw_date`, commit daté avant le tirage de 20 h dans l'historique Git). Le run suivant la rapproche du tirage réel : numéros et étoiles trouvés, rang, gain réel, gagnants observés et attendus. La mise est le prix de la grille (2,50 € EuroMillions, 2,20 € Loto). Rien n'est réécrit après coup : le registre est append-only.

Bilan en euros, par jeu et par régime (avant et après la v4.0) : `python3 tools/bilan_registre.py` (lecture seule).

**Ce que ce registre ne peut pas démontrer.** Avec une centaine de tirages par an, aucun gain ne peut être démontré, ni même un avantage. Le gain d'une grille a un écart-type d'environ 100 € hors jackpot (calculé) ; l'avantage espéré de la méthode est de l'ordre de 0,04 € par grille (supposé, chantiers 1 et 2 de l'audit de 12/2026). Le détecter demanderait de l'ordre de 50 millions de grilles. La probabilité de gagner le jackpot reste de 1 chance sur 139 838 160 par grille. Le registre peut seulement attester du **comportement du moteur** (grilles écrites à l'avance, règle de mise respectée, budget respecté, gains et pertes enregistrés tels quels), pas d'un résultat.

Limite : la date d'un commit est celle de l'auteur ; la preuve de l'avance est l'heure de réception de la poussée par GitHub, à consulter dans l'historique du dépôt.

## QSC Loto (dossier `loto/`) — v2.0

Réactivé le 07/11/2026 avec le module Loto v2.0, aligné sur la v4.0 de l'EuroMillions : tirage uniforme dans l'univers des 10 % de grilles les moins jouées (numéro Chance dans les 3 les moins joués), 1 grille par tirage (+1 à 100, 150 et 200 M€), budget de 520 € par an **commun** aux deux jeux, jackpot officiel lu sur fdj.fr, registre en euros, EV nette théorique par grille. Plus de porteur, de rotation ni de consensus. Tirages lundi / mercredi / samedi. Détails et constats : `RAPPORT_application_loto_v20.md`.

| Fichier | Rôle |
|---|---|
| `loto/loto_MASTER.csv`, `loto/loto_PRIZES.csv` | Historique officiel FDJ (tirages ; gagnants par rang, règle 6 rangs 2008-2017 puis 9 rangs). |
| `loto/qsc_loto.py`, `loto/popularite_loto.py` | Module (sélection uniforme, rangs, ventes, EV, backtest diagnostic) et estimateur de popularité (stdlib). |
| `loto/update_loto.py`, `loto/run_loto.py` | Refresh depuis le zip FDJ `loto_201911` (tirages, gagnants, montants par rang dans `loto/output/api_cache/`) ; pipeline complet → `loto/output/`. |
| `loto/test_loto.py` | 126 tests. |
| `loto/popularite_gelee.json`, `tools/geler_table_loto.py`, `tools/validation_repli_loto.py` | Repli du Loto : dernière table gelée (remplace le proxy quand l'estimation du run échoue), rafraîchissement et mesure hors échantillon (`docs/audit-2026-12/chantier6_repli_loto.md`). |
| `.github/workflows/loto.yml` | Cinq crons lun/mer/sam (veille 22:29, nuit 02:43, 06:20, 09:20, 12:50 UTC) avec garde d'idempotence + `workflow_dispatch` (inputs `jackpot_meur`, `n_grilles`). |
| `PROMPT_tache_cloud_loto.md` | Prompt de la tâche Claude cloud Loto (lecteur + fallback). |

```bash
cd loto && python3 test_loto.py && python3 update_loto.py && python3 run_loto.py [--jackpot 13] [--no-fdj]   # ~45 s
```
