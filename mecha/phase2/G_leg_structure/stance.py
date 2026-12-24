"""Ankle height question: this package's geometry has the ball centre 1.80 m from the knee pin and 0.150 m above the underside of the sole (cleats not counted). Compares the standing pose with the ankle 1.70, 1.55 and 1.53 m below the hip pin. Run: python stance.py"""
import json,eyes; from design import *; import loads as lo; from loads import *
A1=2*AR(LK['hip']['bore']/1e3); A2=AR(LK['knee']['bore']/1e3); hp=lambda F,A,d:np.where(F>0,F/A,-F/(A-d))/1e5; ah=2*AR(LK['hip']['rod']/1e3); ak=AR(LK['knee']['rod']/1e3); out={}
def row(p):
    eyes.CS['T']=p; f=eyes.forces('T'); return dict(hip_pin_total_kN=round(np.linalg.norm(p['hippin'],axis=1).max()/1e3),knee_pin_total_kN=round(np.linalg.norm(p['kneepin'],axis=1).max()/1e3),hip_cylinder_each_kN=round(abs(p['Fh']).max()/2e3),knee_cylinder_kN=round(abs(p['Fk']).max()/1e3),kingpin_kN=round(f['king']/1e3),hip_bar=round(float(hp(p['Fh'],A1,ah).max())),knee_bar=round(float(hp(p['Fk'],A2,ak).max())),hip_length_m=round(float(p['Lh'][0]),3),knee_length_m=round(float(p['Lk'][0]),3))
for r in (1.5,1.67):
    for c,N,k in (('W1',lo.N1,lo.KH),('W4',lo.N4,lo.T20)):
        for z in (1.70,1.55,1.53): out[f'{c}, reach {r}, ankle {z:.2f} m below hip pin']=q=row(pose(np.full(24,r),z-Hh,N,k*N*np.cos(ANG),k*N*np.sin(ANG))); print(c,r,z,q)
# the whole released W4 set moved up by 0.15 m, same foot positions and directions
W=lo.cases()['W4']; n=lambda dz:(lambda z:(lambda p:(lambda ok:(sub(p,ok),float(ok.mean())))(inside(p)&(p['Fh']/A1/1e5<=lo.BARKN*lo.N4/1e3)))(pose(W['reach'],z-Hh,lo.N4,W['F'][:,0],W['F'][:,1])))(W['drop']+Hh-dz)
for dz in (0,.15): p,s=n(dz); out[f'W4 released set, all feet {dz:.2f} m nearer the hip']=q=row(p)|dict(share_reachable=round(s,3)); q.pop('hip_length_m'); q.pop('knee_length_m'); print(dz,q)
json.dump(out,open(HERE/'results_stance.json','w'),indent=1)
