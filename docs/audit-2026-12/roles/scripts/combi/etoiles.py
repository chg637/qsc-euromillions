import sys,json,math,itertools
import numpy as np
R='/tmp/claude-0/s/051607016442/scratchpad/audit_wt'
sys.path.insert(0,R)
import qsc_euromillions as q
q.set_popularity(json.load(open(R+'/output/popularite.json')))
for qt in (.25,.5):
    S=q.star_universe(12,qt);k=len(S)
    fr={s:sum(1 for p in S if s in p)/k for s in range(1,13)}
    print(qt,k,{s:round(v,3) for s,v in fr.items()},'<8%',sum(v<.08 for v in fr.values()),'max',max(fr.values()))
    allp=sorted(itertools.combinations(range(1,13),2),key=lambda p:q.star_popularity(p[0])*q.star_popularity(p[1]))
    pv=[q.star_popularity(a)*q.star_popularity(b) for a,b in allp]
    print(' boundary pop',pv[k-2:k+2], 'ties at boundary',pv[k-1]==pv[k])
    # prob that 2 successive grids in run share a star  & prob star repeated across two runs same pair
    print(' P(two indep runs draw same pair)=1/k',1/k)
# run satisfiability: n+len(figees)+5 draws
for k in (17,33): print(k,'max n regle 4: 4+4+5=13 <=',k)
# larger quantile for numbers
import time
lp=np.array([math.log(q.popularity(i)) for i in range(1,51)])
allc=np.array(list(itertools.combinations(range(1,51),5)),dtype=np.int8)
logs=lp[allc.astype(int)-1].sum(1)
srt=np.sort(logs)
pen=np.array([q.shape_penalty(tuple(map(int,g))) for g in allc[:0]])  # skip
for qt in (.10,.20,.30):
    thr=srt[int(qt*len(srt))]
    sel=allc[logs<=thr]
    # shape penalty exclusion approximated: compute exactly only for selected
    keep=[g for g in sel.tolist() if q.shape_penalty(tuple(g))==0]
    A=np.array(keep);n=len(A);f=np.bincount(A.ravel(),minlength=51)[1:]/n
    print('q',qt,'U',n,'f max',round(f.max(),3),'>15%',int((f>.15).sum()),'<2%',int((f<.02).sum()),'E ov',round(float((f**2).sum()),3),'mean geo pop',round(math.exp(thr/5),3))
