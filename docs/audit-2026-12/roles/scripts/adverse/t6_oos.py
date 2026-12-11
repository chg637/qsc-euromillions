import sys;sys.path.insert(0,'.')
exec(open('t3_mix.py').read().split("def pois_ll")[0].replace("y=np.log(W3/W2)","y=np.log(W3/W2)"))
yrs=np.array([r["year"] for r in use])
def fit_sub(mask,f=0.0,it=8):
    global nl_sub
    nls=[nl[i] for i in np.where(mask)[0]];ys=y[mask]
    lr=np.zeros(50)
    def PK(rho):
        e=ek(rho,nls);Z=ek_total(rho);return [f*pu[k]+(1-f)*e[k]/Z for k in range(6)]
    for k in range(it):
        rho=np.exp(lr);P=PK(rho);fv=np.log(P[3]/P[2]);a=(ys-fv).mean();r=ys-fv-a
        J=np.zeros((len(ys),50))
        for j in range(50):
            l2=lr.copy();l2[j]+=1e-4;P2=PK(np.exp(l2));J[:,j]=(np.log(P2[3]/P2[2])-fv)/1e-4
        J=np.hstack([np.ones((len(ys),1)),J]);Pn=np.eye(51)*1e-3;Pn[0,0]=0
        d=np.linalg.solve(J.T@J+Pn,J.T@r);lr=lr+0.8*d[1:];lr-=np.log(np.mean(np.exp(lr)))
    rho=np.exp(lr);P=PK(rho);a=(ys-np.log(P[3]/P[2])).mean()
    return rho,a
out=dict(Y=[],YH=[],Y0=[],Y43=[],Y43h=[],Y54=[],Y54h=[],Y43_0=[])
l43=np.log(W4/W3);l54=np.log((W5+0.5)/W4)
for Y in range(2012,2027):
    te=yrs==Y; tr=~te
    if te.sum()<20: continue
    rho,a=fit_sub(tr)
    e=ek(rho,[nl[i] for i in np.where(te)[0]])
    out["Y"]+=list(y[te]);out["YH"]+=list(a+np.log(e[3]/e[2]));out["Y0"]+=[y[tr].mean()]*te.sum()
    # cross-rank: log(W4/W3): predicted log(e4/e3) + train-mean offset
    offs=(l43[tr]-0).mean()
    out["Y43"]+=list(l43[te]);out["Y43h"]+=list(np.log(e[4]/e[3]));out["Y43_0"]+=[l43[tr].mean()]*te.sum()
    print(Y,"done",flush=True)
Y,YH,Y0=map(np.array,(out["Y"],out["YH"],out["Y0"]))
print("LOYO exact-model: R2 oos(y=log W3/W2) = %.3f"%(1-((Y-YH)**2).sum()/((Y-Y0)**2).sum()))
Z=np.polyfit(YH-YH.mean(),Y-Y0,1);print("  calibration slope %.3f"%Z[0])
Y43,Y43h,Y430=map(np.array,(out["Y43"],out["Y43h"],out["Y43_0"]))
# cross-rank: regress observed log(W4/W3) on predicted log(e4/e3) centred
x=Y43h-Y43h.mean();b=np.polyfit(x,Y43-Y43.mean(),1)
res=Y43-Y43.mean()-b[0]*x
print("CROSS-RANK (ρ fitted on W3/W2 only, other years): obs log(W4/W3) on predicted log(e4/e3): slope %.3f ; R2 %.3f ; corr %.3f ; n=%d"%(b[0],1-res.var()/Y43.var(),np.corrcoef(x,Y43)[0,1],len(x)))
# bootstrap slope
rng=np.random.default_rng(3);sl=[]
for _ in range(1000):
    i=rng.integers(0,len(x),len(x));sl.append(np.polyfit(x[i],Y43[i],1)[0])
print("   slope 95%% boot [%.3f, %.3f]"%tuple(np.percentile(sl,[2.5,97.5])))
# simple benchmark models R2 (LOYO with OLS)
A=X(use);cnt31=A[:,:31].sum(1);
def loyo_ols(F):
    P_=[]
    for Yr in sorted(set(yrs)):
        te=yrs==Yr;tr=~te
        if te.sum()<20 or Yr<2012: continue
        Z=np.c_[np.ones(tr.sum()),F[tr]];be=np.linalg.lstsq(Z,y[tr],rcond=None)[0]
        P_.append((np.where(te)[0],np.c_[np.ones(te.sum()),F[te]]@be,y[tr].mean()))
    ii=np.concatenate([p[0] for p in P_]);yh=np.concatenate([p[1] for p in P_]);y0=np.concatenate([[p[2]]*len(p[0]) for p in P_])
    return 1-((y[ii]-yh)**2).sum()/((y[ii]-y0)**2).sum()
print("LOYO R2 one-parameter (count of numbers <=31): %.3f"%loyo_ols(cnt31[:,None]))
print("LOYO R2 count<=31 + indicators for 7 and 13: %.3f"%loyo_ols(np.c_[cnt31,A[:,6],A[:,12]]))
print("LOYO R2 full 50 indicators OLS: %.3f"%loyo_ols(A[:,:49]))
