# -*- coding: utf-8 -*-
"""Contrôle CI : compare la sortie de tools/validation_r7.py aux bornes mesurées (tools/r7_bornes.json).
Stdlib seule, hors réseau. Code de sortie 1 si une mesure sort des bornes.
Usage : python3 tools/check_r7_bornes.py <validation_r7.json>"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def main(path):
    res = json.load(open(path)); b = json.load(open(os.path.join(HERE, "r7_bornes.json")))
    n, s = res["A_numeros_hors_echantillon"], res["E_etoiles"]
    checks = []
    def between(name, v, lo, hi): checks.append((name, v, f"[{lo} ; {hi}]", lo <= v <= hi))
    def atleast(name, v, lo): checks.append((name, v, f">= {lo}", v >= lo))
    between("numéros : pente de calibration", n["pente_calibration"], *b["numeros"]["pente_calibration"])
    atleast("numéros : R² hors échantillon", n["r2_oos_R7_vs_intercept"], b["numeros"]["r2_oos_min"])
    between("étoiles : pente de calibration", s["pente_calibration"], *b["etoiles"]["pente_calibration"])
    atleast("étoiles : R² hors échantillon", s["r2_oos_R7_vs_intercept"], b["etoiles"]["r2_oos_min"])
    between("décile bas : calibration", res["D_combinaison_tiree"]["decile_bas"]["calibration"], *b["decile_bas_calibration"])
    bad = 0
    for name, v, rng, ok in checks:
        print(f"{'OK  ' if ok else 'FAIL'} {name} = {v:.4f} (bornes {rng})"); bad += not ok
    if bad:
        print(f"\n{bad} mesure(s) hors bornes : la calibration de R7 a changé. Relire docs/audit-2026-12/chantier1_calibration_r7.md.")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
