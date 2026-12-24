"""Package C (CR-C10): how far the machine slides and tilts under a short overload at the tool. Rigid body, six degrees of freedom, on eight feet: vertical springs that can lift off, horizontal springs that slip
at friction 0.6 x foot load. Lightest cutting mass: params P2-0.8 with ballast, no growth allowance, water tank empty, fuel at 30 % (as loads/light_mass.py), with this folder's arm masses, 10 deg bench sloping in the worst of eight directions, all ten cut points, force in the arm plane every 15 deg plus 66 kN sideways (slew relief).
Writes slide_data.json. Run: python slide.py (about 3 min)"""
import json,math,sys,numpy as np
import arm as A
from arm import f,P,M
KV,KH,Z,MU=14.8e6,5e6,.08,P['site']['mu_mine']['value']; TH=math.radians(P['site']['slope_mine_deg']['value']); G=9.81; SIDE=66e3; BASE=73.3e3; O={}
def machine():
    c=M(); c.pop('max_mass_kg',None); d=json.load(open(A.HERE/'arm_data.json'))['mass_kg']
    for i in c['masses']:
        for k,v in (('boom with','boom_assembly'),('stick with','stick_assembly'),('tool adapter','hitch')):
            if i['name'].startswith(k): i['kg']=d[v]
        if 'water tank' in i['name']: i['kg']-=700
        if i['name'].startswith('fuel'): i['kg']-=round(.7*550*.84)
    c['tool']['cut_points'].update(top_strip=[6.2,.72,6.0],toe_strip=[6.2,.72,.425]); return c,sum(i['kg'] for i in c['masses'])
def cases(c,side=SIDE,step=15):
    o=[]
    for cn,p in c['tool']['cut_points'].items():
        psi=f.heading(c,p); cg=f.cog_slewed(c,psi); a=np.array([math.cos(psi),math.sin(psi),0.]); s=np.array([-a[1],a[0],0.])
        for el in range(-180,180,step):
            e=-(math.cos(math.radians(el))*a+math.sin(math.radians(el))*np.array([0,0,1.]))       # reaction on the machine
            for sg in ((1,-1) if side else (0,)):
                for az in range(0,360,45): o.append((cn,el,sg,az,np.array(p,float)-cg,-cg,e,sg*s,np.array([math.sin(TH)*math.cos(math.radians(az)),math.sin(TH)*math.sin(math.radians(az)),-math.cos(TH)])))
    return o
def run(c,cs,Pk,tau,side=SIDE,karm=None,after=.5,dt=5e-4,settle=1.0):
    """tool force steps from the mean cutting force to Pk (N) for tau seconds and back; karm: force falls by karm x movement of the tool point. Returns largest foot slip and body tilt per case"""
    m=sum(i['kg'] for i in c['masses']); F=np.array([l['foot'] for l in c['legs']],float); n=len(cs); rt=np.stack([x[4] for x in cs]); cg=np.stack([-x[5] for x in cs]); e=np.stack([x[6] for x in cs]); s=np.stack([x[7] for x in cs]); gv=np.stack([x[8] for x in cs])*m*G
    r=np.concatenate([np.repeat(F[None],n,0)-cg[:,None,:2],np.repeat(-cg[:,None,2:],8,1)],2); I=m*np.array([(3.5**2+1.5**2)/3,(5**2+1.5**2)/3,(5**2+3.5**2)/3]); cv=2*Z*math.sqrt(KV*m/8); ch=2*Z*math.sqrt(KH*m/8)
    x=np.zeros((n,3)); q=np.zeros((n,3)); v=np.zeros((n,3)); w=np.zeros((n,3)); x[:,2]=-m*G/8/KV; an=np.zeros((n,8,2)); sl=np.zeros(n); tl=np.zeros(n); q0=an0=xt0=u0=None; lift=np.zeros(n)
    for i in range(int((settle+tau+after)/dt)):
        t=i*dt-settle; u=x[:,None]+np.cross(q[:,None],r); ud=v[:,None]+np.cross(w[:,None],r); N=np.maximum(-KV*u[...,2]-cv*ud[...,2],0)*(u[...,2]<0); T=KH*(an-u[...,:2])-ch*ud[...,:2]*(N>0)[...,None]; Tm=np.linalg.norm(T,axis=2); cap=MU*N; k=np.where(Tm>cap,cap/np.maximum(Tm,1e-9),1.); T=T*k[...,None]
        an=np.where((Tm>cap)[...,None],u[...,:2]+T/KH,an)
        ramp=min(1,max(0,(t+settle)/.5)); on=0<=t<tau; tp=x+np.cross(q,rt)
        if t>=0 and q0 is None: q0,an0,xt0,u0=q.copy(),an.copy(),tp.copy(),u[...,:2].copy()
        P_=np.full(n,(Pk if on else BASE*ramp)); 
        if karm and on: P_=np.maximum(P_-karm*np.einsum('nj,nj->n',tp-xt0,e),0)
        Ft=P_[:,None]*e+(side if on else 0)*s; Fo=np.concatenate([T,N[...,None]],2); a_=(Fo.sum(1)+gv+Ft)/m; al=(np.cross(r,Fo).sum(1)+np.cross(rt,Ft))/I; v=v+a_*dt; w=w+al*dt; x=x+v*dt; q=q+w*dt
        if q0 is not None: tl=np.maximum(tl,np.linalg.norm((q-q0)[:,:2],axis=1)); lift=np.maximum(lift,(N<=0).sum(1))
    sl=np.linalg.norm((x[:,None]+np.cross(q[:,None],r))[...,:2]-u0,axis=2).max(1)      # where the machine ends up, back at the mean cutting force: largest shift of the body at any foot
    return sl*1e3,np.degrees(tl),lift
if __name__=='__main__':
    c,m0=machine(); cs=cases(c); print(f"lightest cutting mass {m0/1e3:.1f} t with the strengthened arm; {len(cs)} cases"); O['mass_kg']=round(m0)
    a,b,_=run(c,cs,BASE,.2,side=0); print(f"check, no overload: shift {a.max():.2f} mm, tilt {b.max():.3f} deg"); O['cases']={}
    for lab,sd in (('20 % sideways',.2),('66 kN sideways, slew relief open',None)):
        s0,t0,_=run(c,cs,200e3,.2,side=SIDE if sd is None else sd*200e3); kp=np.unique(np.r_[np.argsort(-s0)[:150],np.argsort(-t0)[:40]]); c2=[cs[i] for i in kp]; print(' ',lab,'worst:',c2[int(np.argmax(s0[kp]))][:4],f'; middle case {np.median(s0):.1f} mm at 200 kN, 0.2 s')
        for Pk in (141e3,151e3,160e3,180e3,250e3):
            row=[]
            for tau in (.05,.1,.2,.3,.5): a,b,l=run(c,c2,Pk,tau,side=SIDE if sd is None else sd*Pk); row.append((round(float(a.max()),1),round(float(b.max()),2),int(l.max())))
            O['cases'][f'{Pk/1e3:.0f} kN, {lab}']=dict(zip(('0.05','0.1','0.2','0.3','0.5'),row)); print(f"  {Pk/1e3:.0f} kN in the arm plane, {lab}, for 0.05/0.1/0.2/0.3/0.5 s: slide "+' / '.join(f'{r[0]:.1f}' for r in row)+' mm; extra tilt '+' / '.join(f'{r[1]:.2f}' for r in row)+' deg; feet lifted '+'/'.join(str(r[2]) for r in row),flush=True)
    print('  jam held: the arm stays pressed against the rock, force falls as the machine gives way; arm stiffness 2 / 5 / 10 / 28 MN/m; shift after 2 s')
    s0,_,_=run(c,cs,200e3,.2,side=40e3); c2=[cs[i] for i in np.argsort(-s0)[:150]]
    for Pk in (151e3,160e3,180e3): r=[round(float(run(c,c2,Pk,2.,side=.2*Pk,karm=k)[0].max()),1) for k in (2e6,5e6,10e6,28e6)]; O[f'jam held {Pk/1e3:.0f} kN, 2 s']=r; print(f'  {Pk/1e3:.0f} kN: slide {r} mm',flush=True)
    json.dump(O,open(A.HERE/'slide_data.json','w'),indent=1)
