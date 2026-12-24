"""Review D: whole machine in stall and under short overloads at the lightest cutting mass. Own limit-load sliding check (linear programme, 32-sided friction polygon, least-norm foot loads) and own time simulation
(rigid body, eight feet, leg springs 14.8 MN/m vertical and kh horizontal, friction 0.6 x foot load). Masses from params with C's arm masses, no growth allowance, no water, 30 % fuel. 10 deg bench."""
from own_dyn import *
from scipy.optimize import linprog,nnls
A3={'boom with':3473,'stick with':2455,'tool adapter':399}; G9=9.81; MU=.6; TH=math.radians(10)
def items():
    o=[]
    for i in MC['masses']:
        k=i['kg']
        for n_,v in A3.items(): k=v if i['name'].startswith(n_) else k
        if 'water tank' in i['name']: k-=700
        if i['name'].startswith('fuel'): k-=round(.7*550*.84)
        o.append((k,np.array(i.get('pos_mine',i['pos']),float),bool(i.get('slews'))))
    return o
IT=items(); MT=sum(k for k,*_ in IT)
def cog(psi):
    c,s=math.cos(psi),math.sin(psi); return sum(k*(np.array([AX+(p[0]-AX)*c-p[1]*s,(p[0]-AX)*s+p[1]*c,p[2]]) if sl else p) for k,p,sl in IT)/MT
def split(q,N):
    A=np.vstack([np.ones(8),FEET.T]); b=N*np.array([1,*q]); f=A.T@np.linalg.solve(A@A.T,b)
    if f.min()<-1e-6: f=nnls(np.vstack([A*1e4/N,np.eye(8)/N]),np.r_[b*1e4/N,np.zeros(8)])[0]
    return f
NG=32; DD=np.stack([np.cos(2*np.pi*np.arange(NG)/NG),np.sin(2*np.pi*np.arange(NG)/NG)],1)
def fos(p,F,az,psi):
    g=MT*G9*np.array([math.sin(TH)*math.cos(az),math.sin(TH)*math.sin(az),-math.cos(TH)]); R=g+F; c=cog(psi); Mo=np.cross(c,g)+np.cross(p,F); N=-R[2]; q=np.array([Mo[1],-Mo[0]])/N; cap=MU*split(q,N)*math.cos(math.pi/NG)
    A=np.zeros((3,17)); A[0,0:16:2]=1; A[1,1:16:2]=1; A[2,0:16:2]=-FEET[:,1]; A[2,1:16:2]=FEET[:,0]; A[:,16]=[R[0],R[1],Mo[2]]; Gm=np.zeros((8*NG,17))
    for i in range(8): Gm[i*NG:(i+1)*NG,2*i:2*i+2]=DD
    r=linprog(np.r_[np.zeros(16),-1],A_ub=Gm,b_ub=np.repeat(cap,NG),A_eq=A,b_eq=np.zeros(3),bounds=[(None,None)]*16+[(0,50)],method='highs'); return r.x[16]
PTS={**{k:v for k,v in MC['tool']['cut_points'].items() if not k.endswith('R')},'top_strip':[6.2,.72,6.0],'toe_strip':[6.2,.72,.425]}
def stall(F):
    c=[]
    for n_,p in PTS.items():
        p=np.array(p,float); psi=math.atan2(p[1],p[0]-AX)
        for az in range(0,360,45):
            for el in range(-90,91,30):
                for fa in (range(0,360,30) if abs(el)<90 else (0,)): c.append((n_,az,el,fa,p,psi))
    f=lambda x,az,el,fa: fos(x[4],F*np.array([math.cos(math.radians(el))*math.cos(math.radians(fa)),math.cos(math.radians(el))*math.sin(math.radians(fa)),math.sin(math.radians(el))]),math.radians(az),x[5])
    v=sorted(((f(x,x[1],x[2],x[3]),i) for i,x in enumerate(c)),key=lambda t:t[0])[:8]; b=(9,)
    for _,i in v:
        x=c[i]; s=(9,x[1],x[2],x[3])
        for st in (15,5):
            cand=[(f(x,s[1]+a,max(-90,min(90,s[2]+e)),s[3]+h_),s[1]+a,max(-90,min(90,s[2]+e)),s[3]+h_) for a in (-st,0,st) for e in (-st,0,st) for h_ in (-st,0,st)]; s=min([s]+cand)
        b=min(b,(s[0],x[0],*s[1:]))
    return b
def dyn(Pk,tau,side,kh=5e6,kv=14.8e6,karm=None,base=73.4e3,z=.08,dt=1e-3,step=60,after=2.5):
    cs=[]
    for n_,p in PTS.items():
        p=np.array(p,float); psi=math.atan2(p[1],p[0]-AX); a=np.array([math.cos(psi),math.sin(psi),0]); s=np.array([-a[1],a[0],0]); cg=cog(psi)
        for el in range(0,360,step):
            for sg in (1,-1):
                for az in range(0,360,45): r=math.radians; cs.append((p-cg,-cg,math.cos(r(el))*a+math.sin(r(el))*np.array([0,0,1.]),sg*s,np.array([math.sin(TH)*math.cos(r(az)),math.sin(TH)*math.sin(r(az)),-math.cos(TH)]),(n_,el,sg,az)))
    n=len(cs); T=np.stack; rt=T([c[0] for c in cs]); r0=T([c[1] for c in cs]); e=T([c[2] for c in cs]); s=T([c[3] for c in cs]); g=T([c[4] for c in cs])*MT*G9; r=np.concatenate([np.repeat(FEET[None],n,0),np.zeros((n,8,1))],2)+r0[:,None]
    I=MT*np.array([4.8,9.1,12.4]); cv,ch=2*z*np.sqrt(np.array([kv,kh])*MT/8); x=np.zeros((n,3)); x[:,2]=-MT*G9/8/kv; q=np.zeros((n,3)); v=np.zeros((n,3)); w=np.zeros((n,3)); an=np.zeros((n,8,2)); u0=None; q0=None; a0=None
    for i in range(int((1+tau+after)/dt)):
        t=i*dt-1; d=x[:,None]+np.cross(q[:,None],r); dd=v[:,None]+np.cross(w[:,None],r); N=np.where(d[...,2]<0,np.maximum(-kv*d[...,2]-cv*dd[...,2],0),0); H_=kh*(an-d[...,:2])-ch*dd[...,:2]*(N>0)[...,None]; m=np.linalg.norm(H_,axis=2); k=np.minimum(1,MU*N/np.maximum(m,1e-9)); H_*=k[...,None]; an=np.where((k<1)[...,None],d[...,:2]+H_/kh,an)
        on=0<=t<tau; tp=x+np.cross(q,rt)
        if t>=0 and a0 is None: a0=an.copy()
        if t>=0 and u0 is None: u0=d[...,:2].copy(); q0=q.copy(); t0=tp.copy()
        P=np.full(n,Pk if on else base*min(1,(t+1)/.5))
        if on and karm: P=np.maximum(P+karm*np.einsum('nj,nj->n',tp-t0,e)*-1,0)
        Ft=P[:,None]*e+(side if on else 0)*s; Fo=np.concatenate([H_,N[...,None]],2); v=v+(Fo.sum(1)+g+Ft)/MT*dt; w=w+(np.cross(r,Fo).sum(1)+np.cross(rt,Ft))/I*dt; x=x+v*dt; q=q+w*dt
    s_=np.linalg.norm((x[:,None]+np.cross(q[:,None],r))[...,:2]-u0,axis=2).max(1)*1e3      # lasting shift of the body at any foot once the sway has died away
    j=int(s_.argmax()); return float(s_.max()),cs[j][5]
if __name__=='__main__':
    O=json.load(open(H/'own_slide.json')) if '--slide' in sys.argv else dict(mass=MT); O={k:v for k,v in O.items() if not k.startswith(('slide mm','151 kN, 66'))}; print('mass',MT)
    for F,n_ in ((M2*1e3,'M2 141.4 kN any direction'),(M1*1e3,'M1 91.7 kN'),(170e3,'170 kN any direction')) if '--slide' not in sys.argv else (): b=stall(F); O['sliding '+n_]=[round(float(b[0]),3),*map(str,b[1:])]; print('sliding factor',n_,b)
    for kh in (5e6,1.1e6):
        for Pk in (141e3,151e3,180e3): row=[dyn(Pk,ta,.2*Pk,kh=kh) for ta in (.05,.1,.2,.5)]; O[f'slide mm, {Pk/1e3:.0f} kN, 20 % side, kh {kh/1e6}']=[round(x[0],1) for x in row]; print(f'{Pk/1e3:.0f} kN, 20 % side, legs {kh/1e6} MN/m: lasting shift mm at 0.05/0.1/0.2/0.5 s',[round(x[0],1) for x in row],row[-1][1],flush=True)
    r=dyn(151e3,.1,66e3),dyn(151e3,.5,66e3); O['151 kN, 66 side']=[round(x[0],1) for x in r]; print('151 kN with 66 kN sideways, 0.1/0.5 s',O['151 kN, 66 side'])
    json.dump(O,open(H/'own_slide.json','w'),indent=1)
