"""Front legs as round bars, read from package C's own leg model (arm.py legs()); adds the coxa. World axes, m."""
import sys,numpy as np; from design import HERE
sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as A
def legs(raise_=0.,dx=0.):
    o={}; L=A.legs(raise_,dx); n=len(L)//2
    for s,nm in ((1,'leg L1'),(-1,'leg R1')):
        c=L[:n] if s==1 else L[n:]; o[nm]=[(a,b,r) for a,b,r in c if np.linalg.norm(b-a)>.01]+[(np.array([4.5,1.45*s,1.35]),np.array([4.5,1.45*s,2.10]),.31)]
    return o
