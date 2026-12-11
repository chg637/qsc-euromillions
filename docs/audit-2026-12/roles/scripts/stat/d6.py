import sys,time; sys.dont_write_bytecode=True
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/audit_wt")
import qsc_euromillions as q, random, math, statistics, numpy as np
draws=q.load_master("/tmp/claude-0/s/051607016442/scratchpad/audit_wt/euromillions_MASTER.csv")
STEP=3
def edges(dr):
    return [ (lambda p: sum(p)/len(p)-q.BASELINE)(q.walk_forward(q.CATALOG[n]["fn"],dr,150,STEP)) for n in q.SELECTORS]
real=edges(draws); n_pts=len(range(150,len(draws),STEP)); print("real edges",[round(e,4) for e in real],"npts",n_pts)
# engine's null (independent) at this n
nd=q.null_distribution([(n_pts,50,5,5)],6,n_sim=2000,seed=1)
print("engine null max q95 %.4f single q95 %.4f"%(nd["max"][int(.95*2000)],nd["single"][int(.95*2000)]))
rng=random.Random(11)
mx=[];single=[];allE=[]
for i in range(120):
    sh=[(d[0],)+tuple(x) for d,x in zip(draws,rng.sample([(d[1],d[2]) for d in draws],len(draws)))]
    # keep dates (pool eras irrelevant for numbers), permute (nums,stars) jointly
    e=edges(sh); mx.append(max(e)); single.append(e[0]); allE.append(e)
allE=np.array(allE)
print("perm max q95 %.4f ; single(freq) q95 %.4f ; sd single %.4f"%(np.percentile(mx,95),np.percentile(single,95),np.std(single)))
print("expected sd analytic %.4f"%math.sqrt(0.4133/n_pts))
print("mean pairwise corr of selector edges under H0",np.round(np.corrcoef(allE.T),2).tolist())
print("real max edge",max(real),"-> p(max) perm",np.mean(np.array(mx)>=max(real)))
