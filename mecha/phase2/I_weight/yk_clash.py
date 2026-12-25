"""Third study: gaps of the swinging yoke (its real surface). 'arm': to package H's boom, cylinders and pins (its solids, layout.py and clash.py) over the whole joint range. 'ctx': swung -42 to +42 deg to the moved cab, the torso of yk_torso.py, hip frame, all leg poses and the roll frame (package C's geo.py, read only). Run: python yk_clash.py arm|ctx <tag>. Writes results_yk_clash.json"""
import os,sys,json,math,pathlib; os.environ['OMP_NUM_THREADS']='1'; sys.dont_write_bytecode=True; import numpy as np
H=pathlib.Path(__file__).resolve().parent; SC=pathlib.Path('/tmp/claude-0/s/358939643665/scratchpad/I/yk'); FN=H/'results_yk_clash.json'; J=json.load(open(FN)) if FN.exists() else {}; what,tag=sys.argv[1:3]; z=np.load(SC/f'{tag}.npz'); X=z['X'].astype(float); F=z['F']
if what=='arm':
    HP=os.environ.get('H_SNAP',str(H.parent/'H_arm_structure')); sys.path.insert(0,HP); sys.argv=['x']; import design as D; D.S=np.array([.45,3.]); import layout as L; import clash as K; import fcl
    for m in (L,K): m.S=D.S
    T=np.concatenate([F[:,[0,3,5]],F[:,[3,1,4]],F[:,[5,4,2]],F[:,[3,4,5]]]); y=fcl.CollisionObject(K.bvh(X,T),fcl.Transform()); lim=json.load(open(pathlib.Path(HP)/'limits.json'))['joint_deg']; R={}
    P=dict(D.POSES); P.update({f'range {b:.0f}/{s:.0f}':tuple(np.radians([b,b+s,b+s+t])) for b in np.linspace(*lim['boom'],23) for s,t in ((lim['stick_to_boom'][0],lim['tool_to_stick'][0]),(lim['stick_to_boom'][1],lim['tool_to_stick'][1]))}); P.update({f'boom {b:.0f}, tool swept':tuple(np.radians([b,b+s,b+s+t])) for b in np.linspace(*lim['boom'],6) for s in np.linspace(*lim['stick_to_boom'],6) for t in np.linspace(*lim['tool_to_stick'],4)})
    for k,q in P.items():
        for n,o in K.objs(q,hose=False).items():
            d=K.gap(y,o); r=R.setdefault(n,[9e9,''])
            if d<r[0]: r[:]=[round(float(d),1),k]
    # lift cylinders away from their own base eyes: yoke surface behind r 0.87 only (at the eye the 120 mm fork leaves 5 mm each side of the 110 mm eye)
    ff=T[(X[T][:,:,0].max(1)<870)]; y2=fcl.CollisionObject(K.bvh(X,ff),fcl.Transform())
    for k,q in P.items():
        for n,o in K.objs(q,hose=False).items():
            if n.startswith('lift cyl'):
                d=K.gap(y2,o); r=R.setdefault(n+', behind the fork',[9e9,''])
                if d<r[0]: r[:]=[round(float(d),1),k]
    J['arm, gap mm']=R; [print(n,r) for n,r in sorted(R.items(),key=lambda t:t[1][0])]
else:
    sys.path.insert(0,str(H.parent/'C_mining_tool/trial_fixed_torso')); sys.argv=['x']; import geo as G; p=np.unique((X/12).round(),axis=0)*12/1e3; R={}; B=G.B
    lo=((-.675,-1.055,2.125),(1.165,1.055,2.4675)); box={'nose above the ear pocket':((.50,-.2995,2.35),(1.165,.2995,2.4675)),'cab with its mounts, from z 2.40':G.BOX['cab, moved'],'cab floor and up, from z 2.55':((-.65,.45,2.55),(1.10,1.85,4.30)),'hip frame deck':((-5.55,-1.05,1.27),(5.05,1.05,2.135)),'tower of the torso':((-.675,-.2995,2.4675),(1.165,.2995,3.2125)),'low torso without its front slots':lo,'person on right walkway':G.BOX['person on right walkway']}
    for a in range(-42,43,3):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); q=np.c_[c*p[:,0]-s*p[:,1]+1.45,s*p[:,0]+c*p[:,1],p[:,2]]; r=np.zeros(len(q))
        for n,b in box.items():
            k=np.ones(len(q),bool)
            if n.startswith('low'): k=~((p[:,2]>2.2)&(p[:,2]<2.34)&(np.hypot(p[:,0],p[:,1])<.62))                       # ears run in the slots; judged below
            d=float(B.dbox(q[k],*b).min()); 
            if d<R.get(n,(9,))[0]: R[n]=(round(d,3),a)
        sl=q[(p[:,2]>2.2)&(p[:,2]<2.34)&(q[:,0]<1.20)]; 
        if len(sl): R['ear in slot: |y| min, max (slot 0.275 to 0.66)']=(round(min(abs(sl[:,1]).min(),R.get('ear in slot: |y| min, max (slot 0.275 to 0.66)',(9,0))[0]),3),round(max(abs(sl[:,1]).max(),R.get('ear in slot: |y| min, max (slot 0.275 to 0.66)',(9,0))[1]),3)); R['ear: furthest back x']=(round(min(sl[:,0].min(),R.get('ear: furthest back x',(9,))[0]),3),a)
        if a%6==0:
            u=q[::4]
            for n,L in (('legs, all poses, yaw to 35 deg',G.LEG35),('roll frame V5',G.TB['V5']),('roll frame D-48',G.TB['D-48'])):
                d=G.capgap(u,r[::4],L)
                if d<R.get(n,(9,))[0]: R[n]=(round(d,3),a)
    J['swept, gap m at deg']=R; [print(n,r) for n,r in R.items()]
FN.write_text(json.dumps(J,indent=1,default=float))
