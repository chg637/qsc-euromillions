# -*- coding: utf-8 -*-
"""Chantier 2 de l'audit : biais de l'univers d'étoiles. Hors pipeline, lecture seule, stdlib.

Calcul EXACT (aucun tirage aléatoire) de la loi des paires d'étoiles jouées pour chaque option,
puis fréquence de chaque étoile, concentration, popularité de la paire et valeur en euros.

  Popularité 'moteur'  : produit des ρ de R7 (ce que le moteur croit).
  Popularité 'mesurée' : popularité de chaque paire mesurée directement sur les gagnants par rang
                         (popularite.paires_etoiles_directes, pool à 12 étoiles, depuis 2016-09-27).
  Popularité 'R7 rabattue' : ρ' = 1 + 0,84 (ρ - 1), pente de calibration hors échantillon (chantier 1).

Le partage espéré suppose (SUPPOSÉ) : ventes de 25 M de grilles, numéros et étoiles indépendants,
popularité des numéros du moteur = 0,739 (chantier 1), jackpot de 150 M€.

Rejeu : python3 tools/analyse_etoiles.py [--out docs/audit-2026-12/analyse_etoiles.json]"""
import argparse, itertools, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qsc_euromillions as q
import popularite as P

PAIRS = list(itertools.combinations(range(1, 13), 2))
P_JACKPOT = 1.0 / 139_838_160
VENTES, JACKPOT_EUR, POP_NUMS = 25_000_000, 150e6, 0.739

def part(lmb): return 1.0 if lmb < 1e-12 else (1 - math.exp(-lmb)) / lmb

def valeur(pop_pair):
    """Espérance (€) du jackpot par grille : P(gain) x jackpot x part, popularité numéros x paire."""
    return P_JACKPOT * JACKPOT_EUR * part(VENTES * P_JACKPOT * POP_NUMS * pop_pair)

def freqs(dist):
    f = {s: 0.0 for s in range(1, 13)}
    for (a, b), p in dist.items(): f[a] += p; f[b] += p
    return f                                   # somme = 2 ; uniforme = 1/6

def uniforme_sur(paires): return {p: 1.0 / len(paires) for p in paires}

def univers_equilibre(ordre, taille, m):
    """Les paires les moins jouées d'abord, en refusant une paire dont une étoile est déjà dans m paires."""
    deg = {s: 0 for s in range(1, 13)}; out = []
    for p in ordre:
        if len(out) == taille: break
        if deg[p[0]] < m and deg[p[1]] < m:
            out.append(p); deg[p[0]] += 1; deg[p[1]] += 1
    return out

def incline(pop_moteur, theta):
    w = {p: pop_moteur[p] ** (-theta) for p in PAIRS}; z = sum(w.values())
    return {p: v / z for p, v in w.items()}

def theta_pour(pop_moteur, fmax):
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if max(freqs(incline(pop_moteur, mid)).values()) > fmax: hi = mid
        else: lo = mid
    return lo

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "audit-2026-12", "analyse_etoiles.json"))
    a = ap.parse_args()
    tab = json.load(open(os.path.join(ROOT, "output", "popularite.json")))
    q.set_popularity(tab)
    rho = {s: q.star_popularity(s) for s in range(1, 13)}
    pop_moteur = {p: rho[p[0]] * rho[p[1]] for p in PAIRS}
    rho_r = {s: 1 + 0.84 * (rho[s] - 1) for s in rho}
    pop_rabattu = {p: rho_r[p[0]] * rho_r[p[1]] for p in PAIRS}
    draws = q.load_master(os.path.join(ROOT, "euromillions_MASTER.csv"))
    prizes = P.load_prizes(os.path.join(ROOT, "euromillions_PRIZES.csv"))
    direct = P.paires_etoiles_directes(prizes, draws, 12, q.star_pool)
    pop_mesure = {p: direct[p] for p in PAIRS}
    ordre = sorted(PAIRS, key=lambda p: pop_moteur[p])

    options = {"0 statu quo : quart (17 paires)": uniforme_sur(q.star_universe(12)),
               "1 moitié (33 paires)": uniforme_sur(ordre[:33]),
               "2 toutes les paires (66, hasard)": uniforme_sur(PAIRS)}
    for m in (3, 4, 5):
        options[f"3 quart équilibré (17 paires, chaque étoile dans au plus {m})"] = uniforme_sur(univers_equilibre(ordre, 17, m))
    for fmax in (0.25, 0.30):
        th = theta_pour(pop_moteur, fmax)
        options[f"4 tirage incliné, étoile max {int(fmax*100)} % (theta {th:.2f})"] = incline(pop_moteur, th)

    ref = valeur(1.0); res = {"popularite_mesuree_directe": {f"{p[0]}-{p[1]}": round(v, 3) for p, v in sorted(direct.items())},
        "corr_moteur_vs_mesure": None, "options": {}}
    xs = [pop_moteur[p] for p in PAIRS]; ys = [pop_mesure[p] for p in PAIRS]
    mx, my = sum(xs) / 66, sum(ys) / 66
    res["corr_moteur_vs_mesure"] = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    for nom, d in options.items():
        f = freqs(d)
        ent = -sum(p * math.log(p) for p in d.values() if p > 0)
        pm = lambda tab: sum(p * tab[k] for k, p in d.items())
        v = valeur(pm(pop_mesure))
        res["options"][nom] = dict(
            paires=sum(1 for p in d.values() if p > 0), freq_12=f[12], freq_max=max(f.values()), freq_min=min(f.values()),
            etoiles_sous_8pct=sum(1 for x in f.values() if x < 0.08),
            paires_effectives=math.exp(ent), pop_moteur=pm(pop_moteur), pop_rabattue=pm(pop_rabattu), pop_mesuree=pm(pop_mesure),
            perte_euro_par_grille_vs_statu_quo=None, valeur_jackpot_par_grille_eur=v,
            gain_part_vs_hasard=part(VENTES * P_JACKPOT * POP_NUMS * pm(pop_mesure)) / part(VENTES * P_JACKPOT * POP_NUMS) - 1)
    base = res["options"]["0 statu quo : quart (17 paires)"]["valeur_jackpot_par_grille_eur"]
    for o in res["options"].values():
        o["perte_euro_par_grille_vs_statu_quo"] = base - o["valeur_jackpot_par_grille_eur"]
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1, sort_keys=True, ensure_ascii=False)
    print(f"corr(popularité moteur, popularité mesurée) sur 66 paires = {res['corr_moteur_vs_mesure']:.3f}")
    print(f"{'option':64s} {'f12':>5s} {'fmax':>5s} {'<8%':>3s} {'paires eff':>10s} {'pop moteur':>10s} {'pop mesurée':>11s} {'part vs hasard':>14s} {'perte €/grille':>14s}")
    for nom, o in res["options"].items():
        print(f"{nom:64s} {o['freq_12']:5.3f} {o['freq_max']:5.3f} {o['etoiles_sous_8pct']:3d} {o['paires_effectives']:10.1f} {o['pop_moteur']:10.3f} {o['pop_mesuree']:11.3f} {100*o['gain_part_vs_hasard']:13.2f}% {o['perte_euro_par_grille_vs_statu_quo']:14.4f}")

if __name__ == "__main__":
    main()
