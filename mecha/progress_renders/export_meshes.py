"""Collects the current geometry of the machine for progress pictures. Nothing here is a new design: sizes come from the packages.
Real part geometry: legs, yaw brackets (package G), cutting arm (package H), roll frame members (package D). Envelope boxes only: engine, cooler, tanks, cab shape, rake arm, ballast.
Usage: python export_meshes.py OUT.pkl"""
import sys,os,math,pickle,json,pathlib,itertools; sys.dont_write_bytecode=True; os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
P2=pathlib.Path(__file__).resolve().parents[1]/'phase2'; part=sys.argv[2] if len(sys.argv)>2 else 'all'; out=sys.argv[1]
if part=='legs':
    sys.path.insert(0,str(P2/'G_leg_structure')); import clash as K, loads as lo; lo.DROP0=-0.17      # ankle ball stands 0.17 m above the ground (foot plate and socket below it), hip pin 1.70 m
    G=K.bodies(45); res={'groups':{g:{k:(np.asarray(v[0],float),np.asarray(v[1],int)) for k,v in B.items()} for g,B in G.items()},'poses':{}}
    for name,(dx,zf) in {'0 down':(0.,0.),'0 up':(0.,.25),'1 down':(.41,0.),'2 down':(.04,0.),'3 down':(-.41,0.)}.items():      # dx: foot ahead of the yaw axis; foot line 3.40 m, yaw axis 1.45 m from the centre
        R=math.hypot(1.95,dx)-lo.CX*(1 if lo.CX>0 else -1); p=K.lo.pose(np.array([R]),np.array([lo.DROP0-zf]),np.array([1e3]),np.array([0.]),np.array([0.]))
        ok=bool(lo.inside(p)[0]); pl=K.place(p,0); res['poses'][name]=dict(ok=ok,psi=math.atan2(dx,1.95),Lh=float(p['Lh'][0]),Lk=float(p['Lk'][0]),place={k:(np.array(a),np.array(b)) for k,(a,b) in pl.items()},foot=np.array(p['foot'][0]) if 'foot' in p else None,knee=np.array(p['knee'][0]))
        print(name,ok,round(float(p['Lh'][0]),3),round(float(p['Lk'][0]),3),lo.STROKE,res['poses'][name]['foot'])
    res['yaw']={n:{s_:K.yaw_cyl(s_*q['psi']) for s_ in (1,-1)} for n,q in res['poses'].items()}; res['kr']=K.CO['kr']; res['ankle']=(1.515,-.045); pickle.dump(res,open(out,'wb'))
if part=='arm':
    sys.path.insert(0,str(P2/'H_arm_structure')); os.chdir(P2/'H_arm_structure'); import layout as L
    q=json.load(open('poses.json')); res={}
    def ms(s): v,t=s.tessellate(1.5,.12); return np.array([x.toTuple() for x in v])/1e3,np.array(t,int)
    for n in ('high','low','walking'): res[n]={k:ms(s.val() if hasattr(s,'val') else s) for k,s in L.parts(q[n]).items()}; print(n,len(res[n]),max(v[0][:,2].max() for v in res[n].values()))
    T,F=L.context(); res['torso']={k:ms(s) for k,s in T.items()}; res['frame']={'hip frame':ms(F['hip frame'])}; pickle.dump(res,open(out,'wb'))
if part=='roll':
    sys.path.insert(0,str(P2/'D_cockpit_safety')); import roll_frame_fe as R
    N,M=R.model(R.LEV[5]); pickle.dump(dict(N=N,M=M,sec=R.LEV[5]),open(out,'wb')); print(len(M),'members, 5 t level')
