import sys,time; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
import qsc_euromillions as q, random, math, statistics
draws=q.load_master("/tmp/claude-0/s/051607016442/scratchpad/audit_wt/euromillions_MASTER.csv")
print(len(draws), q.BASELINE)
t=time.time()
for name in q.SELECTORS:
    t0=time.time(); pts=q.walk_forward(q.CATALOG[name]["fn"],draws,150,5); print(name,len(pts),round(sum(pts)/len(pts)-q.BASELINE,4),round(time.time()-t0,1),"s (step5)")
