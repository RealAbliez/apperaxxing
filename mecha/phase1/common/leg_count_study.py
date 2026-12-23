"""Same mass, CoG, foot area and footprint length/width limit (8.0 x 5.0 m foot centres); only leg count changes.
4-leg crawl gait gets the body shift it needs; 2-leg uses large feet and is evaluated on single support."""
import math, copy, json, numpy as np, firstpass as f
from test_firstpass import W0
Lx,Ly=8.0,5.0; M=45000; h=2.4; out={}
def mk(n):
    c=copy.deepcopy(W0); k=n//2; xs=np.linspace(Lx/2,-Lx/2,k)
    c['legs']=[{'id':f'L{i+1}','foot':[x,Ly/2]} for i,x in enumerate(xs)]+[{'id':f'R{i+1}','foot':[x,-Ly/2]} for i,x in enumerate(xs)]
    c['gait']={'stride_m':0.8,'phases':[[f'L{i}'] for i in range(k,0,-1)]+[[f'R{i}'] for i in range(k,0,-1)]}
    if n==4:   # shift body away from the swinging leg: 0.9 m sideways, 0.6 m fore-aft
        c['gait']['body_shift_xy_per_phase']=[[ .6,-.9],[-.6,-.9],[.6,.9],[-.6,.9]]
    c['masses']=[{'name':'all','kg':M/1.15,'pos':[0,0,h],'basis':'study'}]; c['body_level_capability_deg']=20
    c['leg_geometry']['nominal_reach_m']=1.6
    c['tool']['cut_points']={'high':[5.5,0,6.0]}; return c
for n in (4,6,8):
    c=mk(n); w,_=f.walking(c); m=f.mining(c)
    out[n]={'min margin level m':w['level']['min_margin_m'],'min margin 25deg m':w['slope25']['min_margin_m'],
     'after losing a further stance leg, 25deg':w['slope25']['min_margin_after_losing_a_stance_leg_m'],'worst leg kN':w['worst_leg_vertical_kN'],
     'LC1 tip FoS':m['LC1_working']['axis_horizontal']['tipping_fos'],'actuated leg joints':3*n}
# biped: single support on one 2.0 x 1.2 m foot; allowable lean and side push before tipping
b,a=1.2,2.0; lean=math.degrees(math.atan((b/2)/h)); F=M*9.81/1000*(b/2)/6.0
out[2]={'single-support sideways margin level m':b/2-h*0.05,'lean that tips it deg':round(lean,1),'horizontal push at 6 m that tips it kN (one foot, sideways)':round(F,1),'both feet, foot length 2.0 m, push back at 6 m that tips it kN':round(M*9.81/1000*1.0/6,1),'actuated leg joints':12}
print(json.dumps(out,indent=1))
