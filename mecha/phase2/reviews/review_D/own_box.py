"""Review D: life of the boom box corner weld when the sideways (slewing) response is added with its own transfer function. Closed 600 x 800 box as package C calculates it (kindest case), section x along the boom.
In-plane moment on the boom from tool, lift and stick cylinders (static direction coefficients), its dynamics taken from the lift cylinder's transfer function; sideways moment from own_side's model. Side share 0.2 as C."""
from own_dyn import *
def box(x): tf=28e-3 if x<1.45 else 23e-3; h,b,tw=.8,.6,.018; hw=h-2*tf; ym=.291; Iy=2*tw*hw**3/12+2*b*tf*((h-tf)/2)**2; Iz=2*hw*tw*ym**2+2*tf*b**3/12; return Iy/(hw/2),Iz/.300
def coef(q,x):      # in-plane moment at section x per unit tool force r and z, Nm/N, of everything outboard
    g=geo(q); P=loc(S,q[0],(x,0)); o=[]
    for e in (np.array([1.,0]),np.array([0,1.])):
        c,_=cyl(q,e,0.); m=cr(g['D']-P,e)
        fl,_,_,el=c['lift']; m+=cr(g['lift'][1]-P,fl*el) if x<2.2 else 0
        fs,_,_,es=c['stick']; m+=cr(g['stick'][1]-P,fs*es); o.append(m)
    return np.array(o)
def life(kh,kv,z,xs=(.35,1.0,1.5,1.9),sw=.5,rpm=65,side=True):
    D={}; 
    for k in GRID:
        q=POS[k]; M,K,JD,G,kc,arm,g=model(q,kh,kv); Hs=frf(M,K,z,FQ); Js=(kc[0]*G[0])@np.linalg.solve(K,JD.T); e=Js*[1,0,1]; e/=np.linalg.norm(e); hi=((kc[0]*G[0])@(Hs@(JD.T@e)).T)/abs(Js@e); A=Hs@(JD.T@np.array([0,1.,0])); w=2*math.pi*FQ
        for x in xs:
            P=loc(S,q[0],(x,0)); m=np.full(len(FQ),g['D'][0]-P[0],complex)
            for nm,ma,p,Jp in arm:
                if p[0]>P[0]: m+=ma*(p[0]-P[0])*w**2*(A@Jp[1])
            Wy,Wz=box(x); ci=np.linalg.norm(coef(q,x)); s_in=ci/Wy/1e6; hs=.2*m/Wz/1e6
            st=np.random.get_state(); h=s_in*.98*hi+(hs if side else hs*0+.2*(g['D'][0]-P[0])/Wz/1e6*hi); r=rain(history(h,sw,rpm)); nb=3000*3600/TT; big=s_in+.2*(g['D'][0]-P[0])/Wz/1e6
            for cat in (71,92): D.setdefault((x,cat),[]).append((nb*dmg(r,cat)+40*3000*dmg([2**.5*M1*1e3*big],cat)+5*3000*dmg([1.3*M2*1e3*big],cat),M2*1e3*s_in,M2*1e3*.2*(g['D'][0]-P[0])/Wz/1e6))
    return {f'x {x} class {c}':[round(3000/max(np.mean([a[0] for a in v]),1e-9)),round(max(a[1] for a in v)),round(max(a[2] for a in v))] for (x,c),v in D.items()}
if __name__=='__main__':
    O={}
    for lab,a in (('legs 5, 8 %',(5e6,14.8e6,.08)),('legs 5, 5 %',(5e6,14.8e6,.05)),('legs 1.1, 5 %',(1.1e6,14.8e6,.05))):
        for sd in (True,False): r=life(*a,side=sd); O[lab+(', own side response' if sd else ', side follows lift as C')]=r; print(lab,'own side' if sd else 'side as C','[life h, in-plane MPa at M2, side MPa at M2]',r)
    json.dump(O,open(H/'own_box.json','w'),indent=1)
