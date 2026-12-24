"""Review B: hip-frame box by cutting it at x and summing the forces in front of the cut (own statics; feet loads by least squares, equal foot stiffness; no beam solver). Also: coxa against yaw bracket, clearances under and behind the torso, roof plate."""
import yaml,numpy as np,math,itertools,json,pathlib; H=pathlib.Path(__file__).resolve().parent; import own_leg as ol
C=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml'))['machine']; m=np.array([i['kg'] for i in C['masses']],float); x=np.array([i.get('pos_walk',i['pos']) for i in C['masses']],float); m*=C['max_mass_kg']/m.sum(); W=m.sum()*9.81; O={}
feet=np.array([[*l['foot'],0.] for l in C['legs']]); Zc=1.70; b,h,t=2.10,.86,.008
A=.75*b*2*t+2*h*t; Iy=.75*b*t*h*h/2+2*t*h**3/12; Iz=2*t*b**3/12+2*h*t*(b/2)**2; A0=(b-t)*(h-t)
def run(ns,lean,dirs,sc=1.):
    best=(0,)
    for S in itertools.combinations(range(8),ns):
        F=feet[list(S)]
        for a in dirs:
            g=np.array([math.sin(lean)*math.cos(a),math.sin(lean)*math.sin(a),-math.cos(lean)]); G=m[:,None]*9.81*g; R=G.sum(0); M=np.cross(x,G).sum(0)
            K=np.vstack([np.ones(ns),F[:,1],-F[:,0]]); N=np.linalg.lstsq(K,-np.array([R[2],M[0],M[1]]),rcond=None)[0]
            if N.min()<0 : continue
            P=np.c_[-R[0]*N/N.sum(),-R[1]*N/N.sum(),N]; d=F[:,:2]-F[:,:2].mean(0); mz=-(M[2]+(F[:,0]*P[:,1]-F[:,1]*P[:,0]).sum()); P[:,:2]+=mz/(d**2).sum()*np.c_[-d[:,1],d[:,0]]
            for xc in np.arange(-4.9,4.8,.1):
                f=np.vstack([P[F[:,0]>xc],G[x[:,0]>xc]]); p=np.vstack([F[F[:,0]>xc],x[x[:,0]>xc]])-[xc,0,Zc]
                if len(f)==0: continue
                V=f.sum(0); Q=np.cross(p,f).sum(0); s=abs(V[0])/A+abs(Q[1])*(h/2)/Iy+abs(Q[2])*(b/2)/Iz; tau=abs(Q[0])/(2*A0*t)+max(abs(V[2])/(2*h*t),abs(V[1])/(2*b*t)); v=math.sqrt(s*s+3*tau*tau)/1e6*sc
                if v>best[0]: best=(v,S,round(float(xc),1),round(N.max()/1e3),round(Q[0]/1e3),round(Q[1]/1e3))
    return best
D=np.radians(np.arange(0,360,45))
for nm,ns,ln in (('seven feet, 21 deg lean, x 1.3',7,21),('six feet, 21 deg lean',6,21),('five feet, 21 deg lean',5,21)): O['frame box, '+nm+': MPa, feet, x, worst foot kN, torsion, bending kNm']=run(ns,math.radians(ln),D,1.3 if ns==7 else 1.)
# coxa against yaw bracket, z from mid height
gap=.36-.08; O['half height free between the two yaw brackets, m']=gap; O['coxa half height, m']=.31; O['overlap each side, mm, before any thrust washer']=round((.31-gap)*1e3)
for c,(n,k,dz) in {'W1':(263e3,.47,.93),'W4':(373e3,.384,.68)}.items():
    p=ol.poses(np.linspace(1.38,1.88,6),np.linspace(-dz,dz,7),n,k,np.radians(np.arange(0,360,15)))
    for r in (-.25,-.31): Fr,Ft,Fz,Mr,Mt,Mz=ol.section(p,(r,0.),[]); O[f'coxa beam stress {c} at r {r}: 0.62 m deep / 0.536 m deep (12 mm washers)']=[round(float(ol.vm_box(Fr,Fz,Ft,Mt,Mz,Mr,q,.50,.024,.022).max())) for q in (.62,.536)]
ax=1.0; r=math.hypot(-.62-ax,.80); O['rear step outer corner, largest |y| in +/-40 deg slew, m (walkway edge 1.72)']=round(r*math.sin(math.radians(40)+math.atan2(.80,1.62)),3); O['ballast underside, m']=1.27-.010-.14; O['valve cover to torso parts of 1.36 m radius, m']=round(ax+.55-1.36,2); O['step underside over cover, m']=2.68-.09-2.40
mp=355e6*.01**2/4; P0=4*math.pi*mp; O['roof plate: collapse load kN by yield circle, dent mm if membrane action is ignored for 11.6 kJ (210 available)']=[round(P0/1e3),round(11600/P0*1e3)]
json.dump(O,open(H/'own_frame.json','w'),indent=1,default=str)
for k,v in O.items(): print(k,':',v)
# two of the 14 mm gaps, side view, from two circles and one tapered plate
def depth(a): return np.interp(a,(0,.15,.52,1.5),(.17,.17,.25,.12))            # tibia half depth along its line from the knee
gmin=(9,)
for reach in np.arange(1.07,2.031,.02):
    for d in np.arange(-.93,.931,.03):
        if math.hypot(reach,1.70+d)>3.77: continue
        p=ol.poses(np.array([reach]),np.array([d]),1.,0.,np.array([0.])); f=lambda q: np.array([float(np.ravel(c)[0]) for c in q]); u,v,w,lug,kb,kl=[f(p[k]) for k in ('u','v','w','lug','kb','kl')]; kn=2*u; L=np.linalg.norm(kl-kb)
        if not 1.275<=L<=1.855: continue
        q=lug-kn; xx,yy=q@v,q@w; s=np.linspace(0,1.0,400); g=min(np.hypot(s-xx,depth(s)-abs(yy)).min()*(1 if abs(yy)>np.interp(xx,s,depth(s)) else -1),np.hypot(xx,yy)-.15)-.085
        if g<gmin[0]: gmin=(g,round(float(reach),2),round(1.70+float(d),2))
G={'hip lug pin and keeper to tibia cheek, mm (A 14); reach, drop':[round(gmin[0]*1e3),*gmin[1:]]}
xl,wl=.52*math.cos(math.radians(7.5)),.068; s=np.linspace(.12,.92,400); G['knee rod eye 140 radius to inside of the 22 mm outer flange, mm (A 14)']=round((np.hypot(s-xl,(depth(s)-.022)-wl).min()-.14)*1e3)
O.update(G); json.dump(O,open(H/'own_frame.json','w'),indent=1,default=str); print(G)
