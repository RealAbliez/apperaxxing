"""Package E gait check: support margin over every manoeuvre (R03, R08, R09, R25) on the current machine. Quasi-static, SI (kN, m, bar).
Exact 3-D feet and centre of mass; tipping about each support edge with 0.05 g horizontal in the worst direction; a 0.05 m centre-of-mass error is taken
off every margin in the worst direction. Belly: hip frame at 1.05 m and package A's ballast at 1.12 m above the feet, 0.10 m to be left. Each foot is a ball joint 0.17 m above the ground (foot width ignored, conservative). Geometry only from params.yaml; checked against firstpass.
Limits: stance >= 0.30 m in every manoeuvre (R03, R25; covers R08 because the same feet stay down with joints locked); one more leg lost >= 0 (R09).
After a leg loss the foot loads also carry the 0.05 g push (downhill; on the level the worst of four directions), as package D does. Also checks the loss of
both legs of one safety controller: diagonal pairs as wired, and neighbours for comparison (CR-D5). Starts from and stops in a square stance, and wind: gait_starts.py.
Every slope manoeuvre is run again ('T' rows) at the 21 deg lean trip (params) with the uphill shift at its own trip. Sensor errors that hide both are in
gait_starts.py. Leg-loss pressure limits: 280 bar static hip pressure in the actual pose of every leg left (one leg or one controller lost), and 332 bar, the lowest
opening of the 341 bar hip reliefs (INTERFACES section 9), for any cylinder and for the loads.json W4 pressure (worst reach) scaled by foot load.
Usage: python gait_check.py            prints the table, writes gait_check_results.json"""
import sys,json,math,pathlib,time; import numpy as np; from numba import njit; from scipy.optimize import linprog
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'common')); from machine import f,M,ST; from legmodel import torques,bar,phi,area,ann
c=M(); l=c['leg_geometry']; IDS=[x['id'] for x in c['legs']]; FT=np.array([x['foot'] for x in c['legs']],float); MASS,CG=f.masses(c,'walk'); W=MASS*9.81e-3
SH=-c['gait']['body_shift_xy_per_phase'][0][0]; ZF=l['femur_joint_height_m']; LEV=math.radians(c['body_level_capability_deg']); STEP=f.S['step_m']['value']
ACC=f.C['walk_accel_g']; ERR=.05; YAWY=1.45; PLAN=.78; EDGE=.45; BELLY=1.05; KH=f.C['horiz_to_vert_leg_load']
# PLAN: planned leg height use +/-0.78 m of the +/-0.93 m envelope, 0.15 m kept for rough ground. EDGE: foot centre to step edge (foot radius 0.44). BELLY: underside of hip frame, ASSUMED
FTH=.17      # m, ball of the ankle above the ground the pad stands on, square to it (D-50, INTERFACES P2-3.6): hip pin 1.70 m above ground, ball 1.53 m below it
XR=FT[:,0].mean()+SH          # body point over the centre of the feet while walking (0.35 m; centre of mass is at 0.36 m)
K=c['leg_linkage']; CYL={k:dict(which=k,n=K[k]['n'],bore=K[k]['bore'],rod=K[k]['rod'],a=K[k]['base_arm_m'],b=K[k]['lug_arm_m'],g=math.radians(K[k]['offset_deg']),sign=K[k]['sign']) for k in ('hip','knee')}
LD=json.load(open(HERE.parent/'loads/loads.json')); assert abs(LD['machine']['mass_kg']-MASS)<1 and LD['foot']['W4_W5_lean_deg']==c['lean_trip_deg'],'loads.json does not match params.yaml'     # the W4 envelope is recomputed and compared below as well
_lim=lambda j: tuple(round(sum(LD['cylinder_pin_length_range_m'][j])/2+x*K[j]['stroke_m']/2,3) for x in (-1,1))        # used range in loads.json, centred in the params stroke: gives INTERFACES s3 pin-to-pin lengths
LIM=dict(yaw=(-35,35),hip=_lim('hip'),knee=_lim('knee'),depth=tuple(LD['foot']['pose_range']['height_below_hip_m']),belly=.10)      # cannot go stale: read at run time
P_DES,P_REL=ST['cylinder_design_pressure_bar'],332.      # 332: INTERFACES section 9, reliefs open 332-350 bar
TRIP=c['lean_trip_deg']; F4=LD['foot']['W4_leg_lost_static_vertical']
def w4bar(lean):
    """hip and knee bar per kN of foot load at the worst reach and height, load leaning by `lean`: same envelope as loads.py"""
    r_,d_,sg=[x.ravel() for x in np.meshgrid(np.linspace(*LD['foot']['pose_range']['reach_from_hip_m'],7),np.unique(np.r_[np.linspace(-.93,.93,17),-.68,.68]),[-1,0,1],indexing='ij')]; k=abs(d_)<=.68+1e-9; th,kn,Th,Tk=torques(l,r_[k],ZF+d_[k],F4,sg[k]*math.tan(math.radians(lean))*F4)
    return [float(np.nanmax(bar(CYL[j],th,kn,T)))/F4 for j,T in (('hip',Th),('knee',Tk))]
W4B=w4bar(TRIP); assert all(abs(W4B[i]*F4-LD['joints']['pressure_bar_W4'][j])<2 for i,j in enumerate(('hip','knee'))),(W4B[0]*F4,W4B[1]*F4); SHL=SHW=(c['gait']['uphill_shift_m'],.16); HID=.026      # uphill shift used on every slope gait (params), m, and the trip 0.04 m (three standard deviations) below it. HID: trip less two standard deviations of the measurement
W1MAX=263.      # kN, highest walking foot load incl. 1.3 that the knee allows (lead)
P_HIP=280.      # bar, static hip pressure in the actual pose of every remaining leg after a leg loss, so the hip reliefs shut again (lead, from package B's sudden leg-loss simulation)
STRL=1.1; STR=c['gait']['stride_m']; SWU=c['gait'].get('uphill_shift_m',0.)
CTRL_PAIR=[('L1','R4'),('L4','R1'),('L2','R3'),('L3','R2')]; NEIGHB=[('L1','L2'),('L3','L4'),('R1','R2'),('R3','R4')]     # legs on one safety controller: as wired, and the rejected corner layout
S1=lambda s:[[x] for x in s.split()]
WAVE=c['gait']['phases']; AFT=WAVE[::-1]; PAIR=c['gait_level']['pairs']
TURN_L=S1('L1 L2 L3 L4 R4 R3 R2 R1'); TURN_R=TURN_L[::-1]; CRAB_L=S1('L1 L2 R3 R4 L4 L3 R2 R1')
def cyl(j,th,kn): d=CYL[j]; return np.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*np.cos(phi(j,th,kn)+d['g']))
@njit(cache=False)
def mrg(P,g,acc):
    """min over support edges of (distance inside the edge - acc x height of the mass above the edge). -9 if the feet make no polygon"""
    n=len(P); m=1e9
    for i in range(n):
        for j in range(n):
            dx,dy=P[j,0]-P[i,0],P[j,1]-P[i,1]; L=math.sqrt(dx*dx+dy*dy)
            if L<1e-6: continue
            ok=True
            for k in range(n):
                if dx*(P[k,1]-P[i,1])-dy*(P[k,0]-P[i,0])<-1e-7*L: ok=False; break
            if not ok: continue                        # not a support edge
            t=((g[0]-P[i,0])*dx+(g[1]-P[i,1])*dy)/L/L; z=P[i,2]+max(0.,min(1.,t))*(P[j,2]-P[i,2])
            m=min(m,(-(g[0]-P[i,0])*dy+(g[1]-P[i,1])*dx)/L-acc*(g[2]-z))
    return m if m<1e8 else -9.
class Terr:
    """slope gradient g; optional step s across the line d.p = d0; 'toe': slope only beyond the line; 'crest': slope only before it"""
    def __init__(s,g=(0,0),step=0.,d=(1,0),d0=0.,kind='plane'): s.g=np.array(g,float); s.st=step; s.d=np.array(d,float); s.d0=d0; s.k=kind
    def smooth(s,p):
        e=p@s.d-s.d0
        return np.maximum(e,0)*np.linalg.norm(s.g) if s.k=='toe' else np.minimum(e,0)*np.linalg.norm(s.g) if s.k=='crest' else p@s.g
    def z(s,p): return s.smooth(p)+s.st*((p@s.d-s.d0)>0)
    def slope(s,p):
        e=p@s.d-s.d0; on=e>0 if s.k=='toe' else e<0 if s.k=='crest' else np.ones(len(p),bool); return on[:,None]*s.g
    def safe(s,p):
        """foothold rule: whole pad off the edge, moved the shortest way"""
        e=p@s.d-s.d0; return p+s.d*(math.copysign(EDGE,e)-e) if s.st and abs(e)<EDGE else p
def basis(g,psi):
    h=np.array([math.cos(psi),math.sin(psi)]); e1=np.array([*h,g@h]); e1/=np.linalg.norm(e1); n=np.array([-g[0],-g[1],1.]); n/=np.linalg.norm(n); return np.stack([e1,np.cross(n,e1),n],1)
FLOOR=30.   # kN, lightest foot the sharing loop holds before a leg may lift
def steer(P,g,w,goal,cap=None,lo=0.):
    """foot loads the sharing loop can choose (more than three feet leaves free internal loads). goal 'max': smallest possible highest w*load. goal 'min': largest possible lightest foot, no foot above cap"""
    n=len(P); A=np.c_[np.vstack([np.ones(n),(P[:,:2]-g).T]),np.zeros(3)]; b=[W,0,0]
    if goal=='max': q=linprog(np.r_[np.full(n,1e-6),1],np.c_[np.diag(w),-np.ones(n)],np.zeros(n),A,b,[(lo,None)]*n+[(0,None)])
    else: q=linprog(np.r_[np.zeros(n),-1],np.c_[-np.eye(n),np.ones(n)],np.zeros(n),A,b,[(0,cap)]*n+[(None,None)])
    return (q.x[:n],q.x[n]) if q.status==0 else (None,0.)
class Sim:
    """path(t) -> ground point under the body reference, heading. t in phases. sway: body moved uphill, m, or a function of t; up: body raised; dead: leg carried in the air"""
    rec=None
    def __init__(s,T,path,phases,sway=0.,up=0.,dead=None,shift=SH,cgz=0.,press=True,start=False,steered=None,end=None):
        s.T,s.path,s.ph,s.sway,s.up,s.dead,s.press,s.start=T,path,phases,sway,up,dead,press,start; s.N=len(phases); s.nom=FT+np.array([shift-XR,0]); s.c={}; s.g={}
        s.cg=CG+np.array([0,0,cgz]); s.sw=[next((k for k,p in enumerate(phases) if i in p),None) for i in IDS]; s.Q=[]; s.Ql=[]; s.Qp=[]
        s.steered=steered; s.end=end; s.o=dict(m=9.,l=9.,tilt=0.,half=0.,reach=[9.,0.],yaw=[99.,-99.],dep=[9.,0.],fem=[99.,-99.],close=0.,belly=9.,n=0,wm=None,wl=None,light=1e9,pr=9.,nb=9.,wpr=None)
        bx,by=np.meshgrid(np.linspace(-5,4.6,13),[-YAWY,0,YAWY]); s.B=np.c_[bx.ravel(),by.ravel(),np.full(bx.size,BELLY)]-np.array([XR,0,0])
        bx,by=np.meshgrid(np.linspace(-4.95,-1.03,12),[-.80,0,.80]); s.BB=np.c_[bx.ravel(),by.ravel(),np.full(bx.size,1.12)]-np.array([XR,0,0]); s.o['ballast']=9.      # full set, 14 blocks 0.785 x 0.540 m in 7 rows, centre x -2.99 m, underside 1.12 m (package A section 6)
    def ref(s,q,psi):
        g=np.zeros(2)
        for _ in range(1 if s.T.k=='plane' else 3):
            p=q+(s.nom@basis(g,psi)[:,:2].T)[:,:2]; g=np.linalg.lstsq(np.c_[p,np.ones(8)],s.T.smooth(p),rcond=None)[0][:2]
        return g
    def at(s,t):
        k=round(t,4)
        if k not in s.g: q,psi=s.path(t); s.g[k]=(q,psi,s.ref(q,psi))
        return s.g[k]
    def place(s,i,q,psi,g,dx=0.): p=s.T.safe(q+(basis(g,psi)[:,:2]@(s.nom[i]+np.array([dx,0])))[:2]); return np.array([*p,s.T.z(p[None])[0]])
    def foot(s,i,td):
        if s.start and td<=0: td=0; tm=0                 # square stance under the body at rest
        elif s.end is not None and td+s.N-1>=s.end: tm=s.end      # last landing before the stop: square under the body at rest
        else: tm=td+(s.N-1)/2                          # nominal position at mid-stance
        if (i,td) not in s.c: s.c[i,td]=s.place(i,*s.at(tm))
        return s.c[i,td]
    def check(s,q,psi,g,ids,F,tag):
        """one posture: body levelled 5 deg (less if the leg envelope would be used up), height centred on the feet"""
        o=s.o; th=math.atan(np.linalg.norm(g)); tgt=g*math.tan(max(0,th-LEV))/math.tan(th) if th>1e-6 else g*0
        def half(gg): R=basis(gg,psi); v=(F-np.array([*q,0]))@R[:,2]; return R,(v.max()-v.min())/2,(v.max()+v.min())/2
        R,h,m=half(tgt)
        if h>PLAN:
            a=np.linalg.lstsq(np.c_[F[:,:2],np.ones(len(F))],F[:,2],rcond=None)[0][:2]
            for w in np.linspace(.05,1,20):
                R,h,m=half(tgt+w*(a-tgt))
                if h<=PLAN: break
        sw_=s.sway(tag[0]) if callable(s.sway) else s.sway; Q3=np.array([*(q+sw_*g/max(np.linalg.norm(g),1e-9)),0])+np.array([0,0,(m+s.up)/R[2,2]]); gc=Q3+R@(s.cg-np.array([XR,0,0])); n=len(ids)
        F=F+np.c_[np.zeros((n,2)),FTH*np.sqrt(1+(s.T.slope(F[:,:2])**2).sum(1))]      # from here on F is the ball, where the leg is pinned and its force acts. The software plans the ball over the foothold, so only its height changes
        m=mrg(F,gc,ACC)-ERR; L=[mrg(np.delete(F,j,0),gc,ACC)-ERR for j in range(n)]; j=int(np.argmin(L))
        if m<o['m']: o['m']=m; o['wm']=tag
        if L[j]<o['l']: o['l']=L[j]; o['wl']=(*tag,'then lose '+IDS[ids[j]])
        gd=np.linalg.norm(g); PUSH=[-g/gd] if gd>1e-6 else [np.array(x_,float) for x_ in ((1,0),(-1,0),(0,1),(0,-1))]; hz=ACC*(gc[2]-F[:,2].mean()); PL=[]
        for sets,k_ in ((CTRL_PAIR,'pr'),(NEIGHB,'nb')):
            for p_ in sets:
                kp=[j_ for j_,i_ in enumerate(ids) if IDS[i_] not in p_]
                if len(kp)==n: continue
                m_=mrg(F[kp],gc,ACC)-ERR
                if m_<o[k_]:
                    o[k_]=m_
                    if k_=='pr': o['wpr']=(*tag,'then lose '+'+'.join(p_))
                if k_=='pr' and m_>0: PL.append(kp)
        v=(F-Q3)@R+np.array([XR,0,0]); d=v[:,:2]-np.c_[FT[ids,0],np.sign(FT[ids,1])*YAWY]; rr=np.hypot(d[:,0],d[:,1]); re=rr-l['coxa_m']; ya=np.degrees(np.arctan2(d[:,0],abs(d[:,1]))); de=ZF-v[:,2]
        for k,x in (('reach',re),('yaw',ya),('dep',de)): o[k]=[min(o[k][0],x.min()),max(o[k][1],x.max())]
        for a_,b_ in ((0,1),(1,2),(2,3),(4,5),(5,6),(6,7)):              # neighbours on one side turning toward each other
            if a_ in ids and b_ in ids: o['close']=max(o['close'],ya[ids.index(b_)]-ya[ids.index(a_)])
        if s.rec is not None: s.rec.append(dict(t=tag[0],who=tag[1],ids=list(ids),F=F.copy(),gc=gc.copy(),R=R.copy(),d=d.copy(),re=re.copy(),de=de.copy(),ya=ya.copy(),g=g.copy()))      # for sf02b.py and envelope.py
        ta=np.degrees(torques(l,re,de,1.,0.)[0]); o['fem']=[min(o['fem'][0],np.nanmin(ta)),max(o['fem'][1],np.nanmax(ta))]
        b=Q3+s.BB@R.T; o['ballast']=min(o['ballast'],(b[:,2]-s.T.z(b[:,:2])).min()); b=Q3+s.B@R.T; o['belly']=min(o['belly'],(b[:,2]-s.T.z(b[:,:2])).min()); o['half']=max(o['half'],h); o['tilt']=max(o['tilt'],math.degrees(math.acos(R[2,2]))); o['n']+=1
        if s.press:                                    # foot loads by firstpass.loads (equal sharing), reaction vertical in the world, turned into body axes
            e=d/rr[:,None]; fz=R[2]; row=lambda kp,N: np.c_[re[kp],de[kp],N*fz[2],N*(e[kp]@fz[:2]),N*abs(e[kp,0]*fz[1]-e[kp,1]*fz[0]),N]
            if m>0:
                ll=f.loads(F[:,:2],gc[:2],W)
                if s.steered in ('max','floor'):                            # weight: largest share of a W1 design load per kN on that foot, 0.47 horizontal any way, 1.3 factor
                    a_=np.array([[abs(x) for x in torques(l,re,de,1.,h_)[2:]] for h_ in (-KH,KH)]).max(0); w_=1.3*np.max([np.full(n,1/LD['foot']['W1_walking_vertical_incl_1.3']),a_[0]/LD['joints']['hip_torque'],a_[1]/LD['joints']['knee_torque'],KH*rr/LD['joints']['yaw_torque'],(rr+KH*de)/LD['joints']['coxa_kingpin_moment']],0)
                    ll,u_=steer(F,gc[:2],w_,'max',lo=FLOOR if s.steered=='floor' else 0.); ll=f.loads(F[:,:2],gc[:2],W) if ll is None else ll; o['use']=max(o.get('use',0),float((w_*ll).max()))

                o['light']=min(o['light'],float(ll.min())); s.Q.append(row(np.arange(n),1.3*ll))
            if tag[0]%1==0:
                for u_ in PUSH:
                    if L[j]>0: kp=np.delete(np.arange(n),j); s.Ql.append(row(kp,f.loads(F[kp][:,:2],gc[:2]+hz*u_,W)))
                    for kp in PL: s.Qp.append(row(np.array(kp),f.loads(F[kp][:,:2],gc[:2]+hz*u_,W)))
    def done(s):
        o=s.o
        for nm,q in (('p',s.Q),('pl',s.Ql),('pp',s.Qp)):
            if not q: o[nm]=None; continue
            q=np.concatenate(q); th,kn,T1,T2=torques(l,*q[:,:4].T); y=q[:,4]*(q[:,0]+l['coxa_m'])/K['yaw']['arm_m']/(area(160)+ann(160))/100; B=lambda j,T: round(float(np.nanmax(bar(CYL[j],th,kn,T))))
            o[nm]={'hip':B('hip',T1),'knee':B('knee',T2),'yaw':round(float(y.max())),'N':round(float(q[:,5].max()))}
            if nm!='p': hp_=bar(CYL['hip'],th,kn,T1); i_=int(np.nanargmax(hp_)); o[nm]['hip_at']=[round(float(x_),2) for x_ in (q[i_,0],q[i_,1])]+[round(float(q[i_,5]))]; o[nm]['hip_at_W4']=round(float(np.nanmax(hp_/q[:,5]))*F4)      # reach, height below hip, foot load of the leg with the highest hip pressure; and the pressure if W4 stood on any foot position used
            if nm=='p':
                o['cyl']={j:[float(np.nanmin(cyl(j,th,kn))),float(np.nanmax(cyl(j,th,kn)))] for j in CYL}; A=[torques(l,q[:,0],q[:,1],q[:,2],x*KH*q[:,2]) for x in (-1,1)]
                o['p']['hip47'],o['p']['knee47']=[max(B(j,a[2+i]) for a in A) for i,j in enumerate(('hip','knee'))]   # with 0.47 horizontal load in or out, as loads.py
                o['p']['yaw47']=round(float((KH*q[:,2]*(q[:,0]+l['coxa_m'])).max()/K['yaw']['arm_m']/(area(160)+ann(160))/100)); o['p']['T']=[round(float(max(abs(a[2]).max() for a in A))),round(float(max(abs(a[3]).max() for a in A))),round(float((KH*q[:,2]*(q[:,0]+l['coxa_m'])).max()))]; o['p']['king']=round(float((q[:,2]*(q[:,0]+l['coxa_m'])+KH*q[:,2]*q[:,1]).max()))
        return o
    def run(s,n,fr=(0,.5,1.)):
        """continuous gait, n phases"""
        for k in range(n):
            swing=s.ph[k%s.N]; ids=[i for i in range(8) if IDS[i] not in swing and IDS[i]!=s.dead]
            F=np.array([s.foot(i,((k-1-s.sw[i])//s.N)*s.N+s.sw[i]+1) for i in ids])
            for x in fr: s.check(*s.at(k+x),ids,F,(round(k+x,2),'+'.join(swing)+' up'))
        return s.done()
    def run_stop(s,n,D):
        """step-crossing gait: body stands while the legs step one at a time by D, then moves D with all eight feet down. path(t): body stand k at t=k"""
        for k in range(n):
            q,psi,g=s.at(k); old=[s.place(i,q,psi,g,-D/2) for i in range(8)]; new=[s.place(i,q,psi,g,D/2) for i in range(8)]; up=set()
            for a,p in enumerate(s.ph):
                i=IDS.index(p[0]); ids=[j for j in range(8) if j!=i]; s.check(q,psi,g,ids,np.array([new[j] if j in up else old[j] for j in ids]),(k,p[0]+' up')); up.add(i)
            for x in (.33,.67): s.check(*s.at(k+x),list(range(8)),np.array(new),(k+x,'body moving'))
        return s.done()
def walk(stride,N,dirn=0.,psi=0.,q0=(0,0),turn=0.,ramp=0,end=None):
    """dirn: travel direction relative to heading; turn: heading change per cycle (rad); ramp, end: phases at half speed after a start from rest at t = 0 and before a stop at rest at t = end; the body stands still outside that time.
    Without ramp the path runs through negative times too, so feet that landed before t = 0 are where a steady gait puts them"""
    a=stride/(N-1); w=turn/N
    def p(t):
        if ramp:
            t=max(t,0.) if end is None else min(max(t,0.),end); e_=0. if end is None else max(0.,t-(end-ramp)); t=t-min(t,ramp)/2-e_/2
        if abs(w)<1e-12: u=psi+dirn; return np.array(q0)+a*t*np.array([math.cos(u),math.sin(u)]),psi
        r=a/w; u0=psi+dirn; u=u0+w*t; return np.array(q0)+r*np.array([math.sin(u)-math.sin(u0),-math.cos(u)+math.cos(u0)]),psi+w*t
    return p
rd=math.radians; slope=lambda az,deg=25: math.tan(rd(deg))*np.array([math.cos(rd(az)),math.sin(rd(az))])     # az: uphill direction relative to heading 0
def cross(az,h,s,st=1.0567,off=0.,deg=25,order=WAVE,shift=SH,**k):
    """cross a +/-0.5 m step with the stop-and-step gait; h: angle of the edge from square; off: error of the approach distance; stride 1.0567 m = a third of the leg spacing, so all rows straddle the edge together"""
    d=(math.cos(rd(h)),math.sin(rd(h))); x0=FT[0,0]+shift-XR; pc=1/math.sqrt(1+(slope(az,deg)[0] if az is not None else 0)**2) if az is not None else 1.
    T=Terr(slope(az,deg) if az is not None else (0,0),s*STEP,d,0.); q0=(-(x0+4*st)*pc+off,0)
    return Sim(T,lambda t:(np.array([q0[0]+st*pc*t,0.]),0.),order,shift=shift,**k).run_stop(17,st)
def trans(kind,h,d,deg=25,**k):
    psi=rd(h)+(math.pi if d<0 else 0); n=int(14/.114/max(math.cos(rd(h)),.3)); return Sim(Terr((math.tan(rd(deg)),0),kind=kind),walk(.8,8,0,psi,(-7*d,0)),WAVE,**k).run(n,(0,1.))
RES={}
def show(name,rows,lim=.30,geo=True,second=True,wb=None):
    m=min(rows,key=lambda r:r[1]['m']); k=min(rows,key=lambda r:r[1]['l']); g=lambda n,j: max((r[1][n][j] for r in rows if r[1].get(n)),default=None)
    mm=lambda x: [round(float(min(r[1][x][0] for r in rows)),2),round(float(max(r[1][x][1] for r in rows)),2)]
    r=dict(margin=round(float(m[1]['m']),2),margin_case=[str(m[0]),str(m[1]['wm'])],leg_lost=round(float(k[1]['l']),2),leg_lost_case=[str(k[0]),str(k[1]['wl'])],tilt=round(max(x[1]['tilt'] for x in rows),1),legs_pm=round(max(x[1]['half'] for x in rows),2),reach=mm('reach'),depth=mm('dep'),yaw=mm('yaw'),femur=mm('fem'),closing=round(max(float(x[1]['close']) for x in rows),1),
      belly=round(float(min(x[1]['belly'] for x in rows)),2),ballast=round(float(min(x[1]['ballast'] for x in rows)),2),bar_1p3=[g('p',j) for j in ('hip','knee','yaw')],bar_with_0p47=[g('p',j) for j in ('hip47','knee47','yaw47')],torque_kNm=[max((x[1]['p']['T'][i] for x in rows if x[1].get('p')),default=None) for i in range(3)],kingpin_kNm=g('p','king'),bar_leg_lost=[g('pl',j) for j in ('hip','knee','yaw')],foot_kN=[g('p','N'),g('pl','N')],controller_lost=round(float(min(x[1]['pr'] for x in rows)),2),controller_lost_case=str(min(rows,key=lambda x:x[1]['pr'])[1]['wpr']),neighbours_lost=round(float(min(x[1]['nb'] for x in rows)),2),bar_controller_lost=[g('pp',j) for j in ('hip','knee','yaw')],hip_if_W4_on_any_foot=max(g('pl','hip_at_W4') or 0,g('pp','hip_at_W4') or 0),foot_controller_lost_kN=g('pp','N'),poses=sum(x[1]['n'] for x in rows),lightest_foot_kN=round(min(x[1]['light'] for x in rows)),share_of_W1=round(max(x[1]['use'] for x in rows),2) if all('use' in x[1] for x in rows) else None)
    f_=max(r['foot_kN'][1] or 0,r['foot_controller_lost_kN'] or 0); r['bar_leg_lost_worst_reach']=[round(x*f_) for x in (wb or W4B)]
    cy={j:[round(min(x[1]['cyl'][j][0] for x in rows if 'cyl' in x[1]),2),round(max(x[1]['cyl'][j][1] for x in rows if 'cyl' in x[1]),2)] for j in CYL} if any('cyl' in x[1] for x in rows) else None; r['cyl']=cy; bad=[]
    if r['margin']<lim: bad.append('margin')
    if second and r['leg_lost']<0: bad.append('leg lost')
    if geo:
        for a,b in (('yaw',r['yaw']),('depth',r['depth']))+((('hip',cy['hip']),('knee',cy['knee'])) if cy else ()):
            if b[0]<LIM[a][0]-.005 or b[1]>LIM[a][1]+.005: bad.append(a)
        if min(r['belly'],r['ballast'])<LIM['belly']: bad.append('belly')
    if second and r['foot_kN'][0] and r['foot_kN'][0]>W1MAX: bad.append('walking foot load over 263')
    if r['bar_with_0p47'][0] and max(r['bar_with_0p47'])>P_DES: bad.append('pressure')
    if second and r['bar_leg_lost'][0] and max(r['bar_leg_lost'])>P_REL: bad.append('pressure, leg lost')
    if second and max(r['bar_leg_lost'][0] or 0,r['bar_controller_lost'][0] or 0)>P_HIP: bad.append('hip in pose over 280')
    if second and r['controller_lost']<0: bad.append('controller lost')
    if second and r['bar_controller_lost'][0] and max(r['bar_controller_lost'])>P_REL: bad.append('pressure, controller lost')
    if second and max(r['bar_leg_lost_worst_reach'])>P_REL: bad.append('pressure at worst reach, leg lost')
    r['fails']=bad; RES[name]=r
    print(f"{name:58s} {r['margin']:5.2f} {r['leg_lost']:6.2f} {'ok' if not bad else 'FAIL '+','.join(bad)} | tilt {r['tilt']} legs +/-{r['legs_pm']} depth {r['depth']} reach {r['reach']} yaw {r['yaw']} femur {r['femur']} closing {r['closing']} cyl {list(cy.values()) if cy else None} belly {r['belly']} ballast {r['ballast']} bar {r['bar_1p3']} {r['bar_with_0p47']} lost {r['bar_leg_lost']} at worst reach {r['bar_leg_lost_worst_reach']} T {r['torque_kNm']} {r['kingpin_kNm']} foot {r['foot_kN']} lightest {r['lightest_foot_kN']} W1 share {r['share_of_W1']} n {r['poses']} | {r['leg_lost_case']} | controller lost {r['controller_lost']} (neighbours {r['neighbours_lost']}) bar {r['bar_controller_lost']} foot {r['foot_controller_lost_kN']} {r['controller_lost_case']}",flush=True); return r
if __name__=='__main__':
    t0=time.time(); A24=range(0,360,15); F2=(0,1.); g25=math.tan(rd(25))
    rng=np.random.default_rng(0); dm=0.
    for _ in range(300):
        k=rng.integers(5,9); p=FT[rng.choice(8,k,False)]+rng.uniform(-.4,.4,(k,2)); q=rng.uniform(-1,1,2); dm=max(dm,abs(mrg(np.c_[p,np.zeros(len(p))],np.array([*q,2.]),0.)-f.margin(p,q)))
    print(f"check 1: my margin against firstpass.margin on 300 random stances, largest difference {dm:.1e} m"); 
    P=lambda path,ph,deg=25,az=A24,n=8,**k:[((f'uphill at {a} deg',),Sim(Terr(slope(a,deg)),path,ph,**k).run(n)) for a in az]
    print('columns: name, stance margin, margin after one more leg lost (both after 0.05 m centre-of-mass error), verdict | posture | bar = hip, knee, yaw')
    SW=SHL[0]; print(f"cylinder pin-to-pin limits used, m: {LIM['hip']} {LIM['knee']}; stride {STR}, uphill shift {SW}")
    A30=range(0,360,30); print('\n-- why the leg orders matter (rejected cases, stride and shift from params)'); r=show('0 ahead, no uphill shift',P(walk(STR,8),WAVE))
    print(f"check 2: before the 0.05 m error: {r['margin']+ERR:.2f} / {r['leg_lost']+ERR:.2f} m; loads.json has {LD['machine']['margin_25deg_m']} / {LD['machine']['margin_leg_lost_25deg_m']} (planar approximation)")
    show('0 astern in the ahead order',P(walk(STR,8,math.pi),WAVE,az=A30,sway=SW)); show('0 sideways in the ahead order',P(walk(.8,8,rd(90)),WAVE,az=A30,sway=SW)); show('0 pairs on 25 deg',P(walk(STR,4),PAIR,25,A30,n=4,sway=SW))
    show('0 step on 25 deg, any heading, continuous wave',[((a,h,s),Sim(Terr(slope(a),s*STEP,(math.cos(rd(h)),math.sin(rd(h)))),walk(.8,8,0,0,(-6.5/max(math.cos(rd(h)),.5),0)),WAVE,sway=SW).run(int(13/.114/math.cos(rd(h))),F2)) for a in range(0,360,90) for h in (45,) for s in (1,-1)])
    print('\n-- released manoeuvres (rules in report)')
    show('1 level, diagonal pairs, stride 1.1',[((d,),Sim(Terr(),walk(STRL,4,rd(d)),PAIR).run(4)) for d in (0,180)])
    show('2 10 deg any direction, pairs, stride 1.1',P(walk(STRL,4),PAIR,10,n=4)+P(walk(STRL,4,math.pi),PAIR[::-1],10,n=4))
    def slopes(tg,sw,sd,ss,full=True):      # number 8, every manoeuvre from and to a square stance, is in gait_starts.py
        show(tg+'3 25 deg ahead, stride 1.0',P(walk(STR,8),WAVE,sway=sw)); show(tg+'4 25 deg astern, stride 1.0',P(walk(STR,8,math.pi),AFT,sway=sw))
        show(tg+'5 25 deg sideways, stride 0.5',P(walk(.5,8,rd(90)),CRAB_L,sway=sd)); show(tg+'6 25 deg turn on the spot, 6 deg/cycle',P(walk(0,8,turn=rd(6)),TURN_L,sway=sd)+P(walk(0,8,turn=-rd(6)),TURN_R,sway=sd))
        show(tg+'7 25 deg curve, 3 deg/cycle, stride 0.6',P(walk(.6,8,turn=-rd(3)),WAVE,sway=sd)+P(walk(.6,8,turn=rd(3)),WAVE[4:]+WAVE[:4],sway=sd))
        show(tg+'9 level to 25 deg (toe), nose uphill, within 15 deg',[((h,),trans('toe',h,1,up=.1,sway=sw)) for h in (0,15)])
        show(tg+'10 25 deg to level (crest), within 15 deg',[((h,d),trans('crest',h,d,up=.1,sway=sw)) for h in (0,15) for d in (1,-1)])
        show(tg+'11 along a toe or crest, stride 0.8',[((k,y0,d),Sim(Terr((g25,0),kind=k),walk(.8,8,0,d*math.pi/2,(y0,0)),WAVE,sway=sw,up=.1).run(8,F2)) for k in ('toe','crest') for y0 in (-3,-1.5,0,1.5,3) for d in (1,-1)])
        show(tg+'13 0.5 m step on 25 deg, stop-and-step',[((a+q,h,s,o),cross(a+q,h,s,up=.1,off=o,sway=ss,shift=SH)) for a in (0,90,180,270) for q,h,o in (((0,0,0),(3,0,0),(-3,0,0),(0,2,0),(0,-2,0),(0,0,.1),(0,0,-.1)) if full else ((0,0,0),)) for s in (1,-1)])
        show(tg+'14 along a 0.5 m step under the body, 25 deg',[((a,y0,s),Sim(Terr(slope(a),s*STEP,(0,1),y0),walk(.8,8),WAVE,up=.1,sway=sw,shift=SH).run(8,F2)) for a in range(0,360,30) for y0 in (0,1.5) for s in (1,-1)])
    slopes('',SHL[0],SHW[0],SW)
    show('12 0.5 m step, level, stop-and-step',[((h,s),cross(None,h,s,up=.1)) for h in (-5,0,5) for s in (1,-1)])
    print('\n-- the same slope manoeuvres at the trip: 21 deg lean and the shift at its own trip'); LEV0=LEV; LEV=rd(25-TRIP); slopes('T ',SHL[1],SHW[1],SHL[1],False); LEV=LEV0
    print('\n-- recovery on seven legs (stance margin only; a second lost leg is outside R09 and would tip it)')
    R7=lambda dg,sw_,st_,**k: [((x,a),Sim(Terr(slope(a,dg)),walk(st_,7),[p for p in WAVE if p!=[x]],sway=sw_,dead=x,**k).run(7,F2)) for x in IDS for a in range(0,360,30 if dg<11 else 45)]
    show('15 seven legs, 25 deg, equal sharing',R7(25,.3,.5),second=False)
    for dg,sw_,st_ in ((25,.3,.5),(15,.3,.5),(10,.2,.5)): show(f'15 seven legs, {dg} deg, loads steered, stride {st_}',R7(dg,sw_,st_,steered='max'),second=False)
    print(f'\n-- loads steered so that no foot is below {FLOOR:.0f} kN (lift permission of SF01)')
    for nm,ph,path,dg,sw_ in (('level pairs',PAIR,walk(STRL,4),0,0),('10 deg pairs',PAIR,walk(STRL,4),10,0),('25 deg ahead',WAVE,walk(STR,8),25,SHL[0]),('25 deg astern',AFT,walk(STR,8,math.pi),25,SHL[0]),('25 deg sideways',CRAB_L,walk(.5,8,rd(90)),25,SHW[0]),('25 deg turn',TURN_L,walk(0,8,turn=rd(6)),25,SHW[0])): show('L '+nm,P(path,ph,dg,range(0,360,45),n=len(ph),sway=sw_,steered='floor'))
    show('L 0.5 m step on 25 deg',[((a,s),cross(a,0,s,up=.1,sway=SW,shift=SH,steered='floor')) for a in (0,180) for s in (1,-1)])
    show('L along a 0.5 m step, 25 deg',[((a,s),Sim(Terr(slope(a),s*STEP,(0,1),0),walk(.8,8),WAVE,up=.1,sway=SHL[0],shift=SH,steered='floor').run(8,F2)) for a in range(0,360,45) for s in (1,-1)])
    print('\n-- sensitivity, case 3 unless named'); B3=lambda path=walk(STR,8),deg=25,**k:P(path,WAVE,deg,range(0,360,15),**{'sway':SHL[0],'press':False,**k})
    for x in (3,0): LEV=rd(x); show(f'S levelling only {x} deg',B3(press=True),geo=False)
    LEV=rd(25-TRIP)
    for x in (0.,): show(f'S lean at trip, uphill shift {x:.2f}, astern',P(walk(STR,8,math.pi),AFT,sway=x),geo=False)
    LEV=rd(0)
    show('S levelling 0 and no sway',B3(sway=0.),geo=False); LEV=LEV0; show('S no sway',B3(sway=0.),geo=False)
    show('S slope 30 deg (+20 %)',B3(deg=30),geo=False); show('S centre of mass 0.41 m higher (+20 %)',B3(cgz=.2*CG[2]),geo=False)
    CG0=CG.copy(); CG=CG0+np.array([.24,0,.06]); show('S all ballast off, centre of mass 0.24 m forward, body shift not corrected',B3(),geo=False); CG=CG0
    ERR=.10; show('S centre-of-mass error 0.10 m',B3(),geo=False); ERR=.05; ACC=.06; show('S inertial load +20 %',B3(),geo=False); ACC=.05
    RES['_']={'uphill_shift_used_and_trip_m':SHL,'body_shift_m':round(SH,2),'params':f.P['meta']['revision'],'mass_kg':MASS,'cog':[round(float(x),3) for x in CG],'limits':LIM,'com_error_m':ERR}; json.dump(RES,open(HERE/'gait_check_results.json','w'),indent=1); print('time',round(time.time()-t0,1),'s')
