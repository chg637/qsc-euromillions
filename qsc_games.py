# -*- coding: utf-8 -*-
"""
qsc_games.py : configuration des jeux du protocole QSC, en un seul endroit.

Deux niveaux :
  - constantes COMMUNES aux jeux, décidées une fois (budget annuel de mise, paliers de jackpot) :
    les changer ici les change pour l'EuroMillions et le Loto ;
  - une fiche GameSpec par jeu (taille de la grille, bonus, prix, jours de tirage, quantiles
    de l'univers impopulaire, valeurs par défaut d'EV).

Les modules qsc_euromillions.py (EuroMillions) et loto/qsc_loto.py lisent leurs constantes ici et gardent
leurs noms habituels (PRIX_GRILLE, ALL_NUMS, ...), donc le reste du code ne change pas.
Ajouter un jeu commence par ajouter une fiche ici.

Pur stdlib, aucune dépendance aux autres modules du dépôt.
"""
from dataclasses import dataclass
from typing import Optional, Tuple

# ---------------------------------------------------------------- communes aux jeux

BUDGET_ANNUEL_EUR = 650.0          # plafond annuel de mise, tous jeux confondus (520 € le 05/11/2026, relevé à 650 € le 19/12/2026)
PALIERS_MEUR = (100, 150, 200)     # 1 grille, +1 à chaque palier de jackpot franchi (en M€), mêmes paliers


# ---------------------------------------------------------------- fiche par jeu

@dataclass(frozen=True)
class GameSpec:
    cle: str                        # identifiant court
    nom: str                        # nom affiché
    n_pool: int                     # numéros de 1 à n_pool
    k_pick: int                     # numéros par grille
    bonus: str                      # "etoiles" ou "chance"
    bonus_pool: int                 # taille du pool du bonus (en vigueur)
    prix_grille: float              # € par grille
    draw_weekdays: Tuple[int, ...]  # jours de tirage, lundi = 0
    impop_quantile: float           # part des grilles les moins jouées qui forme l'univers
    bonus_quantile: float           # idem pour le bonus
    ventes_defaut: Optional[int] = None         # grilles vendues par tirage, si non estimées
    ev_rangs_bas_defaut: Optional[float] = None  # EV des rangs bas par grille, si cache de montants absent
    jackpot_min_meur: Optional[float] = None     # sous ce jackpot (M€), la règle ne joue aucune grille ; None = pas de seuil


EUROMILLIONS = GameSpec(
    cle="euromillions", nom="EuroMillions",
    n_pool=50, k_pick=5, bonus="etoiles", bonus_pool=12,
    prix_grille=2.50, draw_weekdays=(1, 4),          # mardi, vendredi
    impop_quantile=0.10,
    # Audit chantier 2 (12/2026) : 0,25 (17 paires) mettait l'étoile 12 dans 65 % des grilles ; 0,50 (33 paires)
    # la ramène à 33 % pour 0,004 € par grille de perte attendue (docs/audit-2026-12/chantier2_etoiles.md).
    bonus_quantile=0.50,
    # Seuil de jackpot : aucun. La v4.6 (05/12/2026, audit) avait mis 100.0 : aucune grille sous 100 M€, parce que
    # la perte par euro misé va de 0,74 à 17 M€ à 0,52 à 100 M€ puis 0,16 à 250 M€ (0,52 -> 0,35 en moyenne sur
    # 2023-2026). Charles a rétabli le 15/12/2026 sa règle d'origine : 1 grille à chaque tirage, +1 à chaque palier.
    # Le champ reste disponible : remettre 100.0 ici rétablit la v4.6.
    jackpot_min_meur=None,
)

LOTO = GameSpec(
    cle="loto", nom="Loto",
    n_pool=49, k_pick=5, bonus="chance", bonus_pool=10,
    prix_grille=2.20, draw_weekdays=(0, 2, 5),       # lundi, mercredi, samedi
    impop_quantile=0.10, bonus_quantile=0.30,
    ventes_defaut=3_900_000,          # médiane 2026 estimée sur les rangs 6 à 9
    ev_rangs_bas_defaut=0.84,         # EV des rangs 2 à 9 par grille (montants du 04/11/2026)
)

JEUX = {g.cle: g for g in (EUROMILLIONS, LOTO)}
