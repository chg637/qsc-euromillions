from datetime import date
import sys, os, json, shutil, io, contextlib, copy, urllib.error, tempfile
SRC="/tmp/claude-0/s/051607016442/scratchpad/rapports/fiab/base"
def fresh(tag):
    d=f"/tmp/claude-0/s/051607016442/scratchpad/rapports/fiab/api_{tag}"
    shutil.rmtree(d,ignore_errors=True); shutil.copytree(SRC,d,ignore=shutil.ignore_patterns(".git","history","latest.html"))
    return d
def item(date,nums,stars,winner=False,jp=0.0,w=None):
    prizes=[{"matched_numbers":n,"matched_stars":s,"prize":(jp if (n,s)==(5,2) else 10.0),"winners":(1 if (n,s)==(5,2) and winner else 50000 if (n,s) in((2,0),(3,0),(2,1)) else 100)} for n,s in
      [(5,2),(5,1),(5,0),(4,2),(4,1),(3,2),(4,0),(2,2),(3,1),(3,0),(1,2),(2,1),(2,0)]]
    return {"date":date,"numbers":[str(x) for x in nums],"stars":[str(x) for x in stars],"has_winner":winner,"prizes":prizes}
def run(tag, api, fdj=None, today="2026-12-11", extra=()):
    d=fresh(tag); os.chdir(d); sys.path.insert(0,d)
    for m in ("update_master","popularite","qsc_euromillions","qsc_core","qsc_games"): sys.modules.pop(m,None)
    import update_master as U
    U.time.sleep=lambda s:None
    def fy(year,retries=4):
        r=api(year) if callable(api) else api
        if isinstance(r,Exception): raise r
        return r
    U.fetch_year=fy
    def ff(retries=3):
        if fdj is None: raise urllib.error.URLError("fdj down")
        return fdj() if callable(fdj) else fdj
    U.fetch_fdj=ff
    out,err=io.StringIO(),io.StringIO(); rc=0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            U.main(date.fromisoformat(today), ["--out","output",*extra]) if False else U.main(__import__("datetime").date.fromisoformat(today), ["--out","output",*extra])
    except SystemExit as e: rc=e.code
    except Exception as e: rc=f"EXC {type(e).__name__}: {str(e)[:100]}"
    sys.path.remove(d)
    m=open("euromillions_MASTER.csv").read().strip().split("\n")
    print(f"[{tag}] rc={rc} | master last={m[-2:]} n={len(m)-1}")
    print("   stdout:", out.getvalue().strip().replace("\n"," // ")[:300])
    print("   stderr:", err.getvalue().strip().replace("\n"," // ")[:400])
    return d
good=item("2026-12-08",[3,11,20,33,47],[2,7])
good2=item("2026-12-05",[3,11,20,33,47],[2,7])
if __name__=="__main__":
    which=sys.argv[1:]
    cache=json.load(open(SRC+"/output/api_cache/2026.json"))
    T={}
    T["ok"]=lambda: run("ok", cache+[good])
    T["down"]=lambda: run("down", urllib.error.URLError("timeout"))
    T["stale"]=lambda: run("stale", cache)                     # API sans erreur mais figée
    T["schema_dict"]=lambda: run("schema_dict", {"error":"rate limited","status":429})
    T["schema_keys"]=lambda: run("schema_keys", [{"draw_date":"2026-12-08","balls":[1,2,3,4,5],"lucky":[1,2]}])
    T["dup"]=lambda: run("dup", cache+[good, item("2026-12-08",[4,12,21,34,48],[3,8])])
    T["shift"]=lambda: run("shift", cache+[good2])
    T["badnum"]=lambda: run("badnum", cache+[item("2026-12-08",[3,11,20,33,51],[2,7])])
    T["fourn"]=lambda: run("fourn", cache+[item("2026-12-08",[3,11,20,33],[2,7])])
    T["empty"]=lambda: run("empty", [])
    for k in (which or T): print(); T[k]()
