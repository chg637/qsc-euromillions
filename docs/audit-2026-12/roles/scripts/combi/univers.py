import sys,json,math,itertools,time
import numpy as np
R='/tmp/claude-0/s/051607016442/scratchpad/audit_wt'
sys.path.insert(0,R)
import qsc_euromillions as q
q.set_popularity(json.load(open(R+'/output/popularite.json')))
U,thr,N=q.impopular_universe()
A=np.array(U,dtype=np.int64)
n=len(A);print('U',n,'N',N,n/N)
M=np.zeros((n,50),dtype=np.float32)
M[np.arange(n)[:,None],A-1]=1
f=M.sum(0)/n   # fraction of grids containing number k
print('f min/max',f.min(),f.max(), 'sum',f.sum())
print('>15%',[(k+1,round(float(v),3)) for k,v in enumerate(f) if v>.15])
print('<2%',[(k+1,round(float(v),4)) for k,v in enumerate(f) if v<.02])
print('<5%',sum(f<.05),' n>15%',int((f>.15).sum()),' n<2%',int((f<.02).sum()), ' n<10%',int((f<.10).sum()))
print('freq',[round(float(v),3) for v in f])
# mean pop of universe
print('sum f^2 (E overlap, 2 independent grids)',float((f**2).sum()*25),' (uniform .5)')
print('numbers high >31 mean per grid',float(f[31:].sum()),' low<=12',float(f[:12].sum()))
# grids with number of high >31 distribution
hi=(A>31).sum(1);print('n high dist',np.bincount(hi,minlength=6)/n)
# pair overlap distribution, and compatible fraction per grid
t=time.time()
hist=np.zeros(6,dtype=np.int64); comp=np.zeros(n,dtype=np.int64)
B=400
Mt=M.T.copy()
for i in range(0,n,B):
    P=np.rint(M[i:i+B]@Mt).astype(np.int8)
    for k in range(6): hist[k]+=(P==k).sum()
    comp[i:i+B]=(P<=2).sum(1)
print('time',time.time()-t)
hist_ex=hist.copy(); hist_ex[5]-=n   # remove self pairs
tot=n*(n-1)
print('overlap dist 2 distinct grids',(hist_ex/tot).tolist())
print('P(ov<=2)',hist_ex[:3].sum()/tot)
cf=comp/n
print('compat fraction per grid min/mean/max',cf.min(),cf.mean(),cf.max(),'count',comp.min(),comp.max())
np.save('/tmp/claude-0/s/051607016442/scratchpad/rapports/combi/comp.npy',comp)
json.dump({'U':n,'f':f.tolist(),'hist':hist_ex.tolist(),'comp_min':int(comp.min()),'comp_max':int(comp.max()),'comp_mean':float(comp.mean())},open('/tmp/claude-0/s/051607016442/scratchpad/rapports/combi/univers.json','w'))
