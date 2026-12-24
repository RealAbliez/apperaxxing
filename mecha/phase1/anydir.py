"""C4b with a full-magnitude tool force in ANY direction in space (30 deg grid of azimuth and elevation), feet only, 10 deg slope in 45 deg steps.
Every case is solved with yaw. Run: anydir.py LC1|LC2 <cut points>"""
import sys,yaml,pathlib,math,numpy as np; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H/'common')); import firstpass as f
c=yaml.safe_load(open(H/'concepts/C4b_octopod_ek160/concept.yaml')); lc,step,pick=sys.argv[1],30,sys.argv[2:]
F=f.working_force_kN(c['tool']) if lc=='LC1' else c['tool']['max_cutting_force_kN']; F*=1.25e3; pts=[x['foot'] for x in c['legs']]; h=f.hull(pts); th=math.radians(10); mu=f.S['mu_mine']['value']; best=[99,99]
for cn,p in c['tool']['cut_points'].items():
    if pick and cn not in pick: continue
    cg=f.cog_slewed(c,f.heading(c,p)); W=sum(i['kg'] for i in c['masses'])*1.15*9.81; p=np.array(p,float)
    for el in range(-90,91,step):
        for az in range(0,360,step if abs(el)<90 else 360):
            v=F*np.array([math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))])
            for A,B in zip(h,np.roll(h,-1,0)):
                A3=np.array([*A,0.]); t=np.array([*(B-A),0.]); t/=np.linalg.norm(t); r=cg-A3; q=np.cross(t,r); mg=W*(math.sin(th)*math.hypot(q[0],q[1])-math.cos(th)*q[2]); mf=np.cross(p-A3,v)@t
                if mf>0 and -mg/mf<best[0]: best[0]=-mg/mf; tc=(cn,az,el)
            for s in range(0,360,45):
                g=W*np.array([math.sin(th)*math.cos(math.radians(s)),math.sin(th)*math.sin(math.radians(s)),-math.cos(th)]); R=g+v; N=-R[2]; Mo=np.cross(cg,g)+np.cross(p,v); qq=np.array([Mo[1],-Mo[0]])/N
                if f.margin(pts,qq)<=0: continue
                cap=mu*f.loads(pts,qq,N)
                x=f.slide_fos(np.array(pts,float),cap,R[:2],Mo[2])
                if x<best[1]: best[1]=x; sc=(cn,az,el,s)
print(lc,'tipping',round(best[0],3),tc,'sliding',round(best[1],3),sc)
