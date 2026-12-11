# -*- coding: utf-8 -*-
"""Tests unitaires QSC v4.0/v4.1 — invariants v3.9 conservés + tirage uniforme dans l'univers (A1),
règle de mise 1/2/3/4 sous budget (A2)."""
import math, random, itertools
from datetime import date
import qsc_euromillions as q
import popularite as P

def run():
    T = []
    def t(name, cond): T.append((name, bool(cond)))

    # --- D2 : contraintes dures retirées
    t("hard_ok n'existe plus", not hasattr(q, "hard_ok"))
    t("overlap=2",              q.overlap((1,2,3,4,5), (4,5,6,7,8)) == 2)

    # --- anti-partage (échelle conservée) + D4
    t("grille anniversaires pénalisée",
      q.anti_share_score((3, 7, 12, 19, 27)) < q.anti_share_score((14, 33, 38, 43, 49)))
    t("grille impopulaire >=60", q.anti_share_score((14, 33, 38, 43, 49)) >= 60)
    t("consécutifs pénalisés",
      q.anti_share_score((32, 33, 34, 41, 48)) < q.anti_share_score((14, 33, 38, 43, 49)))
    t("shape_penalty nulle sur grille étalée", q.shape_penalty((14, 33, 38, 43, 49)) == 0)
    t("shape_penalty run de 3", q.shape_penalty((32, 33, 34, 41, 48)) == 15)
    t("popularité 7 > popularité 45", q.popularity(7) > q.popularity(45))
    t("co-gagnants décroît avec impopularité",
      q.expected_cowinners((3,7,12,19,27)) > q.expected_cowinners((14,33,38,43,49)))
    t("D4 popularité relative moyenne = 1 (numéros)", abs(sum(q.popularity(n)/q.POP_MEAN for n in q.ALL_NUMS)/50 - 1) < 1e-12)
    t("D4 popularité relative moyenne = 1 (étoiles)", abs(sum(q.star_popularity(s)/q.STAR_POP_MEAN for s in q.ALL_STARS)/12 - 1) < 1e-12)
    t("D4 étoiles populaires augmentent les co-gagnants",
      q.expected_cowinners((14,33,38,43,49), (3,7)) > q.expected_cowinners((14,33,38,43,49), (9,11)))
    t("D4 co-gagnants grille moyenne ≈ n_tickets/C(50,5)",
      abs(q.expected_cowinners((1,2,3,4,5), n_tickets=139_838_160) / q.relative_popularity((1,2,3,4,5)) - 1) < 1e-9)

    # --- D1 univers impopulaire
    U, thr, n_tot = q.impopular_universe()
    t("univers : C(50,5) énuméré", n_tot == 2_118_760)
    t("univers : ~10 % des grilles", 0.07 < len(U)/n_tot < 0.11)
    t("univers : seuil gp < 1 (moins populaire que la moyenne)", thr < 1.0)
    t("univers : aucune grille pénalisée", all(q.shape_penalty(g) == 0 for g in U[:5000]))
    t("univers : toutes sous le seuil", all(q.grid_popularity(g) <= thr + 1e-9 for g in U[::997]))
    t("univers : trié popularité croissante", all(q.grid_popularity(U[i]) <= q.grid_popularity(U[i+1]) + 1e-9 for i in range(0, 2000, 7)))
    t("univers : grille anniversaires exclue", (3, 7, 12, 19, 27) not in set(U))
    t("univers : cache", q.impopular_universe() is q.impopular_universe())
    SU = q.star_universe(12)
    t("R8 étoiles : univers = moitié des 66 paires (33)", len(SU) == 33 and q.STAR_QUANTILE == 0.50)
    t("audit ch.2 : aucune étoile n'est dans plus de 40 % des tirages d'un run (calcul exact)",
      max(sum(1 for p in SU if s in p) for s in q.ALL_STARS) / len(SU) <= 0.40)
    t("R8 étoiles : trié popularité croissante", all(q.star_popularity(SU[i][0])*q.star_popularity(SU[i][1]) <= q.star_popularity(SU[i+1][0])*q.star_popularity(SU[i+1][1]) + 1e-12 for i in range(len(SU)-1)))
    t("R8 étoiles (proxy) : 8-12 en tête", SU[0] == (8, 9) or set(SU[0]) <= set(range(8, 13)))
    t("étoiles : univers pool 9 non vide", len(q.star_universe(9)) >= 3)

    # --- R9 anti-partage en percentile
    t("R9 percentile dans [0,100]", 0 <= q.anti_share_score((1,2,3,4,5)) <= 100)
    t("R9 grille la plus populaire ≈ 0", q.anti_share_score((7, 3, 12, 11, 9)) < 5)
    t("R9 grille 41-50 ≈ 100", q.anti_share_score((41, 43, 44, 46, 48)) > 97)

    # --- R7 table estimée : set_popularity, fallback, invalidation des caches
    t("R7 source par défaut = proxy", "proxy" in q.POP["source"])
    U_proxy = q.impopular_universe()[0]
    flat = {"source": "test-plat", "nums": {n: 1.0 for n in q.ALL_NUMS}, "stars": {s: 1.0 for s in q.ALL_STARS}}
    q.set_popularity(flat)
    t("R7 table plate : popularité uniforme", all(abs(q.popularity(n) - 1) < 1e-12 for n in q.ALL_NUMS))
    t("R7 table plate : cache univers invalidé", q.impopular_universe()[0] is not U_proxy)
    t("R7 table plate : relative_popularity = 1", abs(q.relative_popularity((1,2,3,4,5), (1,2)) - 1) < 1e-12)
    inv = {"source": "test-inversé", "nums": {n: (2.0 if n > 40 else 1.0) for n in q.ALL_NUMS},
           "stars": {s: (2.0 if s >= 8 else 1.0) for s in q.ALL_STARS}}
    q.set_popularity(inv)
    t("R7 table inversée : 41-50 sortent de l'univers", all(not any(n > 40 for n in g) for g in q.impopular_universe()[0][:3000]))
    t("R7 table inversée : les 21 paires d'étoiles 1-7 passent en tête de l'univers", all(max(p) < 8 for p in q.star_universe(12)[:21]))
    try:
        q.set_popularity({"source": "x", "nums": {1: 1.0}, "stars": {}}); bad = False
    except ValueError:
        bad = True
    t("R7 table incomplète refusée", bad)
    q.set_popularity(None)
    t("R7 retour proxy", "proxy" in q.POP["source"] and q.impopular_universe()[0] == U_proxy)

    # --- R7 estimateur : recouvre des effets synthétiques connus
    rng7 = random.Random(11)
    rho_true = {n: 1 + 0.25 * math.sin(n) for n in q.ALL_NUMS}
    rho_true_s = {s: 1 + 0.2 * math.cos(s) for s in q.ALL_STARS}
    synth_draws, synth_prizes = [], {}
    d7 = date(2012, 1, 3)
    for i in range(900):
        ds = str(d7.fromordinal(d7.toordinal() + 3*i))
        nums = tuple(sorted(rng7.sample(q.ALL_NUMS, 5))); stars = tuple(sorted(rng7.sample(q.ALL_STARS, 2)))
        synth_draws.append((ds, nums, stars))
        bn = sum(P.SLOPE_NUMS * (rho_true[n] - 1) for n in nums)
        bs = sum(P.SLOPE_STARS * (rho_true_s[s] - 1) for s in stars)
        w2 = 1_000_000; w3 = w2 * math.exp(math.log(990/14190) + bn + rng7.gauss(0, 0.01))
        s1 = 1_000_000; s2 = s1 * math.exp(-1.0 + bs + rng7.gauss(0, 0.01))
        synth_prizes[ds] = {(2, 0): int(w2*0.5), (2, 1): int(w2*0.4), (2, 2): int(w2*0.1),
                            (3, 0): int(w3*0.5), (3, 1): int(w3*0.4), (3, 2): int(w3*0.1),
                            (1, 2): int(s2*0.7), (4, 2): int(s2*0.3), (4, 1): int(s1*0.2)}
        # ajuste les totaux à 1 étoile / 2 étoiles : s1 = (2,1)+(3,1)+(4,1), s2 = (2,2)+(3,2)+(1,2)+(4,2)
    fn = P.fit_numbers(synth_prizes, synth_draws, since="2011-05-10")
    t("R7 fit numéros : n points", fn is not None and fn["n_draws"] == 900)
    err = max(abs(fn["rho"][n] - rho_true[n]) for n in q.ALL_NUMS)
    t("R7 fit numéros : ρ recouvré à ±0,05", err < 0.05)
    t("R7 fit numéros : R² élevé sur synthétique", fn["r2"] > 0.9)
    t("R7 fit : trop peu de points → None", P.fit_numbers({k: v for k, v in list(synth_prizes.items())[:100]}, synth_draws) is None)
    t("R7 estimate : fichier absent, pas de table gelée → None (proxy)", P.estimate("/nonexistent.csv", synth_draws, gelee_path="/nonexistent.json") is None)

    # --- chantier 5 : repli sur la dernière table R7 gelée (et non plus sur le proxy UK)
    import json as _json, os as _os, tempfile as _tf
    gel = P.estimate("/nonexistent.csv", synth_draws)
    t("R7 repli : fichier de gagnants absent → table gelée du dépôt", gel is not None and gel["meta"].get("repli_gele") is True and "gelée" in gel["source"])
    t("R7 repli : table gelée complète (50 numéros, 12 étoiles)", gel is not None and sorted(gel["nums"]) == list(range(1, 51)) and sorted(gel["stars"]) == list(range(1, 13)))
    t("R7 repli : échantillon trop court → table gelée", P.estimate("/nonexistent.csv", synth_draws[:50]) is not None)
    with _tf.TemporaryDirectory() as _td:
        _bad = _os.path.join(_td, "g.json")
        open(_bad, "w").write("{pas du json")
        t("R7 repli : table gelée illisible → None (proxy en dernier recours)", P.charger_gelee(_bad) is None)
        open(_bad, "w").write(_json.dumps({"genere_avec_gagnants_jusqu_au": "2026-01-01", "nums": {"1": 1.0}, "stars": {"1": 1.0}}))
        t("R7 repli : table gelée incomplète → None", P.charger_gelee(_bad) is None)
        _g = P.geler(synth_prizes, synth_draws, None)
        t("R7 gel : table produite par geler() rechargeable à l'identique",
          _g is not None and (open(_bad, "w").write(_json.dumps(_g)) or True) and
          all(abs(P.charger_gelee(_bad)["nums"][n] - fn["rho"][n]) < 1e-4 for n in q.ALL_NUMS))
    t("R7 repli : table gelée acceptée par set_popularity", (q.set_popularity(gel), "gelée" in q.POP["source"])[1])
    q.set_popularity(None)

    # --- nombre de grilles
    for j, expected in [(17,0),(89.6,0),(99.9,0),(100,2),(130,2),(150,3),(199,3),(200,4),(250,4)]:   # v4.6 : rien sous 100 M€
        t(f"n_grids({j})={expected}", q.n_grids(j) == expected)

    # --- intégrité
    good = [("2026-01-02",(1,5,10,20,30),(2,5)), ("2026-01-06",(2,6,11,21,31),(3,6))]
    ok, alerts = q.integrity_check(good)
    t("intégrité mini-dataset", ok or (len(alerts)==1 and "profondeur" in alerts[0]))
    dup = good + [("2026-01-06",(2,6,11,21,31),(3,6))]
    t("doublon détecté", "dupliquées" in " ".join(q.integrity_check(dup)[1]))
    bad = [("2026-01-02",(1,5,10,20,51),(2,5))]
    t("numéro hors bornes détecté", any("invalides" in a for a in q.integrity_check(bad)[1]))

    # --- constantes
    t("P(>=1 match)=42.34%", abs(q.P_GE1_MATCH - 0.42336) < 0.001)
    t("baseline numéros=0.5", q.BASELINE == 0.5)
    pmf = q.hypergeom_pmf()
    t("pmf hypergéo somme 1", abs(sum(pmf) - 1) < 1e-12)
    t("pmf hypergéo espérance 0.5", abs(sum(k*p for k,p in enumerate(pmf)) - 0.5) < 1e-12)

    # --- C3 catalogue : Dirichlet retiré, 6 selectors
    t("6 selectors", len(q.SELECTORS) == 6)
    t("Dirichlet absent", not any("Dirichlet" in k for k in q.CATALOG))
    t("anti-partage est filter", q.CATALOG["Anti-partage"]["type"] == "filter")
    t("entropie est diagnostic", q.CATALOG["Entropie / chi2"]["type"] == "diagnostic")

    # --- C1 null exact + max-statistic
    null = q.null_distribution([(1000, 50, 5, 5)], 6, n_sim=400, seed=1)
    m_single = sum(null["single"])/len(null["single"])
    t("null single centrée ~0", abs(m_single) < 0.01)
    t("null max > null single (correction multiple)",
      null["max"][int(0.95*400)] > null["single"][int(0.95*400)])
    t("p-value edge nul ~0.5", 0.3 < q.p_value_from_null(0.0, null["single"]) < 0.7)
    t("p-value edge énorme -> plancher", q.p_value_from_null(1.0, null["max"]) <= 1/400)
    t("p-value edge très négatif -> 1", q.p_value_from_null(-1.0, null["max"]) > 0.99)

    # --- C1 : sur données synthétiques purement aléatoires, aucun modèle significatif (seed fixe)
    rng = random.Random(7)
    synth = []
    d0 = date(2016, 9, 27)
    for i in range(600):
        synth.append((str(d0.fromordinal(d0.toordinal()+3*i)),
                      tuple(sorted(rng.sample(q.ALL_NUMS, 5))), tuple(sorted(rng.sample(q.ALL_STARS, 2)))))
    bt, meta = q.backtest_all(synth, burn_in=100, step=4, n_sim=300, seed=3)
    t("données aléatoires : p_global non significatif", meta["p_global"] > 0.05)
    t("A1 : plus de consensus ni de porteur dans le module", not hasattr(q, "consensus_grid") and not hasattr(q, "rank_selectors") and not hasattr(q, "best_grid"))

    # --- C5 pool étoiles
    t("pool 9 avant 2011-05-10", q.star_pool("2011-05-06") == 9)
    t("pool 11 en 2011-05-10", q.star_pool("2011-05-10") == 11)
    t("pool 12 depuis 2016-09-27", q.star_pool("2016-09-27") == 12)
    t("baseline étoiles pool 12 = 1/3", abs(q.star_baseline(12) - 1/3) < 1e-12)
    t("s_lag pool 9 ne propose jamais >9", max(q.s_lag(synth[:50], 9)) == 9)
    pts, exc, pools = q.walk_forward_stars(q.s_freq, synth, burn_in=100, step=50)
    t("walk_forward_stars aligne points/pools", len(pts) == len(exc) == len(pools))

    # --- D3 étoiles par ère + sélection v3.8 sur données synthétiques
    era = q._era(synth, 12)
    t("D3 _era ne garde que le pool demandé", all(q.star_pool(d[0]) == 12 for d in era) and len(era) == len(synth))
    mixed = [("2010-01-01", (1,2,3,4,5), (1,2))] * 30 + synth
    t("D3 s_freq pool 12 ignore l'ère 9", q.s_freq(mixed, 12) == q.s_freq(synth, 12))
    t("D3 s_lag pool 12 ignore l'ère 9", q.s_lag(mixed, 12) == q.s_lag(synth, 12))
    # --- A1 tirage uniforme dans l'univers
    gl = q.draw_grids(20261107, 4)
    t("A1 draw_grids : 4 grilles", len(gl) == 4)
    t("A1 draw_grids : toutes dans l'univers", all(g in set(U) for g, _ in gl))
    t("A1 draw_grids : étoiles dans l'univers", all(st in set(SU) for _, st in gl))
    t("A1 draw_grids : recouvrement ≤ 2", all(q.overlap(a[0], b[0]) <= 2 for a in gl for b in gl if a is not b))
    t("A1 draw_grids : paires d'étoiles distinctes", len({st for _, st in gl}) == 4)
    t("A1 draw_grids : déterministe", q.draw_grids(20261107, 4) == gl)
    t("A1 draw_grids : autre seed → autre tirage", q.draw_grids(20261110, 4) != gl)
    t("A1 draw_grids : aucune pénalité de forme", all(q.shape_penalty(g) == 0 for g, _ in gl))

    # --- A2 nombre de grilles / plancher / budget
    t("A2 plancher relève 1 -> 3", q.n_grids(37.6, plancher=3) == 3)
    t("A2 plancher ne réduit jamais", q.n_grids(220, plancher=2) == 4)
    t("A2 plancher None toléré", q.n_grids(37.6, plancher=None) == 0)
    t("v4.6 seuil : la règle seule ne joue pas sous 100 M€", q.n_grids_regle(99.9) == 0 and q.n_grids_regle(100) == 2)
    t("v4.6 seuil : une demande explicite (plancher) joue quand même sous 100 M€", q.n_grids(46, plancher=1) == 1)
    t("v4.6 seuil : propre à l'EuroMillions, le Loto garde sa règle", __import__("qsc_games").LOTO.jackpot_min_meur is None
      and __import__("qsc_games").EUROMILLIONS.jackpot_min_meur == 100.0)
    t("A2 budget : reste 1 grille", q.n_grids(250, depense_annee=517.5) == 1)
    t("A2 budget atteint → 0 grille", q.n_grids(250, depense_annee=520.0) == 0)
    t("A2 budget dépassé → 0 grille", q.n_grids(100, depense_annee=600.0) == 0)
    t("A2 budget : 2 grilles à 100 M€ si reste ≥ 5 €", q.n_grids(100, depense_annee=515.0) == 2)
    t("A2 constantes", q.BUDGET_EUR == 520.0 and q.PRIX_GRILLE == 2.5 and q.PALIERS_MEUR == (100, 150, 200) and q.JACKPOT_MIN_MEUR == 100.0)

    # --- calendrier / seed
    t("next_draw vendredi 2026-09-04 -> lui-même", q.next_draw_date(date(2026,9,4)) == date(2026,9,4))
    t("next_draw samedi 2026-09-05 -> mardi 08", q.next_draw_date(date(2026,9,5)) == date(2026,9,8))
    t("seed 2026-09-08 -> 20260908", q.seed_from_draw_date("2026-09-08") == 20260908)

    # --- checklist
    fp = {"n": 1968}
    html = q.DISCLAIMER + q.EQUIVALENCE + " 1968 seed 20260908"
    chat = q.DISCLAIMER + " ... " + q.DISCLAIMER
    t("checklist passe", q.checklist(html, chat, fp, 20260908)[0])
    t("checklist bloque lexique interdit", not q.checklist(html + " numéro gagnant", chat, fp, 20260908)[0])

    # --- budget commun EuroMillions + Loto (07/11/2026)
    import os, tempfile, run_qsc as RQ
    with tempfile.TemporaryDirectory() as td:
        pl = os.path.join(td, "registre.csv")
        with open(pl, "w", encoding="utf-8") as f:
            f.write("run_date;draw_date;grid\n2026-10-12;2026-10-14;1\n2026-11-02;2026-11-04;1\n2025-12-27;2025-12-27;1\n")
        t("budget commun : dépense Loto de l'année", abs(RQ.depense_autre_jeu(pl, 2026, 2.20) - 4.40) < 1e-9)
        t("budget commun : autre année ignorée", abs(RQ.depense_autre_jeu(pl, 2025, 2.20) - 2.20) < 1e-9)
        t("budget commun : registre Loto absent = 0 €", RQ.depense_autre_jeu(os.path.join(td, "nope.csv"), 2026, 2.20) == 0.0)
    rows_b = [{"draw_date": "2026-11-04", "match_nums": "1", "match_stars": "0", "gain_eur": "", "rang": "", "gagnants_rang": "", "gagnants_attendus_rang": ""}]
    cb = RQ.cumul(rows_b, 2026, autre_depense=100.0)
    t("budget commun : cumul = EuroMillions + Loto", cb["depense_annee_eur"] == 102.5 and cb["depense_autres_jeux_eur"] == 100.0
      and cb["depense_euromillions_annee_eur"] == 2.5)
    t("budget commun : cumul sans autre jeu inchangé", RQ.cumul(rows_b, 2026)["depense_annee_eur"] == 2.5)
    t("budget commun : le Loto réduit les grilles restantes", q.n_grids(150, depense_annee=517.5 + 0.0) == 1
      and q.n_grids(150, depense_annee=RQ.cumul(rows_b, 2026, autre_depense=517.5)["depense_annee_eur"]) == 0)


    # --- v4.5 : chiffres affichés (audit du 05/12/2026)
    t("v4.5 ventes prévues : vendredi 130 M€ ≈ 35 M de grilles", 33e6 < RQ.ventes_prevues(130, 4) < 37e6)
    t("v4.5 ventes prévues : mardi 17 M€ ≈ 17 M de grilles", 15e6 < RQ.ventes_prevues(17, 1) < 18e6)
    t("v4.5 ventes prévues : croissantes avec le jackpot, plus fortes le vendredi",
      RQ.ventes_prevues(200, 1) > RQ.ventes_prevues(100, 1) and RQ.ventes_prevues(100, 4) > RQ.ventes_prevues(100, 1))
    q.set_popularity(None)
    g_bas = (41, 43, 44, 46, 48)
    t("v4.5 popularité mesurée : plancher appliqué aux numéros", abs(q.popularite_mesuree(g_bas) - q.PLANCHER_POP_NUMS) < 1e-12
      and q.relative_popularity(g_bas) < q.PLANCHER_POP_NUMS)
    t("v4.5 popularité mesurée : au-dessus du plancher, produit inchangé",
      abs(q.popularite_mesuree((3, 7, 12, 19, 27)) - q.relative_popularity((3, 7, 12, 19, 27))) < 1e-12)
    t("v4.5 popularité mesurée : paire d'étoiles directe prioritaire",
      abs(q.popularite_mesuree(g_bas, (10, 12), {(10, 12): 0.732}) - q.PLANCHER_POP_NUMS * 0.732) < 1e-12)
    t("v4.5 popularité mesurée : repli sur le produit des étoiles",
      abs(q.popularite_mesuree(g_bas, (12, 10)) - q.PLANCHER_POP_NUMS * q.star_popularity(10) * q.star_popularity(12)) < 1e-12)
    pz_d, dr_d = {}, []
    paires66 = list(itertools.combinations(range(1, 13), 2))
    for i in range(3 * 66):
        d_ = date.fromordinal(date(2017, 1, 3).toordinal() + i).isoformat()
        pa = paires66[i % 66]; dr_d.append((d_, (1, 2, 3, 4, 5), pa))
        deux = 20000 if 12 not in pa else 10000          # les paires contenant le 12 sont deux fois moins jouées
        pz_d[d_] = {(2, 0): 900000, (2, 1): 400000, (2, 2): deux}
    pdm = P.paires_etoiles_directes(pz_d, dr_d, 12, q.star_pool)
    t("v4.5 étoiles directes : 66 paires, moyenne 1", len(pdm) == 66 and abs(sum(pdm.values()) / 66 - 1) < 1e-9)
    t("v4.5 étoiles directes : une paire moins jouée ressort plus basse", 0.45 < pdm[(11, 12)] / pdm[(1, 2)] < 0.55)
    t("v4.5 étoiles directes : historique incomplet → {} (repli sur le produit)", P.paires_etoiles_directes(pz_d, dr_d[:100], 12, q.star_pool) == {})
    rng5 = random.Random(5)
    faux = [("x", tuple(sorted(rng5.sample(range(1, 51), 5))), (1, 2)) for _ in range(2000)]
    c_, p_ = q.chi2_uniformity(faux)
    brut = sum((sum(1 for _, n_, _ in faux if x in n_) - 200) ** 2 / 200 for x in range(1, 51))
    t("v4.5 χ² : facteur 49/45 du tirage sans remise appliqué", abs(c_ - brut * 49 / 45) < 1e-9 and 0 <= p_ <= 1)
    t("v4.5 lexique : « numéros chauds » bloqué", not q.checklist(html + " numéros chauds", chat, fp, 20260908)[0])
    t("v4.5 lexique : l'alerte « dataset en retard » reste permise", q.checklist(html + " dataset en retard de 2 tirage(s)", chat, fp, 20260908)[0])

    # ---- v4.1 : fiabilité du run (revue du 11/11/2026)
    bloc = lambda montant, d, cle: ('{\\"gameExternalId\\":\\"x\\",\\"formattedDate\\":\\"Vendredi\\",\\"amount\\":\\"%s millions €\\",'
                                    '\\"type\\":\\"1\\",\\"%s\\":false,\\"prefix\\":\\"Minimum\\",\\"date\\":\\"%sT21:45:00.000+01:00\\"}' % (montant, cle, d))
    page = "<html>13 Millions d'Euros à gagner " + bloc(13, "2026-11-13", "lotoType") + bloc(17, "2026-11-13", "megaJackpot") + "</html>"
    t("fdj : lit le bloc EuroMillions, pas la bannière d'un autre jeu", RQ.parse_jackpot_fdj(page, "2026-11-13") == (17.0, "ok"))
    v, why = RQ.parse_jackpot_fdj(page, "2026-11-17")
    t("fdj : annonce d'un autre tirage refusée, avec la raison", v is None and "2026-11-13" in why)
    v, why = RQ.parse_jackpot_fdj("<html>rien</html>", "2026-11-13")
    t("fdj : page lue mais illisible ≠ page inaccessible", v is None and "introuvable" in why)
    t("fdj : ancien motif encore accepté en secours", RQ.parse_jackpot_fdj("130 Millions d'euros à gagner", "2026-11-06")[0] == 130.0)
    t("fraîcheur : dataset à jour = 0 tirage de retard", RQ.retard_dataset("2026-11-10", date(2026, 11, 13)) == 0)
    t("fraîcheur : cas du 10/11/2026 (dernier connu 03/11) = 1 tirage de retard", RQ.retard_dataset("2026-11-03", date(2026, 11, 10)) == 1)
    t("fraîcheur : deux tirages de retard", RQ.retard_dataset("2026-11-03", date(2026, 11, 13)) == 2)
    meta = {"last_draw": {"date": "2026-11-03", "has_winner": False, "jackpot_eur": 98790357}}
    jp1 = RQ.estimate_jackpot(meta, None, use_fdj=False, draw_iso="2026-11-10", retard=1)
    t("jackpot : estimation sur dataset en retard marquée périmée", jp1["source"] == "estimation périmée" and jp1["fiable"] is False)
    t("jackpot : estimation sur dataset à jour inchangée", RQ.estimate_jackpot(meta, None, use_fdj=False, draw_iso="2026-11-06", retard=0)["source"] == "estimation")
    t("jackpot : montant fourni prioritaire", RQ.estimate_jackpot(meta, 141, use_fdj=False, retard=1)["meur"] == 141.0)
    base = {"run_date": "2026-11-10", "draw_date": "2026-11-10", "grid": 1, "nums": "8-31-37-41-48", "stars": "6-12",
            "real_nums": "", "real_stars": "", "match_nums": "", "match_stars": "", "rang": "", "gain_eur": "",
            "gagnants_rang": "", "gagnants_attendus_rang": ""}
    tirage = [("2026-11-10", (15, 18, 31, 37, 41), (1, 5))]
    W = {(2, 0): 900000, (2, 1): 400000, (1, 2): 140000, (3, 0): 72258}
    r1 = [dict(base)]
    d1 = RQ.reconcile(r1, tirage, {}, {})
    t("rapprochement : numéros connus, rapports pas encore → rang en attente", r1[0]["match_nums"] == "3" and r1[0]["rang"] == "" and len(d1) == 1)
    d2 = RQ.reconcile(r1, tirage, {"2026-11-10": W}, {})
    t("rapprochement : rang atteint sans montant → pas soldé à 0 €", r1[0]["rang"] == "" and d2 == [])
    d3 = RQ.reconcile(r1, tirage, {"2026-11-10": W}, {"2026-11-10": {(3, 0): 10.5}})
    t("rapprochement : gain arrivé après coup annoncé au run suivant", len(d3) == 1 and d3[0]["rang"] == 10 and d3[0]["gain_eur"] == 10.5)
    r2 = [dict(base)]
    d4 = RQ.reconcile(r2, tirage, {"2026-11-10": W}, {"2026-11-10": {(3, 0): 10.5}})
    t("rapprochement : tout connu d'un coup → une seule ligne annoncée", len(d4) == 1 and r2[0]["gain_eur"] == 10.5)

    # --- v4.4 : ventes par le fonds de gains (audit du 05/12/2026)
    Wf = {(2, 0): 1661836, (2, 1): 727998, (1, 2): 160155, (3, 0): 109811, (3, 1): 48690, (2, 2): 30065, (3, 2): 1949, (4, 0): 2359}
    Mf = {(2, 0): 4.2, (2, 1): 5.9, (1, 2): 8.6, (3, 0): 10.3, (3, 1): 12.5, (2, 2): 18.2, (3, 2): 80.1, (4, 0): 46.5}
    nf = RQ.ventes_par_fonds(Wf, Mf)
    t("v4.4 ventes par le fonds : tirage du 04/12/2026 ≈ 37 M de grilles", 35e6 < nf < 39e6)
    t("v4.4 le fonds ne dépend pas de la popularité : moitié moins de gagnants payés le double = mêmes ventes",
      abs(RQ.ventes_par_fonds({k: v // 2 for k, v in Wf.items()}, {k: 2 * v for k, v in Mf.items()}) / nf - 1) < 1e-4)
    t("v4.4 montant manquant → None", RQ.ventes_par_fonds(Wf, {k: v for k, v in Mf.items() if k != (4, 0)}) is None)
    t("v4.4 sans montants → repli sur l'ancienne estimation", RQ.ventes_estimees(Wf) == RQ.ventes_par_gagnants(Wf))
    t("v4.4 avec montants → fonds", RQ.ventes_estimees(Wf, Mf) == nf)
    r3 = [dict(base, draw_date="2026-12-04", nums="2-10-30-41-45", stars="1-2")]
    RQ.reconcile(r3, [("2026-12-04", (2, 10, 16, 36, 50), (9, 10))], {"2026-12-04": Wf}, {"2026-12-04": Mf})
    t("v4.4 rapprochement : gagnants attendus calculés sur les ventes du fonds",
      r3[0]["rang"] == 13 and abs(float(r3[0]["gagnants_attendus_rang"]) - nf * RQ.p_rank(2, 0)) < 0.06)
    r4 = [dict(r3[0], gagnants_attendus_rang="1.0")]
    RQ.reconcile(r4, [("2026-12-04", (2, 10, 16, 36, 50), (9, 10))], {"2026-12-04": Wf}, {"2026-12-04": Mf})
    t("v4.4 ligne déjà rapprochée : gagnants attendus recalculés par le fonds", r4[0]["gagnants_attendus_rang"] == r3[0]["gagnants_attendus_rang"])
    r5 = [dict(r3[0], gagnants_attendus_rang="123.0")]
    RQ.reconcile(r5, [("2026-12-04", (2, 10, 16, 36, 50), (9, 10))], {"2026-12-04": Wf}, {})
    t("v4.4 sans montants, une ligne déjà rapprochée n'est pas touchée", r5[0]["gagnants_attendus_rang"] == "123.0")

    # --- v4.2 : repli FDJ de update_master (rangs, gagnants Europe, montants, format API)
    import update_master as UM
    row = {"date_de_tirage": "10/11/2026", "boule_1": "15", "boule_2": "18", "boule_3": "37", "boule_4": "41",
           "boule_5": "31", "etoile_1": "1", "etoile_2": "5"}
    for k, (w, r) in {1: (1, "141899445,00"), 2: (2, "369732,70"), 3: (3, "57608,40"), 4: (32, "1682,20"),
                      5: (733, "135,20"), 6: (1479, "70,80"), 7: (1541, "47,80"), 8: (23501, "15,60"),
                      9: (32343, "12,70"), 10: (72258, "10,50"), 11: (130007, "7,10"),
                      12: (488308, "5,90"), 13: (1091588, "4,30")}.items():
        row[f"nombre_de_gagnant_au_rang{k}_Euro_Millions_en_europe"] = str(w)
        row[f"rapport_du_rang{k}_Euro_Millions"] = r
    it = UM.fdj_rows_to_items([row, {"date_de_tirage": "illisible"}])[2026][0]
    pz = {(p["matched_numbers"], p["matched_stars"]): p for p in it["prizes"]}
    t("FDJ : tirage converti au format API (numéros triés, étoiles)", it["date"] == "2026-11-10" and it["numbers"] == ["15", "18", "31", "37", "41"] and it["stars"] == ["1", "5"])
    t("FDJ : jackpot 5+2 gagné, montant en euros", it["has_winner"] and pz[(5, 2)]["winners"] == 1 and pz[(5, 2)]["prize"] == 141899445.0)
    t("FDJ : rang 7 = 4 numéros sans étoile (Europe)", pz[(4, 0)]["winners"] == 1541 and pz[(4, 0)]["prize"] == 47.8)
    t("FDJ : rang 13 = 2 numéros sans étoile", pz[(2, 0)]["winners"] == 1091588)
    t("FDJ : les 13 rangs sont couverts", len(pz) == 13)
    t("FDJ : gagnants au format attendu par popularité", len(P.prizes_from_api_item(it)) == 13)

    # --- v4.3 : données périmées (l'API répond sans erreur mais en retard) → complément FDJ, cache fusionné
    import json, shutil
    t("v4.3 dernier tirage attendu : mercredi 02/12 → mardi 01/12", UM.dernier_tirage_attendu(date(2026, 12, 2)) == "2026-12-01")
    t("v4.3 dernier tirage attendu : vendredi 04/12 (jour de tirage) → mardi 01/12", UM.dernier_tirage_attendu(date(2026, 12, 4)) == "2026-12-01")
    t("v4.3 dernier tirage attendu : samedi 05/12 → vendredi 04/12", UM.dernier_tirage_attendu(date(2026, 12, 5)) == "2026-12-04")
    def fdj_item(d_fr, boules, etoiles):
        r = dict(row); r["date_de_tirage"] = d_fr
        for i, b in enumerate(boules, 1): r[f"boule_{i}"] = str(b)
        r["etoile_1"], r["etoile_2"] = str(etoiles[0]), str(etoiles[1])
        return UM.fdj_rows_to_items([r])[2026][0]
    ici = os.path.dirname(os.path.abspath(__file__))
    gold = os.path.join(ici, "tests", "golden", "data")
    dernier_gold = q.load_master(os.path.join(gold, "euromillions_MASTER.csv"))[-1][0]
    d1 = date.fromisoformat(dernier_gold)
    suivants = []
    while len(suivants) < 2:
        d1 = date.fromordinal(d1.toordinal() + 1)
        if d1.weekday() in (1, 4): suivants.append(d1)
    fr = lambda d: f"{d.day:02d}/{d.month:02d}/{d.year}"
    nouveaux = [fdj_item(fr(suivants[0]), (2, 10, 16, 36, 50), (9, 10)), fdj_item(fr(suivants[1]), (4, 11, 23, 37, 49), (2, 7))]
    ancien = fdj_item("06/01/2026", (1, 2, 3, 4, 5), (1, 2))        # tirage ancien, déjà en cache
    appels = {"fdj": 0}
    def faux_fdj():
        appels["fdj"] += 1
        return {suivants[0].year: nouveaux}
    vrai_fetch, vrai_fdj, vraie_pause = UM.fetch_year, UM.fetch_fdj, UM.PAUSE_API
    try:
        UM.PAUSE_API = 0
        UM.fetch_fdj = faux_fdj
        UM.fetch_year = lambda year: []                              # l'API répond sans erreur, sans rien de neuf
        with tempfile.TemporaryDirectory() as td:
            csvp, prp, outp = os.path.join(td, "m.csv"), os.path.join(td, "p.csv"), os.path.join(td, "out")
            shutil.copy(os.path.join(gold, "euromillions_MASTER.csv"), csvp)
            shutil.copy(os.path.join(gold, "euromillions_PRIZES.csv"), prp)
            os.makedirs(os.path.join(outp, "api_cache"))
            cache = os.path.join(outp, "api_cache", f"{suivants[0].year}.json")
            json.dump([ancien], open(cache, "w", encoding="utf-8"))
            lendemain = date.fromordinal(suivants[1].toordinal() + 1)
            UM.main(today=lendemain, argv=["--csv", csvp, "--prizes", prp, "--out", outp])
            apres = q.load_master(csvp)
            meta = json.load(open(os.path.join(outp, "api_meta.json"), encoding="utf-8"))
            en_cache = {it["date"] for it in json.load(open(cache, encoding="utf-8"))}
            t("v4.3 API périmée sans erreur → le complément FDJ est appelé", appels["fdj"] == 1)
            t("v4.3 les tirages manquants sont ajoutés au CSV", apres[-1][0] == suivants[1].isoformat() and apres[-1][1] == (4, 11, 23, 37, 49))
            t("v4.3 les gagnants par rang suivent", suivants[1].isoformat() in P.load_prizes(prp))
            t("v4.3 méta : à jour, retard d'origine tracé", meta["a_jour"] is True and meta["perime_apres_api"] == dernier_gold
              and meta["last_draw"]["date"] == suivants[1].isoformat())
            t("v4.3 cache fusionné : l'ancien tirage n'est pas effacé", "2026-01-06" in en_cache and suivants[1].isoformat() in en_cache)
            UM.main(today=lendemain, argv=["--csv", csvp, "--prizes", prp, "--out", outp])
            t("v4.3 dataset à jour → FDJ n'est pas rappelé", appels["fdj"] == 1)
            UM.fetch_fdj = lambda: (_ for _ in ()).throw(OSError("réseau"))
            shutil.copy(os.path.join(gold, "euromillions_MASTER.csv"), csvp)
            UM.main(today=lendemain, argv=["--csv", csvp, "--prizes", prp, "--out", outp])
            meta2 = json.load(open(os.path.join(outp, "api_meta.json"), encoding="utf-8"))
            t("v4.3 FDJ injoignable → pas d'exception, retard signalé", meta2["a_jour"] is False and q.load_master(csvp)[-1][0] == dernier_gold)
    finally:
        UM.fetch_year, UM.fetch_fdj, UM.PAUSE_API = vrai_fetch, vrai_fdj, vraie_pause

    passed = sum(1 for _, ok in T if ok)
    for name, ok in T:
        print(("PASS" if ok else "FAIL"), name)
    print(f"\n{passed}/{len(T)} tests OK")
    return passed == len(T)

if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
