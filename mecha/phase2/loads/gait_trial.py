"""Slope-gait options at the integrated masses. argv: dx sway uphill stride"""
import sys; av=[float(x) for x in sys.argv[1:]]; sys.path.insert(0,'../common'); from machine import f,M
c=M(); dx,dy,up,st=av; g=c['gait']; g['body_shift_xy_per_phase']=[[dx,-dy]]*4+[[dx,dy]]*4; g['uphill_shift_m']=up; g['stride_m']=st
w,fv=f.walking(c); s=w['slope25']; j=f.joints(c,fv); print(av,'W1',round(fv,1),'margin',s['min_margin_m'],'lost',s['min_margin_after_losing_a_stance_leg_m'],'load',s['worst_leg_static_kN_after_loss'],'reach',j['stance_reach_range_m'],flush=True)
