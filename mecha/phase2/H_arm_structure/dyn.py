"""Vibration model and fatigue life of the arm. 10 freedoms: body 6 on eight leg springs, slew on its cylinders, boom, stick, tool pitch on theirs. Every arm mass is a point mass; its inertia force goes, with the tool force, through the free bodies of statics.py
and the unit-load stresses of fem.py to the stress beside every weld (straight-line extrapolation to the toe). History = 50 % swing at 1, 2, 3 x drum speed + pick scatter; rainflow count; 3 000 h spread over the 36 cutting-path poses.
Run: python dyn.py amp   |   python dyn.py life boom60 stick45 hitch40 [variant]"""
import sys,json,math,time,yaml,numpy as np, numba as nb
from scipy.linalg import eigh
from scipy.spatial import cKDTree
from design import *; import statics as ST; from statics import MASS,GROW,bodies; import combine as C
PR=yaml.safe_load(open(HERE.parents[1]/'00_master/params.yaml')); MC=PR['machine']; FEET=np.array([l['foot'] for l in MC['legs']],float); ARMN=('cutting tool','tool adapter','stick with','boom with')
UP=[(i['kg']*GROW,np.array(i.get('pos_mine',i['pos']),float)) for i in MC['masses'] if i.get('slews') and not i['name'].startswith(ARMN)]; LO=[(i['kg']*GROW,np.array(i['pos'],float)) for i in MC['masses'] if not i.get('slews')]
C0=sum(m*x for m,x in LO)/sum(m for m,_ in LO); HX={1:.85,2:.40,3:.34}; RPM=65.
VAR=dict(nominal=dict(kh=5e6,kv=14.8e6,z=.08),damp5=dict(kh=5e6,kv=14.8e6,z=.05),soft=dict(kh=1.1e6,kv=14.8e6,z=.05),half=dict(kh=2.5e6,kv=7.4e6,z=.05),x4=dict(kh=5e6,kv=14.8e6,z=.08,hx={4:1.}),x4d5=dict(kh=5e6,kv=14.8e6,z=.05,hx={4:1.}))
KSL=2*1.2e9*(math.pi/4*.14**2+math.pi/4*(.14**2-.09**2))/(.435+.05)/1.35*.65**2       # slew spring, two 140/90 cylinders at mid stroke on 0.65 m
LV=dict(boom=1,stick=2,tool=3); RG=.58                                                  # cutter as two half masses +/-0.58 m from its centre (radius of gyration of a 1.9 x 0.7 m body)
def points(q,g):
    """[(body, kg with growth, point)], cutter split in two"""
    o=[]
    for b,m,x in bodies(q,g):
        if m==MASS['cutter']['kg']: o+=[(b,m/2*GROW,x+s*RG*u(q[2])) for s in (1,-1)]
        else: o.append((b,m*GROW,np.asarray(x)))
    return o
def cylk(k,L):
    S_=LIM[k]['stroke']; x=min(max(L-LIM[k]['pin_min'],.05*S_),.95*S_); return CYL[k]['n']*1.2e9*(AB(k)/(x+.05)+AR(k)/(S_-x+.05))/1.35
class Dyn:
    def __init__(s,q,kh,kv,z,**_):
        g=s.g=geo(q); s.q=q; I=np.eye(10)
        def J(p,l):
            x=np.array([AX+p[0],0.,p[1]]); R=np.zeros((3,10))
            for k in range(10):
                d=I[k]; v=d[:3]+np.cross(d[3:6],x-C0)+np.cross([0,0,d[6]],x-[AX,0,0])
                for i,c in ((1,g['S']),(2,g['E']),(3,g['W'])):
                    if l>=i: r=p-c; v=v+(d[6+i]-(d[5+i] if i>1 else 0))*np.array([-r[1],0,r[0]])
                R[:,k]=v
            return R
        s.pt=points(q,g); s.J=[J(np.asarray(p),LV[b]) for b,_,p in s.pt]; M=sum(m*j.T@j for (_,m,_),j in zip(s.pt,s.J))+1e-3*np.eye(10)
        for mm,x in UP: j=np.stack([I[k][:3]+np.cross(I[k][3:6],x-C0)+np.cross([0,0,I[k][6]],x-[AX,0,0]) for k in range(10)],1); M=M+mm*j.T@j
        for mm,x in LO: j=np.stack([I[k][:3]+np.cross(I[k][3:6],x-C0) for k in range(10)],1); M=M+mm*j.T@j
        for a in range(3): M[3+a,3+a]+=sum(mm for mm,_ in UP+LO)*.8
        K=np.zeros((10,10)); 
        for f in FEET: j=np.stack([I[k][:3]+np.cross(I[k][3:6],np.array([*f,0])-C0) for k in range(10)],1); K+=j.T@np.diag([kh,kh,kv])@j
        K[6,6]+=KSL; s.G=np.zeros((3,10)); s.kc=np.zeros(3)
        for i,(k,Jn) in enumerate(ORDER): a,_e=lever(g,k,Jn); s.G[i,7+i]=a; s.G[i,6+i]-=a if i else 0; s.kc[i]=cylk(k,length(g,k))
        K+=s.G.T@np.diag(s.kc)@s.G; s.M,s.K=M,K; s.z=z; s.JD=J(g['D'],3); w2,V=eigh(K,M); s.w=np.sqrt(np.maximum(w2,0)); s.V=V
    def x(s,f):      # response of the freedoms to unit tool force, [f, 10, 3]
        w=2*math.pi*np.atleast_1d(f); d=1/(s.w[None]**2-w[:,None]**2+2j*s.z*s.w[None]*w[:,None]); return np.einsum('ik,fk,kj->fij',s.V,d,s.V.T@s.JD.T)
    def force(s,f):
        """inertia force on every arm mass per unit tool force: [f, 3*points, 3]"""
        X=s.x(f); w2=(2*math.pi*np.atleast_1d(f))**2; return np.concatenate([m*w2[:,None,None]*(j@X) for (_,m,_),j in zip(s.pt,s.J)],1)
def unitmap(R,q,d,share):
    """unit-step factors per kN on the drum (3 columns) and on every arm mass (3 per mass)"""
    nm=dict(boom='boom',stick='stick',hitch='tool')[R.part]; a=q[dict(boom=0,stick=1,hitch=2)[R.part]]; g=d.g; org=dict(boom=g['S'],stick=g['E'],hitch=g['W'])[R.part]; mine=[loc(org,a,MASS[c]['cg']) for c in dict(boom=('boom','hoses'),stick=('stick','guards'),hitch=('hitch',))[R.part]]; c=[]
    for e in np.eye(3): c.append(R.vec(*C.partload(R.part,q,[('tool',g['D'],e)],g=g,share=share),a))
    for b,m,p in d.pt:
        own=b==nm and any(np.hypot(*(p-x))<1e-6 for x in mine)
        for e in np.eye(3): c.append(R.vec(*C.partload(R.part,q,[(b,p,e)],e if own else np.zeros(3),g=g,share=share),a))
    return np.stack(c,1)
# ------------------------------------------------------------------ stress beside the welds
def ipts(R):
    o=[]
    for c in R.E:
        x=R.X[c[:len(c)//2]]
        if len(x)==4: a=.57735; o.append([sum(.25*(1+i*xi)*(1+j*yi)*p for (xi,yi),p in zip(((-1,-1),(1,-1),(1,1),(-1,1)),x)) for i,j in ((-a,-a),(a,-a),(-a,a),(a,a))])
        else: p=[x[0]*(1-r-t)+x[1]*r+x[2]*t for r,t in ((1/6,1/6),(2/3,1/6),(1/6,2/3))]; o.append(p+[p[2]])
    return np.array(o)
def toes(R):
    """at every weld line segment and plate: unit-step stresses across the weld, along it and shear, both faces, on the line fitted between about 0.4 t and 2 t and read at the toe. Returns stress [2 faces x toes, steps, 3], list of (plate, place, other plates, t)"""
    P=ipts(R); S=[];info=[]; ns=len(R.names); byp={p:np.nonzero(R.pl==p)[0] for p in np.unique(R.pl)}; el={}
    for (e,l),m in zip(R.junc,R.jp):
        a,b=R.X[e[0]],R.X[e[1]]; tdir=(b-a)/np.linalg.norm(b-a); ln=np.linalg.norm(b-a)
        for i in l:
            n=R.nrm[i]; v=np.cross(n,tdir); v*=np.sign(v@(R.cen[i]-m)); p=R.pl[i]; t=R.t[p]; h=max(t,.8*np.linalg.norm(R.cen[i]-m)*2); q=byp[p]; q=q[(np.linalg.norm(R.cen[q]-m,axis=1)<3*h+ln)&(abs(R.nrm[q]@n)>.9)]
            x=(P[q].reshape(-1,3)-m); d=x@v; s=abs(x@tdir); k=np.nonzero((d>.35*t)&(d<max(2*t,1.7*h))&(s<max(.6*ln,.7*t)))[0]
            if len(k)<3 or np.ptp(d[k])<.3*t: k=np.nonzero((d>0)&(d<2.5*h)&(s<ln))[0]
            if len(k)==0: continue
            if np.ptp(d[k])>.3*t and len(k)>3: A=np.stack([np.ones(len(k)),d[k]],1); w=np.linalg.pinv(A)[0]; w=w if abs(w).sum()<3.5 else np.full(len(k),1/len(k))
            else: w=np.full(len(k),1/len(k))
            T=0; Q=q[k//4]; ip=k%4
            sg=np.array([1. if R.nrm[j]@n>0 else -1. for j in Q])
            for f in (0,2):
                acc=np.zeros((ns,3))
                for j,jj,wi,g_ in zip(Q,ip,w,sg):
                    s6=R.S[:,j,jj,f if g_>0 else 2-f]; ax,ay=R.ax[j]; c1=np.array([v@ax,v@ay]); c1/=np.linalg.norm(c1); c2=np.array([tdir@ax,tdir@ay]); c2/=np.linalg.norm(c2)
                    sx,sy,sxy=s6[:,0],s6[:,1],s6[:,3]; acc[:,0]+=wi*(sx*c1[0]**2+sy*c1[1]**2+2*sxy*c1[0]*c1[1]); acc[:,1]+=wi*(sx*c2[0]**2+sy*c2[1]**2+2*sxy*c2[0]*c2[1]); acc[:,2]+=wi*(sx*c1[0]*c2[0]+sy*c1[1]*c2[1]+sxy*(c1[0]*c2[1]+c1[1]*c2[0]))
                S.append(acc)
            oth=sorted({str(R.el[j]) for j in l if j!=i}); me=str(R.el[i]); one=all(z==me or any({me,z}==set(w) for w in ONE_PIECE[R.part]) for z in oth); fl=(not one) and len(l)==2 and {me,oth[0]} in FLUSH; info.append((str(R.el[i]),np.round(m).astype(int).tolist(),oth,float(t),1 if one else 2 if fl else 0))
    return np.array(S),info
@nb.njit(cache=True)
def damage(x,cat,gam,five):
    """rainflow (four-point) and damage of one history; five: shear curve, slope 5 throughout"""
    c=cat/gam; D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    def one(r):
        if five: return (r/c)**5/2e6 if r>.457*c else 0.
        return (r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.)
    for i in range(len(x)):
        v=x[i]
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]): dm+=one(abs(st[n-2]-st[n-3])); st[n-3]=st[n-1]; n-=2
    for i in range(0,n-1,2): dm+=one(abs(st[i+1]-st[i]))
    return dm
@nb.njit(cache=True)
def many(H,cat,gam,five):
    o=np.empty(H.shape[0]); 
    for i in range(H.shape[0]): o[i]=damage(H[i],cat[i],gam,five)
    return o
TT=1200/13; DT=.0125; FCUT=40.; NT_=int(round(TT/DT)); FQ=np.fft.rfftfreq(NT_,DT); WORK=[k for k in POSES if k.startswith('work')]
def drive(rng,hx,sw,cov=.2,tau=.0104):
    """spectrum of the tool force, kN: swing amplitudes at multiples of drum speed (random phase) + pick scatter. X are peak heights: a one-sided density S gives a mean square S df = X^2/2, so X = sqrt(2 S df)"""
    df=FQ[1]; X=np.sqrt(2*4*tau/(1+(2*math.pi*FQ*tau)**2)*df)*FMEAN*cov*np.sqrt(-np.log(rng.uniform(size=len(FQ))))*np.exp(2j*np.pi*rng.uniform(size=len(FQ))); X[0]=0; X[-1]=0
    for n,a in hx.items(): X[int(round(n*RPM/60/df))]+=sw*FMEAN*a*np.exp(2j*np.pi*rng.uniform())
    return X
def dirset(q3,side=.2):
    """force line in the tool frame every 45 deg (opposite directions give the same ranges), 20 % sideways to either side"""
    return [(np.array([(e:=u(q3+rad(a)))[0],s*side,e[1]])/math.hypot(1,side),dict(S=float(s),W=float(s),E=0.),(a,s)) for a in (0,45,90,135) for s in (1,-1)]
NWALK=843750*8
def screened(R,var='nominal',keep=.2,TS=None,**k):
    """life with a first pass over six poses that keeps only the worst fifth of the toe points"""
    S,info=TS or toes(R); _,t=life(R,var,poses=WORK[::6],verbose=False,TS=(S,info),**k); w=t.reshape(-1,2).max(1); q=np.argsort(-w)[:max(60,int(keep*len(w)))]; return life(R,var,TS=(S[np.stack([2*q,2*q+1],1).ravel()],[info[i] for i in q]),**k)
def life(R,var='nominal',sw=.5,hours=3000.,gam=1.35,poses=None,top=12,verbose=True,TS=None,size=True):
    S,info=TS or toes(R); v=VAR[var]; hx=v.get('hx',HX); poses=poses or WORK; rng=np.random.default_rng(3); n=len(S); D=np.zeros((8,n,3)); th=np.array([i[3] for i in info]).repeat(2); kd=np.array([i[4] for i in info]).repeat(2); one=kd==1; ks=np.where(one,1.,np.minimum(1,(25/th)**.2)) if size else np.ones(n); cats=[np.where(one,CAT['parent'][c],np.where(kd==2,CAT['flush'][c],CAT['weld'][c])) for c in range(3)]; reps=hours*3600/TT/len(poses); mx=np.zeros((n,3))
    fi=np.nonzero(FQ<FCUT)[0]
    for k in poses:
        q=POSES[k]; d=Dyn(q,**v); Fi=d.force(FQ[fi]); 
        um={s:unitmap(R,q,d,dict(S=float(s),W=float(s),E=0.)) for s in (1,-1)}
        for j,(e,sh,_) in enumerate(dirset(q[2])):
            U=um[int(sh['S'])]; h=(U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T; X=np.zeros((len(FQ),U.shape[0]),complex); X[fi]=h*drive(rng,hx,sw)[fi,None]; Lt=np.fft.irfft(X*NT_/2,NT_,axis=0); st=U[:,:3]@e
            for c in range(3):
                H=(S[:,:,c]@Lt.T); D[j,:,c]+=reps*many(H,cats[c]*ks,gam,c==2); mx[:,c]=np.maximum(mx[:,c],np.ptp(H,axis=1)); s0=abs(S[:,:,c]@st)
                for F,nn in ((2**.5*M1,40*hours),(1.3*M2,5*hours)): D[j,:,c]+=nn/len(poses)*many(np.stack([0*s0,F*s0,0*s0],1),cats[c]*ks,gam,c==2)
    q=POSES['walking']; g=geo(q); dl=ST.dead_loads(q,g); sw_=C.Sweep(R,{'walking':q},(dict(S=0.,W=0.,E=0.),)); w=.3*abs(np.einsum('nsc,s->nc',S,sw_.M[0][:,3])); 
    for c in range(3): D[:,:,c]+=NWALK*many(np.stack([0*w[:,c],w[:,c],0*w[:,c]],1),cats[c]*ks,gam,c==2)
    T=D.max(0); tot=T.max(1); o=np.argsort(-tot); out=[]; seen=[]
    for i in o:
        pl,m,oth,t,on1=info[i//2]
        if any(s[0]==pl and s[2]==oth and np.linalg.norm(np.array(s[1])-m)<150 for s in seen): continue
        seen.append((pl,m,oth)); c=int(T[i].argmax()); out.append(dict(plate=pl,to='+'.join(oth)+['',' (one piece)',' (flush)'][on1],at=m,kind=('across','along','shear')[c],life_h=round(hours/max(tot[i],1e-9)),need_factor=round(float(tot[i]**.2),2),range_MPa=round(float(mx[i,c])),direction=int(D[:,i,c].argmax())))
        if len(out)>=top: break
    if verbose: print(f'{R.name} {var}: '); [print('  ',r) for r in out]
    return out,tot
def amp():
    o={}
    for v in ('nominal','damp5','soft','half'):
        A=np.zeros((3,4)); fr=[]
        for k in WORK:
            d=Dyn(POSES[k],**VAR[v]); fr.append(d.w/2/math.pi); G=(d.kc[:,None]*d.G); st=np.abs(G@np.linalg.solve(d.K,d.JD.T)); 
            for n in (1,2,3,4):
                h=G@d.x(n*RPM/60)[0]
                for i in range(3): e=st[i]*np.sign((G@np.linalg.solve(d.K,d.JD.T))[i]); e=e*[1,0,1]/np.hypot(e[0],e[2]); A[i,n-1]=max(A[i,n-1],abs(h[i]@e)/abs((G@np.linalg.solve(d.K,d.JD.T))[i]@e))
        fr=np.array(fr); o[v]=dict(zip(('lift','stick','tilt'),A.round(2).tolist()),lowest_modes_Hz=[[round(float(fr[:,i].min()),2),round(float(fr[:,i].max()),2)] for i in range(10)]); print(v,o[v])
    json.dump(o,open(HERE/'amplification.json','w'),indent=1)
if __name__=='__main__':
    if sys.argv[1]=='amp': amp()
    else:
        for n in [a for a in sys.argv[2:] if a not in VAR]:
            R=C.Res(n); t0=time.time(); TS=toes(R); print(len(TS[0]),'toe points',round(time.time()-t0),'s')
            f=HERE/'fatigue_results.json'
            for v in [a for a in sys.argv[2:] if a in VAR] or ['nominal']:
                o,_=screened(R,v,TS=TS); print(round(time.time()-t0),'s',flush=True); J=json.load(open(f)) if f.exists() else {}; J[f'{n} {v}']=o; json.dump(J,open(f,'w'),indent=0)
