import sys;sys.path.insert(0,'.')
from common import *
rows=load();use=[r for r in rows if r["w2"]>=10000 and r["w3"]>=500]
W2=np.array([r["w2"] for r in use],float);W5=np.array([r["w5"] for r in use],float);yrs=np.array([r["year"] for r in use])
U52=1/(math.comb(5,2)*math.comb(45,3))
ok=yrs>=2012
mot={}
for i,r in enumerate(use):
    s=r["nums"]
    mot[i]=dict(le31=all(n<=31 for n in s),consec=any(s[j+1]-s[j]==1 for j in range(4)),high4=sum(n>31 for n in s)>=4,
                allhigh=all(n>=32 for n in s),run3=any(s[j+2]-s[j]==2 for j in range(3)),
                evenodd=len({n%2 for n in s})==1)
rng=np.random.default_rng(5)
def boot(ix,exp5):
    v=[W5[ix][j].sum()/exp5[ix][j].sum() for j in (rng.integers(0,len(ix),len(ix)) for _ in range(1500))]
    return np.percentile(v,[2.5,97.5])
for f,fn in ((0.0,"P5_f0.npy"),(0.7,"P5_f07.npy")):
    P5=np.load(fn);exp5=P5*W2
    print("=== f=%.1f (ρ fitted leave-one-year-out)"%f)
    rel=P5/U52;order=np.where(ok)[0][np.argsort(rel[ok])]
    for q in (0.05,0.10,0.20,0.30):
        ix=order[:int(q*len(order))];c=W5[ix].sum()/exp5[ix].sum()
        print("  bottom %2d%% (n=%d): pred ratio %.3f obs/pred %.3f [%.3f, %.3f] -> obs ratio %.3f"%(q*100,len(ix),rel[ix].mean(),c,*boot(ix,exp5),c*rel[ix].mean()))
    for k in ("le31","consec","high4","allhigh","run3","evenodd"):
        for lab,sel in (("all",ok),("2012-18",ok&(yrs<2019)),("2019-26",ok&(yrs>=2019))):
            ix=np.array([i for i in range(len(use)) if sel[i] and mot[i][k]])
            if len(ix)<15: continue
            c=W5[ix].sum()/exp5[ix].sum();print("  %-8s %-8s n=%4d obs/pred %.3f [%.3f, %.3f]"%(k,lab,len(ix),c,*boot(ix,exp5)))
