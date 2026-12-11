import sys;sys.path.insert(0,'.')
from common import *
rows=load(); tab=json.load(open(R+"output/popularite.json"))
rho_tab=np.array([tab["nums"][str(n)] for n in range(1,51)]); rho_ex=np.load("rho_ex.npy")
nl=[r["nums"] for r in rows]; W2=np.array([r["w2"] for r in rows],float); W5=np.array([r["w5"] for r in rows],float)
U52=1/(math.comb(5,2)*math.comb(45,3))
def pred(rho):
    e=ek(rho,nl); return e[5]/e[2]
def poisreg(off,x,it=50):
    # W5 ~ Pois(exp(off + a + beta*x))
    b=np.array([0.,1.])
    for _ in range(it):
        eta=off+b[0]+b[1]*x; mu=np.exp(eta); Z=np.c_[np.ones_like(x),x]
        g=Z.T@(W5-mu); H=(Z*mu[:,None]).T@Z; b=b+np.linalg.solve(H,g)
    cov=np.linalg.inv(H); return b,np.sqrt(np.diag(cov))
for name,rho in (("table0.259",rho_tab),("exactfit",rho_ex)):
    p=pred(rho); rel=p/U52
    exp5=p*W2
    order=np.argsort(rel); dec=np.array_split(order,10)
    print(name,"calibration obs/pred by decile:",[round(W5[ix].sum()/exp5[ix].sum(),3) for ix in dec])
    print("   pred popularity (rel) by decile:",[round(rel[ix].mean(),3) for ix in dec], " bottom 5%:",round(W5[order[:81]].sum()/exp5[order[:81]].sum(),3))
    lx=np.log(p/ p.mean()); 
    b,se=poisreg(np.log(W2*p.mean()),lx)
    print("   Poisson elasticity of W5/W2 on pred (1=exact): %.3f +- %.3f (naive SE)"%(b[1],se[1]))
    # same, split halves of time
    for lo,hi in(("2011","2019"),("2019","2027")):
        ix=np.array([lo<=r["date"][:4]<hi for r in rows])
        W5s=W5[ix]
