import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt/tools")
import numpy as np, math
import validation_r7 as V, popularite as P
draws,prizes,rows=V.load()
X=V.xmat(rows); y=V.yvec(rows); yrs=np.array([r["year"] for r in rows])
w5=np.array([r["w5"] for r in rows],float); w2=np.array([r["w2"] for r in rows],float)
nums=[r["nums"] for r in rows]
UNIF=V.UNIF_R52
def fit_ab(Xt,yt):
    A=np.hstack([np.ones((len(yt),1)),Xt]); Pn=np.eye(51)*1e-6; Pn[0,0]=0
    be=np.linalg.solve(A.T@A+Pn,A.T@yt); b=be[1:]-be[1:].mean(); a=be[0]+5*be[1:].mean()
    return a,b
def run(idx):
    # idx: indices (with repetition), analysis on resampled set, expanding window by year
    Y=[];B=[];Y0=[];pred=[];o5=[];n2=[]
    for Yr in range(2014,2027):
        tr=idx[yrs[idx]<Yr]; te=idx[yrs[idx]==Yr]
        if len(te)==0: continue
        a,b=fit_ab(X[tr],y[tr]); y0=y[tr].mean()
        Y+=list(y[te]); B+=list(X[te]@b); Y0+=[y0]*len(te)
        rho=1+b/P.SLOPE_NUMS; rho=np.maximum(rho,0.3)
        _,r52=V.exact_stats(rho,[nums[i] for i in te]); pred+=list(r52); o5+=list(w5[te]); n2+=list(w2[te])
    Y,B,Y0,pred,o5,n2=map(np.array,(Y,B,Y0,pred,o5,n2))
    slope=np.polyfit(B,Y-Y0,1)[0]
    rel=pred/UNIF; order=np.argsort(rel); d1=order[:len(order)//10]
    cal=o5[d1].sum()/(pred[d1]*n2[d1]).sum()
    return slope,cal
rng=np.random.default_rng(7)
base=np.arange(len(rows))
print("point",run(base))
S=[];C=[]
# iid bootstrap on draws with refit; and block bootstrap (blocks of 26 draws ~ 3 months)
for mode in ("iid","block"):
    S=[];C=[]
    for _ in range(150):
        if mode=="iid": idx=np.sort(rng.integers(0,len(rows),len(rows)))
        else:
            starts=rng.integers(0,len(rows)-26,len(rows)//26+1); idx=np.sort(np.concatenate([np.arange(s,s+26) for s in starts]))
        s,c=run(idx); S.append(s);C.append(c)
    print(mode,"slope ic",np.percentile(S,[2.5,97.5]).round(3),"decile1 cal ic",np.percentile(C,[2.5,97.5]).round(3))
