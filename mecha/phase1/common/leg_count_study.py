"""Same mass, CoG, foot area and foot rectangle (8.0 x 5.0 m); only leg count changes. Revised after review A9: every leg count gets its
own best body shift (away from the swinging leg, searched on a grid), once for walking margin and once for surviving the loss of a stance leg.
Margins are geometric, so the fixed 45 t does not affect them. The biped is evaluated on single support."""
import math, copy, json, sys, numpy as np, firstpass as f
from test_firstpass import W0
Lx,Ly=8.0,5.0; M=45000; h=2.4
def mk(n,dx,dy):
    c=copy.deepcopy(W0); k=n//2; xs=np.linspace(Lx/2,-Lx/2,k)
    c['legs']=[{'id':f'L{i+1}','foot':[x,Ly/2]} for i,x in enumerate(xs)]+[{'id':f'R{i+1}','foot':[x,-Ly/2]} for i,x in enumerate(xs)]
    sh=lambda i,s:[-dx*float(np.sign(xs[i-1])),-s*dy]
    c['gait']={'stride_m':0.8,'phases':[[f'L{i}'] for i in range(k,0,-1)]+[[f'R{i}'] for i in range(k,0,-1)],
      'body_shift_xy_per_phase':[sh(i,1) for i in range(k,0,-1)]+[sh(i,-1) for i in range(k,0,-1)]}
    c['masses']=[{'name':'all','kg':M/1.15,'pos':[0,0,h],'basis':'study'}]; c['body_level_capability_deg']=20
    c['leg_geometry']['nominal_reach_m']=1.6; c['tool']['cut_points']={'high':[5.5,0,6.0]}; return c
f.minmax_load=lambda *a:0.   # leg loads are not part of this study; margins are unaffected
if __name__=='__main__':
    n=int(sys.argv[1]); r=[]
    for dx in (0,.3,.6,.9):
        for dy in (0,.3,.6,.9):
            w,_=f.walking(mk(n,dx,dy)); s=w['slope25']; r.append((s['min_margin_m'],s['min_margin_after_losing_a_stance_leg_m'],dx,dy,w['level']['min_margin_m']))
    a=max(r); b=max((x for x in r if x[1] is not None),key=lambda x:x[1],default=None)
    print(json.dumps({'legs':n,'best 25deg margin m':a[0],'shift for that dx,dy m':a[2:4],'best margin after losing a stance leg, 25deg':b and b[1],'walking margin with that shift':b and b[0],'shift dx,dy m':b and b[2:4],'actuated leg joints':3*n}))
