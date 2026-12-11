import sys, random, statistics as st
sys.path.insert(0,"/tmp/claude-0/s/051607016442/scratchpad/rapports/fiab/t_r7")
import qsc_euromillions as q, popularite as P
draws=q.load_master("/tmp/claude-0/s/051607016442/scratchpad/rapports/fiab/t_r7/euromillions_MASTER.csv")
tab=P.estimate("/tmp/claude-0/s/051607016442/scratchpad/rapports/fiab/PRIZES_full.csv",draws,q.star_pool)
print("R7 estimee:",tab is not None)
def grids(table, seeds):
    q.set_popularity(table)
    U,_,_=q.impopular_universe(); S=q.star_universe(12)
    return [q.draw_grids(s,1,universe=U,star_univ=S)[0] for s in seeds], len(U)
seeds=[20260000+i for i in range(1,401)]
gR,nR=grids(tab,seeds); gP,nP=grids(None,seeds)
rng=random.Random(1)
gU=[(tuple(sorted(rng.sample(range(1,51),5))),tuple(sorted(rng.sample(range(1,13),2)))) for _ in seeds]
q.set_popularity(tab)   # R7 = référence d'évaluation
def ev(gs):
    nums=[q.relative_popularity(g) for g,_ in gs]
    stars=[q.star_popularity(s[0])*q.star_popularity(s[1]) for _,s in gs]
    return st.mean(nums), st.mean(stars), st.mean(q.anti_share_score(g) for g,_ in gs)
for n,g in [("R7",gR),("proxy UK",gP),("aleatoire pur",gU)]:
    a,b,c=ev(g); print(f"{n:14s} pop numeros (R7) {a:.3f}  pop paire etoiles {b:.3f}  percentile anti-partage {c:.1f}")
print("univers R7",nR,"univers proxy",nP)
from collections import Counter
cp=Counter(n for g,_ in gP for n in g); print("proxy: part des numeros >=41:",sum(v for k,v in cp.items() if k>=41)/sum(cp.values()))
cr=Counter(n for g,_ in gR for n in g); print("R7: part des numeros >=41:",sum(v for k,v in cr.items() if k>=41)/sum(cr.values()))
