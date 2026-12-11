import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt/tools")
import numpy as np, math
import validation_r7 as V, popularite as P
draws,prizes,rows=V.load()
pred=[];o5=[];n2=[]
for Yr in range(2014,2027):
    te=[r for r in rows if r["year"]==Yr]
    if sum(1 for r in rows if r["year"]<Yr)<300 or not te: continue
    fit=P.fit_numbers(V.sub(prizes,hi=f"{Yr}-01-01"),draws)
    rho=np.array([fit["rho"][n] for n in range(1,51)])
    _,r52=V.exact_stats(rho,[r["nums"] for r in te]); pred+=list(r52); o5+=[r["w5"] for r in te]; n2+=[r["w2"] for r in te]
pred,o5,n2=map(np.array,(pred,o5,n2)); U=V.UNIF_R52
rel=pred/U; obs=o5/(U*n2)
print("n",len(rel),"rel pred pctl",np.percentile(rel,[1,2,5,10,50,90]).round(3))
# Poisson regression-ish: log-link via ratio of sums by quantile bins
order=np.argsort(rel)
for q_ in (0.02,0.05,0.10,0.20):
    ix=order[:int(q_*len(rel))]
    print("lowest %d%%: n=%d pred mean %.3f obs %.3f calib %.3f"%(q_*100,len(ix),(pred[ix]*n2[ix]).sum()/(U*n2[ix]).sum(),o5[ix].sum()/(U*n2[ix]).sum(),o5[ix].sum()/(pred[ix]*n2[ix]).sum()))
# elasticity: Poisson GLM log link: E[o5]=n2*U*exp(c)*rel^beta ; fit by IRLS
x=np.log(rel); xc=x-x.mean(); off=np.log(U*n2)
beta=np.array([0.0,1.0])
Xd=np.column_stack([np.ones_like(xc),xc])
for _ in range(50):
    eta=off+Xd@beta; mu=np.exp(eta); W=mu; z=eta-off+(o5-mu)/mu
    beta=np.linalg.solve(Xd.T@(Xd*W[:,None]),Xd.T@(W*z))
mu=np.exp(off+Xd@beta); cov=np.linalg.inv(Xd.T@(Xd*mu[:,None]))
disp=((o5-mu)**2/mu).sum()/(len(o5)-2)
print("elasticity beta %.3f se_poisson %.3f dispersion %.2f se_quasi %.3f"%(beta[1],math.sqrt(cov[1,1]),disp,math.sqrt(cov[1,1]*disp)))
# predicted tail: engine mean pred 0.672 -> pop obs under elasticity model vs linear-multiplier
for p in (0.672,):
    obs_el=math.exp(beta[0])*(p/np.exp(x.mean()))**beta[1]*1.0
    print("pop observed at pred",p,"via elasticity:",round(obs_el,3),"via x1.10:",round(p*1.10,3))
