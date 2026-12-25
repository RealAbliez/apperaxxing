"""Bending fatigue of the pins, 3 000 h: force history of every pin side from the vibration model plus the steady tool force and the dead load, times the bending stress per kN of checks.py (pin loose, no help from the bosses), eight directions round the pin. Two readings:
part: machine-part method (FKM guideline as commonly quoted, not read: TO VERIFY): reversed strength 0.45 Rm, surface 0.9, contact edge KF, safety 1.35, mean stress factor 0.215; line slope 5 to 1e6 cycles, then 9, no cut-off
plate: EN 1993-1-9 class 160 / 1.35, meant for structural plate
Writes pinlife.json. Run: python pinlife.py tag"""
import sys,json,itertools; from design import *; from dyn import *; import solid as SO; CKJ=json.load(open(HERE/'checks.json'))['pins M2']; from statics import dead_loads
RM=900.; SAF=1.35; MS=.35*RM/1000-.1
PN=dict(boom={'ST':('stick cylinder base',2),'LF':('lift stub',1),'E':('elbow',1)},stick={'TL':('stick tail',2),'TB':('tilt base',2)},hitch={'W':('wrist load pin',1),'TR':('tilt load pin',2)}); O={}
@nb.njit(cache=True)
def part(x,sk):
    """rainflow; amplitude raised by the mean stress; sk: strength (amplitude) at 1e6 cycles"""
    st=np.empty(len(x)); n=0; d=0.
    def one(a,b):
        s=abs(a-b)/2+MS*abs(a+b)/2; return (s/sk)**(5 if s>sk else 9)/1e6
    for v in x:
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]): d+=one(st[n-2],st[n-3]); st[n-3]=st[n-1]; n-=2
    for i in range(0,n-1,2): d+=one(st[i+1],st[i])
    return d
for v in ('nominal','damp5'):
    for pt,D0 in PN.items():
        R=SO.Sol(pt,sys.argv[1]); ix={n:i for i,n in enumerate(R.names)}; rng=np.random.default_rng(3); fi=np.nonzero(FQ<FCUT)[0]; reps=3000*3600/TT/len(WORK); A={}; ip=dict(boom=0,stick=1,hitch=2)[pt]
        for p in WORK:
            q=POSES[p]; d=Dyn(q,**VAR[v]); Fi=d.force(FQ[fi]); um={s:unitmap(R,q,d,dict(S=float(s),W=float(s),E=0.)) for s in (1,-1)}; dd=R.vec(*C.partload(pt,q,dead_loads(q,d.g),g=d.g),q[ip])
            for j,(e,sh,_) in enumerate(dirset(q[2])):
                U=um[int(sh['S'])]; X=np.zeros((len(FQ),U.shape[0]),complex); X[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*drive(rng,VAR[v].get('hx',HX),.5)[fi,None]; La=np.fft.irfft(X*NT_/2,NT_,axis=0)
                for (k,(nm,n)),sg in itertools.product(D0.items(),(1,-1)):          # the steady tool force pushes one way or the other
                    Lt=La+dd+sg*FMEAN*(U[:,:3]@e)
                    f=np.stack([100*n*(Lt[:,ix[f'sym {k} {c}']]+(Lt[:,ix[f'anti {k} {c}']] if n==1 else 0)) for c in 'xy']); s=CKJ[nm]['bend_MPa']/CKJ[nm]['force_kN']
                    for a in range(8):
                        h=np.ascontiguousarray((f[0]*math.cos(a*math.pi/8)+f[1]*math.sin(a*math.pi/8))*s); x=A.setdefault((nm,a,j,sg),np.zeros(5)); x[:3]+=[reps*damage(h,160.,1.35,False)]+[reps*part(h,.45*RM*.9/kf/SAF) for kf in (1.5,2.)]; x[3]=max(x[3],np.ptp(h)); x[4]=max(x[4],abs(h).max())
        for (nm,*_),x in A.items():
            o=O.setdefault(f'{nm} {v}',{'part method, contact factor 1.5, life_h':1e7,'part method, contact factor 2.0, life_h':1e7,'plate class 160, life_h':1e7,'largest range, MPa':0,'largest stress, MPa':0})
            for key,i in (('plate class 160, life_h',0),('part method, contact factor 1.5, life_h',1),('part method, contact factor 2.0, life_h',2)): o[key]=min(o[key],round(3000/max(x[i],3e-4)))
            o['largest range, MPa']=max(o['largest range, MPa'],round(x[3])); o['largest stress, MPa']=max(o['largest stress, MPa'],round(x[4]))
json.dump(O,open(HERE/'pinlife.json','w'),indent=1); [print(k,list(x.values())) for k,x in O.items()]
