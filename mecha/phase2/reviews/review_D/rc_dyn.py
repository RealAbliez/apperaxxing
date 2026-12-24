"""Review D, recheck 1: my vibration model (own_dyn.py) rebuilt for package H's linkage and masses: body 6, slew, boom, stick, tool pitch. Gives, per unit tool force, the inertia force on every arm mass; plus time histories and rainflow (own_dyn.dmg and rain). Run: python rc_dyn.py"""
import yaml; from rc_statics import *; from scipy.linalg import eigh
PR=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml')); MC=PR['machine']; FEET=np.array([l['foot'] for l in MC['legs']],float); ARMN=('cutting tool','tool adapter','stick with','boom with'); FM=M1/1.25; HX={1:.85,2:.40,3:.34}
UP=[(i['kg']*GROW,np.array(i.get('pos_mine',i['pos']),float)) for i in MC['masses'] if i.get('slews') and not i['name'].startswith(ARMN)]; LO=[(i['kg']*GROW,np.array(i['pos'],float)) for i in MC['masses'] if not i.get('slews')]; C0=sum(m*x for m,x in LO)/sum(m for m,_ in LO)
LIMS=json.load(open(PH/'limits.json')); KSL=2*1.2e9*(math.pi/4*.14**2+math.pi/4*(.14**2-.09**2))/(.435+.05)/1.35*.65**2
def cylk(k,L): nn,b,r=CY[k]; s=LIMS[k]['stroke']; x=min(max(L-LIMS[k]['pin_min'],.06*s),.94*s); return 1.2e9*(AB(k)/(x+.05)+AR(k)/(s-x+.05))/1.35
class Dyn:
    def __init__(s,q,kh=5e6,kv=14.8e6,z=.08,oil=1.):
        s.q=q; g=s.g=geo(q); I=np.eye(10); P3=lambda p:np.array([AX+p[0],0.,p[1]]); body=lambda d,x:d[:3]+np.cross(d[3:6],x-C0); slew=lambda d,x:np.cross([0,0,d[6]],x-[AX,0,0])
        def arm(d,p,l):
            v=body(d,P3(p))+slew(d,P3(p)); a=0.
            for i,J in ((1,'S'),(2,'E'),(3,'W')):
                if l>=i: w=d[6+i]-(d[5+i] if i>1 else 0); r=p-g[J]; v=v+w*np.array([-r[1],0,r[0]])
            return v
        J=lambda p,l:np.stack([arm(I[k],np.asarray(p,float),l) for k in range(10)],1); s.ms=masses(q,g); s.J=[J(x,l) for _,_,x,l in s.ms]; M=1e-3*np.eye(10); MM=dict((n_,m) for n_,m,*_ in s.ms)
        for (nm,m,_,_),j in zip(s.ms,s.J): M+=m*GROW*j.T@j
        for i,I_ in ((7,MM['boom']*L1**2/12),(8,MM['stick']*1.8**2/12),(9,MM['cutter']*(1.9**2+.7**2)/12)): M[i,i]+=I_*GROW
        R=np.zeros((3,10)); R[2,5]=R[2,6]=1; M+=GROW*MM['cutter']*(1.9**2+.8**2)/12*R.T@R
        for mm,x in UP: j=np.stack([body(I[k],x)+slew(I[k],x) for k in range(10)],1); M+=mm*j.T@j
        for mm,x in LO: j=np.stack([body(I[k],x) for k in range(10)],1); M+=mm*j.T@j
        for a in range(3): M[3+a,3+a]+=.8*sum(m for m,_ in UP+LO)
        K=np.zeros((10,10))
        for f in FEET: j=np.stack([body(I[k],np.array([*f,0.])) for k in range(10)],1); K+=j.T@np.diag([kh,kh,kv])@j
        K[6,6]+=KSL; Gm=np.zeros((3,10)); kc=[]
        for i,(k,Jn) in enumerate((('lift','S'),('stick','E'),('tilt','W'))): b,a=g[k]; L=math.hypot(*(a-b)); ar=cr(a-g[Jn],(a-b)/L); Gm[i,7+i]=ar; Gm[i,6+i]-=ar if i else 0; kc.append(cylk(k,L)*oil)
        K+=Gm.T@np.diag(kc)@Gm; s.K,s.M,s.G,s.kc=K,M,Gm,np.array(kc); s.JD=J(g['D'],3); w2,s.V=eigh(K,M); s.w=np.sqrt(np.maximum(w2,0)); s.z=z
    def x(s,f): w=2*math.pi*np.atleast_1d(f); d=1/(s.w[None]**2-w[:,None]**2+2j*s.z*s.w[None]*w[:,None]); return np.einsum('ik,fk,kj->fij',s.V,d,s.V.T@s.JD.T)
    def inertia(s,f):      # [f, 3*masses, 3]: force on each mass per unit tool force
        X=s.x(f); w2=(2*math.pi*np.atleast_1d(f))**2; return np.concatenate([m*GROW*w2[:,None,None]*(j@X) for (_,m,_,_),j in zip(s.ms,s.J)],1)
WORK=[k for k in POS if k.startswith('work')]
if __name__=='__main__':
    O={}
    for lab,a in (('nominal',{}),('5 %',dict(z=.05)),('legs 1.1, 5 %',dict(kh=1.1e6,z=.05))):
        A=np.zeros((3,4)); fr=[]
        for k in WORK:
            d=Dyn(POS[k],**a); fr.append(d.w/2/math.pi); G_=d.kc[:,None]*d.G; st=(G_@np.linalg.solve(d.K,d.JD.T))[:,[0,2]]
            for n in (1,2,3,4): h=(G_@d.x(n*65/60)[0])[:,[0,2]]; A[:,n-1]=np.maximum(A[:,n-1],[abs(h[i]@st[i])/(st[i]@st[i]) for i in range(3)])
        fr=np.array(fr); O[lab]=dict(amplification_1_2_3_4=dict(zip(('lift','stick','tilt'),A.round(2).tolist())),modes_Hz=[[round(float(v),2) for v in (fr[:,i].min(),fr[:,i].max())] for i in range(10)]); print(lab,O[lab])
    json.dump(O,open(H/'rc_dyn.json','w'),indent=1)
