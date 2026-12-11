# -*- coding: utf-8 -*-
"""Chantier 5 de l'audit : le repli du moteur (aujourd'hui le proxy UK) doit-il devenir la dernière table R7 gelée ?
Hors pipeline (numpy toléré dans tools/), lecture seule, déterministe (aucun tirage aléatoire).

Données : euromillions_MASTER.csv et euromillions_PRIZES.csv uniquement.

Question mesurée, HORS ÉCHANTILLON : une table R7 gelée à la fin de l'année F-1 (estimée sur les tirages d'avant F)
reste-t-elle utile k années plus tard, et que vaut-elle contre le proxy UK et contre une constante ?
  A. Numéros : R² hors échantillon de log(W3/W2) sur l'année F+k, par âge k de la table.
  B. Étoiles : R² hors échantillon de log(S2/S1), même découpage.
  C. Effet sur le moteur : popularité (moyenne géométrique par numéro) des grilles de l'univers impopulaire choisi avec
     la table gelée, proxy UK ou table fraîche, mesurée avec la table fraîche (estimée sur tout l'avant-année de test).
     La part d'avantage conservée = (1 - gelée) / (1 - fraîche).
Rejeu : python3 tools/validation_repli.py [--out docs/audit-2026-12/validation_repli.json]"""
import argparse, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qsc_euromillions as q
import popularite as P


def load():
    draws = q.load_master(os.path.join(ROOT, "euromillions_MASTER.csv"))
    prizes = P.load_prizes(os.path.join(ROOT, "euromillions_PRIZES.csv"))
    by = {d: (n, s) for d, n, s in draws}
    rows = []
    for d in sorted(prizes):
        if d not in by:
            continue
        W = prizes[d]
        nums, stars = by[d]
        w = lambda f: sum(v for (n, s), v in W.items() if f(n, s))
        rows.append(dict(date=d, year=int(d[:4]), nums=nums, stars=stars,
                         w2=w(lambda n, s: n == 2), w3=w(lambda n, s: n == 3),
                         s1=w(lambda n, s: s == 1), s2=w(lambda n, s: s == 2)))
    return draws, prizes, rows


def sub(prizes, lo=None, hi=None):
    return {d: w for d, w in prizes.items() if (lo is None or d >= lo) and (hi is None or d < hi)}


def design(rows, key, k):
    X = np.zeros((len(rows), k))
    for i, r in enumerate(rows):
        X[i, [v - 1 for v in r[key]]] = 1
    return X


def sse(y, yh):
    return float(np.sum((y - yh) ** 2))


def table_arrays(fit, slope, n):
    return slope * (np.array([fit["rho"][i] for i in range(1, n + 1)]) - 1.0)


def geo_pop(universe, rho):
    """Moyenne sur l'univers de la popularité géométrique par numéro d'une grille (1 = grille moyenne)."""
    lp = np.log(np.array([rho[n] for n in q.ALL_NUMS]))
    idx = np.array(universe) - 1
    return float(np.exp(lp[idx].sum(axis=1) / 5).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "audit-2026-12", "validation_repli.json"))
    a = ap.parse_args()
    draws, prizes, rows = load()
    uk_n = np.array([q.popularity_proxy_uk(n) for n in q.ALL_NUMS]); uk_n /= uk_n.mean()
    uk_s = np.array([q.star_popularity_proxy_uk(s) for s in q.ALL_STARS]); uk_s /= uk_s.mean()

    nums_use = lambda r: r["w2"] >= 10_000 and r["w3"] >= 500 and r["date"] >= P.SINCE_NUMS
    stars_use = lambda r: r["s1"] >= 10_000 and r["s2"] >= 500 and q.star_pool(r["date"]) == 12

    num_acc, star_acc, eng_acc = {}, {}, {}
    for F in range(2014, 2026):                       # table gelée avec les tirages d'avant F
        fit_n = P.fit_numbers(sub(prizes, hi=f"{F}-01-01"), draws)
        fit_s = P.fit_stars(sub(prizes, hi=f"{F}-01-01"), draws, 12, q.star_pool)
        tr_n = [r for r in rows if r["year"] < F and nums_use(r)]
        tr_s = [r for r in rows if r["year"] < F and stars_use(r)]
        if fit_n is None:
            continue
        b_n = table_arrays(fit_n, P.SLOPE_NUMS, 50)
        ytr = np.array([math.log(r["w3"] / r["w2"]) for r in tr_n]); Xtr = design(tr_n, "nums", 50)
        a_n = float((ytr - Xtr @ b_n).mean())
        b_uk = P.SLOPE_NUMS * (uk_n - 1); a_uk = float((ytr - Xtr @ b_uk).mean())
        if fit_s is not None:
            b_s = table_arrays(fit_s, P.SLOPE_STARS, 12)
            ys = np.array([math.log(r["s2"] / r["s1"]) for r in tr_s]); Xs = design(tr_s, "stars", 12)
            a_s = float((ys - Xs @ b_s).mean())
            bs_uk = P.SLOPE_STARS * (uk_s - 1); as_uk = float((ys - Xs @ bs_uk).mean())
        for Y in range(F, 2027):
            k = Y - F
            te = [r for r in rows if r["year"] == Y and nums_use(r)]
            if te:
                y = np.array([math.log(r["w3"] / r["w2"]) for r in te]); X = design(te, "nums", 50)
                d = num_acc.setdefault(k, dict(n=0, sse_tab=0., sse_cst=0., sse_uk=0.))
                d["n"] += len(y); d["sse_tab"] += sse(y, a_n + X @ b_n)
                d["sse_cst"] += sse(y, ytr.mean()); d["sse_uk"] += sse(y, a_uk + X @ b_uk)
            te = [r for r in rows if r["year"] == Y and stars_use(r)]
            if te and fit_s is not None:
                y = np.array([math.log(r["s2"] / r["s1"]) for r in te]); X = design(te, "stars", 12)
                d = star_acc.setdefault(k, dict(n=0, sse_tab=0., sse_cst=0., sse_uk=0.))
                d["n"] += len(y); d["sse_tab"] += sse(y, a_s + X @ b_s)
                d["sse_cst"] += sse(y, ys.mean()); d["sse_uk"] += sse(y, as_uk + X @ bs_uk)
        # C. moteur : univers choisi avec la table gelée (F), à l'âge k, jugé par la table fraîche d'avant Y
        for Y in (F, F + 1, F + 2, F + 3, F + 5):
            if Y > 2026:
                continue
            fresh = P.fit_numbers(sub(prizes, hi=f"{Y}-01-01"), draws)
            k = Y - F
            res = {}
            for nom, rho in (("gelee", fit_n["rho"]), ("uk", dict(zip(q.ALL_NUMS, uk_n))), ("fraiche", fresh["rho"])):
                q.set_popularity({"nums": rho, "stars": {s: 1.0 for s in q.ALL_STARS}})
                res[nom] = q.impopular_universe()[0]
            ref = fresh["rho"]
            e = eng_acc.setdefault(k, dict(n=0, gelee=0., uk=0., fraiche=0.))
            e["n"] += 1
            for nom in ("gelee", "uk", "fraiche"):
                e[nom] += geo_pop(res[nom], ref)
    q.set_popularity(None)

    def r2(d): return {"n_tirages": d["n"], "r2_table_gelee": 1 - d["sse_tab"] / d["sse_cst"],
                       "r2_proxy_uk": 1 - d["sse_uk"] / d["sse_cst"]}
    out = {"numeros_par_age": {str(k): r2(v) for k, v in sorted(num_acc.items())},
           "etoiles_par_age": {str(k): r2(v) for k, v in sorted(star_acc.items())},
           "moteur_par_age": {}}
    for k, e in sorted(eng_acc.items()):
        g, u, f = (e[x] / e["n"] for x in ("gelee", "uk", "fraiche"))
        out["moteur_par_age"][str(k)] = {"tables": e["n"], "popularite_univers_gelee": g, "popularite_univers_proxy_uk": u,
                                         "popularite_univers_fraiche": f,
                                         "avantage_conserve_gelee": (1 - g) / (1 - f), "avantage_conserve_uk": (1 - u) / (1 - f)}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    for sec in ("numeros_par_age", "etoiles_par_age", "moteur_par_age"):
        print(sec)
        for k, v in out[sec].items():
            print(" ", k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items()})


if __name__ == "__main__":
    main()
