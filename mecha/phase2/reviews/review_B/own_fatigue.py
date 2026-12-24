"""Review B: own fatigue sum. EN 1993-1-9 curve (m 3, then 5, cut-off at 1e8, from knowledge as in A), factor 1.35, one range per step from zero to the stance peak, 675 000 steps a leg.
Same assumed spectrum as A (slope shares, dynamic and sharing blocks, foot height), with the peak static foot loads A prints: 147, 153, 194 kN. Sideways load (tan slope + 0.05) x vertical in 12 directions. Loads and stresses are mine: beam theory, and the fe_tibia.py unit cases.
Run: python fe_tibia.py is built in (40 mm mesh, about 40 s)."""
import sys; sys.argv=['x','40']; import own_leg as ol,numpy as np,json,math; import fe_tibia as ft
STEPS=675e3; K3=[(a*b,x*y) for a,x in ((1.05,.6),(1.15,.3),(1.3,.1)) for b,y in ((.8,.35),(1.,.35),(1.25,.299),(1.75,.001))]
SL={0:(.75,147e3,.25),10:(.20,153e3,.45),25:(.05,194e3,.68)}
def dmg(cat,s,n): c=cat/1.35; d=.737*c; l=.549*d; return 0. if s<=l else n/(2e6*(c/s)**3 if s>=d else 5e6*(d/s)**5)
def life(fun,cat,kt=1.):
    D=0;top=0
    for s,(sh,N,dz) in SL.items():
        for a in np.radians(np.arange(0,360,30)):
            for d in (-dz,0,dz):
                p=ol.poses(np.array([1.45,1.6,1.75]),np.array([d]),N,math.tan(math.radians(s))+.05,np.array([a])); v=np.atleast_2d(fun(p)); r=float((np.maximum(v.max(1),0)-np.minimum(v.min(1),0)).max())*kt
                for k,w in K3: D+=dmg(cat,r*k,STEPS*sh/36*w); top=max(top,r*k)
    return [round(top),round(D,2),round(5000/max(D,1e-9))]
O={}
def fem(s):
    def f(p):
        t=.018; top=np.interp(s,(1.4,1.85),(.35,.21)); b=-.19; e=(top+b)/2; u,n=p['u'],p['n']; X=(s*u[0]+e*n[0],s*u[1]+e*n[1]); Fr,Ft,Fz,Mr,Mt,Mz=ol.section(p,X,[(p['Fk'],p['ek'],p['kl']),(p['Fh'],p['eh'],p['lug'])]); A,Wp,Ws,_=ol.boxp(top-b,.4,t,t); d=lambda a,c,q:a*q[0]+c*q[1]
        return np.stack([d(Fr,Fz,u)/A+i*Mt/Wp+j*d(Mr,Mz,n)/Ws for i in (1,-1) for j in (1,-1)])/1e6
    return f
O['femur at the hip lug, beam theory, cat 71 (A: damage 0.13 to 0.14)']=life(fem(1.59),71); O['same, cat 56 (attachment longer than 100 mm along the stress)']=life(fem(1.59),56)
def neck(p):
    v,w=p['v'],p['w']; a=p['F'][0]*w[0]+p['F'][2]*w[1]; n=p['F'][0]*v[0]+p['F'][2]*v[1]; A,W=ol.tube(.095,.05); return np.stack([(a*math.cos(q)+p['F'][1]*math.sin(q))*.085/W+n/A for q in np.arange(0,2*math.pi,math.pi/4)])/1e6
for c in (125,160):
    for kt in (1.,1.48,1.7): O[f'ankle neck, cat {c}, stress factor {kt}']=life(neck,c,kt)
def lug(p): A,W=ol.tube(.16,.10); return (p['Fh']/2*.14/W)[None]/1e6
O['hip lug pin, cat 125']=life(lug,125)
def tib(zone,face):
    k=np.where(ft.Z_[zone][ft.idx])[0]; S={'mid':[ft.SM],'face':[ft.SB,ft.ST_]}[face]; W=np.concatenate([q[:,k,0] for q in S],1)         # stress along the leg
    def f(p):
        v,w=p['v'],p['w']; d=lambda a,q:a[0]*q[0]+a[1]*q[1]; a=np.stack([d((p['F'][0],p['F'][2]),v),0*p['R'],p['F'][1],p['Fk']*d(p['ek'],v),p['Fk']*d(p['ek'],w)]); return W.T@a
    return f
for z in ft.Z_:
    if 'inner edge' in z:
        cat=90 if 'butt' in z else 125
        for q in ('mid','face'): O[f'tibia FE, {z}, {q}, cat {cat}']=life(tib(z,q),cat)
json.dump(O,open(ol.H/'own_fatigue.json','w'),indent=1); print('top range MPa, damage in 5 000 h, life h')
for k,v in O.items(): print(f'  {k:130s}',v)
