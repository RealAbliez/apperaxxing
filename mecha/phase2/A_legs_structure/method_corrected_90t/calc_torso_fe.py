"""Torso as a shell model in CalculiX: M2 stall, the accidental 200 kN tool force, and the cab's over-strength roll-over loads through the catcher (no slew ring). Lead's items 1, 2 and 5.
Run: python calc_torso_fe.py [mesh mm] [solve]. 'solve' runs CalculiX (about 10 min, two threads); without it the stored unit results in the scratch folder are combined (seconds)."""
import sys,time; argv=sys.argv[1:]; sys.argv=sys.argv[:1]; from legforce import *; from design import *; import fe,os; from fe import vm
SZ=float(argv[0]) if argv and argv[0]!='solve' else 60.; MM=1e3; T=TO; AX=1000.; zb=ZB*MM+T['tb']*500; ZT_=ZB*MM+T['tb']*MM+HM*MM; R={}
AD=json.load(open(H.parent/'C_mining_tool/arm_data.json')); RO=json.load(open(H.parent/'D_cockpit_safety/rops_fe.json'))['t10']; FL=RO['hit'][1]; HS=json.load(open(H.parent/'H_arm_structure/statics.json')); FLX=809*FL/1208.8; PULL,SHEAR=FL*1.2*1.65/2.4,FL*1.2/4      # package D, mounts: 1.2 over-strength, 1.65 m lever, 1.20 m between corners
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:100s} {v:8.{2 if u=='-' else 1}f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
def plates():
    P=[]; add=lambda n,t,pts,**k: P.append(dict(name=n,t=t*MM,pts=[(1e3*a,1e3*b,1e3*c) for a,b,c in pts],**k)); X=lambda x,y0,y1,z0,z1: [(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; Y=lambda y,x0,x1,z0,z1: [(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; Z=lambda z,x0,x1,y0,y1: [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; z0=zb/MM; zt=ZT_/MM-.0125
    c8=[(1+1.30*math.cos(a),1.30*math.sin(a)) for a in np.arange(24)*PI/12]; P.append(dict(name='base plate',t=T['tb']*MM,pts=[(1e3*x,1e3*max(-1.12,min(1.12,y)),zb) for x,y in c8],holes=[(AX,0,zb,1022.5,(0,0,1))])); 
    y9=T['yo9']; P.insert(0,dict(name='base plate, front part',t=T['tb2']*MM,pts=[(1e3*x,1e3*y,zb) for x,y in [(1.66,-y9),(1.919+(.919-y9)*.769,-y9)]+[(1+1.3*math.cos(a),1.3*math.sin(a)) for a in np.radians((-30,-15,0,15,30))]+[(1.919+(.919-y9)*.769,y9),(1.66,y9)]],holes=[(AX,0,zb,1022.5,(0,0,1))])); P.append(dict(name='base plate, ring seat',t=T['ts0']*MM,ring=(AX,0,zb,1022.5,952.5))); P.append(dict(name='base plate, middle',t=T['tbm']*MM,ring=(AX,0,zb,952.5,796.))); P.append(dict(name='base plate, hook zone',t=T['td']*MM,ring=(AX,0,zb,796.,T['tdi'][0]*MM))); P.append(dict(name='base plate, inner',t=T['tdi'][1]*MM,ring=(AX,0,zb,T['tdi'][0]*MM,250.)))
    ns_,wd=CAT['seg'] or (1,360.); pw=360/ns_; gaps=[] if not CAT['seg'] else [([(AX+q*math.cos(math.radians(a)),q*math.sin(math.radians(a)),2100.) for q,a in ((500,b),(1000,b),(1000,(b+c)/2),(1000,c),(500,c),(500,(b+c)/2))],zb-2100.+5.) for b,c in ((k*pw+wd/2,(k+1)*pw-wd/2) for k in range(ns_))]      # hook in segments, the first one in the middle of the front
    rh=(CAT['rb']+CAT['rw'])/2*MM; P.append(dict(name='hook ring',t=(CAT['rw']-CAT['rb'])*MM,cyl=(AX,0,(CAT['zb']+.025)*MM,zb,rh))); P.append(dict(name='hook foot',t=50.,ring=(AX,0,(CAT['zb']+.025)*MM,CAT['rf']*MM,rh),prisms=gaps)); P.append(dict(name='crank tube',t=T['tct']*MM,cyl=(AX,0,(SCZ-.045)*MM,zb,250.)))
    (b0,b1),(b2,b3)=[(a+CBW_/2,b-CBW_/2) for a,b in T['bx']]; zf_=CBZ-CBT/2; z1_,z2_=CBZ-CBD[0]+CBT/2,CBZ-CBD[1]+CBT/2; yb,ci,co,yi,yo=T['yb'],T['chi'],T['cho'],T['lift'][3],T['lift'][4]; lx,lz,ly=T['lift'][:3]; w0,w1=T['cx'][2],lx+T['wx']; zl=T['zl']; px,pz=T['pin']; xr=T['rx']; xb,xk,xf=T['cx']
    for s in (1,-1):
        zo=[(px+T['rc']*math.cos(a),pz+T['rc']*math.sin(a)) for a in np.linspace(-.35,PI-.30,13)]; add('shoulder cheek, eye block',T['tz'],[(1.50,s*co,2.62),(1.93,s*co,T['zq']),(xf,s*co,T['zq']),(xf,s*co,zl),*[(2.305-.17*math.cos(a),s*co,2.73-.17*math.sin(a)) for a in np.linspace(1.31,0,8)]]+[(max(a,xk),s*co,c) for a,c in zo]+[(xk,s*co,zf_),(1.50,s*co,zf_)],holes=[(1e3*px,s*1e3*co,1e3*pz,80.,(0,1,0))])      # thicker toward the boom boss, 0.368 to 0.448 m
        rf=T['rfi']; add('shoulder cheek, fillet',T['tfi'],[(xk,s*co,zf_)]+[(xk-rf+rf*math.cos(a),s*co,zf_+rf-rf*math.sin(a)) for a in np.linspace(0,PI/2,9)])      # on the inner half of the eye block only, |y| 0.385 to 0.430, so that it stays 20 mm clear of the cab
        add('lift lug flange',T['tst'],[(2.00,s*yo,zl),(lx+.09,s*yo,zl),(lx+.04,s*(yo+T['wfl']),zl),(2.06,s*(yo+T['wfl']),zl)])      # top flange on the outer lug plate; the inner one has the tube top
        add('lift lug flange, lower',T['tf'],[(1.90,s*yo,z0),(lx+.12,s*yo,z0),(lx+.07,s*(yo+T['wfl']),z0),(2.34,s*(yo+T['wfl']),z0),(2.16,s*.69,z0),(1.964,s*.86,z0),(1.90,s*.86,z0)])      # carries the edge force past the pocket
        P.append(dict(name='shoulder cheek, inner eye',t=T['ti'][1]*MM,ringy=(1e3*px,s*1e3*ci,1e3*pz,T['ti'][0]*MM,80.)))
        for yy in (yi,yo): P.append(dict(name='lift lug plate, eye',t=T['lr'][1]*MM,ringy=(1e3*lx,s*1e3*yy,1e3*lz,T['lr'][0]*MM,50.)))
        add('lift base strap',T['tst'],Z(zl,xr,w0,*sorted((s*ci,s*yo)))); add('main plate',T['tmf'],Y(s*yb,1.25,T['mx'],2.80,zt)); add('main plate',.028,Y(s*yb,.30,1.00,2.75,2.95)); add('main plate',T['tmf'],Y(s*yb,T['x0'],.64,z0,z0+.15)); add('main plate',T['tm'],[(T['x0'],s*yb,z0),(b3,s*yb,z0),(b3,s*yb,zf_),(T['mx'],s*yb,zf_),(T['mx'],s*yb,zt),(T['x0'],s*yb,zt)]); add('top cap',T['cap'][1],Z(zt,T['x0'],T['mx'],s*yb-.1,s*yb+.1))
        for yy in (ci,co):
            q=[(px+T['rc']*math.cos(a),pz+T['rc']*math.sin(a)) for a in np.linspace(-.35,PI-.30,13)]; add('shoulder cheek',T['tci'] if yy==ci else T['tc'],[(xb,s*yy,z0),(xf,s*yy,z0),(xf,s*yy,zl),*[(2.305-.17*math.cos(a),s*yy,2.73-.17*math.sin(a)) for a in np.linspace(1.31,0,8)]]+([(max(a,xk),s*yy,c) for a,c in q]+[(xk,s*yy,zf_),(xb,s*yy,zf_)] if yy==co else [(a,s*yy,c) for a,c in q if a>1.74]+[(xb,s*yy,zt)]),holes=[(1e3*px,s*1e3*yy,1e3*pz,80.,(0,1,0))])      # the inner cheek runs straight across
            add('lift lug plate',T['tl'],Y(s*(yi if yy==ci else yo),b3,w1,z0,zl),holes=[(1e3*lx,s*1e3*(yi if yy==ci else yo),1e3*lz,50.,(0,1,0))])
        add('shoulder shelf',T['ts'],Z(T['shelf'],b3,xr,*sorted((s*ci,s*co)))); add('cheek rear rib',T['trr'],X(xb,*sorted((s*ci,s*co)),z0,zf_))
        for x,tx in zip(T['xc'],T['tx']):
            if s>0 and x!=1.0: add('cross plate',tx,[(x,yb,z0),(x,1.08,z0),(x,1.29,z2_-.10),(x,1.43,z2_-.015),(x,1.43,z2_),(x,.92,z2_),(x,.60,z1_),(x,yb,z1_)])
            else: add('cross plate',tx,[(x,s*yb,z0),(x,s*1.02,z0),(x,s*1.02,z0+.20),(x,s*.60,z0+T['hx']),(x,s*yb,z0+T['hx'])])
    for x,z,tx in ((T['xc'][0],z1_,T['tx'][0]),(b2,z1_,T['tx'][2])): add('cross plate',tx,X(x,-yb,yb,z0,z))      # none between the main plates at x 1.0: the hose loop comes up there
    fw,ft=T['fc'][0]/2,T['fc'][1]; zc_=z0+T['hx']
    for s in (1,-1): [add('cross plate flange',ft,[(1-fw,s*a[0],a[1]),(1+fw,s*a[0],a[1]),(1+fw,s*b[0],b[1]),(1-fw,s*b[0],b[1])]) for a,b in (((yb,zc_),(.60,zc_)),((.60,zc_),(1.02,z0+.20)))]      # carries the top edge force of the cross plates at x 1.0 into the hose plate
    P.append(dict(name='hose plate',t=T['hp'][0]*MM,pts=[(1e3*q,1e3*r_,1e3*(z0+T['hx'])) for q,r_ in ((.64,-yb),(b2,-yb),(b2,yb),(.64,yb))],holes=[(1e3,0.,1e3*(z0+T['hx']),T['hp'][1]*MM,(0,0,1))]))      # ties the two main plates at the top of the cross plates; the hose loop comes up through its hole
    add('shoulder rib',T['tr'],[(b3,-yo,z0),(b3,yo,z0),(b3,yo,zl),(b3,yb,zl),(b3,yb,z1_),(b3,-yb,z1_),(b3,-yb,zl),(b3,-yo,zl)] if z1_>zl else [(b3,-yo,z0),(b3,yo,z0),(b3,yo,z1_),(b3,-yo,z1_)])
    add('shoulder rib',T['tr'],[(xr,-yo,z0),(xr,yo,z0),(xr,yo,zl),(xr,co,zl),(xr,co,T['shelf']),(xr,-co,T['shelf']),(xr,-co,zl),(xr,-yo,zl)])
    prof=[(-co,z1_),(.60,z1_),(.92,z2_),(1.85,z2_)]; pd=.14; fy_=[(-co,CBY[0]-pd,CBT),(CBY[0]-pd,CBY[0]+pd,T['pad']),(CBY[0]+pd,CBY[1]-pd,T['CBTo']),(CBY[1]-pd,1.85,T['pad'])]
    for x0,x1 in ((b0,b1),(b2,b3)):
        for x in (x0,x1): add('cab beam web',CBW_,[(x,co,z1_)]+[(x,y,z) for y,z in prof[1:]]+[(x,1.85,zf_),(x,co,zf_)]); add('cab beam web, root',T['twc'],X(x,-co,co,z1_,zf_))
        for y0,y1,t in fy_: add('cab beam pad' if t==T['pad'] else 'cab beam flange',t,Z(zf_,x0,x1,y0,y1))
        [add('cab beam flange',CBT+.003 if a[0]<.5 or a[0]>.55 and a[0]<.65 else T['CBTo'],[(x0,a[0],a[1]),(x1,a[0],a[1]),(x1,b[0],b[1]),(x0,b[0],b[1])]) for a,b in zip(prof,prof[1:])]
        for y in CBY: zz=z1_ if y<.6 else z2_; add('cab beam diaphragm',T['td2'],[(x0,y,zz),(x1,y,zz),(x1,y,zf_),(x0,y,zf_)])
    add('cab beam edge',T['te'],Y(1.80,b1,b2,z2_,zf_))
    tw=T['tw']; [add('lift base tube, side',T['twz'],X(w0,*sorted((s*yi,s*yo)),z0,zl)) for s in (1,-1)]; add('lift base tube',tw,X(w0,-yo,yo,z0,zl)); add('lift base tube',tw,X(w1,-yi,yi,z0,zl)); add('lift base tube',tw,Z(zl,w0,w1,-yi,yi)); v=[(1+1.30*math.cos(a),1.30*math.sin(a)) for a in (0,PI/12,PI/6)]; xe=v[1][0]+(yo-v[1][1])/(v[2][1]-v[1][1])*(v[2][0]-v[1][0]); add('base plate, front',T['tf'],[(xe,yo,z0),(v[1][0],v[1][1],z0),(v[0][0],0,z0),(v[1][0],-v[1][1],z0),(xe,-yo,z0),(w1,-yo,z0),(w1,yo,z0)],cuts=[[(1e3*a,q*1e3*b,1e3*z0) for a,b in ((lx-.135,yi+.034),(lx-.112,yi),(w1-.045,yi),(w1-.045,yo),(lx-.112,yo),(lx-.135,yo-.034))] for q in (1,-1)])      # pockets for the cylinder eyes
    add('lock lug rib',T['lrib'][1],X(-.17,-yb,yb,z0,z0+T['lrib'][0]))      # over the rear lock and stop lug: takes its tilting to the two main plates
    add('shoulder shelf',T['ts'],Z(T['shelf'],xr-.16,xr,-ci,ci))      # flange on the rib between the inner cheeks: keeps it from bending out of its plane
    x0,x1,za,zc,ye=T['rake']; x0,x1=b3,x1-.010; tk=T['trk']; zs=zl
    for x in (x0,x1): add('rake post box',tk,[(x,ye,za),(x,-yo,za),(x,-yo,zs),(x,-co,zs),(x,-co,zc),(x,ye,zc)])
    add('rake post box',tk,Z(za,x0,x1,ye,-ci)); add('rake post box, top',T['trt'],Z(zc,x0,x1,ye,-co)); add('shoulder shelf',T['ts'],Z(2.595,xr,x1,-co,-ci)); add('rake post box',tk,Z(zs,x0,x1,-yo,-co)); add('rake post box',tk,Y(-co,xr,x1,zs,zc)); [add('rake post box',tk,X(0,0,0,0,0) if False else [(x0,y,za),(x1,y,za),(x1,y,zc),(x0,y,zc)]) for y in (ye,-.95)]
    return P
def arches(P,w=90.,h=90.,ph0=None):
    """the 52 M27 studs of the slew ring stand up through the torso base plate on radius 0.9925 m. Where a plate stands over one, an arch 90 x 90 mm is cut at its foot so that the nut can be reached from the side. The ring's hole pattern is turned to the angle that needs the fewest arches. Returns the plates with arches and the count"""
    seg=[]
    for k,p in enumerate(P):
        if 'pts' not in p or p['name'].startswith('base'): continue
        Q=np.array(p['pts'],float)
        if np.ptp(Q[:,2])<1 or Q[:,2].min()>2310: continue
        d=Q[:,:2]-Q[0,:2]; i=np.argmax(np.linalg.norm(d,axis=1)); u=d[i]/np.linalg.norm(d[i]); s_=d@u; seg.append((k,Q[0,:2]+u*s_.min(),u,np.ptp(s_),p['t']/2,Q[:,2].min()))
    best=None
    for ph in np.linspace(0,360/52,40,endpoint=False) if ph0 is None else (ph0,):
        a=np.radians(ph+np.arange(52)*360/52); B=np.c_[AX+992.5*np.cos(a),992.5*np.sin(a)]; bad=[]
        for k,o,u,L,t,z in seg:
            for b in B:
                x=(b-o)@u; q=np.clip(x,0,L)
                if np.linalg.norm(b-o-q*u)-t<28: bad.append((k,o,u,float(q),L,z,tuple(b)))
        n=len({q[-1] for q in bad})+4*sum(P[q[0]]['name'].startswith('lift lug') for q in bad)      # keep arches out of the lift lug plates, they carry most there
        if best is None or n<best[0]: best=(n,ph,bad)
    O=[dict(p) for p in P]
    for k,o,u,x,L,z,_ in best[2]: a,b=x-w/2,x+w/2; O[k]['cuts']=O[k].get('cuts',[])+[[(*(o+a*u),z-5),(*(o+b*u),z-5),(*(o+b*u),z+h*.6),(*(o+(b-w*.3)*u),z+h),(*(o+(a+w*.3)*u),z+h),(*(o+a*u),z+h*.6)]]
    return O,len({q[-1] for q in best[2]}),best[1]
def arm_state(name,th,F,p):
    """pin forces on the torso, kN: tool force F (on the tool) at p, boom angle th; arm weights from params; lift cylinders along their true line. Returns shoulder (left, right) xz, sideways y, lift each xz"""
    sh=np.array([T['pin'][0],0,T['pin'][1]]); W=[(i['kg']*9.81e-3,np.array(i['pos_mine'],float)) for i in MASSES0 if i['name'].startswith(('cutting tool','tool adapter','stick','boom'))]
    Q=np.array(F,float); Mo=np.cross(np.array(p,float)-sh,Q)
    for w,x in W: g=np.array([0,0,-w]); Q=Q+g; Mo=Mo+np.cross(x-sh,g)
    c,s=math.cos(th),math.sin(th); lug=np.array([T['pin'][0]+2.20*c+.38*s,0,T['pin'][1]+2.20*s-.38*c]); base=np.array([T['lift'][0],0,T['lift'][1]]); e=(lug-base)/np.linalg.norm(lug-base); arm=np.cross(lug-sh,e)[1]; fc=-Mo[1]/arm      # push + on the boom
    Rs=Q+fc*e; sp=.579; dx,dz=Mo[2]/sp,Mo[0]/sp      # yaw and roll couples across the two bosses
    return dict(L=np.array([Rs[0]/2-dx,Rs[2]/2+dz]),R=np.array([Rs[0]/2+dx,Rs[2]/2-dz]),y=Rs[1],lift=-fc*e[[0,2]]/2)
JN=json.load(open(H/'results_roll_joint.json')); JK=JN['sideways']['mass scale']; LCAP=1680.      # package D's roll with the outer frame at 90 t: accelerations of the torso at the moment of each largest joint force, and its mass scale (calc_roll_joint.py). LCAP: lift cylinder at the 541 bar package H finds in a locked cylinder, kN
JCASE={'roll on the outer frame, sideways':('uplift line + side',1),'roll on the outer frame, other side':('sideways',1),'roll on the outer frame, over the back':('overturning',1),'roll on the outer frame, pull away in a forward fall':('torso pulls away',1),'roll on the outer frame, pull away over the back':('torso pulls away, rolls',1)}
def jfield(d): a0=np.array(d['a0']); G=np.array(d['G']).reshape(3,3); return lambda p: a0+G@(np.asarray(p,float)-[1,0,2.29])
def arm_roll(d):
    """arm at rest against its own inertia in the roll: sum and moment about the shoulder, kN and kNm, then pins and lift cylinders as in arm_state; walking pose of package H"""
    a=jfield(d); sh=np.array([T['pin'][0],0,T['pin'][1]]); Q=np.zeros(3); Mo=np.zeros(3)
    for i in MASSES0:
        if i['name'].startswith(('cutting tool','tool adapter','stick','boom')): p=np.array(i.get('pos_walk',i['pos']),float); f=-JK*i['kg']*a(p)/1e3; Q+=f; Mo+=np.cross(p-sh,f)
    th=json.load(open(H.parent/'H_arm_structure/poses.json'))['walking'][0]; c,s=math.cos(th),math.sin(th); lug=np.array([T['pin'][0]+2.20*c+.38*s,0,T['pin'][1]+2.20*s-.38*c]); base=np.array([T['lift'][0],0,T['lift'][1]]); e=(lug-base)/np.linalg.norm(lug-base); fc=float(np.clip(-Mo[1]/np.cross(lug-sh,e)[1],-2*LCAP,2*LCAP)); Rs=Q+fc*e; dx,dz=Mo[2]/.579,Mo[0]/.579
    return dict(L=(Rs[0]/2-dx,Rs[2]/2+dz),R=(Rs[0]/2+dx,Rs[2]/2-dz),y=Rs[1],lift=-fc*e[[0,2]]/2)
def arm_cases(F0):
    """worst arm loads over package C's cut points (arm in its own plane) and force directions every 45 deg; the ones that are extreme in any pin or lift force"""
    A=[]; 
    for cn,q in AD['cut_points'].items():
        p=np.array([1+q['r'],0,q['z']]); th=math.radians(q['joint_deg'][0])
        for el in range(-90,91,45):
            for az in (range(0,360,45) if abs(el)<90 else (0,)): u=np.array([math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))]); A.append((cn,el,az,arm_state(cn,th,F0*u,p)))
    t2,t8=HS['M2']['S'][0],HS['ACC']['S'][0]      # package C also covers poses between the cut points: every set is raised so that its largest pin force equals C's (1 481 kN at M2, 1 820 at 180 kN)
    cs=t2+(F0-141.4)/58.6*(t8-t2); k=max(1.,cs/max(max(np.hypot(*a[3]['L']),np.hypot(*a[3]['R'])) for a in A)); print(f'   load sets raised by {k:.3f} to meet package C: {cs:.0f} kN a side')
    for a in A: a[3].update({q:a[3][q]*k for q in ('L','R','y','lift')})
    return A
FINE=os.environ.get('FINE')=='1'; NAME=f'{SZ:.0f}'+('f' if FINE else ''); HOT=[((x-60,x+60,y-60,y+60,z-60,z+60),28.,90.) for x,y,z in (*[(a,q*b,c) for a,b,c in ((2172,426,2596),(2163,194,2586),(614,300,2854),(2284,530,2543),(1651,532,2409),(1658,420,2935),(2136,452,2560),(1222,222,2854),(241,1008,2304)) for q in (1,-1)],(1950,139,2740),(1950,-139,2740),(1630,300,2975),(1630,-300,2975),(1151,98,2852),(1594,134,2941),(1594,-134,2941),(1658,167,2916),(1658,-167,2916),(1637,536,2302),(1637,-536,2302),(328,300,2327),(328,-300,2327),(1722,194,3072),(1722,-194,3072))]      # FINE=1: second mesh, under 30 mm at the governing corners (D-53)
EYES=[((T['lift'][0]*MM-100,T['lift'][0]*MM+190,s_*440-100,s_*440+100,T['lift'][1]*MM-125,T['lift'][1]*MM+100),min(SZ,25.)) for s_ in (1,-1)]+[((T['pin'][0]*MM-140,T['pin'][0]*MM+140,s_*310-125,s_*310+125,T['pin'][1]*MM-140,T['pin'][1]*MM+140),min(SZ,35.)) for s_ in (1,-1)] +[((T['cx'][1]*MM-60,T['cx'][1]*MM+60,s_*426-10,s_*426+10,2870,3000),8. if FINE else 14.) for s_ in (1,-1)]      # finer round the pin holes and the corner relief
ONE=()      # plates cut from one piece: none yet on the drawings or in the parts list
CLOSED=('lift base tube','rake post box')      # boxes that cannot be welded from inside
def toe_fatigue(L,z,S,pn,combo,out):
    """D-70, D-71: hotspot.py with package H's force histories at 5 % damping (calc_arm_history.py); the torso turns with the arm, so the slew angle makes no difference"""
    import hotspot; q=np.load(fe.SCR/'arm_history.npz'); keys=('shoulder L x','shoulder L z','shoulder R x','shoulder R z','y','lift x','lift z')
    C7=np.array([combo({'shoulder L y':.005,'shoulder R y':.005} if k=='y' else {f'lift {a} {k[-1]}':.005 for a in 'LR'} if k.startswith('lift') else {k:.01})[0] for k in keys]); U=np.tensordot(C7,L.units(S).astype(np.float64),1).astype(np.float32); o=hotspot.cutting(L,[(1.,U)],q['h'],q['unit'],float(q['TT']),ntop=300,per=4); seen={}
    for r_ in sorted(o,key=lambda r_:-o[r_][0]): seen.setdefault((pn[L.k[r_]],L.kind[r_]),r_)
    rs=sorted(seen.values(),key=lambda r_:-o[r_][0]); print('\n== fatigue at the weld toes, 3 000 h cutting with trips, 5 % damping'); say(f'fatigue, 3 000 h cutting with trips, damage, worst in {pn[L.k[rs[0]]]}',o[rs[0]][0],1.,'-'); out['table']=[]
    for r_ in rs:
        d,m_,g,_=o[r_]; e=dict(plate=str(pn[L.k[r_]]),t=float(L.tk[L.k[r_]]),place=np.round(L.x[r_]).astype(int).tolist(),reading=L.where(r_),cat=float(L.cat[r_]),damage=d,damage_mean_line=m_,life_h=3000/max(d,1e-3),range=g); out['table'].append(e)
        if len(out['table'])<=44: print(f"     {e['plate']:26s} t {e['t']:.0f} {str(e['place']):20s} {e['reading']:44s} class {e['cat']:.0f}: life {e['life_h']:.0f} h (mean of the force lines {3000/max(m_,1e-3):.0f}), range {g:.0f} MPa, stress must come down to {min(1,max(d,1e-9)**-.2):.2f}")
def once(L,INS,lab,F,pn,cen,solid):
    """(mid / yield)^2 + bending / (1.5 x yield) at most 1, and the welds (INTERFACES P2-3.14)"""
    fy=np.where(np.char.startswith(pn.astype(str),'cab beam'),860.,650.)[:,None]; ok=~np.isin(pn,solid); u=((vm(F[:,:,1])/fy)**2+vm((F[:,:,2]-F[:,:,0])/2)/fy/1.5)*INS*ok[:,None]; e=u.max(1); i=int(e.argmax()); say(f'{lab}: section use, worst in {pn[i]} t {L.tk[i]:.0f}',e[i],1.,'-'); g={n:float(e[pn==n].max()) for n in np.unique(pn)}; print(f'      at {np.round(cen[i]).astype(int).tolist()}, mid {(vm(F[:,:,1])*INS)[i].max():.0f}; next:',' | '.join(f'{n} {v:.2f}' for n,v in sorted(g.items(),key=lambda q:-q[1])[1:7]))
    full,need=L.welds(F); k4,o4=L.G4[:,0].astype(int),L.G4[:,1].astype(int); full=full*ok[k4]*ok[o4]; need=need*ok[k4]*ok[o4]; w=int(full.argmax()); say(f'{lab}: full penetration weld, {pn[k4[w]]} to {pn[o4[w]]}',full[w],1.,'-'); seen={}
    for q in np.argsort(-need*L.tk[k4])[:600]: seen.setdefault((pn[k4[q]],pn[o4[q]]),(float(need[q]),float(L.tk[k4[q]]),np.round(L.G4[q,4:]).astype(int).tolist()))
    print('      two fillets would need, throat each:',' | '.join(f'{a} to {b} {n*t/2:.0f} mm on {t:.0f}{" (full penetration needed)" if n>.7 else ""}' for (a,b),(n,t,x) in list(seen.items())[:8])); R.setdefault('welds, once: share of the plate thickness that two fillet throats must add up to',{})[lab]=[[a,b,*v] for (a,b),v in list(seen.items())[:12]]
def sum_(m,L):
    V=np.zeros((len(m.X),3)); [np.add.at(V,a,b) for a,b in L]; return V
ADD=os.environ.get('ADD')      # ADD=1: keep the stored mesh and stresses, renew only the steps of the roll with the outer frame
def stored(P):
    import read_toe; q=np.load(fe.SCR/f'torso{NAME}.npz'); X,E,pl,_=read_toe.mesh(fe.SCR/f'torso{NAME}_step.inp'); assert len(P)==len(q['t']) and abs(np.array([p['t'] for p in P])-q['t']).max()<1e-6,'the plate list has changed'; return fe.Model(P,SZ,mesh=(X,E,pl))
def solve():
    t0=time.time(); P_,na,ph_=arches(plates(),ph0=T['ph']); print(f'slew ring studs under a plate: {na} of 52 at the chosen hole angle {ph_:.2f} deg; arches 90 x 90 mm cut there'); m=stored(P_) if ADD else fe.Model(P_,SZ,refine=EYES+(HOT if FINE else [])); print(f'{len(m.E)} elements, {len(m.used)} nodes, shell mass {m.mass:.0f} kg',round(time.time()-t0),'s',flush=True); e=np.eye(3)*1e5; own=6800*9.81
    def exact(ns,f,p0,F,M): q=m.X[ns]-np.array(p0,float); dF=np.array(F,float)-f.sum(0); dM=np.array(M,float)-np.cross(q,f).sum(0); return ns,f+m.spread(ns,p0,dF,dM)[1]
    rb=m.on('base plate, ring seat'); ph=np.arctan2(m.X[rb,1],m.X[rb,0]-AX)
    def ring(F,M): w=np.ones(len(rb))/len(rb); f=np.stack([F[0]*w-M[2]*w/990*np.sin(ph),F[1]*w+M[2]*w/990*np.cos(ph),F[2]*w+(M[0]*np.sin(ph)-M[1]*np.cos(ph))*2*w/990],1); return [exact(rb,f,(AX,0,2135.),F,M)]
    for k in range(6): F=[0]*3; M=[0]*3; (F if k<3 else M)[k%3]=1e5 if k<3 else 1e8; m.step(f'ring {k}',ring(F,M))
    px,pz=T['pin'][0]*MM,T['pin'][1]*MM
    for s,n in ((1,'L'),(-1,'R')):
        hole=lambda g,y,x0,z0,r: m.on(g,(0,3000,s*y*MM-3,s*y*MM+3,2000,3200),fn=lambda x: abs(np.hypot(x[:,0]-x0,x[:,2]-z0)-r)<3)
        def pin(g,ya,yb_,y,x0,z0,r,f):      # each eye takes its lever share, square to the pin: no bending of the plate from the way the load is put in
            a=(yb_-y)/(yb_-ya); return [m.spread(h_:=hole(g,q,x0,z0,r),(x0,s*q*MM,z0),f*w,w=m.edge_weights(h_)) for q,w in ((ya,a),(yb_,1-a))]
        for d,k in (('x',0),('z',2),('y',1)): m.step(f'shoulder {n} {d}',pin('shoulder cheek.*',T['chi'],T['cho'],.2895 if k!=1 else (T['chi']+T['cho'])/2,px,pz,80,e[k]))
        lx,lz,ly=T['lift'][:3]
        for d,k in (('x',0),('z',2)): m.step(f'lift {n} {d}',pin('lift lug plate.*',T['lift'][3],T['lift'][4],ly,lx*MM,lz*MM,50,e[k]))
    rk=m.on('rake post box',(1800,2400,-1360,-950,2300,2900)); [m.step(f'rake M{"xyz"[k]}',[m.spread(rk,(2100,-1150,2600),(0,0,0),e[k]*1e3)]) for k in range(3)]; m.step('rake z',[m.spread(rk,(2100,-1150,2600),e[2])])
    grav=(m.used,(m.nm[m.used]*own/m.mass)[:,None]*np.array([0,0,-1.])); m.step('own weight',[grav]); crk=m.on('crank tube',(0,2000,-300,300,SCZ*MM-50,SCZ*MM+60)); m.step('crank torque',[m.spread(crk,(AX,0,SCZ*MM),(0,0,0),(0,0,1e8))])
    # roll-over: complete balanced load sets, cab corners at package D's over-strength loads, catcher contact solved for the matching force and moment, slew ring absent
    import calc_catcher as cc; cor=lambda x,y: m.on(['cab beam pad'],(x*MM-160,x*MM+160,y*MM-150,y*MM+150,CBZ*MM-40,CBZ*MM+5)); arm=sum(i['kg'] for i in MASSES0 if i.get('slews'))-4757-2400
    foot=m.on('hook foot',fn=lambda x: np.hypot(x[:,0]-AX,x[:,1])>740); flg=m.on(['base plate, hook zone','base plate, middle'],fn=lambda x: abs(np.hypot(x[:,0]-AX,x[:,1])-790)<15); wal=m.on('hook ring',(-1e4,1e4,-1e4,1e4,2150,2270))
    cy=np.mean(CBY); cx=np.mean(CBX)
    for n,d in (('roll-over to +y (left)',(0,1)),('roll-over to -y (right)',(0,-1)),('roll-over to +x',(1,0)),('roll-over to -x',(-1,0)),('vertical 1 500 kN',(0,0))):
        L=[grav]
        for x in CBX:
            for y in CBY:
                f=np.array([*(np.array(d)*SHEAR*1e3),0.]); 
                if d[1]: f[2]=-d[1]*np.sign(y-cy)*PULL*1e3
                elif d[0]: f[2]=-d[0]*np.sign(x-cx)*PULL*1e3*1.2/(CBX[1]-CBX[0])
                else: f[2]=-1500e3/4
                f[2]-=2507*9.81/4; L.append(m.spread(cor(x,y),(x*MM,y*MM,CBZ*MM),f))
        sh=m.on('shoulder cheek.*',(0,3000,-500,500,2900,3200)); L.append(m.spread(sh,(3500.,0.,4000.),(0,0,-arm*9.81))); V=np.zeros((len(m.X),3)); [np.add.at(V,a,b) for a,b in L]; zc=cc.zc_*MM; F=V.sum(0); M=np.cross(m.X-np.array([AX,0,zc]),V).sum(0); Mh=math.hypot(M[0],M[1]); az=math.atan2(-M[0],M[1]); p,_=cc.contact(F[2],math.hypot(F[0],F[1]),Mh/1e3)
        az_=math.degrees(az); th=np.degrees(cc.TH); nS=cc.NS
        def pat(ns,v,radial): x=m.X[ns]; phi=np.degrees(np.arctan2(x[:,1],x[:,0]-AX)); q=abs((phi-az_+180)%360-180); j=np.minimum((q/(180/nS)).astype(int),nS-1); cnt=np.maximum(np.bincount(j,minlength=nS),1); w=2*v[j]/cnt[j]; return np.stack([-w*np.cos(np.radians(phi)),-w*np.sin(np.radians(phi)),0*w],1) if radial else np.stack([0*w,0*w,w],1)
        up,dn,sd=p[:nS],p[nS:2*nS],p[2*nS:]; L+=[(foot,pat(foot,-up,False)),(flg,pat(flg,dn,False)),(wal,pat(wal,sd,True))]; V=np.zeros((len(m.X),3)); [np.add.at(V,a,b) for a,b in L]; r=np.r_[V.sum(0),np.cross(m.X-np.array([AX,0,zc]),V).sum(0)]; print(n,'cab',np.round(F/1e3),'kN; moment',np.round(M/1e6),'kNm; left over before top-up',np.round(r[:3]/1e3),np.round(r[3:]/1e6),flush=True); hk=m.on('hook ring'); L.append(m.spread(hk,(AX,0,zc),-r[:3],-r[3:])); m.step(n,L)
    lug=[m.on('base plate.*',fn=lambda x,q=q: np.hypot(x[:,0]-AX-q*1170,x[:,1])<130) for q in (1,-1)]
    for n,(k_,_s) in JCASE.items():
        d=JN[k_]; a=jfield(d); mt=JK*4757/m.mass; L=[(m.used,-(m.nm[m.used]*mt)[:,None]*np.array([a(x/MM) for x in m.X[m.used]]))]; pads=np.concatenate([cor(x,y) for x in CBX for y in CBY])
        L.append(m.spread(pads,(900,1150,3900),-JK*2400*a((.9,1.15,3.9)))); rp=np.array([3.85,-1.03,3.17]); L.append(m.spread(rk,rp*MM,-JK*2097*a(rp))); q=arm_roll(d); print(n,'shoulder L',np.round(q['L']),'R',np.round(q['R']),'sideways',round(q['y']),'lift each',np.round(q['lift']))
        for s,g in ((1,'L'),(-1,'R')):
            hole=lambda g_,y,x0,z0,r: m.on(g_,(0,3000,s*y*MM-3,s*y*MM+3,2000,3200),fn=lambda x: abs(np.hypot(x[:,0]-x0,x[:,2]-z0)-r)<3)
            def pn_(g_,ya,yb_,y,x0,z0,r,f): w_=(yb_-y)/(yb_-ya); return [m.spread(h_:=hole(g_,v,x0,z0,r),(x0,s*v*MM,z0),np.array(f)*w,w=m.edge_weights(h_)) for v,w in ((ya,w_),(yb_,1-w_))]
            L+=pn_('shoulder cheek.*',T['chi'],T['cho'],.2895,px,pz,80,(q[g][0]*1e3,0,q[g][1]*1e3)); L+=pn_('shoulder cheek.*',T['chi'],T['cho'],(T['chi']+T['cho'])/2,px,pz,80,(0,q['y']*5e2,0)); L+=pn_('lift lug plate.*',T['lift'][3],T['lift'][4],T['lift'][2],T['lift'][0]*MM,T['lift'][1]*MM,50,(q['lift'][0]*1e3,0,q['lift'][1]*1e3))
        zc=cc.zc_*MM; tot=lambda L: (lambda V: np.r_[V.sum(0),np.cross(m.X-np.array([AX,0,zc]),V).sum(0)])(sum_(m,L)); r=tot(L); F,M=r[:3],r[3:]; Mh=math.hypot(M[0],M[1]); az=math.atan2(-M[0],M[1]); az_=math.degrees(az); h=math.copysign(math.hypot(F[0],F[1]),F[0]*math.cos(az)+F[1]*math.sin(az)); p,_=cc.contact(F[2],h,Mh/1e3); up,dn,sd=p[:nS],p[nS:2*nS],p[2*nS:]
        L+=[(foot,pat(foot,-up,False)),(flg,pat(flg,dn,False))]; az_=math.degrees(math.atan2(F[1],F[0])); L.append((wal,pat(wal,sd if h>0 else sd[::-1],True))); Fy=-M[2]/2/1170; L+=[m.spread(ns_,(AX+q_*1170,0,2200.),(0,q_*Fy,0)) for ns_,q_ in zip(lug,(1,-1))]; r=tot(L); print('   on the torso',np.round(F/1e3),'kN,',np.round(M/1e6),'kNm at the lip; left over before top-up',np.round(r[:3]/1e3),np.round(r[3:]/1e6),flush=True); L.append(m.spread(m.on('hook ring'),(AX,0,zc),-r[:3],-r[3:])); m.step(n,L)
    if ADD:
        k=[i for i,n in enumerate(m.sname) if n.startswith('roll on')]; m.steps=[m.steps[i] for i in k]; m.sname=[m.sname[i] for i in k]; m.run('torso_add'); fn=fe.SCR/f'torso{NAME}.npz'; q=dict(np.load(fn)); keep=[i for i,n in enumerate(q['names']) if not str(n).startswith('roll on')]; r=np.array([m.resultant(i,(AX,0,2135.)) for i in range(len(k))])
        q['S'],q['U'],q['res']=[np.concatenate([q[a][keep],b]) for a,b in (('S',m.S),('U',m.U),('res',r))]; q['names']=np.array([str(q['names'][i]) for i in keep]+m.sname); np.savez_compressed(fn,**q); print('renewed',m.sname,round(time.time()-t0),'s'); return
    m.run(f'torso{NAME}'); big=[(n,float(abs(u).max())) for n,u in zip(m.sname,m.U) if abs(u).max()>300]
    if big: raise SystemExit(f'loose piece in the mesh, displacements in mm: {big}')
    np.savez_compressed(fe.SCR/f'torso{NAME}.npz',S=m.S,U=m.U,names=m.sname,cen=m.cen,pl=m.pl,A=m.A,pn=np.array(m.names),t=m.t,res=np.array([m.resultant(k,(AX,0,2135.)) for k in range(len(m.steps))]),X=m.X); print('solved',len(m.steps),'steps in',round(time.time()-t0),'s',flush=True)
def report():
    z=np.load(fe.SCR/f'torso{NAME}.npz'); S=z['S']; nm=[str(q) for q in z['names']]; ix={n:k for k,n in enumerate(nm)}; pn=z['pn'][z['pl']]; res=z['res']; cen=z['cen']; grp=sorted(set(map(str,pn))); fyb=lambda g: 860. if g.startswith('cab beam') else 650.
    def combo(c):      # c: {unit: factor}; the slew ring supplies the exact opposite of the sum
        v=np.zeros(len(nm)); 
        for k,f in c.items(): v[ix[k]]+=f
        r=v@res; 
        for k in range(6): v[ix[f'ring {k}']]-=r[k]/(1e5 if k<3 else 1e8)
        return v,r
    def peaks(v): s=np.tensordot(v,S,1); q=vm(s); mid=q[:,:,1].max(1); face=q[:,:,[0,2]].max((1,2)); return mid,face
    solid=('hook ring','hook foot')      # stubby parts, 45 mm out and 50 mm thick: no shell. Judged by the solid model, calc_catcher.py at 1.2
    global TOE; import read_toe; TOE=read_toe.Toe(fe.SCR/f'torso{NAME}_step.inp')
    import hotspot; LN=hotspot.Lines(TOE,z['pn'],cross=100.,butt=90.,closed=CLOSED,one_piece=ONE,skip=solid)
    INS=~TOE.inside()      # one-time loads are read from the surface of the crossing plate outward; the plate has no surface inside that thickness. The largest value with those points in is printed beside it
    def worst(cs,lab,lim,lf,work=False):
        raw={g:0. for g in grp}; best={g:(0,0,None,None) for g in grp}
        for n,v in cs:
            mid,face=peaks(v)
            if not work: [raw.__setitem__(g,max(raw[g],mid[pn==g].max())) for g in grp]; s_=vm(np.tensordot(v,S,1)); mid=(s_[:,:,1]*INS).max(1); face=(s_[:,:,[0,2]].max(2)*INS).max(1)
            for g in grp:
                e=np.nonzero(pn==g)[0]; i=e[np.argmax(face[e])]; m_=mid[e].max(); b=best[g]
                if face[i]>b[1]: best[g]=(max(m_,b[0]),face[i],n,cen[i])
                elif m_>b[0]: best[g]=(m_,*b[1:])
        lg=lambda q,g: None if g in solid else q(g); D={}
        if work: V=np.array([v for _,v in cs]); M=np.max([peaks(v)[0] for v in V],0); D=read_toe.table(TOE,S,V,M,{g:np.nonzero(pn==g)[0] for g in grp})
        for g in sorted(grp,key=lambda g:-best[g][1]):
            b=best[g]
            if work:      # working loads: judged under D-53, the older reading beside it
                r=D[g]; say(f'{lab}: {g}, mid-plate off the toe (D-53)',r[0],lg(lim,g)); print(f'      face there {r[3]:.0f}; largest anywhere, toes included: mid {b[0]:.0f}, face {b[1]:.0f} at {np.round(b[3]).astype(int).tolist()}; element size at the D-53 place {r[4]:.0f} mm, at {None if r[1] is None else np.round(r[1]).astype(int).tolist()} in {cs[r[2]][0]}'); R.setdefault('both ways',{}).setdefault(lab,{})[g]=[float(b[0]),float(b[1]),r[0],r[3],r[4]]
            else: say(f'{lab}: {g}, mid-plane',b[0],lg(lim,g)); say(f'{lab}: {g}, plate face, peak',b[1],lg(lf,g)); print(f'      at {np.round(b[3]).astype(int).tolist() if b[3] is not None else None} in {b[2]}; mid-plane with points inside the crossing plate {raw[g]:.0f}'); R.setdefault('one-time, points inside crossing plates included',{}).setdefault(lab,{})[g]=raw[g]
        return best
    w0={'own weight':1.}; cabw=2507*9.81e-3
    def armset(F0):
        A=arm_cases(F0); K_=np.array([[*a[3]['L'],*a[3]['R'],a[3]['y'],*a[3]['lift']] for a in A]); pick=set(); D=np.random.default_rng(0).normal(size=(400,7)); pick|=set((D/abs(K_).max(0)@K_.T).argmax(1).tolist()); pick|=set(abs(K_).argmax(0).tolist()); mag=lambda a: max(np.hypot(*a['L']),np.hypot(*a['R'])); print(f'\n== tool force {F0} kN, {len(A)} pose and direction cases, {len(pick)} extreme ones solved: shoulder pin up to {max(mag(a[3]) for a in A):.0f} kN a side, lift base {max(np.hypot(*a[3]["lift"]) for a in A):.0f} each, sideways {max(abs(a[3]["y"]) for a in A):.0f}')
        o=[]; rr=[]
        for i in sorted(pick):
            cn,el,az,a=A[i]
            for sr in (1,-1):
                c=dict(w0); c.update({'shoulder L x':a['L'][0]/100,'shoulder L z':a['L'][1]/100,'shoulder R x':a['R'][0]/100,'shoulder R z':a['R'][1]/100,'lift L x':a['lift'][0]/100,'lift L z':a['lift'][1]/100,'lift R x':a['lift'][0]/100,'lift R z':a['lift'][1]/100}); c['shoulder L y']=c['shoulder R y']=a['y']/200      # sideways: one cheek of each fork, shimmed to share
                c['rake z']=-2658*9.81e-5; v,r=combo(c); o.append((f'{cn}, elevation {el}, azimuth {az}',v)); rr.append(r)
                if sr==1: break
        rr=np.array(rr); print('   ring sees, per case extremes: axial',np.round([rr[:,2].min()/1e3,rr[:,2].max()/1e3]),'kN, radial',round(np.hypot(rr[:,0],rr[:,1]).max()/1e3),'kN, tilting',round(np.hypot(rr[:,3],rr[:,4]).max()/1e6),'kNm, slewing',round(abs(rr[:,5]).max()/1e6),'kNm'); return o,rr
    o,_=armset(LD['M2_LC2']['tool_force_resultant_incl_1.25']); worst(o,'M2',lambda g:180.,lambda g:180.,True)
    o,rr=armset(200.); worst(o,'200 kN once',lambda g:fyb(g)/1.21,lambda g:fyb(g)/1.21); R['200 kN ring loads']=[float(np.hypot(rr[:,3],rr[:,4]).max()/1e6),float(np.hypot(rr[:,0],rr[:,1]).max()/1e3),float(abs(rr[:,5]).max()/1e6),float(rr[:,2].min()/1e3),float(rr[:,2].max()/1e3)]
    o=[combo({**w0,f'rake M{q}':3.12*s,'rake z':-2658*9.81e-5})[0] for q in 'xyz' for s in (1,-1)]; worst([(f'rake post 312 kNm {i}',v) for i,v in enumerate(o)],'rake post',lambda g:180.,lambda g:180.,True)
    for n in [q for q in nm if q.startswith(('roll-over','roll on','vertical'))]:      # lengthways the cab frame itself gives way at 809 kN (package D); the unit run is at the sideways figure
        lw=n.endswith('x') and not n.startswith('roll on'); v=np.zeros(len(nm)); v[ix[n]]=FLX/FL if lw else 1.; ro=n.startswith('roll on'); once(LN,INS,n,np.tensordot(v,S,1),pn,cen,solid) if ro else None; worst([(n,v)],n+f', cab at {FLX if lw else FL:.0f} kN x 1.2' if n.startswith('roll-over') else n+', once, with plastic hinges in plate bending: surface limit 1.5 x yield' if ro else n,lambda g:fyb(g),lambda g:fyb(g)*(1.5 if ro else 1.))
    # ---- weld toes by fatigue (D-53), with package H's force histories (calc_arm_history.py): 36 working poses with equal shares, each force line kept for the whole life, 3 000 h; plus 40 trips an hour at 1.41 x M1 and 5 an hour at 1.3 x M2, as H counts them
    toe_fatigue(LN,z,S,pn,combo,ma0:={}); R['toe fatigue']=ma0
    pl_=lambda a,b,t: a*b*t*7850; ma={}
    for g in grp: ma[g]=float((z['A'][pn==g]*z['t'][z['pl']][pn==g]).sum()*7.85e-6)      # shell model plates
    ma.update({'cab mount pads, 35 mm':4*pl_(.28,.28,.035),'raised seat for the slew ring, included in the plate':0.,'edge beams and 6082 deck beside the cab, z 2.95':2*pl_(1.45,.20,.008)+pl_(1.45,1.35,.005)*.5*.42,'platform, right, 6082 aluminium':75.,'slew crank arms and lugs':2*pl_(1.50,.40,.025)*.70+20,'closing welds of the hook segments':8.,'two slew stop lugs with bushes':2*pl_(.20,.20,.13)+6,'shoulder and lift bushes, lock plates':45.,'decking, brackets, covers, 6082 aluminium':110.,'lifting eyes':45.}); ma={k:v for k,v in ma.items() if v}; ma['weld metal 2 %']=.02*sum(ma.values()); print('\n torso mass, kg:',{k:round(v) for k,v in ma.items()},'total',round(sum(ma.values()))); R['mass']=ma; R['torso frame mass']=(sum(ma.values()),None,'kg','')
    json.dump(R,open(H/'results_torso.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if isinstance(v,tuple) and v[3]=='FAIL'])
if __name__=='__main__':
    if 'solve' in argv: solve()
    report()
