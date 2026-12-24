"""Leg: plates, pins, bushes, foot, ankle, fatigue, mass. Prints every figure used in report.md. Run: python calc_leg.py [load factor]"""
from spectrum import *; from design import *
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; CS=cases(); R={}; ab=lambda w:[abs(x)*K for x in w]; MPa=1e6
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:74s} {v:9.2f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
print('== joint loads recomputed from the linkage, kN and kNm, load factor',K)
for k,(p,*_) in CS.items():
    g=lambda x:np.linalg.norm(x,axis=1).max()*K/1e3
    print(f"{k}: hip cyl each {p['Fh'].max()*K/2e3:.0f}/{p['Fh'].min()*K/2e3:.0f}, knee cyl {p['Fk'].max()*K/1e3:.0f}/{p['Fk'].min()*K/1e3:.0f}, hip pin {g(p['hippin']):.0f}, knee pin {g(p['kneepin']):.0f}, sideways moment hip {g(p['Mlat_hip'][:,[0,2]]):.0f}, knee {g(p['Mlat_knee'][:,[0,2]]):.0f}")
p4,r4,d4,a4=CS['W4']; j=int(p4['Fh'].argmax()); say('hip cylinder pressure, W4, full 0.68 m foot-height range',p4['Fh'][j]*K/2/(math.pi/4*.18**2)/1e5,350,'bar'); print(f'   at reach {r4[j]:.2f} m, foot {d4[j]:+.2f} m, horizontal force at {math.degrees(a4[j]):.0f} deg from outboard; foot +/-0.60 m gives {p4["Fh"][abs(d4)<=.60].max()*K/2/(math.pi/4*.18**2)/1e5:.0f} bar')
print('\n== can the cylinder end fittings fit? Closed pin length = shortest pose less 13 mm. Minimum stack [estimate]: eye radius + weld + gland + piston + end wall + eye radius')
for nm,rng,st0,parts in (('hip',CS['W1'][0]['Lh'],LK['hip']['stroke_m'],(.125,.025,.110,.090,.017,.108)),('knee',CS['W1'][0]['Lk'],LK['knee']['stroke_m'],(.140,.025,.130,.110,.017,.140))):
    stw=pose(1.0,.6-Hh,1.,0,0)['Lh' if nm=='hip' else 'Lk'][0]; used=np.ptp(rng); need=sum(parts); have=rng.min()-.013-st0; print(f'  {nm}: walking poses {rng.min():.3f}-{rng.max():.3f} m (travel {used:.3f}); folded transport pose needs {stw:.3f} m; stroke in params {st0} m'); say(f'  {nm} dead length left, needed at least',have,need,'m',False)
    print(f'     stroke cut to walking travel + 26 mm = {used+.026:.3f} m leaves {rng.min()-.013-used-.026:.3f} m')
# ---------------------------------------------------------------- femur
ft=lambda s:np.interp(s,*FTOP); fb=lambda s:np.interp(s,*FBOT); fz=lambda s:(FTF,FTW) if s<FZ else (FTF2,FTW2)
print('\n== femur box (von Mises: axial + pitch + sideways bending + torsion + shear), MPa')
SS=[.12,.25,.35,.45,.55,.635,.66,.8,1.,1.2,round(HL-.01,2),round(HL+.01,2),1.65,1.8]; T={k:[] for k in CS}
for s in SS:
    a,b=ft(s),fb(s)
    for k in CS: T[k].append(stress(ab(femur(CS[k][0],s,(a+b)/2)),a-b,FB,*fz(s))[1].max()/MPa)
print(' s',SS)
for k in CS: print('',k,np.round(T[k]).astype(int).tolist()); say(f'femur box {k}',max(T[k]),180)
# ---------------------------------------------------------------- tibia
tb=lambda x:np.interp(x,*TB); th_=lambda x:np.interp(x,*TH); tz=lambda x:(TTF1,TTW1) if x<TZ else (TTF2,TTW2)
def tib(p,x,sgn=False):
    h,b=th_(x),tb(x); tf,tw=tz(x)
    if TOPEN[0]<=x<TOPEN[1]:        # channel: two webs + outboard flange, bending about its own centroid
        has=x>.2; At=[(2*tw*h,0.),((b-2*tw)*tf*has,h/2-tf/2)]; A=sum(a for a,_ in At); e=sum(a*y for a,y in At)/A
        I=2*tw*h**3/12+2*tw*h*e*e+At[1][0]*(At[1][1]-e)**2; Iz=2*(h*tw**3/12+h*tw*(b/2-tw/2)**2)+tf*has*(b-2*tw)**3/12; w=tibia(p,x,-e)   # offset sign: w axis points inboard-up; flange is outboard
        if not sgn: w=ab(w)
        s1=[w[0]/A+a*w[4]/(Iz/(b/2))+c*w[3]*y/I for a in (1,-1) for c,y in ((1,h/2-e),(-1,h/2+e))]
        if sgn: return np.stack(s1)
        s=abs(np.stack([w[0]/A+w[4]/(Iz/(b/2))+w[3]*(h/2+e)/I])).max(0); tau=w[1]/(2*h*tw)+w[2]*.25/(2*(b*h*tw)); return np.sqrt(s*s+3*tau**2)
    w=tibia(p,x)
    if sgn: return corner(w,h,b,tf,tw)
    return stress(ab(w),h,b,tf,tw)[1]
print('\n== tibia, MPa'); XS=[.12,.25,.35,.44,.455,.6,.74,.76,1.,1.2,1.4,1.49]; T={k:[] for k in CS}
for k in CS: T[k]=[tib(CS[k][0],x).max()/MPa for x in XS]
print(' x',XS)
for k in CS: print('',k,np.round(T[k]).astype(int).tolist()); say(f'tibia {k}',max(T[k]),180)
# ---------------------------------------------------------------- coxa
def coxa(p,r):
    X=np.array([r,0,0.]); F=p['F']; Mo=np.cross(p['foot']-X,F); return [F[:,0],F[:,2],F[:,1],Mo[:,1],Mo[:,2],Mo[:,0]]
print('\n== coxa')
for k in CS: say(f'coxa centre body at r=-0.21 m {k}',stress(ab(coxa(CS[k][0],-.21)),CH,CBW,CTT,CTW)[1].max()/MPa,180)
def vec(p,nm):
    F=p[nm+'pin']; M_=p['Mlat_'+nm]; return F[:,[0,2]],np.stack([-M_[:,2],M_[:,0]],1)     # moment as a couple of in-plane forces at +/- spacing/2 along t
def arm(k):   # one cylinder bracket arm: box 155 wide x 380 deep, 22 mm sides, 20 mm flanges, root centroid at r=.02, z=.34 above the hip pin
    p=CS[k][0]; F=-(p['Fh']/2)[:,None]*p['eh']*K; X=np.array([.02,0,.34]); M_=np.cross(BASE_H-X,F)[:,1]; A,Wp,Ws,_=box(.38,.155,.020,.022)
    return (np.linalg.norm(F,axis=1)/A+abs(M_)/Wp).max()
for k in ('W1','W4'): say(f'coxa cylinder bracket arm {k}',arm(k)/MPa,180)
# ---------------------------------------------------------------- kingpins
def king(p,yawnet=None):
    F=p['F']*K; X=np.array([-CX,0,0.]); M_=np.cross(p['foot']-X,F); a=LK['yaw']['arm_m']; Ty=abs(M_[:,2]); Ab,An=[math.pi/4*x for x in (.16**2,.16**2-.11**2)]; net=Ty/a*(Ab-An)/(Ab+An)
    up=np.hypot(M_[:,1]/KSP+0*F[:,0],M_[:,0]/KSP)+(np.hypot(F[:,0],F[:,1])+net)/2; return up,Ty,F[:,2]
print('\n== kingpins (upper or lower), bush spacing',KSP)
for k in CS:
    u,Ty,Fz=king(CS[k][0]); P_=u.max(); q=PIN['king']; print(f" {k}: moment on kingpin set {np.hypot(*np.cross(CS[k][0]['foot']+[CX,0,0],CS[k][0]['F'])[:,:2].T).max()*K/1e3:.0f} kNm, radial per kingpin {P_/1e3:.0f} kN, yaw torque {Ty.max()/1e3:.0f} kNm")
    if k in('W1','W4'):
        W_=PI/32*(q['D']**4-q['d']**4)/q['D']; A=PI/4*(q['D']**2-q['d']**2); s=P_*.090/W_; say(f'kingpin bending + shear {k}',math.sqrt(s*s+3*(P_/A)**2)/MPa,q['fy']/(2 if k=='W1' else 1.5)); say(f'kingpin bush pressure {k}',P_/q['D']/q['Lb']/MPa,140 if k=='W1' else 210)
say('kingpin thrust washer 310/215 mm W4',N4*K/(PI/4*(.31**2-.215**2))/MPa,140)
# ---------------------------------------------------------------- hip and knee pins, bushes
def joint(p,nm):
    q=PIN[nm]; F,m=vec(p,nm); b=max(np.linalg.norm(F/2+s*m/q['sp'],axis=1).max() for s in(1,-1))*K; c=max(np.linalg.norm(F/2+s*m/q['cheek'],axis=1).max() for s in(1,-1))*K; return b,c
def pinvm(q,V,M_): A=PI/4*(q['D']**2-q['d']**2); W_=PI/32*(q['D']**4-q['d']**4)/q['D']; return math.sqrt((M_/W_)**2+3*(V/A)**2)/MPa
print('\n== hip and knee pins')
for nm in ('hip','knee'):
    q=PIN[nm]; arm_=(q['cheek']-q['sp'])/2
    for k in ('W1','W4','M2'):
        b,c=joint(CS[k][0],nm); print(f' {nm} {k}: bush {b/1e3:.0f} kN, cheek {c/1e3:.0f} kN'); say(f'{nm} pin von Mises {k}',pinvm(q,c,c*arm_),q['fy']/(1.5 if k=='W4' else 2)); say(f'{nm} bush pressure {k}',b/q['D']/q['Lb']/MPa,210 if k=='W4' else 140)
    t,ro=(.055,.165) if nm=='hip' else (.045,.145); c=joint(CS['W4'][0],nm)[1]; say(f'{nm} cheek eye net section W4 ({t*1e3:.0f} mm at eye)',c/(2*(ro-q["D"]/2)*t)/MPa,180); say(f'{nm} cheek eye pin bearing W4',c/q['D']/t/MPa,SIG*2/MPa)
print('\n== cylinder pins: W1, W4 and cylinder at 350 bar relief'); ar=lambda b,r=0:math.pi/4*((b/1e3)**2-(r/1e3)**2)
rel={'hip':ar(180)*35e6,'knee':ar(220)*35e6}; print(f" relief force: hip {rel['hip']/1e3:.0f} kN each, knee {rel['knee']/1e3:.0f} kN push, {ar(220,160)*35e3:.0f} kN pull")
for nm,cy,af in (('hiplug','hip',EH-FB/2+.010),('hipbase','hip',None),('kneebase','knee',None),('kneelug','knee',None)):
    q=PIN[nm]; Fm=lambda k:abs(CS[k][0]['Fh' if cy=='hip' else 'Fk']).max()*K/(2 if cy=='hip' else 1)
    sp={'hipbase':.140,'kneebase':FB-.018,'kneelug':.50-.022}.get(nm)
    for k,F_ in (('W1',Fm('W1')),('W4',Fm('W4')),('relief',rel[cy])):
        V,M_=(F_,F_*af) if af else (F_/2,F_/2*(sp/2-(EYE if cy=='hip' else EYEK)/4)); say(f'{nm} pin von Mises {k}',pinvm(q,V,M_),q['fy']/(2 if k=='W1' else 1.5))
u=king(CS['W4'][0])[1].max()/.32/(ar(160)+ar(160,110))*ar(160); say('yaw arm pin von Mises W4 (double shear)',pinvm(PIN['yawarm'],u/2,u/2*.045),700/1.5)
# ---------------------------------------------------------------- ankle and foot
print('\n== ankle and foot')
p=CS['W4'][0]; w=tibia(p,B_-HANK); V=np.hypot(w[1],w[2]).max()*K; Fr=np.linalg.norm(p['F'],axis=1).max()*K
say('ball neck bending W4 (95 mm at 85 mm from ball centre)',V*.085/(PI/32*NECK**3)/MPa,590/1.5); say('stud root bending W4 (145 mm at 190 mm)',V*.19/(PI/32*.145**3)/MPa,180); say('ball liner pressure on projected area W4',Fr/(PI/4*BALL**2*.8)/MPa,140)
tilt=90-math.degrees(math.asin(NECK/BALL))-14-3; ps=np.degrees(np.arctan2(CS['W1'][0]['v'][:,0],-CS['W1'][0]['v'][:,2])); need=[ps.min(),ps.max()]
print(f" tibia lean from body vertical {need[0]:.1f} to {need[1]:.1f} deg (+ outboard); add body lean up to 20 deg against a level tread or ledge; ball allows +/-{tilt:.0f} deg about a stud axis set 8 deg")
say('ankle articulation needed from stud axis',max(abs(need[0]+8),abs(need[1]+8))+20,tilt,'deg'); D_=2*math.sqrt(FA/PI)
for k,N in (('W1',N1),('W4',N4)): print(f' foot dia {D_:.3f} m, uniform pressure {k}: {N*K/FA/1e3:.0f} kPa')
say('worst foot pressure walking (R06)',N1*K/FA/1e3,500,'kPa'); say('all feet standing (R06)',LD['machine']['weight_kN']*K/8/FA,200,'kPa'); say('mining foot M1 / M2 worst',LD['M2_LC2']['foot_vertical_max']*K/FA,500,'kPa')
def footsec(n,h=RIBH,t=SOLE,be=.34):    # n ribs + sole strip
    A1,A2=n*RIBT*h,be*t; y=(A1*(t+h/2)+A2*t/2)/(A1+A2); I=n*RIBT*h**3/12+A1*(t+h/2-y)**2+be*t**3/12+A2*(y-t/2)**2; return I/max(y,h+t-y)
for k,N in (('W1',N1),('W4',N4)):
    say(f'foot on two opposite rock ridges at 0.30 m radius {k}',N*K/2*(.30-.12)/footsec(2)/MPa,180); say(f'foot on three points {k}',N*K/3*(.36-.12)/footsec(1.5,be=.30)/MPa,180)
say('sole between ribs, W4 uniform',.3078*N4*K/FA*(.27/SOLE)**2/MPa,180); pt=60e3; say('sole, 60 kN rock point between ribs (450 HB plate, replaceable)',6*pt/(4*PI)*(1.3*math.log(.135/.03)+1)/SOLE**2/MPa,1100)
# ---------------------------------------------------------------- fatigue
print(f'\n== fatigue: {STEPS} steps per leg (5 000 h), gamma_Mf 1.35 (safe life, high consequence), damage limit 1.0. Slope shares',SLOPES); ST_=stance()
print(' peak static foot load by slope, kN:',{sl:round(max(h[:,2].max() for i,b,a,w,h in ST_ if b==sl)/1e3) for sl in SLOPES},'; yaw used',[round(min(h[:,5].min() for *_,h in ST_)),round(max(h[:,5].max() for *_,h in ST_))],'deg')
def fs(s): a,b=ft(s),fb(s); return lambda p:K*corner(femur(p,s,(a+b)/2),a-b,FB,*fz(s))
def cox(p): w=[K*x for x in coxa(p,-.21)]; return corner(w,CH,CBW,CTT,CTW)
def lugpin(p): q=PIN['hiplug']; return (p['Fh']/2*K*(EH-FB/2+.01)/(PI/32*(q['D']**4-q['d']**4)/q['D']))[None]
def kp(p): q=PIN['king']; return (king(p)[0]*.09/(PI/32*(q['D']**4-q['d']**4)/q['D']))[None]
def hp(p,nm='hip'): q=PIN[nm]; F,m=vec(p,nm); return (np.linalg.norm(F/2+m/q['cheek'],axis=1)*K*(q['cheek']-q['sp'])/2/(PI/32*(q['D']**4-q['d']**4)/q['D']))[None]
DET=[('femur s=0.12 hip hub tube welded through webs',71,fs(.12),.02),('femur s=0.45 internal diaphragm weld',80,fs(.45),.02),('femur s=0.66 knee-cylinder bracket: web profile, r>=150, ground',90,fs(.66),.02),('femur s=0.41 web and flange butt joint, two-sided, ground flush',90,fs(.41),.02),('femur, hip-lug section, hip-cylinder boss welded through web',71,fs(HL-.01),.02),('femur long corner welds, stop-starts allowed',100,fs(.55),.02),
 ('tibia x=0.44 cylinder boss welded through web',71,lambda p:K*tib(p,.44,True),.022),('tibia x=0.75 inner flange start, ground radius',80,lambda p:K*tib(p,.755,True),.02),('tibia x=0.76 web butt 22/10, ground flush',90,lambda p:K*tib(p,.76,True),.02),('tibia x=1.49 butt weld to forged ankle stud',71,lambda p:K*tib(p,1.49,True),.02),('coxa body root, full-penetration T to boss, ground toe',71,cox,.035),('foot rib to hub, full penetration, every step on three rocks',71,lambda p:(p['F'][:,2]*K/3*(.36-.12)/footsec(1.5,be=.30))[None],.02),('hip pin shaft, machined (no weld)',125,hp,.02),('knee pin shaft, machined (no weld)',125,lambda p:hp(p,'knee'),.02),('hip-lug pin shaft, machined (no weld)',125,lugpin,.02),('kingpin shaft, machined (no weld)',125,kp,.02)]
FAT=[]
for n,cat,fn,t in DET:
    rg=ranges(fn,ST_); c=cutting(fn); D={i:damage(cat,v,t=t) for i,v in rg.items()}; w=max(D,key=D.get); dc=damage(cat,c,t=t); Dt=D[w]+dc
    m56=[q for q in (36,40,45,50,56,63,71,80,90,100,112,125) if max(damage(q,v,t=t) for v in rg.values())+damage(q,c,t=t)<=1]; FAT.append((n,cat,rg[w][0][0].max()/MPa,D[w],dc,5000/Dt if Dt else 1e9,min(m56) if m56 else 999)); print(f' {n:66s} cat {cat:3d}; top range {FAT[-1][2]:4.0f} MPa; damage walk {D[w]:.2f} + cut {dc:.2f}; life {min(5000/max(Dt,1e-9),999999):7.0f} h; lowest category that still gives 5 000 h: {FAT[-1][6]}  {"OK" if Dt<=1 else "FAIL"}')
# box corner weld and shear fatigue, femur
q=lambda p,s:(lambda w,a,b:abs(w[5])/(2*(a-b-.016)*(FB-.016))+abs(w[1])/2/(a-b)+abs(w[2])/2/(a-b)*0)([K*x for x in femur(p,s,(ft(s)+fb(s))/2)],ft(s),fb(s))
qm=max(q(CS['W4'][0],s).max() for s in (.45,1.,HL+.01,1.8)); print(f'\n== femur corner weld: shear flow {qm/1e3:.0f} N/mm (W4)'); say('corner weld, full penetration in the 16 mm web',qm/.016/MPa,180/math.sqrt(3))
Dt=0
for i,v in ranges(lambda p:(q(p,HL+.01)/.016)[None],ST_).items(): s,n=v[0]; Dt=max(Dt,float((n/(2e6*(80e6/1.35/np.maximum(s,1))**5)).sum()))
say('corner weld shear fatigue damage, category 80, m = 5',Dt,1,'-')
# bush sliding duty, level walking
print('\n== bush duty in level walking (cycle 3.66 s, stance 3.2 s, swing 0.46 s)'); lev=[h for i,s,a,w,h in ST_ if s==0]
for nm,D_b,dang,pr in (('hip',PIN['hip']['D'],max(np.degrees(np.ptp(pose(h[:,1],0.,h[:,2],h[:,3],h[:,4])['th'])) for h in lev),max(joint(pose(h[:,1],0.,h[:,2],h[:,3],h[:,4]),'hip')[0] for h in lev)/PIN['hip']['D']/PIN['hip']['Lb']),('kingpin',PIN['king']['D'],max(np.ptp(h[:,5]) for h in lev),max(king(pose(h[:,1],0.,h[:,2],h[:,3],h[:,4]))[0].max() for h in lev)/PIN['king']['D']/PIN['king']['Lb'])):
    v=math.radians(dang)*D_b/2/3.2; print(f' {nm}: {dang:.1f} deg in stance, pressure {pr/MPa:.0f} MPa, sliding {v*1e3:.1f} mm/s, total loaded travel {math.radians(dang)*D_b/2*STEPS/1e3:.0f} km in 5 000 h'); say(f'{nm} bush pressure x speed in stance',pr/MPa*v,1.05,'MPa.m/s')
print(f' hip swing: about 25 deg up in 0.23 s = {math.radians(25)/.23*PIN["hip"]["D"]/2:.2f} m/s at the bush, over the 0.13 m/s dry limit but nearly unloaded; grease is specified')
# maintenance locks
p=pose(1.5,0.,LD['machine']['weight_kN']*1e3/8,0,0); g_=LK['hip']; Fr=.0254469*35e6*K; say('hip rod collar 190/130 mm, cylinder at relief 891 kN',Fr/(PI/4*(.19**2-.13**2))/MPa,180); print(f' standing load per hip cylinder {p["Fh"][0]/2e3:.0f} kN at pin length {p["Lh"][0]:.2f} m; collar length {p["Lh"][0]-CS["W1"][0]["Lh"].min():.2f} m, {cyl(.19,p["Lh"][0]-CS["W1"][0]["Lh"].min(),.13):.0f} kg each')
# ---------------------------------------------------------------- mass
if __name__=='__main__':
    n=60; xs=np.linspace(.10,1.85,n); boxm=lambda f_,xs:np.trapezoid([f_(x) for x in xs],xs)*RHO
    fem={'box plates':boxm(lambda s:box(ft(s)-fb(s),FB,*fz(s))[0],xs),'hip hub tube 225/176':cyl(.225,.40,.176),'knee hub tube 215/166':cyl(.215,.40,.166),'hip-cylinder boss':2*cyl(.23,.055,.162),'diaphragms 3 x 8 mm':3*pl(.36,.46,.008),'knee-cylinder bracket':2*pl(.36,.20,.022)+2*cyl(.23,.02,.15),'stops, hose clips, weld 2 %':12}
    xt=np.linspace(.0,1.5,80)
    def ta(x):
        h,b=th_(x),tb(x); tf,tw=tz(x); return 2*h*tw+(b-2*tw)*tf*((x>.2)+(x>=TOPEN[1])) if x<TOPEN[1] else box(h,b,tf,tw)[0]
    tibm={'plates':boxm(ta,xt),'cheek end radius':2*pl(.15,.30,TTW1)*.8,'eye bosses':2*cyl(.29,.023,.15),'cylinder boss':2*cyl(.23,.03,.15),'diaphragms':3*pl(.38,.33,.008),'forged ankle stud and socket plate':cyl(.145,.17)+4/3*PI*(BALL/2)**3*RHO*.95+pl(.24,.20,.030),'weld, clips':6}
    cox_={'two cheeks':2*pl(.52,CH-.08,CTW)+2*PI*.165**2/2*CTW*RHO,'eye bosses 2 x 35 mm':2*cyl(.33,.035,.16),'bottom flange':pl(.62,CBW,CTB)*.85,'top deck':pl(.62,CBW,CTT)*.85,'closing and post plates':pl(.46,.56,.016)+pl(.40,.56,.016),'kingpin housings':2*cyl(.27,.09,.18),'two cylinder arms':2*(2*pl(.38,.28,.022)+2*pl(.36,.111,.020)),'arm eye bosses':4*cyl(.18,.015,.11),'yaw arms':4*pl(.14,.17,.025),'weld, stops':12}
    foot={'sole 20 mm 450 HB':FA*RHO*SOLE,'ribs':NRIB*pl(.30,.11,RIBT),'upper ring and skirt':pl(PI*.84,.05,.010)+pl(PI*.5,.10,.008),'socket housing, S690QL forging':cyl(.27,.13,.186),'retaining ring, bolts':cyl(.27,.04,.17)+4,'cleats, 8 bolt-on bars':8*2.6,'centring springs, boot':8}
    pins={k:cyl(q['D'],q['L'],q['d'])*{'hipbase':2,'king':2,'yawarm':2}.get(k,1) for k,q in PIN.items()}; pins['retainer plates, bolts, kingpin flanges']=26
    brg={'bushes, thrust rings, seals, ball liner':34}; TOT={}
    print('\n== mass per leg, kg (A share: no cylinders, valves, hoses)')
    for a,d in (('femur',fem),('tibia',tibm),('coxa',cox_),('foot',foot),('pins',pins),('bearings',brg)): TOT[a]=sum(d.values()); print(f' {a:9s}{TOT[a]:6.0f}  '+', '.join(f'{k} {v:.0f}' for k,v in d.items()))
    say('leg mass, package A share',sum(TOT.values()),1910,'kg'); json.dump({k:[v[0],v[1],v[2],v[3]] for k,v in R.items()}|{'mass':TOT,'pins':pins},open(H/'results_leg.json','w'),indent=1)
    print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'],[x[0] for x in FAT if x[5]<5000])
