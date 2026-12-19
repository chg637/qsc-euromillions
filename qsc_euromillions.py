# -*- coding: utf-8 -*-
"""
QSC v4.0 — Module EuroMillions
Chantier du 05/11/2026, suite à l'audit indépendant du 04/11/2026. Changements vs v3.9 :
  A1  plus de « porteur ». L'audit montre que les six selectors sont indiscernables du hasard
      (p global 0,67 sur 1 844 points), que le classement n'a aucune stabilité temporelle
      (Spearman 0,37 entre moitiés) et que la rotation ne change rien (±1 écart-type de zéro).
      La grille est désormais tirée UNIFORMÉMENT, par seed déterministe, dans l'univers des 10 %
      de grilles les moins jouées (table R7), étoiles dans le quart le moins joué (moitié depuis l'audit de 12/2026, voir qsc_games). Le backtest
      reste calculé et publié comme DIAGNOSTIC, il ne pilote plus rien.
  A2  nombre de grilles = 1 par défaut, 2 à partir de 100 M€, 3 à 150 M€, 4 à 200 M€, borné par
      un budget annuel (BUDGET_EUR). Décision de Charles du 05/11/2026.
  A3  jackpot : montant officiel du prochain tirage lu sur fdj.fr par run_qsc.py, repli sur
      l'estimation API (jackpot précédent non gagné) si la page est inaccessible.
  A4  registre en euros : rang atteint, gain réel du rang, gagnants observés vs attendus
      (mesure du partage), jackpot du jour (EV théorique). Les 20 grilles d'août 2026 du
      registre tenu hors dépôt sont réinjectées.
  A5  percentile Monte-Carlo retiré des cartes (mesure in-sample, flatteuse par construction).
  Supprimés : best_grid, best_stars, stars_for, rank_selectors, consensus_grid (code mort).

Hérité de v3.9 : popularité estimée sur les gagnants par rang (R7), univers étoiles par quantile
(R8), anti-partage en percentile (R9) ; de v3.8 : univers impopulaire (D1), pas de contrainte
dure (D2), étoiles par ère de pool (D3), co-gagnants normalisés (D4) ; de v3.7 : null exacte +
max-statistic, walk-forward step 1, catalogue à 6 selectors (diagnostic).

DISCLAIMER (jamais omis dans les livrables construits sur ce module):
Claude ne prédit pas les tirages. Le hasard est sans mémoire. Aucune analyse
ne garantit un gain. EV nette structurellement négative (de -1,9 EUR par grille à 17 M EUR
de jackpot à -0,5 EUR au plafond de 250 M EUR). Les écarts backtestés sont du bruit
statistique mesuré comme tel — méthodologie documentée, pas un oracle.
"""
import csv, os, math, random, itertools, bisect, hashlib
from collections import Counter, defaultdict
from datetime import date, timedelta
import qsc_core as _core
from qsc_core import (dataset_fingerprint, overlap, popularity_proxy_uk, _normalize, bootstrap_ci,
                      p_value_from_null, verdict, seed_from_draw_date)
import qsc_games
from qsc_games import EUROMILLIONS as _G

VERSION = "4.7"   # 15/12/2026 : retour à 1 grille minimum à chaque tirage (seuil de 100 M€ de la v4.6 retiré) ; tirage des grilles inchangé
PRIX_GRILLE = _G.prix_grille
BUDGET_EUR = qsc_games.BUDGET_ANNUEL_EUR     # plafond annuel de mise (650 €, décision du 19/12/2026)
PALIERS_MEUR = qsc_games.PALIERS_MEUR        # +1 grille à chaque palier franchi
JACKPOT_MIN_MEUR = _G.jackpot_min_meur       # None depuis la v4.7 : pas de seuil (la v4.6 en avait un à 100 M€)
ALL_NUMS = list(range(1, _G.n_pool + 1))
ALL_STARS = list(range(1, _G.bonus_pool + 1))
BASELINE = _G.k_pick * _G.k_pick / _G.n_pool   # E[matches numéros] hypergéométrique = 0.5
STAR_BASELINE = 2 * 2 / 12       # E[matches étoiles] = 0.333...

# ---------------------------------------------------------------- DONNEES

ERREURS_LECTURE = []     # audit 12/2026 : lignes ignorées au dernier load_master, lu par run_qsc

def load_master(path):
    """Charge le CSV maître (date;n1..n5;e1;e2). Retourne [(date_iso,(5 nums),(2 stars))].
       Lecture tolérante : une ligne illisible est ignorée et signalée dans ERREURS_LECTURE."""
    draws = []
    del ERREURS_LECTURE[:]
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.reader(f, delimiter=";")
        next(r)
        for i, row in enumerate(r, start=2):
            if not row or not row[0].strip():
                continue
            try:
                if len(row) < 8: raise ValueError("colonnes manquantes")
                date.fromisoformat(row[0])
                nums = tuple(sorted(int(x) for x in row[1:6]))
                stars = tuple(sorted(int(x) for x in row[6:8]))
            except (ValueError, TypeError) as e:
                ERREURS_LECTURE.append(f"{os.path.basename(path)} ligne {i} ignorée ({e})")
                continue
            draws.append((row[0], nums, stars))
    draws.sort(key=lambda x: x[0])
    return draws

def save_master(path, draws):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(["date", "n1", "n2", "n3", "n4", "n5", "e1", "e2"])
        for d, nums, stars in sorted(draws):
            w.writerow([d, *nums, *stars])

def integrity_check(draws):
    """5 contrôles. Retourne (ok, alertes)."""
    alerts = []
    dates = [d[0] for d in draws]
    if len(set(dates)) != len(dates):
        alerts.append("dates dupliquées détectées")
    for _, nums, stars in draws:
        if len(set(nums)) != 5 or not all(1 <= n <= 50 for n in nums):
            alerts.append(f"numéros invalides: {nums}"); break
    for _, nums, stars in draws:
        if len(set(stars)) != 2 or not all(1 <= s <= 12 for s in stars):
            alerts.append(f"étoiles invalides: {stars}"); break
    prev = None
    for ds in dates:
        cur = date.fromisoformat(ds)
        if prev is not None:
            limit = 9 if cur.year < 2012 else 5
            if (cur - prev).days > limit:
                alerts.append(f"trou de {(cur-prev).days} j avant {ds}")
        prev = cur
    if len(draws) < 1900:
        alerts.append(f"profondeur faible: {len(draws)} tirages")
    return (len(alerts) == 0, alerts)

# ---------------------------------------------------------------- CATALOGUE TYPÉ — NUMÉROS

def m_freq_globale(draws):
    return _core.m_freq_globale(draws, ALL_NUMS)

def m_lag(draws):
    return _core.m_lag(draws, ALL_NUMS)

def m_fenetres(draws, windows=(10, 20, 30)):
    return _core.m_fenetres(draws, ALL_NUMS, windows)

def m_momentum(draws, recent=10, prior=10):
    return _core.m_momentum(draws, ALL_NUMS, recent, prior)

def m_cooccurrence(draws):
    return _core.m_cooccurrence(draws, ALL_NUMS)

def m_markov(draws):
    return _core.m_markov(draws, ALL_NUMS)

CATALOG = {
    "Fréquence globale":        {"type": "selector",   "fn": m_freq_globale},
    "Lag / retard normalisé":   {"type": "selector",   "fn": m_lag},
    "Fenêtres glissantes":      {"type": "selector",   "fn": m_fenetres},
    "Momentum":                 {"type": "selector",   "fn": m_momentum},
    "Co-occurrence / graphe":   {"type": "selector",   "fn": m_cooccurrence},
    "Chaînes de Markov":        {"type": "selector",   "fn": m_markov},
    "Entropie / chi2":          {"type": "diagnostic", "fn": None},
    "Anti-partage":             {"type": "filter",     "fn": None},
}
SELECTORS = [k for k, v in CATALOG.items() if v["type"] == "selector"]

def top5(scores):
    return _core.top5(scores, ALL_NUMS)

# ---------------------------------------------------------------- CATALOGUE — ÉTOILES (C5)
# Le pool d'étoiles a changé : 9 (2004→06/05/2011), 11 (10/05/2011→23/09/2016), 12 depuis
# le 27/09/2016. Baseline, candidats et null sont indexés sur le pool en vigueur à chaque
# tirage — sinon tout modèle "fréquence" hérite d'un faux edge (étoiles 10-12 inexistantes).

def star_pool(date_iso):
    if date_iso < "2011-05-10": return 9
    if date_iso < "2016-09-27": return 11
    return 12

def star_baseline(pool):
    return 2 * 2 / pool

def _stars_of(pool):
    return list(range(1, pool + 1))

def _era(draws, pool):
    """D3 — tirages de l'ère du pool demandé uniquement. Une étoile n'a pas été 'rare'
       avant d'exister : compter hors ère revient à pénaliser 10-12 (ou 10-11) à tort."""
    return [d for d in draws if star_pool(d[0]) == pool]

def s_freq(draws, pool=12):
    c = Counter()
    for _, _, st in _era(draws, pool): c.update(st)
    return {s: c.get(s, 0) for s in _stars_of(pool)}

def s_lag(draws, pool=12):
    stars = _stars_of(pool)
    era = _era(draws, pool)
    gap = {s: len(era) for s in stars}
    for i, (_, _, st) in enumerate(reversed(era)):
        for s in st:
            if s in gap and gap[s] == len(era): gap[s] = i
    return {s: float(gap[s]) for s in stars}

def s_fenetres(draws, pool=12, windows=(10, 20, 30)):
    stars = _stars_of(pool)
    era = _era(draws, pool)
    sc = {s: 0.0 for s in stars}
    for w in windows:
        c = Counter()
        for _, _, st in era[-w:]: c.update(st)
        tot = sum(c.values()) or 1
        for s in stars: sc[s] += c.get(s, 0) / tot / len(windows)
    return sc

STAR_CATALOG = {
    "Étoiles — fréquence":  s_freq,
    "Étoiles — lag":        s_lag,
    "Étoiles — fenêtres":   s_fenetres,
}

def top2_stars(scores):
    return tuple(sorted(sorted(scores, key=lambda s: -scores[s])[:2]))

# ---------------------------------------------------------------- POPULARITÉ (R7)
# Table de popularité relative (1,0 = numéro moyen). Par défaut : proxy UK Lotto
# (Baker & McHale 2009 ; McHale 2012), normalisé. En production, run_qsc.py appelle
# set_popularity() avec la table estimée par popularite.py sur les gagnants par rang.
# D2 : pas de contrainte dure (somme, parité, bas/haut) — elles poussaient vers les grilles
# « équilibrées », celles que les joueurs choisissent.

def star_popularity_proxy_uk(s):
    base = 1.25 if s <= 7 else 0.85
    if s == 7: base *= 1.15
    return base

POP = {"source": "proxy UK Lotto (repli)", "nums": None, "stars": None, "meta": {}}
_UNIVERSE_CACHE = {}
_POP_RANK_CACHE = {}

def set_popularity(table=None):
    """Installe une table {"source","nums":{n:ρ},"stars":{s:ρ},"meta"} (moyenne ramenée à 1
       sur chaque pool) ; None = retour au proxy UK. Invalide les caches dépendants."""
    global POP
    if table is None:
        POP = {"source": "proxy UK Lotto (repli)",
               "nums": _normalize({n: popularity_proxy_uk(n) for n in ALL_NUMS}, ALL_NUMS),
               "stars": _normalize({s: star_popularity_proxy_uk(s) for s in ALL_STARS}, ALL_STARS),
               "meta": {}}
    else:
        nums = {int(k): float(v) for k, v in table["nums"].items()}
        stars = {int(k): float(v) for k, v in table["stars"].items()}
        if set(nums) != set(ALL_NUMS) or set(stars) != set(ALL_STARS):
            raise ValueError("table de popularité incomplète")
        POP = {"source": table.get("source", "table fournie"),
               "nums": _normalize(nums, ALL_NUMS), "stars": _normalize(stars, ALL_STARS),
               "meta": table.get("meta", {})}
    _UNIVERSE_CACHE.clear(); _POP_RANK_CACHE.clear()

set_popularity(None)

def popularity(n):
    """Popularité relative du numéro (moyenne 1 sur 1-50) selon la table en vigueur."""
    return POP["nums"][n]

def star_popularity(s):
    return POP["stars"][s]

# Compat v3.8 : les tables sont normalisées, la moyenne vaut 1 par construction.
POP_MEAN = 1.0
STAR_POP_MEAN = 1.0

def grid_popularity(nums, stars=None):
    """Moyenne géométrique des popularités relatives (1,0 = grille moyenne)."""
    p = 1.0
    for n in nums: p *= popularity(n)
    k = 5
    if stars:
        for s in stars: p *= star_popularity(s)
        k += 2
    return p ** (1.0 / k)

def shape_penalty(nums):
    """Pénalités de forme (motifs que les joueurs sur-jouent et qu'un modèle par numéro
       ne voit pas : dates, multiples de 5, suites, progressions, même unité)."""
    s = sorted(nums); pen = 0
    if all(n <= 31 for n in s): pen += 15
    if sum(1 for n in s if n % 5 == 0) >= 3: pen += 10
    runs = max(len(list(g)) for _, g in itertools.groupby(enumerate(s), lambda t: t[1]-t[0]))
    if runs >= 3: pen += 15
    diffs = {s[i+1]-s[i] for i in range(4)}
    if len(diffs) == 1: pen += 15
    if len({n % 10 for n in s}) == 1: pen += 10
    return pen

def _sorted_log_pops():
    """Log-popularités des C(50,5) grilles, triées (cache, ~1 s)."""
    if "logs" not in _POP_RANK_CACHE:
        lp = {n: math.log(popularity(n)) for n in ALL_NUMS}
        logs = sorted(lp[a]+lp[b]+lp[c]+lp[d]+lp[e] for a, b, c, d, e in itertools.combinations(ALL_NUMS, 5))
        _POP_RANK_CACHE["logs"] = logs
    return _POP_RANK_CACHE["logs"]

def anti_share_score(nums, stars=None):
    """R9 — percentile d'impopularité : part des C(50,5) grilles PLUS populaires que celle-ci
       (100 = la moins populaire de toutes), moins les pénalités de forme. Les étoiles ne sont
       pas incluses dans le percentile (univers séparé) ; argument conservé pour compat."""
    logs = _sorted_log_pops()
    l = sum(math.log(popularity(n)) for n in nums)
    pct = 100.0 * (1.0 - bisect.bisect_right(logs, l + 1e-12) / len(logs))
    return max(0.0, min(100.0, pct - shape_penalty(nums)))

def relative_popularity(nums, stars=None):
    """Produit des popularités relatives (moyenne 1) : facteur multiplicatif sur le nombre
       de joueurs attendus sur cette grille par rapport à un joueur uniforme."""
    p = 1.0
    for n in nums: p *= popularity(n)
    if stars:
        for s in stars: p *= star_popularity(s)
    return p

# v4.5 (audit du 05/12/2026) : le produit des popularités surestime l'effet dans le bas de l'échelle.
# Mesurée sur les grilles portant exactement les 5 numéros tirés (2014-2026, scores hors échantillon),
# la popularité des 10 % de combinaisons les moins jouées vaut 0,785 [IC95 0,734 ; 0,830], contre 0,70
# prédit, et reste entre 0,78 et 0,80 du quantile 2 % au quantile 30 % : les grilles tirées au hasard
# par la machine diluent les préférences humaines. Le produit est donc borné par ce plancher pour
# l'AFFICHAGE (joueurs attendus, co-gagnants, EV). L'univers et le tirage des grilles n'en dépendent pas.
PLANCHER_POP_NUMS = 0.785

def popularite_mesuree(nums, stars=None, paires_directes=None):
    """Joueurs attendus sur la grille, par rapport à une grille uniforme, tels que les données les
       mesurent : produit des popularités des numéros borné par le plancher, multiplié par la popularité
       de la paire d'étoiles mesurée directement (repli : produit des deux étoiles)."""
    pn = 1.0
    for n in nums: pn *= popularity(n)
    pn = max(pn, PLANCHER_POP_NUMS)
    if not stars:
        return pn
    key = tuple(sorted(stars))
    if paires_directes and key in paires_directes:
        return pn * paires_directes[key]
    return pn * star_popularity(key[0]) * star_popularity(key[1])

def expected_cowinners(nums, stars=None, n_tickets=25_000_000):
    """Co-gagnants attendus au rang 1 si la grille gagne (descriptif, table en vigueur).
       Normalisé et étoiles incluses quand elles sont fournies."""
    q_uniform = 1.0 / 139_838_160
    return n_tickets * q_uniform * relative_popularity(nums, stars)

# ---------------------------------------------------------------- UNIVERS IMPOPULAIRE (D1, R8)
# L'univers de sélection est le décile le moins populaire des C(50,5) = 2 118 760 grilles,
# hors motifs pénalisés. Calculé une fois par table de popularité (~1 s), indépendant des tirages.

IMPOP_QUANTILE = _G.impop_quantile
STAR_QUANTILE = _G.bonus_quantile        # R8 : moitié la moins populaire des paires d'étoiles (quart jusqu'à v4.6, voir qsc_games)

def impopular_universe(quantile=IMPOP_QUANTILE):
    """Retourne (grilles, seuil_gp, n_total). Les grilles sont triées, popularité croissante."""
    if quantile in _UNIVERSE_CACHE:
        return _UNIVERSE_CACHE[quantile]
    lp = {n: math.log(popularity(n)) for n in ALL_NUMS}
    combos = list(itertools.combinations(ALL_NUMS, 5))
    logs = [lp[a]+lp[b]+lp[c]+lp[d]+lp[e] for a, b, c, d, e in combos]
    thr = sorted(logs)[int(quantile * len(logs))]
    keep = [(l, g) for l, g in zip(logs, combos) if l <= thr and shape_penalty(g) == 0]
    keep.sort()
    grids = [g for _, g in keep]
    res = (grids, math.exp(thr / 5), len(combos))
    _UNIVERSE_CACHE[quantile] = res
    return res

def star_universe(pool=12, quantile=STAR_QUANTILE):
    """R8 — paires d'étoiles de la fraction STAR_QUANTILE la moins populaire (table en vigueur), triées popularité
       croissante. Au moins 3 paires pour que deux grilles d'un run n'aient jamais la même."""
    pairs = sorted(itertools.combinations(_stars_of(pool), 2),
                   key=lambda p: star_popularity(p[0]) * star_popularity(p[1]) if pool == 12
                   else star_popularity_proxy_uk(p[0]) * star_popularity_proxy_uk(p[1]))
    k = max(3, math.ceil(quantile * len(pairs)))
    return pairs[:k]

# ---------------------------------------------------------------- BACKTEST (C1, C2)

def walk_forward(model_fn, draws, burn_in=150, step=1):
    """Numéros : matches du top-5 prédit contre le tirage t, t = burn_in, burn_in+step, ..."""
    pts = []
    t = burn_in
    while t < len(draws):
        pred = set(top5(model_fn(draws[:t])))
        pts.append(len(pred & set(draws[t][1])))
        t += step
    return pts

def walk_forward_stars(model_fn, draws, burn_in=150, step=1):
    """Étoiles : le modèle ne voit que le pool en vigueur au tirage t.
       Retourne (matches, excès vs baseline du pool, pool) par point."""
    pts, excess, pools = [], [], []
    t = burn_in
    while t < len(draws):
        pool = star_pool(draws[t][0])
        pred = set(top2_stars(model_fn(draws[:t], pool)))
        m = len(pred & set(draws[t][2]))
        pts.append(m); excess.append(m - star_baseline(pool)); pools.append(pool)
        t += step
    return pts, excess, pools

def hypergeom_pmf(N=50, K=5, k_draw=5):
    """P(X=k) pour X = |grille aléatoire ∩ tirage|."""
    tot = math.comb(N, k_draw)
    return [math.comb(K, k) * math.comb(N-K, k_draw-k) / tot for k in range(k_draw+1)]

def null_distribution(groups, n_models, n_sim=5000, seed=0):
    """C1 — Distribution sous H0 (grilles indépendantes des tirages) de l'edge moyen :
       (a) d'un modèle seul ; (b) du MAX parmi n_models modèles indépendants
       (max-statistic = correction des tests multiples).
       groups = [(n_points, N, K, k_draw), ...] : chaque groupe de points a sa loi
       hypergéométrique (numéros : un seul groupe ; étoiles : un groupe par pool).
       Exact sous H0 : chaque point est hypergéométrique quel que soit le modèle."""
    rng = random.Random(seed)
    specs = []
    n_total = 0
    for n_pts, N, K, k in groups:
        pmf = hypergeom_pmf(N, K, k)
        base = sum(j * p for j, p in enumerate(pmf))
        specs.append((n_pts, list(range(len(pmf))), pmf, base)); n_total += n_pts
    single, maxes = [], []
    for _ in range(n_sim):
        best = -9
        for m in range(n_models):
            tot = 0.0
            for n_pts, ks, pmf, base in specs:
                tot += sum(rng.choices(ks, weights=pmf, k=n_pts)) - base * n_pts
            e = tot / n_total
            if m == 0: single.append(e)
            best = max(best, e)
        maxes.append(best)
    single.sort(); maxes.sort()
    return {"single": single, "max": maxes}

def backtest_all(draws, burn_in=150, step=1, seed=0, n_sim=5000):
    """Backtest des 6 selectors numéros + null exact + max-statistic."""
    out = {}
    for name in SELECTORS:
        pts = walk_forward(CATALOG[name]["fn"], draws, burn_in, step)
        avg = sum(pts)/len(pts)
        lo, hi = bootstrap_ci(pts, seed=seed)
        out[name] = {"points": pts, "n": len(pts), "avg": avg, "edge": avg - BASELINE,
                     "ci": (lo - BASELINE, hi - BASELINE)}
    n_pts = out[SELECTORS[0]]["n"]
    null = null_distribution([(n_pts, 50, 5, 5)], len(SELECTORS), n_sim=n_sim, seed=seed)
    for name, r in out.items():
        r["p_raw"] = p_value_from_null(r["edge"], null["single"])
        r["p_adj"] = p_value_from_null(r["edge"], null["max"])   # corrigé multiple testing
        r["significant"] = r["p_adj"] < 0.05
    best = max(out.values(), key=lambda r: r["edge"])["edge"]
    meta = {"burn_in": burn_in, "step": step, "n_points": n_pts, "n_models": len(SELECTORS),
            "n_sim": n_sim, "best_edge": best,
            "p_global": p_value_from_null(best, null["max"]),
            "null_max_q95": null["max"][int(0.95*len(null["max"]))]}
    return out, meta

def backtest_stars(draws, burn_in=150, step=1, seed=0, n_sim=5000):
    """C5 — même protocole pour les étoiles, baseline et null indexés sur le pool (9/11/12)."""
    out = {}
    pools = None
    for name, fn in STAR_CATALOG.items():
        pts, excess, pools = walk_forward_stars(fn, draws, burn_in, step)
        edge = sum(excess)/len(excess)
        lo, hi = bootstrap_ci(excess, seed=seed)
        out[name] = {"points": pts, "n": len(pts), "avg": sum(pts)/len(pts), "edge": edge,
                     "ci": (lo, hi)}
    n_pts = len(pools)
    groups = [(pools.count(p), p, 2, 2) for p in sorted(set(pools))]
    null = null_distribution(groups, len(STAR_CATALOG), n_sim=n_sim, seed=seed)
    for name, r in out.items():
        r["p_raw"] = p_value_from_null(r["edge"], null["single"])
        r["p_adj"] = p_value_from_null(r["edge"], null["max"])
        r["significant"] = r["p_adj"] < 0.05
    best = max(out.values(), key=lambda r: r["edge"])["edge"]
    meta = {"n_points": n_pts, "n_models": len(STAR_CATALOG), "best_edge": best,
            "p_global": p_value_from_null(best, null["max"])}
    return out, meta

# ---------------------------------------------------------------- MONTE CARLO

P_GE1_MATCH = 1 - (math.comb(45,5)/math.comb(50,5))  # 0.4234, identique pour toute grille

def monte_carlo(draws, n=50_000, seed=0):
    rng = random.Random(seed)
    res = []
    for _ in range(n):
        g = set(rng.sample(ALL_NUMS, 5))
        tot = sum(len(g & set(nums)) for _, nums, _ in draws)
        res.append(tot/len(draws))
    res.sort()
    return res

def mc_percentile(grid, draws, mc_sorted):
    avg = sum(len(set(grid) & set(n)) for _, n, _ in draws)/len(draws)
    return avg, 100.0*bisect.bisect_left(mc_sorted, avg)/len(mc_sorted)

def mc_histogram(mc_sorted, bins=30):
    lo, hi = mc_sorted[0], mc_sorted[-1]
    w = (hi - lo) / bins or 1
    counts = [0]*bins
    for v in mc_sorted:
        i = min(bins-1, int((v - lo) / w)); counts[i] += 1
    return {"lo": lo, "hi": hi, "width": w, "counts": counts}

# ---------------------------------------------------------------- GÉNÉRATION (A1, A2)

def draw_grids(seed, n, universe=None, star_univ=None, max_ov=2):
    """A1 — n grilles tirées uniformément (random.Random(seed)) dans l'univers impopulaire,
       recouvrement ≤ max_ov numéros entre grilles, paire d'étoiles tirée dans l'univers
       étoiles sans répétition. Déterministe : même seed + même table → mêmes grilles."""
    grids_u = universe if universe is not None else impopular_universe()[0]
    stars_u = list(star_univ if star_univ is not None else star_universe(12))
    rng = random.Random(seed)
    out, used_stars = [], set()
    tries = 0
    while len(out) < n:
        g = grids_u[rng.randrange(len(grids_u))]
        tries += 1
        if any(overlap(g, h) > max_ov for h, _ in out) and tries < 10_000:
            continue
        pool = [p for p in stars_u if p not in used_stars] or stars_u
        st = pool[rng.randrange(len(pool))]
        used_stars.add(st)
        out.append((tuple(sorted(g)), tuple(sorted(st))))
    return out

def n_grids_regle(jackpot_meur):
    """1 grille, +1 par palier franchi (PALIERS_MEUR), soit 2 à 100 M€, 3 à 150 M€, 4 à 200 M€.
       Si JACKPOT_MIN_MEUR est défini (v4.6), aucune grille sous ce seuil ; None depuis la v4.7."""
    if JACKPOT_MIN_MEUR is not None and jackpot_meur < JACKPOT_MIN_MEUR:
        return 0
    return _core.n_grids_regle(jackpot_meur, PALIERS_MEUR)

def n_grids(jackpot_meur, plancher=0, depense_annee=0.0, budget=None, prix=None):
    """Nombre de grilles du run : max(règle jackpot, plancher), borné par le budget restant
       de l'année (0 si le budget est atteint ou si le jackpot est sous le seuil : le livrable est
       publié sans grille). Le plancher (input n_grilles) reste la voie d'une demande explicite."""
    budget = BUDGET_EUR if budget is None else budget
    prix = PRIX_GRILLE if prix is None else prix
    regle = max(n_grids_regle(jackpot_meur), int(plancher or 0))
    reste = max(0, int((budget - depense_annee + 1e-9) // prix))   # audit 12/2026 : tolérance flottante (comme le Loto)
    return min(regle, reste)

# ---------------------------------------------------------------- DIAGNOSTIC

def chi2_uniformity(draws):
    c = Counter()
    for _, n, _ in draws: c.update(n)
    exp = len(draws)*5/50
    chi2 = sum((c.get(x, 0)-exp)**2/exp for x in ALL_NUMS)
    # v4.5 : 5 numéros tirés SANS remise parmi 50 → sous H0 la statistique brute a pour moyenne 45,
    # pas 49. Le facteur (N-1)/(N-k) = 49/45 la ramène à un χ² à 49 ddl (p 0,15 au lieu de 0,28 sur
    # 2 001 tirages, vérifié par 20 000 simulations).
    chi2 *= (_G.n_pool - 1) / (_G.n_pool - _G.k_pick)
    dof = 49
    z = ((chi2/dof)**(1/3) - (1-2/(9*dof))) / math.sqrt(2/(9*dof))
    p = 1 - 0.5*(1+math.erf(z/math.sqrt(2)))
    return chi2, max(0.0, min(1.0, p))

# ---------------------------------------------------------------- CALENDRIER / SEED

def next_draw_date(today):
    """Prochain tirage (mardi=1, vendredi=4), aujourd'hui inclus."""
    d = today
    while d.weekday() not in _G.draw_weekdays:
        d += timedelta(days=1)
    return d

# ---------------------------------------------------------------- CHECKLIST

FORBIDDEN = ["prometteur", "tendance favorable", "momentum favorable", "numéro gagnant",
             "va sortir", "bonne chance",
             "numéro chaud", "numéros chauds", "numéro froid", "numéros froids", "numéro en retard", "numéros en retard"]
DISCLAIMER = ("Claude ne prédit pas les tirages. Le hasard est sans mémoire. "
              "Aucune analyse ne garantit un gain. EV nette structurellement négative "
              "(de −1,9 € par grille à 17 M€ de jackpot à −0,5 € au plafond de 250 M€). "
              "Les écarts backtestés sont du bruit statistique, mesuré comme tel — "
              "méthodologie documentée, pas un oracle.")
EQUIVALENCE = ("Toutes les grilles ci-dessus ont exactement la même probabilité de gain : "
               "1/139 838 160 au rang 1. Le pipeline choisit comment jouer (parmi les grilles les moins jouées), jamais mieux jouer.")

def checklist(html_text, chat_text, fingerprint, seed):
    fails = []
    if html_text.count("Claude ne prédit pas les tirages") < 1: fails.append("disclaimer HTML absent")
    if chat_text.count("Claude ne prédit pas les tirages") < 2: fails.append("disclaimer chat <2 occurrences")
    low = (html_text + chat_text).lower()
    for w in FORBIDDEN:
        if w in low: fails.append(f"lexique interdit: {w}")
    if EQUIVALENCE[:40] not in html_text: fails.append("phrase d'équivalence absente")
    if str(fingerprint["n"]) not in html_text: fails.append("empreinte dataset absente")
    if str(seed) not in html_text: fails.append("seed absente")
    return (len(fails) == 0, fails)
