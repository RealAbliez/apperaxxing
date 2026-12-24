"""Does the outer roll frame (roll_frame_fe.py) clear everything? Distances between its tubes and: legs over package E's released poses and yaw +/-35 deg, torso, cab and arm at slew +/-40 deg in every arm position,
package A's equipment boxes (assumed sizes), walkways, ladders and a person on the escape route. Then what the operator and cameras lose (visibility.py with the frame added). Writes roll_frame_fit.json. About 60 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,math,json,csv,io,contextlib,pathlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/'common'),str(H.parent/'C_mining_tool'),str(H)]
import roll_frame_fe as F
with contextlib.redirect_stdout(io.StringIO()): import arm as AR
from machine import M; C=M(); AX=np.array(C['slew']['axis']); rd=math.radians; O={}
LV_=next((int(a[2:]) for a in sys.argv if a.startswith('t=')),F.CHOSEN); SEC=F.LEV[LV_]; N,MB=F.model(SEC); T=[(a+'-'+b,np.array(N[a],float),np.array(N[b],float),SEC[g][0]/2e3*1.2) for a,b,g in MB]      # tube as a round bar 1.2 x half width (corners need 1.41 only on the diagonal)
SM=[(n,a+np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/.05)))[:,None]*(b-a),r) for n,a,b,r in T]; PT=np.vstack([p for _,p,_ in SM]); PR=np.concatenate([np.full(len(p),r) for _,p,r in SM]); PN=np.concatenate([[n]*len(p) for n,p,_ in SM])
def dbox(p,lo,hi): return np.linalg.norm(np.maximum(np.maximum(np.array(lo)-p,p-np.array(hi)),0),axis=1)
def dseg(p,a,b): d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def rec(k,g,st=''):
    i=int(np.argmin(g)); g_=float(g[i]); 
    if k not in O or g_<O[k][0]: O[k]=[round(g_,3),str(PN[i]),st]
# legs: capsules hip-knee, knee-foot, hip cylinders, foot disc; tibia head above the knee
g=C['leg_geometry']; A,B=g['femur_m'],g['tibia_m']; P=[(float(q['reach_m']),float(q['ankle_below_hip_m'])) for q in csv.DictReader(open(H.parent/'E_controls_sensors/pose_envelope_poses.csv'))]; P=sorted({(round(r,1),round(h,1)) for r,h in P})+[(r,h) for r in (1.0,1.5,2.0) for h in (.77,1.1)]
for l in C['legs']:
    x,y=l['foot']; s=1 if y>0 else -1
    for r,h in P:
        D=math.hypot(r,h)
        if D>=A+B or D<=abs(A-B): continue
        th=math.atan2(-h,r)+math.acos((A*A+D*D-B*B)/(2*A*D)); 
        if th>rd(31): continue
        for yaw in range(-35,36,7):
            w=np.array([math.sin(rd(yaw)),s*math.cos(rd(yaw)),0]); y0=np.array([x,s*1.45,1.7]); hp=y0+.45*w; kn=hp+A*(math.cos(th)*w+[0,0,math.sin(th)]); ft=hp+r*w-[0,0,h]; bc=hp+.25*w+[0,0,.54]; lg=hp+1.6*(math.cos(th)*w+[0,0,math.sin(th)]); up=kn+(kn-ft)/np.linalg.norm(kn-ft)*.16
            for a,b,q,n in ((hp,kn,.36,'femur'),(kn,ft,.30,'tibia'),(up,kn,.34,'knee'),(bc,lg,.47,'hip cylinders'),(y0,hp,.45,'coxa')): rec('legs: '+n,dseg(PT,a,b)-PR-q*(1 if n!='hip cylinders' else 1),f"{l['id']} reach {r}, height {h}, yaw {yaw}")
# slewing parts: turn the frame points back into the torso's axes
q=[]; R_=dict(lift=(1.626,2.682),stick=(2.216,3.334))
for a in np.arange(-60,111,6.):
    L=AR.ln(AR.lift(rd(a)))
    if not R_['lift'][0]<=L<=R_['lift'][1]: continue
    for b in np.arange(-150,120,8.):
        L=AR.ln(AR.stick(rd(a),rd(b)))
        if L is not None and R_['stick'][0]<=L<=R_['stick'][1]: q+=[(rd(a),rd(b),rd(b+t)) for t in (-56,-30,-9)]
AB=[AR.body3(k,0.) for k in q]; AB=[b for b in AB if b['drum'][0][:,2].min()>0]; AP=np.unique(np.round(np.vstack([np.c_[p,np.full(len(p),h)] for b in AB for p,h in b.values()]),1),axis=0)
for psi in range(-40,41,5):
    d=PT.copy(); c,s=math.cos(rd(psi)),math.sin(rd(psi)); u=PT[:,:2]-AX; d[:,0]=AX[0]+c*u[:,0]+s*u[:,1]; d[:,1]=AX[1]-s*u[:,0]+c*u[:,1]
    rec('cab, slew +/-40',dbox(d,(0,.45,2.97),(1.75,1.85,4.80))-PR,f'slew {psi}'); rec('torso, slew +/-40',np.minimum(dbox(d,(-.30,-1.1,2.29),(2.3,1.1,2.97)),dbox(d,(-.30,-1.1,2.29),(2.3,.40,3.55)))-PR,f'slew {psi}'); rec('rear step',dbox(d,(-.62,.20,2.59),(-.30,.80,2.68))-PR,f'slew {psi}'); rec('rear cab door leaf, any opening',dbox(d,(-.60,.45,2.97),(0,1.10,4.30))-PR,f'slew {psi}'); rec('person on the ledge, 0.55 x 1.9 m tall',dbox(d,(-.55,.45,2.68),(0,1.10,4.60))-PR,f'slew {psi}')
    rec('rake arm (raised or lowered)',dbox(d,(1.75,-1.50,1.0),(4.6,-.90,3.6))-PR,f'slew {psi}')
    near=(np.abs(AP[:,None,:3]-d[None,::4,:]).max(2)<1.2); m=np.full(len(d[::4]),9.)
    for j in np.where(near.any(0))[0]: k=near[:,j]; m[j]=(np.linalg.norm(AP[k,:3]-d[::4][j],axis=1)-AP[k,3]-.15).min()-PR[::4][j]
    i=int(np.argmin(m)); K='boom, stick and cutter, every position'; 
    if K not in O or m[i]<O[K][0]: O[K]=[round(float(m[i]),3),str(PN[::4][i]),f'slew {psi}']
# package A's equipment boxes on the hip frame, as moved by the request in the report
EQ={'cooler':((-4.05,-1,2.18),(-3.55,1,4.0)),'engine':((-3.5,-.5,2.18),(-2.25,.5,3.4)),'aftertreatment':((-3.45,.55,2.18),(-2.35,1,3.0)),'pumps':((-2.22,-.55,2.18),(-1.88,.55,2.9)),'fuel and oil tanks (front face moved from x -1.18 to -1.31)':((-1.85,-1,2.18),(-1.31,1,3.28)),'valve cover (rear edge moved from x -1.15 to -1.01)':((-1.01,-1.05,2.16),(-.55,1.05,2.40)),
 'accumulators at the rear':((-5.5,-.97,2.18),(-4.12,.97,2.46)),'left walkway':((-.80,1.07,2.1),(.40,1.72,2.13)),'right walkway':((-.80,-1.72,2.1),(.05,-1.07,2.13)),
 'person on the left walkway, 0.67 x 1.9 m tall':((-.80,1.07,2.13),(.40,1.72,4.03)),'person on the right walkway':((-.80,-1.72,2.13),(.05,-1.07,4.03)),'person on the left ladder, 0.75 m deep':((-.65,1.72,0),(.10,2.47,4.03)),'person on the right ladder':((-.65,-2.47,0),(.10,-1.72,4.03)),'way from the rear step to the walkways, 1.9 m tall':((-1.02,-1.05,2.40),(-.50,1.05,4.35))}
for k,(lo,hi) in EQ.items(): rec(k,dbox(PT,lo,hi)-PR)
O={k:O[k] for k in O}; [print(f'{k:62s} {v[0]:6.3f} m   nearest tube {v[1]:8s} {v[2]}') for k,v in O.items()]
if '--novis' not in sys.argv:
    import visibility as V; sc0=V.scene; bars=[V.cap(a,b,r/1.2*1.1,False,'roll frame') for _,a,b,r in T]; res={}
    for nm,on in (('before',0),('with roll frame',1)):
        V.scene=(lambda p,direct=True:sc0(p,direct)+bars) if on else sc0
        with contextlib.redirect_stdout(io.StringIO()): r=V.run()
        res[nm]=r
    def flat(d,p=''): return {k:v for a,b in d.items() for k,v in (flat(b,p+a+'/').items() if isinstance(b,dict) else [(p+a,b)])}
    a,b=flat(res['before']),flat(res['with roll frame']); O['view']={k:[a[k],b[k]] for k in a if isinstance(a[k],(int,float)) and abs(a[k]-b[k])>.004}; [print('view',k,v) for k,v in O['view'].items()]
json.dump(O,open(H/'roll_frame_fit.json','w'),indent=1)
