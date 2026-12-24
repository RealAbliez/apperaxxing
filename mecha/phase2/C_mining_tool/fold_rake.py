"""Package C, information only: could a rake folded out from the cutter flange clear the footholds (R20)? Package H's boom and stick in their joint range, a straight rake of length L from the wrist to a 1.8 m blade, every slew within +/-40 deg.
Gaps to front legs at the nominal stance, hip frame and ground as in arm.py; the cutter is taken as folded up and away, which is not checked. Writes fold_rake_data.json. Run: python fold_rake.py (1 min)"""
import json,math,numpy as np
import arm as A, brace_park as B
rd=math.radians; J=json.load(open(A.HERE.parent/'H_arm_structure/limits.json'))['joint_deg']; TG=json.load(open(A.HERE/'brace_data.json'))['reach']; O={}
Q=[(rd(a),rd(a+b)) for a in np.arange(J['boom'][0],J['boom'][1]+.1,3) for b in np.arange(J['stick_to_boom'][0],J['stick_to_boom'][1]+.1,4)]
for L in (1.9,2.3,2.8,3.3):
    r={}
    for n,v in TG.items():
        t=np.array(v['xy'])-[1.,0]; best=(-9,)
        for off in (-.6,-.3,0,.3,.6):             # blade need not be centred on the target: it is 1.8 m wide
            psi=math.atan2(t[1],t[0])+off/np.hypot(*t); R_=np.hypot(*t); 
            if abs(psi)>rd(40): continue
            for q1,q2 in Q:
                E=A.S+A.L1*A.u(q1); W=E+A.L2*A.u(q2); d=np.hypot(R_-W[0],W[1]-.05)
                if abs(d-L)>.08 or W[1]<.5: continue
                w=lambda p,y:np.array([1+p[0]*math.cos(psi)-y*math.sin(psi),p[0]*math.sin(psi)+y*math.cos(psi),p[1]]); P=np.vstack([A.seg(w(a,y),w(b,y),n_) for a,b,h,n_ in ((A.S,E,.30,12),(E,W,.29,8)) for y in (-h+.1,h-.1)]); hd=np.r_[np.full(24,.40),np.full(16,.37)]; k=A.seg(w(W,0),w(np.array([R_,.05]),0),14); bl=np.array([w(np.array([R_,.45]),y) for y in np.linspace(-.85,.85,12)]); P=np.vstack([P,k,bl]); hd=np.r_[hd,np.full(14,.18),np.full(12,.08)]
                g=min(min(float((A.dseg(P,a,b)-q-hd).min()) for a,b,q in B.STD[:]),float((B.dbox(P[12:],(-5.55,-1.05,1.27),(5.05,1.05,2.13))-hd[12:]).min()))
                if g>best[0]: best=(round(g,2),round(math.degrees(psi)),round(math.degrees(q1)),round(math.degrees(q2)))
        r[n]=best
    O[str(L)]=r; print(f'rake {L} m from the wrist, best gap in m (-9: out of reach):',{n:float(b[0]) for n,b in r.items()},flush=True)
json.dump(O,open(A.HERE/'fold_rake_data.json','w'),indent=1)
