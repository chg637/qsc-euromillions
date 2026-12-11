import sys;sys.path.insert(0,'.')
from common import *
rows=load();r12=[r for r in rows if r["date"]>="2016-09-27"]
rho=np.load("rho_ex.npy");b=0.2249*(rho-1)
def share(W,k):
    n=[W.get((k,s),0) for s in (0,1,2)];return n[2]/sum(n) if sum(n)>0 else np.nan
d3=[];d4=[];d5=[];B=[];ws3=[];ws4=[];ws5=[]
for r in r12:
    W=r["W"];s2,s3,s4=share(W,2),share(W,3),share(W,4)
    n3=sum(W.get((3,s),0) for s in (0,1,2));n4=sum(W.get((4,s),0) for s in (0,1,2));n2=sum(W.get((2,s),0) for s in (0,1,2))
    if np.isnan(s2) or np.isnan(s3) or np.isnan(s4):continue
    d3.append(math.log(s3/s2));d4.append(math.log(s4/s2) if s4>0 else np.nan);B.append(sum(b[n-1] for n in r["nums"]));ws3.append(n3);ws4.append(n4)
B=np.array(B);d3=np.array(d3);d4=np.array(d4)
for name,d in (("k=3 vs k=2",d3),("k=4 vs k=2",d4)):
    m=~np.isnan(d);x=B[m]-B[m].mean();sl,ic=np.polyfit(x,d[m],1);res=d[m]-ic-sl*x
    se=res.std()/ (x.std()*math.sqrt(m.sum()))
    print("%s: log(share both stars) difference regressed on drawn-numbers effect B: slope %.3f +- %.3f (z=%.1f), mean diff %.4f sd %.3f, corr %.3f n=%d"%(name,sl,se,sl/se,ic,d[m].std(),np.corrcoef(x,d[m])[0,1],m.sum()))
# magnitude: B sd
print("sd of B (numbers effect) %.3f"%B.std())
