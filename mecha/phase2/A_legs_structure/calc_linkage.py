"""Leg linkage: do cylinders, eyes, lugs, tibia, femur and coxa foul each other over the whole pose envelope?
Every part is a prism: a convex outline in the leg plane times a range of |t| (distance from the leg centre plane). Two parts are checked only where their |t| ranges come within TT of each other.
Run: python calc_linkage.py"""
from legforce import *; from design import *
hull_=lambda P_: P_
def circ(c,r,n=20): a=np.arange(n)*2*PI/n; return np.stack([c[0]+r/math.cos(PI/n)*np.cos(a),c[1]+r/math.cos(PI/n)*np.sin(a)],1)
def bar_(a,b,w0,w1=None): e=(b-a)/np.linalg.norm(b-a); m=np.array([-e[1],e[0]]); w1=w1 or w0; return np.array([a+m*w0,b+m*w1,b-m*w1,a-m*w0])
def gap(A,B):
    """distance between convex outlines; negative overlap depth if they cross"""
    pen=-1e9
    for Q in (A,B):
        d=np.roll(Q,-1,0)-Q; n=np.stack([d[:,1],-d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; a,b=A@n.T,B@n.T; s=np.maximum(b.min(0)-a.max(0),a.min(0)-b.max(0)); pen=max(pen,s.max())
    if pen<=0: return pen
    def pe(P_,Q): q=np.roll(Q,-1,0)-Q; w=P_[:,None]-Q[None]; t=np.clip((w*q).sum(2)/(q*q).sum(1),0,1); return np.linalg.norm(w-t[:,:,None]*q,axis=2).min()
    return min(pe(A,B),pe(B,A))
TT=.012; TF=lambda s:np.interp(s,*FTOP); BF=lambda s:np.interp(s,*FBOT); HT=lambda x:np.interp(x,*TH)
RB={'hip':BO['hip']*.6,'knee':BO['knee']*.6}; STK={'hip':(.108,.017,.090,.110,.025,.125),'knee':(.140,.017,.110,.130,.025,.140)}      # assumed end-fitting stack: base eye radius, end wall, piston, gland, weld, rod eye radius
BEND={k:sum(STK[k][:4])+LK[k]['stroke_m']+{'hip':.06,'knee':.02}[k] for k in STK}      # base pin to the outer face of the gland
NECK={'hip':.06,'knee':.02}      # solid neck between base eye and barrel, so the barrel clears the arm plates
LMIN=LCL; EY={'hip':(EYR['hb'],EYR['hl']),'knee':(EYR['kb'],EYR['kl'])}      # barrel radius = 1.2 x bore / 2; eye radii
def cyl_(a,b,wh,t0,t1,te,nm):
    L=np.linalg.norm(b-a); e=(b-a)/L; r0,r1=EY[wh]; end=BEND[wh]; rr=ROD[wh]/2
    return [(nm+' barrel',bar_(a+e*(r0+NECK[wh]),a+e*end,RB[wh]),t0,t1),(nm+' rod',bar_(a+e*end,b,rr),(t0+t1)/2-rr if t0>0 else 0,(t0+t1)/2+rr if t0>0 else rr),(nm+' base eye',circ(a,r0),*te),(nm+' rod eye',circ(b,r1),*te)]
def parts(r,d):
    p=pose(r,d,1,0,0); c=lambda k:p[k][0][[0,2]]; u,n,v=c('u'),c('n'),c('v'); w=np.array([-v[1],v[0]]); kn=c('knee'); F=lambda s,m:s*u+m*n; T=lambda x,m:kn+x*v+m*w; hb=FB/2; tb=TB[1][0]/2; o={}
    ss=[.0,.10,.25,.45,.60,1.0,1.40,1.85]; o['femur']=[('femur',np.array([F(a,BF(a)),F(b,BF(b)),F(b,TF(b)),F(a,TF(a))]),0,hb) for a,b in zip(ss,ss[1:])]+[('femur knee hub',circ(kn,.1075),0,.21),('femur hip hub',circ(np.zeros(2),.1125),0,.21)]
    o['bracket']=[('knee-cylinder bracket',np.array([F(SK-.20,BF(.3)),F(SK-KBR,NK),F(SK-.05,NK-KBR),F(SK+.05,NK-KBR),F(SK+KBR,NK),F(SK+.26,BF(.7))]),KBT[0],KBT[1]),('knee-cylinder base pin end',circ(F(SK,NK),.075),0,PIN['kneebase']['L']/2)]
    o['hiplug']=[('hip lug boss',circ(F(HL,0),.125),hb,HBS),('hip lug pin',circ(F(HL,0),.085),hb,PIN['hiplug']['L']/2)]
    o['hipcyl']=cyl_(BASE_H[[0,2]],c('lugh'),'hip',EH-RB['hip'],EH+RB['hip'],(EH-EYE/2,EH+EYE/2),'hip cylinder')
    o['kneecyl']=cyl_(c('basek'),c('lugk'),'knee',0,RB['knee'],(0,EYEK/2),'knee cylinder')
    xs=[0,.15,XH,TZ,1.25,1.5]; ti=tb-TTW1
    o['tibia cheeks']=[('tibia cheek',circ(kn,.15),ti,tb)]+[('tibia cheek',np.array([T(a,-HT(a)/2),T(b,-HT(b)/2),T(b,HT(b)/2),T(a,HT(a)/2)]),ti,tb) for a,b in zip(xs[:3],xs[1:4])]
    sg=1. if (w@(c('lugk')-kn-XL*v))>0 else -1.      # outboard side of the tibia (the knee lug is offset outboard)
    o['tibia box']=[('tibia box below the opening',np.array([T(a,-HT(a)/2),T(b,-HT(b)/2),T(b,HT(b)/2),T(a,HT(a)/2)]),0,ti) for a,b in zip(xs[3:],xs[4:])]
    o['tibia outer flange']=[('tibia outer flange',np.array([T(a,sg*HT(a)/2),T(b,sg*HT(b)/2),T(b,sg*(HT(b)/2-TTF1)),T(a,sg*(HT(a)/2-TTF1))]),0,ti) for a,b in ((XFL,.25),(.25,XH),(XH,TZ))]
    o['knee pin']=[('knee pin and keeper',circ(kn,.085),tb,.29)]; o['kneelug']=[('knee lug boss and pin',circ(c('lugk'),.115),ti-.03,.27)]
    ch=CBW/2; o['coxa cheeks']=[('coxa cheek eye',circ(np.zeros(2),.165),ch-.055,ch+.005),('coxa cheek',np.array([[-.20,-CH/2],[.02,-CH/2],[.165,-.06],[.165,.06],[.02,CH/2],[-.20,CH/2]]),ch-CTW,ch)]
    o['coxa box']=[('coxa box',np.array([[-.61,-CH/2],[-.20,-CH/2],[-.20,CH/2],[-.61,CH/2]]),0,ch),('coxa decks',np.array([[-.2,CH/2-CTT],[.0,CH/2-CTT],[.0,CH/2],[-.2,CH/2]]),0,ch),('coxa bottom flange',np.array([[-.2,-CH/2],[-.03,-CH/2],[-.03,-CH/2+CTB],[-.2,-CH/2+CTB]]),0,ch)]
    o['yaw bracket']=[('lower yaw bracket',np.array([[-.85,-.44],[-.24,-.44],[-.24,-.28],[-.85,-.28]]),0,.45),('upper yaw bracket',np.array([[-.85,.28],[-.24,.28],[-.24,.44],[-.85,.44]]),0,.45)]
    A=BASE_H[[0,2]]; o['coxa arms']=[('coxa cylinder arm',bar_(np.array([ARMR,.30]),A,ARM[0]/2,.11),.252,.27),('coxa cylinder arm',bar_(np.array([ARMR,.30]),A,ARM[0]/2,.11),.392,.41)]
    return o,p
PAIRS=[('kneecyl',k) for k in ('femur','hiplug','hipcyl','coxa cheeks','coxa box','yaw bracket','tibia box','tibia outer flange','knee pin','coxa arms')]+[('hipcyl',k) for k in ('coxa arms','femur','bracket','tibia cheeks','tibia box','knee pin','kneelug','coxa cheeks','coxa box','yaw bracket')]+[('bracket',k) for k in ('coxa cheeks','coxa box','yaw bracket','tibia cheeks','coxa arms')]+[('hiplug',k) for k in ('tibia cheeks','coxa arms','kneelug')]+[('femur',k) for k in ('coxa box','tibia box','yaw bracket','tibia outer flange','coxa arms')]+[('tibia cheeks',k) for k in ('coxa cheeks','coxa box','yaw bracket')]
SKIP={('hip cylinder base eye','coxa cylinder arm'),('hip cylinder rod eye','hip lug boss'),('hip cylinder rod eye','hip lug pin')}
def foul(rr,dd):
    w={}
    for r in rr:
        for d in dd:
            if math.hypot(r,Hh+d)>A_+B_-.03: continue
            o,p=parts(r,d)
            if not all(LMIN[k]-.01<=p['L'+k[0]][0]<=LMIN[k]+LK[k]['stroke_m']+.01 for k in LMIN): continue      # outside the stroke
            for a,b in PAIRS:
                for na,qa,a0,a1 in o[a]:
                    for nb,qb,b0,b1 in o[b]:
                        dt=max(b0-a1,a0-b1)
                        if dt>=TT: g=9.
                        else: g=gap(qa,qb); g=math.hypot(g,dt) if g>0 and dt>0 else (dt if g<=0 and dt>0 else g)
                        k=(na,nb)
                        if k in SKIP: continue
                        if g<w.get(k,(9,))[0]: w[k]=(g,r,d,math.degrees(p['th'][0]))
    return w
if __name__=='__main__':
    R={}
    for nm,rr,dd in (('W1 envelope, reach 1.40-1.86, foot +/-0.93',np.linspace(*RR,9),np.linspace(-.93,.93,31)),('wide envelope, reach 1.07-2.03, foot +/-0.93, inside the strokes',np.linspace(1.07,2.03,13),np.linspace(-.93,.93,31))):
        w=foul(rr,dd); print(f'\n== {nm}: smallest gap of {len(w)} part pairs, m'); cy={k:v for k,v in w.items() if 'cylinder' in k[0] and 'bracket' not in k[0] or 'bracket' in k[1]}
        for k,v in sorted(w.items(),key=lambda x:x[1][0])[:12]: print(f'  {k[0]:28s} to {k[1]:28s} {v[0]:7.3f}  at reach {v[1]:.2f}, foot {v[2]:+.2f}, femur {v[3]:.0f} deg')
        gp=lambda k: any(q in ' '.join(k) for q in ('tibia','coxa','yaw'))      # pairs with a part package G now shapes: revision 4 outlines here, G's own check governs
        for lab,sel in (('pairs of A and B parts',lambda k: not gp(k)),('pairs with a tibia, coxa or bracket (package G)',gp)):
            v_={k:x for k,x in w.items() if sel(k)}; k=min(v_,key=lambda q:v_[q][0]); g=v_[k][0]; R[nm+': '+lab]=(g,.010,'m','OK' if g>=.010 else 'G' if gp(k) else 'FAIL',' to '.join(k)); print(f'  {lab}: smallest gap {g:.3f} m, {k[0]} to {k[1]}, limit 0.010  {R[nm+": "+lab][3]}')
        for a,b in (('hip cylinder','bracket'),('hip cylinder','knee'),('knee cylinder','hip lug'),('hip cylinder','tibia'),('knee cylinder','lower yaw'),('knee cylinder','coxa'),('knee-cylinder','coxa')):
            v=[x[0] for q,x in w.items() if q[0].startswith(a) and b in q[1]]; print(f'    {a} group to {b}: '+(f'{min(v):.3f} m' if v and min(v)<9 else 'apart sideways, never in the same plane'))
    t=(EH-RB['hip'])-RB['knee']; print(f' hip barrel to knee barrel, sideways: {t:.3f} m; hip barrel to femur side {EH-RB["hip"]-FB/2:.3f} m; hip rod eye to tibia cheek, sideways {EH-EYE/2-TB[1][0]/2:.3f} m'); R['hip barrel to femur side']=(EH-RB['hip']-FB/2,.010,'m','OK' if EH-RB['hip']-FB/2>=.010 else 'FAIL')
    b=(SK,NK); print(f' knee-cylinder base pin at {SK:.3f} m along the femur, {-NK:.3f} m below its line; {math.hypot(*b):.3f} m from the hip pin; hip lug pin to knee pin {A_-HL:.2f} m, hip lug to knee-cylinder lug at least '+f"{min(np.linalg.norm(p_['lugh']-p_['lugk'],axis=1).min() for p_ in [pose(np.linspace(1.07,2.03,25)[:,None].repeat(25,1).ravel(),np.tile(np.linspace(-.6,.93,25),25),1,0,0)]):.2f} m")
    for nm,r,d in (('swing foot 0.65 m up, reach 1.3-1.65',(1.3,1.5,1.65),-.65),('transport fold, reach 1.00, ankle 0.60 below the hip',(1.0,),.6-Hh),('transport fold, reach 1.15, ankle 0.70 below the hip',(1.15,),.7-Hh)):
        p=pose(np.array(r),d,1,0,0); ok=p['Lh'].min()>=LMIN['hip']-1e-3 and p['Lk'].min()>=LCL['knee']-1e-3; print(f" {nm}: hip {p['Lh'].min():.3f}-{p['Lh'].max():.3f}, knee {p['Lk'].min():.3f}-{p['Lk'].max():.3f} m  {'inside the strokes' if ok else 'OUTSIDE the strokes'}")
    # where the full wide rectangle leaves the stroke
    m=[(r,min([d for d in np.linspace(-.93,.93,94) if LMIN['knee']-1e-3<=pose(r,d,1,0,0)['Lk'][0]<=LMIN['knee']+LK['knee']['stroke_m']+1e-3 and LMIN['hip']-1e-3<=pose(r,d,1,0,0)['Lh'][0]<=LMIN['hip']+LK['hip']['stroke_m']+1e-3]),max([d for d in np.linspace(-.93,.93,94) if LMIN['knee']-1e-3<=pose(r,d,1,0,0)['Lk'][0]<=LMIN['knee']+LK['knee']['stroke_m']+1e-3 and LMIN['hip']-1e-3<=pose(r,d,1,0,0)['Lh'][0]<=LMIN['hip']+LK['hip']['stroke_m']+1e-3])) for r in (1.07,1.2,1.3,1.4,1.86,1.95,2.03)]; print(' ankle depth below the hip that the strokes allow, m:',', '.join(f'reach {r}: {Hh+a:.2f}-{Hh+b:.2f}' for r,a,b in m))
    json.dump(R,open(H/'results_linkage.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
