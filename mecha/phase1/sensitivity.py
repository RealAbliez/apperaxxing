"""+/-20 % inputs on the two EK 160 machines, plus CoG error. One case per process; run: sensitivity.py <C1|C4b> <case>"""
import sys,yaml,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H/'common')); import firstpass as f
D={'C1':'C1_hexapod_hydraulic','C4b':'C4b_octopod_ek160','C4':'C4_octopod_highforce'}; n,k=sys.argv[1:3]
c=yaml.safe_load(open(H/'concepts'/D[n]/'concept.yaml')); S=f.S
if k in('mass+20','mass-20'):
    for i in c['masses']: i['kg']*=1.2 if '+' in k else .8
elif k in('force+20','force-20'): f.P['cutting_model']['tool_dynamic_factor']*=1.2 if '+' in k else .8
elif k in('mu-20','mu+20'):
    for q in ('mu_mine','mu_walk'):
        if q in S: S[q]['value']*=.8 if '-' in k else 1.2
elif k=='cog':   # centre of mass 0.10 m higher and 0.05 m further back and sideways
    for i in c['masses']:
        for q in ('pos','pos_walk','pos_mine'):
            if q in i: i[q]=[i[q][0]-.05,i[q][1]+.05,i[q][2]+.10]
c['tool'].pop('force_cap_kN',None)   # both machines at rated-power force, as R13 defines it; full-force cases are in variants.py
r=f.run(c); m=r['mining']; w=r['walking']; g=lambda x:(m[x]['axis_horizontal']['tipping_fos'],m[x]['axis_horizontal']['sliding_fos'])
a=lambda x:(m[x]['any']['tipping_fos'],m[x]['any']['sliding_fos'])
print(n,k,m['mass_t'],'t LC1',*g('LC1_working'),'any',*a('LC1_working'),'LC2',*g('LC2_stall'),'any',*a('LC2_stall'),'25deg',w['slope25']['min_margin_m'],'lost',w['slope25']['min_margin_after_losing_a_stance_leg_m'],'leg after loss',w['slope25']['worst_leg_static_kN_after_loss'])
