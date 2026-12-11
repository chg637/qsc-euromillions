import sys;sys.path.insert(0,'.')
from common import *
rows=load()
tab=json.load(open(R+"output/popularite.json"))
rho_tab=np.array([tab["nums"][str(n)] if str(n) in tab["nums"] else tab["nums"][n] for n in range(1,51)])
print("rho table: min %.3f max %.3f sd %.3f mean %.3f"%(rho_tab.min(),rho_tab.max(),rho_tab.std(),rho_tab.mean()))
use=[r for r in rows if r["w2"]>=10000 and r["w3"]>=500]
y=np.array([math.log(r["w3"]/r["w2"]) for r in use]); A=X(use)
nl=[r["nums"] for r in use]
# (1) simulate: draws uniformly random, exact y under table rho, regress -> b_ex vs rho-1
rng=np.random.default_rng(7)
sim=[sorted(rng.choice(50,5,replace=False)+1) for _ in range(40000)]
e=ek(rho_tab,sim); ysim=np.log(e[3]/e[2]); As=np.zeros((len(sim),50))
for i,s in enumerate(sim): As[i,[n-1 for n in s]]=1
Z=np.hstack([np.ones((len(sim),1)),As]); beta=np.linalg.lstsq(Z,ysim,rcond=None)[0]; b=beta[1:]-beta[1:].mean()
print("slope b_ex vs (rho-1) over uniform random draws: %.4f  corr %.4f"%(np.polyfit(rho_tab-1,b,1)[0],np.corrcoef(rho_tab-1,b)[0,1]))
# (2) Gauss-Newton exact fit of rho on actual data
def fit_exact(nl,y,rho0,it=12):
    lr=np.log(rho0)
    for k in range(it):
        rho=np.exp(lr); e=ek(rho,nl); f=np.log(e[3]/e[2]); 
        a=(y-f).mean(); r=y-f-a
        J=np.zeros((len(y),50))
        for j in range(50):
            l2=lr.copy(); l2[j]+=1e-4; e2=ek(np.exp(l2),nl); J[:,j]=(np.log(e2[3]/e2[2])-f)/1e-4
        J=np.hstack([np.ones((len(y),1)),J])
        # ridge towards 0 on log rho + mean constraint (identifiability: scale of rho free)
        P=np.eye(51)*1e-3;P[0,0]=0
        d=np.linalg.solve(J.T@J+P,J.T@r)
        lr=lr+0.8*d[1:]; lr-=np.log(np.mean(np.exp(lr)))
    return np.exp(lr),a
rho_ex,a=fit_exact(nl,y,np.ones(50))
print("exact-model fit: rho min %.3f max %.3f sd %.3f ; corr with table %.4f ; slope table~exact %.3f"%(rho_ex.min(),rho_ex.max(),rho_ex.std(),np.corrcoef(rho_ex,rho_tab)[0,1],np.polyfit(rho_ex,rho_tab,1)[0]))
np.save("rho_ex.npy",rho_ex)
# pop of engine universe under each table
def univ_pop(rho,q=0.10):
    import itertools
    L=np.log(rho); 
    combos=np.array(list(itertools.combinations(range(50),5)))
    lp=L[combos].sum(1); pop=np.exp(lp)
    return combos,pop
for name,rho in (("table",rho_tab),("exact-fit",rho_ex)):
    combos,pop=univ_pop(rho)
    thr=np.quantile(pop,0.10); sel=pop<=thr
    print(name,"mean product pop (all) %.3f ; bottom decile mean %.3f"%(pop.mean(),pop[sel].mean()))
