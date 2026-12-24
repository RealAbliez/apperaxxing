"""Package C, rake arm: gaps of the parked and the working arm to package H's cutting arm, package D's roll frame, cab, legs, hip frame, torso and rock face. H: every cell its arm touches in 192 poses (H_arm_structure/swept_profile.csv; both arms turn together with the torso).
D: tubes of roll_frame_fe.py, sets 4, 5 and 6, fixed to the hip frame, torso slewed +/-40 deg. Writes brace_park_data.json. Run: python brace_park.py [search] (1 min)"""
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
        if x<0: continue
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
if __name__=='__main__' and 'search' in sys.argv:
    L=[]
    for q1 in range(25,86,5):
        for ph in range(90,151,10):
            for sw in (-30,-20,-10):
                for tl in (0,45):
                    o=report(q1,q1-ph,sw,tl); L.append((good(o),q1,ph,sw,tl,o))
    for q1 in range(25,86,5):
        b=max((x for x in L if x[1]==q1),key=lambda x:x[0]); print(b[:5],{k:v for k,v in b[5].items() if k!='where'},flush=True)
elif __name__=='__main__':
    O={}; pk=BD['park']; PK=(pk['boom_deg'],pk['stick_deg'],pk['swing_deg'],pk['blade_tilt_deg'])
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
