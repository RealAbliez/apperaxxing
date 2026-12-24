"""Lighter cylinders and pins. Cylinder mass by the project's common rule (legmodel.cyl_mass): barrel OD 1.2 x bore, solid rod, end fittings 90 kg (bore/200)^1.8. Pins from package A design.py. Writes results_cyl_pins.json"""
import json,math,sys,pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; P=H.parent; sys.path[:0]=[str(P/'common')]; from legmodel import cyl_mass; R=7850; pi=math.pi; O={}
ar=lambda a,b=0.: pi/4*(a*a-b*b)
CY=dict(hip=(16,190,130,.59,90),knee=(8,220,160,.64,115),yaw=(16,160,110,.42,75))      # number, bore, rod, stroke m, new bore of the rod
print('per cylinder kg: now / barrel, rod, ends / hollow rod saves / carbon-wound barrel saves (30, 45, 60 % of barrel, Liebherr brochure excerpt)')
TH=TB=T0=0; oil=0
for n,(q,b,r,s,rb) in CY.items():
    B,D,d=b/1e3,r/1e3,rb/1e3; bar=R*ar(1.2*B,B)*(s+.12); rod=R*ar(D)*(s+.20); end=90*(b/200)**1.8; hol=R*ar(d)*(s+.20-.14); F=350e5*ar(B); sg=F/ar(D,d)/1e6; I=pi/64*(D**4-d**4); Pe=pi**2*210e9*I/(2*s+.55)**2
    wall=(D-d)/2; O[n]=dict(n=q,kg_now=round(bar+rod+end,1),barrel=round(bar,1),rod=round(rod,1),ends=round(end,1),hollow_saves=round(hol,1),rod_stress_at_relief_MPa=round(sg),buckling_factor=round(Pe/F,1),wall_mm=1e3*wall,wound_saves=[round(k*bar,1) for k in (.30,.45,.60)],share_of_cylinder=[round(k*bar/(bar+rod+end),2) for k in (.30,.45,.60)]); TH+=q*hol; TB+=q*.45*bar; T0+=q*(bar+rod+end); print(n,O[n])
print(f'all 40 leg cylinders {T0:.0f} kg; hollow rods save {TH:.0f}; wound barrels save {TB/.45*.3:.0f} / {TB:.0f} / {TB/.45*.6:.0f}; together {TH+TB:.0f} kg = {100*(TH+TB)/T0:.0f} %'); O['total']=dict(now=round(T0),hollow=round(TH),wound=[round(TB/.45*k) for k in (.3,.45,.6)])
arm=2*374+700+293+2*150; O['arm and slew']=dict(now=arm,saves=round(.18*arm)); print('arm and slew cylinders',arm,'kg, same methods at 18 % (scaled):',round(.18*arm))
# barrel stiffness: oil column + wall. steel wall 0.1 bore against half steel, half carbon hoop windings (hoop modulus 130 GPa, assumed)
for nm,Et in (('steel barrel',210e9*.1),('wound barrel, half the wall steel, rest carbon',210e9*.05+130e9*.05)): K=1/(1/1.2e9+1/(Et)); print(f'{nm}: oil and wall stiffness {K/1e9:.2f} GPa')
# pins
sys.path.insert(0,str(P/'A_legs_structure')); import design as A; q=dict(hip=1,knee=1,hiplug=1,hipbase=2,kneebase=1,kneelug=1,king=2,yawarm=2); fat=('hiplug','hipbase','kneebase','kneelug','yawarm'); tot=lug=0
for n,k in q.items(): p=A.PIN[n]; m=k*R*ar(p['D'],p['d'])*p['L']; tot+=m; lug+=m*(n in fat); print(f"{n}: {k} x {1e3*p['D']:.0f}/{1e3*p['d']:.0f} x {1e3*p['L']:.0f}, {m:.1f} kg")
f=1-4430/7850; O['pins']=dict(per_leg_steel=round(tot,1),cylinder_pins=round(lug,1),titanium_saves_all_8_legs=round(8*f*tot),titanium_saves_cylinder_pins_only=round(8*f*lug)); print(O['pins'])
D,d=.160,.100; q_=992e3/110; Rm=(D+d)/4*1e3; t=(D-d)/2*1e3
for D,d in ((160,100),(170,120)): Rm=(D+d)/4; t=(D-d)/2; print(f'hip-lug pin {D}/{d}: bending factor {(D**4-d**4)/D/((160**4-100**4)/160):.2f}, area factor {(D*D-d*d)/(160**2-100**2):.2f}, wall bending from the cylinder eye, about 0.06 q R: {6*.06*q_*Rm/t**2:.0f} MPa')
json.dump(O,open(H/'results_cyl_pins.json','w'),indent=1)
