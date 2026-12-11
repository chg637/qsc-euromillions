import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt/tools")
import numpy as np, math, collections
import validation_r7 as V, popularite as P
draws,prizes,rows=V.load()
use=rows
X=V.xmat(use); y=V.yvec(use); yrs=np.array([r["year"] for r in use])
rng=np.random.default_rng(1)
# (a) permutation of chi2 between halves: shuffle half labels
lab=(yrs>=2019)
def chi2_for(lab):
    A_=lab==False; B_=lab
    bA,sA,_=V.fit_b(X[A_],y[A_]); bB,sB,_=V.fit_b(X[B_],y[B_])
    return float(np.sum(((bA-bB)/np.sqrt(sA**2+sB**2))**2))
obs=chi2_for(lab); print("chi2 obs",obs)
perm=[chi2_for(rng.permutation(lab)) for _ in range(500)]
print("perm chi2 mean %.1f q95 %.1f ; p=%.3f"%(np.mean(perm),np.percentile(perm,95),np.mean(np.array(perm)>=obs)))
# contiguous-block shuffle (blocks of 26 draws = 3 months) to keep any autocorr
# (b) sales vs y
W2=np.array([r["w2"] for r in use]); lN=np.log(W2)
print("corr(y,logW2)",np.corrcoef(y,lN)[0,1])
A=np.hstack([np.ones((len(y),1)),X,lN[:,None]]); beta=np.linalg.lstsq(A,y,rcond=None)[0]
res=y-A@beta; print("coef logN",beta[-1],"R2 with logN",1-res.var()/y.var())
# within year
for yr in (2012,2018,2024):
    m=yrs==yr; print(yr,"corr res-vs-lnN",np.corrcoef((y-np.hstack([np.ones((len(y),1)),X])@np.linalg.lstsq(np.hstack([np.ones((len(y),1)),X]),y,rcond=None)[0])[m],lN[m])[0,1])
# (c) N by rollover streak
p2=math.comb(5,2)*math.comb(45,3)/math.comb(50,5)
streak=0; out=collections.defaultdict(list)
for r in use:
    out[min(streak,12)].append(r["w2"]/p2/1e6)
    streak = streak+1 if r["W"].get((5,2),1)==0 else 0
for k in sorted(out): print("streak",k,len(out[k]),"median N %.1fM"%np.median(out[k]),"p10-p90 %.1f-%.1f"%tuple(np.percentile(out[k],[10,90])))
# restrict to recent 2020+
streak=0; out=collections.defaultdict(list)
for r in use:
    if r["year"]>=2020: out[min(streak,12)].append(r["w2"]/p2/1e6)
    streak = streak+1 if r["W"].get((5,2),1)==0 else 0
for k in sorted(out): print("2020+ streak",k,len(out[k]),"median N %.1fM"%np.median(out[k]))
