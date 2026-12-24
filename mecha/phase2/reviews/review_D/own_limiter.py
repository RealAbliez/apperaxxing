"""Review D: own time simulation of the feed limiter. The 10-freedom model of own_dyn.py; oil columns fed at the speed that moves the drum at v along the feed with the tool pitch held.
Rock: push = c x depth^2 (25 picks, Goktan force), c for 200 MPa; unloading at once. Push 52 kN when the drum meets an inclusion, or a void of given width. Trip at 'trip', feed stops 'delay' later.
sense 'picks': the trip sees the push at the picks, as limiter.py line 'rd=F' does. sense 'hitch': it sees what passes the hitch, which is what the load pins measure (push less the cutter's inertia)."""
from own_dyn import *
FT=72e3; F0=150/(math.pi*.85*65/60)*1e3; a_=math.radians(75/2+10); cr_=lambda ucs:25*4*math.pi*ucs/12*1e6*math.sin(a_)**2/math.cos(a_); DIRS=(0,-30,-60,-90,30); CUP=np.array([CY[k][0]*AB(k)*b*1e5 for k,b in (('lift',130),('stick',58),('tilt',130))]); CDN=np.array([CY[k][0]*AR(k)*b*1e5 for k,b in (('lift',122),('stick',99),('tilt',51))])
def setup(z=.08,kh=5e6):
    C=[]
    for k,q in POS.items():
        M,K,JD,G,kc,arm,g=model(q,kh=kh); w2,V=eigh(K,M); Cd=M@V@np.diag(2*z*np.sqrt(w2))@V.T@M; Mi=np.linalg.inv(M); m={x[0]:x for x in arm}; Jc=m['cutter'][3]
        for d in DIRS:
            e=np.array([math.cos(math.radians(d)),0,math.sin(math.radians(d))]); J3=JD[:,[7,8,9]]; om=np.linalg.lstsq(np.vstack([J3[[0,2]],[0,0,1e3]]),np.r_[e[[0,2]],0],rcond=None)[0]; yd=G[:,[7,8,9]]@om      # tool pitch rate zero
            pj=[np.hypot(*(g['D']-g[j])) for j in 'SEW']; C.append((k,d,Mi,K,Cd,JD.T@e,Jc.T@e,G,kc,yd,np.r_[np.zeros(7),om],pj,m['cutter'][1],np.array([cyl(q,np.zeros(2))[0][j][0]*1e3 for j in ('lift','stick','tilt')])))
    return C
def sim(C,v=.020,gap=None,trip=90e3,delay=.060,sense='picks',ucs=200.,T=.45,dt=1e-4,F00=F0,relief=False,tv=.010):
    n=len(C); S_=lambda i:np.stack([c[i] for c in C]); Mi,K,Cd,Je,Jc,G,kc,yd,vd=[S_(i) for i in range(2,11)]; mc=C[0][12]/GROW; c=cr_(ucs); d0=math.sqrt(F00/c) if gap is None else -gap
    x=np.zeros((n,10)); w=np.zeros((n,10)); y=np.zeros((n,3)); dm=np.full(n,max(d0,0.)); tt=np.full(n,np.inf); pp=np.full(n,F00); ph=np.zeros(n); GT=np.swapaxes(G,1,2); Gc=G[:,:,[7,8,9]]; f0=np.linalg.solve(np.swapaxes(Gc,1,2),Je[:,7:10,None])[:,:,0]*F00; HO=S_(13); acc=np.zeros((n,10))
    for i in range(int(T/dt)):
        t=i*dt; s=np.einsum('nj,nj->n',Je,x)+d0; dm=np.maximum(dm,s); F=c*dm**2*np.clip((s-dm+.001)/.001,0,1); go=(t<tt+delay); vy=(v*go)[:,None]
        # K already holds the cylinder springs at zero oil travel; oil travel y pushes with kc*y
        f=np.einsum('nij,nj->ni',GT,kc*y)-np.einsum('nij,nj->ni',K,x)-np.einsum('nij,nj->ni',Cd,w-vd*vy)-Je*(F-F00)[:,None]; acc=np.einsum('nij,nj->ni',Mi,f); h=np.abs(F+mc*np.einsum('nj,nj->n',Jc,acc))
        pp=np.maximum(pp,F); ph=np.maximum(ph,h); r=F if sense=='picks' else h; tt=np.where((r>trip)&np.isinf(tt),t,tt); w=w+acc*dt; x=x+w*dt; y=y+yd*vy*dt
        if relief: fs=HO+f0+kc*(y-np.einsum('nij,nj->ni',G,x)); y=y-(np.maximum(fs-CUP,0)+np.minimum(fs+CDN,0))/kc/tv*dt
    return pp,ph,tt
RS=lambda p:np.sqrt(p*p+np.minimum(p,FT)**2)/1e3
if __name__=='__main__':
    C=setup(); O={}; GP=(None,.005,.01,.015,.02,.03,.05,.1,.2); print(len(C),'cases')
    for lab,kw in (('90 kN, 60 ms, trip sees the picks (as C)',{}),('90 kN, 60 ms, trip sees the hitch pins',dict(sense='hitch')),('90 kN, 72 ms, hitch pins',dict(sense='hitch',delay=.072)),('90 kN, 100 ms, hitch pins',dict(sense='hitch',delay=.1)),('80 kN, 60 ms, hitch pins',dict(sense='hitch',trip=80e3)),('97 kN (pins low), 72 ms, 24 mm/s, hitch pins',dict(sense='hitch',trip=97e3,delay=.072,v=.024)),('jam 67 mm/s, three spools, reliefs act',dict(v=.067,relief=True)),('stop fails, 20 mm/s, reliefs only',dict(v=.02,relief=True,delay=9.)),('one jammed spool 25 mm/s, reliefs act',dict(v=.025,relief=True))):
        a=[];b=[];w=[]
        for g_ in GP: p,h,tt=sim(C,gap=g_,T=.45 if g_ is None or g_<.02 else .45,**kw); i=h.argmax(); a.append(RS(p).max()); b.append(RS(h).max()); w.append((g_,C[i][0],C[i][1]))
        i=int(np.argmax(b)); O[lab]=dict(picks=round(max(a)),hitch=round(max(b)),case=w[i],by_gap=[round(x) for x in b]); print(f'{lab:50s} picks {max(a):4.0f}  hitch {max(b):4.0f} kN  {w[i]}  by gap {O[lab]["by_gap"]}',flush=True)
    json.dump(O,open(H/'own_limiter.json','w'),indent=1)
