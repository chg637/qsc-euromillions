import sys,itertools;sys.path.insert(0,'.')
exec(open('t3_mix.py').read().split("def fit(f")[0])
tab=json.load(open(R+"output/popularite.json"));rho_tab=np.array([tab["nums"][str(n)] for n in range(1,51)])
rho_ex=np.load("rho_ex.npy")
def shape_ok(s):
    s=sorted(s)
    if s[4]<=31: return False
    if sum(1 for n in s if n%5==0)>=3: return False
    d=[s[i+1]-s[i] for i in range(4)]
    if (d[0]==1 and d[1]==1) or (d[1]==1 and d[2]==1) or (d[2]==1 and d[3]==1): return False
    if len(set(d))==1: return False
    if len({n%10 for n in s})==1: return False
    return True
combos=np.array(list(itertools.combinations(range(50),5)))
lp=np.log(rho_tab)[combos].sum(1);thr=np.sort(lp)[int(0.10*len(lp))]
# membership of each drawn combo in the engine universe (table in force, product <= 10% threshold, shape ok)
def member(ns):
    return (sum(math.log(rho_tab[n-1]) for n in ns)<=thr) and shape_ok(ns)
mem=np.array([member(ns) for ns in nl]);print("draws in engine universe: %d of %d (%.1f%%; expected 8.9%%)"%(mem.sum(),len(mem),100*mem.mean()))
for lab,rho,f in (("f=0 exact-fit rho",rho_ex,0.0),):
    e=ek(rho,nl);Z=ek_total(rho);P2=e[2]/Z;P5=e[5]/Z
    N=W2/P2   # per-draw sales, model-corrected
    N0=W2/pu[2]
    for nm,NN in (("N=W2/P2(S) corrected",N),("N=W2/0.0670 uncorrected",N0)):
        pop=W5[mem].sum()/(NN[mem].sum()*pu[5])
        rng=np.random.default_rng(1);idx=np.where(mem)[0];bs=[]
        for _ in range(2000):
            i=rng.choice(idx,len(idx));bs.append(W5[i].sum()/(NN[i].sum()*pu[5]))
        print(lab,nm,": observed popularity of drawn combos that fall in the engine universe = %.3f [%.3f, %.3f]  (model raw pred %.3f)"%(pop,*np.percentile(bs,[2.5,97.5]),(P5[mem]/pu[5]).mean()))
    # split halves
    for lo,hi in((2011,2019),(2019,2027)):
        m=mem&(np.array([r["year"] for r in use])>=lo)&(np.array([r["year"] for r in use])<hi)
        print("   ",lo,hi,"n=%d obs pop (corrected) %.3f"%(m.sum(),W5[m].sum()/(N[m].sum()*pu[5])))
    # all draws sanity: should be ~1
    print("   all draws (sanity, expect ~1.0): %.3f"%(W5.sum()/(N.sum()*pu[5])))
    # jackpot winners W5_2 in universe draws: count
