# -*- coding: utf-8 -*-
"""Chantier 6 de l'audit : le repli du Loto (proxy UK adapté) doit-il devenir la dernière table gelée ?
Hors pipeline (numpy toléré dans tools/), lecture seule, déterministe. Données : loto/loto_MASTER.csv et
loto/loto_PRIZES.csv uniquement. Même protocole que tools/validation_repli.py (EuroMillions) :
une table estimée sur les tirages d'avant l'année F est gelée, puis évaluée sur l'année F+k.
  A. Numéros : R² hors échantillon de log(W3/W2), par âge k, contre le proxy UK et la moyenne d'entraînement.
  B. Numéro Chance (règle 2017+) : R² hors échantillon de log(avec Chance / sans Chance).
  C. Moteur : popularité (moyenne géométrique par numéro) de l'univers impopulaire construit avec la table gelée,
     le proxy ou la table fraîche, jugée avec la table fraîche ; part d'avantage conservée = (1 - x) / (1 - fraîche).
     Même mesure pour le numéro Chance (popularité moyenne des 3 Chance retenus).
Rejeu : python3 tools/validation_repli_loto.py [--out docs/audit-2026-12/validation_repli_loto.json]"""
import argparse, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "loto"))
import qsc_loto as q
import popularite_loto as P


def sub(prizes, hi):
    return {d: w for d, w in prizes.items() if d < hi}


def sse(y, yh): return float(np.sum((y - yh) ** 2))


def design(rows, k):
    X = np.zeros((len(rows), k))
    for i, r in enumerate(rows): X[i, r] = 1
    return X


def numbers_rows(prizes, by):
    out = []
    for d in sorted(prizes):
        if d not in by: continue
        w3, w2 = P.w3_w2(prizes[d])
        if not w3 or not w2 or w2 < 5_000 or w3 < 300: continue
        out.append((int(d[:4]), [n - 1 for n in by[d][0]], math.log(w3 / w2)))
    return out


def chance_rows(prizes, by):
    out = []
    for d in sorted(prizes):
        if d not in by: continue
        wc, wn = P.with_without_chance(prizes[d])
        if not wc or not wn or wn < 5_000 or wc < 500: continue
        out.append((int(d[:4]), [by[d][1] - 1], math.log(wc / wn)))
    return out


def geo_pop(universe, rho):
    lp = np.log(np.array([rho[n] for n in q.ALL_NUMS]))
    return float(np.exp(lp[np.array(universe) - 1].sum(axis=1) / 5).mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "audit-2026-12", "validation_repli_loto.json"))
    a = ap.parse_args()
    draws = q.load_master(os.path.join(ROOT, "loto", "loto_MASTER.csv"))
    prizes = P.load_prizes(os.path.join(ROOT, "loto", "loto_PRIZES.csv"))
    by = {d: (n, c) for d, n, c in draws}
    RN, RC = numbers_rows(prizes, by), chance_rows(prizes, by)
    uk_n = np.array([q.popularity_proxy_uk(n) for n in q.ALL_NUMS]); uk_n /= uk_n.mean()
    uk_c = np.array([q.chance_popularity_proxy(c) for c in q.ALL_CHANCE]); uk_c /= uk_c.mean()

    acc = {"numeros": {}, "chance": {}}
    eng = {}
    for F in range(2012, 2026):
        fn = P.fit_numbers(sub(prizes, f"{F}-01-01"), draws)
        fc = P.fit_chance(sub(prizes, f"{F}-01-01"), draws)
        if fn is None: continue
        b_n = P.SLOPE_NUMS * (np.array([fn["rho"][n] for n in q.ALL_NUMS]) - 1)
        b_u = P.SLOPE_NUMS * (uk_n - 1)
        tr = [r for r in RN if r[0] < F]; ytr = np.array([r[2] for r in tr]); Xtr = design([r[1] for r in tr], 49)
        a_n, a_u = float((ytr - Xtr @ b_n).mean()), float((ytr - Xtr @ b_u).mean())
        if fc is not None:
            c_n = P.SLOPE_CHANCE * (np.array([fc["rho"][c] for c in q.ALL_CHANCE]) - 1)
            c_u = P.SLOPE_CHANCE * (uk_c - 1)
            trc = [r for r in RC if r[0] < F]; yc = np.array([r[2] for r in trc]); Xc = design([r[1] for r in trc], 10)
            ac_n, ac_u = float((yc - Xc @ c_n).mean()), float((yc - Xc @ c_u).mean())
        for Y in range(F, 2027):
            k = Y - F
            te = [r for r in RN if r[0] == Y]
            if te:
                y = np.array([r[2] for r in te]); X = design([r[1] for r in te], 49)
                d = acc["numeros"].setdefault(k, dict(n=0, tab=0., cst=0., uk=0.))
                d["n"] += len(y); d["tab"] += sse(y, a_n + X @ b_n); d["cst"] += sse(y, ytr.mean()); d["uk"] += sse(y, a_u + X @ b_u)
            te = [r for r in RC if r[0] == Y]
            if te and fc is not None:
                y = np.array([r[2] for r in te]); X = design([r[1] for r in te], 10)
                d = acc["chance"].setdefault(k, dict(n=0, tab=0., cst=0., uk=0.))
                d["n"] += len(y); d["tab"] += sse(y, ac_n + X @ c_n); d["cst"] += sse(y, yc.mean()); d["uk"] += sse(y, ac_u + X @ c_u)
        for Y in (F, F + 1, F + 3, F + 5):
            if Y > 2026: continue
            if F % 2: continue                              # une table gelée sur deux : l'univers coûte 1,5 s
            fresh_n = P.fit_numbers(sub(prizes, f"{Y}-01-01"), draws)
            fresh_c = P.fit_chance(sub(prizes, f"{Y}-01-01"), draws)
            res = {}
            for nom, rn in (("gelee", fn["rho"]), ("uk", dict(zip(q.ALL_NUMS, uk_n))), ("fraiche", fresh_n["rho"])):
                q.set_popularity({"nums": rn, "chance": {c: 1.0 for c in q.ALL_CHANCE}})
                res[nom] = q.impopular_universe()[0]
            e = eng.setdefault(Y - F, dict(n=0, gelee=0., uk=0., fraiche=0.))
            e["n"] += 1
            for nom in res: e[nom] += geo_pop(res[nom], fresh_n["rho"])
            if fc is not None and fresh_c is not None:
                ech = eng.setdefault("chance", {}).setdefault(Y - F, dict(n=0, gelee=0., uk=0., fraiche=0.))
                ech["n"] += 1
                for nom, rc in (("gelee", fc["rho"]), ("uk", dict(zip(q.ALL_CHANCE, uk_c))), ("fraiche", fresh_c["rho"])):
                    top3 = sorted(q.ALL_CHANCE, key=lambda c: rc[c])[:3]
                    ech[nom] += float(np.mean([fresh_c["rho"][c] for c in top3]))
    q.set_popularity(None)

    def r2(d): return {"n_tirages": d["n"], "r2_table_gelee": 1 - d["tab"] / d["cst"], "r2_proxy": 1 - d["uk"] / d["cst"]}
    def en(d):
        o = {}
        for k, e in sorted(d.items()):
            g, u, f = (e[x] / e["n"] for x in ("gelee", "uk", "fraiche"))
            o[str(k)] = {"tables": e["n"], "popularite_gelee": g, "popularite_proxy": u, "popularite_fraiche": f,
                         "avantage_conserve_gelee": (1 - g) / (1 - f), "avantage_conserve_proxy": (1 - u) / (1 - f)}
        return o
    out = {"numeros_par_age": {str(k): r2(v) for k, v in sorted(acc["numeros"].items())},
           "chance_par_age": {str(k): r2(v) for k, v in sorted(acc["chance"].items())},
           "moteur_numeros_par_age": en({k: v for k, v in eng.items() if k != "chance"}),
           "moteur_chance_par_age": en(eng.get("chance", {}))}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True); fh.write("\n")
    for sec, v in out.items():
        print(sec)
        for k, x in v.items(): print(" ", k, {y: (round(z, 3) if isinstance(z, float) else z) for y, z in x.items()})


if __name__ == "__main__":
    main()
