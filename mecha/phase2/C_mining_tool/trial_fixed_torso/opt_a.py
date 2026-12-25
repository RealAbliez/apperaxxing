"""Trial only, arrangement (a): rake post fixed to the torso, moved back and up. For each post place and arm length: best park clear of the cutting arm at every swing to -40 deg, and what the blade still reaches with the cutting arm raised and swung away.
Limits: 0.10 m to the cutting arm, legs in any released pose at yaw to 35 deg, roll frame V5 and D-48, torso, cab, walkway and uncut face (x 5.825). Run: python opt_a.py (1 min)"""
from field import *
TG={'right foothold near':(5.6,-3.4),'right foothold far':(6.2,-3.4),'toe right':(5.6,-1.8),'toe centre':(5.6,0.),'toe centre far':(6.2,0.),'toe left':(5.6,1.8),'left foothold near':(5.6,3.4),'left foothold far':(6.2,3.4)}; S40=range(-40,41,4)
def park(pv,zp,l1,l2,k='arm',sws=S40,q1s=range(-5,81,5),phs=range(45,136,10),swr=range(-100,-9,10),tls=(0,60),ymin=-4.2,low=.6,face=5.725,rf=('rf','rf2'),need=.10):
    b=[]
    for sw in swr:
        for q1 in q1s:
            for ph in phs:
                for tl in tls:
                    p,r=rake(q1,q1-ph,sw,tl,pv,zp,l1,l2); w=slice(0,-5)          # the post is judged by itself in post()
                    if (p[w,2]-r[w]).min()<low or (p[:,0]+r).max()>face or (p[:,1]-r).min()<ymin: continue
                    g=[farm(p[w],r[w],(sws if sw>-40 else [s for s in sws if s<=0][::1]),k)]
                    if g[0]<need: continue
                    g+=[fstill(p[w],r[w],'leg')]
                    if g[1]<need: continue
                    g+=[min(fstill(p[w],r[w],x) for x in rf),fstill(p[w],r[w],'bx')]
                    if min(g)>=need: b.append((round(min(g),2),(q1,q1-ph,sw,tl),[round(x,2) for x in g],round(float((p[w,2]+r[w]).max()),2),round(float((p[:,1]-r).min()),2)))
    return sorted(b,key=lambda x:-x[0])
RAISED=[]
def raised():
    """cutting arm poses with the whole arm above z 2.6, as in brace_park.py"""
    if not RAISED:
        J=JL['joint_deg']
        for a1 in np.arange(45,J['boom'][1],8):
            for a2 in np.arange(J['stick_to_boom'][0],J['stick_to_boom'][1]+.1,13):
                for a3 in np.arange(J['tool_to_stick'][0],J['tool_to_stick'][1]+.1,14):
                    q=(rd(a1),rd(a1+a2),rd(a1+a2+a3)); g=H.geo(q)
                    if g['D'][1]-H.RD>3.2: RAISED.append((round(float(g['D'][1]),1),q))
    return RAISED
def ik(pv,zp,l1,l2,x,y,z=B.BD['reach'] and .45):
    d=np.array([x-pv[0],y-pv[1]]); r=np.hypot(*d); h=z-zp; D=math.hypot(r,h)
    if D>.985*(l1+l2): return None
    t1=math.atan2(h,r)+math.acos((l1**2+D*D-l2**2)/(2*l1*D)); E=l1*A.u(t1); return dg(t1),dg(math.atan2(h-E[1],r-E[0])),dg(math.atan2(d[1],d[0]))
def reach(pv,zp,l1,l2,swings=range(-40,41,20),need=.10):
    o={}
    for n,(x,y) in TG.items():
        q=ik(pv,zp,l1,l2,x,y)
        if q is None: o[n]=(None,'too far'); continue
        p,r=rake(*q,0.,pv,zp,l1,l2); w=slice(0,-5); st=dict(legs=fstill(p[w],r[w],'std'),roll=min(fstill(p[w],r[w],'rf'),fstill(p[w],r[w],'rf2')),box=fstill(p[w],r[w],'bx')); c=(-9,)
        for s in swings:
            X=np.stack(turn(p[w],rd(s)),-1)
            for z,qq in raised():
                g=float((dist(X[:,0],X[:,1],X[:,2],qq)-r[w]).min())
                if g>c[0]: c=(g,s,[round(dg(v)) for v in qq])
                if g>.5: break
            if c[0]>.5: break
        o[n]=(round(min(*st.values(),c[0]),2),{**{k:round(v,2) for k,v in st.items()},'arm':round(c[0],2),'arm at':c[1:]},[round(v) for v in q])
    return o
def post(pv,z0,h=.9): p=np.array([[*pv,z] for z in np.linspace(z0,z0+h,10)]); r=np.full(10,.21); return dict(arm=round(farm(p,r,S40),2),legs=round(fstill(p,r,'leg'),2),roll=round(min(fstill(p,r,'rf'),fstill(p,r,'rf2')),2),box=round(fstill(p,r,'bx'),2))
if __name__=='__main__':
    for pv in ((2.10,-1.15),(1.4,-1.5),(1.1,-1.45),(.8,-1.45),(.8,-1.3),(1.4,-1.8)):
        for zp in (3.0,3.3):
            for l1,l2 in ((3.2,3.0),(3.7,3.5)):
                b=park(pv,zp,l1,l2); R=reach(pv,zp,l1,l2); print(pv,zp,(l1,l2),'post',post(pv,zp-.25),'parks',len(b),b[:1],'\n     reach',{k:v[0] for k,v in R.items()},flush=True)
