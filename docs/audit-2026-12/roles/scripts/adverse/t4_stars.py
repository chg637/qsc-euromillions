import sys,itertools;sys.path.insert(0,'.')
from common import *
rows=load(); tab=json.load(open(R+"output/popularite.json"));rs=np.array([tab["stars"][str(s)] for s in range(1,13)])
# slope check exact
pairs=list(itertools.combinations(range(12),2))
def yex(rho,a,b):
    T=rho.sum(); return math.log(rho[a]*rho[b])-math.log((rho[a]+rho[b])*(T-rho[a]-rho[b]))
Y=np.array([yex(rs,a,b) for a,b in pairs]);A=np.zeros((66,12))
for i,(a,b) in enumerate(pairs):A[i,[a,b]]=1
Z=np.c_[np.ones(66),A];be=np.linalg.lstsq(Z,Y,rcond=None)[0][1:];be-=be.mean()
print("stars: slope b_ex vs rho-1 = %.3f (code uses 0.660), corr %.4f"%(np.polyfit(rs-1,be,1)[0],np.corrcoef(rs-1,be)[0,1]))
# pool-12 draws
r12=[r for r in rows if r["date"]>="2016-09-27"]
def pairpop(r):
    W=r["W"];n=[sum(W.get((k,s),0) for k in (2,3,4,5)) for s in (0,1,2)]
    return 66*n[2]/sum(n)
for r in r12: r["pp"]=pairpop(r); r["pair"]=tuple(r["stars"])
print("pool12 draws",len(r12),"pairpop mean %.3f sd %.3f"%(np.mean([r["pp"] for r in r12]),np.std([r["pp"] for r in r12])))
allp=list(itertools.combinations(range(1,13),2))
def means(rs_,norm=None):
    d={p:[] for p in allp}
    for r in rs_: d[r["pair"]].append(r["pp"])
    m={p:(np.mean(v) if v else np.nan) for p,v in d.items()}
    return m,{p:len(v) for p,v in d.items()}
mid=len(r12)//2; A_=r12[:mid]; B_=r12[mid:]
print("halves",A_[0]["date"],A_[-1]["date"],B_[0]["date"],B_[-1]["date"],len(A_),len(B_))
mA,nA=means(A_);mB,nB=means(B_)
ok=[p for p in allp if nA[p]>0 and nB[p]>0]; print("pairs seen in both halves",len(ok))
va=np.array([mA[p] for p in ok]);vb=np.array([mB[p] for p in ok]);print("corr of pair popularity A vs B: %.3f"%np.corrcoef(va,vb)[0,1])
# R7 star rho from A only -> rank pairs -> measure in B
def fit_star(rs_):
    y=np.array([math.log(sum(v for (n,s),v in r["W"].items() if s==2)/sum(v for (n,s),v in r["W"].items() if s==1)) for r in rs_])
    Xs=np.zeros((len(rs_),12))
    for i,r in enumerate(rs_): Xs[i,[s-1 for s in r["stars"]]]=1
    Z=np.c_[np.ones(len(y)),Xs];P=np.eye(13)*1e-6;P[0,0]=0
    be=np.linalg.solve(Z.T@Z+P,Z.T@y);b=be[1:]-be[1:].mean();return 1+b/0.660
rhoA=fit_star(A_);rhoB=fit_star(B_);rhoAll=fit_star(r12)
print("star rho half A",np.round(rhoA,2));print("star rho half B",np.round(rhoB,2));print("star rho all   ",np.round(rhoAll,2),"table",np.round(rs,2))
mall=np.mean([r["pp"] for r in B_]);
def evalsel(rho,k,label):
    rk=sorted(allp,key=lambda p:rho[p[0]-1]*rho[p[1]-1]);sel=set(rk[:k])
    vals=[r["pp"] for r in B_ if r["pair"] in sel];oth=[r["pp"] for r in B_ if r["pair"] not in sel]
    # bootstrap over draws
    rng=np.random.default_rng(1);idx=np.arange(len(B_));ratio=[]
    pp=np.array([r["pp"] for r in B_]);ins=np.array([r["pair"] in sel for r in B_])
    for _ in range(2000):
        i=rng.choice(idx,len(idx));ratio.append(pp[i][ins[i]].mean()/pp[i].mean())
    print("%-28s k=%2d: pop in B of selected = %.3f (B mean 1.000 by construction: ratio sel/all %.3f, 95%% [%.3f, %.3f])"%(label,k,np.mean(vals)/pp.mean(),np.mean(vals)/pp.mean(),*np.percentile(ratio,[2.5,97.5])))
for k in (17,33): evalsel(rhoA,k,"rank by R7 stars fit on A")
# direct ranking
def evalsel_direct(m,k,label):
    rk=sorted(ok,key=lambda p:m[p]);sel=set(rk[:k])
    pp=np.array([r["pp"] for r in B_]);ins=np.array([r["pair"] in sel for r in B_])
    print("%-28s k=%2d: pop in B of selected / B mean = %.3f ; (pop measured in A of the same pairs / A mean = %.3f)"%(label,k,pp[ins].mean()/pp.mean(),np.mean([mA[p] for p in sel])/np.mean([r['pp'] for r in A_])))
for k in (17,33): evalsel_direct(mA,k,"rank by direct pair pop on A")
# reverse (B->A)
