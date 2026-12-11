import sys;sys.path.insert(0,'.')
from common import *
rows=load();use=[r for r in rows if r["w2"]>=10000 and r["w3"]>=500]
W2=np.array([r["w2"] for r in use],float);W5=np.array([r["w5"] for r in use],float);yrs=np.array([r["year"] for r in use])
C=math.comb(50,5);pu2=10*14190/C;pu5=1/C
rho=np.load("rho_ex.npy");nl=[r["nums"] for r in use]
e=ek(rho,nl);Z=e[0]*0
p=np.zeros(6);p[0]=1
for w in rho:p[1:]=p[1:]+w*p[:-1].copy()
Z=p[5];P2=e[2]/Z;P5=e[5]/Z
raw_pred=P5/pu5      # model raw relative popularity of the drawn grid (f=0 exact fit, in-sample rho)
F=P2/pu2             # e2(S) factor
P5loyo=np.load("P5_f0.npy");ratio_pred=P5loyo/(pu5/pu2)
ok=yrs>=2012;order=np.where(ok)[0][np.argsort(ratio_pred[ok])]
for q in (0.05,0.10,0.20,0.30):
    ix=order[:int(q*len(order))]
    obs_ratio=W5[ix].sum()/ (W2[ix]*pu5/pu2).sum()
    obs_raw=(W5[ix]/(W2[ix]/P2[ix])/pu5).mean()      # per draw N=W2/P2(S)
    obs_raw_w=(W5[ix].sum())/((W2[ix]/P2[ix]).sum()*pu5)
    print("bottom %2d%%: ratio-scale obs %.3f | e2 factor mean %.3f | model raw pred %.3f | observed raw pop (N=W2/P2(S)) %.3f"%(q*100,obs_ratio,F[ix].mean(),raw_pred[ix].mean(),obs_raw_w))
