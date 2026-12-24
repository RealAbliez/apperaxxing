"""Review D, recheck 1: life of chosen spots of the new arm by my own route: solid model unit stresses (rc_fe), own free bodies (rc_loads), own vibration model (rc_dyn), own rainflow. Same rules as package H so that figures compare:
3 000 h, 65 rpm, 50 % swing (0.85/0.40/0.34 at 1/2/3 x drum speed) + 20 % pick scatter, worst fixed direction in the tool frame of eight with 20 % sideways, plus 40 full stops an hour at M1 and 5 at 1.3 x M2; m = 3 and 5 curve, factor 1.35."""
import sys; from rc_loads import *; from rc_dyn import Dyn,WORK,HX,FM; from rc_hot import path,tensor
import numba as nb
@nb.njit(cache=False)
def damage(x,c):
    D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    for i in range(len(x)+1):
        if i<len(x):
            v=x[i]
            if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
            else: st[n]=v; n+=1
            while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]):
                r=abs(st[n-2]-st[n-3]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.); st[n-3]=st[n-1]; n-=2
        else:
            for j in range(0,n-1,2): r=abs(st[j+1]-st[j]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.)
    return dm
TT=120.; DT=.025; NT=int(TT/DT); FQ=np.fft.rfftfreq(NT,DT); fi=np.nonzero(FQ<12.5)[0]; TAU=.0104
def drive(rng,hx=HX,sw=.5,cov=.2):
    df=FQ[1]; X=np.sqrt(2)*np.sqrt(4*TAU/(1+(2*math.pi*FQ*TAU)**2)*df)*FM*cov*np.sqrt(-np.log(rng.uniform(size=len(FQ))))*np.exp(2j*np.pi*rng.uniform(size=len(FQ))); X[0]=0; X[-1]=0
    for n,a in hx.items(): X[int(round(n*65/60/df))]+=sw*FM*a*np.exp(2j*np.pi*rng.uniform())
    return X
def dirs8(q3): return [((np.array([u(q3+math.radians(a))[0],s*.2,u(q3+math.radians(a))[1]])/math.hypot(1,.2)),s,a) for a in (0,45,90,135) for s in (1,-1)]
def loads_hist(P,k,var={},hx=HX,rng=None,sharing=1,held=False):
    """per direction: time history of the unit-load factors, and the static vector per kN"""
    q=POS[k]; d=Dyn(q,**var); Fi=d.inertia(FQ[fi]); o=[]; BB={s:basis(P.part,q,P.names,s*sharing) for s in (1,-1)}
    if held: BB={s:clamp(P,b) for s,b in BB.items()}
    for e,s,a in dirs8(q[2]): B=BB[s]; h=(B[:,:3]@e)[None]+(Fi@e)@B[:,4:].T; X=np.zeros((len(FQ),B.shape[0]),complex); X[fi]=h*drive(rng,hx)[fi,None]; o.append((np.fft.irfft(X*NT/2,NT,axis=0),B[:,:3]@e))
    return o
def life(P,U,cat,var={},hx=HX,poses=WORK,hours=3000.,gam=1.35,sharing=1,held=False):
    """U: (units, m) stress components per unit load; returns life in h and largest range for each of the m"""
    rng=np.random.default_rng(3); m=U.shape[1]; D=np.zeros((8,m)); R=np.zeros(m); reps=hours*3600/TT/len(poses); cat=np.broadcast_to(cat,(m,))/gam
    for k in poses:
        for j,(L,st) in enumerate(loads_hist(P,k,var,hx,rng,sharing,held)):
            x=L@U; s0=abs(st@U); R=np.maximum(R,np.ptp(x,0))
            for i in range(m):
                D[j,i]+=reps*damage(x[:,i],cat[i])
                for F,n_ in ((2**.5*M1,40*hours),(1.3*M2,5*hours)): D[j,i]+=n_/len(poses)*damage(np.array([0.,F*s0[i],0.]),cat[i])
    return hours/np.maximum(D.max(0),1e-9),R,D.argmax(0)
def hotspot(P,p0,d,nf,t,near=(.4,1.)):
    s,dd,tt=path(P,p0,d,nf,[near[0]*t,near[1]*t,8.,12.]); T=tensor(1.67*s[:,0]-.67*s[:,1]); g=lambda T,a,b:np.einsum('i,...ij,j->...',a,T,b); T8,T12=tensor(s[:,2]),tensor(s[:,3])
    return np.stack([g(T,dd,dd),g(T,tt,tt),g(T,dd,tt),g(T8,dd,dd),g(T12,dd,dd),g(T8,tt,tt)],1)
LAB=('across at corner line','along','shear','across 8 mm off','across 12 mm off','along 8 mm off')
def report(name,P,spots,cat=(125,125,100,160,160,160),**kw):
    U=np.concatenate([hotspot(P,*s[1:]) for s in spots],1); L,R,j=life(P,U,np.tile(cat,len(spots)),**kw); o={}
    for i,s in enumerate(spots): o[s[0]]={l:(round(float(L[6*i+c])),round(float(R[6*i+c]))) for c,l in enumerate(LAB)}; print(name,'|',s[0],'| life h, range MPa:',o[s[0]],flush=True)
    return o
HIT=[('A side plate inside, lower end of low ledge',(114,238,-167),(-.88,0,.48),(0,-1,0),46),('A side plate inside, middle of ledge end',(124,238,-149),(-.88,0,.48),(0,-1,0),46),('A side plate inside, upper end of ledge',(134,238,-131),(-.88,0,.48),(0,-1,0),46),('B side plate inside, end of top ledge',(-300,238,408),(-1,0,-.06),(0,-1,0),46),('C side plate inside, wrist boss step (4 mm up)',(107,238,107),(.71,0,.71),(0,-1,0),46)]
if __name__=='__main__':
    P=Part(sys.argv[1]); O={}; 
    if P.part=='hitch': O['pin force one-sided, as H']=report('nominal',P,HIT); O['side force shared']=report('side shared',P,HIT,sharing=0)
    json.dump(O,open(H/f'rc_life_{sys.argv[1]}.json','w'),indent=1)
