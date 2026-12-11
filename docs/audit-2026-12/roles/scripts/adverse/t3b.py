import sys;sys.path.insert(0,'.')
exec(open('t3_mix.py').read().split("out={}")[0])
res={}
for f in (0.0,0.5,0.7,0.85,0.95):
    rho,mse=fit(f,12);P=Pk(rho,f); mu5=W2*P[5]/P[2]
    order=np.argsort(P[5]/P[2]);dec=np.array_split(order,10)
    cal=[W5[ix].sum()/mu5[ix].sum() for ix in dec]
    b5=order[:81];
    pr=np.exp(np.log(rho)[combos].sum(1));pop=f+(1-f)*pr/pr.mean()
    prt=np.exp(np.log(rho_tab)[combos].sum(1));sel=prt<=np.quantile(prt,0.10)
    # elasticity
    lx=np.log(P[5]/P[2]); lx-=lx.mean()
    b=np.array([0.,1.])
    for _ in range(40):
        mu=np.exp(np.log(W2*np.exp(np.log(P[5]/P[2]).mean()))+b[0]+b[1]*lx);Z=np.c_[np.ones_like(lx),lx]
        b=b+np.linalg.solve((Z*mu[:,None]).T@Z,Z.T@(W5-mu))
    print("f=%.2f mse=%.5f ll5=%.1f sd_rho=%.3f univ_pop_model=%.3f elast=%.3f cal_dec1=%.3f cal_bot5%%=%.3f cal_d2..10 range=[%.3f,%.3f]"%(f,mse,pois_ll(W5,mu5),rho.std(),pop[sel].mean(),b[1],cal[0],W5[b5].sum()/mu5[b5].sum(),min(cal[1:]),max(cal[1:])),flush=True)
