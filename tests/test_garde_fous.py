# -*- coding: utf-8 -*-
"""Chantier 5 de l'audit : tests des garde-fous de fiabilité (pannes simulées, stdlib, aucun réseau).
Chaque test rejoue une défaillance relevée par le rapport de fiabilité et vérifie que le run reste
exploitable (résultat + alerte) au lieu de planter ou de laisser passer une donnée fausse.
Usage : python3 tests/test_garde_fous.py"""
import csv, json, math, os, shutil, subprocess, sys, tempfile
from datetime import date, timedelta
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tests", "golden", "data")
sys.path.insert(0, ROOT)
import qsc_euromillions as q
import popularite as P
import update_master as UM
import run_qsc as R

T = []
def t(name, cond): T.append((name, bool(cond)))

def prochains_tirages(apres, n):
    d, out = date.fromisoformat(apres), []
    while len(out) < n:
        d += timedelta(days=1)
        if d.weekday() in (1, 4): out.append(d)
    return out

def item(d, nums, stars, gagnant=False):
    return {"date": d if isinstance(d, str) else d.isoformat(), "numbers": list(nums), "stars": list(stars),
            "has_winner": gagnant, "prizes": [{"matched_numbers": 5, "matched_stars": 2, "prize": 0.0, "winners": 0}]}

# ---------------------------------------------------------------- A. update_master : données reçues
def tests_update_master():
    dernier = q.load_master(os.path.join(DATA, "euromillions_MASTER.csv"))[-1][0]
    n1, n2 = prochains_tirages(dernier, 2)
    mercredi = n2 + timedelta(days=1)
    vrai_fetch, vrai_fdj, vraie_pause = UM.fetch_year, UM.fetch_fdj, UM.PAUSE_API
    UM.PAUSE_API = 0
    try:
        def lancer(reponse, fdj=None):
            UM.fetch_year = lambda year: reponse
            UM.fetch_fdj = fdj or (lambda: (_ for _ in ()).throw(OSError("réseau")))
            with tempfile.TemporaryDirectory() as td:
                csvp, prp, outp = os.path.join(td, "m.csv"), os.path.join(td, "p.csv"), os.path.join(td, "out")
                shutil.copy(os.path.join(DATA, "euromillions_MASTER.csv"), csvp); shutil.copy(os.path.join(DATA, "euromillions_PRIZES.csv"), prp)
                try:
                    UM.main(today=mercredi + timedelta(days=1), argv=["--csv", csvp, "--prizes", prp, "--out", outp])
                    code = 0
                except SystemExit as e:
                    code = e.code
                meta = json.load(open(os.path.join(outp, "api_meta.json"))) if os.path.exists(os.path.join(outp, "api_meta.json")) else {}
                return code, q.load_master(csvp), meta
        # 1. un lot mêlant un bon tirage, une date décalée, des numéros invalides et un item mal formé
        lot = [item(n1, (1, 2, 3, 4, 5), (1, 2)), item(mercredi, (6, 7, 8, 9, 10), (3, 4)),
               item(n2, (1, 2, 3, 4, 51), (1, 2)), {"pas": "un tirage"}, "texte"]
        code, draws, meta = lancer(lot)
        dates = [d[0] for d in draws]
        t("date décalée (mercredi) : rejetée, pas ajoutée au dataset", mercredi.isoformat() not in dates)
        t("numéro 51 : mis de côté, ne bloque plus les autres tirages (code 0, pas 3)", code == 0 and n1.isoformat() in dates)
        t("les 4 items invalides sont tracés dans api_meta.rejetes", len(meta.get("rejetes", [])) == 4)
        # 2. réponse d'erreur (objet au lieu d'une liste) → même chemin qu'une panne : repli FDJ
        fdj = lambda: {n1.year: [item(n1, (11, 12, 13, 14, 15), (5, 6))]}
        code, draws, meta = lancer({"error": "quota"}, fdj=fdj)
        t("réponse d'erreur de l'API : pas de plantage, repli FDJ tenté", code == 0 and n1.isoformat() in [d[0] for d in draws])
    finally:
        UM.fetch_year, UM.fetch_fdj, UM.PAUSE_API = vrai_fetch, vrai_fdj, vraie_pause

# ---------------------------------------------------------------- B. lecture tolérante des CSV
def tests_lecture():
    with tempfile.TemporaryDirectory() as td:
        pr = os.path.join(td, "p.csv")
        lignes = open(os.path.join(DATA, "euromillions_PRIZES.csv"), encoding="utf-8").read().splitlines()
        champs = lignes[5].split(";"); champs[2] = "abc"; lignes[5] = ";".join(champs)
        open(pr, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
        n_ref = len(P.load_prizes(os.path.join(DATA, "euromillions_PRIZES.csv")))
        W = P.load_prizes(pr)
        t("PRIZES : une cellule illisible n'arrête plus la lecture", len(W) == n_ref - 1 and len(P.ERREURS_LECTURE) == 1)
        ma = os.path.join(td, "m.csv")
        lignes = open(os.path.join(DATA, "euromillions_MASTER.csv"), encoding="utf-8").read().splitlines()
        lignes[3] = "2010-01-01;abc;1;2;3;4;5;6"; lignes[4] = "2010-01-05;1;2"
        open(ma, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
        d = q.load_master(ma)
        t("MASTER : lignes illisibles ou tronquées ignorées et signalées", len(d) == len(lignes) - 1 - 2 and len(q.ERREURS_LECTURE) == 2)

# ---------------------------------------------------------------- C. registre
def tests_registre():
    ref = open(os.path.join(ROOT, "tests", "golden", "expected_euromillions_registre.csv"), encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "r.csv")
        open(p, "w", encoding="utf-8").write(ref)
        t("registre sain : lu", len(R.load_registre(p)) >= 1)
        reel = R.load_registre(os.path.join(ROOT, "output", "registre.csv"))
        t("registre réel du dépôt : lu sans erreur", len(reel) > 50)
        open(p, "w", encoding="utf-8").write(ref.replace("gain_eur", "gain"))
        try: R.load_registre(p); ok = False
        except R.RegistreInvalide: ok = True
        t("registre : colonne renommée → refusé (jamais réécrit silencieusement)", ok)
        lignes = ref.splitlines()
        open(p, "w", encoding="utf-8").write("\n".join(lignes + [lignes[-1].rsplit(";", 6)[0]]) + "\n")
        try: R.load_registre(p); ok = False
        except R.RegistreInvalide: ok = True
        t("registre : dernière ligne tronquée → refusé", ok)
        # écriture atomique
        open(p, "w", encoding="utf-8").write(ref); avant = ref
        class Boom:
            def __str__(self): raise RuntimeError("coupure")
        rows = R.load_registre(p); rows.append({k: "" for k in R.REG_FIELDS}); rows[-1]["nums"] = Boom()
        try: R.save_registre(p, rows)
        except RuntimeError: pass
        t("registre : écriture interrompue → le fichier d'origine est intact", open(p, encoding="utf-8").read() == avant)
        rows = R.load_registre(p); R.save_registre(p, rows)
        t("registre : réécriture normale identique à l'octet, sans fichier temporaire", open(p, encoding="utf-8").read() == avant and not os.path.exists(p + ".tmp"))

# ---------------------------------------------------------------- D. jackpot
def tests_jackpot():
    vrai = R.jackpot_fdj
    try:
        def avec(fdj, **kw):
            R.jackpot_fdj = lambda draw_iso: fdj
            return R.estimate_jackpot(kw.pop("meta"), None, use_fdj=True, draw_iso="2026-12-11", **kw)
        gagne = {"last_draw": {"date": "2026-12-08", "has_winner": True, "jackpot_eur": 17e6}}
        j = avec((170.0, ""), meta=gagne)
        t("jackpot ×10 après un tirage gagné (170 au lieu de 17) : refusé, pas figé comme fiable", j["meur"] == 17.0 and not j["fiable"] and "refusé" in j["note"])
        j = avec((17.0, ""), meta=gagne)
        t("jackpot normal après un tirage gagné : accepté", j["meur"] == 17.0 and j["fiable"])
        report = {"last_draw": {"date": "2026-12-08", "has_winner": False, "jackpot_eur": 0.0}}
        j = avec((None, "page illisible"), meta=report, precedent_meur=140.0)
        t("API muette sur le montant d'un report : borne basse = jackpot précédent (et non 17 M€)", j["meur"] == 140.0 and not j["fiable"])
        j = avec((None, "page illisible"), meta=report)
        t("sans jackpot précédent connu : repli 17 M€ inchangé", j["meur"] == 17.0 and not j["fiable"])
        j = avec((142.0, ""), meta=report, precedent_meur=140.0)
        t("fdj.fr cohérent avec le report : accepté", j["meur"] == 142.0 and j["fiable"])
        j = avec((100.0, ""), meta=report, precedent_meur=140.0)
        t("fdj.fr sous le jackpot du report : refusé (un report ne baisse pas)", j["meur"] == 140.0 and not j["fiable"])
        t("jackpot précédent lu seulement si le latest.json porte sur le dernier tirage connu",
          R.jackpot_precedent(os.path.join(ROOT, "output", "latest.json"), "1999-01-01") is None)
    finally:
        R.jackpot_fdj = vrai

# ---------------------------------------------------------------- E. budget : tolérance flottante
def tests_budget():
    mauvais = 0
    for a in range(0, 209):
        for b in range(0, 237):
            cents = a * 250 + b * 220
            if cents > 52000: continue
            exact = (52000 - cents) // 250
            if q.n_grids(250, depense_annee=a * 2.5 + b * 2.2) != min(4, exact): mauvais += 1
    t("budget EuroMillions : nombre de grilles exact pour toutes les dépenses EM + Loto (calcul en centimes)", mauvais == 0)

# ---------------------------------------------------------------- F. run complet dégradé
def run(out, *extra, prizes=None, jackpot="120"):
    cmd = [sys.executable, os.path.join(ROOT, "qsc.py"), "run", "euromillions",
           "--csv", os.path.join(DATA, "euromillions_MASTER.csv"), "--prizes", prizes or os.path.join(DATA, "euromillions_PRIZES.csv"),
           "--out", out, "--today", "2026-11-20", "--jackpot", jackpot, "--no-fdj", "--n-sim", "300",
           "--autre-registre", os.path.join(out, "_aucun.csv"), *extra]
    p = subprocess.run(cmd, cwd=out, env=dict(os.environ, JACKPOT_MEUR="", N_GRILLES=""), capture_output=True, text=True)
    L = json.load(open(os.path.join(out, "latest.json"), encoding="utf-8")) if os.path.exists(os.path.join(out, "latest.json")) else None
    return p, L

def tests_run_complet():
    ref_reg = open(os.path.join(ROOT, "tests", "golden", "expected_euromillions_registre.csv"), encoding="utf-8").read()
    # registre à l'en-tête modifié
    with tempfile.TemporaryDirectory() as out:
        abime = ref_reg.replace("gain_eur", "gain")
        open(os.path.join(out, "registre.csv"), "w", encoding="utf-8").write(abime)
        p, L = run(out)
        t("run avec registre illisible : livrable produit (code 0)", p.returncode == 0 and L is not None)
        t("run avec registre illisible : aucune grille, motif explicite, alerte", L and L["n_grilles"] == 0 and "registre illisible" in (L["mise"]["motif_sans_grille"] or ""))
        t("run avec registre illisible : le fichier n'est pas touché", open(os.path.join(out, "registre.csv"), encoding="utf-8").read() == abime)
    # gagnants absents, table précédente disponible
    with tempfile.TemporaryDirectory() as out:
        shutil.copy(os.path.join(ROOT, "output", "popularite.json"), os.path.join(out, "popularite.json"))
        avant = open(os.path.join(out, "popularite.json"), encoding="utf-8").read()
        p, L = run(out, prizes=os.path.join(out, "absent.csv"))
        t("R7 non estimable avec table précédente : livrable produit", p.returncode == 0 and L is not None)
        t("R7 non estimable : alerte, table précédente reprise (pas le proxy UK)",
          L and any("dernière table R7 saine" in a for a in L["dataset"]["alertes"]) and "proxy" not in L["popularite"]["source"] and L["popularite"].get("repli_table_precedente"))
        t("R7 non estimable : la dernière table saine n'est pas écrasée", open(os.path.join(out, "popularite.json"), encoding="utf-8").read() == avant)
    with tempfile.TemporaryDirectory() as out:
        p, L = run(out, prizes=os.path.join(out, "absent.csv"))
        t("R7 non estimable sans table précédente : proxy UK, alerte explicite", p.returncode == 0 and L and any("proxy UK" in a for a in L["dataset"]["alertes"]))
    # jackpot fourni non fini
    with tempfile.TemporaryDirectory() as out:
        p, L = run(out, jackpot="nan")
        t("jackpot fourni = nan : ignoré avec alerte, pas de grilles inventées", p.returncode == 0 and L and L["jackpot"]["source"] != "fourni"
          and any("hors de" in a for a in L["dataset"]["alertes"]))
    # cellule illisible dans PRIZES
    with tempfile.TemporaryDirectory() as out:
        lignes = open(os.path.join(DATA, "euromillions_PRIZES.csv"), encoding="utf-8").read().splitlines()
        c = lignes[100].split(";"); c[3] = "abc"; lignes[100] = ";".join(c)
        pr = os.path.join(out, "p.csv"); open(pr, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
        p, L = run(out, prizes=pr)
        t("PRIZES avec une cellule illisible : livrable produit, ligne signalée", p.returncode == 0 and L and any("gagnants" in a and "ligne" in a for a in L["dataset"]["alertes"]))

def main():
    for f in (tests_update_master, tests_lecture, tests_registre, tests_jackpot, tests_budget, tests_run_complet): f()
    fails = [n for n, ok in T if not ok]
    for n, ok in T: print(("PASS " if ok else "FAIL ") + n)
    print(f"\n{len(T) - len(fails)}/{len(T)} tests OK")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
