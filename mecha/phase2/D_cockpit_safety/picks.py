"""Pick wear: sliding factor at the lightest cutting mass (empty water, 30 % fuel, no growth, as loads/light_mass.py) against the ratio of push to cutting force, worst cut point (high_reach),
any force direction, and the wind that uses up what is left above 1.3 (40 m2, shape 1.3, ASSUMED by package E). Writes picks.json. About 60 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,pathlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); from machine import f,M,P
# ---- picks
O={}; c=M(); c.pop('max_mass_kg',None); f.C['mass_growth_allowance']=0.
for i in c['masses']:
    if 'water tank' in i['name']: i['kg']-=700
    if i['name'].startswith('fuel'): i['kg']-=round(.7*550*.84)
c['tool']['cut_points']={k:v for k,v in c['tool']['cut_points'].items() if k=='high_reach'}; Fw=None; k0=P['cutting_model']['normal_to_cutting_ratio']; O['picks']={}
for r in (1.0,1.2,1.35,1.5):
    P['cutting_model']['normal_to_cutting_ratio']=r; m=f.mining(c); s=m['LC1_working']['any']['sliding_fos']; Fw=m['working_force_kN']; R=Fw*1.25*math.hypot(1,r); spare=(s/1.3-1)*R; v=math.sqrt(max(spare,0)*1e3/(.5*1.25*1.3*40)); O['picks'][r]=[s,round(R,1),round(spare,1),round(v,1)]
    print(f'  push / cutting force {r}: mean push {Fw*r:.0f} kN at rated chain force {Fw:.0f}, load x 1.25 {R:.0f} kN, sliding factor {s:.2f} at {m["mass_t"]} t; spare to 1.3 {spare:.1f} kN = wind {v:.0f} m/s',flush=True)
P['cutting_model']['normal_to_cutting_ratio']=k0; x=list(O['picks']); y=[v[0] for v in O['picks'].values()]; rl=float(np.interp(-1.3,[-a for a in y],x)); O['ratio at 1.3']=round(rl,2); print(f'  ratio at which the sliding factor is 1.30: {rl:.2f}, mean push {rl*Fw:.0f} kN; lower chain force that keeps 1.3 at ratio 1.5: {Fw*np.interp(1.5,x,y)/1.3:.0f} kN (about, force scaled)')
json.dump(O,open(H/'picks.json','w'),indent=1)
