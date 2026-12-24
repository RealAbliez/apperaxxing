"""Copies the load table from loads.json into 00_master/INTERFACES.md so the two cannot differ. Run after loads.py. Lead only."""
import json
o=json.load(open('loads.json')); F,J=o['foot'],o['joints']; p='../../00_master/INTERFACES.md'; L=open(p).read().splitlines(); sp=lambda x:f"{x:,.0f}".replace(',',' ')
def row(k,v):
    h=[i for i,l in enumerate(L) if l.startswith('| '+k)]; assert len(h)==1,(k,len(h)); c=L[h[0]].split('|'); c[2]=' '+v+' '; L[h[0]]='|'.join(c)
a,b=J['hip_cyl_force_each_push_pull'],J['knee_cyl_force_push_pull']; w,x=J['pressure_bar_W1'],J['pressure_bar_W4']; m1,m2,R=o['M1_LC1'],o['M2_LC2'],o['cab_ROPS_ISO3471_crawler_row_over_59.5t']
row('W1 worst',f"{F['W1_walking_vertical_incl_1.3']:.0f} kN vertical with {F['W1_horizontal_any_direction']:.0f} kN horizontal in any direction (package A sized for 263)")
row('W4 one',f"{F['W4_leg_lost_static_vertical']:.0f} kN vertical; 0.38 x that horizontal (package A sized for 373 static; W4D sudden loss 485, accidental)"); row('W5 one',f"{F['W5_one_more_foot_not_bearing_static']:.0f} kN")
row('Hip / knee / yaw',f"{J['hip_torque']} / {J['knee_torque']} / {J['yaw_torque']} kNm")
row('Hip cylinder, each',f"+{a[0]} / +{a[1]} kN; +{b[0]} / {b[1]} kN (push +). Pressures: W1 hip {w['hip']}, knee {w['knee']}, yaw {J['yaw_pressure_bar_W1']} bar; W4 hip {x['hip']}, knee {x['knee']}")
row('Hip pin; knee pin',f"{sp(J['hip_pin_resultant_max'])} kN; {sp(J['knee_pin_resultant_max'])} kN; {J['coxa_kingpin_moment']} kNm")
row('M1 cutting',f"{m1['tool_force_resultant_incl_1.25']} kN resultant at the tool, any direction; foot {m1['foot_vertical_max']:.0f} kN with {m1['foot_shear_share_max']:.0f} kN shear")
row('M2 stall',f"{m2['tool_force_resultant_incl_1.25']} kN resultant at the tool, any direction; foot {m2['foot_vertical_max']:.0f} kN with {m2['foot_shear_share_max']:.0f} kN shear")
row('Slew ring: tool',f"M2 {m2['slew_overturning_moment_from_tool']} kNm; {o['slew_dead_load']['moment_kNm']} kNm from {sp(o['slew_dead_load']['mass_kg'])} kg")
row('ROPS',f"lateral {R['lateral_kN']} kN and {R['lateral_energy_kJ']} kJ; vertical {sp(R['vertical_kN'])} kN; longitudinal {R['longitudinal_kN']} kN"); row('Lifting',f"1.5 factor / {o['handling']['tow_or_recovery_pull_kN']} kN")
s='\n'.join(L)+'\n'; import re; q=F['pose_range']['reach_from_hip_m']; s,n=re.subn(r"Reach [\d.]+-[\d.]+ m from hip pin",f"Reach {q[0]:.2f}-{q[1]:.2f} m from hip pin",s); assert n==1; open(p,'w').write(s)
