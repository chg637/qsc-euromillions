import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
import json, random, math, collections
import qsc_euromillions as q
tab=json.load(open("/tmp/claude-0/s/051607016442/scratchpad/audit_wt/output/popularite.json"))
q.set_popularity(tab)
U,thr,n=q.impopular_universe(); print("universe",len(U),"of",n)
S=q.star_universe(12); print("star pairs",len(S))
# acceptance rate: P(random universe grid has overlap<=2 with a given one)
rng=random.Random(5)
acc=[]
for _ in range(300):
    g=U[rng.randrange(len(U))]
    k=0;N=2000
    for _ in range(N):
        h=U[rng.randrange(len(U))]
        if len(set(g)&set(h))<=2: k+=1
    acc.append(k/N)
import statistics
print("acceptance vs one grid: mean %.3f min %.3f"%(statistics.mean(acc),min(acc)))
# tries distribution for n=2,3,4,5 (use counter instrumentation by copying logic)
def tries_run(seed,n):
    rng=random.Random(seed); out=[];tries=0
    while len(out)<n:
        g=U[rng.randrange(len(U))]; tries+=1
        if any(q.overlap(g,h)>2 for h in out) and tries<10000: continue
        out.append(g)
    return tries,out
for n_ in (2,3,4,5,8):
    t=[tries_run(s,n_)[0] for s in range(3000)]
    print(n_,"tries mean %.2f max %d  P(>=10000)=%.4f"%(statistics.mean(t),max(t),sum(1 for x in t if x>=10000)/len(t)))
# real function: any output with overlap>2 ?
bad=0
for s in range(3000):
    gr=q.draw_grids(s,4,U,S)
    if any(q.overlap(a[0],b[0])>2 for i,a in enumerate(gr) for b in gr[:i]): bad+=1
print("runs with overlap>2 (n=4):",bad)
# position bias: avg log popularity per position, and number frequency position1 vs 4
import numpy as np
lp={k:math.log(q.popularity(k)) for k in range(1,51)}
pos=[[] for _ in range(4)]; cnt=[collections.Counter() for _ in range(4)]
for s in range(20000):
    gr=q.draw_grids(s,4,U,S)
    for i,(g,st) in enumerate(gr):
        pos[i].append(sum(lp[x] for x in g)); cnt[i].update(g)
print("mean logpop by position",[round(float(np.mean(p)),4) for p in pos],"SE ~",round(float(np.std(pos[0])/math.sqrt(20000)),4))
print("universe mean logpop",round(float(np.mean([sum(lp[x] for x in g) for g in U])),4))
# freq of number 36 per position
print("freq of 36 by pos",[round(c[36]/20000,4) for c in cnt])
# overlap-distribution of two random universe grids
oc=collections.Counter(len(set(U[rng.randrange(len(U))])&set(U[rng.randrange(len(U))])) for _ in range(200000)); print({k:round(v/200000,3) for k,v in sorted(oc.items())})
