"""Hip pressure of the worst surviving leg against lean, by the common model that sets W4 in loads.json. Writes lean_w4.json. Run time about 40 s."""
import sys,json,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common'))
from machine import f,M
L=json.load(open(H.parent/'loads/loads.json')); c=M(); F=L['foot']['W4_leg_lost_static_vertical']; B=L['joints']['pressure_bar_W4']['hip']; O={}
for lean in (20,21,21.8,22,22.8):
    c['body_level_capability_deg']=25-lean; w=f.walking(c)[0]['slope25']; O[lean]=[w['worst_leg_static_kN_after_loss'],round(B*w['worst_leg_static_kN_after_loss']/F,1),w['min_margin_after_losing_a_stance_leg_m']]; print(f'  lean {lean}: {O[lean][0]} kN, {O[lean][1]} bar, margin {O[lean][2]} m',flush=True)
assert abs(O[22][0]-F)<.5; json.dump(O,open(H/'lean_w4.json','w'))
