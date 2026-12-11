# -*- coding: utf-8 -*-
"""Audit comportemental Loto (numpy). Graine 20261211. Rejeu : python3 -B eco_loto.py -> eco_loto.json"""
import json, math
import numpy as np
from eco_common import *
rng = np.random.default_rng(20261211)
rows = loto_data()
SLL = 0.260
y = np.array([r["y"] for r in rows]); X = Xmat([r["nums"] for r in rows], 49)
yr = np.array([r["year"] for r in rows]); era = np.array([1.0 if r["era"] == 9 else 0.0 for r in rows]); n = len(y)
jack = np.array([r["jack"] or 0 for r in rows])
OUT = {"n": n, "n_era9": int(era.sum())}
def fitb(idx):
    A = np.hstack([np.ones((len(idx), 1)), X[idx], era[idx, None]]); b = ridge(A, y[idx]); return center_rho(b[1:50], SLL)
rho = fitb(np.arange(n)); bs = np.array([fitb(i) for i in boot_idx(rng, n, 800)])
nn = np.arange(1, 50)
g = lambda lo, hi, r: r[..., (nn >= lo) & (nn <= hi)].mean(axis=-1)
T = {"rho_cles": {str(k): dict(rho=float(rho[k - 1]), ic95=ci(bs[:, k - 1])) for k in (1, 3, 7, 13, 17, 31, 32, 49)},
     "groupes": {f"{a}-{b}": dict(rho=float(g(a, b, rho)), ic95=ci(g(a, b, bs))) for a, b in ((1, 12), (13, 31), (1, 31), (32, 49), (27, 31), (32, 36), (8, 12), (13, 17))}}
def c(a, b): return dict(valeur=float(g(*a, rho) - g(*b, rho)), ic95=ci(g(*a, bs) - g(*b, bs)))
T["contrastes"] = {"dates(1-31) moins 32-49": c((1, 31), (32, 49)), "mois(1-12) moins jours(13-31)": c((1, 12), (13, 31)),
                   "marche 27-31 moins 32-36": c((27, 31), (32, 36)), "marche 8-12 moins 13-17": c((8, 12), (13, 17))}
# stabilité par ère
for lab, m in (("ere 2008-2017", era == 0), ("ere 2017+", era == 1)):
    ix = np.where(m)[0]
    def f(i):
        A = np.hstack([np.ones((len(i), 1)), X[i]]); b = ridge(A, y[i]); return center_rho(b[1:50], SLL)
    r0 = f(ix); b_ = np.array([f(ix[i]) for i in boot_idx(rng, len(ix), 400)])
    T[lab] = dict(n=int(len(ix)), dates=dict(valeur=float(g(1, 31, r0) - g(32, 49, r0)), ic95=ci(g(1, 31, b_) - g(32, 49, b_))),
                  mois=dict(valeur=float(g(1, 12, r0) - g(13, 31, r0)), ic95=ci(g(1, 12, b_) - g(13, 31, b_))),
                  rho7=dict(valeur=float(r0[6]), ic95=ci(b_[:, 6])), rho13=dict(valeur=float(r0[12]), ic95=ci(b_[:, 12])))
OUT["numeros"] = T
# OOS : modèle structurel vs table complète
def oos(F):
    Yv, YH, Y0 = [], [], []
    for Yr in range(2012, 2027):
        tr = np.where(yr < Yr)[0]; te = np.where(yr == Yr)[0]
        if len(tr) < 400 or not len(te): continue
        A = lambda ix: np.hstack([np.ones((len(ix), 1)), F[ix], era[ix, None]])
        b = ridge(A(tr), y[tr]); Yv += list(y[te]); YH += list(A(te) @ b)
        # référence : niveau constant par ère
        B = lambda ix: np.column_stack([np.ones(len(ix)), era[ix]]); b0 = np.linalg.lstsq(B(tr), y[tr], rcond=None)[0]; Y0 += list(B(te) @ b0)
    Yv, YH, Y0 = map(np.array, (Yv, YH, Y0)); f = lambda i: 1 - ((Yv[i] - YH[i]) ** 2).sum() / ((Yv[i] - Y0[i]) ** 2).sum()
    return dict(r2_oos=float(f(np.arange(len(Yv)))), ic95=ci([f(i) for i in boot_idx(rng, len(Yv), 400)]), n=int(len(Yv)))
c31 = (nn <= 31).astype(float); c12 = (nn <= 12).astype(float); tr_ = (nn - 25) / 14.1
Zs = {"S1 <=31": np.column_stack([c31]), "S2 +<=12": np.column_stack([c31, c12]), "S3 +tendance": np.column_stack([c31, c12, tr_]),
      "S4 +7,13": np.column_stack([c31, c12, tr_, nn == 7, nn == 13]).astype(float), "S7 table (49)": np.eye(49)}
OUT["modeles"] = {k: oos(X @ Zm) for k, Zm in Zs.items()}
# jackpot réel (ère 2017+, rapport_rang1 = montant du rang 1 annoncé)
e9 = np.where(era == 1)[0]
Yo, Bo, Jo = [], [], []
for Yr in range(2019, 2027):
    tr = e9[yr[e9] < Yr]; te = e9[yr[e9] == Yr]
    if len(tr) < 250 or not len(te): continue
    A = lambda ix: np.hstack([np.ones((len(ix), 1)), X[ix]]); b = ridge(A(tr), y[tr]); bn = b[1:50] - b[1:50].mean()
    Yo += list(y[te]); Bo += list(X[te] @ bn); Jo += list(jack[te])
Yo, Bo, Jo = map(np.array, (Yo, Bo, Jo))
W2 = np.array([rows[i]["w2"] for i in e9 if yr[i] >= 2019])
Ssales = np.log(W2)   # ventes relatives (W2 proportionnel aux grilles jouées)
def slope(m, lab):
    ix = np.where(m)[0]
    f = lambda i: np.linalg.lstsq(np.column_stack([np.ones(len(i)), Bo[i]]), Yo[i], rcond=None)[0]
    b0 = f(ix); bs_ = np.array([f(ix[i]) for i in boot_idx(rng, len(ix), 600)])
    return dict(classe=lab, n=int(len(ix)), pente=float(b0[1]), ic95_pente=ci(bs_[:, 1]), intercept=float(b0[0]), ic95_intercept=ci(bs_[:, 0]),
                w2_median=float(np.median(W2[ix])))
J = [slope(Jo <= 3e6, "jackpot <= 3 M"), slope((Jo > 3e6) & (Jo < 9e6), "4-8 M"), slope((Jo >= 9e6) & (Jo < 15e6), "9-14 M"), slope(Jo >= 15e6, ">= 15 M")]
def dsl(m1, m0):
    i1, i0 = np.where(m1)[0], np.where(m0)[0]
    s = lambda i: np.linalg.lstsq(np.column_stack([np.ones(len(i)), Bo[i]]), Yo[i], rcond=None)[0][1]
    d0 = s(i1) - s(i0); b = [s(i1[rng.integers(0, len(i1), len(i1))]) - s(i0[rng.integers(0, len(i0), len(i0))]) for _ in range(600)]
    return dict(valeur=float(d0), ic95=ci(b))
OUT["jackpot"] = dict(classes=J, contraste_pente_9M_plus_vs_3M_moins=dsl(Jo >= 9e6, Jo <= 3e6), n_oos=int(len(Yo)),
                      correlation_log_jackpot_log_W2=float(np.corrcoef(np.log(np.maximum(Jo, 1)), Ssales)[0, 1]))
# effet des dates par niveau de jackpot (par compte de numéros <=31)
Xo = np.array([[1.0 if m <= 31 else 0.0 for m in range(1, 50)]])
def dates_eff(m):
    ix = np.where(m)[0]; sel = [e9[yr[e9] >= 2019][i] for i in ix]
    F = (X[sel] @ c31)
    f = lambda i: np.linalg.lstsq(np.column_stack([np.ones(len(i)), F[i]]), y[sel][i], rcond=None)[0][1] / SLL
    return dict(valeur=float(f(np.arange(len(ix)))), ic95=ci([f(i) for i in boot_idx(rng, len(ix), 600)]), n=int(len(ix)))
OUT["jackpot"]["effet_dates_par_numero_<=31 (en rho)"] = {"<=3M": dates_eff(Jo <= 3e6), "4-8M": dates_eff((Jo > 3e6) & (Jo < 9e6)), ">=9M": dates_eff(Jo >= 9e6)}
json.dump(OUT, open("eco_loto.json", "w"), indent=1, ensure_ascii=False, default=float); print("ok")
