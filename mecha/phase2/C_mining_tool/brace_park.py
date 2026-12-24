"""Package C, rake arm: gaps of the parked and the working arm to package H's cutting arm, package D's roll frame, cab, legs, hip frame, torso and rock face. H: every cell its arm touches in 192 poses (H_arm_structure/swept_profile.csv; both arms turn together with the torso).
D: tubes of roll_frame_fe.py, sets 4, 5 and 6, fixed to the hip frame, torso slewed +/-40 deg. 
The walking park is judged with the torso locked at 0, H's arm in its walking pose, every leg at every pose of package E, the ground, and package D's sight model. Writes brace_park_data.json. Run: python brace_park.py [search | walk] (1 min)"""
import sys,json,math,csv,io,contextlib,numpy as np
import arm as A
sys.path.insert(0,str(A.HERE.parent/'D_cockpit_safety')); rd=math.radians
import roll_frame_fe as F
PV,ZP,L1,L2=np.array([2.10,-1.15]),2.70,3.20,3.00; BD=json.load(open(A.HERE/'brace_data.json')); MT=BD['mounts']
CELL=np.array([[float(x) for x in r] for r in list(csv.reader(open(A.HERE.parent/'H_arm_structure/swept_profile.csv')))[2:] if len(r)==4]); CLO=np.c_[1000+CELL[:,0],CELL[:,2],CELL[:,1]]/1e3; CHI=np.c_[1050+CELL[:,0],CELL[:,3],CELL[:,1]+50]/1e3
def pts(q1,q2,sw,tilt=0.,hb=.21,hs=.19):
    """sample points and radii, torso axes: boom, stick, blade (turned back by tilt deg from hanging down), post; q1, q2 elevations of boom and stick, sw swing (+ left), rad"""
    e=np.array([math.cos(sw),math.sin(sw),0]); m=np.array([-e[1],e[0],0]); z=np.array([0,0,1.]); O=np.array([*PV,ZP]); d=lambda a:math.cos(a)*e+math.sin(a)*z
    E=O+L1*d(q1); W=E+L2*d(q2); P=[]; R=[]
    for a,b,r,n in ((O,E,hb,20),(E,W,hs,20),(E,E-.75*d(q2),.13,5)): P.append(A.seg(a,b,n)); R+=[r]*n
    bl=-math.cos(tilt)*z-math.sin(tilt)*e
    for h in np.linspace(-.20,.42,6): P.append(W+h*bl+m*np.linspace(-.87,.87,24)[:,None]); R+=[.07]*24
    n1=-math.sin(q1)*e+math.cos(q1)*z; n2=-math.sin(q2)*e+math.cos(q2)*z; lb,lt,sb,st=O+MT['lift'][0]*e+MT['lift'][1]*z,O+MT['lift'][2]*d(q1)+MT['lift'][3]*n1,O+MT['stick'][0]*d(q1)+MT['stick'][1]*n1,E+MT['stick'][2]*d(q2)+MT['stick'][3]*n2
    for y in (-.17,.17): P.append(A.seg(lb+y*m,lt+y*m,10)); R+=[.08]*10
    P.append(A.seg(sb,st,10)); R+=[.09]*10
    P.append(A.seg(O+[0,0,-.30],O+[0,0,MT['lift'][1]+.05],5)); R+=[.21]*5      # swing post, last five points
    return np.vstack(P),np.array(R)
def dbox(p,lo,hi): return np.linalg.norm(np.maximum(np.maximum(np.array(lo)-p,p-np.array(hi)),0),axis=-1)
def to_arm(p,r,post=False):
    """gap to every place H's arm goes; post and boom foot are A's and H's interface and left out"""
    k=p[:,0]>-9; g=9.
    for a,b in zip(p[k],r[k]): g=min(g,float(dbox(a[None],CLO,CHI).min()-b))
    return g
TUB={}
for t in (4,5,6):
    sec=F.LEV[t]; N,M=F.model(sec); TUB[t]=[(np.array(N[a],float),np.array(N[b],float),sec[g][0]/2e3*1.2,a+'-'+b) for a,b,g in M]
def slewed(p,psi): c,s=math.cos(psi),math.sin(psi); u=p[:,:2]-[1.,0]; return np.c_[1+c*u[:,0]-s*u[:,1],s*u[:,0]+c*u[:,1],p[:,2]]
LEGS=[]
def legcaps():
    """capsules of all legs over package E's released poses, as in D's roll_frame_fit.py, right side and front left"""
    if LEGS: return LEGS
    from machine import M; C=M(); g=C['leg_geometry']; a_,b_=g['femur_m'],g['tibia_m']; P=[(float(q['reach_m']),float(q['ankle_below_hip_m'])) for q in csv.DictReader(open(A.HERE.parent/'E_controls_sensors/pose_envelope_poses.csv'))]; P=sorted({(round(r/.3)*.3,round(h/.3)*.3) for r,h in P})
    for l in C['legs']:
        x,y=l['foot']; s=1 if y>0 else -1
        for r,h in P:
            D=math.hypot(r,h)
            if D>=a_+b_ or D<=abs(a_-b_): continue
            th=math.atan2(-h,r)+math.acos((a_*a_+D*D-b_*b_)/(2*a_*D))
            if th>rd(31): continue
            for yaw in (-35,-18,0,18,35):
                w=np.array([math.sin(rd(yaw)),s*math.cos(rd(yaw)),0]); y0=np.array([x,s*1.45,1.7]); hp=y0+.45*w; kn=hp+a_*(math.cos(th)*w+[0,0,math.sin(th)]); ft=hp+r*w-[0,0,h]; bc=hp+.25*w+[0,0,.54]; lg=hp+1.6*(math.cos(th)*w+[0,0,math.sin(th)])
                LEGS.extend([(hp,kn,.30),(kn,ft,.24),(bc,lg,.15)])
    return LEGS
def standing():
    """legs at the nominal stance, right and left front and second"""
    from machine import M; C=M(); g=C['leg_geometry']; o=[]
    for l in C['legs']:
        x,y=l['foot']; s=1 if y>0 else -1
        if x<0: continue
        H=np.array([x,1.9*s,g['femur_joint_height_m']]); Fo=np.array([x,y,0.]); d=Fo-H; rh=abs(d[1]); D=math.hypot(rh,d[2]); th=math.atan2(d[2],rh)+math.acos((g['femur_m']**2+D*D-g['tibia_m']**2)/(2*g['femur_m']*D)); w=np.array([0,s,0.]); e=np.array([0,s*math.cos(th),math.sin(th)]); K=H+g['femur_m']*e; o+=[(H,K,.30),(K,Fo,.24),(H+.23*w+[0,0,.5],H+1.4*e,.15)]
    return o
STD=standing()
def report(q1,q2,sw,tilt,full=True,face=5.825):
    p,r=pts(rd(q1),rd(q2),rd(sw),rd(tilt)); o={'H arm, all 192 poses':to_arm(p,r),'cab':float((dbox(p,(0,.45,2.97),(1.75,1.85,4.80))-r).min())}; Z={k:9. for k in ('roll frame 4 t','roll frame 5 t','roll frame 6','legs standing, slew +/-40','legs walking, any pose, slew 0','hip frame')}; fx=9.; W={}
    for psi in range(-40,41,5):
        d=slewed(p,rd(psi))
        for t,k in ((4,'roll frame 4 t'),(5,'roll frame 5 t'),(6,'roll frame 6')):
            for a,b,q,n in TUB[t]:
                v=float((A.dseg(d,a,b)-q-r).min())
                if v<Z[k]: Z[k]=v; W[k]=(n,psi)
        Z['legs standing, slew +/-40']=min(Z['legs standing, slew +/-40'],min(float((A.dseg(d,a,b)-q-r).min()) for a,b,q in STD))
        if full and psi==0: Z['legs walking, any pose, slew 0']=min(float((A.dseg(d,a,b)-q-r).min()) for a,b,q in legcaps())
        k=np.ones(len(d),bool); k[-5:]=False; Z['hip frame']=min(Z['hip frame'],float((dbox(d[k],(-5.55,-1.05,1.27),(5.05,1.05,2.13))-r[k]).min()))
        if abs(psi)<=30: fx=min(fx,face-float((d[:,0]+r).max()))
    return {**{k:round(v,2) for k,v in {**o,**Z}.items()},'rock face at x 5.825, slew +/-30':round(fx,2),'top z':round(float((p[:,2]+r).max()),2),'outermost y':round(float((p[:,1]-r).min()),2),'where':W}
def good(o): return min(v for k,v in o.items() if k not in ('where','top z','outermost y'))
# ---- walking park: torso at 0 deg, H's arm in its walking pose, all eight legs at all of E's poses
EQ={'cooler':((-4.05,-1,2.18),(-3.55,1,4.0)),'engine':((-3.5,-.5,2.18),(-2.25,.5,3.4)),'tanks':((-1.85,-1,2.18),(-1.31,1,3.28)),'person on right walkway':((-.80,-1.72,2.13),(.05,-1.07,4.03)),'right ladder':((-.65,-2.47,0),(.10,-1.72,4.03)),'cab':((0,.45,2.97),(1.75,1.85,4.80)),'torso':((-.30,-1.1,2.29),(1.75,1.1,2.97)),'torso top':((-.30,-1.1,2.29),(1.75,.40,3.55)),'hip frame':((-5.55,-1.05,1.27),(5.05,1.05,2.13))}
def arm_walk():
    b=A.body3(tuple(json.load(open(A.HERE.parent/'H_arm_structure/poses.json'))['walking']),0.); return np.vstack([p for p,h in b.values()]),np.concatenate([np.full(len(p),h if h else .03) for p,h in b.values()])
def gapw(q1,q2,sw,tl,wa=None,legs=None):
    p,r=pts(rd(q1),rd(q2),rd(sw),rd(tl)); k=np.ones(len(p),bool); k[-5:]=False; a,ra=wa or arm_walk(); o={'H arm, walking pose':float((np.linalg.norm(p[k][:,None]-a[None],axis=2)-r[k][:,None]-ra[None]).min())}
    o['cab']=float((dbox(p,*EQ['cab'])-r).min()); o['frame, torso, machinery, walkway']=min(float((dbox(p[k],*v)-r[k]).min()) for n,v in EQ.items() if n!='cab'); o['roll frame, sets 4 to 6']=min(float((A.dseg(p,x,y)-q-r).min()) for t in TUB for x,y,q,_ in TUB[t]); o['legs']=min(float((A.dseg(p[k],x,y)-q-r[k]).min()) for x,y,q in (legs or legcaps()))
    return o,dict(top=float((p[k,2]+r[k]).max()),lowest=float((p[k,2]-r[k]).min()),front=float((p[:,0]+r).max()),outermost_y=float((p[:,1]-r).min()))
def sight(cfgs):
    """share of the ground, and of a person 1.5 m tall, within 12 m that the operator sees without the rake arm and loses with it (package D's visibility.py, its shapes, direct sight only)"""
    import visibility as V; full=[x for x in V.scene('walk') if x[-1]!='brace']; X,Y=np.meshgrid(np.arange(-12,14.01,.25),np.arange(-12.5,12.51,.25)); g=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]; g=g[np.hypot(g[:,0]-1,g[:,1])<=12]; fr=(g[:,0]>4.9)&(abs(g[:,1])<6); si=V.CAB['sip']
    def seen(c,h):
        s=list(full)
        if c:
            q1,q2,sw,tl=[rd(x) for x in c]; e=np.array([math.cos(sw),math.sin(sw),0]); m=np.array([-e[1],e[0],0]); z=np.array([0,0,1.]); O=np.array([*PV,ZP]); d=lambda a:math.cos(a)*e+math.sin(a)*z; E=O+L1*d(q1); W_=E+L2*d(q2); bl=-math.cos(tl)*z-math.sin(tl)*e
            s+=[V.cap(O,E,.18,True,'brace'),V.cap(E-.65*d(q2),W_,.15,True,'brace')]+[V.cap(W_+u*bl-.83*m,W_+u*bl+.83*m,.07,True,'brace') for u in np.linspace(-.2,.38,6)]
        hid=np.ones(len(g),bool)
        for dx,dy in V.EYES: hid&=V.hidden(np.array([si[0]+dx,si[1]+dy,si[2]+V.EYE_H]),g+[0,0,h],s,0.)
        return ~hid
    b={h:seen(None,h) for h in (0.,1.5)}; o={}
    for n,c in cfgs.items(): o[n]={k:round(float((b[h]&~seen(c,h))[w].sum()/b[h][w].sum()),3) for k,h,w in (('ground, all round',0.,slice(None)),('ground, front',0.,fr),('person, all round',1.5,slice(None)),('person, front',1.5,fr))}
    return o
def first(c,t=4):
    """fall in any direction about the foot edge: what lands first, with the rake arm at c. Legs: feet, knees; roll frame set t. Directions in deg from straight ahead, - to the right"""
    from machine import M; C=M(); H=[]
    for l in C['legs']:
        x,y=l['foot']; s=1 if y>0 else -1; H+=[(x+.36,y,0),(x,y+.36*s,0)]+[(x,s*3.9,2.0),(x,s*4.17,1.73)]
    H=np.array(H+[(5.05,-1.05,1.27),(5.05,-1.05,2.13),(5.05,1.05,1.27),(5.05,1.05,2.13)]); a,ra=arm_walk(); p,r=pts(*[rd(v) for v in c]); f0=np.array([q for x,y,q,_ in TUB[t] for q in (x,y)]); fr=np.array([q for x,y,q,_ in TUB[t] for _ in 'ab']); o={}
    for az in range(-180,181,5):
        d=np.array([math.cos(rd(az)),math.sin(rd(az)),0]); ax=(H[H[:,2]==0]@d).max()
        for th in range(10,181):
            f=lambda P,q: float((-(P@d-ax)*math.sin(rd(th))+P[:,2]*math.cos(rd(th))-q).min()); v={'rake':f(p,r),'roll frame':f(f0,fr),'legs or hip frame':f(H[H[:,2]>0],0.),'cutting arm':f(a,ra)}; k=min(v,key=v.get)
            if v[k]<0: o[az]=(k,th,round(v['rake']-v[k],2)); break
    return o
def walk():
    pw,pc=BD['park_walking'],BD['park']; K=('boom_deg','stick_deg','swing_deg','blade_tilt_deg'); PW,PC=[tuple(x[k] for k in K) for x in (pw,pc)]; wa=arm_walk(); g,e=gapw(*PW,wa); R2=lambda d:{k:round(v,2) for k,v in d.items()}; o=dict(pose_deg=PW,gaps=R2(g),extent=R2(e)); print('WALKING PARK, boom / stick / swing / blade',PW,'\n  gaps',o['gaps'],'\n  extent',o['extent'])
    sl=[gapw(PW[0]+a,PW[1]+b,PW[2]+c,PW[3],wa)[0] for a in (-1,1) for b in (-1,1) for c in (-1,1)]; o['gaps, 1 deg off in each joint']={k:round(min(x[k] for x in sl),2) for k in g}; print('  1 deg off in each joint',o['gaps, 1 deg off in each joint'])
    best=None
    for n,f in (('boom, then stick and swing',(0,1,1)),('stick, then boom and swing',(1,0,1)),('swing, then boom and stick',(1,1,0)),('boom and swing, then stick',(0,1,0)),('stick and swing, then boom',(1,0,0)),('boom and stick, then swing',(0,0,1)),('all together',(2,2,2))):
        q=[]
        for t in np.linspace(0,1,21):
            s=[t if i==2 else (min(1,2*t) if i==0 else max(0,2*t-1)) for i in f]; q1=PC[0]+(PW[0]-PC[0])*s[0]; ph=PC[0]-PC[1]+(PW[0]-PW[1]-PC[0]+PC[1])*s[1]; q.append(min(gapw(q1,q1-ph,PC[2]+(PW[2]-PC[2])*s[2],0.,wa,STD)[0].values()))
        if best is None or min(q)>best[0]: best=(round(min(q),2),n)
    o['way from the upright park, standing still']=best; print('  way from the upright park with the cutting arm in its walking pose, machine standing, smallest gap',best)
    o['sight lost']=sight({'walking park':PW,'upright':PC}); print('  sight lost, share',o['sight lost'])
    for t in (4,6):
        for n,c in (('walking park',PW),('upright',PC)):
            q=first(c,t); r=[a for a,v in q.items() if v[0]=='rake']; m=min((v[2],a) for a,v in q.items() if -120<=a<=-60); o[f'lands first, {n}, roll frame set {t}']=dict(rake_first_deg=[min(r),max(r)] if r else None,right_side=m[0]); print(f'  roll frame set {t}, {n}: rake arm lands first for falls between',(min(r),max(r)) if r else 'none','deg from straight ahead; falling to the right it is still',m[0],'m or more off the ground when the first part lands')
    M_=BD['mass_kg']; f=1.08*1.0
    def cg(c):
        q1,q2,sw,_=[rd(v) for v in c]; e=np.array([math.cos(sw),math.sin(sw),0]); z=np.array([0,0,1.]); O=np.array([*PV,ZP]); d=lambda a:math.cos(a)*e+math.sin(a)*z; E=O+L1*d(q1); W_=E+L2*d(q2); x=[(M_['boom'],O+.45*L1*d(q1)),(M_['stick'],E+.42*L2*d(q2)),(M_['blade'],W_-.1*z),(M_['swing_post'],O),(M_['cylinders'],O+.4*L1*d(q1)),(M_['pins_and_bushes']+M_['hoses_with_oil']+M_['guards']+M_['holding_valves'],O+.7*L1*d(q1))]; return sum(m*p for m,p in x)/sum(m for m,p in x)
    a,b=cg(PW),cg(PC); o['centre_of_mass']=dict(walking=a.round(2).tolist(),upright=b.round(2).tolist()); print('  centre of mass of the rake arm, walking / upright',a.round(2),b.round(2)); return o
if __name__=='__main__' and 'search' in sys.argv:
    L=[]
    for q1 in range(25,86,5):
        for ph in range(90,151,10):
            for sw in (-30,-20,-10):
                for tl in (0,45):
                    o=report(q1,q1-ph,sw,tl); L.append((good(o),q1,ph,sw,tl,o))
    for q1 in range(25,86,5):
        b=max((x for x in L if x[1]==q1),key=lambda x:x[0]); print(b[:5],{k:v for k,v in b[5].items() if k!='where'},flush=True)
elif __name__=='__main__' and 'walk' in sys.argv: walk()
elif __name__=='__main__':
    O={'walking park':walk()}; pk=BD['park']; PK=(pk['boom_deg'],pk['stick_deg'],pk['swing_deg'],pk['blade_tilt_deg'])
    print('gaps in m; negative: clash'); 
    for n,v in (('parked upright: boom 70, stick -60 deg, swing 20 deg outwards',PK),('parked as filed before: boom 45, stick -59 deg, swing 20 deg outwards',(45,-59,-20,0))): o=report(*v); O[n]=o; print(n+':'); [print(f'   {k}: {x}') for k,x in o.items()]
    # as filed: base pin of the lift cylinder under the boom foot
    # working and the way there: the cutting arm stands still with the cutter raised
    pose=[(k,v) for k,v in BD['reach'].items()]; S=json.load(open(A.HERE/'brace_data.json'))['work_deg']; LIM=json.load(open(A.HERE.parent/'H_arm_structure/limits.json'))['joint_deg']; best=None
    def acp(q): b=A.body3(q,0.); return np.vstack([p for p,h in b.values()]),np.concatenate([np.full(len(p),h if h else .03) for p,h in b.values()])
    def g2(p,r_,a,ra): return float((np.linalg.norm(p[:,None]-a[None],axis=2)-r_[:,None]-ra[None]).min())
    P=[pts(rd(w['boom']),rd(w['stick']),rd(w['swing'])) for w in S.values()]; k=np.ones(len(P[0][0]),bool); k[-5:]=False
    CA=[]
    for a1 in np.arange(LIM['boom'][0],LIM['boom'][1]+.1,8):
        for a2 in np.arange(*LIM['stick_to_boom'],10):
            for a3 in np.arange(LIM['tool_to_stick'][0],LIM['tool_to_stick'][1]+.1,15):
                q=(rd(a1),rd(a1+a2),rd(a1+a2+a3)); a,ra=acp(q)
                if a[:,2].min()>2.6: CA.append((min(g2(p[k],r_[k],a,ra) for p,r_ in P),[round(math.degrees(x)) for x in q]))
    CA.sort(key=lambda x:-x[0]); CA=CA[:12]; t1=lambda t:min(1,2*t); t2=lambda t:max(0,2*t-1); id_=lambda t:t
    ORD={'stick and swing, then boom':(t2,t1,t1),'stick and boom, then swing':(t1,t1,t2),'boom, then stick and swing':(t1,t2,t2),'stick, then boom and swing':(t2,t1,t2),'all together':(id_,id_,id_)}
    def way(n,w,a,ra,o):
        g=9.; psi=rd(BD['reach'][n]['torso_slew']); fb,fst,fsw=ORD[o]
        for t in np.linspace(0,1,21):
            q1=PK[0]+(w['boom']-PK[0])*fb(t); ph=(PK[0]-PK[1])+(w['boom']-w['stick']-PK[0]+PK[1])*fst(t); p,r_=pts(rd(q1),rd(q1-ph),rd(PK[2]+(w['swing']-PK[2])*fsw(t))); g=min(g,g2(p[k],r_[k],a,ra),float((dbox(p[k],(0,.45,2.97),(1.75,1.85,4.80))-r_[k]).min())); d=slewed(p,psi)
            g=min(g,min(float((A.dseg(d[k],x,y)-q-r_[k]).min()) for x,y,q in STD),min(float((A.dseg(d,x,y)-q-r_).min()) for t_ in TUB for x,y,q,_ in TUB[t_]),float((dbox(d[k],(-5.55,-1.05,1.27),(5.05,1.05,2.13))-r_[k]).min()))
        return round(g,2)
    best=None
    for g0,q in CA:
        a,ra=acp(tuple(rd(x) for x in q)); wp={n:max((way(n,w,a,ra,o),o) for o in ORD) for n,w in S.items()}; v=min(g0,min(x[0] for x in wp.values()))
        if best is None or v>best[0]: best=(v,g0,q,wp)
    print(f'raking: cutting arm held at boom / stick / cutter {best[2]} deg, inside the range where H shows 100 mm to the cab. Smallest gap to it in the eight raking poses {best[1]:.2f} m'); print('way from parked to each pose, smallest gap to cutting arm, cab, standing legs, hip frame and roll frame, best order:'); [print('  ',n,x) for n,x in best[3].items()]
    O['raking']=dict(cutting_arm_deg=best[2],gap=round(best[1],2),way=best[3])
    json.dump(O,open(A.HERE/'brace_park_data.json','w'),indent=1)
