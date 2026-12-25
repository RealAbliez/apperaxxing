"""Own shoulder model against package A: stress range and life at the free edge of the eye block (x 2.17, z 2.62), stresses at the M2 stall. Force histories and M2 pin loads of A as data."""
import sys,json,math,numpy as np; from a6_rain import rain
M='/tmp/claude-0/s/358939643665/scratchpad/review_B/m6/'; W='/tmp/claude-0/s/358939643665/scratchpad/A_legs_structure/w/fe/'; z=np.load(sys.argv[1]); px,t,name,d=z['px'],z['pt'],z['name'],z['d']; t=np.where(t==30.,130.,t)      # g_fe.py stores thickness modulo 100 mm; only the 130 mm eye block shows as 30
F=np.stack([z['bot'],z['top']],2)/100.      # MPa per kN, 7 loads x points x faces x 6
q=np.load(W+'arm_history.npz'); h,un,TT=q['h'],q['unit'],float(q['TT']); reps=3000*3600/TT/36; an=np.arange(12)*math.pi/12; V=[v*np.sqrt(np.maximum(w,0)) for w,v in (np.linalg.eigh(np.cov(x.T)) for x in h)]
def life(sel,cat):
    s=F[:,sel]; c,sn=np.cos(an),np.sin(an); Q=(s[...,0,None]*c**2+s[...,2,None]*sn**2+2*s[...,5,None]*c*sn) if CK else (s[...,0,None]*c**2+s[...,2,None]*sn**2+2*s[...,4,None]*c*sn); rk=np.zeros((8,)+Q.shape[1:])
    for i in range(len(h)): rk[i%8]+=(np.tensordot(V[i].T,Q,1)**2).sum(0)**2.5
    j=np.unravel_index(rk.max(0).argmax(),Q.shape[1:]); u=Q[:,j[0],j[1],j[2]]; cl=cat*min(1,(25/t[sel[j[0]]])**.2)/1.35; D=np.zeros(8)
    for i in range(len(h)): a=abs(un[i]@u); D[i%8]+=reps*rain(h[i]@u,cl)+40*3000/36*rain(np.array([0,2**.5*91.7*a,0]),cl)+5*3000/36*rain(np.array([0,1.3*141.4*a,0]),cl)
    return 3000/D.max(),px[sel[j[0]]].round(),t[sel[j[0]]],max(np.ptp(h[i]@u) for i in range(len(h))),u
CK=False
# order of shear terms in the result file: xy, yz, zx (index 3, 4, 5); check on the free edge below
for CK in (True,):
    for y in (425.5,-425.5):
        e=np.nonzero((abs(px[:,1]-y)<1)&(abs(px[:,0]-2170)<45)&(abs(px[:,2]-2612)<45)&(np.hypot(px[:,0]-2305,px[:,2]-2730)<172))[0]
        for ed,lab in ((e,'free edge of the rounded corner'),):
            for tt in np.unique(t[ed]):
                s=ed[t[ed]==tt]; r=life(s,125); print(f'{lab} y {y:.0f}, {tt:.0f} mm, {len(s)} points: life {r[0]:.0f} h at class 125 ({life(s,100)[0]:.0f} at 100), range {r[3]:.0f} MPa at {r[1].tolist()}; MPa per 100 kN {np.round(100*r[4],2).tolist()}')
# M2 stall 141.4 kN: force lines and poses of the unit tool forces, both signs; lift, shoulder as in the histories
vm=lambda a:np.sqrt(.5*((a[...,0]-a[...,1])**2+(a[...,1]-a[...,2])**2+(a[...,2]-a[...,0])**2)+3*(a[...,3:]**2).sum(-1)); A=(un*141.4).astype(np.float32)
for y in (425.5,194.5):
    s=np.nonzero((abs(abs(px[:,1])-y)<1)&(px[:,2]>2330)&(px[:,2]<3300)&(px[:,0]>1260)&(d>=np.minimum(t,t/2+12)))[0]; m=vm(np.tensordot(A,F[:,s].mean(2),1)).max(0); fc=vm(np.tensordot(A,F[:,s],1)).max((0,2)); i=m.argmax(); print(f'M2 stall, cheek plane y {y:.0f}, D-53 distance: mid {m[i]:.0f} at {px[s[i]].round().tolist()}, surface {fc.max():.0f}')
