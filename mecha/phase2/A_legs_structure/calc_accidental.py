"""W4D, accidental: a leg is lost suddenly. 1.3 x 373 = 485 kN on one foot, 0.38 sideways, once in the machine's life, then inspection.
Every check in calc_leg.py and calc_frame.py is linear in the foot load, so their nominal W4 results are scaled by 485/373 and tested against SEPARATE accidental limits.
Run after calc_leg.py and calc_frame.py at nominal load. Run: python calc_accidental.py"""
from legforce import *; from design import *
PI=math.pi; S_=N4D/N4; L=json.load(open(H/'results_leg.json')); F=json.load(open(H/'results_frame.json'))['R']
# Accidental limits. Basis: EN 13001 load combination C (exceptional), partial load factor 1.1, and resistance factor 1.1: together 1.21 on yield, elastic, no plastic reserve used. Review B: 1.1 on resistance is not confirmed for this use, and welds need a further reduction; 0.8 is put on every weld and shear figure here (assumption).
# Net sections: EN 1993-1-12, 0.9 fu / 1.25, then / 1.1 for the load. Clause numbers and factors are from knowledge, NOT read at source: TO VERIFY.
gp,gm=1.1,1.1; fy,fu=650.,770.; fyF=590.; fyP=800.
LIM={'plate':fy/gp/gm,'net section':.9*fu/1.25/gp,'weld or web, shear':.8*min(fy/gm,fu/1.25)/gp/math.sqrt(3),'forging':fyF/gp/gm,'forging, shear':fyF/gp/gm/math.sqrt(3),'pin':fyP/gp/gm,'yaw arm pin':700/gp/gm,'bearing':1.5*fy/gp/gm,'bush, static':210.,'ball liner':140.,'plate buckling':1.5/(gp*gm)}
print(f'== W4D: {N4D/1e3:.0f} kN vertical, {T20:.2f} sideways, {S_:.3f} x the static W4\n accidental limits, MPa:',{k:round(v,2) for k,v in LIM.items()})
R=[]
def cls(n):
    if n.startswith('ball neck') : return 'forging'
    if 'torsion where a rib' in n: return 'forging, shear'
    if 'stud root' in n: return 'plate'
    if 'liner' in n: return 'ball liner'
    if 'thrust washer' in n or 'bush pressure' in n: return 'bush, static'
    if 'pin bearing' in n: return 'bearing'
    if 'yaw arm pin' in n: return 'yaw arm pin'
    if 'pin von Mises' in n or n.startswith('kingpin bending'): return 'pin'
    if 'net section' in n or 'hole fully deducted' in n: return 'net section'
    if 'weld' in n or 'shear' in n: return 'weld or web, shear'
    return 'plate'
for src in (L,F):
    for n,v in src.items():
        if not isinstance(v,list) or v[1] is None or v[3]=='G' or 'pressure W4' in n and 'cylinder' in n: continue
        if 'W4' in n or n.startswith(('spine level gait, a further','corner weld, full')):
            c='plate buckling' if v[1]==1 else cls(n); R.append((v[0]*S_/LIM[c],n,v[0]*S_,LIM[c],c))
for n in ('top deck 8 mm between stiffeners at 350 mm: 1.5 x stress / critical','bottom deck 8 mm between stiffeners at 300 mm','side web 8 mm, 850 deep, shear + bending, one mid stiffener','deck stiffener 90 x 8 with 240 mm of deck as a strut, 1.2 m between bulkheads: 1.5 x stress / critical'): R.append((F[n][0]*S_/LIM['plate buckling'],n,F[n][0]*S_,LIM['plate buckling'],'plate buckling'))
# slenderness of the compressed plates not covered above, EN 1993-1-5: fully effective if b/t <= 38.3 sqrt(235/stress) for uniform compression
for n,b,t,key in (('coxa deck, 26 mm',CBW-2*CTW,CTT,'coxa centre body at r=-0.21 m W4'),('coxa cheek, 22 mm (taken as uniform compression)',CH-2*CTT,CTW,'coxa centre body at r=-0.21 m W4'),('femur flange, 18 mm',FB-2*FTW2,FTF2,'femur box W4'),('femur web, 18 mm (uniform, conservative)',.56-2*FTF2,FTW2,'femur box W4'),('tibia flange, 16 mm',.50-2*TTW2,TTF2,'tibia W4')):
    s=L[key][0]*S_*gp*gm; lim=38.3*math.sqrt(235/s); R.append((b/t/lim,'slenderness b/t, '+n,b/t,lim,'slenderness'))
# pin retention: friction of the bush turning on the pin pushes the pin endways; assumed 0.1, end plate with 4 x M20-10.9 a side, tension
fr=.1*L['hip bush pressure W4'][0]*S_*1e6*PIN['hip']['D']*PIN['hip']['Lb']; cap=4*.9*1000e6*245e-6/1.25/gp; R.append((fr/cap,'hip pin end plate, 4 x M20-10.9, endways push of 0.1 x bush load, kN',fr/1e3,cap/1e3,'bolts'))
FF=json.load(open(H/'results_frame_fe.json'))['R']
for n,v in FF.items():
    if n.startswith('W4D') and isinstance(v,list) and v[1]: R.append((v[0]/v[1],'frame shell model, '+n,v[0],v[1],'plate'))
RG=json.load(open(H/'results_slew.json')); rg=[(k,v) for k,v in RG.items() if 'walking' in k]
for k,v in rg: print('   slew ring and bolts, torso x 1.3 at the lean trip (same as the walking case):',k.strip(),round(v[0],2) if isinstance(v,list) else v)
R.sort(reverse=True); 
for u,n,v,l,c in R: print(f' {u:5.2f}  {v:7.1f} of {l:6.1f}  [{c}]  {n[:120]}  {"OK" if u<=1 else "FAIL"}')
p=grid(N4D,T20,DZ4)[0]; hp,kp=[L[f'{c} cylinder pressure W4'][0]*S_ for c in ('hip','knee')]; one=350/max(hp,kp)*N4D/1e3
print(f'\n cylinders if locked in the worst pose of the full envelope: hip {hp:.0f} bar, knee {kp:.0f} bar. Reliefs open at 332-350 bar, so there the leg starts to sink at about {332/350*one:.0f}-{one:.0f} kN (B: sinks 1 mm in the poses the gait uses, does not hold at the worst reach). The structure is checked at the full 485 in every pose, as if locked.')
print(f' ground pressure under the foot {N4D/FA/1e3:.0f} kPa (once)'); mb=max(x for x in R if x[4]=='plate'); print(f' highest plate stress {mb[2]:.0f} MPa ({mb[1][:60]}). Leg figures are section stresses, not local peaks: the shell models of package G replace them for tibia, coxa and brackets')
print(f' governs: {R[0][1]} at {R[0][0]*100:.0f} % of its accidental limit'); print('\nFAILS:',[x[1] for x in R if x[0]>1])
json.dump({'limits':LIM,'utilisation':{n:[u,v,l,c] for u,n,v,l,c in R},'hip bar if locked':hp,'knee bar if locked':kp,'foot load at relief, kN':one},open(H/'results_accidental.json','w'),indent=1)
