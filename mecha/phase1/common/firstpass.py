"""Common Phase 1 first-pass calculator. Usage: python firstpass.py concept.yaml > results.json
Frame: X forward, Y left, Z up, origin on ground under hip-frame centre at nominal stance. SI, kN, t, m.
Concept file schema: see phase1/common/SCHEMA.md. All shared inputs come from 00_master/params.yaml."""
import sys, json, math, itertools, pathlib, yaml
import numpy as np
from scipy.optimize import nnls, linprog
from scipy.spatial import ConvexHull
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cutting_model_check import icr, se_opt_kwh, P
G=P['calc']['g']; C=P['calc']; S=P['site']

def hull(pts):
    pts=np.array(pts,float); return pts[ConvexHull(pts).vertices]      # counter-clockwise
def margin(pts,q):
    """signed distance (m) from q to nearest support-polygon edge, + inside"""
    h=hull(pts); m=1e9
    for a,b in zip(h,np.roll(h,-1,0)):
        t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); m=min(m,float(np.dot(q-a,n)))
    return m
def loads(pts,q,W):
    """vertical foot loads (kN), least-norm non-negative, balancing W at projected CoG q"""
    A=np.vstack([np.ones(len(pts)),np.array(pts).T]); b=W*np.array([1,q[0],q[1]])
    f=np.linalg.lstsq(A,b,rcond=None)[0]
    if (f<-1e-9).any():                       # CR-02: true least-norm non-negative solution (weighted NNLS)
        w=1e4/max(W,1e-9)*max(1,len(pts)); I=np.eye(len(pts))/max(W,1e-9)
        f=nnls(np.vstack([A*w,I]),np.concatenate([b*w,np.zeros(len(pts))]))[0]
    return f
_K=16; _D=np.stack([np.cos(2*np.pi*np.arange(_K)/_K),np.sin(2*np.pi*np.arange(_K)/_K)],1); _IN=math.cos(math.pi/_K)
def slide_fos(pts,cap,H,Mz):
    """CR-01: load multiplier at which feet slip, translation AND yaw together. pts Nx2, cap = friction capacity per
    foot, H horizontal force (2), Mz yaw moment about origin. Friction circle -> inscribed 16-gon (conservative, <=2 %)."""
    n=len(pts); A=np.zeros((3,n*2+1)); A[0,0:2*n:2]=1; A[1,1:2*n:2]=1
    A[2,0:2*n:2]=-pts[:,1]; A[2,1:2*n:2]=pts[:,0]; A[:,-1]=[H[0],H[1],Mz]     # ground reaction + lam*load = 0
    G_=np.zeros((n*_K,2*n+1)); 
    for i in range(n): G_[i*_K:(i+1)*_K,2*i:2*i+2]=_D
    r=linprog(np.r_[np.zeros(2*n),-1],A_ub=G_,b_ub=np.repeat(cap*_IN,_K),A_eq=A,b_eq=np.zeros(3),bounds=[(None,None)]*(2*n)+[(0,99)],method='highs')
    return r.x[-1] if r.success else 0.0
def tool_forces(t,face,Ft,rn,mode):
    """reaction on the machine. mode 'any': tangential swept 360 deg about the face normal.
    mode 'axis_horizontal': drum/chain axis locked horizontal and parallel to the face: feed swept in the vertical
    plane from cutting up to cutting down, tangential perpendicular to feed, both rotation senses; drums also feed sideways."""
    z=np.array([0,0,1.]); e1=np.cross(face,z)
    if t['type']=='breaker': return [(a,(face*math.cos(math.radians(a))+e1*math.sin(math.radians(a)))*Ft) for a in range(-90,91,15)]+[(999,z*Ft)]
    if mode=='any':
        e2=np.cross(face,e1); return [(a,(math.cos(math.radians(a))*e1+math.sin(math.radians(a))*e2)*Ft+face*Ft*rn) for a in range(0,360,15)]
    o=[]
    for a in range(-90,91,15):
        c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); N=c_*face+s_*z; T=-s_*face+c_*z
        o+=[((a,k),N*Ft*rn+k*T*Ft) for k in (-1,1)]
    if t['type']!='chain': o+=[((side,k),sd*e1*Ft*rn+k*v*Ft) for side,sd in (('left',1),('right',-1)) for k in (-1,1) for v in (z,face)]
    return o
def masses(c,pose):
    m=np.array([i['kg'] for i in c['masses']],float)
    x=np.array([i.get('pos_'+pose,i['pos']) for i in c['masses']],float)
    k=1+C['mass_growth_allowance']; return m.sum()*k, (m[:,None]*x).sum(0)/m.sum()
def gait_feet(c,phase,frac):
    """foot xy at start(0)/end(1) of a phase, body moving +x continuously, and the swinging set"""
    g=c['gait']; N=len(g['phases']); L={l['id']:np.array(l['foot'],float) for l in c['legs']}
    out={}
    for i in L:
        sw=[k for k,p in enumerate(g['phases']) if i in p]
        assert len(sw)==1, f'leg {i} must swing exactly once per cycle'
        ns=N-1; since=((phase-sw[0]-1)%N)+frac                        # phases since touchdown
        if i in g['phases'][phase]: continue
        out[i]=L[i]+np.array([g['stride_m']*(0.5-since/ns),0])
    return out
def ik(l,r,z):
    """planar hip-pitch/knee pose; r,z of foot from femur joint. returns knee (r,z) knee-up, or None"""
    a,b=l['femur_m'],l['tibia_m']; d=math.hypot(r,z)
    if d>=0.985*(a+b) or d<=abs(a-b)*1.02: return None
    al=math.acos((a*a+d*d-b*b)/(2*a*d)); th=math.atan2(z,r)+al
    return a*math.cos(th),a*math.sin(th)
def walking(c):
    M,cg=masses(c,'walk'); W=M*G/1000; res={}
    th=math.radians(S['slope_walk_deg']['value']); lev=math.radians(c['body_level_capability_deg'])
    lean=max(0,th-lev); acc=C['walk_accel_g']; worst=(9,None); worstlf=(9,None); fmax=0; perleg={}
    shift=np.array(c['gait'].get('body_shift_xy_per_phase') or [[0,0]]*len(c['gait']['phases']),float)
    for name,off,cosk in (('level',cg[2]*acc,1.0),('slope25',cg[2]*(math.tan(lean)+acc),math.cos(th))):
        mm=9; ml=9
        for ph in range(len(c['gait']['phases'])):
            for fr in (0,1):
                ft=gait_feet(c,ph,fr); ids=list(ft)
                for az in np.arange(0,360,15) if len(ids)>2 else []:
                    u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))])
                    # footprint foreshortens along the fall line when feet stand on the slope
                    sq=np.eye(2)-(1-cosk)*np.outer(u,u)
                    p=[sq@ft[i] for i in ids]; q=cg[:2]+shift[ph]+off*u
                    k=margin(p,q); mm=min(mm,k)
                    if k>0:
                        f=loads(p,q,W)*C['leg_dynamic_factor']; fmax=max(fmax,f.max())
                        for i,v in zip(ids,f): perleg[i]=max(perleg.get(i,0),float(v))
                    # one further stance leg lost (component failure mid-step)
                    if len(ids)>3: ml=min(ml,min(margin([p[j] for j in range(len(ids)) if j!=x],q) for x in range(len(ids))))
                    else: ml=min(ml,-9)
        res[name]={'min_margin_m':round(mm,3),'min_margin_after_losing_a_stance_leg_m':None if ml==-9 else round(ml,3)}
    res.update(mass_kg=round(M),weight_kN=round(W,1),cog_walk=[round(float(v),2) for v in cg],
      worst_leg_vertical_kN=round(fmax,1),worst_foot_pressure_kPa=round(fmax/c['foot_area_m2'],0),
      static_all_feet_pressure_kPa=round(W/len(c['legs'])/c['foot_area_m2'],0),
      slip_fos_25deg=round(S['mu_walk']['value']/math.tan(th),2))
    return res,fmax
def joints(c,fv):
    """static joint torque for the worst leg load over the stride and body-levelling range"""
    l=c['leg_geometry']; out={'hip_pitch_kNm':0,'knee_kNm':0,'hip_yaw_kNm':0}; infeasible=[]
    fh=fv*C['horiz_to_vert_leg_load']; R=l['nominal_reach_m']; H=l['femur_joint_height_m']
    sl=math.tan(math.radians(min(S['slope_walk_deg']['value'],c['body_level_capability_deg'])))
    half=max(np.linalg.norm(x['foot']) for x in c['legs'])
    # CR-03: true stance-leg reach over the gait including body shift; legs taken to point straight out sideways
    sh=np.array(c['gait'].get('body_shift_xy_per_phase') or [[0,0]]*len(c['gait']['phases']),float); far=R; near=R
    for ph in range(len(sh)):
        for fr in (0,1):
            for i,ft in gait_feet(c,ph,fr).items():
                nom=np.array(next(x['foot'] for x in c['legs'] if x['id']==i),float)
                r=np.linalg.norm(ft-nom+np.array([0,math.copysign(R+l['coxa_m'],nom[1])])-sh[ph])-l['coxa_m']; far=max(far,r); near=min(near,r)
    for r0 in (R, far, near):
        for dz in (-half*sl,0,half*sl):
            k=ik(l,r0,-(H+dz))
            if k is None: infeasible.append([round(r0,2),round(-(H+dz),2)]); continue
            z=H+dz
            for s in (-1,1):
                out['hip_pitch_kNm']=max(out['hip_pitch_kNm'],abs(fv*r0+s*fh*z))
                out['knee_kNm']=max(out['knee_kNm'],abs(fv*(r0-k[0])+s*fh*(z+k[1])))
            out['hip_yaw_kNm']=max(out['hip_yaw_kNm'],fh*(r0+l['coxa_m']))
    zs=H-(S['step_m']['value']+C['step_clearance_m'])
    if ik(l,R,-zs) is None: infeasible.append(['swing over step',round(-zs,2)])
    out={k:round(v) for k,v in out.items()}; out['infeasible_poses']=infeasible
    out['stance_reach_range_m']=[round(float(near),2),round(float(far),2)]
    out['levelling_foot_height_range_m']=round(2*half*sl,2)
    return out
def working_force_kN(t):
    """mean tangential force at rated power and speed, F = P/(pi D n); breakers: supplied feed force"""
    if t['type']=='breaker': return t['feed_force_kN']
    return t['power_kW']/(math.pi*t['drum_diameter_m']*t['rpm']/60)
def mining(c):
    """All feet down on slope_mine, slope direction and tangential force direction swept fully (conservative).
    LC1 working: rated-power force x dynamic factor, no stabiliser credit. LC1w: same with worn picks (normal ratio 1.5).
    LC2 stall: catalogue maximum force x dynamic factor, deployed stabilisers/brace credited."""
    M,cg=masses(c,'mine'); W=M*G; t=c['tool']; D=P['cutting_model']; cg=np.array(cg)
    feet=[l['foot'] for l in c['legs']]; stab=c.get('stabilisers') or []
    th=math.radians(S['slope_mine_deg']['value']); mu=S['mu_mine']['value']; Fw=working_force_kN(t); Fs=t['max_cutting_force_kN']
    out={'working_force_kN':round(Fw,1),'stall_force_kN':Fs}
    az=np.radians(np.arange(0,360,45)); g=W*np.stack([math.sin(th)*np.cos(az),math.sin(th)*np.sin(az),-math.cos(th)*np.ones_like(az)],1)
    for lc,F0,rn,sup,spade in (('LC1_working',Fw,D['normal_to_cutting_ratio'],feet,0),('LC1w_worn_picks',Fw,1.5,feet,0),
                         ('LC2_stall',Fs,D['normal_to_cutting_ratio'],feet+stab,c.get('spade_shear_kN',0)*1e3)):
        h=hull(sup); Ft=F0*1e3*D['tool_dynamic_factor']; pts=np.array(sup,float); o=out[lc]={}
        for mode in ('axis_horizontal','any'):
            tip=(99,None); sl=(99,None)
            for cn,p in t['cut_points'].items():
                face=np.array((t.get('face_normal') or {}).get(cn,[-1,0,0]),float); p=np.array(p,float)
                for a,F in tool_forces(t,face,Ft,rn,mode):
                    for A,B in zip(h,np.roll(h,-1,0)):
                        A3=np.array([*A,0.]); tt=np.array([*(B-A),0.]); tt/=np.linalg.norm(tt)
                        # about a CCW edge, positive moment lifts the inside = overturning; gravity gives mg<0
                        mg=(np.cross(cg-A3,g)@tt).max(); mf=np.cross(p-A3,F)@tt
                        fos=99 if mf<=0 else -mg/mf
                        if fos<tip[0]: tip=(fos,[cn,a])
                    Mf=np.cross(p,F)
                    for k in range(len(az)):
                        R=g[k]+F; N=-R[2]; Mo=np.cross(cg,g[k])+Mf
                        if N<=0: sl=(0,[cn,a,k*45]); continue
                        q=np.array([Mo[1],-Mo[0]])/N                      # centre of pressure
                        if margin(sup,q)<=0: continue                      # tips first; reported by tipping FoS
                        cap=mu*loads(sup,q,N)+np.r_[np.zeros(len(feet)),np.full(len(sup)-len(feet),spade)]
                        # cheap upper bound first: pure translation
                        ub=cap.sum()/max(1.,math.hypot(R[0],R[1]))
                        if ub*_IN>=sl[0] and sl[0]<1.0: continue
                        v=slide_fos(pts,cap,R[:2],Mo[2])
                        if v<sl[0]: sl=(v,[cn,a,k*45])
            o[mode]={'tipping_fos':round(float(tip[0]),2),'tip_case':tip[1],'sliding_fos':round(float(sl[0]),2),'slide_case':sl[1]}
    out['cog_mine']=[round(float(v),2) for v in cg]; out['mass_t']=round(M/1000,1); return out
def production(c):
    t=c['tool']; rho=P['rock']['density_t_m3']['value']; out={}
    for u in (50,75,100):
        if t['type']=='breaker': q=c['tool']['breaker_rate_m3_h'][u]        # agent supplies, with source
        else: q=icr(t['power_kW'],u,t['ucs_limit_MPa'])*t.get('cutting_multiplier',1)
        out[f'UCS{u}']={'net_m3_h':round(q,1),'net_t_h':round(q*rho,1),'shift_avg_t_h':round(q*rho*P['duty']['time_split']['cutting'],1)}
    return out
def power(c,mass):
    d=c['drive']; W=mass*G/1000; th=math.radians(S['slope_walk_deg']['value']); eps=C['specific_resistance']
    pw=lambda v,s: W*v*(math.sin(s)+eps)/d['actuation_efficiency']+d['aux_kW']
    lvl,slo=pw(d['speed_level_m_s'],0),pw(d['speed_slope_m_s'],th)
    cut=c['tool']['power_kW']/d['tool_drive_efficiency']+d['aux_kW']+d.get('hold_kW',0)
    ts=P['duty']['time_split']; h=P['duty']['shift_h']
    e=h*(ts['cutting']*cut*0.75+ts['repositioning_walking']*lvl+ts['clearing']*0.4*cut+ts['idle_or_service']*d['aux_kW'])
    f=e/d['engine_to_drive_efficiency']*C['diesel_sfc_kg_kwh']
    return {'walk_level_kW':round(lvl),'walk_25deg_kW':round(slo),'cutting_kW':round(cut),'peak_drive_kW':round(max(lvl,slo,cut)),
      'engine_shaft_kW_needed':round(max(lvl,slo,cut)/d['engine_to_drive_efficiency']),'shift_energy_kWh':round(e),'shift_fuel_L':round(f/C['diesel_density_kg_l'])}
def run(c):
    w,fv=walking(c); r={'name':c['name'],'walking':w,'joints':joints(c,fv),'mining':mining(c),'production':production(c)}
    r['power']=power(c,w['mass_kg']); r['specific_mass_t_per_t_h_100MPa']=round(w['mass_kg']/1000/max(r['production']['UCS100']['net_t_h'],.01),2); return r
if __name__=='__main__': print(json.dumps(run(yaml.safe_load(open(sys.argv[1]))),indent=1,default=str))
