"""Package C (CR-C10): what the arm, the hitch, the torso mounts and the slew drive carry at the 180 kN design peak of the two-level trip, against M2 (141 kN), any direction in space, every pose; and what the
trips cost in fatigue life. No credit for the fixed reliefs, which clip these loads. Writes overload_data.json. Run: python overload.py (about 10 s)"""
import io,json,contextlib
with contextlib.redirect_stdout(io.StringIO()): import swinglife as S
K,A,B,W=S.K,S.A,S.B,S.W; M1,M2=A.FM['M1'],A.FM['M2']; PK=180.; AC=155.; k=lambda a,b:b+(b-a)*(PK-M2)/(M2-M1); O={}
print(f'design peak {PK:.0f} kN; linear in the tool force from M1 {M1:.0f} and M2 {M2:.0f} kN (dead load included)')
def p(n,v,l,u): O[n]=[round(v),l]; print(f"  {n:58} {v:6.0f} {u} (limit {l}) {'OK' if v<=l else 'OVER'}")
T=K.O['torso_loads_kN']; Z=K.O['stress_MPa']
for b in ('boom','stick','hitch'): p(b+' box',k(Z[b]['M1'],Z[b]['M2']),180,'MPa')
for n,o in W.O.items():
    if isinstance(o,dict) and 'net' in o: p(n+', net',o['net']*PK/M2,180,'MPa'); 'weld' in o and p(n+', weld',o['weld']*PK/M2,180,'MPa')
    if isinstance(o,dict) and 'normal' in o: p(n.replace('_',' at ')+' m, normal stress',o['normal']*PK/M2,180,'MPa')
sh,lb,sy=k(T['M1']['shoulder_pin'][0],T['M2']['shoulder_pin'][0]),k(T['M1']['lift_base_each'][0],T['M2']['lift_base_each'][0]),k(T['M1']['shoulder_side_y'],T['M2']['shoulder_side_y'])
print(f'torso mounts at {PK:.0f} kN: shoulder {sh:.0f} kN a side, lift cylinder base {lb:.0f} kN each, sideways {sy:.0f} kN'); O['torso_kN']=[round(sh),round(lb),round(sy)]
# package A's own stress results at the loads I gave it (A_legs_structure report), scaled with load
for n,s,f0,f1,l in (('torso shoulder boss, bearing (package A 142 MPa at 1 475 kN)',142,1475,sh,360),('torso shoulder boss, net section (113 at 1 475)',113,1475,sh,180),('torso lift base tube (128 at 819 kN)',128,819,lb,180),('torso shoulder, sideways (30 at 141 kN)',30,141,sy,180)): p(n,s*f1/f0,l,'MPa')
print(f'slew ring static safety, package A 2.08 at M2: about {2.08*M2/PK:.2f} (needs 1.0)'); O['slew_ring']=round(2.08*M2/PK,2)
print(f'slew drive: 116 kNm at M2 becomes {116*PK/M2:.0f} kNm with the peak in the worst direction; the relief holds 147 and opens by 245, so side force stays below 66 kN')
print('trips in fatigue: life used by 3 000 full 0-180 kN cycles, worst pose, share of 1')
r={}
for d in S.DT:
    n,s2,cat,rt,j=d; r[n]=max(B.damage(cat,[(PK*s2*rt/M2*x_,3000)]) for x_ in (W.RP[j] if j!='one' else [1.]))
for (b,s),g in K.GRS[K.KAP].items(): r[f'{b} {s}']=max(B.damage(125 if (b,s)==('stick',0.) else 92,[(PK*x,3000)]) for x in g.ravel())
w=max(r,key=r.get); print(f'  most {r[w]:.3f}, {w}'); O['trip_damage_3000']=[round(float(r[w]),3),w]
json.dump(O,open(A.HERE/'overload_data.json','w'),indent=1)

print(f'ACCIDENTAL CASE, one event at {AC:.0f} kN (three jammed spools, CR-D15), yield basis: S690 plates 650 MPa (50-100 mm thick), pins 42CrMo4 QT 550 MPa (100-160 mm): from general knowledge, TO VERIFY'); ka=lambda a,b:b+(b-a)*(AC-M2)/(M2-M1); A_={}
def y(n,v,l): A_[n]=[round(v),l]; print(f'  {n:58} {v:5.0f} MPa of {l}, factor {l/v:.1f}')
for b in ('boom','stick','hitch'): y(b+' box',ka(Z[b]['M1'],Z[b]['M2']),650)
lg=max((o['net'],n) for n,o in W.O.items() if isinstance(o,dict) and 'net' in o); y('worst lug or boss, hole edge (3 x net): '+lg[1][:22],3*lg[0]*AC/M2,650); wl=max((o['weld'],n) for n,o in W.O.items() if isinstance(o,dict) and 'weld' in o); y('worst lug weld: '+wl[1][:32],wl[0]*AC/M2,650)
y('tail forging, bending and shear together (91 at M2)',91*AC/M2,650)
for n,v in (('wrist load pin, bending',172*AC/PK),('tilt load pin, bending',171*AC/PK),('elbow pin, bending',143*AC/M2),('stick cylinder pin, bending',116*AC/M2)): y(n,v,550)
t1=[round(ka(T['M1'][x][0],T['M2'][x][0])) for x in ('shoulder_pin','lift_base_each')]+[round(ka(T['M1']['shoulder_side_y'],T['M2']['shoulder_side_y']))]; print(f'  torso mounts for package A: shoulder pin {t1[0]} kN a side ({ka(T["M1"]["shoulder_pin"][2],T["M2"]["shoulder_pin"][2]):.0f} forward, {-ka(T["M1"]["shoulder_pin"][3],T["M2"]["shoulder_pin"][3]):.0f} down), lift cylinder base {t1[1]} kN each, sideways {t1[2]} kN')
O['accidental_155']=A_; O['torso_155_kN']=t1; json.dump(O,open(A.HERE/'overload_data.json','w'),indent=1)
