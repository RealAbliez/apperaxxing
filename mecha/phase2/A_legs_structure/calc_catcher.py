"""Slew catcher: carries the whole roll-over load with NO help from the slew ring (review B, M2: the maker's method does not apply there).
Two solid finite-element half rings (scikit-fem, 27-node bricks): lip ring on the frame, hook ring on the torso. Unit loads on contact patches give a flexibility matrix; the contact with running gaps is then solved exactly as a
quadratic programme with the force and moment balance as side conditions. Run: python calc_catcher.py [load factor]"""
from legforce import *; from design import *; import scipy.sparse.linalg as sl; from skfem import *; from skfem.helpers import *; from scipy.optimize import minimize
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; R={}; MPa=1e6; c=CAT; E_,nu=210e9,.3; NS=20; GU,GD,GR=c['l0']-c['zf'],c['zc']-c['l1'],c['ri']-c['rw']; TH=(np.arange(NS)+.5)*PI/NS; DT=PI/NS
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:92s} {v:9.2f} {u:4s}"+(f" limit {'max' if hi else 'min'} {lim:g}  {ok}" if lim is not None else ''))
SEG=c.get('seg')      # hook ring in segments: (number, width deg). None: full ring
def on(phi,az):
    """is there hook at angle phi (deg from the load direction) when the load points az degrees away from the middle of a segment"""
    if not SEG: return np.ones_like(phi,bool)
    q=(phi+az+180/SEG[0])%(360/SEG[0])-180/SEG[0]; return abs(q)<SEG[1]/2+1e-6
def ring(rs,zs,keep,fix,az=None):
    """half ring as bricks: rs, zs grid lines, keep(r,z) true for steel, fix(x) fixed faces. Symmetry at both ends. Returns basis, factorised stiffness"""
    m=MeshHex.init_tensor(np.array(rs),np.linspace(0,PI,2*NS+1),np.array(zs)); ce=m.p[:,m.t].mean(1); m=m.remove_elements(np.nonzero(~(keep(ce[0],ce[2])&((on(np.degrees(ce[1]),az)|(ce[0]<c['rw'])) if az is not None else True)))[0]); m2=MeshHex(np.stack([m.p[0]*np.cos(m.p[1]),m.p[0]*np.sin(m.p[1]),m.p[2]]),m.t)      # straight chords of 4.5 deg
    ib=Basis(m2,ElementVector(ElementHex2()),intorder=4); lam,mu=E_*nu/(1+nu)/(1-2*nu),E_/2/(1+nu)
    k=BilinearForm(lambda u,v,w: lam*div(u)*div(v)+2*mu*ddot(sym_grad(u),sym_grad(v))).assemble(ib).tocsc(); X=ib.doflocs; rr=np.hypot(X[0],X[1]); comp=np.zeros(ib.N,int)
    for i in range(3): comp[np.arange(i,ib.N,3)]=i
    D=np.nonzero(fix(rr+2e-3,X[2])|((abs(X[1])<1e-6)&(comp==1)))[0]; I=np.setdiff1d(np.arange(ib.N),D); return m2,ib,k,I,D,sl.splu(k[I][:,I],permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options=dict(SymmetricMode=True))
def patch(m2,ib,sel,s,dirn):
    """nodal load for a unit total force on sector s of the face sel(r,z), direction 'z' or 'r'"""
    fb=FacetBasis(m2,ib.elem,facets=m2.facets_satisfying(lambda x: sel(np.hypot(x[0],x[1]),x[2])&(abs(np.arctan2(x[1],x[0])-TH[s])<DT/2),boundaries_only=True),intorder=4); one=Functional(lambda w: 1.+0*w.x[0]).assemble(fb)
    return LinearForm(lambda v,w: (v[2] if dirn=='z' else (v[0]*w.x[0]+v[1]*w.x[1])/np.hypot(w.x[0],w.x[1]))).assemble(fb)/one
div_=lambda a,b,n: np.linspace(a,b,n+1).tolist()
def lines(*p): return sorted({round(v,6) for a,b,n in p for v in div_(a,b,n)})
e=1e-6; AZ=float(__import__('os').environ.get('SEGAZ',0.)); HAS=on(np.degrees(TH),AZ); s0=(c['ri']+c['rl'])/2
FR=ring(lines((c['bi'],c['ri'],3),(c['ri'],s0,1),(s0,c['rl'],1),(c['rl'],c['ro'],2)),lines((c['zs'],c['z0'],2),(c['z0'],c['l0'],2),(c['l0'],c['l1'],3)),lambda r,z: (z<c['z0'])|((r>c['rl'])&(r<c['ro']))|((z>c['l0'])&(r>c['ri'])),lambda r,z: z<c['zs']+e)      # base bolted down: held at the frame plate
HK=ring(lines((c['rb'],c['rw'],2),(c['rw'],c['rf'],3)),lines((c['zb'],c['zf'],3),(c['zf'],c['l0'],1),(c['l0'],c['zc'],2),(c['zc'],c['zt'],2)),lambda r,z: (r<c['rw'])|(z<c['zf'])|(z>c['zc']),lambda r,z: z>c['zt']-e,AZ)      # welded to the torso base plate along both edges, inside the body and outside the flange: what presses the flange up goes through it into the base plate, which calc_torso_fe.py checks for the whole of it
fz=lambda z0,a,b: (lambda r,z: (abs(z-z0)<e)&(r>a-e)&(r<b+e)); fr=lambda r0,a,b: (lambda r,z: (abs(r-r0)<2e-3)&(z>a-e)&(z<b+e))
# contact families: U hook foot lifts the lip; D hook flange presses on the lip; S hook wall pushes the lip sideways. Signs: contact force p > 0; load on the frame ring, and the opposite on the hook ring
FAM=[('U',(fz(c['l0'],c['ri'],c['rl']),'z',1),(fz(c['zf'],c['rw'],c['rf']),'z',-1)),('D',(fz(c['l1'],c['ri'],c['rl']),'z',-1),(fz(c['zc'],c['rw'],c['rf']),'z',1)),('S',(fr(c['ri'],c['l0'],c['l1']),'r',1),(fr(c['rw'],c['l0'],c['zc']),'r',-1))]
def flex(M,j):
    m2,ib,k,I,D,lu=M; F=np.stack([f[j][2]*patch(m2,ib,f[j][0],s,f[j][1]) for f in FAM for s in range(NS)],1) if j==1 else np.stack([f[j][2]*patch(m2,ib,f[j][0],s,f[j][1]) if HAS[s] or f[0]=='S' else np.zeros(ib.N) for f in FAM for s in range(NS)],1); U=np.zeros_like(F); U[I]=lu.solve(F[I]); return F,U,F.T@U
Ff,Uf,Cf=flex(FR,1); Fh,Uh,Ch=flex(HK,2); C2=Cf+Ch; C2=(C2+C2.T)/2; print(f'== catcher: {FR[0].nelements} + {HK[0].nelements} bricks, half model; gaps {GU*1e3:.0f} up, {GD*1e3:.0f} down, {GR*1e3:.0f} mm sideways')
rc=(max(c['ri'],c['rw'])+c['rf'])/2; zc_=(c['l0']+c['l1'])/2
# half-model balance: rows vertical, sideways (y' = the load direction, theta 0), moment about the ring centre at the lip level; forces on the hook ring (torso)
B=np.array([np.r_[-np.ones(NS),np.ones(NS),np.zeros(NS)],np.r_[np.zeros(2*NS),-np.cos(TH)],np.r_[-rc*np.cos(TH),rc*np.cos(TH),np.zeros(NS)]])*2
G0=np.r_[np.where(HAS,GU,1.),np.where(HAS,GD,1.),np.full(NS,GR)]      # no hook: a gap of 1 m, never closed
def contact(Fz,Fy,M):
    """external load on the torso: Fz up, Fy toward theta 0, M lifting the theta = pi side (roll over toward theta 0). Returns contact forces p (N per sector) and the torso movement"""
    # the torso leans toward theta 0: hooks lift the lip at pi and the flange presses at 0. Units inside: MN, m
    from scipy.optimize import nnls
    b=-np.array([Fz,Fy,M])/1e6; Bm=B.copy(); Bm[2]*=-1; n=3*NS; C_=C2*1e6; L=np.linalg.cholesky(C_+1e-9*np.trace(C_)/n*np.eye(n)); w=1e3*np.sqrt(np.trace(C_)/n)
    p=nnls(np.vstack([L.T,w*Bm]),np.r_[-np.linalg.solve(L,G0),w*b],maxiter=20000)[0]; act=p>1e-6*p.max()
    for _ in range(80):      # exact solution on the contact set, then add or drop sectors until every gap is open or pressed
        ia=np.nonzero(act)[0]; k=len(ia); x=np.linalg.lstsq(np.block([[C_[np.ix_(ia,ia)],-Bm[:,ia].T],[Bm[:,ia],np.zeros((3,3))]]),np.r_[-G0[ia],b],rcond=1e-14)[0]; p=np.zeros(n); p[ia]=x[:k]; q=x[k:]; gap=C_@p+G0-Bm.T@q; bad=np.nonzero(p<-1e-9)[0]; pen=np.nonzero((gap<-2e-6)&~act)[0]
        if not len(bad) and not len(pen): break
        if len(bad): act[bad[np.argmin(p[bad])]]=False
        else: act[pen[np.argmin(gap[pen])]]=True
    else: raise SystemExit('contact did not settle')
    if abs(Bm@p-b).max()>1e-6*abs(b).max() or p.min()<-1e-9 or gap.min()<-3e-6: raise SystemExit('contact solution out of balance')
    return np.maximum(p,0)*1e6,q
def field(M,U,p):
    """stress at all quadrature points in the ring's own r, theta, z axes, and their positions"""
    m2,ib,*_=M; u=ib.interpolate(U@p); g=u.grad; eps=.5*(g+np.swapaxes(g,0,1)); lam,mu=E_*nu/(1+nu)/(1-2*nu),E_/2/(1+nu); s=2*mu*eps; tr=lam*(eps[0,0]+eps[1,1]+eps[2,2]); 
    for i in range(3): s[i,i]+=tr
    x=ib.global_coordinates().value; th=np.arctan2(x[1],x[0]); q=np.stack([np.stack([np.cos(th),np.sin(th),0*th]),np.stack([-np.sin(th),np.cos(th),0*th]),np.stack([0*th,0*th,1+0*th])]); s=np.einsum('iaxy,abxy,jbxy->ijxy',q,s,q); return s,np.hypot(x[0],x[1]),th,x[2]
def lin(M,U,p,axis,r0,r1,z0,z1):
    """linearised (membrane + bending) von Mises stress on a wall cut: elements in the box r0-r1, z0-z1, thickness along axis 'z' or 'r', by sector; worst over both faces"""
    s,r,th,z=field(M,U,p); ce=(r.mean(1)>r0)&(r.mean(1)<r1)&(z.mean(1)>z0)&(z.mean(1)<z1); w=M[1].dx[ce]; t=(z if axis=='z' else r)[ce]; a,b=(z0,z1) if axis=='z' else (r0,r1); h=b-a; y=t-(a+b)/2; S_=s[:,:,ce]; k=(th[ce].mean(1)/(DT/2)).astype(int); o=0
    for j in np.unique(k):
        q=k==j; W=w[q].sum(); m=(S_[:,:,q]*w[q]).sum((-1,-2))/W; bd=(S_[:,:,q]*w[q]*y[q]).sum((-1,-2))/W*6/h
        for sg in (1,-1): v=m+sg*bd; o=max(o,math.sqrt(.5*((v[0,0]-v[1,1])**2+(v[1,1]-v[2,2])**2+(v[2,2]-v[0,0])**2)+3*(v[0,1]**2+v[1,2]**2+v[0,2]**2)))
    return o/MPa
RL=LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']; D0=LD['slew_dead_load']; Wd=D0['mass_kg']*9.81; Md=D0['moment_kNm']*1e3; zl=4.9
FC=json.load(open(H.parent/'D_cockpit_safety/rops_fe.json'))['t10']; FL=FC['hit'][1]*1e3; FMAX=FC['curve_mm_kN_kJ'][-1][1]*1e3; FLON=809e3*FL/1208.8e3      # package D: force the cab frame passes on when the 155 kJ is absorbed; at 350 mm of roof movement; longitudinal plastic load (D report, ROPS table)
CASES={f'{FL/1e3:.0f} kN on the cab roof, any direction (D: lateral)':(-Wd,FL,FL*(zl-zc_)+Md),f'longitudinal {FLON/1e3:.0f} kN, plastic load of the cab frame':(-Wd,FLON,FLON*(zl-zc_)+Md),f'765 kN lateral, ISO 3471 minimum':(-Wd,765e3,765e3*(zl-zc_)+Md),'vertical 1 500 kN on the cab':(-Wd-1500e3,0,math.hypot(1500e3*1.15,Md)),
 'machine on its side, torso hanging at 1.5 g':(0,1.5*Wd,1.5*Wd*1.0+Md),f'reserve: {FMAX/1e3:.0f} kN, cab roof pushed in 350 mm':(-Wd,FMAX,FMAX*(zl-zc_)+Md)}
m2=LD['M2_LC2']; tl=math.tan(math.radians(LEAN)); k17=200/m2['tool_force_resultant_incl_1.25']      # the catcher as a second line of defence: same loads as the slew ring sees, ring assumed broken
CASES.update({f'ring broken, walking at {LEAN:.0f} deg lean x 1.3':(-1.3*Wd,1.3*Wd*tl,1.3*(Md+Wd*tl*1.4)),'ring broken, M2 stall':(-(Wd+m2['slew_axial_from_tool']*1e3),m2['slew_radial']*1e3,Md+m2['slew_overturning_moment_from_tool']*1e3),'ring broken, tool force 200 kN':(-(Wd+k17*m2['slew_axial_from_tool']*1e3),k17*m2['slew_radial']*1e3,Md+k17*m2['slew_overturning_moment_from_tool']*1e3)})
# roll with package D's outer frame (D-48): forces at the slew joint at one and the same moment, from D's own model at 80 t (calc_roll_joint.py). Vertical: D's peak of 3.4 MN presses the torso DOWN on the frame; the largest pull away is 1.17 MN
JN=json.load(open(H/'results_roll_joint.json'))
def joint(d):      # joint forces on the torso at (1.0, 0, 2.29) -> load on the catcher at the lip level; sideways force taken in the direction of the tilt
    F,M=-np.array(d['H'])*1e3,-np.array(d['M'])*1e3; M=M+np.cross([0,0,2.29-zc_],F); Mh=math.hypot(M[0],M[1]); h=math.hypot(F[0],F[1]); return float(F[2]),float(math.copysign(h,-F[1]*M[0]+F[0]*M[1])),float(Mh)
CASES.update({f'roll on the outer frame, moment of the largest {n}':joint(JN[k]) for n,k in (('sideways force','sideways'),('overturning','overturning'),('pull away','torso pulls away'))})
if __import__('os').environ.get('BOUND'): CASES={'BOUND: 3.2 MN sideways, 3.4 MN lift-off and 6.3 MNm all at once':(3.4e6,3.2e6,6.3e6),'BOUND: 3.4 MN lift-off and 6.3 MNm':(3.4e6,.95e6,6.3e6)}
if __import__('os').environ.get('SIDE'): CASES={k:v for k,v in CASES.items() if k.startswith(('machine on','ring broken'))}
if __name__=='__main__':
    LIMc=c['fy']/1.1; OUT={}
    print(f" limits: yield {c['fy']:.0f}/1.1 = {LIMc:.0f} MPa on membrane + bending (roll-over: once, then scrap); the slew ring is given nothing")
    for n,(Fz,Fy,M) in CASES.items():
        p,q=contact(Fz*K,Fy*K,M*K); L=DT*rc; pu,pd,ps=p[:NS],p[NS:2*NS],p[2*NS:]; 
        print(f"\n {n}: vertical {Fz/1e3:.0f} kN, sideways {Fy/1e3:.0f} kN, moment {M/1e6:.2f} MNm at the lip level"); print(f"   hooks lift {2*pu.sum()/1e3:.0f} kN over {2*(pu>1).sum()*9} deg, flange presses {2*pd.sum()/1e3:.0f} kN over {2*(pd>1).sum()*9} deg, side contact {2*ps.sum()/1e3:.0f} kN; torso leans {abs(q[2])*1e3:.1f} mrad, moves {q[1]*1e3:.1f} mm sideways, {q[0]*1e3:.1f} mm up")
        print(f"   largest line load {max(pu.max(),pd.max())/L/1e6:.2f} MN/m up or down, {ps.max()/(DT*c['ri'])/1e6:.2f} sideways")
        v={'frame lip root':lin(FR,Uf,p,'z',s0,c['rl'],c['l0'],c['l1']),'frame wall foot':lin(FR,Uf,p,'r',c['rl'],c['ro'],c['z0'],(c['z0']+c['l0'])/2),'hook foot root':lin(HK,Uh,p,'z',c['rw'],c['rw']+(c['rf']-c['rw'])/3,c['zb'],c['zf']),'hook flange root':lin(HK,Uh,p,'z',c['rw'],c['rw']+(c['rf']-c['rw'])/3,c['zc'],c['zt']),'hook body':lin(HK,Uh,p,'r',c['rb'],c['rw'],c['l0'],(c['l0']+c['zc'])/2)}
        for k_,s_ in v.items(): say(f'{k_}, {n}',s_,LIMc)
        say(f'contact pressure on the lip, {n}',max(pu.max(),pd.max())/(DT*rc*(c['rf']-c['ri']))/MPa,1.5*LIMc)
        r_=np.zeros(FR[1].N); D=FR[4]; r_[D]=FR[2][D]@(Uf@p)-Ff[D]@p; x=FR[1].doflocs; z_=D[((D%3)==2)&(x[2,D]<c['zs']+e)]; ax=np.minimum((np.arctan2(x[1,z_],x[0,z_])/DT).astype(int),NS-1); tz,tm=np.zeros(NS),np.zeros(NS); np.add.at(tz,ax,-r_[z_]); np.add.at(tm,ax,-r_[z_]*np.hypot(x[0,z_],x[1,z_]))      # pull that the bolts must hold per sector, and its first moment in r
        cb=.9*1000e6*c['Ab']/1.25; j_=int(np.argmax(tz)); av=lambda a: np.convolve(np.r_[a[0],a,a[-1]],[.25,.5,.25],'valid'); HB=hook_bolts(); nb=len(HB); tri=lambda a,e_: sum(max(0,1-abs((b-a+180)%360-180)/18)*e_(q) for q,b in HB); eta=min(min(tri(a,e_) for a in range(360))/(sum(tri(a,e_) for a in range(360))/360) for e_ in (lambda q: q-c['bi'],lambda q: c['ro']-q)); per=DT/2/PI*eta
        ub=[max((b_-c['bi']*a_)/(cb*per*sum(n_*(q_-c['bi']) for q_,n_ in c['rows'])),(c['ro']*a_-b_)/(cb*per*sum(n_*(c['ro']-q_) for q_,n_ in c['rows'])),a_/(cb*per*nb)) for a_,b_ in zip(av(tz),av(tm))]      # tilting about the inner edge, about the outer edge, straight pull
        say(f"lip ring bolts, {nb} x M{c['Mb']}-10.9 from below, pull with prying about either edge / resistance, {n}",max(ub),1,'-'); say(f'bolt shear / resistance, friction ignored, {n}',2*Fy*K/nb/(.5*1000e6*c['Ab']/1.25),1,'-'); print(f'   peak pull {tz[j_]/1e3:.0f} kN on a 9 deg sector, acting at radius {tm[j_]/tz[j_]:.3f} m; fewest bolts in any sector {eta:.2f} of the average; net {2*tz.sum()/1e3:.0f} kN')
        say(f'thread in the {1e3*(c["z0"]-c["zs"]):.0f} mm ring foot, bolt at full resistance / shear resistance of the thread, {n}',max(ub)*cb/(.875*PI*c['Mb']*1e-3*(c['z0']-c['zs'])*770e6/math.sqrt(3)/1.25),1,'-')
        OUT[n]=dict(theta=TH.tolist(),up=pu.tolist(),down=pd.tolist(),side=ps.tolist(),load=[Fz,Fy,M],lean_mrad=float(abs(q[2])*1e3))
    a=lambda r0,r1,z0,z1: PI*(r1*r1-r0*r0)*(z1-z0)*RHO; ml=a(c['rl'],c['ro'],c['z0'],c['l1'])+a(c['ri'],c['rl'],c['l0'],c['l1'])+a(c['bi'],c['ro'],c['zs'],c['z0'])+len(hook_bolts())*1.8; mp=a(c['bi'],.873,c['zs']-c['ts'],c['zs']); mh=a(c['rb'],c['rw'],c['zb'],c['zt'])+(a(c['rw'],c['rf'],c['zb'],c['zf'])+a(c['rw'],c['rf'],c['zc'],c['zt']))*(SEG[0]*SEG[1]/360 if SEG else 1)
    say('lip ring, two halves, with bolts',ml,None,'kg'); say('frame ring plate under it',mp,None,'kg'); say('torso hook ring, welded',mh,None,'kg')
    json.dump({'R':R,'cases':OUT,'rc':rc},open(H/('results_catcher.json' if not AZ else 'results_catcher_between_segments.json'),'w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
