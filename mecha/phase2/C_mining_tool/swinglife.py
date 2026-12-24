"""Package C: fatigue life of every arm detail when the cutting force swings at 1, 2 and 3 times drum speed (used by cr_d6.py). Classes: 92 treated weld toe, 125 forging, 160 hole edge with net stress x 3 (TO VERIFY)."""
import io,math,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import calc as K, lugs_welds as W
A,B=K.A,K.B; M2=A.FM["M2"]
def det(n,s2,cat,rt,j,scale=1.,sw=.1,rpm=65,mix=None,z=.08):
    kk=s2*rt/M2*scale; return 3000/max(np.mean([B.damage(cat,[(r*kk*x_,n_) for r,n_ in SP(K.fr[k],sw,rpm,mix,z)]) for x_,k in zip(W.RP[j] if j!='one' else [1.]*len(K.GP),K.GP)]),1e-9)
PH=np.random.default_rng(1).uniform(0,2*np.pi,(6,3)); NC={}
def SP(f1,sw,rpm,mix,z=.08):
    """base spectrum without its +/-10 % block, plus the force swing at 1, 2, 3 times drum speed, each amplified by the arm mode f1 (damping z) and rainflow counted over one drum turn, six random phase sets"""
    mix=mix or {1:1.}; key=(round(f1,3),rpm,tuple(mix.items()),z)
    if key not in NC:
        k=np.array(list(mix),float); r=k*rpm/60/f1; a=np.array(list(mix.values()))/np.sqrt((1-r*r)**2+(2*z*r)**2); t=np.linspace(0,1,120,endpoint=False); out=[]
        for ph in PH:
            x=sum(a[i]*np.sin(2*np.pi*k[i]*t+ph[i]) for i in range(len(k))); x=np.roll(x,-int(x.argmax())); x=np.append(x,x[0]); d=np.diff(x); st=[]
            for v_ in [x[0]]+[x[n] for n in range(1,len(x)-1) if d[n-1]*d[n]<0]+[x[-1]]:
                st.append(v_)
                while len(st)>=3 and abs(st[-1]-st[-2])>=abs(st[-2]-st[-3]):
                    if len(st)==3: out.append((abs(st[1]-st[0]),.5/6)); st.pop(0)
                    else: out.append((abs(st[-2]-st[-3]),1/6)); del st[-3:-1]
            out+=[(abs(b-c_),.5/6) for b,c_ in zip(st,st[1:])]
        NC[key]=out
    s=list(K.spectrum(K.f0)); s.pop(-3); return s+[(r_*sw*K.Fm,n*rpm*60*3000) for r_,n in NC[key]]
N3=lambda n:W.O[n]['net']*3; L_T,L_L,L_H='stick tail lug, each cylinder, two cheeks','lift lug on boom, each cylinder, two cheeks','tilt horn on hitch, two cheeks'
L_B='stick cylinder base lug on boom, two cheeks'; L_S='tilt base lug on stick, two cheeks'; HS=(M2*A.LT/K.HB['Wy']+M2/K.HB['A'])/1e3
DT=[('stick tail forging',W.O['tail_0.0']['normal'],125,1,'stick'),('stick tail forging, 0.4 m back',W.O['tail_0.4']['normal'],125,1,'stick'),('stick cylinder lug holes, boom and tail',N3(L_T),160,1,'stick'),('stick cylinder lug weld on boom',W.O[L_B]['weld'],92,1,'stick'),('lift lug hole',N3(L_L),160,1,'lift'),('lift lug weld',W.O[L_L]['weld'],92,1,'lift'),('tilt lug hole',N3(L_H),160,1,'tilt'),('tilt base lug weld',W.O[L_S]['weld'],92,1,'tilt'),('wrist boss hole',N3('wrist boss, stick'),160,W.split('W'),'one'),('elbow boss hole',N3('elbow boss, stick'),160,W.split('E'),'one'),('shoulder boss hole',N3('shoulder boss, boom side'),160,W.split('S'),'one'),('hitch forging',HS,125,1,'one')]
def boxat(b,s,cat,scale=1.,sw=.1,rpm=65,mix=None,z=.08):
    w=[(.3*K.res[b,s][3],K.NW)]; G=K.GRS[K.KAP][b,s]; return 3000/max(max(np.mean([B.damage(cat,[(z_*g[c_]*scale,n_) for z_,n_ in SP(K.fr[k],sw,rpm,mix,z)]+w) for g,k in zip(G,K.GP)]) for c_ in range(4)),1e-9)
def box(**k):
    r={}      # the elbow end of the stick (0.35 m) belongs to the tail forging
    for b,s in K.GRS[K.KAP]:
        n,c=('stick elbow end, forging',125) if (b,s)==('stick',0.) else ('boom root plates, treated welds' if b=='boom' and s<A.ROOT else b+' plates, treated welds',92); r[n]=min(r.get(n,1e9),boxat(b,s,c,**k))
    return r
def weak(**k): r={**{d[0]:det(*d,**k) for d in DT},**box(**k)}; w=min(r,key=r.get); return w,r[w],r
HX={1:.85,2:.4,3:.34}      # package D: 72 % of the swing energy at drum speed, the rest at twice and three times it
