"""Every saving in kg (low, likely, high), what it rests on, and the machine totals. Low = what I would count today. Reads results_now, results_cyl_pins, results_tibia. Writes results_ledger.json. Run: python ledger.py"""
import json,pathlib; H=pathlib.Path(__file__).resolve().parent; J=lambda n:json.load(open(H/n)); N=J('results_now.json'); C=J('results_cyl_pins.json'); T=J('results_tibia.json'); it=N['items']; g=lambda s:next(v for k,v in it.items() if k.startswith(s))
tib=T['A, package G']['kg']-T['B fixed design']['56 mm']['kg']-6      # 6 kg of machined ribs
fr=json.load(open(H.parent/'A_legs_structure/results_frame_fe.json'))['plates_kg']; box=sum(fr[k] for k in ('top deck','bottom deck','side web')); w=C['total']['wound']; gd=120      # guard sleeves on 40 barrels, 3 kg each
L=[ # name, group, low, likely, high, basis
 ('Bored piston rods, 40 leg cylinders','legs',.85*C['total']['hollow'],C['total']['hollow'],C['total']['hollow'],'calculated'),
 ('Carbon-wound barrels, 40 leg cylinders, less 120 kg of guards','legs',w[0]-gd,w[1]-gd,w[2]-gd,'calculated on a maker figure (excerpt)'),
 ('Tibia: two machined half shells','legs',.5*8*tib,8*tib,8*40.,'finite elements'),
 ('Femur and coxa by the same method','legs',0,8*.5*.05*(540+707),8*.05*(540+707),'scaled from the tibia, not modelled'),
 ('Titanium cylinder pins (not the bearing pins)','legs',0,C['pins']['titanium_saves_cylinder_pins_only'],C['pins']['titanium_saves_all_8_legs'],'calculated; needs a fatigue test'),
 ('Foot sole 16 mm, 500 HB, instead of 20 mm','legs',0,8*94.2*.2,8*94.2*.2,'calculated; wear life open'),
 ('Same cylinder methods on arm and slew','arm',150,.86*C['arm and slew']['saves'],1.1*C['arm and slew']['saves'],'scaled'),
 ('Roll frame in S960, 4.2 t','roll frame',500,5272-4181,5272-4181,'finite elements and 288 rolls'),
 ('Spine decks and webs 8 mm between the bays instead of 10','frame',0,.2*box*.75,.2*box,'hand check; A must rerun'),
 ('Slew catcher hook in four segments, lip cut to match','frame',0,240,400,'estimate'),
 ('Frame covers, steps, power rails in 6082-T6','frame',60,150,240,'estimate, half of 480 kg at best'),
 ('Cab frame wall 10 mm instead of 12.5','cab',200,203,203,"package D's own run"),
 ('Weaker cab frame: 15 % less force into cab beams and catcher','torso',0,200,300,'estimate'),
 ('Tanks in 5083 aluminium, oil tank 100 l smaller','power',150,260,300,'estimate; air-release test'),
 ('Guards, walkways, gates in 6082 and composite','access',80,160,250,'estimate'),
 ('Dust water 350 l, filled twice a shift','access',0,350,350,'exact; changes D-12'),
 ('Rake arm slimmed: tapered S690 boxes, lighter blade','rake arm',350,537,650,'estimate')]
FOLD=('Rake arm removed; folding rake of 650 kg on the cutter flange','rake arm',1800,2436,2436,'estimate; replaces the line above; client decision')
live=N['live']; brief=N['brief']; tot=[sum(r[i] for r in L) for i in (2,3,4)]; tf=[t-L[-1][i]+FOLD[i] for t,i in zip(tot,(2,3,4))]; O=dict(rows=[dict(name=r[0],group=r[1],low=round(r[2]),likely=round(r[3]),high=round(r[4]),basis=r[5]) for r in L+[FOLD]],saved_two_arms=[round(x) for x in tot],saved_folding_rake=[round(x) for x in tf])
O['totals_t']={b:{'before':round(v/1e3,1),'two arms (low, likely, high saving)':[round((v-x)/1e3,1) for x in tot],'folding rake':[round((v-x)/1e3,1) for x in tf]} for b,v in (('live package files',live),("lead's 84 t list",brief))}
base=dict(legs=g('eight legs, structure')[0]+g('eight legs, cyl')[0],frame=g('hip frame')[0],torso=g('torso')[0],power=g('power')[0],cutter=3650,arm=g('arm without')[0],slew=1612,cab=2600,access=1500,electrics=580,fasteners=445,water=700,fuel_l=470); base['rake arm']=2658; base['roll frame']=g('roll frame')[0]
def state(lines,k=3,fold=False):
    s=dict(base)
    for r in lines: s[r[1]]-=r[k]
    s['water']=700-350*any('Dust water' in r[0] for r in lines)
    if fold: s['rake arm']=0; s['torso']-=428; s['fold rake']=650
    return s
def brief_(s): s=dict(s); s['frame']-=it['hip frame with bays (A, live file)'][0]-it['hip frame with bays (A, live file)'][1]; s['torso']-=it['torso frame (A, live file)'][0]-it['torso frame (A, live file)'][1]; s['arm']+=it['arm without cutter (H bill of materials)'][1]-it['arm without cutter (H bill of materials)'][0]; return s
O['states']={'today, live files':base,"folding rake, likely, on the lead's list":brief_(state(L[:-1],fold=True)),'package, two arms, likely':state(L),'package, folding rake, likely':state(L[:-1],fold=True)}; json.dump(O,open(H/'results_ledger.json','w'),indent=1)
for r in O['rows']: print(f"{r['name']:68s} {r['low']:6d} {r['likely']:6d} {r['high']:6d}  {r['basis']}")
print('saved',O['saved_two_arms'],O['saved_folding_rake']); print(json.dumps(O['totals_t'],indent=1)); [print(k,round(sum(v for a,v in s.items() if a not in ('water','fuel_l')))) for k,s in O['states'].items()]
