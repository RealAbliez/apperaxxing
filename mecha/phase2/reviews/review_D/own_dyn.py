"""Review D: own vibration and fatigue model of the arm on the machine. 10 freedoms: body 6 (on eight leg springs), slew (on the two slew cylinders), boom, stick, tool pitch (on their cylinders).
Point masses at the params positions, numeric Jacobians. Cylinder load history = harmonics of drum speed + pick scatter, both through the model's transfer function, added in time and rainflow counted (own code).
Stiffness inputs as package C: oil 1.2 GPa, plate give 1.35, legs 14.8 MN/m vertical. Horizontal leg stiffness: C uses 5 MN/m, package D uses 1.1 (0.7-3). Run: python own_dyn.py"""
import math,json,yaml,sys,numpy as np
from own_arm import *
from scipy.linalg import eigh
PR=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml')); MC=PR['machine']; Z0=2.15; AX=1.0
FEET=np.array([l['foot'] for l in MC['legs']],float); ARMN=('cutting tool','tool adapter','stick with','boom with'); FM=M1/1.25*1e3; HX={1:.85,2:.40,3:.34}
up=[(i['kg']*GROW,np.array(i.get('pos_mine',i['pos']),float)) for i in MC['masses'] if i.get('slews') and not i['name'].startswith(ARMN)]
lo=[(i['kg']*GROW,np.array(i['pos'],float)) for i in MC['masses'] if not i.get('slews')]
c0=sum(m*x for m,x in lo)/sum(m for m,_ in lo)
def rot(w): return np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]])
def cylk(k,L):
    nn,b,r,(a,c)=CY[k]; s=c-a; x=min(max(L-a,.08*s),.92*s); return nn*1.2e9*(AB(k)/(x+.05)+AR(k)/(s-x+.05))/1.35
KSL=2*1.2e9*(math.pi/4*.14**2+math.pi/4*(.14**2-.09**2))/(.435+.05)/1.35*.65**2       # slew spring, Nm/rad: two 140/90 x 0.87 cylinders at mid stroke on 0.65 m
def model(q,kh=5e6,kv=14.8e6,slew=True):
    """mass, stiffness, map tool force -> generalised force, cylinder extension map, and shoulder/elbow/wrist load recovery"""
    g=geo(q); P3=lambda p:np.array([AX+p[0],0.,p[1]])
    def pos(d,p,lvl):      # small-motion position of a point of the arm fixed to link lvl (1 boom, 2 stick, 3 tool), linear in d
        x=P3(p); v=np.array(d[:3])+np.cross(d[3:6],x-c0)
        v=v+np.cross([0,0,d[6]],x-[AX,0,0])
        for l,J in ((1,g['S']),(2,g['E']),(3,g['W'])):
            if lvl>=l: r=p-J; v=v+(d[6+l]-(d[5+l] if l>1 else 0))*np.array([-r[1],0,r[0]])
        return v
    I=np.eye(10); J=lambda p,l:np.stack([pos(I[k],p,l) for k in range(10)],1); LV=dict(boom=1,lift=1,stickcyl=1,hose=1,stick=2,tilt=2,hitch=3,cutter=3); M=np.zeros((10,10)); arm=[]
    for nm,m,p in weights(q,g): Jp=J(p,LV[nm]); M+=m*GROW*Jp.T@Jp; arm.append((nm,m*GROW,p,Jp))
    m={x:y for x,y,_ in weights(q,g)}
    for i,I_ in ((7,m['boom']*L1**2/12),(8,m['stick']*L2**2/12),(9,m['cutter']*(1.9**2+.7**2)/12)): M[i,i]+=I_*GROW
    Rz=np.zeros((3,10)); Rz[2,5]=1; Rz[2,6]=1; M+=GROW*m['cutter']*(1.9**2+.8**2)/12*Rz.T@Rz
    for mm,x in up:
        Jp=np.stack([I[k][:3]+np.cross(I[k][3:6],x-c0)+np.cross([0,0,I[k][6]],x-[AX,0,0]) for k in range(10)],1); M+=mm*Jp.T@Jp
    for mm,x in lo: Jp=np.stack([I[k][:3]+np.cross(I[k][3:6],x-c0) for k in range(10)],1); M+=mm*Jp.T@Jp
    for a in range(3): M[3+a,3+a]+=sum(mm for mm,_ in up+lo)*.8
    K=np.zeros((10,10))
    for f in FEET: Jp=np.stack([I[k][:3]+np.cross(I[k][3:6],np.array([*f,0])-c0) for k in range(10)],1); K+=Jp.T@np.diag([kh,kh,kv])@Jp
    K[6,6]+=KSL if slew else 1e12
    G=np.zeros((3,10)); kc=[]
    o,_=cyl(q,np.zeros(2))
    for i,k in enumerate(('lift','stick','tilt')): arm_,L=o[k][1],o[k][2]; G[i,7+i]=arm_; G[i,6+i]-=arm_ if i else 0; kc.append(cylk(k,L))
    kc=np.array(kc); K+=G.T@np.diag(kc)@G; return M,K,J(g['D'],3),G,kc,arm,g
def modes(M,K): w2,V=eigh(K,M); return np.sqrt(np.maximum(w2,0))/2/math.pi,V
def frf(M,K,z,f):
    w2,V=eigh(K,M); w=2*math.pi*np.atleast_1d(f); d=1/(w2[None]-w[:,None]**2+2j*z*np.sqrt(w2)[None]*w[:,None]); return np.einsum('ik,fk,jk->fij',V,d,V)
CAFL=lambda c:.737*c
def dmg(r,cat,gam=1.35):
    c=cat/gam; D=.737*c; L=.549*D; r=np.asarray(r,float); return np.sum(np.where(r>D,(r/c)**3/2e6,np.where(r>L,(r/D)**5/5e6,0)))
def rain(x):
    x=np.asarray(x); d=np.diff(x); k=np.r_[True,d[:-1]*d[1:]<0,True]; x=x[k]; st=[]; o=[]; h=[]
    for v in x:
        st.append(v)
        while len(st)>=4 and abs(st[-2]-st[-3])<=abs(st[-3]-st[-4]) and abs(st[-2]-st[-3])<=abs(st[-1]-st[-2]): o.append(abs(st[-2]-st[-3])); del st[-3:-1]
    return np.array(o+[abs(a-b) for a,b in zip(st,st[1:])][::2])
rng=np.random.default_rng(3); TT=184.6; DT=.02; NT=int(TT/DT); FQ=np.fft.rfftfreq(NT,DT)
def history(h,sw,rpm=65,cov=.2,tau=.0104):
    """time history of one load per N of resultant (transfer function h on the FQ grid): mean resultant FM, swing sw at 1,2,3 x drum speed, plus pick scatter with coefficient of variation cov"""
    X=np.zeros(len(FQ),complex); S1=4*tau/(1+(2*math.pi*FQ*tau)**2); df=FQ[1]; X+=np.sqrt(S1*df)*FM*cov*np.sqrt(-np.log(rng.uniform(size=len(FQ))))*np.exp(2j*np.pi*rng.uniform(size=len(FQ))); X[0]=0
    for n,a in HX.items(): i=int(round(n*rpm/60/df)); X[i]+=sw*FM*a*np.exp(2j*np.pi*rng.uniform())
    return np.fft.irfft(X*h*NT/2,NT)
GRID=[k for k in POS if k.startswith('r')]
NET=dict(lift=(2,2*(145-55)*176),stick=(2,2*(115-50)*116),tilt=(1,2*(125-60)*164))      # cylinders sharing, net section of the lug mm2
def cyl_study(kh,kv,z,sw=.5,rpm=65,slew=True):
    """per joint: largest amplification at 1,2,3 x drum speed and life of the lug hole (net stress x 3, class 160, 1.35) and lug weld by category, 3000 h averaged over the grid"""
    D={}; amp=np.zeros((3,3)); fr=[]
    for k in GRID:
        M,K,JD,G,kc,arm,g=model(POS[k],kh,kv,slew); Hs=frf(M,K,z,FQ); fr.append(modes(M,K)[0])
        for j,nm in enumerate(('lift','stick','tilt')):
            Js=(kc[j]*G[j])@np.linalg.solve(K,JD.T); e=Js*[1,0,1]; e/=np.linalg.norm(e); h=(kc[j]*G[j])@(Hs@(JD.T@e)).T; st=abs(Js@e)
            for n in (1,2,3): amp[j,n-1]=max(amp[j,n-1],abs(np.interp(n*rpm/60,FQ,abs(h)))/st)
            x=history(h,sw,rpm); r=rain(x)/NET[nm][0]/NET[nm][1]        # MPa net per lug, ranges in TT seconds
            nb=3000*3600/TT; ss=st/NET[nm][0]/NET[nm][1]; big=[(2**.5*M1*1e3*ss,40*3000),(1.3*M2*1e3*ss,5*3000)]
            for lab,kt,cat in (('hole',3,160),('weld root 36',None,36),('weld toe 71',None,71),('weld toe 92',None,92)):
                if kt is None:
                    if nm not in WT: continue
                    kt=WT[nm]
                dd=nb*dmg(r*kt,cat)+sum(c*dmg([s*kt],cat) for s,c in big); D.setdefault((nm,lab),[]).append(dd)
    return amp,{f'{a} {b}':3000/max(np.mean(v),1e-9) for (a,b),v in D.items()},np.array(fr)
WT=dict(lift=43.8/26.1,stick=39.7/23.5,tilt=43.0/25.9)     # C's own weld throat stress over its own net stress (lugs_welds_data.json)
if __name__=='__main__':
    O={}; print('slew spring',round(KSL/1e6,1),'MNm/rad')
    for lab,a in (('C nominal: legs 5 MN/m, 8 %',dict(kh=5e6,kv=14.8e6,z=.08)),('5 %',dict(kh=5e6,kv=14.8e6,z=.05)),('5 %, legs half',dict(kh=2.5e6,kv=7.4e6,z=.05)),('package D legs 1.1 MN/m fore-aft, 8 %',dict(kh=1.1e6,kv=14.8e6,z=.08)),('package D legs 1.1, 5 %',dict(kh=1.1e6,kv=14.8e6,z=.05)),('legs 1.1 and 10 vertical, 5 %',dict(kh=1.1e6,kv=10e6,z=.05)),('legs rigid (fixed base), 8 %',dict(kh=1e11,kv=1e11,z=.08)),('legs rigid, 5 %',dict(kh=1e11,kv=1e11,z=.05))):
        amp,L,fr=cyl_study(**a); O[lab]=dict(amp={n:[round(x,2) for x in amp[i]] for i,n in enumerate(('lift','stick','tilt'))},life_h={k:round(v) for k,v in L.items()},modes_Hz=[[round(float(x),2) for x in (fr[:,i].min(),fr[:,i].max())] for i in range(10)])
        print('\n'+lab,'| amplification 1,2,3 x drum: lift',amp[0].round(2),'stick',amp[1].round(2),'tilt',amp[2].round(2)); print('   life h',O[lab]['life_h']); print('   modes',O[lab]['modes_Hz'])
    json.dump(O,open(H/'own_dyn.json','w'),indent=1)
