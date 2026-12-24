"""Lead's own check of independent review C, findings C1 and C2. Pure geometry, no package B code.
Stance: foot fixed, body moves one stride. Net bore growth over stance comes from the pump and later leaves through the prefill rail; net bore loss goes to tank and must be refilled in swing."""
import yaml,math,numpy as np
P=yaml.safe_load(open(__file__.rsplit('/phase2',1)[0]+'/00_master/params.yaml'))['machine']; g=P['leg_geometry']; K=P['leg_linkage']; G=P['gait_level']
a,b,c,h=g['femur_m'],g['tibia_m'],g['coxa_m'],g['femur_joint_height_m']; Y=g['nominal_reach_m']+c; ar=lambda d:math.pi/4*(d/1e3)**2
def cyl(k,ph): o=K[k]; q=ph+math.radians(o['offset_deg']); return np.sqrt(o['base_arm_m']**2+o['lug_arm_m']**2-2*o['base_arm_m']*o['lug_arm_m']*np.cos(q))
def run(shift,s=G['stride_m']):
    x=np.linspace(shift+s/2,shift-s/2,201); r=np.hypot(x,Y)-c; d=np.hypot(r,h); th=-np.arctan2(h,r)+np.arccos((a*a+d*d-b*b)/(2*a*d)); kr,kz=a*np.cos(th),a*np.sin(th); kn=th-np.arctan2(-h-kz,r-kr)
    H,N=cyl('hip',math.pi/2-th),cyl('knee',math.pi-kn); yaw=np.arctan2(x,Y); y1=K['yaw']['arm_m']*np.sin(yaw)
    lh,lk=H[-1]-H[0],N[-1]-N[0]; ly=abs(y1[-1]-y1[0]); 
    return dict(foot_ahead_m=shift,hip_travel_in_stance_mm=round(1e3*float(np.ptp(H)),1),hip_net_mm=round(1e3*lh,1),knee_net_mm=round(1e3*lk,1),yaw_each_mm=round(1e3*ly,1)),lh,lk,ly
Tc=4*(G['swing_s']+G['transfer_s'])
for sh in (.32,.55,0.):
    o,lh,lk,ly=run(sh); Ah,Ak=ar(K['hip']['bore']),ar(K['knee']['bore'])
    # signed: bores shortened in stance empty to tank (refill needed); bores lengthened in stance give oil back to the prefill rail in swing. Yaw bores are a push-pull pair, net zero.
    need=-(2*lh*Ah+lk*Ak)*1e3*8; gross=(2*max(-lh,0)*Ah+max(-lk,0)*Ak)*1e3*8
    o.update(prefill_makeup_l_per_cycle=round(need,2),l_min=round(need/Tc*60,1),if_no_exchange_between_cylinders_l_min=round(gross/Tc*60,1),speed=round(G['stride_m']/Tc,3)); print(o)
# rod 2 trapped oil: annulus stiffness, dead length 60 mm of oil plus 3 l of hose
An=ar(K['hip']['bore'])-ar(K['hip']['rod']); print('hip annulus cm2',round(An*1e4,1),'force at 350 bar kN',round(An*35000),'pressure two bores at 206 bar can force, bar',round(206*2*ar(190)/An))
