# -*- coding: utf-8 -*-
"""PR 2 de l'audit (analyse seule) : incertitude de R7 et du gain de partage du jackpot.

Hors pipeline (numpy toléré dans tools/), lecture seule : n'écrit que dans docs/audit-2026-12/pr2/.
Aucun lien avec la probabilité de gagner (inchangée). Seul le PARTAGE du jackpot est en jeu.

Ce que le script fait, dans l'ordre des demandes :
  1. Bootstrap IMBRIQUÉ : à chaque réplique, pour chaque année de test (fenêtre croissante, comme
     tools/validation_r7.py), l'échantillon d'ENTRAÎNEMENT est rééchantillonné (blocs de tirages
     consécutifs), la table R7 est RÉ-ESTIMÉE en entier (numéros et étoiles), puis évaluée sur un
     échantillon de TEST rééchantillonné lui aussi. L'incertitude de la table n'est donc plus ignorée.
  2. Validation chronologique des univers de 17 et de 33 paires d'étoiles sur LES MÊMES tirages de test,
     le classement des paires venant de la table estimée sur le passé seul.
  3. Intervalle de confiance du différentiel économique entre les deux univers (centimes par grille).
  4. Sensibilité à la dépendance numéros/étoiles : estimation empirique (régression sur les tirages) puis
     grille de valeurs d'un paramètre gamma (voir DEPENDANCE ci-dessous).
  5. Incertitude de l'extrapolation de la popularité des combinaisons COMPLÈTES vers le bas de l'échelle
     (cinq estimateurs de la popularité de l'univers du moteur, chacun avec son intervalle).
  6. Résultats en centimes par grille et en euros par an, sous hypothèses explicites (SCENARIOS).

Mesuré = calculé sur les gagnants par rang du dépôt. Simulé = bootstrap. Supposé = ventes, jackpot,
modèle de dépendance, formule de partage. Rien n'est modifié dans le moteur, le registre ou les règles.

DEPENDANCE. Hypothèse du moteur : popularité d'une grille = popularité des numéros x popularité de la
paire d'étoiles (indépendance). Alternative testée : la paire d'étoiles choisie par les joueurs dépend
de la popularité de leurs numéros. Loi de la paire sachant les numéros X : pp(s | X) proportionnelle à
pp(s) puissance theta, theta = 1 + gamma x log(popularité de X), normalisée. gamma = 0 : indépendance.
gamma > 0 : les joueurs qui jouent des numéros peu populaires choisissent des paires plus proches de la
moyenne (l'avantage des paires peu jouées fond). gamma < 0 : l'inverse.

Rejeu complet (environ 10 minutes sur 2 coeurs) :
  python3 tools/incertitude_r7.py --reps 2000 --seed 20261219
Contrôles préalables (secondes) : python3 tools/incertitude_r7.py --verifie
"""
import argparse, itertools, json, math, os, sys, time
import numpy as np
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
import qsc_euromillions as q
import popularite as P
import validation_r7 as V

SLOPE_N, SLOPE_S = P.SLOPE_NUMS, P.SLOPE_STARS
P_JP = 1.0 / 139_838_160
UNIF_R52 = V.UNIF_R52
PAIRS = list(itertools.combinations(range(1, 13), 2))
PI = np.array([a - 1 for a, _ in PAIRS]); PJ = np.array([b - 1 for _, b in PAIRS])
FOLDS_N = range(2014, 2027)
FOLDS_S = range(2019, 2027)
TAILS = (0.02, 0.05, 0.10, 0.20, 0.30)
N_UNIV_SAMPLE = 300          # grilles de l'univers tirées pour mesurer sa popularité prédite (hors modèle linéaire)
OUT_DIR = os.path.join(ROOT, "docs", "audit-2026-12", "pr2")

# Scénarios (jackpot en euros, ventes en nombre de grilles). SUPPOSÉS : le jackpot n'est pas dans les CSV. Les ventes
# sont celles MESURÉES (médianes depuis 2024, W2 / 0,0670) pour 0 report (18 M), 8 à 11 reports (29 M), 12 reports et plus
# (36 M) ; faire correspondre 100 M à 8-11 reports et 200 M à 12+ est une HYPOTHÈSE, de même que 150 M = 33 M.
SCENARIOS = [("jackpot 20 M, ventes 18 M", 20e6, 18e6), ("jackpot 100 M, ventes 29 M", 100e6, 29e6),
             ("jackpot 150 M, ventes 33 M", 150e6, 33e6), ("jackpot 200 M, ventes 36 M", 200e6, 36e6)]
GRILLES_AN = (("104 grilles/an (1 par tirage)", 104), ("208 grilles/an (budget 520 EUR tout en EuroMillions)", 208))
GAMMAS = (-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, "emp")
ESTIMATEURS = ("E1_R7_brut", "E2_calibre_decile1", "E3_plancher_moteur", "E4_plateau_converti", "E5_extrapolation_log", "E6_plateau_brut_borne_haute")

# ------------------------------------------------------------------ outils
def ridge_fit(idx, y, k, per_row, slope):
    """Même estimateur que popularite._ridge_fit (ridge 1e-6, recentrage), version numpy."""
    n = len(y)
    A = np.zeros((n, k + 1)); A[:, 0] = 1.0
    A[np.arange(n)[:, None], idx + 1] = 1.0
    G = A.T @ A
    G[np.arange(1, k + 1), np.arange(1, k + 1)] += 1e-6
    beta = np.linalg.solve(G, A.T @ y)
    a, b = beta[0], beta[1:]
    mb = b.mean(); b = b - mb; a = a + per_row * mb
    return a, np.maximum(0.3, 1.0 + b / slope)

def resample(rng, idx, L):
    n = len(idx)
    if rng is None or n == 0: return idx
    if L <= 1: return idx[rng.integers(0, n, n)]
    L = min(L, n); nb = -(-n // L)
    st = rng.integers(0, n - L + 1, nb)
    return idx[(st[:, None] + np.arange(L)).ravel()[:n]]

def part(lmb):
    lmb = np.asarray(lmb, float)
    return np.where(lmb < 1e-12, 1.0, (1 - np.exp(-np.maximum(lmb, 1e-12))) / np.maximum(lmb, 1e-12))

def gain_jackpot(J, N, pop):
    """Espérance de la composante jackpot par grille (EUR) : J x p x E[1/(1+K)], K ~ Poisson(N p pop). SUPPOSÉ."""
    return J * P_JP * part(N * P_JP * pop)

def r2(y, yh, y0): return 1.0 - np.sum((y - yh) ** 2) / np.sum((y - y0) ** 2)
def slope_cal(sb, dy):
    sb_c = sb - sb.mean(); return float((sb_c * (dy - dy.mean())).sum() / (sb_c ** 2).sum())

# ------------------------------------------------------------------ données et combinaisons
class D: pass
def build_data():
    draws, prizes, rows = V.load()
    d = D()
    use = sorted([r for r in rows if V.usable(r)], key=lambda r: r["date"])
    d.rowsN = use
    d.idxN = np.array([[n - 1 for n in r["nums"]] for r in use])
    d.numsN = [r["nums"] for r in use]
    d.yN = np.array([math.log(r["w3"] / r["w2"]) for r in use])
    d.yearN = np.array([r["year"] for r in use])
    d.w2 = np.array([r["w2"] for r in use], float); d.w5 = np.array([r["w5"] for r in use], float)
    d.fold_N = {Y: (np.flatnonzero(d.yearN < Y), np.flatnonzero(d.yearN == Y)) for Y in FOLDS_N}
    d.allN = np.arange(len(use))
    S = sorted([r for r in rows if q.star_pool(r["date"]) == 12 and r["s1"] >= 10_000 and r["s2"] >= 500], key=lambda r: r["date"])
    d.idxS = np.array([[s - 1 for s in r["stars"]] for r in S])
    d.numsS = np.array([[n - 1 for n in r["nums"]] for r in S])
    d.yS = np.array([math.log(r["s2"] / r["s1"]) for r in S])
    d.yearS = np.array([r["year"] for r in S])
    d.pairS = np.array([PAIRS.index(tuple(sorted(r["stars"]))) for r in S])
    po = []
    for r in S:
        nn = [sum(r["W"].get((k, s), 0) for k in (2, 3, 4, 5)) for s in (0, 1, 2)]
        po.append(66 * nn[2] / sum(nn) if sum(nn) >= 10_000 else np.nan)
    d.pobsS = np.array(po)
    d.fold_S = {Y: (np.flatnonzero(d.yearS < Y), np.flatnonzero(d.yearS == Y)) for Y in FOLDS_S}
    d.allS = np.arange(len(S))
    allr = sorted(rows, key=lambda r: r["date"]); d.nall = len(allr)
    dN = {r["date"]: i for i, r in enumerate(use)}; dS = {r["date"]: i for i, r in enumerate(S)}
    d.posN = np.array([dN.get(r["date"], -1) for r in allr]); d.posS = np.array([dS.get(r["date"], -1) for r in allr])
    d.draws, d.prizes, d.rows = draws, prizes, rows
    return d

_COMBOS = {}
def combos():
    """C(50,5) en indices 0..49 (triés), et masque « aucun motif pénalisé » (équivalent vectorisé de shape_penalty)."""
    if "C" not in _COMBOS:
        C = np.fromiter(itertools.chain.from_iterable(itertools.combinations(range(50), 5)), dtype=np.uint8).reshape(-1, 5)
        s = C.astype(np.int16) + 1
        pen = (s[:, 4] <= 31) | (((s % 5) == 0).sum(1) >= 3) | ((s[:, 2:] - s[:, :3] == 2).any(1))
        dd = np.diff(s, axis=1); pen |= (dd[:, 0] == dd[:, 1]) & (dd[:, 1] == dd[:, 2]) & (dd[:, 2] == dd[:, 3])
        pen |= ((s % 10) == (s[:, :1] % 10)).all(1)
        _COMBOS["C"], _COMBOS["ok"] = C, ~pen
    return _COMBOS["C"], _COMBOS["ok"]

def universe(rho, quantile=0.10, rng=None, n_sample=N_UNIV_SAMPLE, hist=False):
    """Univers du moteur pour une table rho : popularité moyenne (produit) et popularité prédite R7 (e5/e2)
       d'un échantillon de ses grilles, vues comme des combinaisons tirées."""
    C, ok = combos()
    logs = np.log(rho)[C].sum(1)
    k = int(quantile * len(C)); thr = np.partition(logs, k)[k]
    keep = (logs <= thr) & ok
    pn = float(np.exp(logs[keep]).mean())
    pos = np.flatnonzero(keep)
    g = rng if rng is not None else np.random.default_rng(1)
    sel = g.choice(pos, n_sample, replace=False)
    _, r52 = V.exact_stats(rho, [tuple(int(v) + 1 for v in C[i]) for i in sel])
    if hist:
        edges = np.linspace(logs.min(), logs.max(), 161)
        return pn, float(np.mean(r52 / UNIF_R52)), int(keep.sum()), (edges, np.histogram(logs, bins=edges)[0], np.histogram(logs[keep], bins=edges)[0])
    return pn, float(np.mean(r52 / UNIF_R52)), int(keep.sum())

def jensen(hh, rhoS, kn, ks, pop_num, pop_pair, scen=None):
    """Sensibilité de la référence « grille de popularité moyenne » (part(lambda x 1)) : part() est convexe, donc
       l'espérance sur une grille tirée uniformément dans un univers de popularités hétérogènes est plus haute que
       part(popularité moyenne). Les deux membres de la différence sont ici calculés sur la distribution des popularités :
       moteur = grilles de l'univers x paires des 33 moins jouées ; référence = toutes les grilles x 66 paires.
       Dispersion : popularité R7 élevée à la puissance de calibration (kn numéros, ks étoiles), niveau du moteur recalé
       sur l'estimateur choisi. MODÈLE : indépendance numéros/étoiles."""
    edges, ha, hk = hh; c = 0.5 * (edges[1:] + edges[:-1])
    wa, wk = ha / ha.sum(), hk / hk.sum()
    pp = rhoS[PI] * rhoS[PJ]; U = np.argsort(pp, kind="stable")[:33]
    out = {}
    for f in (0.5, 1.0, 2.0):          # facteur de dispersion appliqué aux deux exposants de calibration
        base = np.exp(f * kn * c); pn_all = base / (wa * base).sum()
        pn_u = pn_all * (pop_num / (wk * pn_all).sum())
        ppc = pp ** (f * ks); ppc = ppc / ppc.mean(); ppu = ppc[U] * (pop_pair / ppc[U].mean())
        for i, (_, J, N) in enumerate(scen or SCENARIOS):
            lam = N * P_JP
            ref = float((wa * part(lam * pn_all[:, None] * ppc[None, :]).mean(1)).sum())
            eng = float((wk * part(lam * pn_u[:, None] * ppu[None, :]).mean(1)).sum())
            rm, em = float(part(lam)), float(part(lam * pop_num * pop_pair))
            sfx = "" if f == 1.0 else f"_f{f}"
            out[f"H_ref{sfx}_{i}"], out[f"H_eng{sfx}_{i}"] = ref, eng
            if f == 1.0: out[f"H_refmoy_{i}"], out[f"H_engmoy_{i}"] = rm, em
            else: out[f"H_refmoy{sfx}_{i}"], out[f"H_engmoy{sfx}_{i}"] = rm, em
    return out

# ------------------------------------------------------------------ une réplique (ou le point, si rng est None)
def replicate(d, rng, L, placebo=False, joint=False):
    """joint=True : UNE réalisation de blocs de l'historique, partagée par toutes les fenêtres chronologiques et par les
       estimations numéros/étoiles (au lieu d'un rééchantillonnage indépendant par fenêtre, numéros et étoiles)."""
    out = {}
    if joint and rng is not None:
        pos = resample(rng, np.arange(d.nall), L)
        sN, sS = d.posN[pos], d.posS[pos]; sN, sS = sN[sN >= 0], sS[sS >= 0]
        fold_N = {Y: (sN[d.yearN[sN] < Y], sN[d.yearN[sN] == Y]) for Y in FOLDS_N}
        fold_S = {Y: (sS[d.yearS[sS] < Y], sS[d.yearS[sS] == Y]) for Y in FOLDS_S}
        allN, allS, rs = sN, sS, None
    else:
        fold_N, fold_S, allN, allS, rs = d.fold_N, d.fold_S, d.allN, d.allS, rng
    # ---------- numéros : table ré-estimée par année, évaluation hors échantillon
    Y, YH, Y0, SB, PR, O5, N2, PN = [], [], [], [], [], [], [], []
    rho_year = {}
    for Yr in FOLDS_N:
        tr, te = fold_N[Yr]
        if len(tr) < 300 or len(te) == 0: continue
        trb, teb = resample(rs, tr, L), resample(rs, te, L)
        a, rho = ridge_fit(d.idxN[trb], d.yN[trb], 50, 5, SLOPE_N); rho_year[Yr] = rho
        sb = (SLOPE_N * (rho - 1))[d.idxN[teb]].sum(1)
        Y.append(d.yN[teb]); YH.append(a + sb); Y0.append(np.full(len(teb), d.yN[trb].mean())); SB.append(sb)
        _, r52 = V.exact_stats(rho, [d.numsN[i] for i in teb])
        PR.append(r52); O5.append(d.w5[teb]); N2.append(d.w2[teb]); PN.append(np.exp(np.log(rho)[d.idxN[teb]].sum(1)))
    Y, YH, Y0, SB, PR, O5, N2, PN = map(np.concatenate, (Y, YH, Y0, SB, PR, O5, N2, PN))
    out["A_r2_oos"] = float(r2(Y, YH, Y0)); out["A_pente"] = slope_cal(SB, Y - Y0)
    exp5, exp5u = PR * N2, UNIF_R52 * N2
    order = np.argsort(PR); n = len(order)
    k10 = len(np.array_split(order, 10)[0])
    out["D_cal_decile1"] = float(O5[order[:k10]].sum() / exp5[order[:k10]].sum())
    out["D_pred_decile1"] = float(exp5[order[:k10]].sum() / exp5u[order[:k10]].sum())
    for f in TAILS:
        t = order[:int(round(f * n))]
        out[f"D_pop_{int(f * 100)}"] = float(O5[t].sum() / exp5u[t].sum())
        out[f"D_cal_{int(f * 100)}"] = float(O5[t].sum() / exp5[t].sum())
        out[f"D_pn_{int(f * 100)}"] = float(PN[t].mean())
        out[f"D_vrai_{int(f * 100)}"] = out[f"D_cal_{int(f * 100)}"] * out[f"D_pn_{int(f * 100)}"]
    # courbe de calibration locale : 6 classes dans les 30 % les moins joués, log c contre log prédit
    bins = np.array_split(order[:int(round(0.30 * n))], 6)
    xb = np.log([exp5[b].sum() / exp5u[b].sum() for b in bins]); yb = np.log([O5[b].sum() / exp5[b].sum() for b in bins])
    sl, ic = np.polyfit(xb, yb, 1)
    out["D_courbe_pente"] = float(sl)
    # ---------- univers du moteur : table finale ré-estimée sur tout l'échantillon
    trb = resample(rs, allN, L)
    _, rhoF = ridge_fit(d.idxN[trb], d.yN[trb], 50, 5, SLOPE_N)
    pn, rel_univ, nu, hh = universe(rhoF, rng=rng, hist=True)
    out["U_pn"] = pn; out["U_rel_pred"] = rel_univ
    out["U_cal_extrap"] = float(math.exp(ic + sl * math.log(rel_univ)))
    # ---------- étoiles : classement des paires par la table du passé, popularité observée des paires tirées
    Ys, YHs, Y0s, Bs, RK, PO, AD, BD = [], [], [], [], [], [], [], []
    for Yr in FOLDS_S:
        tr, te = fold_S[Yr]
        if len(tr) < 200 or len(te) == 0: continue
        trb, teb = resample(rs, tr, L), resample(rs, te, L)
        _, rho = ridge_fit(d.idxS[trb], d.yS[trb], 12, 2, SLOPE_S)
        b = SLOPE_S * (rho - 1)
        a = float(np.mean(d.yS[trb] - b[d.idxS[trb]].sum(1)))
        sb = b[d.idxS[teb]].sum(1)
        Ys.append(d.yS[teb]); YHs.append(a + sb); Y0s.append(np.full(len(teb), d.yS[trb].mean())); Bs.append(sb)
        order_p = np.argsort(rho[PI] * rho[PJ], kind="stable")
        rank = np.empty(66, int); rank[order_p] = np.arange(66)
        po = d.pobsS[teb]; ok = ~np.isnan(po)
        RK.append(rank[d.pairS[teb]][ok]); PO.append(po[ok])
        if Yr in rho_year:
            AD.append(np.log(rho_year[Yr])[d.numsS[teb]].sum(1)[ok]); BD.append(np.log(rho)[d.idxS[teb]].sum(1)[ok])
    Ys, YHs, Y0s, Bs, RK, PO, AD, BD = map(np.concatenate, (Ys, YHs, Y0s, Bs, RK, PO, AD, BD))
    out["E_r2_oos"] = float(r2(Ys, YHs, Y0s)); out["E_pente"] = slope_cal(Bs, Ys - Y0s)
    ref = float(PO.mean())
    out["P_tous"] = ref; out["P_n"] = int(len(PO))
    for nm, m in (("17", RK < 17), ("33", RK < 33), ("ajoutees", (RK >= 17) & (RK < 33)), ("hors33", RK >= 33), ("hors17", RK >= 17)):
        out[f"P_pop_{nm}"] = float(PO[m].mean()); out[f"P_n_{nm}"] = int(m.sum()); out[f"P_rel_{nm}"] = out[f"P_pop_{nm}"] / ref
    # dépendance : log(pair_obs) ~ 1 + b + a + a*b (variables centrées)
    if placebo: AD = AD[rng.permutation(len(AD))]          # témoin : rompt tout lien numéros/paire
    ac, bc = AD - AD.mean(), BD - BD.mean()
    Xd = np.column_stack([np.ones(len(ac)), bc, ac, ac * bc]); coef = np.linalg.lstsq(Xd, np.log(PO), rcond=None)[0]
    out["G_beta_b"], out["G_delta_a"], out["G_gamma"] = float(coef[1]), float(coef[2]), float(coef[3])
    # ---------- référence hétérogène (estimateur E5, indépendance) ; table d'étoiles finale ré-estimée sur tout l'échantillon
    trS = resample(rs, allS, L)
    _, rhoS = ridge_fit(d.idxS[trS], d.yS[trS], 12, 2, SLOPE_S)
    out.update(jensen(hh, rhoS, min(1.0, max(0.5, out["A_pente"])), min(1.0, max(0.5, out["E_pente"])), pn * out["U_cal_extrap"], out["P_rel_33"]))
    return out

# ------------------------------------------------------------------ parallélisme
_D = {}
def _init(seed, L, joint=False):
    _D["d"] = build_data(); _D["seed"] = seed; _D["L"] = L; _D["joint"] = joint
def _work(r):
    return replicate(_D["d"], np.random.default_rng([_D["seed"], r]), _D["L"], joint=_D["joint"])

# ------------------------------------------------------------------ économie
def popularite_estimateurs(rec):
    """Popularité des NUMÉROS de l'univers du moteur (1 = grille uniforme) selon cinq estimateurs. MESURÉ + SUPPOSÉ."""
    pn = rec["U_pn"]
    return {"E1_R7_brut": pn, "E2_calibre_decile1": pn * rec["D_cal_decile1"], "E3_plancher_moteur": np.full_like(pn, q.PLANCHER_POP_NUMS),
            "E4_plateau_converti": rec["D_vrai_5"], "E5_extrapolation_log": pn * rec["U_cal_extrap"],
            "E6_plateau_brut_borne_haute": rec["D_pop_5"]}

def rho_etoiles_prod():
    tab = json.load(open(os.path.join(ROOT, "output", "popularite.json")))
    r = np.array([tab["stars"][str(s)] for s in range(1, 13)], float)
    pp = r[PI] * r[PJ]; return pp / pp.mean(), np.argsort(pp, kind="stable")

def pp_dependance(gamma, a_x, pp, order, nU, level):
    """Popularité moyenne des nU paires les moins jouées quand la loi de la paire est inclinée par theta = 1 + gamma a_x.
       Niveau recalé sur la mesure `level` pour gamma = 0."""
    def m(th):
        t = pp ** th; t = t / t.mean(); return t[order[:nU]].mean()
    th = 1.0 + gamma * a_x
    return level * m(th) / m(1.0)

def economie(recs, ref_unif=1.0):
    """Tables de résultats : pour chaque réplique, gain de partage et différentiel 33 contre 17, en centimes par grille."""
    pp, order = rho_etoiles_prod()
    est = popularite_estimateurs(recs)
    res = {"gain_partage": {}, "differentiel_33_vs_17": {}, "sensibilite_gamma": {}, "reference_heterogene": {}}
    pct = lambda v: [float(np.percentile(v, 2.5)), float(np.median(v)), float(np.percentile(v, 97.5))]
    for i_sc, (sc, J, N) in enumerate(SCENARIOS):
        g_unif = gain_jackpot(J, N, 1.0)
        gm_, gh_ = 100 * J * P_JP * (recs[f"H_engmoy_{i_sc}"] - recs[f"H_refmoy_{i_sc}"]), 100 * J * P_JP * (recs[f"H_eng_{i_sc}"] - recs[f"H_ref_{i_sc}"])
        res["reference_heterogene"][sc] = {"gain_reference_moyenne_centimes": pct(gm_), "gain_reference_heterogene_centimes": pct(gh_),
                                            "ecart_centimes": pct(gh_ - gm_), "ecart_relatif_pct": pct(100 * (gh_ / gm_ - 1)),
                                            "part_ref_moyenne": pct(recs[f"H_refmoy_{i_sc}"]), "part_ref_heterogene": pct(recs[f"H_ref_{i_sc}"])}
        for f in (0.5, 2.0):
            gh_f = 100 * J * P_JP * (recs[f"H_eng_f{f}_{i_sc}"] - recs[f"H_ref_f{f}_{i_sc}"])
            gm_f = 100 * J * P_JP * (recs[f"H_engmoy_f{f}_{i_sc}"] - recs[f"H_refmoy_f{f}_{i_sc}"])
            res["reference_heterogene"][sc][f"dispersion_x{f}"] = {"ecart_relatif_pct": pct(100 * (gh_f / gm_f - 1)), "ecart_centimes": pct(gh_f - gm_f)}
        for e in ESTIMATEURS:
            pn = est[e]
            # indépendance (gamma = 0) : popularité jointe = numéros x paire observée
            g33 = gain_jackpot(J, N, pn * recs["P_rel_33"]); g17 = gain_jackpot(J, N, pn * recs["P_rel_17"])
            res["gain_partage"][f"{sc} | {e}"] = {"centimes_par_grille": pct(100 * (g33 - g_unif)),
                                                   "relatif_pct": pct(100 * (g33 / g_unif - 1)), "pop_numeros": pct(pn), "pop_joint": pct(pn * recs["P_rel_33"])}
            res["differentiel_33_vs_17"][f"{sc} | {e}"] = {"centimes_par_grille_cout_du_33": pct(100 * (g17 - g33))}
        # sensibilité à gamma, estimateur central E5 (puis E2)
        for e in ("E2_calibre_decile1", "E5_extrapolation_log"):
            for gm in GAMMAS:
                a_x = np.log(est[e])
                gv = recs["G_gamma"] if gm == "emp" else np.full(len(a_x), gm)
                ppn33 = np.array([pp_dependance(gv[i], a_x[i], pp, order, 33, recs["P_rel_33"][i]) for i in range(len(a_x))])
                ppn17 = np.array([pp_dependance(gv[i], a_x[i], pp, order, 17, recs["P_rel_17"][i]) for i in range(len(a_x))])
                g33 = gain_jackpot(J, N, est[e] * ppn33); g17 = gain_jackpot(J, N, est[e] * ppn17)
                res["sensibilite_gamma"][f"{sc} | {e} | gamma=" + (gm if gm == "emp" else f"{gm:+.1f}")] = {
                    "gain_centimes_par_grille": pct(100 * (g33 - g_unif)), "cout_du_33_centimes": pct(100 * (g17 - g33)),
                    "pop_paires_33": pct(ppn33)}
    return res

def correlations_estimateurs(recs):
    est = popularite_estimateurs(recs); noms = [e for e in ESTIMATEURS if np.std(est[e]) > 0]
    M = np.corrcoef(np.vstack([np.asarray(est[e], float) for e in noms]))
    return {"estimateurs": noms, "matrice": M.tolist(), "exclus_car_constants": [e for e in ESTIMATEURS if e not in noms]}

def ventes_par_reports(d):
    """Ventes (nb de grilles) estimées par W2 / P(exactement 2 numéros) selon le nombre de reports du jackpot. SUPPOSÉ : P = 0,0670."""
    pr = d.prizes; rep = {}; k = 0
    for dt in sorted(pr):
        W = pr[dt]
        if (5, 2) in W:
            rep[dt] = k; k = 0 if W[(5, 2)] > 0 else k + 1
    res = {}
    for since in ("2020-01-01", "2024-01-01"):
        rows = [(rep[r["date"]], r["w2"] / 0.0670) for r in d.rows if r["date"] >= since and r["date"] in rep]
        out = {}
        for lab, lo, hi in (("0 report", 0, 0), ("1-3", 1, 3), ("4-7", 4, 7), ("8-11", 8, 11), ("12+", 12, 99)):
            v = [x for k_, x in rows if lo <= k_ <= hi]
            if len(v) >= 5: out[lab] = {"n": len(v), "mediane_M": float(np.median(v) / 1e6), "p10_M": float(np.percentile(v, 10) / 1e6), "p90_M": float(np.percentile(v, 90) / 1e6)}
        res[f"depuis_{since[:4]}"] = out
    return res

def ecrire_tables(res, path):
    """Tables Markdown générées à partir du JSON (aucune retranscription à la main)."""
    f3 = lambda v: f"{v[1]:.3f} [{v[0]:.3f} ; {v[2]:.3f}]"
    f2 = lambda v: f"{v[1]:.2f} [{v[0]:.2f} ; {v[2]:.2f}]"
    L = [f"# Résultats générés (graine {res['params']['seed']}, {res['params']['repliques']} réplications, blocs de {res['params']['bloc']} tirages)", "",
         "Chaque cellule : médiane [intervalle à 95 % par percentiles]. Généré par `tools/incertitude_r7.py`, ne pas éditer à la main.", ""]
    B, Pt, BB = res["bootstrap"], res["point"], res["bootstrap_basique"]
    L += ["## 1. Validation hors échantillon, table ré-estimée à chaque réplique", "",
          "| Quantité | Point (données réelles) | Bootstrap imbriqué | Intervalle basique |", "|---|---|---|---|"]
    for k, nm in (("A_r2_oos", "R2 hors échantillon, numéros"), ("A_pente", "Pente de calibration, numéros"), ("D_cal_decile1", "Calibration du décile le moins joué"),
                  ("E_r2_oos", "R2 hors échantillon, étoiles"), ("E_pente", "Pente de calibration, étoiles")):
        L.append(f"| {nm} | {Pt[k]:.3f} | {f3(B[k])} | [{BB[k][0]:.3f} ; {BB[k][1]:.3f}] |")
    L += ["", "## 2. Univers de 17 et de 33 paires, mêmes tirages de test (popularité observée de la paire tirée, 1 = moyenne)", "",
          "| Groupe de paires | Tirages (point) | Point | Bootstrap imbriqué | Rapport à la moyenne de toutes les paires (utilisé pour l'économie) |", "|---|---|---|---|---|"]
    for k, nm in (("P_pop_17", "17 paires les moins jouées (ancien univers)"), ("P_pop_ajoutees", "paires 18 à 33 (ajoutées quand l'univers passe à 33)"), ("P_pop_33", "33 paires les moins jouées (univers actuel)"),
                  ("P_pop_hors33", "34 autres paires"), ("P_tous", "toutes les paires (vaudrait 1 sans bruit)")):
        n = {"P_pop_17": "P_n_17", "P_pop_ajoutees": "P_n_ajoutees", "P_pop_33": "P_n_33", "P_pop_hors33": "P_n_hors33", "P_tous": "P_n"}[k]
        kr = k.replace("P_pop", "P_rel")
        L.append(f"| {nm} | {Pt[n]} | {Pt[k]:.3f} | {f3(B[k])} | " + ("1 par construction" if k == "P_tous" else f3(B[kr])) + " |")
    L += ["", f"Part des réplications où l'univers de 17 paires est moins populaire que celui de 33 : {res['p_valeur_differentiel']['P(pop17 < pop33)']:.3f}.", "",
          "## 3. Popularité des numéros de l'univers du moteur selon six estimateurs (1 = grille uniforme)", "",
          "| Estimateur | Médiane [IC 95 %] |", "|---|---|"]
    E = res["economie"]["gain_partage"]; sc0 = SCENARIOS[1][0]
    for e in ESTIMATEURS: L.append(f"| {e} | {f3(E[f'{sc0} | {e}']['pop_numeros'])} |")
    cm = res["correlation_estimateurs"]
    L += ["", "Corrélation de Pearson entre estimateurs sur les réplications (E3, constant, exclu). Les estimateurs partagent les mêmes données et les mêmes hypothèses, ils ne sont pas indépendants.", "",
          "| | " + " | ".join(cm["estimateurs"]) + " |", "|---|" + "---|" * len(cm["estimateurs"])]
    for nm, row in zip(cm["estimateurs"], cm["matrice"]): L.append(f"| {nm} | " + " | ".join(f"{v:.2f}" for v in row) + " |")
    for tit, key, fac in (("4. Gain de partage du jackpot face à une grille uniforme (jackpot seul)", "gain_partage", None),
                          ("5. Coût du passage de 17 à 33 paires (positif = le 33 rapporte moins)", "differentiel_33_vs_17", None)):
        L += ["", f"## {tit}", "", "Centimes par grille, puis euros par an pour " + " et ".join(g for g, _ in GRILLES_AN) + ".", "",
              "| Scénario | Estimateur | Centimes par grille | EUR/an (104) | EUR/an (208) |", "|---|---|---|---|---|"]
        for k, v in res["economie"][key].items():
            c = v["centimes_par_grille"] if key == "gain_partage" else v["centimes_par_grille_cout_du_33"]
            sc, e = k.split(" | ")
            if e not in ESTIMATEURS: continue
            L.append(f"| {sc} | {e} | {f3(c)} | {f2([x * 104 / 100 for x in c])} | {f2([x * 208 / 100 for x in c])} |")
    L += ["", "## 5 bis. Référence « grille de popularité moyenne » contre référence hétérogène (estimateur E5, indépendance)", "",
          "Gain moteur moins référence, en centimes par grille. « Moyenne » : grille de popularité 1 (calcul des tables 4 à 6). « Hétérogène » : espérance sur la distribution des popularités, grille tirée uniformément dans l'univers du moteur contre dans toutes les grilles.", "",
          "| Scénario | Gain, référence moyenne | Gain, référence hétérogène | Écart (centimes) | Écart relatif (%) |", "|---|---|---|---|---|"]
    for sc, v in res["economie"]["reference_heterogene"].items():
        L.append(f"| {sc} | {f3(v['gain_reference_moyenne_centimes'])} | {f3(v['gain_reference_heterogene_centimes'])} | {f3(v['ecart_centimes'])} | {f2(v['ecart_relatif_pct'])} |")
    L += ["", "Sensibilité à la dispersion supposée des popularités (écart relatif en %, exposants de calibration multipliés par 0,5 puis par 2) :", "",
          "| Scénario | dispersion x0,5 | dispersion x1 | dispersion x2 |", "|---|---|---|---|"]
    for sc, v in res["economie"]["reference_heterogene"].items():
        L.append(f"| {sc} | {f2(v['dispersion_x0.5']['ecart_relatif_pct'])} | {f2(v['ecart_relatif_pct'])} | {f2(v['dispersion_x2.0']['ecart_relatif_pct'])} |")
    L += ["", "## 6. Sensibilité à la dépendance numéros/étoiles (estimateur E5)", "", "| Scénario | gamma | Gain (centimes/grille) | Coût du 33 (centimes/grille) | Popularité des 33 paires |", "|---|---|---|---|---|"]
    for k, v in res["economie"]["sensibilite_gamma"].items():
        sc, e, gm = k.split(" | ")
        if e != "E5_extrapolation_log": continue
        L.append(f"| {sc} | {gm.split('=')[1]} | {f3(v['gain_centimes_par_grille'])} | {f3(v['cout_du_33_centimes'])} | {f3(v['pop_paires_33'])} |")
    g = res["dependance_empirique"]
    L += ["", f"Estimation empirique de gamma : {f3(g['gamma'])} ; pente de la paire : {f3(g['beta_paire'])} ; effet direct des numéros : {f3(g['delta_numeros'])}.", "",
          "## 7. Ventes estimées (W2 / 0,0670, SUPPOSÉ) selon le nombre de reports", "", "| Période | Reports | Tirages | Médiane (M) | P10 | P90 |", "|---|---|---|---|---|---|"]
    for per, tab in res["ventes_par_reports"].items():
        for lab, v in tab.items(): L.append(f"| {per} | {lab} | {v['n']} | {v['mediane_M']:.1f} | {v['p10_M']:.1f} | {v['p90_M']:.1f} |")
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")

# ------------------------------------------------------------------ contrôles
def verifie(d):
    ok = True
    def chk(nom, cond, detail=""):
        nonlocal ok; ok &= bool(cond); print(("OK    " if cond else "ECHEC ") + nom, detail)
    fn = P.fit_numbers(d.prizes, d.draws)
    _, rho = ridge_fit(d.idxN, d.yN, 50, 5, SLOPE_N)
    chk("ridge numpy = popularite.fit_numbers (50 rho)", max(abs(rho[n - 1] - fn["rho"][n]) for n in range(1, 51)) < 1e-6,
        f"écart max {max(abs(rho[n - 1] - fn['rho'][n]) for n in range(1, 51)):.2e}")
    fs = P.fit_stars(d.prizes, d.draws, 12, q.star_pool)
    _, rs = ridge_fit(d.idxS, d.yS, 12, 2, SLOPE_S)
    chk("ridge numpy = popularite.fit_stars (12 rho)", max(abs(rs[s - 1] - fs["rho"][s]) for s in range(1, 13)) < 1e-6)
    C, okm = combos(); g = np.random.default_rng(7); ix = g.choice(len(C), 30000, replace=False)
    chk("masque de motifs = shape_penalty == 0 (30 000 grilles)", all(okm[i] == (q.shape_penalty([int(v) + 1 for v in C[i]]) == 0) for i in ix))
    pt = replicate(d, None, 0)
    # référence : les fonctions de validation_r7.py rejouées sur les données d'aujourd'hui (le JSON commité
    # dans docs/ date d'avant les deux derniers tirages : il n'est donc pas la bonne référence)
    g = np.random.default_rng(0)
    A_ = V.part_A(d.prizes, d.draws, d.rows, g); D_ = V.part_D(d.prizes, d.draws, d.rows, g); E_ = V.part_E(d.prizes, d.draws, d.rows, g)
    for nom, a, b in (("R2 hors échantillon numéros", pt["A_r2_oos"], A_["r2_oos_R7_vs_intercept"]),
                      ("pente de calibration numéros", pt["A_pente"], A_["pente_calibration"]),
                      ("calibration décile bas", pt["D_cal_decile1"], D_["decile_bas"]["calibration"]),
                      ("R2 hors échantillon étoiles", pt["E_r2_oos"], E_["r2_oos_R7_vs_intercept"]),
                      ("pente de calibration étoiles", pt["E_pente"], E_["pente_calibration"]),
                      ("popularité observée des 17 paires", pt["P_pop_17"], E_["paires"]["pop_obs_paires_univers"]),
                      ("popularité observée hors 17 paires", pt["P_pop_hors17"], E_["paires"]["pop_obs_autres_paires"])):
        chk(f"point = validation_r7.py rejoué : {nom}", abs(a - b) < 1e-9, f"({a:.6f} contre {b:.6f})")
    pl = np.array([replicate(d, np.random.default_rng([99, i]), 26, placebo=True)["G_gamma"] for i in range(200)])
    chk("témoin : gamma estimé sur numéros permutés centré sur 0", abs(pl.mean()) < 0.15 and np.percentile(pl, 2.5) < 0 < np.percentile(pl, 97.5),
        f"(moyenne {pl.mean():+.3f}, IC95 [{np.percentile(pl, 2.5):+.2f} ; {np.percentile(pl, 97.5):+.2f}])")
    print("point : popularité R7 de l'univers (table ré-estimée sur tout l'échantillon) =", round(pt["U_pn"], 4))
    return ok

def comparer(chemins, sortie):
    """Compare les procédures de bootstrap sur les quantités qui comptent (médiane [IC 95 %] et largeur)."""
    R = {lab: json.load(open(os.path.join(OUT_DIR, f))) for lab, f in chemins}
    L = ["# Comparaison des procédures de bootstrap", "", "Généré par `python3 tools/incertitude_r7.py --compare`. Médiane [IC 95 %] et largeur de l'intervalle.", ""]
    quantites = [("Popularité relative des 17 paires", lambda r: r["bootstrap"]["P_rel_17"]), ("Popularité relative des 33 paires", lambda r: r["bootstrap"]["P_rel_33"]),
                 ("gamma empirique", lambda r: r["bootstrap"]["G_gamma"]), ("Pente de calibration, numéros", lambda r: r["bootstrap"]["A_pente"]),
                 ("Pente de calibration, étoiles", lambda r: r["bootstrap"]["E_pente"]), ("Popularité E5 des numéros de l'univers", lambda r: r["economie"]["gain_partage"][f"{SCENARIOS[1][0]} | E5_extrapolation_log"]["pop_numeros"])]
    for sc, _, _ in SCENARIOS[1:]:
        quantites.append((f"Coût du 33 contre 17, centimes par grille, {sc}, E5", lambda r, sc=sc: r["economie"]["differentiel_33_vs_17"][f"{sc} | E5_extrapolation_log"]["centimes_par_grille_cout_du_33"]))
        quantites.append((f"Gain de partage, centimes par grille, {sc}, E5", lambda r, sc=sc: r["economie"]["gain_partage"][f"{sc} | E5_extrapolation_log"]["centimes_par_grille"]))
    labs = list(R)
    L += ["| Quantité | " + " | ".join(labs) + " | Largeur relative (" + " / ".join(labs[1:]) + " contre " + labs[0] + ") |", "|---|" + "---|" * (len(labs) + 1)]
    for nm, fn in quantites:
        v = {lab: fn(r) for lab, r in R.items()}; w = {lab: v[lab][2] - v[lab][0] for lab in labs}
        L.append(f"| {nm} | " + " | ".join(f"{v[lab][1]:.3f} [{v[lab][0]:.3f} ; {v[lab][2]:.3f}] (largeur {w[lab]:.3f})" for lab in labs) + " | " + " / ".join(f"{w[lab] / w[labs[0]]:.2f}" for lab in labs[1:]) + " |")
    open(sortie, "w", encoding="utf-8").write("\n".join(L) + "\n")

def pctl(v): return [float(np.percentile(v, 2.5)), float(np.median(v)), float(np.percentile(v, 97.5))]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=2000); ap.add_argument("--seed", type=int, default=20261219)
    ap.add_argument("--bloc", type=int, default=26, help="longueur des blocs de tirages consécutifs (0 ou 1 = tirages indépendants)")
    ap.add_argument("--procs", type=int, default=2); ap.add_argument("--verifie", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--joint", action="store_true", help="une seule réalisation de blocs partagée par toutes les fenêtres et par numéros/étoiles")
    ap.add_argument("--compare", action="store_true", help="écrit comparaison_bootstrap.md à partir des JSON existants")
    a = ap.parse_args()
    d = build_data()
    if a.compare:
        comparer([("blocs, indépendants par fenêtre (procédure principale)", "incertitude_bloc26.json"), ("blocs, réalisation conjointe", "incertitude_bloc26_conjoint.json"),
                  ("tirages indépendants", "incertitude_bloc0.json")], os.path.join(OUT_DIR, "comparaison_bootstrap.md"))
        return
    if a.verifie:
        sys.exit(0 if verifie(d) else 1)
    t0 = time.time()
    point = replicate(d, None, 0)
    with Pool(a.procs, initializer=_init, initargs=(a.seed, a.bloc, a.joint)) as pool:
        recs_list = pool.map(_work, range(a.reps), chunksize=10)
    keys = [k for k in recs_list[0] if not k.startswith("P_n")]
    recs = {k: np.array([r[k] for r in recs_list]) for k in keys}
    res = {"params": {"seed": a.seed, "repliques": a.reps, "bloc": a.bloc, "duree_s": round(time.time() - t0),
                      "note": "rééchantillonnage en blocs de tirages consécutifs ; table R7 ré-estimée à chaque réplique et chaque année de test"},
           "point": point, "bootstrap": {k: pctl(v) for k, v in recs.items()},
           "bootstrap_basique": {k: [2 * point[k] - float(np.percentile(v, 97.5)), 2 * point[k] - float(np.percentile(v, 2.5))] for k, v in recs.items() if k in point},
           "p_valeur_differentiel": {"P(pop17 < pop33)": float(np.mean(recs["P_rel_17"] < recs["P_rel_33"]))},
           "dependance_empirique": {"gamma": pctl(recs["G_gamma"]), "beta_paire": pctl(recs["G_beta_b"]), "delta_numeros": pctl(recs["G_delta_a"]),
                                    "P(gamma<0)": float(np.mean(recs["G_gamma"] < 0))},
           "correlation_estimateurs": correlations_estimateurs(recs),
           "ventes_par_reports": ventes_par_reports(d), "economie": economie(recs)}
    res["params"]["conjoint"] = bool(a.joint)
    out = a.out or os.path.join(OUT_DIR, f"incertitude_bloc{a.bloc}{'_conjoint' if a.joint else ''}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1, sort_keys=True, ensure_ascii=False, default=float)
    ecrire_tables(res, out.replace(".json", "_tables.md"))
    print("écrit", out, "en", round(time.time() - t0), "s")

if __name__ == "__main__":
    main()
