import sys,json,math,time
import numpy as np
R='/tmp/claude-0/s/051607016442/scratchpad/audit_wt'
sys.path.insert(0,R); sys.path.insert(0,R+'/loto')
import qsc_euromillions as q
import qsc_loto as L
L.set_popularity(json.load(open(R+'/loto/output/popularite.json')))
U,thr,N=L.impopular_universe();n=len(U);print('LOTO U',n,'N',N,n/N,'chance univ',L.chance_universe(),{c:round(L.chance_popularity(c),3) for c in range(1,11)})
A=np.array(U);M=np.zeros((n,49),dtype=np.float32);M[np.arange(n)[:,None],A-1]=1
f=M.sum(0)/n
print('f min max',f.min(),f.max(),'>15%',int((f>.15).sum()),'<2%',int((f<.02).sum()),'sum f2',float((f**2).sum()))
print('>15%',[(k+1,round(float(v),3)) for k,v in enumerate(f) if v>.15]);print('<2%',[(k+1,round(float(v),3)) for k,v in enumerate(f) if v<.02])
rng=np.random.default_rng(1);idx=rng.choice(n,1500,replace=False)
Mt=M.T.copy();cf=[];h=np.zeros(6,dtype=np.int64)
for i in range(0,1500,300):
    P=np.rint(M[idx[i:i+300]]@Mt).astype(np.int8)
    for k in range(6):h[k]+=(P==k).sum()
    cf+=list((P<=2).sum(1)/n)
cf=np.array(cf);h[5]-=1500;print('loto compat mean/min/max',cf.mean(),cf.min(),cf.max());print('ov dist',(h/h.sum()).tolist())
# EM: exact mean popularity
q.set_popularity(json.load(open(R+'/output/popularite.json')))
UE=np.array(q.impopular_universe()[0]);lp=np.array([math.log(q.popularity(k)) for k in range(1,51)])
pr=np.exp(lp[UE-1].sum(1))
S=q.star_universe(12);sp=np.array([q.star_popularity(a)*q.star_popularity(b) for a,b in S])
print('EM engine raw prod nums mean',pr.mean(),'x stars',sp.mean(),'=',pr.mean()*sp.mean(),' floor nums mean',np.maximum(pr,.785).mean(),'x stars ->',np.maximum(pr,.785).mean()*sp.mean())
import itertools
allc=np.array(list(itertools.combinations(range(1,51),5)))
pa=np.exp(lp[allc-1].sum(1));pairs=[(a,b) for a in range(1,13) for b in range(a+1,13)]
spa=np.array([q.star_popularity(a)*q.star_popularity(b) for a,b in pairs])
print('random raw',pa.mean()*spa.mean(),'floor',np.maximum(pa,.785).mean()*spa.mean())
