import sys;sys.path.insert(0,'.')
exec(open('t4_stars.py').read().split("mid=len(r12)//2")[0])
tab=json.load(open(R+"output/popularite.json"))
# pairs: R7 17 least by table star rho, 33 least
rk=sorted(allp,key=lambda p:rs[p[0]-1]*rs[p[1]-1]);u17=set(rk[:17]);u33=set(rk[:33])
n=len(r12);thirds=[r12[:n//3],r12[n//3:2*n//3],r12[2*n//3:]]
rng=np.random.default_rng(2)
for t in thirds:
    pp=np.array([r["pp"] for r in t]);i17=np.array([r["pair"] in u17 for r in t]);i33=np.array([r["pair"] in u33 for r in t])
    bs=[];
    for _ in range(1500):
        i=rng.integers(0,len(t),len(t));bs.append(pp[i][i17[i]].mean()/pp[i].mean())
    print(t[0]["date"][:7],"-",t[-1]["date"][:7],"n=%d : pop(17 pairs)=%.3f [%.3f,%.3f]  pop(33 pairs)=%.3f"%(len(t),pp[i17].mean()/pp.mean(),*np.percentile(bs,[2.5,97.5]),pp[i33].mean()/pp.mean()))
# star 12 rho by thirds with bootstrap
for t in thirds:
    bs=[]
    for _ in range(300):
        i=rng.integers(0,len(t),len(t));bs.append(fit_star([t[j] for j in i])[11])
    print(t[0]["date"][:7],"rho12=%.3f +- %.3f ; rho10 %.3f rho11 %.3f"%(fit_star(t)[11],np.std(bs),fit_star(t)[9],fit_star(t)[10]))
