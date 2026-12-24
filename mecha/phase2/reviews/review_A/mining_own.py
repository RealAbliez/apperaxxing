"""Review A check 3: tipping and sliding while cutting, 10 deg slope any way, tool force any direction in space. Own code. Exact worst direction for tipping; for sliding, search plus local refinement."""
from own_core import *; import json,time; from scipy.optimize import minimize; t0=time.time()
T=M['tool']; F_rated=T['power_kW']/(math.pi*T['drum_diameter_m']*T['rpm']/60); F_stall=T['max_cutting_force_kN']; TH=math.radians(10); MU=P['site']['mu_mine']['value']; AX=np.array(M['slew']['axis'],float)
def cg(p,grow=GROW,skip={}):
    m=[];x=[]; a=math.atan2(p[1]-AX[1],p[0]-AX[0]); c,s=math.cos(a),math.sin(a)
    for i in M['masses']:
        q=np.array(i.get('pos_mine',i['pos']),float); k=next((v for n,v in skip.items() if i['name'].startswith(n)),1.)
        if i.get('slews'): d=q[:2]-AX; q[:2]=AX+np.array([c*d[0]-s*d[1],s*d[0]+c*d[1]])
        m.append(i['kg']*k); x.append(q)
    m=np.array(m); return m.sum()*grow*g0/1e3,(m[:,None]*np.array(x)).sum(0)/m.sum()
def tip(F,ids=range(8),acc=0.,**k):
    """edge moments, worst force and slope directions closed form: factor = weight righting moment / tool overturning moment"""
    b=(99,);ft=FEET[list(ids)]; h=hull2(ft)
    for cn,p in T['cut_points'].items():
        p=np.array(p,float); W,G=cg(p,**k)
        for i,j in zip(h,h[1:]+h[:1]):
            A=ft[i]; d=ft[j]-A; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); bg=(G[:2]-A)@n; hg=G[2]; righting=W*(bg*math.cos(TH)-hg*math.sin(TH)); bp=(p[:2]-A)@n; over=F*math.hypot(bp,p[2])      # force perpendicular to the lever in the plane across the edge
            b=min(b,(righting/over,cn,ID[list(ids)[i]]+'-'+ID[list(ids)[j]]))
    return round(b[0],3),b[1:]
NK=24; DD=np.array([[math.cos(2*math.pi*a/NK),math.sin(2*math.pi*a/NK)] for a in range(NK)]); IN=1/math.cos(math.pi/NK)          # circumscribed polygon: errs high by < 0.9 %
def slide(cn,F,az,el,sl,ids=range(8),mu=MU,normals='springs',**k):
    """largest factor on the whole horizontal load that friction at the feet can balance in translation and yaw"""
    ft=FEET[list(ids)]; p=np.array(T['cut_points'][cn],float); W,G=cg(p,**k); u=np.array([math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)])*F; w=W*np.array([math.sin(TH)*math.cos(sl),math.sin(TH)*math.sin(sl),-math.cos(TH)]); R=u+w; N=-R[2]; Mo=np.cross(G,w)+np.cross(p,u); q=np.array([Mo[1],-Mo[0]])/N
    F3=np.c_[ft,np.zeros(len(ft))]
    if static_margin(F3,np.array([*q,0]),0)<=0: return 99.
    n=len(ft); f=springs(F3,q,N)
    # variables fx,fy per foot, lam. friction circle by polygon
    Ae=np.zeros((3,2*n+1)); Ae[0,0:2*n:2]=1; Ae[1,1:2*n:2]=1; Ae[2,0:2*n:2]=-ft[:,1]; Ae[2,1:2*n:2]=ft[:,0]; Ae[:,-1]=[R[0],R[1],Mo[2]]
    Au=np.zeros((n*NK,2*n+1)); 
    for i in range(n): Au[i*NK:(i+1)*NK,2*i:2*i+2]=DD
    r=linprog(np.r_[np.zeros(2*n),-1],Au,np.repeat(mu*f,NK),Ae,np.zeros(3),bounds=[(None,None)]*(2*n)+[(0,None)]); return r.x[-1] if r.status==0 else 0.
def slide_min(F,ids=range(8),pts=('high_reach','high_side_R','side_R','reach'),coarse=True,**k):
    rd=math.radians; c=[]
    for cn in pts:
        for az in (range(0,360,45) if coarse else (270,)):
            for el in (0,30,): 
                for sl in range(0,360,45): c.append((slide(cn,F,rd(az),rd(el),rd(sl),ids,**k),cn,az,el,sl))
    c.sort(key=lambda x:x[0]); best=(9,)
    for v,cn,az,el,sl in c[:3]:
        r=minimize(lambda x:slide(cn,F,*x,ids,**k),[rd(az),rd(el),rd(sl)],method='Nelder-Mead',options=dict(maxiter=70,xatol=.01,fatol=1e-4,initial_simplex=np.array([rd(az),rd(el),rd(sl)])+np.array([[0,0,0],[.2,0,0],[0,.2,0],[0,0,.3]]))); best=min(best,(float(r.fun),cn,*[round(math.degrees(y)%360) for y in r.x]),key=lambda x:x[0])
    return tuple([round(best[0],3),*best[1:]])
if __name__=='__main__':
    Q=math.sqrt(2)*1.25; LC1,LC2=F_rated*Q,F_stall*Q; R={}; say=lambda k,v:(R.__setitem__(k,v),print(k,':',v,f'[{time.time()-t0:.0f} s]',flush=True))
    say('forces kN rated, LC1, LC2',(round(F_rated,1),round(LC1,1),round(LC2,1)))
    say('tipping LC1 theirs 3.073',tip(LC1)); say('tipping LC2 theirs 1.992',tip(LC2)); say('tipping LC1 leg lost, theirs 2.18',min((tip(LC1,[j for j in range(8) if j!=i]),ID[i]) for i in range(8))); say('tipping LC2 leg lost',min((tip(LC2,[j for j in range(8) if j!=i]),ID[i]) for i in range(8)))
    rd=math.radians; say('sliding, their worst cases: LC1 (1.542), LC2 (1.094)',(round(slide('high_reach',LC1,rd(270),rd(15),rd(295)),3),round(slide('high_reach',LC2,rd(270),rd(30),rd(290)),3)))
    say('sliding LC1 searched',slide_min(LC1)); say('sliding LC2 searched',slide_min(LC2))
    B=dict(grow=1.); D=dict(grow=1.,skip={'fuel':.3,'access':800/1500})
    say('base mass 66 528 kg, no growth: tipping LC1 LC2',(tip(LC1,**B),tip(LC2,**B))); say('base mass, sliding LC1',slide_min(LC1,pts=('high_reach',),**B)); say('base mass, sliding LC2',slide_min(LC2,pts=('high_reach',),**B))
    say('base mass, water tank empty, fuel 30 %: weight kN, sliding LC2',(round(cg(np.array([6.2,0,6.]),**D)[0],1),slide_min(LC2,pts=('high_reach',),**D)))
    for g in (1.10,1.05): say(f'growth {g}: sliding LC2',slide_min(LC2,pts=('high_reach',),grow=g))
    say('LC1 leg lost, sliding',min((slide_min(LC1,[j for j in range(8) if j!=i],pts=('high_reach',),coarse=False),ID[i]) for i in (0,4))); say('LC2 leg lost, sliding',min((slide_min(LC2,[j for j in range(8) if j!=i],pts=('high_reach',),coarse=False),ID[i]) for i in (0,4)))
    say('worn picks (normal ratio 1.5) LC1, sliding, theirs 1.294',slide_min(F_rated*1.25*math.sqrt(1+1.5**2),pts=('high_reach',)))
    json.dump(R,open(pathlib.Path(__file__).parent/'mining_own.json','w'),indent=1,default=str)
