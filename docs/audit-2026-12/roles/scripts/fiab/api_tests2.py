import sys, json, urllib.error
sys.argv=[sys.argv[0]]
exec(open("api_tests.py").read().split('if __name__')[0])
cache=json.load(open(SRC+"/output/api_cache/2026.json"))
# 1) dates décalées : le 08/12 arrive daté 09/12 (mercredi), puis l'API se corrige
d=run("shift_plus1", cache+[item("2026-12-09",[3,11,20,33,47],[2,7])])
import subprocess
print("   -> run_qsc sur ce master (retard calculé) :")
r=subprocess.run(["python3","run_qsc.py","--no-fdj","--today","2026-12-11","--jackpot","120","--out","output"],cwd=d,capture_output=True,text=True)
import json as J
L=J.load(open(d+"/output/latest.json")); print("   retard_tirages",L['dataset']['retard_tirages'],"| rapproche",[ (x['draw_date'],x['grid']) for x in L['registre']['rapproche']],"| alertes",L['dataset']['alertes'])
# les grilles du 08/12 restent-elles sans résultat ?
reg=open(d+"/output/registre.csv").read().splitlines(); print("   registre 08/12 :",[l[:90] for l in reg if l.startswith("2026-12-08;2026-12-08")][:1], "match_nums col:", [l.split(';')[10] for l in reg if l.startswith("2026-12-08;2026-12-08")])
# puis l'API corrige : les deux dates cohabitent ?
import shutil
os=__import__("os"); 
sys.path.insert(0,d)
for m in ("update_master","popularite","qsc_euromillions","qsc_core","qsc_games"): sys.modules.pop(m,None)
os.chdir(d)
import update_master as U; U.time.sleep=lambda s:None
U.fetch_year=lambda y,retries=4: cache+[good]; U.fetch_fdj=lambda retries=3:(_ for _ in ()).throw(urllib.error.URLError("x"))
import io, contextlib
o=io.StringIO()
with contextlib.redirect_stdout(o): U.main(date(2026,12,11),["--out","output"])
print("   après correction API :", o.getvalue().strip().replace("\n"," // ")[:250]); print("   master tail:", open("euromillions_MASTER.csv").read().strip().split("\n")[-3:])
sys.path.remove(d)
# 2) repli FDJ réel : API morte, FDJ répond
fdj={2026: cache+[good]}
print(); run("fdj_ok", urllib.error.URLError("api down"), fdj=fdj)
# 3) API figée + complément FDJ
print(); run("stale_fdj", cache, fdj=fdj)
# 4) changement d'année : API 2026 ok, 2027 vide
print(); run("year", lambda y: (cache+[good]) if y==2026 else [], today="2027-01-02")
