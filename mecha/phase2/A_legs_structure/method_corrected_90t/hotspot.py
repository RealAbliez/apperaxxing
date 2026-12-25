"""Fatigue reading of a solved shell model under D-70 and D-71. At every weld line the stress is read at 0.4 t and 1.0 t from the toe and carried on to it: 1.67 x the first less 0.67 x the second.
Readings whose toe or first point lies inside the thickness of a third plate are left out (D-68).
Weld lines: plates that cross (toe at the surface of the other plate, weld leg left out, on the safe side) and butt joints between two thicknesses in one plane (toe on the joint line), unless both plates are named as cut in one piece. Plates of equal thickness in one plane count as one sheet.
Everywhere else the integration points count as free plate with ground edges, class 125. Rainflow count, EN 1993-1-9 curve with slopes 3 and 5, factor 1.35, thickness factor (25/t)^0.2; twelve directions of the normal stress on both faces.
Classes from knowledge, TO VERIFY at source: 100 crossing, full penetration; 90 fillets that carry load and butt joints with a step; 71 where the root cannot be welded from inside."""
import numpy as np,math,numba as nb,scipy.sparse as sp; from scipy.spatial import cKDTree
AN=np.arange(12)*math.pi/12; CS=np.stack([np.cos(AN)**2,np.sin(AN)**2,2*np.cos(AN)*np.sin(AN)]).astype(np.float32); R3=math.sqrt(3)
@nb.njit(cache=False)
def rain(x,c):
    D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    for v in x:
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]):
            r=abs(st[n-2]-st[n-3]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.); st[n-3]=st[n-1]; n-=2
    for i in range(n-1): r=abs(st[i+1]-st[i]); dm+=.5*((r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.))
    return dm
def one(r,c):
    """damage of one full range, array"""
    r=np.abs(r); D=.737*c; return np.where(r>D,(r/c)**3/2e6,np.where(r>.549*D,(r/D)**5/5e6,0.))
class Lines:
    def __init__(s,T,names,cross=100.,butt=90.,closed=(),closed_class=71.,one_piece=(),skip=()):
        """T: read_toe.Toe. names: plate names. closed: beginnings of plate names whose joints cannot be welded from inside. one_piece: sets of name beginnings cut from one plate"""
        X=T.X; pl=T.pl; tk=np.array([T.t[p] for p in pl],float); nr=T.n; cen=np.array([X[e[:n]].mean(0) for e,n in zip(T.E,T.nc)]); pn=np.array([str(names[p]) for p in pl]); ne=len(pl); s.pn,s.cen,s.tk=pn,cen,tk; ed={}
        for k,e in enumerate(T.E):
            c=e[:T.nc[k]]; [ed.setdefault((min(a,b),max(a,b)),[]).append(k) for a,b in zip(c,np.roll(c,-1))]
        tree={}
        for p in np.unique(pl): e=np.nonzero(pl==p)[0]; tree[p]=(e,cKDTree(cen[e]))
        def buried(p,x):
            """x lies inside the thickness of a third plate that crosses plate p: no surface there"""
            if p not in T.lines: return False
            A,B,o=T.lines[p]; d=B-A; w=np.clip(((x-A)*d).sum(1)/(d*d).sum(1),0,1); return bool((np.linalg.norm(x-A-w[:,None]*d,axis=1)<o-.01).any())
        def at(p,x):
            e,q=tree[p]
            for k in e[np.atleast_1d(q.query(x,k=min(10,len(e)))[1])]:
                c=X[T.E[k][:T.nc[k]]]
                if len(c)==3:
                    A=np.stack([c[1]-c[0],c[2]-c[0]],1); (u,v),*_=np.linalg.lstsq(A,x-c[0],rcond=None)
                    if u>-.02 and v>-.02 and u+v<1.02: a,b=2*(u-1/6),2*(v-1/6); return k,(1-a-b,a,b,0.)
                else:
                    u=v=0.
                    for _ in range(12):
                        N=np.array([(1-u)*(1-v),(1+u)*(1-v),(1+u)*(1+v),(1-u)*(1+v)])/4; J=np.stack([np.array([-(1-v),(1-v),(1+v),-(1+v)])@c,np.array([-(1-u),-(1+u),(1+u),(1-u)])@c],1)/4; G=J.T@J; r=J.T@(x-N@c); dt=G[0,0]*G[1,1]-G[0,1]**2; du,dv=(G[1,1]*r[0]-G[0,1]*r[1])/dt,(G[0,0]*r[1]-G[0,1]*r[0])/dt; u+=du; v+=dv
                        if abs(u)>3 or abs(v)>3 or abs(du)+abs(dv)<1e-6: break
                    if max(abs(u),abs(v))<1.02: a,b=u*R3,v*R3; return k,((1-a)*(1-b)/4,(1+a)*(1-b)/4,(1-a)*(1+b)/4,(1+a)*(1+b)/4)
            return None
        isc=lambda n: any(n.startswith(q) for q in closed); same=lambda a,b: any(any(a.startswith(q) for q in g) and any(b.startswith(q) for q in g) for g in one_piece)
        r4,c4,v4,G4=[],[],[],[]; ro,co,va,I=[],[],[],[]; poor=np.zeros(ne,bool); s.short=0; s.none=0; s.hid=0; n=0
        for (a,b),ks in ed.items():
            for k in ks:
                if pn[k] in skip: continue
                oc=[m for m in ks if pl[m]!=pl[k] and abs(nr[m]@nr[k])<.94]; ob=[m for m in ks if pl[m]!=pl[k] and abs(nr[m]@nr[k])>=.94 and abs(tk[m]-tk[k])>.5 and not same(pn[k],pn[m])]
                if not oc and not ob: continue
                A,B=X[a],X[b]; l=(B-A)/np.linalg.norm(B-A); d=np.cross(nr[k],l); mid=(A+B)/2; d*=np.sign(d@(cen[k]-mid)); T_=tk[k]; o=max(tk[m] for m in oc)/2 if oc else 0.; 
                if buried(pl[k],mid+d*o) or buried(pl[k],mid+d*(o+.4*T_)): s.hid+=1; continue
                q0=at(pl[k],mid+d*(o+.4*T_))
                if q0 is None: poor[k]=True; s.none+=1; continue
                q1=at(pl[k],mid+d*(o+T_))
                if q1 is None: s.short+=1; w=((q0,1.),)
                else: w=((q0,1.67),(q1,-.67))
                if oc:      # for the weld itself: stress at 0.4 t, square to the weld and along it. Only plates that end at the weld, or that are thinner than the one they cross and so are cut there
                    x1=np.array([1.,0,0])-nr[k][0]*nr[k]; x1=x1 if np.linalg.norm(x1)>.002 else np.array([0,0,1.])-nr[k][2]*nr[k]; x1/=np.linalg.norm(x1); y1=np.cross(nr[k],x1); o_=oc[int(np.argmax([tk[q] for q in oc]))]; two=sum(pl[q]==pl[k] for q in ks)>1; m_=len(G4)
                    if not two or T_<tk[o_]: r4+=[m_]*4; c4+=[4*q0[0]+i for i in range(4)]; v4+=list(q0[1]); G4.append((k,o_,d@x1,d@y1,*(mid+d*o)))
                for (e,W),f in w: ro+=[n]*4; co+=[4*e+i for i in range(4)]; va+=[f*x for x in W]
                m=oc[int(np.argmax([tk[q] for q in oc]))] if oc else ob[0]; cl=butt if not oc else closed_class if isc(pn[k]) or isc(pn[m]) else cross; I.append((k,1 if oc else 2,cl,T_ if oc else min(T_,tk[m]),*(mid+d*o),m)); n+=1
        s.nl=n; ins=T.inside()
        for k in range(ne):
            if pn[k] in skip: continue
            for i in range(4 if T.nc[k]==4 else 3):
                if ins[k,i]: continue
                ro.append(n); co.append(4*k+i); va.append(1.); I.append((k,3 if poor[k] else 0,min(cross,butt) if poor[k] else 125.,tk[k],*cen[k],-1)); n+=1
        s._w(ne,r4,c4,v4,G4); I=np.array(I,float); s.k=I[:,0].astype(int); s.kind=I[:,1].astype(int); s.cat=I[:,2]; s.x=I[:,4:7]; s.other=I[:,7].astype(int); s.cl=s.cat*np.minimum(1,(25/I[:,3])**.2)/1.35; s.M=sp.csr_matrix((np.array(va,np.float32),(ro,co)),(n,4*ne)); s.n=n; print(f'   weld lines read: {s.nl} plate sides ({int((s.kind==2).sum())} at butt joints with a step), {s.short} without room for the second point, {s.none} without room for the first (integration points at the weld class there), {s.hid} left out because they lie inside a third plate; {n-s.nl} integration points')
    def _w(s,ne,r4,c4,v4,G4): s.G4=np.array(G4,float); s.M4=sp.csr_matrix((np.array(v4,np.float32),(r4,c4)),(len(G4),4*ne))
    def units(s,S):
        """S (steps, elements, 4, 3, 6) -> (steps, readings, 2 faces, 3 stresses)"""
        o=np.zeros((len(S),s.n,2,3),np.float32)
        for i in range(len(S)): o[i]=(s.M@np.asarray(S[i][:,:,[0,2]][...,[0,1,3]],np.float32).reshape(-1,6)).reshape(s.n,2,3)
        return o
    def welds(s,F,fu=770.,fy=650.):
        """F: stress field (elements, 4, 3, 6) of one load. For every plate that ends at a weld: use of a full penetration weld (as strong as the plate), and the sum of throats that fillets would need, as a share of the plate thickness (EN 1993-1-8 directional method, matching filler, 1.25; plate bending as a couple of the two fillets; from knowledge, TO VERIFY)"""
        q=(s.M4@np.asarray(F[...,[0,1,3]],float).reshape(-1,9)).reshape(-1,3,3); c,v=s.G4[:,2],s.G4[:,3]; n=q[...,0]*c[:,None]**2+q[...,1]*v[:,None]**2+2*q[...,2]*(c*v)[:,None]; t=(q[...,1]-q[...,0])*(c*v)[:,None]+q[...,2]*(c*c-v*v)[:,None]; nm,tm=n[:,1],t[:,1]; nb_=abs(n[:,2]-n[:,0])/2; full=(nm**2+3*tm**2)/fy**2+nb_/(1.5*fy); need=np.sqrt(2*(abs(nm)+nb_/3)**2+3*tm**2)/(fu/1.25); return full,need
    def where(s,r): return {0:'free plate',1:'weld to '+(s.pn[s.other[r]] if s.other[r]>=0 else ''),2:'butt joint to '+(s.pn[s.other[r]] if s.other[r]>=0 else ''),3:'at a weld, no room for the two points'}[int(s.kind[r])]
def cutting(L,mix,h,un,TT,hours=3000.,extra=None,mask=None,ntop=250,per=3,ev=((40.,2**.5*91.7),(5.,1.3*141.4))):
    """mix: [(share of time, U (7, readings, 2, 3) MPa per kN)]. h (poses x 8 force lines, time, 7). extra: damage (readings, 2, 12) from elsewhere at the same place and direction, added before the worst direction is taken.
    ev: (events an hour, range in kN of tool force). Returns reading -> (damage with the worst force line kept for the whole life, with the mean of the lines, largest range, the part from elsewhere)"""
    nd=8; npose=len(h)//nd; reps=hours*3600/TT/npose; rk=np.zeros((nd,L.n,24),np.float32); Q=[(w,(U@CS).reshape(7,L.n,24)) for w,U in mix]; cv=[]
    for i in range(len(h)): w,v=np.linalg.eigh(np.cov(h[i].T)); cv.append((v*np.sqrt(np.maximum(w,0))).T.astype(np.float32))
    for w,q in Q:
        q_=q.reshape(7,-1)
        for i in range(len(h)): rk[i%nd]+=w*(((cv[i]@q_)**2).sum(0)**2.5).reshape(L.n,24)
    r=rk.max(0)/L.cl[:,None]**5; bd=r.argmax(1); ok=np.ones(L.n,bool) if mask is None else mask; top=np.where(ok,r.max(1),0); sel=set(np.argsort(-top)[:ntop].tolist()); ex=None if extra is None else extra.reshape(L.n,24)
    if ex is not None: et=np.where(ok,ex.max(1),0); sel|=set(np.argsort(-et)[:80].tolist())
    P=L.pn[L.k]
    for g in np.unique(P[ok]):
        e=np.nonzero((P==g)&ok)[0]; sel|=set(e[np.argsort(-top[e])[:per]].tolist())
        if ex is not None: sel|=set(e[np.argsort(-et[e])[:per]].tolist())
    out={}
    for r_ in sorted(sel):
        dd={int(bd[r_])}|({int(ex[r_].argmax())} if ex is not None else set()); best=(-1.,0.,0.,0.)
        for j in dd:
            d=np.zeros(nd); g=0.
            for w,q in Q:
                s=q[:,r_,j].astype(float)
                for i in range(len(h)):
                    x=(h[i]@s).astype(float); g=max(g,float(np.ptp(x))); d[i%nd]+=w*(reps*rain(x,L.cl[r_])+sum(n*hours/npose*float(one(f*(un[i]@s),L.cl[r_])) for n,f in ev))
            e=0. if ex is None else float(ex[r_,j])
            if d.max()+e>=best[0]: best=(float(d.max()+e),float(d.mean()+e),g,e)
        out[r_]=best
    return out
