import sys,json,random
sys.path.insert(0,'/tmp/claude-0/s/051607016442/scratchpad/audit_wt')
import qsc_euromillions as q
from collections import Counter
q.set_popularity(json.load(open('/tmp/claude-0/s/051607016442/scratchpad/audit_wt/output/popularite.json')))
U=q.impopular_universe()[0]; S=q.star_universe(12)
for base,N in ((10**6,40000),(7*10**7,40000),(20261211,40000)):
    c=Counter();n=0
    for i in range(N):
        for g,s in q.draw_grids(base+i,4,U,S):
            c.update(s);n+=1
    print(base,{k:round(c[k]/n,4) for k in (10,11,12,1)}, 'exact 10:%.4f 11:%.4f 12:%.4f 1:%.4f'%(5/17,4/17,11/17,3/17))
