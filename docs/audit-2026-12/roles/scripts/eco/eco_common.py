# -*- coding: utf-8 -*-
"""Outils communs de l'audit comportemental (numpy). Lecture seule du dépôt. Lancer avec python3 -B."""
import sys, os, math, itertools, json, datetime
import numpy as np
ROOT = "/tmp/claude-0/s/051607016442/scratchpad/audit_wt"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "loto"))
sys.dont_write_bytecode = True
import validation_r7 as V
q, P = V.q, V.P
SL = P.SLOPE_NUMS
E2 = math.comb(5, 2) * math.comb(45, 3) / math.comb(50, 5)

def ridge(A, y, lam=1e-6):
    Pn = np.eye(A.shape[1]) * lam; Pn[0, 0] = 0
    return np.linalg.solve(A.T @ A + Pn, A.T @ y)

def design(X, F=None):
    cols = [np.ones((len(X), 1)), X]
    if F is not None and F.size: cols.append(F)
    return np.hstack(cols)

def center_rho(beta_nums, slope):
    b = beta_nums - beta_nums.mean()
    return 1.0 + b / slope

def boot_idx(rng, n, reps):
    return [rng.integers(0, n, n) for _ in range(reps)]

def ci(a, lo=2.5, hi=97.5): return [float(np.percentile(a, lo)), float(np.percentile(a, hi))]

def em_data():
    draws, prizes, rows = V.load()
    idx = {d: i for i, (d, n, s) in enumerate(draws)}
    use = [r for r in rows if V.usable(r)]
    for r in use: r["i"] = idx[r["date"]]
    return draws, prizes, rows, use

def loto_data():
    import popularite_loto as L
    prizes = L.load_prizes(os.path.join(ROOT, "loto", "loto_PRIZES.csv"))
    import csv
    rows = []
    with open(os.path.join(ROOT, "loto", "loto_MASTER.csv")) as f:
        r = csv.reader(f, delimiter=";"); next(r)
        for row in r:
            d = row[0]; nums = tuple(sorted(int(x) for x in row[1:6])); ch = int(row[6])
            if d not in prizes: continue
            w3, w2 = L.w3_w2(prizes[d])
            if not w3 or not w2 or w2 < 5000 or w3 < 300: continue
            rows.append(dict(date=d, year=int(d[:4]), nums=nums, chance=ch, era=prizes[d]["era"], y=math.log(w3 / w2),
                             jack=prizes[d]["rapport1"], w2=w2, w3=w3))
    rows.sort(key=lambda r: r["date"])
    return rows

def Xmat(nums_list, nmax):
    X = np.zeros((len(nums_list), nmax))
    for i, ns in enumerate(nums_list): X[i, [n - 1 for n in ns]] = 1
    return X
