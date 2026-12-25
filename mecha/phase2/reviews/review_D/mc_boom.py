"""Review D, method check of H repair 1: life of the boom with worn pins by my own route: my solid model of H's STEP body (rc_fe), my free bodies (rc_loads), my vibration model (rc_dyn), my rainflow (rc_life), band now to 40 Hz. No code of package H. Taken from H: sizes, masses, pin force shifts under test, fatigue class, load rules.
Run: python mc_boom.py fe | python mc_boom.py life"""
import sys,json,math,numpy as np, rc_fe
rc_fe.BORE['boom']=dict(S=(0,0,80,229,340),ST=(260,560,80,236,334),E=(2650,0,75,255,331),LF=(2180,-340,70,1,326))
TAG=sys.argv[2] if len(sys.argv)>2 else '_mc'
if sys.argv[1]=='fe':      # only the boom body is taken from the STEP file (part names have changed since the recheck, so rc_clash.py cannot read it)
    import types,cadquery as cq; from rc_statics import PH,POS,S as S0,AX; q=POS['low']; PT={}
    def walk(x,l=cq.Location()):
        l=l*x.loc
        if x.obj is not None: PT[x.name]=(x.obj if isinstance(x.obj,cq.Shape) else x.obj.val()).moved(l)
        for c in x.children: walk(c,l)
    walk(cq.Assembly.importStep(str(PH/'layout_toe.step'))); print(sorted(PT)); m=types.ModuleType('rc_clash'); m.LOC=dict(boom=PT['boom'].moved(cq.Location(cq.Vector((AX+S0[0])*1e3,0,S0[1]*1e3),cq.Vector(0,1,0),-math.degrees(q[0])).inverse)); b=m.LOC['boom'].BoundingBox(); print('boom box',[round(v) for v in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]); sys.modules['rc_clash']=m
    rc_fe.solve('boom',42.,[((225,238,-222),85,8.),((655,296,367),45,9.),((2343,254,-290),45,9.)] if TAG=='_mc' else [((2320,140,-330),45,9.6)] if TAG=='_mc0' else [((2335,254,-275),60,6.)],TAG)      # _mc0: refined there only where H refines (verify.py line 4); _mcf: finer at the fork; sys.exit()
import rc_statics as st, rc_loads as L, rc_life as R
TT,DT=1200/13,.0125; R.TT,R.DT,R.NT=TT,DT,int(round(TT/DT)); R.FQ=np.fft.rfftfreq(R.NT,DT); R.fi=np.nonzero(R.FQ<40.)[0]; OUT=L.H
P=L.Part('boom_mc'); pin0=L.partvec
def place(S,E,dST):      # where the pin forces act, m; dST: shift at the stick cylinder pin
    st.HB.update(S=S,E=E); src=dict(ST=dST,LF=.440-.1635); PV=L.partvec
    return src
_code=open(OUT/'rc_loads.py').read().replace("pin('ST',-o['stick']*o['stick e'])","pin('ST',-o['stick']*o['stick e'],(Y0['ST']+SH['ST']-YB['ST']))").replace(".440-.230","(Y0['LF']-YB['LF'])").replace("share*sg*fy/200","(share if k!='E' else share*SH['E'])*sg*fy/200").split("if __name__=='__main__'")[0]
SH=dict(ST=0.,E=0.); NS={'SH':SH,'YB':{},'Y0':{},'__name__':'mc'}; exec(compile(_code,'rc_loads_mc','exec'),NS); NS['BORE']['boom']=rc_fe.BORE['boom']; R.basis=NS['basis']; HB=NS['HB']; P=NS['Part']('boom'+TAG)
_n=len(P.names); _C=np.eye(_n); _ix={k:i for i,k in enumerate(P.names)}      # a bore whose loaded band ends on a ragged element edge leaves a small sideways force in the unit cases: taken out with the plain force cases of the same bore
for _k in P.sk:
    _a,_b=_ix[_k+' x'],_ix[_k+' z']; _M=np.linalg.inv(P.res[[_a,_b],:2])
    for _c,_t in (('x',(100.,0)),('z',(0,100.)),('xm',(0,0)),('zm',(0,0))):
        _i=_ix[f'{_k} {_c}']; _r=(P.res[_i,:2] if _c[1:] else np.zeros(2)); _w=(np.array(_t)-_r)@_M; _C[_i]=0; _C[_i,_i]=1. if _c[1:] else 0.; _C[_i,_a]+=_w[0]; _C[_i,_b]+=_w[1]
P.S=np.concatenate([np.tensordot(_C,P.S[:_n],1),np.tensordot(_C,P.S[_n:],1)]).astype(np.float32); P.sl=P.sl@_C.T; P.res=np.concatenate([_C@P.res[:_n],_C@P.res[_n:]])
YB={k:float(np.hypot(*P.res[_n+_ix[k+' x'],4:6]))/100 for k in P.sk}; print('centre of the bore pressure, m',{k:round(v,4) for k,v in YB.items()})      # true centre of the pressure in my model; every lever below is measured from it
NS['BORE']['boom']={k:(0,0,0,1e3*v,1e3*v) for k,v in YB.items()}; Y0=dict(ST=.285,LF=.440); NS.update(YB=YB,Y0=Y0)
def nodes(at,r): i=np.nonzero(np.linalg.norm(P.X-np.array(at,float),axis=1)<r)[0]; return i
def U_of(i,na=36):
    n=P.nrm[i]; t=np.cross(n,np.where(abs(n[:,[1]])>.9,[[1.,0,0]],[[0,1.,0]])); t/=np.linalg.norm(t,axis=1)[:,None]; q=np.cross(n,t); a=np.arange(na)*math.pi/na; d=np.cos(a)[None,:,None]*t[:,None]+np.sin(a)[None,:,None]*q[:,None]; s=P.S[:,i]; T=np.stack([np.stack([s[...,0],s[...,3],s[...,5]],-1),np.stack([s[...,3],s[...,1],s[...,4]],-1),np.stack([s[...,5],s[...,4],s[...,2]],-1)],-2); return np.einsum('nai,unij,naj->una',d,T,d,optimize=True)
def life(at,cat,r,var,hx=None,seed=3,mean=1.):
    i=nodes(at,r); U=U_of(i); nu,nn,na=U.shape; Uf=U.reshape(nu,-1); rng=np.random.default_rng(seed); HL=[]; rk=np.zeros((8,Uf.shape[1]))
    for k in R.WORK:
        for j,(h,s) in enumerate(R.loads_hist(P,k,var,hx or R.HX,rng)): h=h*mean; HL.append((j,h,s)); w,V=np.linalg.eigh(np.cov(h.T)); rk[j]+=(((V*np.sqrt(np.maximum(w,0))).T@Uf)**2).sum(0)**2.5
    v=rk.max(0).reshape(nn,na); p=np.argsort(-v.max(1))[:12]; q=Uf[:,p*na+v[p].argmax(1)]; D=np.zeros((8,len(p))); rep=3000*3600/TT/len(R.WORK); c=cat/1.35; rg=0
    for j,h,s in HL:
        x=h@q; s0=abs(s@q); rg=max(rg,np.ptp(x,0).max())
        for m in range(len(p)):
            D[j,m]+=rep*R.damage(x[:,m],c)
            for F,n_ in ((2**.5*st.M1,120000),(1.3*st.M2,15000)): D[j,m]+=n_/len(R.WORK)*R.damage(np.array([0,F*s0[m],0.]),c)
    T=D.max(0); m=T.argmax(); return dict(life_h=round(3000/T[m]),at=P.X[i[p[m]]].round().astype(int).tolist(),range_MPa=round(float(rg)),direction=int(D[:,m].argmax()))
if __name__=='__main__':
    O={}; heel=(228,236,-219); fork=(2343,254,-290); q=st.POS['r4.4 z3.0']; B=R.basis('boom',q,P.names,1.); print('left over, kN or kNm per kN',abs(P.res.T@B[:,:4]).max(0).round(4),'| body mass t',round(sum(m for m,_ in R.Dyn.__init__.__globals__['UP']+R.Dyn.__init__.__globals__['LO']),1))
    PL=dict(design=(.2815,.2815,0.),worn=(.2695,.2747,-.0059),tight=(.2755,.2789,-.0017)); PL['worn, shoulder pin tilt 0.6 instead of 2 mrad']=(.2737,.2747,-.0059); PL['tight, shoulder pin tilt 0.6 instead of 2 mrad']=(.2797,.2789,-.0017)
    if TAG!='_mc':
        HB.update(S=.2815,E=.2815); x={k:life(fork,160.,45.,dict(z=.05)) if not SH.update(E=e) else 0 for k,e in (('keepers hold',0.),('one arm alone',1.))}; HB.update(S=.2695,E=.2747); SH.update(ST=-.0059,E=0.); x['keepers hold, worn pins']=life(fork,160.,45.,dict(z=.05)); J=json.load(open(OUT/'mc_boom.json')); J['fork, mesh '+TAG]=x; json.dump(J,open(OUT/'mc_boom.json','w'),indent=1); print(TAG,x); sys.exit()
    for lab,at,c,r,pl,e,v in [(p+', heel of the foot',heel,160.,45.,p,0.,.05) for p in PL]+[('design, heel, 8 %',heel,160.,45.,'design',0.,.08),('design, fork, keepers hold',fork,160.,30.,'design',0.,.05),('design, fork, one arm alone (keepers loose), 8 %',fork,160.,30.,'design',1.,.08),('design, fork, one arm alone (keepers loose), 5 %',fork,160.,30.,'design',1.,.05),('worn, heel at class 140',heel,140.,45.,'worn',0.,.05)]:
        HB.update(S=PL[pl][0],E=PL[pl][1]); SH.update(ST=PL[pl][2],E=e); O[lab]=x=life(at,c,r,dict(z=v)); print(lab,x,flush=True); json.dump(O,open(OUT/'mc_boom.json','w'),indent=1)
