import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt/tools")
import numpy as np, math, json
import validation_r7 as V
draws,prizes,rows=V.load()
R=[r for r in rows if r["date"]>="2016-09-27"]
X=V.xmat(R); y=V.yvec(R)
A=np.hstack([np.ones((len(y),1)),X]); b=np.linalg.lstsq(A,y,rcond=None)[0]; r1=y-A@b
Xs=np.zeros((len(R),12))
for i,r in enumerate(R): Xs[i,[s-1 for s in r["stars"]]]=1
ys=np.array([math.log(r["s2"]/r["s1"]) for r in R])
As=np.hstack([np.ones((len(ys),1)),Xs]); bs=np.linalg.lstsq(As,ys,rcond=None)[0]; r2=ys-As@bs
print("n",len(R),"corr residuals nums vs stars",np.corrcoef(r1,r2)[0,1],"se~",1/math.sqrt(len(R)))
# chi2 across deciles from json
d=json.load(open("/tmp/claude-0/s/051607016442/scratchpad/audit_wt/docs/audit-2026-12/validation_r7.json"))
z=[];
for x in d["D_combinaison_tiree"]["deciles"]:
    lo,hi=x["ic95_calibration"]; se=(hi-lo)/3.92; z.append((x["calibration"]-1)/se)
z=np.array(z); print("z",z.round(1),"chi2",(z**2).sum(),"after 1.3x widening",(z**2).sum()/1.69)
