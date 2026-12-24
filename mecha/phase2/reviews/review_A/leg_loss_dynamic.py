"""Review A check 4: peak foot load when a stance leg is lost, against the static W4. Heave, roll, pitch of a rigid body on locked legs (springs that can only push), gravity tipping term included.
Stiffness 16.3 or 10.7 MN/m a leg (package E figures), damping 5 %, box inertia. Worst poses taken from gait_own. Leg lost at once, or its load running out in 0.36 s (28 % per 0.10 s, package B)."""
from gait_own import *
def run(o,p,az,lean,sway,k,fr,lose,K_=16.3e3,ramp_s=0.,start=False,T=2.5):
    g=Gait(o,p,25,az,lean,sway,start); ids,F,G,O,Rb=g.state(k,fr); j=[ID[i] for i in ids].index(lose); X=F[:,:2]-G[:2]; h=G[2]-F[:,2].mean(); n=len(ids); m=Mw/1e3; I=np.diag([m,m*(6.8**2+4)/12,m*(9.6**2+4)/12]); Rz=np.c_[np.ones(n),X[:,1],-X[:,0]]                 # rows: vertical motion at the feet from heave, roll about x, pitch about y
    x0=springs(F,G[:2],W)/K_                                       # initial spring shortening, equal springs
    q=np.zeros(3);v=np.zeros(3);dt=2e-4;pk=0;low=0; C=.05*2*np.sqrt(np.diag(I)*np.array([n*K_,K_*(X[:,1]**2).sum(),K_*(X[:,0]**2).sum()]))
    for i in range(int(T/dt)):
        t=i*dt; keep=np.ones(n); keep[j]=0 if ramp_s==0 else max(0,1-t/ramp_s); N=np.maximum(0,K_*(x0-Rz@q))*keep; Q=Rz.T@N-np.array([W,0,0])+W*h*np.array([0,q[1],q[2]])-C*v; v+=dt*np.linalg.solve(I,Q); q+=dt*v; a=np.delete(N,j).max()
        if a>pk: pk=a; Nk=N.copy()
        if abs(q).max()>1: return 'tips over',None,None,None
    kp=[i for i in range(n) if i!=j]; pr=pressures([ids[i] for i in kp],F[kp],O,Rb,Nk[kp]); return round(float(pk)),[round(float(x)) for x in pr],round(math.degrees(np.hypot(q[1],q[2])),2),round(float(np.delete(N,j).max()))
R={}
for nm,a in (('start from square, trip, L1 up, lose L2',(AH,ramp(.8,8),225,22,.10,3,1,'L2')),('ahead, trip, R1 up, lose R2',(AH,line(1,8),135,22,.10,7,1,'R2')),('ahead, normal lean, R1 up, lose R2',(AH,line(1,8),135,20,.12,7,1,'R2'))):
    for K_ in (16.3e3,10.7e3):
        for rs in (0.,.36): R[f'{nm}; {K_/1e3:.1f} MN/m; load gone in {rs} s']=x=run(*a,K_=K_,ramp_s=rs,start='square' in nm); print(nm,K_,rs,'peak kN, hip knee yaw bar, final extra tilt deg, final kN',x,flush=True)
json.dump(R,open(pathlib.Path(__file__).parent/'leg_loss_dynamic.json','w'),indent=1)
