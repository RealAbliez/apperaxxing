"""rainflow and EN 1993-1-9 damage, own code; c is the class divided by the factor"""
import numpy as np,numba as nb
@nb.njit
def rain(x,c):
    D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    for v in x:
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]):
            r=abs(st[n-2]-st[n-3]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.); st[n-3]=st[n-1]; n-=2
    for i in range(n-1): r=abs(st[i+1]-st[i]); dm+=.5*((r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.))
    return dm
