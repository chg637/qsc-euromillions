# -*- coding: utf-8 -*-
"""Gèle la table de popularité du Loto en vigueur dans loto/popularite_gelee.json (repli du pipeline). Stdlib.
À relancer pour rafraîchir le repli ; le pipeline ne l'écrit jamais lui-même.
Usage : python3 tools/geler_table_loto.py [--out loto/popularite_gelee.json]"""
import argparse, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "loto"))
import qsc_loto as q
import popularite_loto as P

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=P.GELEE_PATH)
a = ap.parse_args()
draws = q.load_master(os.path.join(ROOT, "loto", "loto_MASTER.csv"))
g = P.geler(P.load_prizes(os.path.join(ROOT, "loto", "loto_PRIZES.csv")), draws)
if g is None:
    sys.exit("échantillon trop court : rien d'écrit")
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(g, f, ensure_ascii=False, indent=1, sort_keys=True); f.write("\n")
print("table gelée :", a.out, "— gagnants jusqu'au", g["genere_avec_gagnants_jusqu_au"])
