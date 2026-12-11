import sys,itertools;sys.path.insert(0,'.')
from common import *
rows=load()
P2=10*14190/math.comb(50,5); G=139838160
tot=0;pred=0
for r in rows: tot+=r["W"].get((5,2),0); pred+=r["w2"]/P2/G
print("jackpot winners observed (W5_2) over %d draws: %d ; predicted by N=W2/0.0670 and mean pop 1: %.1f ; ratio %.3f +- %.3f"%(len(rows),tot,pred,tot/pred,math.sqrt(tot)/pred))
# by period: pool 11 vs pool 12; by year
for lo,hi in (("2011","2016-09-27"),("2016-09-27","2027")):
    o=sum(r["W"].get((5,2),0) for r in rows if lo<=r["date"]<hi);p=sum(r["w2"]/P2/G for r in rows if lo<=r["date"]<hi)
    G2=G*(66/55) if lo<"2016" else G   # pool 11: 55 pairs, G = C(50,5)*55
    if lo<"2016": 
        G2=math.comb(50,5)*55; p=sum(r["w2"]/P2/G2 for r in rows if lo<=r["date"]<hi)
    print(lo,hi,"obs",o,"pred %.1f"%p,"ratio %.3f +- %.3f"%(o/p,math.sqrt(o)/p))
# by 4-quantile of W2 (sales)
w2=np.array([r["w2"] for r in rows]);
r12=[r for r in rows if r["date"]>="2016-09-27"]
w2=np.array([r["w2"] for r in r12]);q=np.quantile(w2,[0,.25,.5,.75,1])
for i in range(4):
    sel=[r for r in r12 if q[i]<=r["w2"]<=q[i+1]]
    o=sum(r["W"].get((5,2),0) for r in sel);p=sum(r["w2"]/P2/G for r in sel)
    print("W2 quartile %d (N~%.0fM): obs %d pred %.1f ratio %.3f +- %.3f"%(i+1,np.median([r["w2"] for r in sel])/P2/1e6,o,p,o/p,math.sqrt(o)/p))
# conditional independence of stars and numbers at rank 5: share W5_2/W5 vs pair pop
tab=json.load(open(R+"output/popularite.json"));rho=np.array([tab["nums"][str(n)] for n in range(1,51)])
e=ek(rho,[r["nums"] for r in rows]);pn=e[5]/e[2]/(1/(10*14190))  # rel predicted ratio
def pp(r):
    W=r["W"];n=[sum(W.get((k,s),0) for k in (2,3,4,5)) for s in (0,1,2)];return n[2]/sum(n)
idx=[i for i,r in enumerate(rows) if r["date"]>="2016-09-27"]
pn12=pn[idx]; ter=np.array_split(np.argsort(pn12),3)
for name,tt in zip(("low-pop numbers tercile","mid","high-pop numbers tercile"),ter):
    o=0;p=0;v=0
    for t in tt:
        r=rows[idx[t]];w5=sum(v_ for (n,s),v_ in r["W"].items() if n==5);w52=r["W"].get((5,2),0);pt=pp(r)
        o+=w52;p+=w5*pt;v+=w5*pt*(1-pt)
    print(name,"W5_2 obs %d vs W5*pairshare(from >=2-number grids) %.1f ; ratio %.3f +- %.3f"%(o,p,o/p,math.sqrt(v)/p))
# deeper: low-pop quintile
q5=np.argsort(pn12)[:len(pn12)//5];o=0;p=0;v=0
for t in q5:
    r=rows[idx[t]];w5=sum(v_ for (n,s),v_ in r["W"].items() if n==5);pt=pp(r);o+=r["W"].get((5,2),0);p+=w5*pt;v+=w5*pt*(1-pt)
print("lowest quintile: obs %d pred %.1f ratio %.3f +- %.3f"%(o,p,o/p,math.sqrt(v)/p))
