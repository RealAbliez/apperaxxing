"""Whole-machine check with package C's arm masses, positions and carry pose, using the common Phase 1 routines unchanged.
Run after calc.py and brace.py: python stability_check.py [arm|arm2|base|brace|nobrace|walk]   (each case 20-50 s; no argument = arm)"""
import sys,json,copy,numpy as np
import arm as A
from arm import f,M
D=json.load(open(A.HERE/'arm_data.json')); BR=json.load(open(A.HERE/'brace_data.json')); case=(sys.argv+['arm'])[1]
m=D['mass_kg']; new={'cutting tool':3650,'tool adapter, quick-hitch and pins':m['hitch'],'stick with stick and tilt cylinders':m['stick_assembly'],'boom with two lift cylinders, hoses':m['boom_assembly'],'brace and rake arm with blade':BR['total_kg']}
def cgs(q):
    w=A.weights(q); g=lambda ns:[float(sum(a*p[i] for n,a,p in w if n in ns)/sum(a for n,a,p in w if n in ns)) for i in (0,1)]; at=lambda ns:[1+g(ns)[0],0.,g(ns)[1]]
    return dict(zip(list(new)[:4],(at(['cutter']),at(['hitch']),at(['stick','stickcyl','tiltcyl']),at(['boom','liftcyl','hoses']))))
def machine(updated=True,carry=None):
    c=M()
    if updated:
        mine=cgs(A.pose(5.2,6.0)[0]); cp=carry or (D['carry_pose']['drum_xz'][0]-1,D['carry_pose']['drum_xz'][1],D['carry_pose']['tool_deg']); walk=cgs(A.ik(*cp))
        for i in c['masses']:
            if i['name'] in new: i['kg']=new[i['name']]
            if i['name'] in mine: i['pos_mine'],i['pos_walk'],i['pos']=mine[i['name']],walk[i['name']],mine[i['name']]
    return c
if case=='walk':
    for n,c in (('params as issued',machine(False)),('arm C, carried over the frame',machine()),('arm C, params mass figures kept',None)):
        if c is None: c=machine(); b={i['name']:i['kg'] for i in M()['masses']}; [i.update(kg=b[i['name']]) for i in c['masses']]
        w,fv=f.walking(c); print(f"{n:34} {w['mass_kg']/1e3:.1f} t, CoG {w['cog_walk']}, 25 deg margin {w['slope25']['min_margin_m']}, leg lost {w['slope25']['min_margin_after_losing_a_stance_leg_m']} m, worst leg {fv:.0f} kN, leg lost {w['slope25']['worst_leg_static_kN_after_loss']} kN")
else:
    c=machine(case!='base'); cp=c['tool']['cut_points']; keep={k:cp[k] for k in ('high_reach','high_side_L')}
    if case=='arm': keep.update(top_strip=[6.2,.72,6.0],toe_strip=[6.2,.72,.425])
    if case=='arm2': keep={k:v for k,v in cp.items() if k not in keep}
    c['tool']['cut_points']=keep
    if case=='brace': c['stabilisers']=[[5.0,-2.3]]
    r=f.mining(c); print(case,r['mass_t'],'t'); [print(' ',l,k,'tipping',r[l][k]['tipping_fos'],r[l][k]['tip_case'],'sliding',r[l][k]['sliding_fos'],r[l][k]['slide_case']) for l in ('LC1_working','LC2_stall') for k in ('axis_horizontal','any')]
