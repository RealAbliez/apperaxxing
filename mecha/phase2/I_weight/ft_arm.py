"""Fixed torso, option A: the cutting arm swings on its own upright post at x = XP instead of the slew ring at x = 1.0. Package C's arm model and package H's joints (read only), shoulder pin left at x 1.90, z 3.00 at zero swing, so every pose in the arm plane stays as it is.
1 gaps of the swinging arm to a cab that stands still, to the front legs and the frame; 2 how wide the arm can cut at each height, and the three strips; 3 post, bearing and swing cylinder loads for M1, M2 and 200 kN.
Run: python ft_arm.py (about 1 min). Writes results_ft_arm.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,math,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; P=H.parent; sys.path[:0]=[str(P/'common'),str(P/'C_mining_tool'),str(P/'H_arm_structure')]
import design as D, arm as A
rad=math.radians; O={}
A.L1,A.L2=D.L1,D.L2; A.ik=lambda r,z,b=None: D.ik(r,z,rad(A.beta(z) if b is None else b)); A.pts=lambda q:(lambda g:dict(S=g['S'],E=g['E'],W=g['W'],D=g['D'],CT=g['CT']))(D.geo(q)); A.arms=lambda q:1
A.HW.update(boom=.322,stick=.253,tool=.35); J=json.load(open(P/'H_arm_structure/limits.json'))['joint_deg']
def setx(xp): A.AX=np.array([xp,0.]); A.S=np.array([1.90-xp,3.]); D.S=A.S
def inside(q): v=[q[0],q[1]-q[0],q[2]-q[1]]; return all(J[k][0]-.5<=math.degrees(x)<=J[k][1]+.5 for k,x in zip(('boom','stick_to_boom','tool_to_stick'),v))
def bodies(q,psi,xp):
    B=A.body3(q,psi); c,s=math.cos(psi),math.sin(psi); w=lambda r,y,z:np.array([xp+r*c-y*s,r*s+y*c,z]); g=D.geo(q); o=[(p,hd) for p,hd in B.values()]
    b,a=g['lift']; o+=[(np.array([w(*(b+(a-b)*t)[[0]],y,(b+(a-b)*t)[1]) for t in np.linspace(0,1,9)]),.125) for y in (-.44,.44)]                                             # lift cylinders
    o.append((np.array([w(A.S[0]+.215*math.cos(t),y,3.+.215*math.sin(t)) for t in np.linspace(0,6.283,16) for y in (-.4255,-.2,.2,.4255)]),0.))                          # shoulder pin with the post cheeks
    o.append((np.array([w(r,y,z) for r in (.215,.5,.84) for y in (-.45,.45) for z in (2.2,2.6,2.9)]+[w(r,y,z) for r in (.215,.5,.84) for y in (-.545,.545) for z in (2.2,2.54)]+[w(.215,y,3.06) for y in (-.45,.45)]+[w(-.17,0,z) for z in (2.28,2.98)]+[w(A.S[0]+.54+.12,y,2.41) for y in (-.56,.56)]),0.)); return o        # post as in ft_shell.py and lift cylinder base
def boxgap(p,hd,b): return float((np.linalg.norm(np.maximum(np.maximum(b[0]-p,p-b[1]),0),axis=1)-hd).min())
LEG=A.legs()
def gaps(q,psi,xp,cab):
    B=bodies(q,psi,xp); return dict(cab=min(boxgap(p,h,cab) for p,h in B),legs=min(A.dseg(p,a,b).min()-r-h for p,h in B for a,b,r in LEG),frame=min(boxgap(p,h,np.array([[-5.5,-1.05,1.27],[4.85,1.05,2.13]])) for p,h in B[:4]) if len(B)>4 else 9.)
def pose(r,z,psi,xp,cab,need=.10):
    b0=A.beta(z); best=None
    for b in sorted(np.arange(-95,61,5.),key=lambda b:abs(b-b0)):
        q=A.ik(r,z,b)
        if q is None or not inside(q): continue
        B=bodies(q,psi,xp); g=dict(cab=min(boxgap(p,h,cab) for p,h in B),legs=min(A.dseg(p,a,c).min()-r_-h for p,h in B for a,c,r_ in LEG),frame=min(boxgap(p,h,FR) for p,h in B[1:4])); m=min(g.values())
        if m>=need: return q,g
        if best is None or m>best[2]: best=(q,g,m)
    return (best[0],best[1]) if best else None
FR=np.array([[-5.5,-1.05,1.27],[4.85,1.05,2.13]]); CAB0=np.array([[0.,.45,3.05],[1.75,1.85,4.80]]); far=np.array([[-9,9,9],[-8,10,10.]])
if __name__=='__main__':
    print('1 gap, m, of the arm at any swing within +/-40 deg to a cab that stands still (cab moved back, lowered); all of package H\'s poses')
    PO=[tuple(v) for v in D.POSES.values()]; T={}
    for xp in (1.40,1.45,1.50,1.60):
        setx(xp)
        for bk,lo in ((0,0),(.3,0),(.4,0),(.5,0),(.6,0),(.65,.5)):
            cab=CAB0-[bk,0,lo]; T[f'post {xp}, cab {bk} back, {lo} lower']=g=min((min(boxgap(p,h,cab) for p,h in bodies(q,rad(s),xp)),s) for q in PO for s in range(-40,41,10)); print(f'  post x {xp}: cab {bk} m back, {lo} m lower: {g[0]:.2f} m at swing {g[1]}')
    O['gap to the cab, m, swing at the worst']=T
    print('2 half width, m, the drum centre can reach at x 5.8 with 0.10 m gaps (limit 40 deg swing), and the strips'); Z=(.425,1.,2.,3.,4.5,6.); O['half width']={}
    for xp,cab in ((1.0,far),(1.45,CAB0-[.65,0,.5]),):
        setx(xp)
        for X in (5.8,6.2):
            w=[]
            for z in Z:
                best=0.
                for y in np.arange(0,3.61,.08):
                    r=math.hypot(X-xp,y); s=math.atan2(y,X-xp)
                    if s>rad(40): break
                    a=pose(r,z,s,xp,cab); b=pose(r,z,-s,xp,cab)
                    if a and b and min(min(a[1].values()),min(b[1].values()))>=.0999: best=y
                    elif y>0: break
                w.append(round(best,2))
            O['half width'][f'post {xp}, drum x {X}']=dict(zip(map(str,Z),w)); print(f'  axis x {xp}, drum x {X}:',dict(zip(Z,w)))
    for xp in (1.0,1.45):
        setx(xp); print(f'  axis x {xp}: strips at 0.72 m need {math.degrees(math.asin(.72/(5.8-xp))):.1f} deg swing at x 5.8; edge of the 0.8 m drum sweeps {abs(.4*math.sin(math.asin(.72/(5.8-xp))))*1e3:.0f} mm in depth')
    # ---- loads
    print('3 loads on the post'); XP=1.45; setx(XP); W=[('boom',2473*.93,'S',(1.297,0)),('stick',1169,'E',(.106,.12)),('hitch',613,'W',(0,.156)),('cut',3650,'W',(1.275,.1)),('cyl',684*.9+592*.9,'S',(.8,.3)),('tilt',281*.9,'E',(.3,.3)),('hose',310,'S',(1.3,.3))]
    def dead(q):
        g=D.geo(q); a=dict(S=q[0],E=q[1],W=q[2]); return sum(np.array([m*D.G,m*D.G*D.loc(g[j],a[j],p)[0]]) for _,m,j,p in W)        # weight, and its moment about the post axis (r)
    L={}
    for ZL,ZU in ((2.28,2.98),(2.28,3.10)):
        for nm,F in (('M1',91.7),('M2',141.4),('accidental',200.)):
            hi=[0.]*5
            for q in PO:
                g=D.geo(q); w,mw=dead(q); r,z=g['D']; rm=max(r,1.)
                for a in np.radians(np.arange(0,360,15)):
                    for si in (0,.25,.5,.7071):                                         # share of the force that is sideways; torque about the post beyond the relief (245 kNm at the latest) cannot build up
                        Fy=min(F*si,245/rm); Fp=math.sqrt(max(F*F-Fy*Fy,0)); fx,fz=Fp*math.cos(a),Fp*math.sin(a)
                        V=fz-w; My=fz*r-fx*(z-ZL)-mw      # moment that the couple balances, in the arm plane, about the lower bearing at the axis (up at the tool positive)
                        Hu=My/(ZU-ZL); Hl=fx+Hu; Yu=Fy*(z-ZL)/(ZU-ZL); Yl=Yu-Fy; hi=[max(p,q_) for p,q_ in zip(hi,(math.hypot(Hu,Yu),math.hypot(Hl,Yl),abs(V),Fy*rm,math.hypot(My,Fy*(z-ZL))))]
            L[f'{nm}, bearings at z {ZL} and {ZU}']=dict(zip(('upper bearing kN','lower bearing kN','upright kN','swing torque kNm','overturning kNm'),map(round,hi))); print(f'  {nm}, bearings z {ZL}/{ZU}:',L[f'{nm}, bearings at z {ZL} and {ZU}'])
    O['post loads']=L
    # swing cylinders: torque over the swing range, pressure
    print('4 swing cylinders: two 140/90, one pushing and one pulling, crank radius rc on the post, base pins on the frame'); O['swing']={}
    a_=math.pi/4*.14**2; b_=a_-math.pi/4*.09**2
    for rc,bx,by in ((.42,-.75,.55),(.45,-.75,.60),(.50,-.70,.65)):
        t=[]; LL=[]
        for s in np.radians(np.arange(-40,41,5)):
            T1=0
            for sg in (1,-1):
                pin=np.array([rc*-math.sin(s)*sg,rc*math.cos(s)*sg]); base=np.array([bx-XP,by*sg]); d=pin-base; l=np.linalg.norm(d); arm=(pin[0]*d[1]-pin[1]*d[0])/l; LL.append(l); T1+=abs(arm)*(a_ if arm*1>0 else b_)
            t.append(T1*1e2)
        st=max(LL)-min(LL); O['swing'][f'crank {rc} m']=dict(kNm_per_bar=[round(min(t),2),round(max(t),2)],bar_for_111_kNm=round(111/min(t)),bar_for_147=round(147/min(t)),stroke_m=round(st+.04,2),pin_length_m=[round(min(LL),2),round(max(LL),2)]); print(f'  crank {rc}:',O['swing'][f'crank {rc} m'])
    json.dump(O,open(H/'results_ft_arm.json','w'),indent=1)
