import csv, math, itertools, numpy as np, json
R="/tmp/claude-0/s/051607016442/scratchpad/audit_wt/"
def load():
    M={}
    for r in csv.DictReader(open(R+"euromillions_MASTER.csv"),delimiter=";"):
        M[r["date"]]=(sorted(int(r["n%d"%i]) for i in range(1,6)),sorted((int(r["e1"]),int(r["e2"]))))
    rows=[]
    for r in csv.DictReader(open(R+"euromillions_PRIZES.csv"),delimiter=";"):
        d=r["date"]
        if d<"2011-05-10" or d not in M or r["w2_0"]=="" : continue
        W={}
        for n in range(1,6):
            for s in range(3):
                v=r.get("w%d_%d"%(n,s),"")
                if v!="": W[(n,s)]=int(float(v))
        wk=lambda k:sum(v for (n,s),v in W.items() if n==k)
        rows.append(dict(date=d,year=int(d[:4]),nums=M[d][0],stars=M[d][1],W=W,w2=wk(2),w3=wk(3),w4=wk(4),w5=wk(5)))
    return rows
def X(rows):
    A=np.zeros((len(rows),50))
    for i,r in enumerate(rows): A[i,[n-1 for n in r["nums"]]]=1
    return A
def esym(rho,nums_list):
    D=len(nums_list); inS=np.zeros((D,50),bool)
    for i,ns in enumerate(nums_list): inS[i,[n-1 for n in ns]]=True
    pS=np.zeros((D,6));pS[:,0]=1;pC=np.zeros((D,6));pC[:,0]=1
    for j in range(50):
        w=rho[j];m=inS[:,j][:,None]
        for p,take in((pS,m),(pC,~m)):
            new=p.copy();new[:,1:]+=w*p[:,:-1];p[:]=np.where(take,new,p)
    return pS,pC
def ek(rho,nums_list):
    pS,pC=esym(np.asarray(rho,float),nums_list)
    return [pS[:,k]*pC[:,5-k] for k in range(6)]   # e_k[k]: weight of grids with exactly k matches (unnormalised)
