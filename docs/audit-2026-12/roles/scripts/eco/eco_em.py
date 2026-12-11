# -*- coding: utf-8 -*-
"""Audit comportemental EuroMillions : tests hors échantillon (numpy). Graine 20261211.
Rejeu : python3 -B eco_em.py   -> eco_em.json"""
import json, math, itertools, sys
import numpy as np
from eco_common import *

rng = np.random.default_rng(20261211)
draws, prizes, rows, use = em_data()
y = np.array([math.log(r["w3"] / r["w2"]) for r in use])
X = Xmat([r["nums"] for r in use], 50)
yr = np.array([r["year"] for r in use])
n = len(use)
OUT = {"n_tirages_utilisables": n, "periode": [use[0]["date"], use[-1]["date"]]}
nums_arr = np.arange(1, 51)

# ------------------------------------------------------------------ T1/T2 : table par numéro, groupes, marches
def rho_fit(idx):
    beta = ridge(design(X[idx]), y[idx])
    return center_rho(beta[1:51], SL)
rho = rho_fit(np.arange(n))
boots = np.array([rho_fit(i) for i in boot_idx(rng, n, 1000)])
def grp(lo, hi, r=None):
    r = rho if r is None else r
    m = (nums_arr >= lo) & (nums_arr <= hi); return r[..., m].mean(axis=-1)
def contrast(a, b):
    c = grp(*a) - grp(*b); cb = grp(*a, boots) - grp(*b, boots)
    return dict(valeur=float(c), ic95=ci(cb))
T = {}
T["rho_par_numero_cles"] = {str(k): dict(rho=float(rho[k - 1]), ic95=ci(boots[:, k - 1]), rang_sur_50_du_plus_joue=int((rho > rho[k - 1]).sum() + 1)) for k in (1, 3, 7, 11, 12, 13, 17, 21, 23, 31, 32, 50)}
T["rho_moyen_groupes"] = {f"{lo}-{hi}": dict(rho=float(grp(lo, hi)), ic95=ci(grp(lo, hi, boots))) for lo, hi in ((1, 12), (13, 31), (1, 31), (32, 50), (1, 9), (10, 12), (27, 31), (32, 36), (8, 12), (13, 17))}
T["contrastes"] = {"dates(1-31) moins 32-50": contrast((1, 31), (32, 50)),
                   "mois(1-12) moins jours(13-31)": contrast((1, 12), (13, 31)),
                   "marche a 31/32 : 27-31 moins 32-36": contrast((27, 31), (32, 36)),
                   "marche a 12/13 : 8-12 moins 13-17": contrast((8, 12), (13, 17)),
                   "1-9 moins 10-12": contrast((1, 9), (10, 12))}
# bruit : nombre de numéros avec |z| >2,88 (Bonferroni 50) par rapport à la moyenne
se_b = boots.std(axis=0)
z = (rho - 1) / se_b
T["numeros_z_abs_sup_2.88"] = [int(k) for k in nums_arr[np.abs(z) > 2.88]]
# stabilité par période (trois fenêtres)
per = {}
for lab, (a, b) in {"2011-2015": (2011, 2015), "2016-2020": (2016, 2020), "2021-2026": (2021, 2026)}.items():
    m = (yr >= a) & (yr <= b); ix = np.where(m)[0]
    r0 = rho_fit(ix); bs = np.array([rho_fit(ix[i]) for i in boot_idx(rng, len(ix), 400)])
    d0 = r0[:31].mean() - r0[31:].mean(); db = bs[:, :31].mean(1) - bs[:, 31:].mean(1)
    m0 = r0[:12].mean() - r0[12:31].mean(); mb = bs[:, :12].mean(1) - bs[:, 12:31].mean(1)
    per[lab] = dict(n=int(m.sum()), dates_moins_hauts=dict(valeur=float(d0), ic95=ci(db)),
                    mois_moins_jours=dict(valeur=float(m0), ic95=ci(mb)), rho7=dict(valeur=float(r0[6]), ic95=ci(bs[:, 6])),
                    rho13=dict(valeur=float(r0[12]), ic95=ci(bs[:, 12])))
T["stabilite_periodes"] = per
OUT["T1_T2_numeros_groupes"] = T

# ------------------------------------------------------------------ modèles structurels emboîtés, R² hors échantillon et F permutation
nn = nums_arr
col = (nn - 1) % 10; row = (nn - 1) // 10
def Z(*cols): return np.column_stack(cols).astype(float)
c31 = (nn <= 31); c12 = (nn <= 12)
S = {}
S["S1 dates<=31"] = Z(c31)
S["S2 +mois<=12"] = Z(c31, c12)
S["S3 +tendance lineaire en n"] = Z(c31, c12, (nn - 25.5) / 14.4)
S["S4 +7 et 13"] = Z(c31, c12, (nn - 25.5) / 14.4, nn == 7, nn == 13)
edge_c = (col == 0) | (col == 9); edge_r = (row == 0) | (row == 4)
S["S5 +bords (col 1/10, ligne 1/5)"] = Z(c31, c12, (nn - 25.5) / 14.4, nn == 7, nn == 13, edge_c, edge_r)
cd = np.column_stack([(col == k) for k in range(1, 10)]); rd = np.column_stack([(row == k) for k in range(1, 5)])
S["S6 +colonnes(9) +lignes(4)"] = np.column_stack([Z(c31, c12, (nn - 25.5) / 14.4, nn == 7, nn == 13), cd, rd]).astype(float)
S["S7 table par numero (50)"] = np.eye(50)
def oos_r2(Zm, years=range(2014, 2027)):
    Y, YH, Y0 = [], [], []
    for Yr in years:
        tr = np.where(yr < Yr)[0]; te = np.where(yr == Yr)[0]
        if len(tr) < 300 or not len(te): continue
        if Zm is None:
            Y += list(y[te]); YH += [y[tr].mean()] * len(te); Y0 += [y[tr].mean()] * len(te); continue
        A = design(np.zeros((len(use), 0)), None)  # placeholder
        F = X @ Zm; Ftr = np.hstack([np.ones((len(tr), 1)), F[tr]]); beta = ridge(Ftr, y[tr])
        Y += list(y[te]); YH += list(np.hstack([np.ones((len(te), 1)), F[te]]) @ beta); Y0 += [y[tr].mean()] * len(te)
    Y, YH, Y0 = map(np.array, (Y, YH, Y0))
    return Y, YH, Y0
ys0 = oos_r2(None)
models = {}
prev = None
for k, Zm in S.items():
    Yv, YH, Y0 = oos_r2(Zm)
    r2 = 1 - ((Yv - YH) ** 2).sum() / ((Yv - Y0) ** 2).sum()
    bs = [1 - ((Yv[i] - YH[i]) ** 2).sum() / ((Yv[i] - Y0[i]) ** 2).sum() for i in boot_idx(rng, len(Yv), 500)]
    # test F de permutation (Freedman-Lane) contre le modèle précédent
    pval = None; dfn = None
    if prev is not None:
        Fs = X @ prev; Fb = X @ Zm if k != "S7 table par numero (50)" else X
        As, Ab = np.hstack([np.ones((n, 1)), Fs]), np.hstack([np.ones((n, 1)), Fb])
        def sse(A, yy): b = ridge(A, yy); r = yy - A @ b; return r @ r
        def Fstat(yy):
            s0, s1 = sse(As, yy), sse(Ab, yy); dfn_ = np.linalg.matrix_rank(Ab) - np.linalg.matrix_rank(As)
            return ((s0 - s1) / dfn_) / (s1 / (n - np.linalg.matrix_rank(Ab))), dfn_
        f0, dfn = Fstat(y); bs_ = ridge(As, y); fit_s = As @ bs_; res = y - fit_s
        cnt = sum(Fstat(fit_s + rng.permutation(res))[0] >= f0 for _ in range(300))
        pval = (cnt + 1) / 301
        Fv = float(f0)
    else: Fv = None
    models[k] = dict(r2_oos=float(r2), ic95=ci(bs), F_vs_precedent=Fv, ddl_ajoutes=None if dfn is None else int(dfn), p_permutation=pval)
    prev = Zm
OUT["T3_modeles_structurels"] = dict(n_oos=int(len(ys0[0])), modeles=models)

# ------------------------------------------------------------------ tests de caractéristiques de tirage (recence, dates du jour)
def oos_gain(F, years=range(2014, 2027)):
    """gain relatif de SSE hors échantillon d'un modèle [par numero + F] contre [par numero]."""
    Yv, Pb, Pf = [], [], []
    for Yr in years:
        tr = np.where(yr < Yr)[0]; te = np.where(yr == Yr)[0]
        if len(tr) < 300 or not len(te): continue
        bb = ridge(design(X[tr]), y[tr]); bf = ridge(design(X[tr], F[tr]), y[tr])
        Yv += list(y[te]); Pb += list(design(X[te]) @ bb); Pf += list(design(X[te], F[te]) @ bf)
    Yv, Pb, Pf = map(np.array, (Yv, Pb, Pf))
    g = lambda i: 1 - ((Yv[i] - Pf[i]) ** 2).sum() / ((Yv[i] - Pb[i]) ** 2).sum()
    return float(g(np.arange(len(Yv)))), ci([g(i) for i in boot_idx(rng, len(Yv), 500)])
def feat_test(F, names, reps=600):
    F = np.atleast_2d(F.T).T.astype(float) if F.ndim == 1 else F.astype(float)
    b = ridge(design(X, F), y)[51:]
    bs = np.array([ridge(design(X[i], F[i]), y[i])[51:] for i in boot_idx(rng, n, reps)])
    og = oos_gain(F)
    out = {}
    for j, nm in enumerate(names):
        out[nm] = dict(coef=float(b[j]), ic95=ci(bs[:, j]), en_rho=float(b[j] / SL), ic95_rho=[v / SL for v in ci(bs[:, j])],
                       moyenne_variable=float(F[:, j].mean()), ecart_type=float(F[:, j].std()))
    out["_gain_SSE_hors_echantillon"] = dict(valeur=og[0], ic95=og[1])
    return out
sets = [set(d[1]) for d in draws]
def recent(i, k): return set().union(*sets[max(0, i - k):i])
R = {}
f1 = np.array([len(set(r["nums"]) & sets[r["i"] - 1]) for r in use])
f2 = np.array([len(set(r["nums"]) & recent(r["i"], 2)) for r in use])
f10 = np.array([len(set(r["nums"]) & recent(r["i"], 10)) for r in use])
def gaps(r):
    out = 0
    for nmb in r["nums"]:
        g = 0; j = r["i"] - 1
        while j >= 0 and nmb not in sets[j]: g += 1; j -= 1
        out += (g >= 20)
    return out
fo = np.array([gaps(r) for r in use])
R["numeros_du_tirage_precedent (compte parmi les 5)"] = feat_test(f1, ["coef"])
R["numeros_des_2_derniers_tirages (compte)"] = feat_test(f2, ["coef"])
R["numeros_des_10_derniers_tirages (compte)"] = feat_test(f10, ["coef"])
R["numeros_absents_depuis_20+_tirages (compte)"] = feat_test(fo, ["coef"])
def dtt(r): return datetime.date.fromisoformat(r["date"])
import datetime
fday = np.array([sum(1 for m in r["nums"] if m == dtt(r).day) for r in use])
fday1 = np.array([sum(1 for m in r["nums"] if m == (dtt(r) + datetime.timedelta(days=1)).day) for r in use])
fmon = np.array([sum(1 for m in r["nums"] if m == dtt(r).month) for r in use])
R["numero = jour du mois du tirage (compte)"] = feat_test(fday, ["coef"])
R["numero = jour du lendemain (compte)"] = feat_test(fday1, ["coef"])
R["numero = mois du tirage (compte)"] = feat_test(fmon, ["coef"])
OUT["T4_recence_et_dates_du_jour"] = R

# ------------------------------------------------------------------ T5 jackpot (proxy report + ventes) et T6 fêtes : pente de calibration par classe
# prédiction hors échantillon (numéros)
Yo, Bo, Ao, Io = [], [], [], []
for Yr in range(2014, 2027):
    tr = np.where(yr < Yr)[0]; te = np.where(yr == Yr)[0]
    if len(tr) < 300 or not len(te): continue
    beta = ridge(design(X[tr]), y[tr]); bnum = beta[1:51] - beta[1:51].mean()
    Yo += list(y[te]); Bo += list(X[te] @ bnum); Io += list(te)
Yo, Bo, Io = map(np.array, (Yo, Bo, Io))
sub_use = [use[i] for i in Io]
# report de jackpot : nombre de tirages consécutifs précédents sans gagnant rang 1 (proxy du niveau de jackpot)
alld = sorted(prizes)
roll = {}; k = 0
for d in alld:
    roll[d] = k
    w = prizes[d].get((5, 2))
    if w is None: k = 0
    elif w == 0: k += 1
    else: k = 0
kr = np.array([roll[r["date"]] for r in sub_use])
logN = np.array([math.log(r["w2"] / E2) for r in sub_use])
# ventes détrendées : écart au médian glissant centré (41 tirages utilisables)
allN = np.array([math.log(r["w2"] / E2) for r in use])
med = np.array([np.median(allN[max(0, i - 20):i + 21]) for i in range(n)])
dN = (allN - med)[Io]
def slope_by(mask, label):
    ix = np.where(mask)[0]
    def f(i):
        A = np.column_stack([np.ones(len(i)), Bo[i]]); b = np.linalg.lstsq(A, Yo[i], rcond=None)[0]; return b
    b0 = f(ix); bs = np.array([f(ix[i]) for i in boot_idx(rng, len(ix), 600)])
    return dict(classe=label, n=int(len(ix)), pente=float(b0[1]), ic95_pente=ci(bs[:, 1]), intercept=float(b0[0]), ic95_intercept=ci(bs[:, 0]),
                ventes_mediane_relative=float(np.exp(np.median(dN[ix]))))
J = {"classes_report": [], "classes_ventes": []}
for lab, m in (("0 report (jackpot reparti)", kr == 0), ("1-2 reports", (kr >= 1) & (kr <= 2)), ("3-5 reports", (kr >= 3) & (kr <= 5)), ("6+ reports", kr >= 6)):
    J["classes_report"].append(slope_by(m, lab))
qs = np.percentile(dN, [33.3, 66.7])
for lab, m in (("ventes basses (tercile 1)", dN <= qs[0]), ("ventes moyennes", (dN > qs[0]) & (dN <= qs[1])), ("ventes hautes (tercile 3)", dN > qs[1])):
    J["classes_ventes"].append(slope_by(m, lab))
# contraste haut/bas
def diff_slope(m1, m0):
    i1, i0 = np.where(m1)[0], np.where(m0)[0]
    def f(a, b):
        s = lambda i: np.linalg.lstsq(np.column_stack([np.ones(len(i)), Bo[i]]), Yo[i], rcond=None)[0][1]
        return s(a) - s(b)
    d0 = f(i1, i0); bs = [f(i1[rng.integers(0, len(i1), len(i1))], i0[rng.integers(0, len(i0), len(i0))]) for _ in range(600)]
    return dict(valeur=float(d0), ic95=ci(bs))
J["contraste_pente_report>=3 moins 0"] = diff_slope(kr >= 3, kr == 0)
J["contraste_pente_ventes_hautes moins basses"] = diff_slope(dN > qs[1], dN <= qs[0])
J["correlation_ventes_vs_report"] = float(np.corrcoef(kr, dN)[0, 1])
J["ventes_relatives_par_report"] = {str(k_): float(np.exp(np.median(dN[kr == k_]))) for k_ in sorted(set(kr)) if (kr == k_).sum() >= 15}
# part de grilles "dates" : l'effet <=31 par classe de ventes (estimé par groupe de numéros en intérieur de classe)
def dates_effect(mask):
    ix = np.where(mask)[0]
    rows_ = [sub_use[i] for i in ix]
    # modèle par groupe : y ~ a + c1*#<=12 + c2*#13-31 (+ pente pour numéros hauts) estimé dans la classe
    Xc = Xmat([r["nums"] for r in rows_], 50)
    Fz = Xc @ Z(c31)
    def f(i):
        A = np.column_stack([np.ones(len(i)), Fz[i]]); return np.linalg.lstsq(A, Yo[ix][i], rcond=None)[0][1] / SL
    return dict(valeur=float(f(np.arange(len(ix)))), ic95=ci([f(i) for i in boot_idx(rng, len(ix), 600)]), n=int(len(ix)))
J["effet_dates_<=31_en_rho_par_numero (par compte)"] = {"ventes basses": dates_effect(dN <= qs[0]), "ventes moyennes": dates_effect((dN > qs[0]) & (dN <= qs[1])), "ventes hautes": dates_effect(dN > qs[1])}
J["effet_dates_<=31_en_rho_par_numero (par compte)"]["report>=3"] = dates_effect(kr >= 3)
J["effet_dates_<=31_en_rho_par_numero (par compte)"]["report 0"] = dates_effect(kr == 0)
OUT["T5_jackpot_proxy"] = J

# ------------------------------------------------------------------ T6 fêtes
dts = [dtt(r) for r in sub_use]
def win(a, b): return np.array([(d.month, d.day) >= a or (d.month, d.day) <= b for d in dts]) if a > b else np.array([a <= (d.month, d.day) <= b for d in dts])
H = {}
for lab, m in (("Noel (22-26 dec)", win((12, 22), (12, 26))), ("Nouvel an (29 dec-2 jan)", win((12, 29), (1, 2))), ("fetes (20 dec-2 jan)", win((12, 20), (1, 2))),
               ("veilles : 24 dec, 31 dec, 1 jan", np.array([(d.month, d.day) in ((12, 24), (12, 31), (1, 1)) for d in dts]))):
    ix = np.where(m)[0]
    if len(ix) < 5: H[lab] = dict(n=int(len(ix))); continue
    # écart de niveau (intercept) : résidu moyen OOS ; et de pente
    res = Yo - (Yo.mean() + 0 * Bo)  # niveau brut
    A = np.column_stack([np.ones(len(Yo)), Bo, m.astype(float), m * Bo])
    def f(i): return np.linalg.lstsq(A[i], Yo[i], rcond=None)[0]
    b0 = f(np.arange(len(Yo))); bs = np.array([f(i) for i in boot_idx(rng, len(Yo), 800)])
    H[lab] = dict(n=int(m.sum()), decalage_niveau=float(b0[2]), ic95_niveau=ci(bs[:, 2]), decalage_pente=float(b0[3]), ic95_pente=ci(bs[:, 3]),
                  ventes_relatives_vs_mediane_glissante=float(np.exp(np.median(dN[ix]))),
                  nb_tirages_avec_numero_=dict((str(v), int(sum(1 for i in ix if v in sub_use[i]['nums']))) for v in (24, 25, 31, 1)))
OUT["T6_fetes"] = H

# ------------------------------------------------------------------ T7 motifs de tirage (W5/W2 hors échantillon)
pred, obs5, n2, keep = [], [], [], []
for Yr in range(2014, 2027):
    te = [r for r in rows if r["year"] == Yr]
    if sum(1 for r in rows if r["year"] < Yr) < 300 or not te: continue
    fit = P.fit_numbers(V.sub(prizes, hi=f"{Yr}-01-01"), draws)
    rho_ = np.array([fit["rho"][k] for k in range(1, 51)])
    _, r52 = V.exact_stats(rho_, [r["nums"] for r in te])
    pred += list(r52); obs5 += [r["w5"] for r in te]; n2 += [r["w2"] for r in te]; keep += te
pred, obs5, n2 = map(np.array, (pred, obs5, n2))
exp5 = pred * n2; exp5u = V.UNIF_R52 * n2
def pats(ns):
    s = sorted(ns); rw = [(m - 1) // 10 for m in s]; cl = [(m - 1) % 10 for m in s]
    from collections import Counter
    runs = max(len(list(g)) for _, g in itertools.groupby(enumerate(s), lambda t: t[1] - t[0]))
    border = lambda m: ((m - 1) % 10 in (0, 9)) or ((m - 1) // 10 in (0, 4))
    return {"[moteur] tous <=31": all(m <= 31 for m in s),
            "[moteur] >=3 multiples de 5": sum(m % 5 == 0 for m in s) >= 3,
            "[moteur] suite de 3": runs >= 3,
            "[moteur] meme unite": len(set(cl)) == 1,
            "[moteur] progression arithmetique": len({s[i + 1] - s[i] for i in range(4)}) == 1,
            "[absent] >=4 numeros <=31": sum(m <= 31 for m in s) >= 4,
            "[absent] >=3 numeros <=12": sum(m <= 12 for m in s) >= 3,
            "[absent] >=4 dans la meme dizaine (ligne)": max(Counter(rw).values()) >= 4,
            "[absent] >=3 dans la meme colonne": max(Counter(cl).values()) >= 3,
            "[absent] un numero par ligne (etale)": len(set(rw)) == 5,
            "[absent] 5 sur le bord du bulletin": all(border(m) for m in s),
            "[absent] aucun sur le bord": not any(border(m) for m in s),
            "[absent] tous impairs ou tous pairs": len({m % 2 for m in s}) == 1,
            "[absent] au moins une paire consecutive": runs >= 2,
            "[absent] somme <= 100 (decile bas)": sum(s) <= 100,
            "[absent] somme >= 150 (decile haut)": sum(s) >= 150,
            "[absent] tous >=32": all(m >= 32 for m in s),
            "[absent] contient 7": 7 in s, "[absent] contient 13": 13 in s}
M = [pats(r["nums"]) for r in keep]
T7 = {}
for k in M[0]:
    ix = np.array([i for i, m in enumerate(M) if m[k]])
    if len(ix) < 20: T7[k] = dict(n=int(len(ix))); continue
    cal = lambda i: obs5[ix][i].sum() / exp5[ix][i].sum()
    T7[k] = dict(n=int(len(ix)), obs_sur_pred=float(cal(np.arange(len(ix)))), ic95=ci([cal(i) for i in boot_idx(rng, len(ix), 1500)]),
                 pop_observee_vs_uniforme=float(obs5[ix].sum() / exp5u[ix].sum()))
OUT["T7_motifs_W5_W2"] = dict(n=int(len(pred)), motifs=T7, note="obs_sur_pred : 1 = R7 par numero exact ; >1 = plus joue que R7. 19 tests : seuil Bonferroni ~ 99,7 pour cent.")
# part des grilles de l'univers avec ces motifs
q.set_popularity(json.load(open(os.path.join(ROOT, "output", "popularite.json"))))
U = q.impopular_universe()[0]
OUT["univers"] = dict(n=len(U))
PU = [pats(g) for g in U[:: max(1, len(U) // 20000)]]
OUT["univers"]["part_grilles_avec_motif"] = {k: float(np.mean([p[k] for p in PU])) for k in PU[0]}
rng2 = np.random.default_rng(1)
allg = [tuple(sorted(rng2.choice(50, 5, replace=False) + 1)) for _ in range(20000)]
PA = [pats(g) for g in allg]
OUT["univers"]["part_tirage_uniforme"] = {k: float(np.mean([p[k] for p in PA])) for k in PA[0]}
Ua = np.array(U)
OUT["univers"]["freq_numero_par_colonne"] = [float(np.mean(((Ua - 1) % 10) == c) * 1.0) for c in range(10)]
OUT["univers"]["freq_numero_par_ligne"] = [float(np.mean(((Ua - 1) // 10) == r_)) for r_ in range(5)]
OUT["univers"]["rho_table_en_vigueur"] = {str(k): float(q.popularity(k)) for k in range(1, 51)}
json.dump(OUT, open("eco_em.json", "w"), indent=1, ensure_ascii=False, default=float)
print("ok")
