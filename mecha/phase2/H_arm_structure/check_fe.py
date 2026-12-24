"""1: load sets of combine.py balance themselves (forces and moments left over, all poses). 2: the shell method against a hand-calculable box beam. Run: python check_fe.py"""
import json,math,sys,numpy as np
from design import *; import fem,fe,combine as C, statics as ST
def balance(part):
    P,load=fem.MODEL[part](); w=[]
    pt={k:(np.array([C.XF*1e3,EO*1e3,0]) if k=='FL' else np.array([*c,(sum(z)/2 if isinstance(z,tuple) else z)])) for k,(n,c,r,z) in load.items()}; cg=np.array(ST.MASS[part]['cg'])*1e3
    for k,q in POSES.items():
        g=geo(q); dl=ST.dead_loads(q,g); F=[('tool',g['D'],np.array([60.,70.,-80.]))]
        nm=dict(boom='boom',stick='stick',hitch='tool')[part]; org=dict(boom=g['S'],stick=g['E'],hitch=g['W'])[part]; a=dict(boom=q[0],stick=q[1],hitch=q[2])[part]
        cs=dict(boom=('boom','hoses'),stick=('stick','guards'),hitch=('hitch',))[part]; L,own=C.partload(part,q,F+dl,g=g); s=np.zeros(3); t=np.zeros(3)
        for n,v in L.items():
            kind,j,d=n.split(); m=2*v; p=pt[j]
            if d in 'xyz':
                f=np.eye(3)['xyz'.index(d)]*100*m; 
                if kind=='sym' and d in 'xy': s+=f; t[2]+=p[0]*f[1]-p[1]*f[0]
                if kind=='anti': s[2]+=f[2]; t+=np.array([p[1]*f[2]-(p[2]*f[1]),p[2]*f[0]-p[0]*f[2],0])
            else: t['xyz'.index(d[1])]+=100e3*v*(2 if d=='mz' else 1)
        for b,x,f in dl:      # own weight at its centre
            for c in cs:
                pc=loc(org,a,ST.MASS[c]['cg'])
                if b==nm and np.hypot(*(x-pc))<1e-6: fl=C.rot(f,a); pl=np.array(ST.MASS[c]['cg'])*1e3; s[:2]+=fl; t[2]+=pl[0]*fl[1]-pl[1]*fl[0]
        w.append(np.r_[s,t/1e3])
    return np.abs(np.array(w)).max(0)
def beam(h=60.):
    """closed box 570 x 678 centre lines, web 24, flange 28, 3.0 m, held at x 0, 100 kN at x 3 000: down (symmetric) and sideways, load as shear in the end diaphragm"""
    y,H2,L=285.,339.,3000.; P=[dict(name='web',t=24.,pts=[(0,-H2,y),(L,-H2,y),(L,H2,y),(0,H2,y)])]+[dict(name=n,t=28.,pts=[(0,s*H2,0),(L,s*H2,0),(L,s*H2,y),(0,s*H2,y)]) for n,s in (('top',1),('bot',-1))]+[dict(name='end',t=30.,pts=[(L,-H2,0),(L,H2,0),(L,H2,y),(L,-H2,y)])]; o={}
    I1=2*(24*678**3/12)+2*28*570*339**2+2*570*28**3/12; I2=2*(28*570**3/12)+2*24*678*285**2
    m=fe.Model(P,h); U=m.X[m.used]; z0=m.used[abs(U[:,2])<.5]; root=m.used[abs(U[:,0])<.5]
    for kind,d,I,c in (('sym',1,I1,339.),('anti',2,I2,285.)):
        m.steps=[];m.sname=[]; ns=m.on('end'); f=np.zeros((len(ns),3)); f[:,d]=5e4/len(ns); m.step('tip',[(ns,f)]); bc=[(n,k) for n in z0 for k in ((3,4,5) if kind=='sym' else (1,2,6))]+[(n,k) for n in root for k in (1,2,3)]; m.run(f'beam_{kind}',bc=sorted(set(bc)))
        x=1500.; e=np.nonzero((abs(m.cen[:,0]-x)<h*.6)&(m.pl==(1 if kind=='sym' else 0)))[0]; e=e[np.argsort(m.cen[e][:,0])]; s=np.abs(m.S[0][e][:,:,1,0].mean(1)); xm=m.cen[e][:,0]; hand=1e5*(L-xm)*c/I
        tip=abs(m.U[0][ns][:,d]).mean(); As=2*(24*678 if kind=='sym' else 28*570); ht=1e5*L**3/(3*2.1e5*I)+1e5*L/(8.077e4*As); o[kind]=dict(fe_MPa=round(float(s.mean()),2),hand_MPa=round(float(hand.mean()),2),fe_tip_mm=round(float(tip),3),hand_tip_mm=round(float(ht),3))
    return o
def superpose(part,size,pose='work r4.6 z2.5'):
    """one real load case solved directly on the antisymmetric half model against the same case added up from unit loads"""
    from fe import vm
    P=fem.Part(part,size); m=P.m; R=C.Res(P.name); k={'boom':'ES','stick':'EW'}[part]; v=dict(zip(R.names,C.Sweep(R,{'a':POSES[pose]}).M[1][:,1]*M1)); U_=m.X[m.used]; z0=m.used[abs(U_[:,2])<.5]
    a,b,f=m.used[np.argmin(U_[:,0])],m.used[np.argmax(U_[:,0])],m.used[np.argmax(U_[:,1]-1e-3*U_[:,2])]; bc=sorted(set([(n,d) for n in z0 for d in (1,2,6)]+[(a,3),(b,3),(f,3)])); ld=[]
    for q in k: ns=P.nodes(q); ld.append(m.spread(ns,P.point(q),[v[f'anti {q} {c}']*1e5 for c in 'xyz']))
    m.steps=[];m.sname=[]; m.step('all',ld); m.run('direct',bc=bc); i=[j for j,n in enumerate(R.names) if n.startswith('anti')]; w=np.array([v[R.names[j]] for j in i]); s1=vm(m.S[0][:,:,1].mean(1)).max(); s2=vm(np.tensordot(w,R.S[i],1)[:,:,1].mean(1)).max(); return dict(direct_MPa=round(float(s1),1),added_MPa=round(float(s2),1))
if __name__=='__main__':
    O={p:np.round(balance(p),3).tolist() for p in ('boom','stick','hitch')}; print('left over, kN and kNm (s, n, y; about s, n, y):',O); O['box beam']=beam(); print(O['box beam']); 
    for p,h in [a.split(':') for a in sys.argv[1:]]: O[f'superposition {p}']=superpose(p,float(h)); print(p,O[f'superposition {p}'])
    json.dump(O,open(HERE/'fe_check.json','w'),indent=1)
