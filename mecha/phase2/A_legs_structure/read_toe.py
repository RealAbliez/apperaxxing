"""Reads a solved shell model under the common rule D-53: mid-plate stress no nearer to a weld toe than one plate thickness or half a thickness plus 12 mm, whichever is less.
The toe is put at the surface of the other plate, weld leg left out, which is on the safe side. Free edges and holes are read right up to the edge; so are butt joints between plates in one plane.
Stress is carried from the integration points to the reading points inside each element by its own bilinear (quad) or linear (triangle) field."""
import numpy as np,re,math
from fe import vm
def mesh(inp):
    """nodes, elements and plate numbers from the solver input"""
    X={}; E={}; mode=None; pl={}; t={}
    for l in open(inp):
        if l[0]=='*':
            m=re.match(r'\*ELEMENT.*ELSET=P(\d+)',l); q=re.match(r'\*SHELL SECTION,ELSET=P(\d+)',l); mode=('E',int(m[1])) if m else ('T',int(q[1])) if q else ('N',) if l.startswith('*NODE,') else None
            if l.startswith('*STEP'): break
            continue
        if mode is None: continue
        if mode[0]=='N': a=l.split(','); X[int(a[0])]=[float(v) for v in a[1:4]]
        elif mode[0]=='E': a=[int(v) for v in l.split(',')]; E[a[0]-1]=a[1:]; pl[a[0]-1]=mode[1]
        elif mode[0]=='T': t[mode[1]]=float(l)
    Y=np.zeros((max(X)+1,3)); 
    for k,v in X.items(): Y[k]=v
    n=len(E); return Y,[np.array(E[k]) for k in range(n)],np.array([pl[k] for k in range(n)]),t
class Toe:
    def __init__(s,inp,pn=None):
        s.X,s.E,s.pl,s.t=mesh(inp); X=s.X; s.nc=np.array([len(e)//2 for e in s.E]); s.n=np.array([np.cross(X[e[1]]-X[e[0]],X[e[2]]-X[e[0]]) for e in s.E]); s.n/=np.linalg.norm(s.n,axis=1)[:,None]; ed={}
        for k,e in enumerate(s.E):
            c=e[:s.nc[k]]; [ed.setdefault((min(a,b),max(a,b)),[]).append(k) for a,b in zip(c,np.roll(c,-1))]
        s.lines={}      # plate -> welded lines: two ends, half thickness of the thickest plate that crosses there
        for (a,b),ks in ed.items():
            for p in set(s.pl[ks]):
                own=[k for k in ks if s.pl[k]==p]; oth=[k for k in ks if s.pl[k]!=p and abs(s.n[k]@s.n[own[0]])<.94]
                if oth: s.lines.setdefault(p,[]).append((X[a],X[b],max(s.t[s.pl[k]] for k in oth)/2))
        s.lines={p:(np.array([q[0] for q in v]),np.array([q[1] for q in v]),np.array([q[2] for q in v])) for p,v in s.lines.items()}
    def h(s,k): c=s.X[s.E[k][:s.nc[k]]]; return float(np.linalg.norm(c-np.roll(c,-1,0),axis=1).mean())
    def inside(s):
        """(elements, 4): integration points that lie inside the thickness of a plate crossing there, where this plate has no surface"""
        o_=np.zeros((len(s.E),4),bool); r=1/math.sqrt(3); g4=np.array([[(1-u)*(1-v),(1+u)*(1-v),(1+u)*(1+v),(1-u)*(1+v)] for u,v in ((-r,-r),(r,-r),(-r,r),(r,r))])/4; g3=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3],[1/6,1/6,2/3]])
        for p,(A,B,o) in s.lines.items():
            for k in np.nonzero(s.pl==p)[0]:
                c=s.X[s.E[k][:s.nc[k]]]; near=np.linalg.norm((A+B)/2-c.mean(0),axis=1)<np.linalg.norm(B-A,axis=1)/2+s.h(k)+o; 
                if near.any(): P=(g4 if s.nc[k]==4 else g3)@c; a,b,q=A[near],B[near],o[near]; d=b-a; w=np.clip(((P[:,None]-a)*d).sum(2)/(d*d).sum(1),0,1); o_[k]=(np.linalg.norm(P[:,None]-a-w[:,:,None]*d,axis=2)<q-.01).any(1)
        return o_
    def points(s,k,m=9):
        """reading points of element k that the rule allows, and their weights on its integration points; none if the whole element lies too near a toe"""
        c=s.X[s.E[k][:s.nc[k]]]; g=np.linspace(-1,1,m)
        if s.nc[k]==4: x,y=[q.ravel() for q in np.meshgrid(g,g)]; N=np.stack([(1-x)*(1-y),(1+x)*(1-y),(1+x)*(1+y),(1-x)*(1+y)],1)/4; r3=math.sqrt(3); u,v=x*r3,y*r3; W=np.stack([(1-u)*(1-v),(1+u)*(1-v),(1-u)*(1+v),(1+u)*(1+v)],1)/4
        else: x,y=[q.ravel() for q in np.meshgrid((g+1)/2,(g+1)/2)]; q=x+y<=1.0001; x,y=x[q],y[q]; N=np.stack([1-x-y,x,y],1); a,b=2*(x-1/6),2*(y-1/6); W=np.stack([1-a-b,a,b,0*a],1)
        P=N@c; p=s.pl[k]; t=s.t[p]; ok=np.ones(len(P),bool)
        if p in s.lines:
            A,B,o=s.lines[p]; near=np.linalg.norm((A+B)/2-c.mean(0),axis=1)<np.linalg.norm(B-A,axis=1)/2+3*s.h(k)+60; A,B,o=A[near],B[near],o[near]
            if len(A): d=B-A; w=np.clip(((P[:,None]-A)*d).sum(2)/(d*d).sum(1),0,1); D=np.linalg.norm(P[:,None]-A-w[:,:,None]*d,axis=2); ok=(D>=o+min(t,t/2+12)-.01).all(1)
        return P[ok],W[ok]
    def read(s,k,sig):
        """sig (cases, 4 points, 3 layers, 6): largest mid-plate stress, the case and the place, and the face stress at allowed points"""
        P,W=s.points(k)
        if not len(P): return 0.,0,None,0.
        q=np.einsum('pi,cild->cpld',W,np.asarray(sig,float)); v=vm(q); m=v[:,:,1]; i,j=np.unravel_index(m.argmax(),m.shape); return float(m[i,j]),int(i),P[j],float(v[:,:,[0,2]].max())
def table(T,S,V,M,members,stop=1.35):
    """S (steps, elements, 4, 3, 6), V (cases, steps), M: largest mid-plate stress of each element at its integration points. For each group of elements: reading under D-53, place, case, face stress at allowed points, element size there"""
    o={}
    for g,e in members.items():
        b=(0.,0,None,0.,0.); fc=0.
        for k in e[np.argsort(-M[e])]:
            if M[k]*stop<b[0]: break
            m,i,p,f=T.read(k,np.tensordot(V,S[:,k],1)); fc=max(fc,f)
            if m>b[0]: b=(m,i,p,f,T.h(k))
        o[g]=(b[0],b[2],b[1],fc,b[4])
    return o
