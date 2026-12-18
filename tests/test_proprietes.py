# -*- coding: utf-8 -*-
"""Chantier 4 de l'audit : tests de propriétés (stdlib, graine fixée) du moteur EuroMillions et Loto.
Ne touche à aucun fichier du moteur. Usage : python3 tests/test_proprietes.py

Propriétés vérifiées, sur de nombreuses graines et sur plusieurs tables de popularité :
  - une grille est toujours valide (bons intervalles, sans répétition, triée) ;
  - pas de doublon de grille ni de paire d'étoiles / numéro Chance dans un même run ;
  - plafond de recouvrement entre grilles respecté ; grilles et étoiles dans l'univers ;
  - déterminisme par graine ;
  - règle de mise par palier de jackpot, exacte aux bornes (non-régression v4.6) ;
  - budget annuel jamais dépassé, toutes combinaisons confondues."""
import json, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "loto"))
import qsc_euromillions as E
import qsc_loto as L

N_SEEDS = 150
T = []
def t(name, cond): T.append((name, bool(cond)))

def tables_euro():
    out = {"proxy UK": None}
    out["R7 en vigueur"] = json.load(open(os.path.join(ROOT, "output", "popularite.json")))
    out["plate"] = {"source": "plate", "nums": {n: 1.0 for n in E.ALL_NUMS}, "stars": {s: 1.0 for s in E.ALL_STARS}}
    return out

def props_euro(label):
    univ = E.impopular_universe()[0]; su = E.star_universe(12)
    uset, suset = set(univ), set(su)
    ok = dict(valide=True, doublon=True, plafond=True, univers=True, determ=True)
    for seed in range(20261001, 20261001 + N_SEEDS):
        for n in (1, 2, 3, 4):
            gr = E.draw_grids(seed, n, univ, su)
            if len(gr) != n: ok["valide"] = False
            for g, s in gr:
                if not (len(g) == 5 and list(g) == sorted(set(g)) and all(1 <= x <= 50 for x in g)): ok["valide"] = False
                if not (len(s) == 2 and list(s) == sorted(set(s)) and all(1 <= x <= 12 for x in s)): ok["valide"] = False
                if g not in uset or s not in suset: ok["univers"] = False
            if len({g for g, _ in gr}) != n or len({s for _, s in gr}) != n: ok["doublon"] = False
            if any(E.overlap(a[0], b[0]) > 2 for i, a in enumerate(gr) for b in gr[:i]): ok["plafond"] = False
            if gr != E.draw_grids(seed, n, univ, su): ok["determ"] = False
    t(f"[EM/{label}] grilles et étoiles valides ({N_SEEDS} graines x 4 tailles)", ok["valide"])
    t(f"[EM/{label}] aucun doublon de grille ni de paire d'étoiles dans un run", ok["doublon"])
    t(f"[EM/{label}] recouvrement <= 2 numéros", ok["plafond"])
    t(f"[EM/{label}] grilles et paires dans leurs univers", ok["univers"])
    t(f"[EM/{label}] déterministe par graine", ok["determ"])
    t(f"[EM/{label}] graines différentes -> sorties différentes",
      len({tuple(E.draw_grids(s, 2, univ, su)) for s in range(50)}) > 40)

def props_loto():
    univ = L.impopular_universe()[0]; cu = list(L.chance_universe()); cset = set(cu)
    ok = dict(valide=True, doublon=True, plafond=True, univers=True, determ=True)
    for seed in range(20261001, 20261001 + N_SEEDS):
        for n in (1, 2, 3, 4):
            gr = L.draw_grids(seed, n, univ, cu)
            if len(gr) != n: ok["valide"] = False
            for g, c in gr:
                if not (len(g) == 5 and list(g) == sorted(set(g)) and all(1 <= x <= 49 for x in g) and 1 <= c <= 10): ok["valide"] = False
                if c not in cset: ok["univers"] = False
            if len({g for g, _ in gr}) != n or (n <= len(cu) and len({c for _, c in gr}) != n): ok["doublon"] = False
            if any(L.overlap(a[0], b[0]) > 2 for i, a in enumerate(gr) for b in gr[:i]): ok["plafond"] = False
            if gr != L.draw_grids(seed, n, univ, cu): ok["determ"] = False
    t("[Loto] grilles valides", ok["valide"]); t("[Loto] aucun doublon (grille, Chance)", ok["doublon"])
    t("[Loto] recouvrement <= 2 numéros", ok["plafond"]); t("[Loto] numéro Chance dans son univers", ok["univers"])
    t("[Loto] déterministe par graine", ok["determ"])

def regle_et_budget():
    # EuroMillions v4.7 : 1 grille minimum, 2 à 100 M€, 3 à 150, 4 à 200, plafonné à 4
    cas = [(0, 1), (17, 1), (99.99, 1), (100, 2), (149.99, 2), (150, 3), (199.99, 3), (200, 4), (250, 4), (1000, 4)]
    t("[EM] règle de mise par palier, bornes exactes", all(E.n_grids_regle(j) == n for j, n in cas))
    t("[EM] règle monotone en jackpot", all(E.n_grids_regle(j) <= E.n_grids_regle(j + 1) for j in range(0, 400)))
    t("[EM] paliers lus dans qsc_games (100, 150, 200), pas de seuil", E.PALIERS_MEUR == (100, 150, 200) and E.JACKPOT_MIN_MEUR is None)
    # Loto : 1 grille, +1 aux mêmes paliers
    cas_l = [(0, 1), (99.99, 1), (100, 2), (149.99, 2), (150, 3), (199.99, 3), (200, 4), (1000, 4)]
    t("[Loto] règle de mise par palier, bornes exactes", all(L.n_grids_regle(j) == n for j, n in cas_l))
    # budget : jamais dépassé, ni en dépense ni en nombre
    rnd = random.Random(7); bad = 0
    for _ in range(4000):
        dep = rnd.choice([0, 515, 517.5, 520, 600, rnd.uniform(0, 700)])
        j = rnd.choice([0, 50, 100, 150, 200, 300, rnd.uniform(0, 400)])
        pl = rnd.choice([None, 0, 1, 3, 5])
        for mod, prix in ((E, 2.50), (L, 2.20)):
            n = mod.n_grids(j, plancher=pl, depense_annee=dep)
            if n < 0 or dep + n * prix > 520.0 + 1e-6 and n > 0: bad += 1
    t("budget : dépense + mise <= 520 € quels que soient jackpot, plancher et dépense (4 000 tirages x 2 jeux)", bad == 0)
    t("budget : atteint ou dépassé -> 0 grille, même avec plancher", E.n_grids(250, plancher=5, depense_annee=520) == 0
      and L.n_grids(250, plancher=5, depense_annee=520) == 0)
    t("budget : une demande explicite (plancher) reste bornée par le budget restant",
      E.n_grids(250, plancher=9, depense_annee=500) == 8 and E.n_grids(250, plancher=9, depense_annee=517.5) == 1)

def main():
    for label, tab in tables_euro().items():
        E.set_popularity(tab); props_euro(label)
    E.set_popularity(None)
    props_loto(); regle_et_budget()
    fails = [n for n, ok in T if not ok]
    for n, ok in T: print(("PASS " if ok else "FAIL ") + n)
    print(f"\n{len(T) - len(fails)}/{len(T)} tests OK")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
