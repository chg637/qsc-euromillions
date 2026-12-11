import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt/tools")
import numpy as np, math, collections
import validation_r7 as V
draws,prizes,rows=V.load()
print(len(rows))
use=[r for r in rows if V.usable(r)]
print("usable",len(use))
by=collections.Counter(r["year"] for r in rows); byu=collections.Counter(r["year"] for r in use)
for y in sorted(by): print(y,by[y],byu[y], end=" | ")
print()
w2=np.array([r["w2"] for r in rows]); w3=np.array([r["w3"] for r in rows])
print("w2 pct",np.percentile(w2,[0,1,5,50,95,100]),"w3 pct",np.percentile(w3,[0,1,5,50,95,100]))
dropped=[r for r in rows if not V.usable(r)]
print("dropped",len(dropped),[ (r["date"],r["w2"],r["w3"]) for r in dropped[:10]])
# sales estimate: N ~ w2 / P(exactly2 numbers)
p2=math.comb(5,2)*math.comb(45,3)/math.comb(50,5)
N=w2/p2
for y in (2012,2016,2020,2024,2026):
    m=[r["w2"]/p2 for r in rows if r["year"]==y]; print(y,"N implied M tickets: med %.1f min %.1f max %.1f"%(np.median(m)/1e6,min(m)/1e6,max(m)/1e6))
# y noise
y=V.yvec(use); print("sd y",y.std())
pois=np.array([1/r["w3"]+1/r["w2"] for r in use]); print("poisson var mean",pois.mean(),"sd",math.sqrt(pois.mean()))
# fit & resid
X=V.xmat(use); A=np.hstack([np.ones((len(y),1)),X]); beta=np.linalg.lstsq(A,y,rcond=None)[0]; res=y-A@beta
print("resid sd",res.std(), "R2",1-res.var()/y.var())
# resid autocorr
for k in (1,2,3,5):
    print("acf",k,np.corrcoef(res[:-k],res[k:])[0,1])
# time trend in y adjusted
yrs=np.array([r["year"] for r in use])
for yr in sorted(set(yrs)): print(yr, round(res[yrs==yr].mean(),4), round(y[yrs==yr].mean(),4), end=" | ")
print()
# Ljung-Box-ish: sum acf^2 for 20 lags
ac=[np.corrcoef(res[:-k],res[k:])[0,1] for k in range(1,21)]
print("Q20",len(res)*sum(a*a for a in ac),"(chi2_20 q95=31.4)")
# lag-1 acf of y itself
print("acf y1", np.corrcoef(y[:-1],y[1:])[0,1])
# Tuesday/Friday effect
import datetime
dow=np.array([datetime.date.fromisoformat(r["date"]).weekday() for r in use])
print("dow means res", {d:round(res[dow==d].mean(),4) for d in set(dow)}, {d:int((dow==d).sum()) for d in set(dow)})
# jackpot rollover/sales relation of y with N
lN=np.log(np.array([r["w2"] for r in use])); print("corr(res, logW2)",np.corrcoef(res,lN)[0,1])
