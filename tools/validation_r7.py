# -*- coding: utf-8 -*-
"""Chantier 1 de l'audit : validation de la table de popularité R7 sur les données du dépôt.
Hors pipeline (numpy toléré dans tools/), lecture seule, graine fixée.

Données : euromillions_MASTER.csv (tirages) et euromillions_PRIZES.csv (gagnants par rang, source
API pedromealha déjà utilisée par le moteur). Aucune autre source.

R7 est ESTIMÉ sur ces gagnants. Les comparer aux mêmes données serait circulaire : toutes les
mesures ci-dessous sont donc HORS ÉCHANTILLON (fenêtre croissante : table estimée sur les tirages
d'avant l'année Y, évaluée sur l'année Y), sauf mention « en échantillon ».

Tests :
  A. Les numéros tirés prédisent-ils log(W3/W2) hors échantillon ? (R² hors échantillon, pente de calibration)
  B. Stabilité : table 2011-2018 contre table 2019-2026, et test de permutation (R7 capte-t-il autre chose que du bruit ?)
  C. Linéarisation : la formule b = pente x (rho - 1) contre le modèle exact (produit de poids, polynômes symétriques)
  D. Popularité de la combinaison tirée : W5/W2 observé contre prédit, par décile, et par motif (dates, multiples de 5, suites)
  E. Étoiles : même test sur log(S2/S1), puis paires d'étoiles : l'univers « 17 paires les moins jouées » l'est-il hors échantillon ?

Rejeu : python3 tools/validation_r7.py [--seed 20261211] [--out docs/audit-2026-12/validation_r7.json]"""
import argparse, itertools, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qsc_euromillions as q
import popularite as P

SINCE = P.SINCE_NUMS

# ---------------------------------------------------------------- données
def load():
    draws = q.load_master(os.path.join(ROOT, "euromillions_MASTER.csv"))
    prizes = P.load_prizes(os.path.join(ROOT, "euromillions_PRIZES.csv"))
    by = {d: (n, s) for d, n, s in draws}
    rows = []
    for d in sorted(prizes):
        if d < SINCE or d not in by: continue
        W = prizes[d]
        if (2, 0) not in W: continue
        nums, stars = by[d]
        wk = lambda k: sum(v for (n, s), v in W.items() if n == k)
        ws = lambda s: sum(v for (n, st), v in W.items() if st == s)
        rows.append(dict(date=d, year=int(d[:4]), nums=nums, stars=stars, W=W,
                         w2=wk(2), w3=wk(3), w5=wk(5), s1=ws(1), s2=ws(2)))
    return draws, prizes, rows

def sub(prizes, lo=None, hi=None):
    return {d: w for d, w in prizes.items() if (lo is None or d >= lo) and (hi is None or d < hi)}

def table_slope(fit):
    return np.array([P.SLOPE_NUMS * (fit["rho"][n] - 1.0) for n in range(1, 51)])

def usable(r):
    return r["w2"] >= 10_000 and r["w3"] >= 500

def yvec(rows): return np.array([math.log(r["w3"] / r["w2"]) for r in rows])

def xmat(rows):
    X = np.zeros((len(rows), 50))
    for i, r in enumerate(rows): X[i, [n - 1 for n in r["nums"]]] = 1
    return X

# ---------------------------------------------------------------- modèle exact (produit de poids)
def esym_rows(rho, nums_list):
    """Polynômes symétriques élémentaires e_0..e_5 des poids des numéros tirés (S) et des 45 autres (C)."""
    D = len(nums_list)
    inS = np.zeros((D, 50), bool)
    for i, ns in enumerate(nums_list): inS[i, [n - 1 for n in ns]] = True
    pS = np.zeros((D, 6)); pS[:, 0] = 1
    pC = np.zeros((D, 6)); pC[:, 0] = 1
    for j in range(50):
        w = rho[j]; m = inS[:, j][:, None]
        for p, take in ((pS, m), (pC, ~m)):
            new = p.copy(); new[:, 1:] += w * p[:, :-1]
            p[:] = np.where(take, new, p)
    return pS, pC

def exact_stats(rho, nums_list):
    pS, pC = esym_rows(np.asarray(rho, float), nums_list)
    e = lambda k: pS[:, k] * pC[:, 5 - k]
    return np.log(e(3) / e(2)), e(5) / e(2)          # log(W3/W2), W5/W2 prédits

UNIF_R52 = 1.0 / (math.comb(5, 2) * math.comb(45, 3))
UNIF_Y = math.log(math.comb(5, 3) * math.comb(45, 2) / (math.comb(5, 2) * math.comb(45, 3)))

# ---------------------------------------------------------------- utilitaires stats
def boot(rng, n, f, reps=2000):
    out = []
    for _ in range(reps):
        out.append(f(rng.integers(0, n, n)))
    return np.percentile(out, [2.5, 97.5])

def r2oos(y, yh, y0):
    return 1.0 - np.sum((y - yh) ** 2) / np.sum((y - y0) ** 2)

# ---------------------------------------------------------------- A : numéros hors échantillon
def part_A(prizes, draws, rows, rng):
    out = {"annees": []}
    Y, YH, Y0, YU, YUK, YL, B = [], [], [], [], [], [], []
    uk = np.array([q.popularity_proxy_uk(n) for n in q.ALL_NUMS]); uk = uk / uk.mean()
    for Yr in range(2014, 2027):
        tr = [r for r in rows if r["year"] < Yr and usable(r)]
        te = [r for r in rows if r["year"] == Yr and usable(r)]
        if len(tr) < 300 or not te: continue
        fit = P.fit_numbers(sub(prizes, hi=f"{Yr}-01-01"), draws)
        b = table_slope(fit); a = fit["intercept"]
        ytr, yte = yvec(tr), yvec(te); Xte = xmat(te); Xtr = xmat(tr)
        y0 = ytr.mean()
        buk = P.SLOPE_NUMS * (uk - 1)
        a_uk = (ytr - Xtr @ buk).mean()
        sb = Xte @ b
        Y += list(yte); YH += list(a + sb); Y0 += [y0] * len(yte); YU += [UNIF_Y] * len(yte)
        YUK += list(a_uk + Xte @ buk); B += list(sb)
        out["annees"].append(dict(annee=Yr, n_train=len(tr), n_test=len(te),
                                  r2_oos=float(r2oos(yte, a + sb, y0))))
    Y, YH, Y0, YU, YUK, B = map(np.array, (Y, YH, Y0, YU, YUK, B))
    n = len(Y)
    cal = lambda idx: np.polyfit(B[idx], (Y - Y0)[idx], 1)[0]
    out["n_test"] = int(n)
    out["r2_oos_R7_vs_intercept"] = float(r2oos(Y, YH, Y0))
    out["r2_oos_R7_ic95"] = list(boot(rng, n, lambda i: r2oos(Y[i], YH[i], Y0[i])))
    out["r2_oos_proxyUK_vs_intercept"] = float(r2oos(Y, YUK, Y0))
    out["r2_oos_uniforme_vs_intercept"] = float(r2oos(Y, YU, Y0))
    out["pente_calibration"] = float(cal(np.arange(n)))
    out["pente_calibration_ic95"] = list(boot(rng, n, cal))
    out["rmse_oos"] = dict(R7=float(np.sqrt(np.mean((Y - YH) ** 2))), intercept=float(np.sqrt(np.mean((Y - Y0) ** 2))),
                           proxy_UK=float(np.sqrt(np.mean((Y - YUK) ** 2))))
    out["ecart_type_y"] = float(Y.std()); out["ecart_type_effet_R7"] = float(B.std())
    return out

# ---------------------------------------------------------------- B : stabilité et permutation
def fit_b(X, y, lam=1e-6):
    A = np.hstack([np.ones((len(y), 1)), X]); Pn = np.eye(51) * lam; Pn[0, 0] = 0
    beta = np.linalg.solve(A.T @ A + Pn, A.T @ y)
    res = y - A @ beta
    b = beta[1:] - beta[1:].mean()
    sig2 = res @ res / (len(y) - 51)
    se = np.sqrt(sig2 / np.maximum(X.sum(axis=0), 1))     # même approximation que popularite.fit_numbers
    return b, se, 1 - res.var() / y.var()

def part_B(rows, rng):
    use = [r for r in rows if usable(r)]
    A_ = [r for r in use if r["year"] < 2019]; B_ = [r for r in use if r["year"] >= 2019]
    bA, sA, r2A = fit_b(xmat(A_), yvec(A_)); bB, sB, r2B = fit_b(xmat(B_), yvec(B_))
    corr = float(np.corrcoef(bA, bB)[0, 1])
    z = (bA - bB) / np.sqrt(sA ** 2 + sB ** 2)
    chi2 = float(np.sum(z ** 2))
    # plafond de corrélation attendu si l'effet vrai était identique : fiabilité de chaque moitié
    relA = max(0.0, 1 - np.mean(sA ** 2) / bA.var()); relB = max(0.0, 1 - np.mean(sB ** 2) / bB.var())
    X = xmat(use); y = yvec(use)
    b, se, r2 = fit_b(X, y)
    # permutation : les effets par numéro ressortent-ils d'un y mélangé ?
    r2p, zp = [], []
    for _ in range(200):
        yp = rng.permutation(y); bp, sp, rp = fit_b(X, yp); r2p.append(rp); zp.append(np.abs(bp / sp).max())
    zmax = float(np.abs(b / se).max())
    return dict(n_A=len(A_), n_B=len(B_), r2_A=float(r2A), r2_B=float(r2B), corr_moities=corr,
                corr_plafond_si_effet_identique=float(math.sqrt(relA * relB)),
                chi2_difference=chi2, ddl=49, chi2_p95=float(66.34),
                r2_total=float(r2), r2_permutation_max=float(np.max(r2p)), r2_permutation_moy=float(np.mean(r2p)),
                z_max_observe=zmax, z_max_permutation_q95=float(np.percentile(zp, 95)),
                nb_numeros_ecart_signif=int(np.sum(np.abs(b / se) > 3)),
                rho_min_max=[float(1 + (b / P.SLOPE_NUMS).min()), float(1 + (b / P.SLOPE_NUMS).max())])

# ---------------------------------------------------------------- C : linéarisation
def part_C(prizes, draws, rows):
    use = [r for r in rows if usable(r)]
    fit = P.fit_numbers(prizes, draws)
    rho = np.array([fit["rho"][n] for n in range(1, 51)])
    y_lin = fit["intercept"] + xmat(use) @ (P.SLOPE_NUMS * (rho - 1))
    y_ex, _ = exact_stats(rho, [r["nums"] for r in use])
    y = yvec(use)
    return dict(rmse_lineaire_vs_exact=float(np.sqrt(np.mean((y_lin - y_ex - (y_lin - y_ex).mean()) ** 2))),
                biais_moyen=float((y_lin - y_ex).mean()),
                ecart_type_effet=float((y_lin - fit["intercept"]).std()),
                intercept_ajuste=float(fit["intercept"]), intercept_exact_moyen=float(y_ex.mean()),
                intercept_uniforme=UNIF_Y)

# ---------------------------------------------------------------- D : popularité de la combinaison tirée
def motifs(ns):
    s = sorted(ns)
    runs = max(len(list(g)) for _, g in itertools.groupby(enumerate(s), lambda t: t[1] - t[0]))
    return {"tous <= 31 (dates)": all(n <= 31 for n in s),
            ">= 3 multiples de 5": sum(1 for n in s if n % 5 == 0) >= 3,
            "suite de 3 consécutifs": runs >= 3,
            "même unité": len({n % 10 for n in s}) == 1,
            "progression arithmétique": len({s[i + 1] - s[i] for i in range(4)}) == 1,
            "tous >= 32": all(n >= 32 for n in s),
            "aucun motif pénalisé": q.shape_penalty(s) == 0}

def part_D(prizes, draws, rows, rng):
    pred, obs5, n2, keep = [], [], [], []
    for Yr in range(2014, 2027):
        te = [r for r in rows if r["year"] == Yr]
        if sum(1 for r in rows if r["year"] < Yr) < 300 or not te: continue
        fit = P.fit_numbers(sub(prizes, hi=f"{Yr}-01-01"), draws)
        rho = np.array([fit["rho"][n] for n in range(1, 51)])
        _, r52 = exact_stats(rho, [r["nums"] for r in te])
        pred += list(r52); obs5 += [r["w5"] for r in te]; n2 += [r["w2"] for r in te]; keep += te
    pred, obs5, n2 = map(np.array, (pred, obs5, n2))
    exp5 = pred * n2                                   # W5 attendu si le modèle R7 est exact
    exp5_unif = UNIF_R52 * n2                          # W5 attendu si tout était uniforme
    rel_pred = pred / UNIF_R52                         # popularité prédite de la combinaison tirée
    order = np.argsort(rel_pred); dec = np.array_split(order, 10)
    deciles = []
    for k, ix in enumerate(dec):
        deciles.append(dict(decile=k + 1, n=len(ix), pred_ratio=float(exp5[ix].sum() / exp5_unif[ix].sum()),
                            obs_ratio=float(obs5[ix].sum() / exp5_unif[ix].sum()),
                            calibration=float(obs5[ix].sum() / exp5[ix].sum()),
                            ic95_calibration=[float(v) for v in boot(rng, len(ix), lambda i, ix=ix: obs5[ix][i].sum() / exp5[ix][i].sum(), 1000)]))
    low = dec[0]
    # 10 % les moins joués selon le modèle, regroupés
    low_ic = boot(rng, len(low), lambda i: obs5[low][i].sum() / exp5[low][i].sum(), 2000)
    mot = {}
    M = [motifs(r["nums"]) for r in keep]
    for k in M[0]:
        ix = np.array([i for i, m in enumerate(M) if m[k]])
        if len(ix) < 20: continue
        ratio = obs5[ix].sum() / exp5[ix].sum()
        ic = boot(rng, len(ix), lambda i, ix=ix: obs5[ix][i].sum() / exp5[ix][i].sum(), 2000)
        mot[k] = dict(n=int(len(ix)), obs_sur_pred_R7=float(ratio), ic95=[float(v) for v in ic],
                      pred_ratio=float(exp5[ix].sum() / exp5_unif[ix].sum()), obs_ratio=float(obs5[ix].sum() / exp5_unif[ix].sum()))
    return dict(n=int(len(pred)), deciles=deciles,
                decile_bas=dict(calibration=deciles[0]["calibration"], ic95_calibration=[float(v) for v in low_ic]),
                note="W5/W2 est normalisé par W2, qui dépend aussi des numéros tirés : seul le rapport observé/prédit (calibration) s'interprète ; 1 = R7 exact, >1 = grilles plus jouées que R7 ne le dit.",
                motifs=mot,
                corr_log_pred_obs_par_tirage=float(np.corrcoef(np.log(rel_pred), np.log((obs5 + 0.5) / exp5_unif))[0, 1]))

# ---------------------------------------------------------------- E : étoiles
def part_E(prizes, draws, rows, rng):
    pool12 = [r for r in rows if q.star_pool(r["date"]) == 12]
    Y, YH, Y0, B = [], [], [], []
    pair_pred, pair_obs, in_univ = [], [], []
    n_paires = 66
    def okS(r): return r["s1"] >= 10_000 and r["s2"] >= 500
    for Yr in range(2019, 2027):
        tr = [r for r in pool12 if r["year"] < Yr and okS(r)]
        te = [r for r in pool12 if r["year"] == Yr and okS(r)]
        if len(tr) < 200 or not te: continue
        fit = P.fit_stars(sub(prizes, hi=f"{Yr}-01-01"), draws, 12, q.star_pool)
        if fit is None: continue
        rho = fit["rho"]; b = {s: P.SLOPE_STARS * (rho[s] - 1) for s in rho}
        # intercept de l'estimateur : moyenne d'entraînement des résidus
        ytr = np.array([math.log(r["s2"] / r["s1"]) for r in tr])
        a = float(np.mean(ytr - np.array([sum(b[s] for s in r["stars"]) for r in tr])))
        y0 = ytr.mean()
        for r in te:
            sb = sum(b[s] for s in r["stars"])
            Y.append(math.log(r["s2"] / r["s1"])); YH.append(a + sb); Y0.append(y0); B.append(sb)
        # paires : popularité observée de la paire tirée vs prédiction R7, univers des 17 paires les moins jouées
        pairs = sorted(itertools.combinations(range(1, 13), 2), key=lambda p: rho[p[0]] * rho[p[1]])
        univ = set(pairs[:17])
        for r in te:
            Wd = r["W"]
            nn = [sum(Wd.get((k, s), 0) for k in (2, 3, 4, 5)) for s in (0, 1, 2)]
            if sum(nn) < 10_000: continue
            p = tuple(sorted(r["stars"]))
            pair_obs.append(n_paires * nn[2] / sum(nn)); pair_pred.append(rho[p[0]] * rho[p[1]]); in_univ.append(p in univ)
    Y, YH, Y0, B = map(np.array, (Y, YH, Y0, B)); n = len(Y)
    pair_obs, pair_pred, in_univ = map(np.array, (pair_obs, pair_pred, in_univ))
    cal = lambda idx: np.polyfit(B[idx], (Y - Y0)[idx], 1)[0]
    m_in, m_out = pair_obs[in_univ].mean(), pair_obs[~in_univ].mean()
    return dict(n_test=int(n), r2_oos_R7_vs_intercept=float(r2oos(Y, YH, Y0)),
                r2_oos_ic95=list(boot(rng, n, lambda i: r2oos(Y[i], YH[i], Y0[i]))),
                pente_calibration=float(cal(np.arange(n))), pente_calibration_ic95=list(boot(rng, n, cal)),
                paires=dict(n_tirages=int(len(pair_obs)), n_dans_univers=int(in_univ.sum()),
                            pop_obs_paires_univers=float(m_in), pop_obs_autres_paires=float(m_out),
                            rapport=float(m_in / m_out),
                            ic95_rapport=list(boot(rng, len(pair_obs), lambda i: pair_obs[i][in_univ[i]].mean() / pair_obs[i][~in_univ[i]].mean(), 2000)),
                            pop_pred_univers=float(pair_pred[in_univ].mean()), pop_pred_autres=float(pair_pred[~in_univ].mean())))

# ---------------------------------------------------------------- F : popularité corrigée du moteur et partage
def part_F(res):
    tab = json.load(open(os.path.join(ROOT, "output", "popularite.json")))
    q.set_popularity(tab)
    U = q.impopular_universe()[0]
    rho = np.array([q.popularity(n) for n in q.ALL_NUMS])
    idx = np.array(U) - 1
    pn = np.prod(rho[idx], axis=1)
    cal = res["D_combinaison_tiree"]["decile_bas"]
    pe = res["E_etoiles"]["paires"]
    out = dict(popularite_numeros_R7_moyenne_univers=float(pn.mean()), plancher_v45=q.PLANCHER_POP_NUMS,
               facteur_calibration_decile_bas=cal["calibration"], ic95_facteur=cal["ic95_calibration"],
               popularite_numeros_corrigee=float(pn.mean() * cal["calibration"]),
               ic95_numeros_corrigee=[float(pn.mean() * v) for v in cal["ic95_calibration"]],
               popularite_paires_etoiles_univers_observee=pe["pop_obs_paires_univers"])
    lo, hi, mid = (out["ic95_numeros_corrigee"][0], out["ic95_numeros_corrigee"][1], out["popularite_numeros_corrigee"])
    pair = pe["pop_obs_paires_univers"]
    def part(l): return 1.0 if l < 1e-12 else (1 - math.exp(-l)) / l
    for v in (10_000_000, 25_000_000, 50_000_000):
        lam = lambda pop: v / 139_838_160 * pop
        out[f"gain_part_jackpot_ventes_{v // 1_000_000}M"] = dict(
            central=part(lam(mid * pair)) / part(lam(1.0)) - 1,
            bas=part(lam(lo * pair)) / part(lam(1.0)) - 1, haut=part(lam(hi * pair)) / part(lam(1.0)) - 1)
    out["hypothese"] = "numéros et étoiles supposés indépendants ; grille de référence = popularité 1 ; ventes supposées"
    return out

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "audit-2026-12", "validation_r7.json"))
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    draws, prizes, rows = load()
    res = dict(params=dict(seed=a.seed, n_tirages_avec_gagnants=len(rows), periode=[rows[0]["date"], rows[-1]["date"]]))
    for k, f in (("A_numeros_hors_echantillon", lambda: part_A(prizes, draws, rows, rng)),
                 ("B_stabilite_permutation", lambda: part_B(rows, rng)),
                 ("C_linearisation", lambda: part_C(prizes, draws, rows)),
                 ("D_combinaison_tiree", lambda: part_D(prizes, draws, rows, rng)),
                 ("E_etoiles", lambda: part_E(prizes, draws, rows, rng))):
        res[k] = f(); print("fait :", k)
    res["F_synthese_partage"] = part_F(res)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1, sort_keys=True, ensure_ascii=False, default=float)

if __name__ == "__main__":
    main()
