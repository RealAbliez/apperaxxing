"""Vibration model of the arm: 10 freedoms: body 6 on eight leg springs, slew on its cylinders, boom, stick, tool pitch on theirs. Every arm mass is a point mass; its inertia force goes, with the tool force, through the free bodies of statics.py onto the unit loads of solid.py.
Also the force history (50 % swing at 1, 2, 3 x drum speed + pick scatter) and the rainflow count. Run: python dyn.py (force amplification and natural frequencies, amplification.json)"""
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
# ------------------------------------------------------------------ rainflow count and damage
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
if __name__=='__main__': amp()
