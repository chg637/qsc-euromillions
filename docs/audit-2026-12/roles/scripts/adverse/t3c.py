import sys;sys.path.insert(0,'.')
exec(open('t3_mix.py').read().split("out={}")[0])
prt=np.exp(np.log(rho_tab)[combos].sum(1))
# shape filter vectorised on all combos
cs=np.sort(combos+1,axis=1)
allin31=cs[:,4]<=31
m5=(cs%5==0).sum(1)>=3
d=np.diff(cs,axis=1)
run3=((d[:,0]==1)&(d[:,1]==1))|((d[:,1]==1)&(d[:,2]==1))|((d[:,2]==1)&(d[:,3]==1))
arith=(d.max(1)==d.min(1))
unit=(cs%10==cs[:,[0]]%10).all(1)
okshape=~(allin31|m5|run3|arith|unit)
def part(l): return (1-math.exp(-l))/l
n=len(y); sig2=0.0017
best=None
rows_=[]
for f in (0,0.3,0.4,0.5,0.6,0.65,0.7,0.75,0.8,0.85):
    rho,mse=fit(f,12);pr=np.exp(np.log(rho)[combos].sum(1));pop=f+(1-f)*pr/pr.mean()
    res={}
    for q in (0.02,0.05,0.10,0.20,0.30):
        sel=(prt<=np.quantile(prt,q))&okshape
        res[q]=round(float(pop[sel].mean()),3)
    Pm=Pk(rho,f);ll5=pois_ll(W5,W2*Pm[5]/Pm[2])
    g=lambda N,pn:part(N/139838160*pn*0.8)/part(N/139838160)-1
    print("f=%.2f RSS=%.4f ll5=%.1f pop by universe quantile %s gain25M(pairs .8)=%.3f gain35M=%.3f"%(f,mse*n,ll5,res,g(25e6,res[0.10]),g(35e6,res[0.10])),flush=True)
