# -*- coding: utf-8 -*-
"""Compléments EM : numéros porte-bonheur contre leur groupe, géométrie du bulletin (5 lignes x 10 colonnes, SUPPOSÉ). Graine 20261211.
Rejeu : python3 -B eco_extra.py -> eco_extra.json"""
import json, math
import numpy as np
from eco_common import *
rng = np.random.default_rng(20261211)
draws, prizes, rows, use = em_data()
y = np.array([math.log(r["w3"] / r["w2"]) for r in use]); X = Xmat([r["nums"] for r in use], 50); n = len(y)
nn = np.arange(1, 50 + 1); col = (nn - 1) % 10; row = (nn - 1) // 10
def fit(i): b = ridge(design(X[i]), y[i]); return center_rho(b[1:51], SL)
rho = fit(np.arange(n)); B = np.array([fit(i) for i in boot_idx(rng, n, 1000)])
def m(r, mask): return r[..., mask].mean(axis=-1)
def con(ma, mb): return dict(valeur=float(m(rho, ma) - m(rho, mb)), ic95=ci(m(B, ma) - m(B, mb)))
out = {}
d12, d31 = nn <= 12, (nn >= 13) & (nn <= 31)
L = {}
for k in (7, 3, 11, 17, 21, 23):
    grp = d12 if k <= 12 else d31
    mk = (nn == k); L[f"rho({k}) moins moyenne des autres numeros de son groupe"] = con(mk, grp & ~mk)
L["rho(13) moins moyenne des 13-31 hors 13"] = con(nn == 13, d31 & (nn != 13))
L["rho(7) moins moyenne des 1-12 hors 7"] = con(nn == 7, d12 & (nn != 7))
L["rho(13) moins rho(12) et rho(14) (voisins)"] = con(nn == 13, (nn == 12) | (nn == 14))
L["rho(11)+rho(17) minus group (post-hoc, a verifier)"] = con((nn == 11) | (nn == 17), d31 | d12)
out["porte_bonheur"] = L
# géométrie : on retire d'abord l'effet dates (groupe) par une régression de la table sur [<=31, <=12, tendance], puis on regarde le résidu par colonne/ligne
def resid_table(r):
    Z = np.column_stack([np.ones(50), nn <= 31, nn <= 12, (nn - 25.5) / 14.4]).astype(float)
    b = np.linalg.lstsq(Z, r, rcond=None)[0]; return r - Z @ b
rr = resid_table(rho); RB = np.array([resid_table(b_) for b_ in B])
out["colonnes_residu_apres_dates"] = {str(c + 1): dict(valeur=float(rr[col == c].mean()), ic95=ci(RB[:, col == c].mean(axis=1))) for c in range(10)}
out["lignes_residu_apres_dates"] = {str(r_ + 1): dict(valeur=float(rr[row == r_].mean()), ic95=ci(RB[:, row == r_].mean(axis=1))) for r_ in range(5)}
edge_c = (col == 0) | (col == 9); edge_r = (row == 0) | (row == 4); border = edge_c | edge_r
cr = (nn == 1) | (nn == 10) | (nn == 41) | (nn == 50)
f = lambda mask: dict(valeur=float(rr[mask].mean() - rr[~mask].mean()), ic95=ci(RB[:, mask].mean(1) - RB[:, ~mask].mean(1)))
out["contrastes_geometrie_residu"] = {"colonnes 1 et 10 moins autres": f(edge_c), "lignes 1 et 5 moins autres": f(edge_r), "bord (26 numeros) moins interieur": f(border), "4 coins moins autres": f(cr)}
out["rho_brut_par_colonne"] = {str(c + 1): dict(valeur=float(rho[col == c].mean()), ic95=ci(B[:, col == c].mean(1))) for c in range(10)}
out["rho_brut_par_ligne"] = {str(r_ + 1): dict(valeur=float(rho[row == r_].mean()), ic95=ci(B[:, row == r_].mean(1))) for r_ in range(5)}
# amplitude : écart-type des résidus de la table (après dates) versus bruit d'estimation
out["sd_residu_table_apres_dates"] = float(rr.std()); out["sd_bruit_moyen_bootstrap"] = float(B.std(axis=0).mean())
# parité
out["pairs moins impairs (rho)"] = dict(valeur=float(rho[nn % 2 == 0].mean() - rho[nn % 2 == 1].mean()), ic95=ci(B[:, nn % 2 == 0].mean(1) - B[:, nn % 2 == 1].mean(1)))
out["multiples de 5 moins autres (residu apres dates)"] = f(nn % 5 == 0)
json.dump(out, open("eco_extra.json", "w"), indent=1, ensure_ascii=False, default=float)
def r(v):
    if isinstance(v, float): return round(v, 3)
    if isinstance(v, list): return [r(x) for x in v]
    if isinstance(v, dict): return {k: r(x) for k, x in v.items()}
    return v
print(json.dumps(r(out), ensure_ascii=False, indent=0))
