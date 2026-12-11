# -*- coding: utf-8 -*-
"""Chantier 6 de l'audit : bilan honnête du registre d'évaluation à l'avance, et ce qu'il peut prouver.
Hors pipeline, lecture seule, stdlib.

Le registre (output/registre.csv, loto/output/registre.csv) est append-only : chaque grille est écrite au run
du jour, AVANT le tirage (run_date <= draw_date, ligne sans résultat), puis rapprochée au run suivant avec le
tirage réel, le rang, le gain et les gagnants observés. Ce script n'écrit rien : il lit le registre et sort
(1) le bilan en euros, par jeu et par régime, (2) la puissance statistique de ce registre.

Puissance (CALCULÉ + SUPPOSÉ) : écart-type du gain d'une grille EuroMillions hors jackpot, calculé avec les
probabilités exactes de chaque rang et les montants moyens 2026 de output/api_cache ; avantage espéré de la
méthode supposé à EDGE_EUR par grille (chantiers 1 et 2 : environ 0,04 € à 150 M€ de jackpot et 25 M de ventes).
Nombre de grilles pour détecter cet avantage avec 80 % de puissance au seuil de 5 % : ((1,96 + 0,84) x ecart-type / avantage)^2.

Rejeu : python3 tools/bilan_registre.py"""
import csv, glob, json, math, os
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIX = {"euromillions": 2.50, "loto": 2.20}
EDGE_EUR = 0.04
MODELE_ACTUEL = "uniforme-univers-R7"

def lire(path):
    return list(csv.DictReader(open(path, newline="", encoding="utf-8"), delimiter=";")) if os.path.exists(path) else []

def bilan(jeu, rows):
    out = defaultdict(lambda: dict(grilles=0, jouees=0, mise=0.0, gain=0.0, rangs=Counter()))
    for r in rows:
        regime = "v4.0+ (tirage uniforme, R7)" if r["model"].startswith(MODELE_ACTUEL) else "avant v4.0 (modèles porteurs, réinjecté)"
        o = out[regime]; o["grilles"] += 1
        if r["match_nums"] != "":
            o["jouees"] += 1
            if r["gain_eur"] != "":
                o["mise"] += PRIX[jeu]; o["gain"] += float(r["gain_eur"])
                o["rangs"][int(r["rang"] or 0)] += 1
    return out

def ecart_type_grille_hors_jackpot():
    """Gain d'une grille EuroMillions, rang 1 exclu : moyenne et écart-type exacts (probabilités exactes)."""
    fichiers = sorted(glob.glob(os.path.join(ROOT, "output", "api_cache", "*.json")))
    montants = defaultdict(list)
    for f in fichiers[-1:]:
        for it in json.load(open(f)):
            for p in it.get("prizes", []):
                if p["prize"] and p["winners"]: montants[(p["matched_numbers"], p["matched_stars"])].append(p["prize"])
    m = {k: sum(v) / len(v) for k, v in montants.items()}
    mu = m2 = 0.0
    for (k, s), a in m.items():
        if (k, s) == (5, 2): continue
        p = math.comb(5, k) * math.comb(45, 5 - k) / math.comb(50, 5) * math.comb(2, s) * math.comb(10, 2 - s) / math.comb(12, 2)
        mu += p * a; m2 += p * a * a
    return mu, math.sqrt(m2 - mu * mu)

def main():
    for jeu, path in (("euromillions", "output/registre.csv"), ("loto", "loto/output/registre.csv")):
        rows = lire(os.path.join(ROOT, path))
        print(f"== {jeu} ({path}) : {len(rows)} lignes")
        for regime, o in bilan(jeu, rows).items():
            print(f"  {regime} : {o['grilles']} grilles inscrites, {o['jouees']} rapprochées, mise {o['mise']:.2f} €, gains {o['gain']:.2f} €, "
                  f"solde {o['gain'] - o['mise']:+.2f} €, rangs {dict(sorted(o['rangs'].items()))}")
    mu, sd = ecart_type_grille_hors_jackpot()
    n = ((1.96 + 0.84) * sd / EDGE_EUR) ** 2
    print(f"\nPuissance (EuroMillions, hors jackpot) : gain moyen d'une grille {mu:.3f} €, écart-type {sd:.2f} €.")
    print(f"Pour détecter un avantage de {EDGE_EUR:.2f} € par grille (supposé) : {n:,.0f} grilles, soit {n / 100:,.0f} ans à 100 grilles par an.".replace(",", " "))
    print(f"Probabilité de gagner le jackpot avec 100 grilles : {100 / 139_838_160:.1e} (une chance sur {139_838_160 // 100:,}).".replace(",", " "))
    print("Conclusion : aucun gain ne peut être démontré avec ce registre ; il ne peut qu'attester du comportement du moteur.")

if __name__ == "__main__":
    main()
