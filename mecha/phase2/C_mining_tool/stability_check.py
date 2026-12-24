"""Whole-machine checks with the final params (P2-0.8), using the common Phase 1 routines
unchanged. Run: python stability_check.py [mine1|mine2|lost|brace|nobrace|walk] [new] [light]   (each case 5-50 s; no argument = lost)"""
import sys,json,math,numpy as np
import arm as A
from arm import f,M,P
case=(sys.argv+['lost'])[1] if __name__=='__main__' else 'none'; EX=dict(top_strip=[6.2,.72,6.0],toe_strip=[6.2,.72,.425]); C=M()
if 'new' in sys.argv:                 # 'new' as second argument: boom, stick and hitch masses of this folder
    m_=json.load(open(A.HERE/'arm_data.json'))['mass_kg']
    for i in C['masses']:
        if i['name'].startswith('boom with'): i['kg']=m_['boom_assembly']
        if i['name'].startswith('stick with'): i['kg']=m_['stick_assembly']
        if i['name'].startswith('tool adapter'): i['kg']=m_['hitch']
if 'light' in sys.argv:               # lightest cutting mass, as loads/light_mass.py: no growth allowance, water tank empty, fuel at 30 %
    C.pop('max_mass_kg',None); f.C['mass_growth_allowance']=0.
    for i in C['masses']:
        if 'water tank' in i['name']: i['kg']-=700
        if i['name'].startswith('fuel'): i['kg']-=round(.7*550*.84)
CPS={**C['tool']['cut_points'],**EX}
def show(n,r):
    print(n,r['mass_t'],'t, CoG',r['cog_mine']); [print(f"   {l:12} {k:16} tipping {r[l][k]['tipping_fos']:.2f} {r[l][k]['tip_case']}  sliding {r[l][k]['sliding_fos']:.3f} {r[l][k]['slide_case']}") for l in ('LC1_working','LC2_stall') for k in ('axis_horizontal','any')]
if case=='none': pass
elif case=='walk':
    w,fv=f.walking(C); print(f"mass {w['mass_kg']/1e3:.1f} t, CoG {w['cog_walk']}, 25 deg margin {w['slope25']['min_margin_m']}, leg lost {w['slope25']['min_margin_after_losing_a_stance_leg_m']} m, worst leg {fv:.0f} kN, leg lost {w['slope25']['worst_leg_static_kN_after_loss']} kN")
elif case=='lost':
    # R29: tipping factor on the remaining feet, any force direction, bench 10 deg in the worst direction, all ten points; then sliding at the worst leg
    Mx,_=f.masses(C,'mine'); th=math.radians(P['site']['slope_mine_deg']['value']); dr=np.array([u for _,u in f.tool_forces(C['tool'],np.array([-1.,0,0]),1.,1.,'any')]); L=C['legs']; res={}
    def tip(ids,F):
        b=(99,'')
        for cn,p in CPS.items():
            p=np.array(p,float); cg=f.cog_slewed(C,f.heading(C,p)); h=f.hull([L[i]['foot'] for i in ids])
            for a,e in zip(h,np.roll(h,-1,0)):
                o=np.array([*a,0.]); t=np.array([*(e-a),0.]); t/=np.linalg.norm(t); v=np.cross(t,cg-o); mg=Mx*9.81e-3*(math.sin(th)*math.hypot(v[0],v[1])-math.cos(th)*v[2]); mf=(np.cross(p-o,dr)@t).max()*F*P['cutting_model']['tool_dynamic_factor']
                if mf>0: b=min(b,(-mg/mf,cn))
        return b
    FW=f.working_force_kN(C['tool']); al=range(8); print('all feet: R13 %.2f (%s), stall %.2f (%s)'%(*tip(al,FW),*tip(al,80.)))
    for i in al: ids=[j for j in al if j!=i]; res[i]=(tip(ids,FW),tip(ids,80.)); print(f"   {L[i]['id']} lost: R13 load {res[i][0][0]:.2f} ({res[i][0][1]}), stall {res[i][1][0]:.2f} ({res[i][1][1]})")
    w=min(res,key=lambda i:res[i][0][0]); c={**C,'tool':dict(C['tool'])}; c['legs']=[l for l in c['legs'] if l['id']!=L[w]['id']]; c['tool']['cut_points']={k:CPS[k] for k in {res[w][0][1],'top_strip'}}; show(f"{L[w]['id']} lost, common routine, points {list(c['tool']['cut_points'])}",f.mining(c))
else:
    k=list(CPS); use=k[:5] if case=='mine1' else k[5:] if case=='mine2' else ['high_reach','high_side_L']; C['tool']['cut_points']={x:CPS[x] for x in use}
    if case=='brace': C['stabilisers']=[[5.0,-2.3]]
    show(case+' '+' '.join(use),f.mining(C))
