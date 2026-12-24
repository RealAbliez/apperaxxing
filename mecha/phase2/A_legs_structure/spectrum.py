"""Fatigue load spectrum per leg and EN 1993-1-9 damage sum. Imported by calc_leg.py and calc_frame.py.
Foot loads come from the Phase 1 gait solver (least-norm sharing) for level, 10 deg and 25 deg ground, every 30 deg of slope direction."""
from legforce import *
STEPS=LD['fatigue']['leg_steps_per_leg']; CUT_H=LD['fatigue']['cutting_h']
SLOPES={0:.75,10:.20,25:.05}                       # A-FAT-1 share of steps on level ground, 10 deg and 25 deg
import os
if os.environ.get('SPEC')=='severe': SLOPES={0:.50,10:.30,25:.20}      # sensitivity run
KDYN=[(1.05,.60),(1.15,.30),(1.30,.10)]            # A-FAT-2 touchdown factor
KSHARE=[(.8,.35),(1.0,.35),(1.25,.299),(1.75,.001)]  # A-FAT-3 uneven load sharing; the last bin is W5 (one more foot not bearing)
ROUGH={0:(-.25,0,.25),10:(-.45,0,.45),25:(-.68,0,.68)}   # A-FAT-4 foot height off nominal, equal shares
K3=[(a*b,x*y) for a,x in KDYN for b,y in KSHARE]
def stance(azs=range(0,360,30)):
    """per leg, slope, direction: arrays over the stance of reach, N, h, q for the walking gait"""
    Mm,cg=f.masses(C,'walk'); W=Mm*9.81; out=[]; CL=dict(C); CL['gait']=dict(C['gait'],phases=C['gait_level']['pairs'],body_shift_xy_per_phase=C['gait']['body_shift_xy_per_phase'][:4])
    for sl,w in SLOPES.items():
        c_=CL if sl<=10 else C; sh0=np.array(c_['gait']['body_shift_xy_per_phase'],float); up=C['gait']['uphill_shift_m'] if sl else 0.      # D-14: diagonal pairs up to 10 deg, one leg at a time above; D-10: body held uphill on slopes
        ln=math.radians(max(0,sl-C['body_level_capability_deg']))
        for az in (azs if sl else (0,90,180,270)):
            u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); H={i['id']:[] for i in C['legs']}; sh=sh0-up*u
            for ph in range(len(sh)):
                for fr in (0,.5,1):
                    ft=f.gait_feet(c_,ph,fr); ids=list(ft); p=[ft[i] for i in ids]; L=f.loads(p,cg[:2]+sh[ph]+cg[2]*(math.tan(ln)+.05)*u,W)
                    for i,N in zip(ids,L):
                        nom=np.array(next(x['foot'] for x in C['legs'] if x['id']==i),float); s=math.copysign(1,nom[1]); v=ft[i]-nom-sh[ph]+np.array([0,s*(LG['nominal_reach_m']+CX)])
                        R=np.linalg.norm(v); er=v/R; et=np.array([-er[1],er[0]]); Hv=(math.tan(math.radians(sl))+.05)*N*u; H[i].append((ph*3+fr*2,R-CX,N,-Hv@er,-Hv@et,math.degrees(math.atan2(v[0],abs(v[1])))))   # ground pushes the foot uphill = against the slide direction u
            for i,h in H.items(): out.append((i,sl,az,w/(len(azs) if sl else 4),np.array(h)))
    return out
def damage(cat,blocks,gam=1.35,t=.02):
    """blocks: (stress range Pa array, cycles array). EN 1993-1-9 direct-stress curve, m=3 then 5, cut-off at 1e8; plate thickness factor above 25 mm."""
    dc=cat*1e6*min(1,(.025/t)**.2)/gam; dd=.737*dc; dl=.549*dd; D=0.
    for s,n in blocks:
        s=np.asarray(s,float); N=np.where(s>=dd,2e6*(dc/np.maximum(s,1))**3,5e6*(dd/np.maximum(s,1))**5); D+=float((np.asarray(n)/N*(s>dl)).sum())
    return D
def ranges(sfun,ST_,rough=ROUGH):
    """sfun(pose dict)->(m corners, k) signed stress, Pa. Returns {leg: [(range,cycles)]}. One cycle per step: extreme of the stance (and the unloaded swing)"""
    res={}
    for i,sl,az,w,h in ST_:
        for d in rough[sl]:
            s=sfun(pose(h[:,1],d,h[:,2],h[:,3],h[:,4])); rg=(np.maximum(s.max(1),0)-np.minimum(s.min(1),0)).max()
            for k,wk in K3: res.setdefault(i,[]).append((rg*k,STEPS*w/3*wk))
    return {i:[(np.array([a for a,_ in v]),np.array([b for _,b in v]))] for i,v in res.items()}
def cutting(sfun):
    """mining blocks at the nominal stance: load swings between dead weight and the M1 or half-M1 foot load, one cycle per 10 s (A-FAT-5); chain ripple +/-25 % at 1e8 cycles"""
    N0=LD['machine']['weight_kN']*1e3/8; M=LD['M1_LC1']; Nm,Sm=M['foot_vertical_max']*1e3,M['foot_shear_share_max']*1e3; n=CUT_H*360; best=[0,0]
    a=AN; r=LG['nominal_reach_m']; s0=sfun(pose(r,0.,N0,0,0))
    for j,g in enumerate((1.,.5)):
        for d in (-.3,0,.3): s0=sfun(pose(r,d,N0,0,0)); s=sfun(pose(np.full(len(a),r),d,N0+g*(Nm-N0),g*Sm*np.cos(a),g*Sm*np.sin(a))); best[j]=max(best[j],abs(s-s0).max())
    return [(np.array(best),np.array([.1*n,.9*n])),(np.array([.25*best[1]]),np.array([1e8]))]
def corner(w,h,b,tf,tw):
    A,Wp,Ws,_=box(h,b,tf,tw); return np.stack([w[0]/A+a*w[3]/Wp+c*w[4]/Ws for a in(1,-1) for c in(1,-1)])
