# -*- coding: utf-8 -*-
"""Chantier 3 de l'audit : Monte-Carlo du partage du jackpot. Hors pipeline, lecture seule, stdlib.

Rejoue draw_grids sur N tirages simulés (graine = SEED + i), avec la table de popularité du dépôt
(output/popularite.json), et compare à un tirage purement aléatoire dans C(50,5) x 66 paires.

Ce qui est SIMULÉ : les grilles produites (fréquences, recouvrements, doublons) : exact, ne dépend
d'aucun modèle de joueurs. Ce qui est SUPPOSÉ : le partage espéré, car il s'appuie sur la table R7
(popularité par numéro/étoile) ; il est calculé avec le plancher d'affichage PLANCHER_POP_NUMS.

Partage espéré si la grille gagne : les autres gagnants suivent une loi de Poisson de moyenne
lambda = ventes x p(grille) x popularité relative ; la part reçue vaut E[1/(1+K)] = (1-e^-lambda)/lambda.

Rejeu : python3 tools/simulation_partage.py [--n 5000] [--seed 20261211] [--ventes 25000000]
Sortie : docs/audit-2026-12/simulation_partage.json (déterministe) + résumé sur la sortie standard."""
import argparse, json, math, os, random, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qsc_euromillions as q

P_JACKPOT = 1.0 / 139_838_160

def part(lmb):
    return 1.0 if lmb < 1e-12 else (1.0 - math.exp(-lmb)) / lmb

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--ventes", type=int, default=25_000_000)
    ap.add_argument("--grilles", type=int, default=4, help="grilles par tirage simulé (4 = palier max)")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "audit-2026-12", "simulation_partage.json"))
    a = ap.parse_args()

    tab = json.load(open(os.path.join(ROOT, "output", "popularite.json")))
    q.set_popularity(tab)
    univ = q.impopular_universe()[0]; stars_u = q.star_universe(12)

    fn, fs = Counter(), Counter()
    pair_f = Counter()
    pop_m, pop_raw = [], []
    ov_hist = Counter(); dup_grids = 0; dup_pairs = 0; ngr = 0
    for i in range(a.n):
        gr = q.draw_grids(a.seed + i, a.grilles, univ, stars_u)
        ngr += len(gr)
        for j, (g, s) in enumerate(gr):
            fn.update(g); fs.update(s); pair_f[s] += 1
            pop_m.append(q.popularite_mesuree(g, s)); pop_raw.append(q.relative_popularity(g, s))
            for h, t in gr[:j]:
                ov_hist[q.overlap(g, h)] += 1
        if len({g for g, _ in gr}) < len(gr): dup_grids += 1
        if len({s for _, s in gr}) < len(gr): dup_pairs += 1

    # référence : tirage purement aléatoire (même nombre de grilles)
    rr = random.Random(a.seed + 1)
    pairs_all = [(x, y) for x in range(1, 13) for y in range(x + 1, 13)]
    rm, rraw = [], []
    for _ in range(ngr):
        g = tuple(sorted(rr.sample(range(1, 51), 5))); s = rr.choice(pairs_all)
        rm.append(q.popularite_mesuree(g, s)); rraw.append(q.relative_popularity(g, s))

    def lam(p): return a.ventes * P_JACKPOT * p
    mean = lambda v: sum(v) / len(v)
    def share(v): return mean([part(lam(p)) for p in v])

    res = {"params": {"n_tirages": a.n, "grilles_par_tirage": a.grilles, "seed": a.seed, "ventes": a.ventes,
                      "table": tab.get("source"), "taille_univers_grilles": len(univ), "taille_univers_etoiles": len(stars_u)},
           "simule": {
               "freq_numero_min_max_attendu": [min(fn.values()) / ngr, max(fn.values()) / ngr, 5 / 50],
               "freq_numeros": {n: round(fn[n] / ngr, 5) for n in range(1, 51)},
               "freq_etoiles": {s: round(fs[s] / ngr, 5) for s in range(1, 13)},
               "freq_etoile_attendue_uniforme": 2 / 12,
               "paires_etoiles": {f"{p[0]}-{p[1]}": round(c / ngr, 5) for p, c in sorted(pair_f.items())},
               "recouvrement_paires_de_grilles": {k: ov_hist[k] / sum(ov_hist.values()) for k in sorted(ov_hist)},
               "tirages_avec_grille_doublon": dup_grids, "tirages_avec_paire_etoiles_doublon": dup_pairs},
           "suppose_R7": {
               "popularite_mesuree_moyenne": {"moteur": mean(pop_m), "hasard": mean(rm)},
               "popularite_brute_moyenne": {"moteur": mean(pop_raw), "hasard": mean(rraw)},
               "part_jackpot_attendue_si_gain": {"moteur": share(pop_m), "hasard": share(rm)},
               "gain_relatif_du_partage": share(pop_m) / share(rm) - 1}}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1, sort_keys=True)
    s = res["simule"]; r = res["suppose_R7"]
    print(f"{a.n} tirages x {a.grilles} grilles, graine {a.seed}")
    print("freq numéro min/max/uniforme :", [round(x, 4) for x in s["freq_numero_min_max_attendu"]])
    print("freq étoiles :", {k: round(v, 3) for k, v in s["freq_etoiles"].items()}, "(uniforme 0.167)")
    print("recouvrement :", {k: round(v, 3) for k, v in s["recouvrement_paires_de_grilles"].items()})
    print("doublons grille/paire par tirage :", dup_grids, dup_pairs)
    print("popularité mesurée moyenne moteur/hasard :", round(r["popularite_mesuree_moyenne"]["moteur"], 3), round(r["popularite_mesuree_moyenne"]["hasard"], 3))
    print("popularité brute moyenne moteur/hasard :", round(r["popularite_brute_moyenne"]["moteur"], 3), round(r["popularite_brute_moyenne"]["hasard"], 3))
    print("part du jackpot si gain moteur/hasard :", round(r["part_jackpot_attendue_si_gain"]["moteur"], 4), round(r["part_jackpot_attendue_si_gain"]["hasard"], 4), f"(+{100*r['gain_relatif_du_partage']:.1f} %)")

if __name__ == "__main__":
    main()
