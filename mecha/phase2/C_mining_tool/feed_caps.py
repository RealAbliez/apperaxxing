"""Package C: check of package B's six flow caps, one in each arm feed line (D-23, CR-B14). Every cutting line of the pattern (two 0.40 m webs, strips at y 0 and +/-0.72 m), sump at the crest and the cut down to the
toe, tool pitch free to follow, all arm clearances and the rock face included, caps at nominal and at the low end of their tolerance. With force swing the mean push is eased wherever the fixed reliefs would open.
Geometry and caps formula as package B calc_feed.py, own path search. Writes feed_caps_data.json. Run: python feed_caps.py (about 3 min)"""
import json,math,sys,itertools,warnings,numpy as np
import arm as A
warnings.simplefilter('ignore'); JN=('lift','stick','tilt'); G3=(A.LIFT,A.STICK,A.TILT); Ab=np.array([g['n']*A.area(g['bore']) for g in G3]); Ar=Ab-np.array([g['n']*A.area(g['rod']) for g in G3]); RT=Ar/Ab
CY=json.load(open(A.HERE/'arm_data.json'))['cylinders']; ST=[(CY[j]['pin_min'],CY[j]['pin_min']+CY[j]['stroke']) for j in JN]
TB,TR=np.array([.02*16,.02*25,.02*16]),np.array([.02*10]*3); VTOP=.020; QS=None; WEB,XS,DZ,DB=.40,(5.8,6.2),.125,1.0; VSEL=25.     # speed a jammed spool may reach with the caps asked for
RATE={50:(33.2,48.1),75:(21.3,31.1),100:(10.8,17.7)}; TG={50:30,75:20,100:10}
def feas(r,z,b,psi):
    q=A.ik(r,z,b)
    if q is None or not A.REL[0]<=math.degrees(q[2]-q[1])<=A.REL[1]: return None
    a=A.arms(q)
    if a is None or any(not s[0]-.001<=a[j][0]<=s[1]+.001 for j,s in zip(JN,ST)): return None
    p=A.pts(q)
    if A.tilt(q[1],q[2],p['W'])[1][0]+.08>r+A.R-.05: return None          # tilt horn at least 50 mm behind the cut face
    c=A.clearance(q,psi); return [a[j][0] for j in JN] if min(c['frame'],c['legs'],c['cab'])>=.10 and c['ground']>=-.001 else None
BG=np.arange(-90,30,DB); ZG=np.r_[6.0:.5:-DZ]; ZG=np.r_[ZG,.425]
def lines(xs): return [(x,y,math.hypot(x-1,y),math.atan2(y,x-1)) for x in xs for y in (0.,.72)],[1,2]*len(xs)
LINES,WT=lines(XS)
vdown=lambda R,web=None: min(.020,.020*R/39.6*.3/(web or WEB))      # down-feed for R t/h, m/s; 20 mm/s on a 0.3 m web is 39.6 t/h; feed cap 20 mm/s
thr=lambda T,web=None,wt=None: 39.6*(web or WEB)/.3*sum(wt or WT)*6.0/.020/T      # t/h from the summed time of the lines, 6.0 m of rock each
def table(ln=None,web=None):
    o=[]
    for x,y,r,psi in ln or LINES:
        xs=np.linspace(x-(web or WEB),x,round((web or WEB)/.05)+1); pt=[(math.hypot(a-1,y),6.0,math.atan2(y,a-1)) for a in xs]+[(r,z,psi) for z in ZG[1:]]
        o.append((np.array([[f if (f:=feas(*p[:2],b,p[2])) is not None else [np.nan]*3 for b in BG] for p in pt]),pt,len(xs)))
    return o
def path(tab,yb,yr,vR,ease=None):
    """QS: shared cap on the whole arm feed supply, m3/s. Time of sump and cut; vR m/s down at the rock's rate; yb, yr cylinder speed limits out and in (m/s, bore and rod cap); ease(r,z,sump) = share of the full push that can be used"""
    L,pt,ns=tab; ok=~np.isnan(L[:,:,0]); i0=int(np.argmax(ok.any(1))); t=np.where(ok[i0],0.,np.inf); H=[]; lim=[]
    for n in range(i0+1,len(pt)):
        (r0,z0,_),(r1,z1,_)=pt[n-1],pt[n]; s=n<ns; e=1. if ease is None else ease((r0+r1)/2,(z0+z1)/2,s)
        tr=.425/(ns-1)/(vR*e) if s else (z0-z1)/(vR*e); d=np.hypot(r1-r0,z1-z0); tr=max(tr,d/VTOP); dl=L[n][:,None]-L[n-1][None]; D=np.where(dl>0,dl/yb,-dl/yr).max(2); D=np.maximum(D,0 if QS is None else np.where(dl>0,dl*Ab,-dl*Ar).sum(2)/QS); D=np.where(np.isnan(D),np.inf,np.maximum(D,tr)); X=D+t[None]; i=X.argmin(1); H.append((i,D,tr)); t=X.min(1)
    k=int(t.argmin()); T=float(t.min()); bs=[BG[k]]; slow=0.
    for i,D,tr in H[::-1]: j=int(i[k]); slow+=(D[k,j]>tr*1.001)*D[k,j]; k=j; bs.append(BG[k])
    return T,bs[::-1],slow/T,i0
def out(tabs,yb,yr,R,ease=None,web=None,wt=None):
    q=[path(t,yb,yr,vdown(R,web),ease) for t in tabs]; return thr(sum(w*x[0] for w,x in zip(wt or WT,q)),web,wt),q
def caps(V,km):      # nominal settings that keep one jammed spool to V mm/s with the valve at the high end of its tolerance; rod lines above 10 l/min need the 16Q size
    q=V/km*RT; t=np.where(q>10,.32,TR); return V/km-TB,q-t,t
def jam(qb,qr,Qs=None,poses=None):
    """fastest drum speed, mm/s, with one, two or three spools stuck open in the worst directions: each line passes its cap (l/min, high end of tolerance), all together no more than the shared cap Qs"""
    if not _P:
        for r in (4.3,4.4,4.6,4.75,4.9,5.05,5.2,5.3):
            for z in np.r_[.425,.6:6.01:.3]:
                for b in np.arange(-88,30,6.):
                    if feas(r,z,b,0.) is None: continue
                    q=A.ik(r,z,b); p=A.pts(q); a=A.arms(q); _P.append(np.stack([np.array([-(p['D']-p[k])[1],(p['D']-p[k])[0]])/a[j][1]/6e4 for j,k in zip(JN,'SEW')]))      # m/s of drum per m2/s ...
    J=np.stack(_P)*1e3; o=[]
    for n in (1,2,3):
        best=0.
        for S in itertools.combinations(range(3),n):
            for sg in itertools.product((1,-1),repeat=n):
                c=[(qb[i] if s>0 else qr[i]) for i,s in zip(S,sg)]; ar=[(Ab[i] if s>0 else Ar[i]) for i,s in zip(S,sg)]
                for od in itertools.permutations(range(n)):
                    left=Qs or 1e9; v=np.zeros((len(J),2))
                    for k in od: q=min(c[k],left); left-=q; v+=sg[k]*J[:,S[k]]*q/ar[k]
                    best=max(best,float(np.hypot(*v.T).max()))
        o.append(round(best,1))
    return o
_P=[]
def kmax():
    m=np.zeros(3); n=0
    for r in (4.3,4.4,4.6,4.75,4.9,5.05,5.2,5.25,5.3):
        for z in np.r_[.425,.6:6.01:.15]:
            for b in np.arange(-88,30,3.):
                if feas(r,z,b,0.) is None: continue
                q=A.ik(r,z,b); p=A.pts(q); a=A.arms(q); m=np.maximum(m,[np.hypot(*(p['D']-p[k]))/abs(a[j][1])/Ab[i]/60 for i,(j,k) in enumerate(zip(JN,'SEW'))]); n+=1
    return m,n
if __name__=='__main__':
    O={}; km,n=kmax(); print(f'{n} poses; drum speed per l/min of bore oil, lift/stick/tilt, worst pose: {km.round(2)} mm/s (package B 2.15 1.39 1.60)'); O['jam_mm_s_per_l_min']=km.round(3).tolist()
    for web,xs,V in ((.30,(5.6,5.9,6.2),25),(.30,(5.6,5.9,6.2),28),(.30,(5.6,5.9,6.2),30),(.35,(5.85,6.2),25),(.40,(5.8,6.2),25),(.45,(5.75,6.2),25)):
        ln,wt=lines(xs); tb=table(ln,web); qb,qr,tr=caps(V,km); r=[]
        for d in (0,1): yb,yr=(qb-d*TB)/6e4/Ab,(qr-d*tr)/6e4/Ar; r.append({u:[round(float(out(tb,yb,yr,x,None,web,wt)[0]),1) for x in RATE[u]] for u in RATE})
        O[f'web {web}, jam {V} mm/s']=dict(x=xs,bore=qb.round(1).tolist(),rod=qr.round(1).tolist(),nominal=r[0],low=r[1]); print(f'web {web:.2f} at x {xs}, jam at most {V} mm/s, caps bore {qb.round(1)} rod {qr.round(1)}: t/h while cutting, nominal '+' | '.join(f'{a}-{b}' for a,b in r[0].values())+'; caps at the low end '+' | '.join(f'{a}-{b}' for a,b in r[1].values()),flush=True)
    tabs=table(); qb,qr,tr=caps(VSEL,km); LO=((qb-TB)/6e4/Ab,(qr-tr)/6e4/Ar); q=out(tabs,qb/6e4/Ab,qr/6e4/Ar,33.2)[1]
    for l,x,t in zip(LINES,q,tabs):
        i=t[2]-1-x[3]; ok=~np.isnan(t[0][:,:,0]); print(f'  line x {l[0]} y {l[1]}: every height reachable {bool(ok.any(1).all())}; {x[0]:.0f} s, share of time held by a cap {x[2]:.0%}, pitch at heights 6/4.5/3/2/1/0.43:',[round(float(x[1][i+int(np.argmin(abs(ZG-z)))])) for z in (6,4.5,3,2,1,.425)])
    VTOP=1.; s=[WEB/path((t[0][:t[2]],t[1][:t[2]],t[2]),*LO,10.)[0]*1e3 for t in tabs]; O['crest_feed_mm_s']=[round(x,1) for x in s]; O['chosen_mm_s'],O['chosen_web']=VSEL,WEB; print('  fastest level feed at the crest inside the caps, low end of tolerance, line by line:',O['crest_feed_mm_s'],'mm/s: the 0.25 m approach and the retract take longer than at 20 mm/s')
    json.dump(O,open(A.HERE/'feed_caps_data.json','w'),indent=1)
