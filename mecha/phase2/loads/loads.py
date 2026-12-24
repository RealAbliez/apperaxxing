"""Phase 2 design loads. Everything from params.yaml `machine`. Writes loads.json. Quasi-static; dynamics are Phase 4.
Foot/joint loads are envelopes. kN, kNm, m."""
import sys,json,math,pathlib,numpy as np; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parents[0]/'common')); sys.path.insert(0,str(HERE))
from machine import f,P,ST,M; from legmodel import *; from leg_trade import sized
c=M(); l=c['leg_geometry']; S=f.S; O={'params_revision':P['meta']['revision']}
w,fv=f.walking(c); mass=w['mass_kg']; W=mass*9.81/1e3; LEAN=c.get('lean_trip_deg',20); c2=M(); c2['body_level_capability_deg']=S['slope_walk_deg']['value']-LEAN; fl=f.walking(c2)[0]['slope25']['worst_leg_static_kN_after_loss']; u=c['gait'].get('uphill_shift_m',0); far=[f.joints(c,fv)['stance_reach_range_m'][0]-u,f.joints(c,fv)['stance_reach_range_m'][1]+u]
O['machine']={'mass_kg':mass,'weight_kN':round(W,1),'cog_walk':w['cog_walk'],'margin_25deg_m':w['slope25']['min_margin_m'],'margin_leg_lost_25deg_m':w['slope25']['min_margin_after_losing_a_stance_leg_m'],'slip_factor':w['slip_fos_25deg'],'foot_pressure_kPa':w['worst_foot_pressure_kPa']}
K=c['leg_linkage']; dz=.53+.15+.25     # levelling + rough ground + half a 0.5 m step
s={k:dict(which=k,n=K[k]['n'],bore=K[k]['bore'],rod=K[k]['rod'],stroke=K[k]['stroke_m'],a=K[k]['base_arm_m'],b=K[k]['lug_arm_m'],g=math.radians(K[k]['offset_deg']),sign=K[k]['sign']) for k in ('hip','knee')}
s['yaw']=dict(bar=KH*fv*(far[1]+l['coxa_m'])/K['yaw']['arm_m']/(area(K['yaw']['bore'])+ann(K['yaw']['bore']))/100)
if len(sys.argv)>1: fv*=float(sys.argv[1]); fl*=float(sys.argv[1]); s['yaw']['bar']*=float(sys.argv[1])   # load sensitivity, printed only
# --- one more foot not bearing (locked joints on uneven ground): equal-spring share of the rest, level and 25 deg
mx=0; Mm,cg=f.masses(c,'walk'); sh=np.array(c['gait']['body_shift_xy_per_phase'],float)
for ph in range(len(sh)):
    for fr in (0,.5,1):
        ft=f.gait_feet(c,ph,fr); ids=list(ft)
        for a in range(0,360,30):
            q=np.array(cg[:2])+sh[ph]+(cg[2]*(math.tan(math.radians(LEAN))+.05)-u)*np.array([math.cos(math.radians(a)),math.sin(math.radians(a))])
            for x in ids:
                pp=[ft[i] for i in ids if i!=x]
                if f.margin(pp,q)>0: mx=max(mx,f.loads(pp,q,W).max())
O['foot']={'W1_walking_vertical_incl_1.3':round(fv,1),'W1_horizontal_any_direction':round(KH*fv,1),'W4_leg_lost_static_vertical':fl,'W4_W5_lean_deg':LEAN,'W5_one_more_foot_not_bearing_static':round(float(mx),1),
 'pose_range':{'reach_from_hip_m':[round(float(x),2) for x in far],'height_below_hip_m':[round(l['femur_joint_height_m']-dz,2),round(l['femur_joint_height_m']+dz,2)]}}
# --- pin and cylinder forces over the W1 pose envelope, and W4
def env(r,z,N,h):
    th,kn,Th,Tk=torques(l,r,z,N,h); out={}
    for nm,d,T in (('hip',s['hip'],Th),('knee',s['knee'],Tk)):
        ph=phi(nm,th,kn)+d['g']; L=np.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*np.cos(ph)); F=d['sign']*T*L/(d['a']*d['b']*np.sin(ph))/d['n']; out[nm]=(F,L,bar(d,th,kn,T))
    return Th,Tk,out
G=np.meshgrid(np.linspace(*far,7),np.unique(np.r_[np.linspace(-dz,dz,17),-.68,.68]),[-1,0,1],indexing='ij'); r,d_,sg=[x.ravel() for x in G]; H=l['femur_joint_height_m']
Th,Tk,o=env(r,H+d_,fv,sg*KH*fv); m2=abs(d_)<=.68+1e-9; Th4,Tk4,o4=env(r[m2],H+d_[m2],fl,sg[m2]*math.tan(math.radians(LEAN))*fl)
O['joints']={'hip_torque':round(float(abs(Th).max())),'knee_torque':round(float(abs(Tk).max())),'yaw_torque':round(KH*fv*(far[1]+l['coxa_m'])),
 'coxa_kingpin_moment':round(float((fv*(r+l['coxa_m'])+sg*KH*fv*(H+d_)).max())),
 'hip_cyl_force_each_push_pull':[round(float(o['hip'][0].max())),round(float(o['hip'][0].min()))],'knee_cyl_force_push_pull':[round(float(o['knee'][0].max())),round(float(o['knee'][0].min()))],
 'hip_pin_resultant_max':round(float(2*abs(o['hip'][0]).max()+math.hypot(fv,KH*fv))),'knee_pin_resultant_max':round(float(abs(o['knee'][0]).max()+math.hypot(fv,KH*fv))),
 'pressure_bar_W1':{k:round(float(o[k][2].max())) for k in o},'pressure_bar_W4':{k:round(float(o4[k][2].max())) for k in o4},'yaw_pressure_bar_W1':round(s['yaw']['bar'])}
Lq=[np.r_[o[k][1]] for k in ('hip','knee')]; O['cylinder_pin_length_range_m']={k:[round(float(q.min()),3),round(float(q.max()),3)] for k,q in zip(('hip','knee'),Lq)}
# --- knee clearance: knee centre height above the foot plane, and how far outboard of the foot it sits
th=torques(l,r,H+d_,0,0)[0]; O['clearance']={'knee_above_foot_min_m':round(float((H+d_+l['femur_m']*np.sin(th)).min()),2),'knee_outboard_of_foot_max_m':round(float((l['femur_m']*np.cos(th)-r).max()),2),'femur_angle_deg':[round(float(np.degrees(th.min()))),round(float(np.degrees(th.max())))]}
# --- mining: foot loads and arm/slew loads, force in any direction, 10 deg slope
Mx,cg0=f.masses(c,'mine'); feet=np.array([x['foot'] for x in c['legs']],float); t=c['tool']; dirs=[F for k,F in f.tool_forces(t,np.array([-1.,0,0]),1.,1.,'any') if k[0]%30==0 and k[1]%30==0]; thm=math.radians(10); ax=np.array([*c['slew']['axis'],2.15])
for lc,F0 in (('M1_LC1',f.working_force_kN(t)),('M2_LC2',t['max_cutting_force_kN'])):
    best=[0,0,0,0,0,0]; Fm=F0*1.25
    for cn,p in t['cut_points'].items():
        p=np.array(p,float); cg=f.cog_slewed(c,f.heading(c,p))
        for u in dirs:
            v=u*Fm; m=np.cross(p-ax,v); best[2]=max(best[2],math.hypot(m[0],m[1])); best[3]=max(best[3],abs(m[2])); best[4]=max(best[4],math.hypot(v[0],v[1])); best[5]=max(best[5],abs(v[2]))
            for a in range(0,360,45):
                g=W*np.array([math.sin(thm)*math.cos(math.radians(a)),math.sin(thm)*math.sin(math.radians(a)),-math.cos(thm)]); R=g+v; N=-R[2]; Mo=np.cross(cg,g)+np.cross(p,v); q=np.array([Mo[1],-Mo[0]])/N
                if f.margin(feet,q)<=0: continue
                L=f.loads(feet,q,N); best[0]=max(best[0],L.max()); best[1]=max(best[1],(L/N*np.linalg.norm(R[:2])).max())
    O[lc]={'tool_force_resultant_incl_1.25':round(Fm*math.sqrt(2),1),'foot_vertical_max':round(float(best[0]),1),'foot_shear_share_max':round(float(best[1]),1),'slew_overturning_moment_from_tool':round(best[2]),'slew_torque_if_slew_locked':round(best[3]),'slew_radial':round(best[4],1),'slew_axial_from_tool':round(best[5],1)}
sl=[i for i in c['masses'] if i.get('slews')]; ms=sum(i['kg'] for i in sl)*1.15; xs=sum(i['kg']*i.get('pos_mine',i['pos'])[0] for i in sl)/sum(i['kg'] for i in sl)
O['slew_dead_load']={'mass_kg':round(ms),'cog_x_from_axis_mining_m':round(xs-c['slew']['axis'][0],2),'moment_kNm':round(ms*9.81e-3*(xs-c['slew']['axis'][0]))}
# --- cab, handling, fatigue
O['cab_ROPS_ISO3471_crawler_row_over_59.5t']={'lateral_kN':round(10*mass/1e3),'lateral_energy_kJ':round(2.03*mass/1e3),'vertical_kN':round(19.61*mass/1e3),'longitudinal_kN':round(8*mass/1e3)}
D=P['duty']; hrs=5000; walk=hrs*D['time_split']['repositioning_walking']*3600*.25; cut=hrs*D['time_split']['cutting']
O['fatigue']={'design_life_h (A-LIFE-1)':hrs,'leg_steps_per_leg':round(walk/c['gait']['stride_m']),'cutting_h':cut,'chain_pick_impacts':'high cycle: use endurance limit','note':'A-LIFE-1 assumes level walking distance at 0.25 m/s for the whole walking share, conservative'}
O['handling']={'lift_factor':1.5,'tow_or_recovery_pull_kN':round(W*(math.sin(math.radians(25))+.7*math.cos(math.radians(25))))}

if len(sys.argv)==1: json.dump(O,open(HERE/'loads.json','w'),indent=1)
print(json.dumps(O,indent=1))
