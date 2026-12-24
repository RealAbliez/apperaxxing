"""Package C, rake arm (AB), slimmed: reach, rake rate (R20), cylinders and their mounting, plate boxes checked at every 0.1 m of boom and stick, blade, pins, swing post, fatigue, itemised mass, torso loads.
Same 45 kN, reach and rake rate as before; limits unchanged (180 MPa, 320 bar, EN 1993-1-9 class 71 with factor 1.35). New: checked along the whole length, with the force at a blade corner too, and with the upright parked position in the cylinder strokes.
Writes brace_data.json. Run: python brace.py [size]   (10 s; 'size' searches the plate sizes and cylinder mounts again, 3 min); then brace_park.py"""
import json,math,numpy as np
import arm as A, armstruct as B
from arm import P,ST,GROW,G
PV,ZP=np.array([2.10,-1.15]),2.70          # swing post, torso axes (x, y) and boom foot pin height
L1,L2,BH=3.20,3.00,.45                     # boom, stick, wrist height above the blade edge
BW,BHT=1.80,.65                            # blade width, height
FT,FL=45.,15.                               # kN, blade edge force in the arm plane, any direction (port relief), and sideways (swing cylinder relief yields above it)
LEG=A.legs(0); HI=np.array([5.05,1.85,A.NZ[1]]); LO=np.array([-9,-1.85,A.NZ[0]]); O={}
def solve(tx,ty,z=BH):
    best=(-9,)
    for psi in range(-40,41,5):
        c,s=math.cos(math.radians(psi)),math.sin(math.radians(psi)); pv=np.array([1+c*(PV[0]-1)-s*PV[1],s*(PV[0]-1)+c*PV[1]]); d=np.array([tx,ty])-pv; r=np.hypot(*d); sw=math.degrees(math.atan2(d[1],d[0]))-psi; h=z-ZP; D=math.hypot(r,h)
        if abs(sw)>25 or D>.985*(L1+L2): continue
        t1=math.atan2(h,r)+math.acos((L1**2+D*D-L2**2)/(2*L1*D)); E=L1*A.u(t1); e=d/r; t2=math.atan2(h-E[1],r-E[0]); w=lambda q:np.array([pv[0]+e[0]*q[0],pv[1]+e[1]*q[0],ZP+q[1]])
        p=np.vstack([A.seg(w((0,0)),w(E),12),A.seg(w(E),w((r,h)),12)]); hd=np.r_[np.full(12,.22),np.full(12,.17)]
        g=min(min((A.dseg(p,a,b)-q-hd).min() for a,b,q in LEG),(np.linalg.norm(np.maximum(np.maximum(LO-p,p-HI),0),axis=1)-hd)[4:].min())
        if g>best[0]: best=(round(float(g),2),psi,round(sw),round(float(r),2),t1,t2)
    return best
print('== REACH: blade centre on the ground; gap to front legs and frame, m')
TG={'right foothold near':(5.6,-3.4),'right foothold far':(6.2,-3.4),'toe right':(5.6,-1.8),'toe centre':(5.6,0),'toe centre far':(6.2,0),'toe left':(5.6,1.8),'left foothold near':(5.6,3.4),'left foothold far':(6.2,3.4)}
S_={k:solve(*v) for k,v in TG.items()}
for k,v in S_.items(): print(f"{k:20} x {TG[k][0]} y {TG[k][1]:5} gap {v[0]:5.2f}  torso slew {v[1]:4} swing {v[2]:4} radius {v[3]} boom {math.degrees(v[4]):.0f} stick {math.degrees(v[5]):.0f}")
O['reach']={k:dict(xy=TG[k],gap=v[0],torso_slew=v[1],swing=v[2]) for k,v in S_.items()}
print('== RAKE RATE (R20: at least 0.5 m3/min loose)'); prism=.5*BW*BHT**2/math.tan(math.radians(35))
for n,fill,cy in (('nominal',.75,25),('low: fill -33 %, cycle +20 %',.5,30)): q=prism*fill*60/cy; O['rake_'+n[:3]]=round(q,2); print(f"{n}: prism {prism:.2f} m3 x {fill} every {cy} s = {q:.2f} m3/min")
drag=prism*1.6*9.81*1.3*math.tan(math.radians(35)); print(f"force to push the full prism {drag:.0f} kN; design force {FT:.0f} kN")
import sys
# ---------------------------------------------------------------- joint range: working poses, raised poses, parked upright
PARK=(70.,-60.,-20.,0.)        # park while cutting (upright): boom, stick elevation, swing, blade tilt, deg (brace_park.py)
PARKW=(36.,-68.,4.,0.)       # park while walking (hanging ahead of the frame nose), inside the same joint range
work=[(v[4],v[5]) for v in S_.values()]+[solve(5.0+a,-2.3,z)[4:6] for a in(0,.8) for z in (.45,1.5,2.4)]; pose=np.array(work); park=(math.radians(PARK[0]),math.radians(PARK[1]))
R1=(pose[:,0].min(),park[0]); R2=((pose[:,0]-pose[:,1]).min(),max((pose[:,0]-pose[:,1]).max(),park[0]-park[1])); u,nr=A.u,A.nrm; cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
PMAX=304.; SMAX=180.; NCY=5000*P['duty']['time_split']['clearing']*3600/25      # raking cycles in 5 000 machine hours: 10 % clearing, 25 s a cycle
# ---------------------------------------------------------------- the design (sizes in m and mm; found with 'size')
D_=json.load(open(A.HERE/'brace_design.json')) if (A.HERE/'brace_design.json').exists() else {}
W=dict(boom=440.,stick=370.,blade=300.,cyl2=150.)      # weights used for the dead load, kg; growth allowance on top
def gE(q): return L1*u(q[0])
def gW(q): return gE(q)+L2*u(q[1])
def loads(q):
    """columns: unit force at the blade edge in r, unit force in z, dead load; list of (point, 2x3 force) for blade, stick, boom"""
    E,Wp=gE(q),gW(q); o=np.zeros((2,3)); F=o.copy(); F[0,0]=F[1,1]=1; w=lambda k:np.array([[0,0,0],[0,0,-W[k]*GROW*G]])
    return dict(blade=[(Wp+[0,-BH],F),(Wp+[0,-.1],w('blade'))],stick=[(E+.42*L2*u(q[1]),w('stick'))],boom=[(.45*L1*u(q[0]),w('boom')),(.6*L1*u(q[0])+.3*nr(q[0]),w('cyl2'))])
mom=lambda pts,c:sum(cr((p-c)[:,None].T,f.T) for p,f in pts)           # moment about c of forces f (2x3), one value a column
def anchors(q,m):
    """lift: base from the boom foot (post), lug along / normal to the boom; stick: base along / normal to the boom, lug along / normal to the stick from the elbow"""
    b,l=m['lift'][:2],m['lift'][2:]; c,t=m['stick'][:2],m['stick'][2:]; E=gE(q); return dict(lift=(np.array(b),l[0]*u(q[0])+l[1]*nr(q[0])),stick=(c[0]*u(q[0])+c[1]*nr(q[0]),E+t[0]*u(q[1])+t[1]*nr(q[1])))
def cyl_force(q,m,k):
    """force in the cylinder, + push, three columns"""
    L=loads(q); a,b=anchors(q,m)[k]; e=(b-a)/np.hypot(*(b-a)); c=np.zeros(2) if k=='lift' else gE(q); T=mom(L['blade']+L['stick']+(L['boom'] if k=='lift' else []),c); return -T/cr(b-c,e)
TH=np.linspace(0,2*math.pi,36,endpoint=False); DIR=np.stack([FT*np.cos(TH),FT*np.sin(TH),np.ones(36)])       # 45 kN in any direction with the dead load
def cylinder(m,k):
    """smallest cylinder that carries the force at 320 bar over the working poses and moves over the whole range"""
    rng=[(a,a-b) for a in np.linspace(*R1,15) for b in np.linspace(*R2,15)]; ln=[]; s0=None
    for q in rng:
        a,b=anchors(q,m)[k]; c=np.zeros(2) if k=='lift' else gE(q); d=b-a; s=cr(b-c,d/np.hypot(*d)); ln.append(np.hypot(*d))
        if abs(s)<.12 or (s0 is not None and s*s0<0): return None
        s0=s
    st=max(ln)-min(ln)+.03; f=np.array([cyl_force(q,m,k)@DIR for q in pose]); pu,pl=max(f.max(),0),max(-f.min(),0); best=None
    for n in (1,2) if k=='lift' else (1,):
        for bo,ro in ((80,50),(90,60),(100,70),(110,70),(125,80),(140,90),(150,100),(160,100),(160,110)):
            a1=A.area(bo)*100; a2=a1-A.area(ro)*100; p=max(pu/n/a1,pl/n/a2)
            if p>PMAX or min(ln)<st+.32+.0010*bo: continue
            I=math.pi*(ro/1e3)**4/64; eu=math.pi**2*210e6*I/max(ln)**2/(pu/n+1e-6)
            if eu<3.5: continue
            v=(n*B.cyl_mass(bo,ro,st),n,bo,ro,round(p),round(st,2),round(min(ln),2),round(max(ln),2),round(eu,1),round(pu),round(pl))
            if best is None or v[0]<best[0]: best=v
    return best
def section(b,h,tf,tw):
    a=2*(b*tf+(h-2*tf)*tw); return a,(b*h**3-(b-2*tw)*(h-2*tf)**3)/6/h,(h*b**3-(h-2*tf)*(b-2*tw)**3)/6/b,2*(b-tw)*(h-tf)
SB=np.round(np.arange(.10,L1+.01,.1),2); SS=np.round(np.arange(-.65,L2+.01,.1),2); CORN=.90
def internal(m):
    """at every station and working pose: N, V, M in the arm plane (three columns), distance of the blade edge along and across the beam, beam angle. The part outboard of the cut is taken as the free body"""
    o={'boom':[],'stick':[]}
    for q in pose:
        L=loads(q); an=anchors(q,m); E=gE(q); D=gW(q)+np.array([0,-BH]); fs,fl=cyl_force(q,m,'stick'),cyl_force(q,m,'lift'); e_=lambda k:(an[k][1]-an[k][0])/np.hypot(*(an[k][1]-an[k][0])); Fs=(an['stick'][1],np.outer(e_('stick'),fs)); Fl=(an['lift'][1],np.outer(e_('lift'),fl))
        for body,ss,org,th in (('boom',SB,np.zeros(2),q[0]),('stick',SS,E,q[1])):
            for s in ss:
                P=org+s*u(th)
                if body=='boom': f=L['blade']+L['stick']+[x for x in L['boom'] if x[0]@u(th)>s]+([Fs] if m['stick'][0]<s else [])+([Fl] if m['lift'][2]>s else [])      # a stick cylinder based outboard of the cut stays inside the free body
                elif s<0:
                    if m['stick'][2]>s: f=[(P,np.zeros((2,3)))]
                    else: f=[Fs]
                else: f=[x for x in L['blade']+L['stick'] if (x[0]-E)@u(th)>s or x[1][0,0]]
                Rr=sum(x[1] for x in f); o[body].append((s,u(th)@Rr,nr(th)@Rr,mom(f,P),abs((D-P)@u(th)),abs((D-P)@nr(th)),th,0. if body=='stick' and s<0 else 1.))
    return {k:(np.array([x[0] for x in v]),np.array([x[1] for x in v]),np.array([x[2] for x in v]),np.array([x[3] for x in v]),*(np.array([x[i] for x in v]) for i in (4,5,6,7))) for k,v in o.items()}
def size(body,d,s):
    """width, depth, flange, web (m) at station s. d: b0, b1, h at the inner end, h at the peak, h at the outer end (mm), peak station (m), flange and web inside and outside the change station xc"""
    b0,b1,h0,hp,h1,sp,tfi,twi,tfo,two,xc=d; a=np.abs(s) if body=='stick' else s; Lb=L1 if body=='boom' else L2; h=np.interp(a,[0,sp,Lb],[h0,hp,h1]); b=np.interp(a,[0,Lb],[b0,b1]); i=a<=xc+1e-9
    if body=='stick': h=np.where(s<0,hp-(hp-220)*np.minimum(1,-s/.6),h)
    return b/1e3,h/1e3,np.where(i,tfi,tfo)/1e3,np.where(i,twi,two)/1e3
def check(body,d,I):
    s,N,V,Mm,al,no,th,on=I; b,h,tf,tw=size(body,d,s); a,Wy,Wz,Am=section(b,h,tf,tw); n,v,m_=N@DIR,V@DIR,Mm@DIR; c1=lambda x:x[:,None]; n0,m0=N[:,2:],Mm[:,2:]
    fr,fz=DIR[0],DIR[1]; ax=np.abs(np.cos(th)[:,None]*fr+np.sin(th)[:,None]*fz); nm=np.abs(-np.sin(th)[:,None]*fr+np.cos(th)[:,None]*fz)
    out=[]
    for Mz,T,Vy in ((c1(FL*al*on),c1(FL*no*on),FL*c1(on)),(CORN*ax*c1(on),CORN*nm*c1(on),0*c1(on))):          # with the side force at the blade centre; with the force at a blade corner
        sg=(np.abs(n)/c1(a)+np.abs(m_)/c1(Wy)+Mz/c1(Wz))/1e3; tq=T/c1(2*Am); ta=np.maximum(np.abs(v)/c1(2*h*tw)+tq/c1(tw),Vy/c1(2*b*tf)+tq/c1(tf))/1e3; rg=((np.abs(n-n0))/c1(a)+np.abs(m_-m0)/c1(Wy)+Mz/c1(Wz))/1e3
        out.append((np.sqrt(sg**2+3*ta**2),rg,sg,ta))
    vm=np.maximum(out[0][0],out[1][0]).max(1); f_c=.76e6*np.minimum((tf/(b-2*tw))**2,(tw/(h-2*tf))**2*3.)      # plate buckling, MPa: flange k 4; web k 12 (bending with some compression)
    sgm=np.maximum(out[0][2],out[1][2]).max(1); return dict(vm=vm,range_c=out[0][1].max(1),range_e=out[1][1].max(1),buck=f_c/np.maximum(sgm,1e-6),kgm=a*B.RHO,s=s)
def damage(c,N):
    """raking spectrum: 9 of 10 cycles at 60 % of the design force, 1 at the full force (half of those at a blade corner); range 1.15 x the force, for the lift that follows the pull"""
    a,b=1.15*c['range_c'],1.15*np.maximum(c['range_e'],c['range_c']); return np.array([B.damage(71,[(.6*x,.9*N),(x,.05*N),(y,.05*N)]) for x,y in zip(a,b)])
def plates(body,d):
    s=np.arange(0 if body=='boom' else -.70,(L1 if body=='boom' else L2),.02)+.01; b,h,tf,tw=size(body,d,s); return float(section(b,h,tf,tw)[0].sum()*.02*B.RHO)
def mounts():
    """search the cylinder mounts: lift base on the post above the boom foot, lug on top of the boom; stick base on top of the boom, lug on the stick tail. Coarse grid, then 1 500 small random steps; lightest cylinder with a small charge for long lugs. A base under the boom foot (z 2.47 at the lowest, R2 leg tops pass at 2.31) was searched too and found nothing lighter"""
    o={}; rng_=np.random.default_rng(1); LIM=dict(lift=((-.25,.35),(.40,.70),(1.2,2.1),(.29,.34)),stick=((1.0,1.6),(.28,.34),(-.75,-.35),(-.15,.30)))
    for k in ('lift','stick'):
        def cost(p): c=cylinder({'lift':p,'stick':p},k); return (c[0]+(40*p[1]+20*abs(p[0]) if k=='lift' else 25*math.hypot(p[2],p[3])+30*p[1]) if c else 1e9),c
        g=[np.linspace(a,b,n) for (a,b),n in zip(LIM[k],(7,7,7,2) if k=='lift' else (5,2,7,7))]; L=sorted(((cost(p)[0],p) for p in np.array(np.meshgrid(*g)).T.reshape(-1,4)),key=lambda x:x[0])[:6]; best=(1e9,None)
        for c0,p in L:
            for _ in range(250):
                q=np.round(np.clip(p+rng_.normal(0,[.04,.03,.06,.02] if k=='lift' else [.05,.02,.03,.03]),[a for a,b in LIM[k]],[b for a,b in LIM[k]]),2); c=cost(q)[0]
                if c<=c0: p,c0=q,c
            if c0<best[0]: best=(c0,p)
        o[k]=tuple(float(x) for x in best[1])
    return o
def optimise(body,I,seeds=4,it=2500):
    """simulated annealing over plate sizes: lightest box that keeps stress, plate buckling (factor 1.5) and life"""
    PL=(6,8,10,12,15); best=None
    for sd in range(seeds):
        g=np.random.default_rng(sd); x=[340,280,240,420,240,1.8,8,6,8,6,1.6] if body=='boom' else [300,200,400,420,200,.1,8,6,10,6,2.8]
        def ev(x): c=check(body,x,I); return plates(body,x),max(c['vm'].max()/(SMAX-3),1.5/c['buck'].min(),damage(c,NCY).max()**.25)
        m,v=ev(x); cost=m*(1+6*max(0,v-1)); T=30.
        for i in range(it):
            y=list(x); j=g.integers(0,11)
            if j in (6,7,8,9): y[j]=PL[int(np.clip(PL.index(y[j])+g.choice([-1,1]),0,4))]
            elif j==5: y[5]=round(float(np.clip(y[5]+g.choice([-.1,.1]),.1,2.4)),2)
            elif j==10: y[10]=round(float(np.clip(y[10]+g.choice([-.2,.2]),.4,2.8)),2)
            else: y[j]=int(np.clip(y[j]+g.choice([-20,20,-40,40]),200,400 if j in(0,1) else 440))
            if y[6]<8 or y[8]<8: continue
            m2,v2=ev(y); c2=m2*(1+6*max(0,v2-1))
            if c2<cost or g.random()<math.exp((cost-c2)/T): x,cost,m,v=y,c2,m2,v2
            T=max(.5,T*.998)
            if v<=1 and (best is None or m<best[0]): best=(m,[float(a) for a in x])
    return best[1]
if 'size' in sys.argv or not D_:
    D_=dict(mounts=mounts()); print(D_['mounts']); I=internal(D_['mounts'])
    for body in ('boom','stick'): D_[body]=optimise(body,I[body]); print(body,D_[body],flush=True)
    json.dump(D_,open(A.HERE/'brace_design.json','w'),indent=1)
# ---------------------------------------------------------------- results of the frozen design
mt=D_['mounts']; I=internal(mt); C={}; PC=lambda k,c:dict(n=c[1],bore=c[2],rod=c[3],bar=int(c[4]),stroke=float(c[5]),pins=[float(c[6]),float(c[7])],buckling=float(c[8]),push_kN=int(c[9]),pull_kN=int(c[10]))
bored=lambda ro,st:B.RHO*math.pi/4*(.55*ro/1e3)**2*(st+.25)      # steel taken out of the rod by a bore of 0.55 d
print(f'== JOINT RANGE: boom {math.degrees(R1[0]):.0f} to {PARK[0]:.0f} deg, boom to stick {math.degrees(R2[0]):.0f} to {math.degrees(R2[1]):.0f} deg; mounts {mt}\n== CYLINDERS at {FT:.0f} kN at the blade edge, any direction, dead load with 15 % growth, limit {PMAX:.0f} bar')
for k in ('lift','stick'): C[k]=PC(k,cylinder(mt,k))
rb=[math.degrees(-math.pi/2-q[1]) for q in pose]+[-90-PARK[3]-PARK[1]]; mid=(max(rb)+min(rb))/2; hf=(max(rb)-min(rb))/2; AB_=.32; lev=AB_*math.cos(math.radians(hf)); fb=(FT*BH+.4)/lev; C['blade']=dict(n=1,bore=80,rod=50,bar=round(fb/(A.area(80)-A.area(50))/100),stroke=round(2*AB_*math.sin(math.radians(hf))+.03,2),push_kN=round(fb),pull_kN=round(fb))
swr=[v[2] for v in S_.values()]+[-25,-25,PARK[2]]; hs_=(max(swr)-min(swr))/2+2; RS=.475; tsw=FL*max(v[3] for v in S_.values()); fs_=tsw/(RS*math.cos(math.radians(hs_))); C['swing']=dict(n=1,bore=110,rod=70,bar=round(fs_/(A.area(110)-A.area(70))/100),stroke=round(2*RS*math.sin(math.radians(hs_))+.03,2),push_kN=round(fs_),pull_kN=round(fs_))
for k,c in C.items(): c['kg_solid']=round(B.cyl_mass(c['bore'],c['rod'],c['stroke']),1); c['kg_each']=round(c['kg_solid']-bored(c['rod'],c['stroke']),1); a=math.pi/4*(c['rod']/1e3)**2*(1-.55**2); c['rod_MPa']=round(max(c['push_kN'],c['pull_kN'])/c['n']/a/1e3); print(' ',k,c)
print(f"  blade turns {2*hf:.0f} deg on a {AB_} m lug, no link; swing from {min(swr)} to {max(swr)} deg, torque {tsw:.0f} kNm")
print('== PLATE BOXES (S690QL)'); out={}; dmg={}
for body in ('boom','stick'):
    d=D_[body]; c=check(body,d,I[body]); g_=damage(c,NCY); i=int(c['vm'].argmax()); L5=lambda n:damage(c,n).max(); lo,hi=1e3,1e9
    while hi/lo>1.01: md=math.sqrt(lo*hi); lo,hi=(md,hi) if L5(md)<1 else (lo,md)
    out[body]=round(float(c['vm'].max())); dmg[body]=dict(damage=round(float(g_.max()),2),cycles=round(lo),raking_h=round(lo*25/3600),machine_h=round(lo*25/3600/P['duty']['time_split']['clearing'])); st_=(.1,1.8,3.2) if body=='boom' else (-.65,0.05,3.); sz=[tuple(np.round(np.array(size(body,d,np.array([x])))[:,0]*1e3).astype(int).tolist()) for x in st_]
    print(f"  {body}: width x depth x flange/web at {st_} m: {sz}; highest stress {out[body]} MPa at {c['s'][i]} m (limit {SMAX:.0f}); without the corner case {np.max(check(body,d,I[body])['range_c']):.0f} MPa range; plate buckling factor {c['buck'].min():.1f}; damage in {NCY:.0f} cycles {g_.max():.2f}, life {dmg[body]['machine_h']} machine h or {dmg[body]['raking_h']} h of raking; bare plates {plates(body,d):.0f} kg"); O[body+'_sections_mm']=[list(x) for x in sz]
# old boxes under the same full check
old={'boom':[400,400,500,500,500,1.,10,10,10,10,1.6],'stick':[340,340,420,420,420,.1,10,8,10,8,1.6]}
for body in old: c=check(body,old[body],I[body]); print(f"  the boxes as filed before, same check: {body} {c['vm'].max():.0f} MPa, {plates(body,old[body]):.0f} kg bare"); O['old_'+body+'_MPa']=round(float(c['vm'].max()))
# ---------------------------------------------------------------- pins, blade, post
FJ=dict(foot=0.,elbow=0.,wrist=0.)
for q in pose:
    L=loads(q); an=anchors(q,mt); fs,fl=cyl_force(q,mt,'stick'),cyl_force(q,mt,'lift'); e_=lambda k:(an[k][1]-an[k][0])/np.hypot(*(an[k][1]-an[k][0])); tl=sum(f for p,f in L['blade']+L['stick']); al=tl+sum(f for p,f in L['boom'])
    FJ['foot']=max(FJ['foot'],np.hypot(*((al+np.outer(e_('lift'),fl))@DIR)).max()); FJ['elbow']=max(FJ['elbow'],np.hypot(*((tl+np.outer(e_('stick'),fs))@DIR)).max()); FJ['wrist']=FT+C['blade']['push_kN']
# side force and corner force add a couple across the pin; boss widths 0.34, 0.26, 0.24 m
PN=dict(foot=(80,.34,FJ['foot']+2*FL*5.09/.34),elbow=(80,.26,FJ['elbow']+2*(FT*CORN+0)/.26),wrist=(65,.24,FJ['wrist']+2*FT*CORN/.24),lift=(70,.12,C['lift']['pull_kN']/C['lift']['n']),stick=(70,.12,max(C['stick']['push_kN'],C['stick']['pull_kN'])),blade=(50,.10,C['blade']['push_kN']),swing=(60,.10,C['swing']['push_kN'])); print('== PINS (42CrMo4 QT), largest force at one end; limits 150 MPa shear, 350 bending, as the cutting arm'); npn=dict(foot=1,elbow=1,wrist=1,lift=2*C['lift']['n'],stick=2,blade=2,swing=2); mp=0
for k,(d,w,F_) in PN.items():
    big=k in('foot','elbow','wrist'); Fe=F_/2; a=A.area(d); sh=Fe/a/1e3; arm_=.020 if big else w/8+.010; bd=Fe*arm_/(math.pi*(d/1e3)**3/32)/1e3; m_=B.RHO*a*(w+(.16 if big else .08)); mp+=npn[k]*m_; O.setdefault('pins',{})[k]=dict(d=d,shear=round(sh),bending=round(bd),force_kN=round(F_)); print(f'  {k}: {d} mm, {F_:.0f} kN, shear {sh:.0f}, bending {bd:.0f} MPa, {npn[k]} x {m_:.1f} kg')
EY=[('boom foot, web 6 + doubler 10',PN['foot'][2]/2,.016,.35-.095),('lift lug on the boom',PN['lift'][2]/2,.016,.18-.082),('stick cylinder base lug',PN['stick'][2]/2,.020,.20-.082),('stick tail lug',PN['stick'][2]/2,.020,.18-.082),('elbow cheek',PN['elbow'][2]/2,.020,.30-.095),('wrist cheek',PN['wrist'][2]/2,.016,.24-.078)]; print('  lug plates, net stress (limit 180) and damage at the hole edge (3 x net, class 160):')
for n_,F_,t_,w_ in EY: sn=F_/t_/w_/1e3; dh=B.damage(160,[(3*1.15*.6*sn,.9*NCY),(3*1.15*sn,.1*NCY)]); O.setdefault('lugs',{})[n_]=[round(sn),round(dh,2)]; print(f'    {n_}: {sn:.0f} MPa, {dh:.2f}')
# blade: closed wedge box, front skin 8, back 6, top 8 mm, 0.16 m deep at the top, tapering to the edge; bolted wear edge 150 x 25. Worst: 45 kN at a corner, 0.70 m outside the lugs
tk,hb_,db=(.008,.006,.008),BHT-.10,.16; yy=np.linspace(0,hb_,60); dep=np.interp(yy,[0,hb_],[.035,db]); dy=yy[1]-yy[0]; ys=dep/2; Ax=(tk[0]+tk[1])*hb_+tk[2]*db+.150*.025*0; xc_=(tk[1]*(dep*dy).sum()+tk[2]*db*db/2)/Ax; Ih=(tk[0]*dy*xc_**2).sum()*1+tk[0]*hb_*0+(tk[1]*dy*(dep-xc_)**2).sum()+tk[2]*db**3/12+tk[2]*db*(db/2-xc_)**2+tk[0]*dy*xc_**2*59; Wh=Ih/max(xc_,db-xc_); Mb=FT*.70; Ab=.5*(db+.035)*hb_; Tb=FT*(hb_*.45); sb,tt=Mb/Wh/1e3,Tb/(2*Ab*.006)/1e3+FT/(hb_*.006)/1e3; vb=math.hypot(sb,math.sqrt(3)*tt); out['blade']=round(vb); print(f'== BLADE 1.80 x 0.65 m, closed wedge box: {vb:.0f} MPa with {FT:.0f} kN at a corner (limit 180)')
mb=dict(skins=B.RHO*BW*(tk[0]*(hb_+.04)+tk[1]*(hb_+.02)+tk[2]*db),ribs=B.RHO*6*.006*Ab,edge=B.RHO*BW*.150*.025,lugs=B.RHO*(4*.020*.24*.28+2*.020*.18*.20),bosses_bolts=14.); mb_=sum(mb.values())*1.04; print('  mass',{k:round(v) for k,v in mb.items()},f'{mb_:.0f} kg')
# swing post: two cheeks and two cross plates; bearings at z 2.46 and 3.06 (R2 leg tops pass at 2.31), boom foot 2.70, lift base above
zl=mt['lift'][1]; Fl=C['lift']['pull_kN']; r_=max(v[3] for v in S_.values()); Mp=max(np.abs(FT*np.hypot(*(gW(q)+[0,-BH]))+abs(mom(loads(q)['blade'][1:]+loads(q)['stick']+loads(q)['boom'],np.zeros(2))[2])) for q in pose); Rb=Mp/.60; M1_=Fl*max(0.,zl-.36); M2_=Rb*.24; Mw=max(M1_,M2_); tc,dc,wc,tx=.022,.34,.24,.012; Iz_=2*tc*dc**3/12+2*wc*tx*(dc/2-tx/2)**2; Wz_=Iz_/(dc/2); Mx=FL*r_*.0+FL*.6+FT*CORN; Wx=(2*tc*dc*(wc/2+tc/2)**2)/(wc/2+tc); Tt=FL*r_; sp=(Mw/Wz_+Mx/Wx)/1e3; tp=(Fl/(2*tc*dc)*1.5*.5+Tt/(2*(wc+tc)*(dc-tx)*tx))/1e3; vp=math.hypot(sp,math.sqrt(3)*tp); out['post']=round(vp); hp_=zl+.24+.06+.08
mpst=dict(cheeks=B.RHO*2*tc*dc*hp_,cross=B.RHO*2*wc*tx*(hp_-.10),bearing_bosses=B.RHO*2*math.pi/4*(.18**2-.10**2)*.12,foot_and_lift_bosses=B.RHO*(2*math.pi/4*(.17**2-.08**2)*.03+2*C['lift']['n']*math.pi/4*(.14**2-.07**2)*.03),swing_lever=B.RHO*2*.025*.20*.40,pins=B.RHO*2*math.pi/4*.10**2*.24); mp_=sum(mpst.values())*1.04; print(f'== SWING POST: moment {Mp:.0f} kNm, bearings {Rb:.0f} kN each; highest stress {vp:.0f} MPa (limit 180); height {hp_:.2f} m; mass',{k:round(v) for k,v in mpst.items()},f'{mp_:.0f} kg')
# ---------------------------------------------------------------- mass, item by item
pl=lambda n,t,a,b:n*B.RHO*t*a*b; tube=lambda D,d,l:B.RHO*math.pi/4*(D*D-d*d)*l; nl=C['lift']['n']
fit=dict(boom=dict(foot_boss=tube(.14,.085,.34),foot_doublers=pl(2,.010,.30,.35),lift_lugs=pl(2*nl,.016,.18,.30),stick_base_lugs=pl(2,.020,.20,.30),elbow_cheeks=pl(2,.020,.30,.45),elbow_bosses=tube(.16,.085,.06),diaphragms=pl(6,.006,.28,.40),hose_brackets=6.),stick=dict(elbow_boss=tube(.14,.085,.26),tail_lugs=pl(2,.020,.18,.26),wrist_cheeks=pl(2,.016,.24,.35),wrist_boss=tube(.12,.07,.24),blade_cylinder_lugs=pl(2,.016,.16,.20),diaphragms=pl(6,.006,.24,.36),hose_brackets=5.))
kg={b:(plates(b,D_[b])+sum(fit[b].values()))*1.04 for b in ('boom','stick')}; print('== FITTINGS, kg',{b:{k:round(v) for k,v in f.items()} for b,f in fit.items()},'plus 4 % for weld metal')
kg.update(blade=mb_,swing_post=mp_,cylinders=sum(c['n']*c['kg_each'] for c in C.values()),pins_and_bushes=mp*1.25,holding_valves=10*3.,hoses_with_oil=35*1.7+15,guards=25.); sub=sum(kg.values()); kg['not_drawn_8pc']=.08*sub; kg={k:round(v) for k,v in kg.items()}; tot=sum(kg.values()); solid=round(sum(c['n']*(c['kg_solid']-c['kg_each']) for c in C.values()))
print('== MASS before growth, kg',kg,'total',tot,f'; {solid} more with solid rods; dead load used',W)
print(f"== LOADS ON TORSO at the swing post: moment {Mp:.0f} kNm (was 312), bearings {Rb:.0f} kN each, horizontal, {FT:.0f} kN in the arm plane, {FL:.0f} kN sideways, weight {tot*GROW*G:.0f} kN")
O['work_deg']={k:dict(boom=round(math.degrees(v[4]),1),stick=round(math.degrees(v[5]),1),swing=v[2]) for k,v in S_.items()}
O.update(cylinders=C,mounts=mt,stress=out,life=dmg,mass_kg=kg,total_kg=tot,solid_rods_kg=solid,post=dict(xy=list(PV),z=ZP,moment_kNm=round(float(Mp)),bearing_kN=round(float(Rb)),design_force_kN=FT,lift_base_z=round(ZP+zl,2)),park=dict(boom_deg=PARK[0],stick_deg=PARK[1],swing_deg=PARK[2],blade_tilt_deg=PARK[3]),park_walking=dict(boom_deg=PARKW[0],stick_deg=PARKW[1],swing_deg=PARKW[2],blade_tilt_deg=PARKW[3]))
fl=.12; O['flow_l_min']={k:round(v['n']*A.area(v['bore'])*fl*6e4) for k,v in C.items()}; print(f'flow at {fl} m/s rod speed, l/min:',O['flow_l_min'])
json.dump(O,open(A.HERE/'brace_data.json','w'),indent=1,default=float)
