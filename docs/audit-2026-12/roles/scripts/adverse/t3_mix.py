import sys,itertools,time;sys.path.insert(0,'.')
from common import *
rows=load()
use=[r for r in rows if r["w2"]>=10000 and r["w3"]>=500]
nl=[r["nums"] for r in use]; W2=np.array([r["w2"] for r in use],float);W3=np.array([r["w3"] for r in use],float)
W4=np.array([r["w4"] for r in use],float);W5=np.array([r["w5"] for r in use],float)
y=np.log(W3/W2); C=math.comb(50,5)
pu=[math.comb(5,k)*math.comb(45,5-k)/C for k in range(6)]
def Pk(rho,f):
    e=ek(rho,nl); Z=ek_total(rho)
    return [f*pu[k]+(1-f)*e[k]/Z for k in range(6)]
def ek_total(rho):
    p=np.zeros(6);p[0]=1
    for w in rho: p[1:]=p[1:]+w*p[:-1].copy()
    return p[5]
def fit(f,it=10):
    lr=np.zeros(50)
    for k in range(it):
        rho=np.exp(lr);P=Pk(rho,f);fv=np.log(P[3]/P[2]);a=(y-fv).mean();r=y-fv-a
        J=np.zeros((len(y),50))
        for j in range(50):
            l2=lr.copy();l2[j]+=1e-4;P2=Pk(np.exp(l2),f);J[:,j]=(np.log(P2[3]/P2[2])-fv)/1e-4
        J=np.hstack([np.ones((len(y),1)),J]);Pn=np.eye(51)*1e-3;Pn[0,0]=0
        d=np.linalg.solve(J.T@J+Pn,J.T@r);lr=lr+0.8*d[1:];lr-=np.log(np.mean(np.exp(lr)))
    rho=np.exp(lr);P=Pk(rho,f);fv=np.log(P[3]/P[2]);r=y-fv-(y-fv).mean()
    return rho,float((r**2).mean())
def pois_ll(W,mu): return float(np.sum(W*np.log(mu)-mu))
combos=np.array(list(itertools.combinations(range(50),5)))
tab=json.load(open(R+"output/popularite.json"));rho_tab=np.array([tab["nums"][str(n)] for n in range(1,51)])
out={}
for f in (0.0,0.15,0.3,0.5):
    t=time.time();rho,mse=fit(f);P=Pk(rho,f)
    # W5, W4 given W2 : mu = W2*P5/P2
    ll5=pois_ll(W5,W2*P[5]/P[2]); ll4=pois_ll(W4,W2*P[4]/P[2])
    # model-implied popularity (relative) of every grid: f + (1-f)*prod/mean(prod)
    pr=np.exp(np.log(rho)[combos].sum(1)); pop=f+(1-f)*pr/pr.mean()
    # engine universe: bottom 10% by the *table* product, shape filter approximated as none then with filter
    prt=np.exp(np.log(rho_tab)[combos].sum(1)); thr=np.quantile(prt,0.10); sel=prt<=thr
    s=np.sort(combos[sel]+1,axis=1)
    def shape(g):
        pen=0
        if g[4]<=31: pen+=1
        if sum(1 for n in g if n%5==0)>=3: pen+=1
        runs=max(len(list(gg)) for _,gg in itertools.groupby(enumerate(g),lambda t:t[1]-t[0]))
        if runs>=3: pen+=1
        if len({g[i+1]-g[i] for i in range(4)})==1: pen+=1
        if len({n%10 for n in g})==1: pen+=1
        return pen
    keep=np.array([shape(list(g))==0 for g in s])
    uni=pop[sel][keep]
    out[f]=dict(mse=mse,ll5=ll5,ll4=ll4,sd_rho=float(rho.std()),univ_n=int(keep.sum()),univ_pop=float(uni.mean()),rho_min_max=[float(rho.min()),float(rho.max())])
    print(f,out[f],round(time.time()-t),"s",flush=True)
json.dump(out,open("t3_mix.json","w"),indent=1)
