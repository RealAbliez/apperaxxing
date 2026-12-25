"""Review B, recheck 1: yaw cylinder pressure with the true lever arm at the yaw angle that belongs to the foot position (0.32 m is right only at yaw 0). Run: python g_yaw.py"""
import json,math,numpy as np,g_loads as L,g_fatigue as F; from g_coxa import yawf; from g_fe import H
O={}
def P(p,psi): return float(yawf(p,psi)[5].max())
one=L.leg(1.5,1.7,0.,100e3,2e5); O['lever loss']={d:round(P(one,math.radians(d))/P(one,0.),3) for d in(0,10,16,23,30,35)}
for m in(76.5e3,85e3):
    t={0:[0,0],10:[0,0],25:[0,0]}
    for w,sl,dz,leg,R,b in F.cycles(('L1','L2','L3','L4'),m,12):
        for r in R:
            p=L.leg(*r[:4],max(r[4],0.)); a,c=1.3*P(p,0.),1.3*P(p,r[5]); 
            if c>t[sl][1]: t[sl]=[round(a),round(c),round(math.degrees(r[5])),leg]
    O[f'gait, x1.3, {m/1e3:g} t: bar at yaw 0, at true yaw, yaw deg, leg']=t
Z=np.load(H.parents[1]/'G_leg_structure/poses_released.npz'); Q=np.concatenate([Z[k] for k in Z if k.endswith('lost') and 'recovery' not in k]).astype(float); p=L.leg(*Q[:,:2].T,Q[:,3]*1e3,Q[:,4]*1e3,Q[:,2]*1e3); O['released poses, one more leg lost, own loads, yaw 0']=round(P(p,0.)); O['same at 23 deg']=round(P(p,math.radians(23)))
print(json.dumps(O,indent=1)); json.dump(O,open(H/'g_yaw.json','w'),indent=1)
