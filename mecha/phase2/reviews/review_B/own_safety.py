"""Review B: own checks of package D. (1) ROPS capacity by plastic hinges, (2) roll on 25 and 15 deg as a rigid outline, (3) loss of a corner pair of legs on 0, 5, 10 deg WITH momentum, (4) slew ring with the maker's method.
Own code; mass list and geometry from params.yaml, outline points typed in from the reports."""
import yaml,numpy as np,math,json,pathlib
H=pathlib.Path(__file__).resolve().parent; P=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml')); C=P['machine']; g=9.81; O={}
m=np.array([i['kg'] for i in C['masses']],float); x=np.array([i.get('pos_walk',i['pos']) for i in C['masses']],float); m*=C['max_mass_kg']/m.sum(); M=m.sum(); cg=(m[:,None]*x).sum(0)/M
size={'leg':(.7,2.5,1.2),'hip frame':(10.4,2.6,.8),'torso':(2.6,2.2,1.3),'cab':(1.7,1.4,1.75),'ballast':(2.8,1.6,.14),'boom':(2.5,.8,1.),'stick':(2,.8,.8),'cutting':(1.2,1.5,1.2)}
J=np.zeros((3,3))
for i,(q,w) in enumerate(zip(x,m)):
    a,b,c=next((v for k,v in size.items() if C['masses'][i]['name'].startswith(k)),(1.2,1.2,1.2)); d=q-cg; J+=w*((d@d)*np.eye(3)-np.outer(d,d))+w/12*np.diag([b*b+c*c,a*a+c*c,a*a+b*b])
O['mass, cg, inertia about the centre (roll, pitch, yaw), t m2']=[round(M),[round(float(v),3) for v in cg],[round(v/1e3) for v in np.diag(J)]]
# (1) ROPS
Wp=lambda a,b,t:(b*a*a-(b-2*t)*(a-2*t)**2)/4; fy=355.; My,Mz=[Wp(*q,12.5)*fy/1e6 for q in ((200,120),(120,200))]
for h in (1.45,1.55): O[f'ROPS plastic load, 8 hinges {h} m apart: lateral, longitudinal kN; displacement for 155 kJ, mm']=[round(8*My/h),round(8*Mz/h),round(155.3e3/(8*My/h)+8*My/h/54/2)]
O['squash load of four posts, kN']=round(4*(200*120-175*95)*355/1e3); O['required: lateral, energy, vertical, longitudinal']=[round(10*M/1e3),round(2.03*M/1e3,1),round(19.61*M/1e3),round(8*M/1e3)]
c=np.array(json.load(open(H.parents[1]/'D_cockpit_safety/rops_fe.json'))['base']['curve_mm_kN_kJ']); O['D FE curve: last point mm, kN, kJ; energy by own trapezoid']=[*c[-1].tolist(),round(float(np.trapezoid(c[:,1],c[:,0])/1e3),1)]
O['energy at 362 mm, extrapolated, kJ']=round(float(c[-1,2]+(362-c[-1,0])*c[-1,1]/1e3),1)
# (2) roll: rigid outline in the y-z plane; pivots in turn over the hull corners; plastic impact at each new corner
def roll(slope,side,h=None,w0=.05):
    from scipy.spatial import ConvexHull
    kn=(1.90+2.*math.cos(.2)+.27,1.70+2.*math.sin(.02)) # placeholder replaced below
    r=1.5; z=1.7; L=math.hypot(r,z); th=math.atan2(-z,r)+math.acos((4+L*L-3.24)/(4*L)); kn=(1.9+2*math.cos(th)+.27,1.7+2*math.sin(th))
    pt={'foot':(3.4+.437,0),'foot up':(-3.837,0),'knee':kn,'knee up':(-kn[0],kn[1]),'cab':(1.85*side,4.80),'boom':(.3,5.75),'boom2':(-.3,5.75),'rake':(-1.37*side,3.0)}; nm=list(pt); A=np.array([pt[k] for k in nm]); hu=ConvexHull(A).vertices; hu=[*hu[list(hu).index(0):],*hu[:list(hu).index(0)]]
    G=np.array([side*cg[1],cg[2]]); Jx=J[0,0]; a=math.radians(slope); up=np.array([math.sin(-a)*-1*-1,math.cos(a)]); out=[]; w=None; phi=0.
    height=lambda p,f:(lambda d:(-d[0]*math.sin(a+f)+d[1]*math.cos(a+f)))(G-p)            # body turned clockwise by f (downhill +y), ground slope a
    for k in range(2*len(hu)):
        p,q=A[hu[k%len(hu)]],A[hu[(k+1)%len(hu)]]; e=q-p; f1=math.atan2(e[1],e[0])
        while f1<phi-1e-9: f1+=2*math.pi
        hs=[height(p,f) for f in np.linspace(phi,f1,600)]; I1=Jx+M*((G-p)@(G-p)); I2=Jx+M*((G-q)@(G-q)); K0=.5*I1*(w0 if w is None else w)**2; top=max(hs)
        if w is not None and K0<M*g*(top-hs[0]): out.append(('rests on',nm[hu[k%len(hu)]])); break
        K=K0+M*g*((top if w is None else hs[0])-hs[-1]); w1=math.sqrt(2*K/I1); w2=max(0,w1*(Jx+M*((G-p)@(G-q)))/I2); out.append((nm[hu[(k+1)%len(hu)]],round(K/1e3),round((K-.5*I2*w2*w2)/1e3),round(w1*float(np.linalg.norm(e)),1))); w=w2; phi=f1
        if phi>2*math.pi: break
    return out
for s in (25,15,10): O[f'roll {s} deg, cab downhill: corner, kinetic energy, energy lost in the impact kJ, speed m/s']=roll(s,1); 
O['roll 25 deg, cab uphill']=roll(25,-1)
# (3) corner pair lost: rotate about the line through the two nearest feet left, land on a frame corner, then does the momentum carry it over the next edge?
feet={l['id']:np.array([*l['foot'],0.],float) for l in C['legs']}
def rot(e,t): K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def pair(lost,slope,level,az,air=True):
    """air: the third leg of that side is in its swing, as in D's worst case. lost: two legs; slope of the ground deg toward azimuth az; body levelled by 'level' deg of it. Returns dict"""
    left=[v for k,v in feet.items() if k not in lost]; s=np.sign(feet[lost[0]][1]); fr=np.sign(feet[lost[0]][0]); cands=[np.array([fr*(4.85 if fr>0 else 5.55),s*1.05,1.27]),np.array([(4.5 if fr>0 else -5.0),s*1.66,1.26]),np.array([(1.33 if fr>0 else -1.83),s*1.66,1.26])]
    near=feet[({(1,1):'L4',(-1,1):'L1',(1,-1):'R4',(-1,-1):'R1'} if air else {(1,1):'L3',(-1,1):'L2',(1,-1):'R3',(-1,-1):'R2'})[(int(fr),int(s))]]; opp=feet[{(1,1):'R1',(-1,1):'R4',(1,-1):'L1',(-1,-1):'L4'}[(int(fr),int(s))]]
    u=np.array([math.cos(az),math.sin(az),0]); sl=math.radians(slope); lv=math.radians(level); down=np.array([*(math.sin(sl)*u[:2]),-math.cos(sl)])      # gravity direction in ground axes
    k=np.array([-u[1],u[0],0]); Rl=rot(k,-lv); c0=Rl@cg if level else cg                                     # body turned back toward level about its centre line at ground level (legs do the levelling)
    e=opp-near; e/=np.linalg.norm(e); mid=near; 
    if (np.cross(e,feet[lost[0]]-mid))[2]>0: e=-e           # so that a positive turn about e lowers the lost corner
    d=c0-mid; out_=np.cross(-e,[0,0,1.]); 
    f=lambda t:-(M*g)*(down@(rot(e,t)@d))                    # potential energy, J (up positive)
    ts=np.linspace(0,1.2,1201); pts=[Rl@q for q in cands]; low=[min((rot(e,t)@(q-mid))[2] for q in pts) for t in ts]
    n=next((i for i,v in enumerate(low) if v<=0),None)
    if f(ts[1])>f(0): return dict(stable=True)
    if n is None: return dict(no_landing=True)
    t=ts[n]; V=np.array([f(q) for q in ts[:n+1]]); K=V[0]-V.min() if V[-1]==V.min() else V[0]-V[-1]; R=rot(e,t); Jg=R@Rl@J@Rl.T@R.T; r=R@d; I1=e@Jg@e+M*(r@r-(r@e)**2); w=math.sqrt(2*K/I1); q=min(pts,key=lambda q:(R@(q-mid))[2]); cn=mid+R@(q-mid); G=mid+r; v=np.cross(w*e,r); lean=math.degrees(math.acos((R@Rl@np.array([0,0,1.]))@-down)); best=None
    for a in (near,opp):                                     # edges left after landing: corner-to-foot
        e2=a-cn; e2/=np.linalg.norm(e2); 
        if np.cross(e2,G-cn)[2]<0: e2=-e2                    # centre on the left; tipping out is a positive turn about e2
        ax=e2; r2=G-cn; Hc=Jg@(w*e)+np.cross(r2,M*v); I2=ax@Jg@ax+M*(r2@r2-(r2@ax)**2); w2=(ax@Hc)/I2; h=[-(down@(rot(ax,q_)@r2)) for q_ in np.linspace(0,1.5,1501)]; bar=M*g*(max(h)-h[0]); K2=.5*I2*max(w2,0)**2; ra=K2/bar if bar>0 else 9
        if best is None or ra>best[0]: best=(ra,K2,bar,(np.cross(e2,G-cn)[2]))
    return dict(stable=False,turn=round(math.degrees(t),1),lean=round(lean,1),K=round(K/1e3),left=round(best[1]/1e3),barrier=round(best[2]/1e3),ratio=round(best[0],2),corner_speed=round(w*float(np.linalg.norm(np.cross(e,cn-mid))),1),margin=round(float(best[3]),2))
for air in (True,False):
  for sl,lv in ((0,0),(5,5),(10,5),(10,0)):
    w=[]
    for lost in (('L1','L2'),('L3','L4'),('R1','R2'),('R3','R4')):
        for az in np.radians(np.arange(0,360,10)):
            q=pair(lost,sl,lv,az,air)
            if 'ratio' in q: w.append((q['ratio'],lost,round(math.degrees(az)),q))
    w.sort(key=lambda v:-v[0]); O[f'corner pair lost, slope {sl}, body levelled {lv} deg, third leg of that side '+('in the air' if air else 'down')]=[w[0][1:] if w else 'stands',f'momentum carries it over in {sum(v[0]>1 for v in w)} of {4*36} cases, tips onto the frame in {len(w)}']
# (4) ring, Liebherr catalogue pp. 32, 59-64, 124
Fa,Md=23075*g/1e3,381.; K=1.8
for nm,F in (('ISO 3471 minimum 765 kN',765.),('force the cab really reaches in D FE, 1 054 kN',1054.),('x 1.2 as used for D cab mounts',1265.)):
    Mk=Md+F*(4.9-2.212); O['ring in roll-over, '+nm+': moment, Fr/Fa, S0 with f1 1.4, with 1.0; share of the curve; with Krep on the curve']=[round(Mk),round(F/Fa,1),*[round(22017/(K*f*(Fa+1.93*F+4*Mk/1.897)),2) for f in (1.4,1.)],round(Mk/(3150+.5*Fa),2),round(K*Mk/(3150+.5*K*Fa),2)]
Mk,Fr,Fx=909+381,141.4,Fa+141.4; O['ring, M2: S0 f1 1.4, 1.0, Fr/Fa']=[*[round(22017/(K*f*(Fx+1.93*Fr+4*Mk/1.897)),2) for f in (1.4,1.)],round(Fr/Fx,2)]; O['ring, walking at 21 deg lean + 0.05 g: Fr/Fa']=round(math.tan(math.radians(21))+.05,2)
json.dump(O,open(H/'own_safety.json','w'),indent=1,default=str)
for k,v in O.items(): print(k,':',v)
