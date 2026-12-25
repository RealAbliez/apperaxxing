"""Trial only: open points of the common yoke (b): face at large swings, left foothold, bracket shape, roll frame at 42 deg, way of the rake arm from its park to work. Exact unless noted. Run: python yoke_detail.py (30 s). Writes yoke_data.json"""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from options import *
D={}; PV,Z=(2.10,-1.15),3.2; PK=(70,-60,-20); p,r=rake(*PK,0,PV,Z)
D['face']={s:round(5.825-float((yoke(p,s)[:,0]+r).max()),2) for s in range(-42,43,6)}; print('parked rake to the plane of the uncut face, by swing:',D['face'])
tb=[(np.array([a+(b-a)*t for t in np.linspace(0,1,60)]),q) for a,b,q,n in TB['V5']+TB['D-48']]; P_=np.vstack([a for a,q in tb]); R_=np.concatenate([np.full(60,q) for a,q in tb]); D['roll frames to the cutting arm']={s:v for s,v in cutgap(P_,R_,(-42,-30,0,30,42)).items()}; print('both roll frames to the cutting arm, all H poses:',D['roll frames to the cutting arm'])
print('single targets, yoke swing to +/-42, rake swing -25 to +14, exact, cutting arm raised'); D['targets']={}
S_=[]
for n,(x,y) in TG.items():
    b=(-9,)
    for s in range(-42,43,2):
        c,t=math.cos(rd(s)),math.sin(rd(s)); k=ik(PV,Z,3.2,3.0,XP+c*(x-XP)+t*y,-t*(x-XP)+c*y)
        if k is None or not -25<=k[2]<=14: continue
        q,r1=rake(*k,0.,PV,Z); d=yoke(q,s); w=slice(0,-5); g=min(capgap(d[w],r1[w],STD),capgap(d,r1,TB['V5']),capgap(d,r1,TB['D-48']),*[float((B.dbox(d[w],*BOX[m])-r1[w]).min()) for m in BOX])
        if g<=b[0]: continue
        a=max((float((dist(q[w,0]-XP,q[w,1],q[w,2],qq)-r1[w]).min()),qq) for z,qq in raised()); g=min(g,a[0]); b=max(b,(round(g,2),s,[round(v,1) for v in k],[round(dg(v)) for v in a[1]]))
    D['targets'][n]=b; print('  ',n,b)
# bracket: from the front right of the swing post to the rake post, clear of the tower corner
for nm,a0 in (('straight',(1.55,-.18)),('from the cheek front',(1.80,-.42))):
    q=np.array([[a0[0]+t*(PV[0]-a0[0]),a0[1]+t*(PV[1]-a0[1]),z] for t in np.linspace(0,.85,14) for z in (3.0,3.2,3.35)]); g=min((round(min(float((B.dbox(yoke(q,s),*BOX[k])-.16).min()) for k in('fixed torso, low box','fixed torso, tower','cab, moved')),2),s) for s in range(-42,43,3)); l=min(round(capgap(yoke(q,s),.16,LEG35),2) for s in range(-42,43,3)); f=q[q[:,1]<-.72]; a=min(round(float((dist(f[:,0]-XP,f[:,1],f[:,2],qq)-.16).min()),2) for qq in HP.values()); D['bracket '+nm]=dict(torso_cab=g,legs=l,cutting_arm_outboard_0p72=a); print('bracket',nm,D['bracket '+nm])
# way from park to each target, yoke and cutting arm already placed
W={}
for n,b in D['targets'].items():
    if b[0]<0: continue
    s,k,qa=b[1],b[2],tuple(rd(v) for v in b[3]); best=(-9,)
    for o,f in {'stick, then boom, swing':(lambda t:max(0,2*t-1),lambda t:min(1,2*t),lambda t:max(0,2*t-1)),'boom and stick, then swing':(lambda t:min(1,2*t),lambda t:min(1,2*t),lambda t:max(0,2*t-1)),'swing first':(lambda t:max(0,2*t-1),lambda t:max(0,2*t-1),lambda t:min(1,2*t)),'together':(lambda t:t,)*3,'swing, stick, then boom':(lambda t:max(0,2*t-1),lambda t:min(1,2*t),lambda t:min(1,2*t))}.items():
        g=9
        for t in np.linspace(0,1,15):
            q1=PK[0]+(k[0]-PK[0])*f[0](t); ph=130+(k[0]-k[1]-130)*f[1](t); q,r1=rake(q1,q1-ph,PK[2]+(k[2]-PK[2])*f[2](t),0,PV,Z); d=yoke(q,s); w=slice(0,-5); g=min(g,capgap(d[w],r1[w],STD),capgap(d,r1,TB['V5']),capgap(d,r1,TB['D-48']),*[float((B.dbox(d[w],*BOX[m])-r1[w]).min()) for m in BOX],float((dist(q[w,0]-XP,q[w,1],q[w,2],qa)-r1[w]).min()))
            if g<best[0]: break
        best=max(best,(round(g,2),o))
    W[n]=best
D['way']=W; print('way from park:',W); json.dump(D,open(HERE/'yoke_data.json','w'),indent=1,default=str)
