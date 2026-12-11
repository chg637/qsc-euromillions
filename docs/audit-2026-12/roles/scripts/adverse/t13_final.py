import sys,itertools;sys.path.insert(0,'.')
src=open('t12_univ.py').read().split("for lab,rho,f in")[0]
exec(src)
exec(open('t3_mix.py').read().split("out={}")[0].split("def pois_ll")[1].join(["def pois_ll",""]) if False else "")
