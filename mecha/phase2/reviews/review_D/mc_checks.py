"""Review D, method check of H repair 1: small sums. 1 crowned sleeves: contact width and pressure (line contact by Hertz), wear depth. 2 lift stub life for higher contact factors, slopes 5 and 9 as in H's pinlife.py, its own two results scaled. 3 wrist pin at 302 kN with my own joint forces. 4 lowest modes of the arm by drum speed. No code of H. Run: python mc_checks.py"""
import math,json; from rc_dyn import *
O={}; Es=2.1e5/2/(1-.09); st=json.load(open(PH/'statics.json'))
for n,J,r,Rc,wd in (('stick elbow','E',75,3000,95),('boom fork','E',75,1000,68),('stick wrist','W',70,3000,105),('hitch wrist','W',70,1000,76),('shoulder','S',80,3000,111)):
    for c in ('M1','M2'): F=st[c][J][0]; w=2e3*F/math.pi/r; b=math.sqrt(4*w*Rc/math.pi/Es); O[f'crown {n} {c}']=dict(force_kN=F,contact_width_mm=round(2*b,1),peak_MPa=round(2*w/math.pi/b),seat_width_mm=wd,wear_for_20mm_flat_mm=round(100/2/Rc,3),wear_that_removes_the_crown_mm=round((wd/2)**2/2/Rc,3))
# stub: H's file gives 3 018 h at 1.5 and 351 h at 2.0
pl=json.load(open(PH/'pinlife.json'))['lift stub damp5']; a,b=pl['part method, contact factor 1.5, life_h'],pl['part method, contact factor 2.0, life_h']; e=math.log(a/b)/math.log(2/1.5); O['lift stub']=dict(slope_between=round(e,1),life_at_1_6=round(a*(1.5/1.6)**e),life_at_2_6_slope_5=round(b*(2/2.6)**5),largest_stress_for_3000h_at_2_0_share=round((b/3000)**(1/e),2))
w=(0,)
for k,q in POS.items():
    o,_=forces(q,302*sph()); w=max(w,(float(o['W'].max()),k))
W=math.pi/32*(140**4-100**4)/140; O['wrist pin 302']=dict(my_force_kN=round(w[0]),pose=w[1],bend_MPa=round(w[0]*1e3*101/W),bend_first_yield_kN=round(302*700/(w[0]*1e3*101/W)),plastic_moment_share=round(w[0]*1e3*101/((140**3-100**3)/6*700),2))
f=np.array([Dyn(POS[k],z=.05).w[:8]/2/math.pi for k in WORK]); m4=(f[:,3].min(),f[:,3].max()); O['fourth mode Hz']=[round(float(x),2) for x in m4]; O['drum speed at which n x speed meets it, rpm']={n:[round(float(x)*60/n) for x in m4] for n in (3,4,5)}
json.dump(O,open(H/'mc_checks.json','w'),indent=1); [print(k,v) for k,v in O.items()]
