"""Review D: own statics of the cutting arm. Geometry numbers are typed in from package C's report and arm.py (they are the design under review); no project module is imported.
Arm plane: r from the waist axis, z up. kN, m. Angles: boom a1, stick a2, tool a3 from horizontal."""
import math,json,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; C_=H.parents[1]/'C_mining_tool'
S=np.array([.90,3.00]); L1,L2,LT=2.65,1.15,2.025; G=9.81e-3; GROW=1.15; RD=.425
u=lambda a:np.array([math.cos(a),math.sin(a)]); n=lambda a:np.array([-math.sin(a),math.cos(a)]); loc=lambda o,a,p:o+p[0]*u(a)+p[1]*n(a)
CY=dict(lift=(2,.200,.140,(1.626,2.682)),stick=(2,.180,.125,(2.216,3.334)),tilt=(1,.220,.140,(1.200,1.718)))
KG=json.load(open(C_/'arm_data.json'))['mass_kg']['parts']
AB=lambda k:math.pi/4*CY[k][1]**2; AR=lambda k:math.pi/4*(CY[k][1]**2-CY[k][2]**2)
PF,PV=80.,150/(math.pi*.85*65/60); M1,M2=PV*1.25*2**.5,PF*1.25*2**.5
def ik(r,z,a3):
    W=np.array([r,z])-LT*u(a3); d=W-S; D=np.hypot(*d)
    if not abs(L1-L2)*1.02<D<.985*(L1+L2): return None
    a1=math.atan2(d[1],d[0])+math.acos((L1**2+D*D-L2**2)/(2*L1*D)); E=S+L1*u(a1); w=W-E; return a1,math.atan2(w[1],w[0]),a3
def geo(q):
    a1,a2,a3=q; E=S+L1*u(a1); W=E+L2*u(a2); D=W+LT*u(a3)
    return dict(S=S,E=E,W=W,D=D,lift=(S+[.54,-.59],loc(S,a1,(2.20,-.38))),stick=(loc(S,a1,(-.20,.65)),loc(E,a2,(-.85,.38))),tilt=(loc(E,a2,(-.70,.20)),W+.80*u(a3+math.radians(162))))
cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
def weights(q,g):
    a1,a2,a3=q; B,A=g['lift']; b,a=g['stick']
    return [('boom',KG['boom'],loc(S,a1,(.52*L1,0))),('lift',KG['liftcyl'],(A+B)/2),('stickcyl',KG['stickcyl'],.6*b+.4*a),('hose',KG['hoses'],loc(S,a1,(.6*L1,0))),('stick',KG['stick']+KG['guards'],loc(g['E'],a2,(.42*L2,0))),('tilt',KG['tiltcyl'],loc(g['E'],a2,(.45*L2,.45))),('hitch',KG['hitch'],loc(g['W'],a3,(.12,0))),('cutter',KG['cutter'],loc(g['W'],a3,(LT-.75,0)))]
OUT=dict(lift=('S',('boom','lift','stickcyl','hose','stick','tilt','hitch','cutter')),stick=('E',('stickcyl','stick','tilt','hitch','cutter')),tilt=('W',('hitch','cutter')))
def cyl(q,F,dead=1.,side=False):
    """cylinder-pair forces (push +) that balance tool force F (r,z) at the drum centre and the weights"""
    g=geo(q); w=weights(q,g); o={}
    for k,(J,parts) in OUT.items():
        P=g[J]; b,a=g[k]; e=(a-b)/np.hypot(*(a-b)); M=cr(g['D']-P,F)+dead*sum(-m*GROW*G*(x[0]-P[0]) for nm,m,x in w if nm in parts); arm=cr(a-P,e); o[k]=(-M/arm,arm,float(np.hypot(*(a-b))),e)
    return o,g
bar=lambda k,f:(f/(CY[k][0]*AB(k)) if f>0 else -f/(CY[k][0]*AR(k)))/100
BZ,BB=[.3,.9,1.6,3.,4.5,6.],[-90,-84,-70,-52,-30,-8]      # tool pitch wish, arm.py; tool-to-stick range -56..-9 deg
def pose(r,z):
    best=None
    for b in np.arange(-95,61,2.5):
        q=ik(r,z,math.radians(b))
        if q is None or not -56<=math.degrees(q[2]-q[1])<=-9: continue
        c=abs(b-np.interp(z,BZ,BB)); best=min(best,(c,q),key=lambda t:t[0]) if best else (c,q)
    return best[1] if best else None
CP=json.load(open(C_/'arm_data.json'))['cut_points']
POS={k:tuple(q) for k,q in json.load(open(H/'poses_C.json'))['poses'].items()}      # C's own checked poses (input data)
if __name__=='__main__':
    print('M1',round(M1,1),'M2',round(M2,1)); W={}
    for k,v in CP.items():
        q=[math.radians(x) for x in v['joint_deg']]; g=geo(q); assert np.hypot(*(g['D']-[v['r'],v['z']]))<.01,(k,g['D'],v)
    for c,F in (('M1',M1),('M2',M2)):
        for k,q in POS.items():
            for a in np.radians(range(0,360,5)):
                o,g=cyl(q,F*u(a))
                for j,x in o.items(): s='push' if x[0]>0 else 'pull'; W[c,j,s]=max(W.get((c,j,s),(0,)),(bar(j,x[0]),k,abs(x[0])/CY[j][0]))
    for k,v in W.items(): print(*k,round(v[0]),'bar',v[1],round(v[2]),'kN each')
    print('stick angle below boom, deg:',sorted(round(math.degrees(q[0]-q[1])) for q in POS.values())); print('tilt horn to stick axis, deg',sorted({round(math.degrees(q[2]-q[1])+162) for q in POS.values()}))
    json.dump({' '.join(k):[round(v[0]),v[1],round(v[2])] for k,v in W.items()},open(H/'own_arm.json','w'),indent=1)
