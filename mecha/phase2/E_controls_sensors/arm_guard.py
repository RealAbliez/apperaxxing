"""Package E, SF21: the cutting arm may not touch legs or hip frame (CR-D18). How far the arm runs on after the trip, how big the trip gap must be, and whether released cutting poses keep clear of it.
Arm bodies, front legs and frame nose are package C's (arm.py, read only). Writes arm_guard_results.json. About 20 s"""
import sys,io,json,math,pathlib,contextlib,time,numpy as np; sys.dont_write_bytecode=True; t0=time.time(); HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'C_mining_tool'))
with contextlib.redirect_stdout(io.StringIO()): import limiter as L; A=L.A
O={}; TM=.081      # s: sensor 10, supervisor 15, output 1, pilot 15, arm holding valve seat 40 (calc.py section 8). AV1 and AV2 shut faster, 65 ms
VF,VS=.80,.20      # m/s: fastest drum speed in positioning (package D, 400 l/min), and the slow speed inside 0.5 m
SL=10.; RS=6.2     # deg/s slew, ASSUMED; m, drum tip from the waist axis
E_=sum(x**2 for x in (math.radians(.25)*5.3,math.radians(.25)*RS,.03,.02))**.5      # 1 sd: boom group angles, slew angle, leg position, body shape, m
OS=.02             # m, swing of the arm on its oil after the stop, ASSUMED
for n,v in (('slow zone works, 0.2 m/s',VS),('gait computer ignores the slow zone, 0.8 m/s',VF),('slew at 10 deg/s',math.radians(SL)*RS),('both together',math.hypot(VF,math.radians(SL)*RS))): O[n]={'run-on m':round(v*TM+OS,3),'trip gap for 0.05 m left, 3 sd error, m':round(v*TM+OS+3*E_+.05,2)}
O['error 1 sd m']=round(E_,3); O['gap rule']='stop when gap < 0.20 m + 0.10 s x closing speed (own angles); never less than 0.20'; O['left at 0.8 m/s, m']=round(.20+.10*VF-VF*TM-OS,2); O['left at 0.8 m/s with 3 sd error, m']=round(.20+.10*VF-VF*TM-OS-3*E_,2)
O['worst: both together, 3 sd error, left m']=round(.20+.10*math.hypot(VF,math.radians(SL)*RS)-math.hypot(VF,math.radians(SL)*RS)*TM-OS-3*E_,2)
def best(x,z,psi):
    """largest gap to legs and frame over all tool angles that reach the point, keep the cab clear and stay above ground (package C's limits)"""
    m=-1.
    for b in np.arange(-95,61,2.5):
        q=A.ik(x,z,b)
        if q is None or not A.REL[0]<=math.degrees(q[2]-q[1])<=A.REL[1] or A.arms(q) is None: continue
        g=A.clearance(q,psi)
        if g['cab']>.05: m=max(m,min(g['legs'],g['frame']))
    return m
RZ=L.GR; O[f'share of {len(RZ)} drum positions (radius 4.4-5.32 m, height 0.4-6 m) that can be cut with a gap of 0.10 / 0.20 / 0.25 m, by slew deg']={psi:[round(float(np.mean([x>=y for x in c])),2) for y in (.10,.20,.25)] for psi in (0,10,20,30,40) for c in [[best(x,z,math.radians(psi)) for x,z in RZ]]}
json.dump(O,open(HERE/'arm_guard_results.json','w'),indent=1); [print(k,':',v) for k,v in O.items()]; print('time',round(time.time()-t0,1))
