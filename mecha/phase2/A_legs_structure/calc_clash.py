"""All-pairs clash test. Every plate, pin, bolt group, ring, cylinder and piece of equipment is a set of convex solids; EVERY pair of bodies that are not one weldment is tested over slew +/-40 deg, leg yaw +/-35 deg and leg poses.
Distance: separating planes along face normals and edge pairs (never larger than the true gap, so it errs on the safe side), then an exact closest-point solution for pairs below 60 mm. Bodies that are meant to touch are listed in JOINED with the reason and printed.
Run: python calc_clash.py (about 1 min)"""
from legforce import *; from design import *; import numba as nb, itertools, frame_mesh as fm, calc_torso_fe as ct; from calc_linkage import parts as legparts; from scipy.optimize import nnls
rd=math.radians; AXS=np.array([C['slew']['axis'][0],0.,0.]); R={}
def ears(P):
    """triangles of a simple polygon (n x 2)"""
    P=[tuple(p) for p in P]; ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1])); P=P if ar>0 else P[::-1]; o=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if all(cr(P[i-1],P[i],P[(i+1)%len(P)])>=-1e-9 for i in range(len(P))): return [np.array(P)]
    while len(P)>3:
        for i in range(len(P)):
            a,b,c=P[i-1],P[i],P[(i+1)%len(P)]
            if cr(a,b,c)>1e-12 and not any(cr(a,b,q)>=-1e-12 and cr(b,c,q)>=-1e-12 and cr(c,a,q)>=-1e-12 for q in P if q not in (a,b,c)): o.append(np.array([a,b,c])); P.pop(i); break
        else: P.pop(0)
    return o+[np.array(P)]
def solid(V,N,E): return dict(V=np.array(V,float),N=np.array(N,float),E=np.array(E,float))
def prism(Q,n,t0,t1):
    """convex polygon Q (n x 3) pushed along unit n from t0 to t1"""
    Q=np.array(Q,float); n=np.array(n,float); d=np.roll(Q,-1,0)-Q; l=np.linalg.norm(d,axis=1); d=d[l>1e-6]/l[l>1e-6][:,None]; return solid(np.vstack([Q+t0*n,Q+t1*n]),np.vstack([np.cross(d,n),n[None]]),np.vstack([d,n[None]]))
def box(x0,x1,y0,y1,z0,z1): return prism([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,1),0,z1-z0)
def tube(a,b,r,n=12): a,b=np.array(a,float),np.array(b,float); w=(b-a)/np.linalg.norm(b-a); u=np.cross(w,(0,0,1) if abs(w[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); v=np.cross(w,u); q=np.arange(n)*2*PI/n; return prism(a+r/math.cos(PI/n)*(np.cos(q)[:,None]*u+np.sin(q)[:,None]*v),w,0,np.linalg.norm(b-a))
def ringp(c,ri,ro,z0,z1,n=72,skip=lambda a:False): return [prism([(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z0) for r,a in ((ri,q),(ro/math.cos(PI/n),q),(ro/math.cos(PI/n),q+2*PI/n),(ri,q+2*PI/n))],(0,0,1),0,z1-z0) for q in np.arange(n)*2*PI/n if not skip(q+PI/n)]
def plate(p,mir=False):
    """a plate of the shell models (mm) as solids; rectangular cut-outs split the plate"""
    t=p['t']/1e3; m=np.array([1,-1 if mir else 1,1])
    if 'cyl' in p: x,y,z0,z1,r=[v/1e3 for v in p['cyl']]; return ringp((x,y),r-t/2,r+t/2,z0,z1)
    if 'ring' in p: x,y,z,ro,ri=[v/1e3 for v in p['ring']]; return ringp((x,y),ri,ro,z-t/2,z+t/2)
    if 'ringy' in p:      # eye ring in an upright plate, 16 flat pieces
        x,y,z,ro,ri=[v/1e3 for v in p['ringy']]; sh=(t-TO['tl'])/2*np.sign(y) if p['name'].startswith('lift') else 0.; y=(y+sh)*m[1]; A_=np.arange(17)*PI/8; return [prism([(x+r_*math.cos(a),y-t/2,z+r_*math.sin(a)) for r_,a in ((ri,u),(ro,u),(ro,v),(ri,v))],(0,1,0),0,t) for u,v in zip(A_,A_[1:])]      # the lift eyes are thicker on the outer side only: 130 mm stays free for the 110 mm cylinder eye
    Q=np.array(p['pts'],float)/1e3; e1=Q[1]-Q[0]; e1/=np.linalg.norm(e1); n=next(np.cross(e1,q-Q[0]) for q in Q[2:] if np.linalg.norm(np.cross(e1,q-Q[0]))>1e-6); n/=np.linalg.norm(n); e2=np.cross(n,e1); q2=(Q-Q[0])@np.stack([e1,e2],1); cuts=[((np.array(c,float)/1e3-Q[0])@np.stack([e1,e2],1)) for c in p.get('cuts',[])]; o=[]
    if cuts:      # rectangles only: cut the outline into a grid and keep cells outside every opening
        X=sorted({q2[:,0].min(),q2[:,0].max()}|{v for c in cuts for v in (c[:,0].min(),c[:,0].max()) if q2[:,0].min()<v<q2[:,0].max()}); Y=sorted({q2[:,1].min(),q2[:,1].max()}|{v for c in cuts for v in (c[:,1].min(),c[:,1].max()) if q2[:,1].min()<v<q2[:,1].max()})
        for a,b in zip(X,X[1:]):
            for c_,d in zip(Y,Y[1:]):
                g=((a+b)/2,(c_+d)/2)
                if not any(c[:,0].min()<g[0]<c[:,0].max() and c[:,1].min()<g[1]<c[:,1].max() for c in cuts): o.append(np.array([(a,c_),(b,c_),(b,d),(a,d)]))
    else: o=ears(q2)
    return [prism((Q[0]+q@np.stack([e1,e2]))*m,n*m,-t/2,t/2) for q in o]
@nb.njit(cache=True,fastmath=True)
def sat(VA,NA,EA,VB,NB_,EB):
    best=-1e9
    for s in range(3):
        nA=len(NA) if s==0 else len(NB_) if s==1 else len(EA)*len(EB)
        for k in range(nA):
            if s==0: x,y,z=NA[k,0],NA[k,1],NA[k,2]
            elif s==1: x,y,z=NB_[k,0],NB_[k,1],NB_[k,2]
            else:
                a,b=EA[k//len(EB)],EB[k%len(EB)]; x=a[1]*b[2]-a[2]*b[1]; y=a[2]*b[0]-a[0]*b[2]; z=a[0]*b[1]-a[1]*b[0]; l=(x*x+y*y+z*z)**.5
                if l<1e-6: continue
                x/=l;y/=l;z/=l
            a0=b0=1e9; a1=b1=-1e9
            for v in VA: d=v[0]*x+v[1]*y+v[2]*z; a0=min(a0,d); a1=max(a1,d)
            for v in VB: d=v[0]*x+v[1]*y+v[2]*z; b0=min(b0,d); b1=max(b1,d)
            best=max(best,b0-a1,a0-b1)
    return best
def exact(A,B): n,m=len(A['V']),len(B['V']); c=A['V'].mean(0); M=np.vstack([np.hstack([(A['V']-c).T,-(B['V']-c).T]),np.r_[np.ones(n),np.zeros(m)]*1e3,np.r_[np.zeros(n),np.ones(m)]*1e3]); return nnls(M,np.r_[0,0,0,1e3,1e3])[1]
@nb.njit(cache=True)
def aabb(LA,HA,LB,HB,m):
    o=[]
    for i in range(len(LA)):
        for j in range(len(LB)):
            if LA[i,0]<HB[j,0]+m and LB[j,0]<HA[i,0]+m and LA[i,1]<HB[j,1]+m and LB[j,1]<HA[i,1]+m and LA[i,2]<HB[j,2]+m and LB[j,2]<HA[i,2]+m: o.append((i,j))
    return o
class Set:
    """bodies: {name: [solids]} moved together"""
    def __init__(s,B): s.n=[k for k,v in B.items() for _ in v]; s.p=[q for v in B.values() for q in v]; s.box()
    def box(s): s.lo=np.array([q['V'].min(0) for q in s.p]); s.hi=np.array([q['V'].max(0) for q in s.p])
    def moved(s,M,t,c=(0,0,0)): o=Set.__new__(Set); o.n=s.n; M=np.array(M); c=np.array(c,float); o.p=[dict(V=(q['V']-c)@M.T+c+t,N=q['N']@M.T,E=q['E']@M.T) for q in s.p]; o.box(); return o
RZ=lambda a: np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
W={}; MAXD=.30; NT=[0]
NOTEST='CLASH_NOTEST' in __import__('os').environ      # make_figure.py uses the solids only
def test(A,B,state,same=False):
    if NOTEST: return
    for i,j in aabb(A.lo,A.hi,B.lo,B.hi,MAXD):
        if same and (j<=i or A.n[i]==B.n[j]): continue
        k=(A.n[i],B.n[j]) if A.n[i]<=B.n[j] else (B.n[j],A.n[i]); w=W.get(k,(MAXD,))[0]; NT[0]+=1
        g=sat(A.p[i]['V'],A.p[i]['N'],A.p[i]['E'],B.p[j]['V'],B.p[j]['N'],B.p[j]['E'])
        if g<w:
            if 0<g<.06: g=max(g,exact(A.p[i],B.p[j]))
            if g<w: W[k]=(g,state)
# ================================================================= bodies
c_=CAT; ax=tuple(AXS[:2]); F={}; FP=fm.plates(); weld=lambda n: 'yaw bracket' if n.startswith('bracket') else 'bay plates inside the frame (G)' if n.startswith(('contin','bay','yaw tray')) and n!='bay web' else 'frame side web' if n=='bay web' else 'frame bottom deck' if n=='bottom frame' else 'frame bulkheads' if n=='ring gusset' else None if n.startswith('catcher') or n in('seat ring','seat step') else 'frame ring drum' if n in('ring drum',) else 'frame bulkheads' if n.startswith('bulk') else 'frame stiffeners' if n=='stiffener' else 'frame bottom deck' if 'bottom' in n else 'frame deck' if 'deck' in n else 'frame side web'
skip_=lambda a: math.cos(a)<0 and .37<.95*abs(math.sin(a))<.78      # drum windows for the slew cylinders
for p in FP:
    k=weld(p['name'])
    if k is None or 'ringy' in p: continue
    if p['name']=='bay deck zone': d_=(p['t']-(STT if p['pts'][0][2]>1700 else STT)*1e3)/2*(-1 if p['pts'][0][2]>1700 else 1); p=dict(p,pts=[(a,b,c+d_) for a,b,c in p['pts']])      # thicker plates grow into the spine, outside faces flush (request to package G)
    if p['name'] in ('bulkhead 1.85','bulkhead 0.15') and p['t']>18: d_=(p['t']-18)/2*(1 if '1.85' in p['name'] else -1); p=dict(p,pts=[(a+d_,b,c) for a,b,c in p['pts']],cuts=[[(a+d_,b,c) for a,b,c in q] for q in p.get('cuts',[])])      # faces toward the slew ring stay where they were
    if p['name'] in ('side web','hoop to ring zone') and p['t'] in (FTX*1e3,FIN['zone'][0][2]*1e3) and max(abs(q[1]-p['pts'][0][1]) for q in p['pts'])<1: p=dict(p,pts=[(a,b+math.copysign(1. if p['t']<13 else 3.,b),c) for a,b,c in p['pts']])      # thicker web grows outward
    if p['name']=='hoop to ring zone' and max(abs(q[2]-p['pts'][0][2]) for q in p['pts'])<1: d_=(p['t']-FTD*1e3)/2*(-1 if p['pts'][0][2]>1700 else 1); p=dict(p,pts=[(a,b,c+d_) for a,b,c in p['pts']])      # thicker deck grows inward
    if p['name']=='bulkhead 1.85 inner': d_=(p['t']-BHR*1e3)/2; p=dict(p,pts=[(a+d_,b,c) for a,b,c in p['pts']],cuts=[[(a+d_,b,c) for a,b,c in q] for q in p['cuts']])      # the thicker insert grows away from the slew ring, clear of the lip ring bolts
    if p['name'].startswith('deck inside'): s=plate(p); F.setdefault(k,[]).extend(s); continue
    if k=='frame deck' or p['name']=='bay deck zone' and p['holes']:      # decks stop at the seat ring
        q=np.array(p['pts'])/1e3; x0,x1=q[:,0].min(),q[:,0].max(); y1=q[:,1].max(); t=p['t']/2e3; z=q[0,2]
        for sg in (1,-1):
            for a in np.linspace(x0,x1,max(2,int((x1-x0)/.12)+1))[:-1]:
                b=a+(x1-x0)/max(1,int((x1-x0)/.12)); m_=min(abs(a-1),abs(b-1)) if (a-1)*(b-1)>0 else 0.; y0=math.sqrt(max(0,.98**2-m_**2)) if m_<.98 else 0.; F.setdefault(k,[]).append(box(a,b,*sorted((sg*y0,sg*y1)),z-t,z+t))
        continue
    if p['name']=='ring drum': F[k]=ringp(ax,.943,.957,1.90,2.044,72,skip_); continue
    if 'cyl' in p or 'ring' in p: F.setdefault(k,[]).extend(plate(p)); continue
    if p['name']=='stiffener' and p['pts'][0][2]>1700:      # deck stiffeners run full height outside the ring drum and stop at it
        q=np.array(p['pts'])/1e3; y=q[0,1]
        for sg in ((1,-1) if y else (1,)):
            F.setdefault(k,[]).append(box(q[:,0].min(),q[:,0].max(),sg*y-STFT/2,sg*y+STFT/2,FZT-FTD-STFH,FZT-FTD))
        continue
    for mir in (False,True): F.setdefault(k,[]).extend(plate(p,mir))
# things fixed to the frame
xs=[BL['x0']+BL['pitch']*i for i in range(BL['n'][0])]; zt_=FZB-BL['gap']; F['ballast blocks, all 14']=[box(x,x+BL['lx'],*sorted((s*.015,s*(.015+BL['ly']))),zt_-BL['t'],zt_) for x in xs for s in (1,-1)]
F['ballast bolts and nut plates']=[box(x+a-BNP/2,x+a+BNP/2,*sorted((s*(b-BNP/2),s*(b+BNP/2))),FZB+FTBW,FZB+.047) for x in xs for s in (1,-1) for a in BBA for b in BBB]
F['frame seat ring']=ringp(ax,.866,.980,c_['zs']-c_['ts'],2.135)+ringp(ax,c_['bi'],.866,c_['zs']-c_['ts'],c_['zs']); F['catcher lip ring']=ringp(ax,c_['bi'],c_['ro'],c_['zs'],c_['z0'])+ringp(ax,c_['rl'],c_['ro'],c_['z0'],c_['l0'])+ringp(ax,c_['ri'],c_['ro'],c_['l0'],c_['l1']); F['lip ring bolts, heads']=[tube((1+r*math.cos(rd(a)),r*math.sin(rd(a)),c_['zs']-c_['ts']-.023),(1+r*math.cos(rd(a)),r*math.sin(rd(a)),c_['zs']-c_['ts']),.030,6) for r,a in hook_bolts()]
F['slew ring, inner']=ringp(ax,RING['Di']/2,.944,ZB-.154,ZB-.004); F['walkway, left']=[box(WK[0],WK[1],WK[2],WK[3],2.10,2.13)]+[box(x-.04,x+.04,1.05,WK[3],2.02,2.10) for x in (-.62,.20)]; F['walkway, right']=[box(WK[0],WKR,-WK[3],-WK[2],2.10,2.13)]+[box(x-.04,x+.04,-WK[3],-1.05,2.02,2.10) for x in (-.62,-.12)]
for s,n in ((1,'left'),(-1,'right')): F[f'ladder, {n}, dropped']=[box(LAD[0],LAD[1],*sorted((s*WK[3],s*(WK[3]+.08))),.38,2.13)]; F[f'ladder, {n}, slid up']=[box(LAD[0],LAD[1],*sorted((s*WK[3],s*(WK[3]+.14))),1.20,2.13)]
F['valve cover (B)']=[box(COV[0],COV[1],-COV[2],COV[2],COV[3]-.03,COV[3])]; F['slew cylinder base pins and brackets']=[box(-.87,-.68,*sorted((s*.56,s*.74)),SCZ-.09,SCZ+.09) for s in (1,-1)]
sb=rd(STOP['deg']); off=STOP['lug']/2; F['slew stop blocks']=[prism((RZ(q+d*sb)@np.array([(r,d*w,0) for r,w in ((STOP['r'][0],off),(STOP['r'][1],off),(STOP['r'][1],off+STOP['blk']),(STOP['r'][0],off+STOP['blk']))]).T).T+[*ax,FZT],(0,0,1),0,STOP['z'][1]-FZT) for q in (0,PI) for d in (1,-1)]
F['slew travel lock housings']=[tube((1+s*sum(STOP['r'])/2,0,1.80),(1+s*sum(STOP['r'])/2,0,2.15),.070) for s in (1,-1)]
# CR-B21 and the rest of package B's equipment: ENVELOPES ARE MY ASSUMPTIONS, positions follow the mass list. B to confirm
EQ={'cooler, 4.1 m2 core':[box(-4.10,-3.60,-.98,.98,2.18,4.28)],'engine X12':[box(-3.55,-2.30,-.50,.50,2.18,3.40)],'engine aftertreatment':[box(-3.45,-2.35,.55,1.00,2.18,3.00)],'pump line, 1.45 m':[box(-2.29,-.85,-.27,.27,2.45,2.95)],'fuel and DEF tank':[box(-2.20,-1.31,.30,.98,2.18,3.10)],'oil tank':[box(-2.20,-1.31,-.98,-.30,2.18,2.95)],'two suction wells':[tube((x,-.52,1.97),(x,-.52,2.17),.10) for x in (-2.08,-1.56)],
 'roll frame feet, 180 mm tube on a plate (D)':[box(x-(.20 if x>-3 else .012),x+.20,*sorted((s*1.00,s*1.18)),2.13,2.17) for x in RFX for s in (1,-1)]+[box(x-.09,x+.09,*sorted((s*1.01,s*1.19)),2.17,2.60) for x in RFX for s in (1,-1)],
 'central valves under the cover':[box(-1.00,-.57,-.95,.95,2.16,2.35)],'swing accumulators 2 x 32 l':[tube((-5.50,y,2.272),(-4.12,y,2.272),.115) for y in (.43,-.43)],'prefill accumulators, rear, 50 l':[tube((-5.50,y,2.299),(-4.12,y,2.299),.14) for y in (.80,-.80)],'prefill accumulators, front, 50 l':[tube((1.90,y,1.52),(3.37,y,1.52),.14) for y in (.75,-.75)],'stance accumulator 20 l':[tube((-5.50,0,2.30),(-4.60,0,2.30),.115)],
 'prefill ring line, 76 mm':[tube((-5.35,s*.085,1.560),(4.70,s*.085,1.560),.038) for s in (1,-1)],'leg valve banks (8)':[box(x-.55,x-.15,*sorted((s*.62,s*1.02)),1.50,1.80) if x<0 else box(x-.95,x-.52,*sorted((s*.62,s*1.02)),1.50,1.80) for x in (4.5,-1.83,-5.0) for s in ()]}
EQ['leg valve banks (8)']=[box(a,a+.42,*sorted((s*.60,s*1.00)),1.69,2.01) for a in (3.55,2.35,-1.335,-4.45) for s in (1,-1)]
EQ['yaw cylinders (16)']=[tube((x+q*.295,s*.35,Hh),(x+q*.31,s*1.05,Hh),.095) for x in (4.5,1.33,-1.83,-5.0) for q in (1,-1) for s in (1,-1)]
FI=dict(F); FI.update(EQ)
Tp={}; tw=lambda n: 'catcher hook ring' if n.startswith('hook') else 'slew crank' if n=='crank tube' else 'cab mount beams' if n.startswith('cab') else 'rake post box' if n.startswith('rake') else 'lift base tube' if n.startswith('lift') else 'shoulder forks' if n.startswith('shoulder') else 'torso base plate' if n.startswith('base') else 'torso main and cross plates'
for p in ct.plates():
    if p['name']=='lift lug flange, lower': p=dict(p,pts=[(a,b,c+(p['t']-TO['tb']*1e3)/2) for a,b,c in p['pts']])      # flush with the underside of the base plate
    if p['name']=='shoulder cheek, fillet': p=dict(p,pts=[(q[0],q[1]*.4075/.4255,q[2]) for q in p['pts']])      # stands on the inner half of the eye block
    k=tw(p['name'])
    if k=='catcher hook ring' or k=='torso base plate' and p['name']!='base plate, front': continue
    if k=='torso base plate': q_=dict(p,pts=[(a,b,c+(p['t']-TO['tb']*1e3)/2) for a,b,c in p['pts']],cuts=[[(a,b,c+(p['t']-TO['tb']*1e3)/2) for a,b,c in u] for u in p.get('cuts',[])]); front_=plate(q_); continue      # undersides flush
    Tp.setdefault(k,[]).extend(plate(p))
Tp['catcher hook ring']=ringp(ax,c_['rb'],c_['rw'],c_['zb'],c_['zt'])+ringp(ax,c_['rw'],c_['rf'],c_['zb'],c_['zf'])+ringp(ax,c_['rw'],c_['rf'],c_['zc'],c_['zt']); Tp['torso base plate']=ringp(ax,.25,.795,ZB,ZB+TO['td'])+ringp(ax,.795,.9525,ZB,ZB+.022)+ringp(ax,.9525,1.0225,ZB-.0005,ZB+.040)+[prism(np.array([(1+r*math.cos(a),max(-1.12,min(1.12,r*math.sin(a))),ZB) for r,a in ((1.0225,q),(1.30,q),(1.30,q+PI/18),(1.0225,q+PI/18))]),(0,0,1),0,.022) for q in np.arange(36)*PI/18]
Tp['torso base plate']+=front_; Tp['slew ring, outer']=ringp(ax,.952,RING['Da']/2,ZB-.150,ZB); Tp['slew crank']+= [prism([(1-.20,s*.20,SCZ-.045),(1+.20,s*.20,SCZ-.045),(1+.075,s*.74,SCZ-.045),(1-.075,s*.74,SCZ-.045)],(0,0,1),0,.09) for s in (1,-1)]
Tp['rear step (CR-D10)']=[box(STEP[0],STEP[1],STEP[2],STEP[3],STEP[4]-.09,STEP[4])]; Tp['cab (D)']=[box(.0,1.70,.45,1.85,CBZ+.02,4.75)]; Tp['rake post and swing housing (C)']=[tube((2.10,-1.15,2.40),(2.10,-1.15,3.30),.35)]; Tp['slew stop lugs']=[prism((RZ(q)@np.array([(r,s,0) for r,s in ((STOP['r'][0],-.09),(STOP['r'][1],-.09),(STOP['r'][1],.09),(STOP['r'][0],.09))]).T).T+[*ax,STOP['z'][0]],(0,0,1),0,ZB-STOP['z'][0]) for q in (0,PI)]
TF=Set(Tp); FR=Set(FI); print(f'== bodies: {len(FI)} on the frame, {len(Tp)} on the torso; {len(FR.p)} and {len(TF.p)} convex solids')
def slewcyl(psi):
    o=[]
    for s in (1,-1): b=np.array([-.75,s*.65,SCZ]); l=AXS+RZ(psi)@np.array([0,s*.65,SCZ]); e=(l-b)/np.linalg.norm(l-b); o+=[tube(b+e*.09,b+e*1.02,.085),tube(b+e*1.02,l-e*.02,.045),tube(l-[0,0,.03],l+[0,0,.03],.10)]
    return Set({'slew cylinders':o})
PSI=range(-40,41,5)
for a in PSI: S_=slewcyl(rd(a)); t=TF.moved(RZ(rd(a)),0,AXS); st=f'slew {a}'; test(FR,t,st); test(S_,FR,st); test(S_,t,st)
test(FR,FR,'fixed',True); test(TF,TF,'fixed',True)
# boom, lift cylinders over the arm's working angles (package C shapes), against the torso, cab, frame
def armset(deg):
    th=rd(deg); c,s=math.cos(th),math.sin(th); px,pz=TO['pin']; Pn=lambda u,n: (px+u*c-n*s,pz+u*s+n*c); o={'boom (C)':[prism([(a,-.30,b) for a,b in (Pn(.24,-.40),Pn(2.65,-.35),Pn(2.65,.35),Pn(.24,.40))],(0,1,0),0,.60)],'boom shoulder bosses, 121 mm (H)':[]}
    for sg in (1,-1):
        y0=sg*TO['boss'][0] if sg>0 else -TO['boss'][1]; bw=TO['boss'][1]-TO['boss'][0]; o['boom shoulder bosses, 121 mm (H)']+=[prism([(px+.2/math.cos(PI/16)*math.cos(q),y0,pz+.2/math.cos(PI/16)*math.sin(q)) for q in np.arange(16)*PI/8],(0,1,0),0,bw),prism([(a,y0,b) for a,b in (Pn(0,-.2),Pn(.24,-.40),Pn(.24,.40),Pn(0,.2))],(0,1,0),0,bw)]
    L=np.array(Pn(2.20,-.38)); b=np.array([TO['lift'][0],TO['lift'][1]]); e=(L-b)/np.linalg.norm(L-b); o['lift cylinders (C)']=[q for sg in (1,-1) for q in (tube((b[0]+e[0]*.20,sg*.44,b[1]+e[1]*.20),(b[0]+e[0]*1.25,sg*.44,b[1]+e[1]*1.25),.095),tube((b[0],sg*.44-.055,b[1]),(b[0],sg*.44+.055,b[1]),.130))]; return Set(o)
for d in (7.9,15,25,35,43,52,61,69,72):
    A=armset(d); test(A,TF,f'boom {d} deg')
    for a in range(-40,41,10): test(A.moved(RZ(rd(a)),0,AXS),FR,f'boom {d} deg, slew {a}')
# legs: every part of the leg as in calc_linkage.py, against frame, torso and arm; neighbours within one leg are in calc_linkage.py
def leg(r,d,yaw,x,side):
    o,_=legparts(r,d); B={}
    for g_,L in o.items():
        if g_=='yaw bracket': continue
        for nm,q,t0,t1 in L:
            for sg in ((1,-1) if t0>0 else (0,)):
                a,b=(sg*t0,sg*t1) if sg else (-t1,t1); a,b=min(a,b),max(a,b); V=[(a,CX+p[0],p[1]+Hh) for p in q]; B.setdefault('leg: '+nm,[]).append(prism(V,(1,0,0),0,b-a))
    M=RZ(-yaw); S=Set(B).moved(M,0); 
    for p in S.p: p['V'][:,1]+=1.45; p['V'][:,0]+=x
    if side<0:
        for p in S.p:
            for k in 'VNE': p[k][:,1]*=-1
    S.box(); return S
POSES=[(r,d) for r in (1.30,1.58,1.86) for d in (-.65,0.,.65) if LCL['knee']-.01<=pose(r,d,1,0,0)['Lk'][0]<=LOP['knee']+.01]; YAW=(-35,-20,0,20,35); SL=(-40,-30,-20,-10,0,10,20,30,40)
TS=[TF.moved(RZ(rd(a)),0,AXS) for a in SL]
for x,ids in ((4.5,'1'),(1.33,'2'),(-1.83,'3'),(-5.0,'4')):
    for r,d in POSES:
        for y in YAW:
            for side in (1,-1):
                g=leg(r,d,rd(y),x,side); st=f'leg {"L" if side>0 else "R"}{ids}, reach {r}, foot {d:+.2f}, yaw {y}'; test(g,FR,st)
                if ids in '23': [test(g,t,f'{st}, slew {a}') for a,t in zip(SL,TS)]
JOINED=[('slew stop lugs','torso ','one weldment'),('slew stop blocks','bay plates','welded on the deck'),('frame ','frame ','one weldment'),('yaw bracket','frame ','one weldment (package G)'),('bay plates inside the frame (G)','frame ','one weldment (package G)'),('bay plates inside the frame (G)','yaw bracket','one weldment (package G)'),('yaw cylinders','bay plates','pinned'),('yaw cylinders','frame side web','through the slots (package G)'),('yaw cylinders','yaw bracket','package G'),('yaw cylinders','leg: ','pinned to the coxa (package G)'),('catcher lip ring','frame ','one weldment'),('slew ring, inner','frame seat ring','bolted'),('slew ring, outer','torso base plate','bolted'),('slew ring, inner','slew ring, outer','the bearing itself'),('slew ring, inner','frame deck','bolted on the seat'),('catcher hook ring','torso base plate','welded'),('catcher lip ring','lip ring bolts','bolted'),('frame seat ring','lip ring bolts','bolted'),('slew stop lugs','torso base plate','welded'),('slew stop blocks','frame ','welded on the deck'),('slew travel lock housings','slew stop lugs','pin and bush'),('torso ','torso ','one weldment'),('shoulder forks','torso ','one weldment'),('cab mount beams','torso ','one weldment'),('cab mount beams','shoulder forks','one weldment'),('lift base tube','torso ','one weldment'),('lift base tube','shoulder forks','one weldment'),('lift base tube','rake post box','one weldment'),('cab mount beams','lift base tube','one weldment'),('cab mount beams','rake post box','one weldment'),('rake post box','torso ','one weldment'),('rake post box','shoulder forks','one weldment'),('slew crank','torso ','one weldment'),('slew crank','catcher hook ring','one weldment'),
 ('ballast bolts and nut plates','frame bottom deck','loose nut plates on the deck'),('ballast bolts and nut plates','ballast blocks','bolted'),('walkway','frame side web','bolted brackets'),('two suction wells','frame deck','through the deck in a welded insert'),('engine X12','pump line','bell housing'),('two suction wells','oil tank','part of the tank'),('two suction wells','bay plates','through the deck'),('two suction wells','frame stiffeners','insert replaces the stiffener there'),('roll frame feet','frame ','bolted on the deck edge'),('roll frame feet','bay plates','bolted on the deck edge'),('ladder','walkway','hinged'),('ladder, left, dropped','ladder, left, slid up','same ladder'),('ladder, right, dropped','ladder, right, slid up','same ladder'),('slew cylinder base','frame ','welded'),('slew cylinder base','slew cylinders','pinned'),('slew cylinders','slew crank','pinned'),('slew travel lock housing','frame ','welded'),
 ('cab (D)','cab mount beams','bolted mounts, 20 mm pads'),('rake post and swing housing (C)','rake post box','bolted'),('boom shoulder bosses','boom (C)','one weldment'),('boom shoulder bosses','shoulder forks','pinned, 12 mm thrust washers'),('lift cylinders (C)','lift base tube','pinned'),('lift cylinders (C)','boom','pinned'),('rear step (CR-D10)','cab mount beams','bolted'),('leg: coxa','yaw bracket','kingpin joint: package G is resizing coxa and brackets (review B, C2)'),('leg valve banks (8)','frame side web','bolted'),('leg valve banks (8)','frame bulkheads','bolted'),('central valves under the cover','frame deck','mounted')]
# running gaps and small static gaps that are intended: least clearance in mm that must remain
CLOSE=[('frame bulkheads','lip ring bolts',8.),('catcher hook ring','catcher lip ring',2.),('catcher hook ring','frame ',5.),('catcher hook ring','lip ring bolts',15.),('slew ring, outer','frame ',3.),('slew ring, outer','yaw bracket',15.),('slew ring, inner','frame ',3.),('slew ring, inner','catcher',5.),('slew ring','torso ',3.),('slew ring','shoulder forks',3.),('slew ring','slew crank',15.),('ballast blocks','frame ',5.),('ballast bolts','frame ',10.),('catcher lip ring','torso ',15.),('catcher hook ring','torso ',5.),('catcher hook ring','shoulder forks',5.),('central valves under the cover','valve cover',8.),('ladder','walkway',0.),('walkway','frame ',0.),('ballast blocks','bay plates',5.),('slew ring','bay plates',5.),('catcher lip ring','bay plates',5.),('lip ring bolts','bay plates',5.),('slew stop blocks','bay plates',0.),('slew stop lugs','shoulder forks',5.),('lift base tube','catcher hook ring',5.),('lift base tube','slew ring',5.),('lift base tube','slew stop lugs',5.),('boom shoulder bosses','rake post box',12.),('lift cylinders (C)','shoulder forks',10.),('lift cylinders (C)','torso base plate',5.),('lip ring bolts','frame ',10.)]
def why(a,b):
    for p,q,r in JOINED:
        if (a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)): return r
if __name__=='__main__':
    st_=dict(inner=TO['boss'][0]-TO['chi']-TO['ti'][1]/2,outer=TO['cho']-TO['tz']/2-TO['boss'][1],lift=TO['lift'][4]-TO['lift'][3]-TO['tl']-.110,lift_eye_to_rear_plate=TO['lift'][0]-.130-TO['cx'][2]-TO['twz']/2,lift_eye_to_floor_edge=TO['lift'][0]+.150-.018-TO['lift'][0]-math.sqrt(.130**2-(TO['lift'][1]-ZB-TO['tf'])**2)); print('shoulder stack, mm free for thrust washers:',{k:round(v*1e3,1) for k,v in st_.items()}); assert min(st_.values())>.003
    NEED=.020; bad=[]; ok=[]; jn={}; near=[]
    for (a,b),(g,s) in sorted(W.items(),key=lambda x:x[1][0]):
        r=why(a,b)
        if r: jn.setdefault(r,[]).append(f'{a} / {b}'); continue
        lim_=next((q/1e3 for x,y,q in CLOSE if (a.startswith(x) and b.startswith(y)) or (b.startswith(x) and a.startswith(y))),NEED); (bad if g<lim_ else ok).append((g,a,b,s)); near.append((g,a,b,lim_)) if lim_<=g<NEED else None
    n=len(set(FR.n)|set(TF.n))+3; print(f'{NT[0]} solid pairs tested; body pairs closer than {MAXD*1e3:.0f} mm somewhere: {len(W)}; meant to touch: {sum(map(len,jn.values()))}')
    print(f'\n== below {NEED*1e3:.0f} mm, not meant to touch:'); [print(f'  {g*1e3:7.1f} mm  {a}  /  {b}   [{s}]') for g,a,b,s in bad]
    print('\n== small on purpose:'); [print(f'  {g*1e3:7.1f} mm (least {l*1e3:.0f})  {a}  /  {b}') for g,a,b,l in near]
    print('\n== closest that pass:'); [print(f'  {g*1e3:7.1f} mm  {a}  /  {b}   [{s}]') for g,a,b,s in [q for q in ok if q[0]>=NEED][:40]]
    print('\n== meant to touch:'); [print(f'  {k}: '+'; '.join(v)) for k,v in jn.items()]
    json.dump(dict(need_mm=NEED*1e3,solid_pairs=NT[0],fouls=[[round(g*1e3,1),a,b,s] for g,a,b,s in bad],closest=[[round(g*1e3,1),a,b,s] for g,a,b,s in ok],joined=jn),open(H/'results_clash.json','w'),indent=1); print('\nFAILS:',[f'{a} / {b}' for _,a,b,_ in bad])
