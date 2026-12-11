import sys;sys.path.insert(0,'.')
from common import *
import csv
rows=load();P2=10*14190/math.comb(50,5)
# rollover count: need all draws sorted incl. those without w2_0 : use PRIZES directly
allr=[]
for r in csv.DictReader(open(R+"euromillions_PRIZES.csv"),delimiter=";"):
    w=r["w5_2"];allr.append((r["date"],int(float(w)) if w!="" else None))
allr.sort();roll={};c=0
for d,w in allr:
    roll[d]=c
    if w is None: continue
    c=0 if w>0 else c+1
N={r["date"]:r["w2"]/P2 for r in rows}
import statistics as st
for y in (2019,2022,2024,2026):
    v=[N[d] for d in N if d[:4]==str(y)];print(y,"median N %.1fM min %.1f max %.1f n=%d"%(st.median(v)/1e6,min(v)/1e6,max(v)/1e6,len(v)))
v=[(roll[d],N[d]) for d in N if d>="2020-01-01"]
for lo,hi in((0,1),(1,4),(4,8),(8,12),(12,99)):
    s=[n for k,n in v if lo<=k<hi];print("rolls %d-%d: n=%d median N %.1fM"%(lo,hi-1,len(s),st.median(s)/1e6) if s else "none")
# jackpot winners test for rolls>=8 (high jackpots) , pool 12
sel=[r for r in rows if r["date"]>="2016-09-27" and roll[r["date"]]>=8]
o=sum(r["W"].get((5,2),0) for r in sel);p=sum(r["w2"]/P2/139838160 for r in sel)
print("draws with >=8 rollovers: n=%d obs jackpot winners %d pred %.1f ratio %.2f +- %.2f"%(len(sel),o,p,o/p,math.sqrt(max(o,1))/p))
