import sys;sys.path.insert(0,'.')
src=open('t6_oos.py').read().split("out=dict")[0]
exec(src)
import itertools
res={}
for f in (0.0,0.7):
    P5=np.zeros(len(y));P2=np.zeros(len(y))
    for Y in range(2012,2027):
        te=yrs==Y;tr=~te
        if te.sum()<20: continue
        rho,a=fit_sub(tr,f=f,it=8)
        idx=np.where(te)[0];e=ek(rho,[nl[i] for i in idx]);Z=ek_total(rho)
        p=[f*pu[k]+(1-f)*e[k]/Z for k in range(6)]
        P5[idx]=p[5]/p[2]
    res[f]=P5
    print("f",f,"done",flush=True)
np.save("P5_f0.npy",res[0.0]);np.save("P5_f07.npy",res[0.7])
