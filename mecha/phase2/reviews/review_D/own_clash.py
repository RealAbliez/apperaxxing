"""Review D: do the arm's parts fit together? Every pair of parts, as solids filled with points about 20 mm apart, in all of C's own poses and in every pose the strokes allow. Torso frame: x from the waist axis, y left, z up, m.
Sizes from bom.yaml, arm.py, lugs_welds.py, INTERFACES section 8 and package A design.py / calc_frame.py. Where C gives no position the kindest one is used and said so. overlap = depth to which points of one part lie inside the other."""
from own_arm import *
import itertools
from scipy.spatial import cKDTree
h=.03; ax=lambda a,b:np.linspace(a,b,max(2,int(round((b-a)/h))+1))
class Prism:            # convex polygon in the arm plane times y ranges
    def __init__(s,poly,ys): s.p=np.array(poly,float); s.ys=ys
    def sd(s,X):        # signed distance in plane (inside negative) and across y
        q=s.p; e=np.roll(q,-1,0)-q; A=np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)); nn=np.stack([e[:,1],-e[:,0]],1)/np.linalg.norm(e,axis=1)[:,None]*np.sign(A)
        dp=((X[:,None,[0,2]]-q[None])*nn[None]).sum(2).max(1); dy=np.min([np.maximum(a-X[:,1],X[:,1]-b) for a,b in s.ys],0); return np.maximum(dp,dy)
    def pts(s):
        lo,hi=s.p.min(0),s.p.max(0); o=[]
        for a,b in s.ys: G=np.stack(np.meshgrid(ax(lo[0],hi[0]),ax(a,b),ax(lo[1],hi[1]),indexing='ij'),-1).reshape(-1,3); o.append(G)
        G=np.vstack(o); return G[s.sd(G)<=1e-6]
class Rod:              # round bar between two points in the arm plane at height y
    def __init__(s,a,b,r,ys,l0=0.,l1=None):
        d=np.array(b)-a; L=np.hypot(*d); e=d/L; l1=L if l1 is None else l1; s.a=np.array(a)+e*l0; s.b=np.array(a)+e*l1; s.r=r; s.ys=ys; s.e=e; s.L=l1-l0
    def sd(s,X):
        o=[]
        for y in s.ys: P=X[:,[0,2]]-s.a; t=P@s.e; v=P[:,0]*-s.e[1]+P[:,1]*s.e[0]; o.append(np.maximum(np.hypot(v,X[:,1]-y)-s.r,np.maximum(-t,t-s.L)))
        return np.min(o,0)
    def pts(s):
        o=[]; c=ax(-s.r,s.r)
        for y in s.ys:
            for t in ax(0,s.L):
                for v in c:
                    for w in c:
                        if v*v+w*w<=s.r**2: p=s.a+t*s.e+v*np.array([-s.e[1],s.e[0]]); o.append((p[0],y+w,p[1]))
        return np.array(o)
def ngon(c,r,k=16): return [(c[0]+r*math.cos(2*math.pi*i/k),c[1]+r*math.sin(2*math.pi*i/k)) for i in range(k)]
sym=lambda a,b:[(a,b),(-b,-a)]
def box(o,a,s0,s1,n0,n1): return [loc(o,a,p) for p in ((s0,n0),(s1,n0),(s1,n1),(s0,n1))]
def parts(q,taper='sym'):
    g=geo(q); a1,a2,a3=q; E,W=g['E'],g['W']; ln=lambda k:np.hypot(*(g[k][1]-g[k][0])); YS=.26
    tail={'sym':[(-.70,-.20),(0,-.37),(0,.37),(-.70,.20)],'top':[(-.70,-.03),(0,-.37),(0,.37),(-.70,.37)]}[taper]
    P={'boom box':Prism(box(S,a1,-.20,2.40,-.40,.40),[(-.30,.30)]),              # ends 0.25 m short of the elbow pin, kinder than calc.py, which takes the box to 2.65
       'boom shoulder bosses':Prism(ngon(S,.20),sym(.229,.391)),'boom elbow cheeks':Prism(ngon(E,.165),sym(.26,.398)),
       'lift lug cheeks':Prism(ngon(g['lift'][1],.145),sym(.297,.385)+sym(.495,.583)),
       'stick box':Prism(box(E,a2,0,1.00,-.37,.37),[(-.29,.29)]),'stick tail':Prism([loc(E,a2,p) for p in tail],[(-.29,.29)]),'stick wrist bosses':Prism(ngon(W,.14),sym(.22,.361)),
       'stick cylinder lugs on tail':Prism(ngon(g['stick'][1],.115),sym(YS-.108,YS-.05)+sym(YS+.05,YS+.108)),'stick cylinder lugs on boom':Prism(ngon(g['stick'][0],.115),sym(YS-.108,YS-.05)+sym(YS+.05,YS+.108)),
       'tilt lug on stick':Prism(ngon(g['tilt'][0],.125),sym(.06,.142)),
       'hitch box':Prism(box(W,a3,.0,.30,-.25,.25),[(-.25,.25)]),'hitch wrist bosses':Prism(ngon(W,.14),sym(.079,.22)),
       'hitch horn':Prism(box(W,a3+math.radians(162),.14,.80,-.125,.125),sym(.06,.142)),
       'cutter body':Prism(box(W,a3,.34,LT-.45,-.35,.35),[(-.35,.35)]),'cutter drum':Prism(ngon(g['D'],RD,24),[(-.40,.40)]),
       'lift cylinders':Rod(*g['lift'],.122,(.44,-.44),.0,ln('lift')*0+1.33),'lift rods':Rod(*g['lift'],.07,(.44,-.44),1.33),
       'stick cylinders':Rod(*g['stick'],.110,(YS,-YS),0,1.40),'stick rods':Rod(*g['stick'],.0625,(YS,-YS),1.40),
       'tilt cylinder':Rod(*g['tilt'],.134,(0.,),0,.85),'tilt rod':Rod(*g['tilt'],.07,(0.,),.85),
       'cab':Prism([(-.95,3.05),(.75,3.05),(.75,4.80),(-.95,4.80)],[(.45,1.85)]),
       'torso main plates':Prism([(-.9,2.31),(1.10,2.31),(1.10,3.166),(-.9,3.166)],sym(.2875,.3125)),'torso shoulder bosses':Prism(ngon(S,.18),sym(.2675,.3325)),
       'lift base cross tube':Prism(ngon(S+[.54,-.59],.125,4),[(-.33,.33)])}
    return P
WELDED=[('boom box','boom shoulder bosses','boom elbow cheeks','lift lug cheeks','stick cylinder lugs on boom'),('stick box','stick tail','stick wrist bosses','stick cylinder lugs on tail','tilt lug on stick'),('hitch box','hitch wrist bosses','hitch horn','cutter body','cutter drum'),('lift cylinders','lift rods'),('stick cylinders','stick rods'),('tilt cylinder','tilt rod'),('cab','torso main plates','torso shoulder bosses','lift base cross tube')]
PIN=[{'lift lug cheeks','lift rods'},{'lift base cross tube','lift cylinders'},{'stick cylinder lugs on tail','stick rods'},{'stick cylinder lugs on boom','stick cylinders'},{'tilt lug on stick','tilt cylinder'},{'hitch horn','tilt rod'}]
def pairs(nm):
    for a,b in itertools.combinations(nm,2):
        if any(a in w and b in w for w in WELDED) or {a,b} in PIN: continue
        yield a,b
def study(poses,taper):
    R={}
    for k,q in poses.items():
        P=parts(q,taper); X={n_:p.pts() for n_,p in P.items()}; bb={n_:(x.min(0),x.max(0)) for n_,x in X.items()}
        for a,b in pairs(P):
            gap=np.linalg.norm(np.maximum(np.maximum(bb[a][0]-bb[b][1],bb[b][0]-bb[a][1]),0))
            if gap>.15: d=gap
            else: d=min(P[b].sd(X[a]).min(),P[a].sd(X[b]).min())
            r=R.setdefault((a,b),[9.,'',0,0]); r[3]+=1; r[2]+=d<-.004
            if d<r[0]: r[0]=float(d); r[1]=k
    return R
if __name__=='__main__':
    # every pose allowed by the strokes, coarse
    ALL={}
    for a in range(-3,79,9):
        for b in range(-110,60,10):
            for t in (-56,-40,-24,-9):
                q=tuple(math.radians(x) for x in (a,b,b+t)); g=geo(q); L={k:np.hypot(*(g[k][1]-g[k][0])) for k in CY}
                if all(CY[k][3][0]-1e-3<=L[k]<=CY[k][3][1]+1e-3 for k in CY) and g['D'][1]>.42 and g['D'][0]>1.5: ALL[f'{a} {b} {t}']=q
    O={}
    for lab,ps in (("C's own 30 poses",POS),(f'all poses inside the strokes ({len(ALL)})',ALL)):
        for tp in (("sym","top") if ps is POS else ("sym",)):
            R=study(ps,tp); print('\n==',lab,'| tail shape',tp,'| pair, smallest gap mm (negative = overlap), poses overlapping'); o=O[f'{lab}, {tp}']={}
            for (a,b),v in sorted(R.items(),key=lambda t:t[1][0]):
                if v[0]<.03: print(f'  {a:30s}{b:30s}{v[0]*1e3:7.0f}  {v[2]}/{v[3]}  {v[1]}'); o[f'{a} / {b}']=[round(float(v[0])*1e3),int(v[2]),int(v[3]),v[1]]
    json.dump(O,open(H/'own_clash.json','w'),indent=1)
