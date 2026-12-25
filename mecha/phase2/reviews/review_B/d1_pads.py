"""Review B: own rigid roll-over with package D's pad idea (each pad one point with a crush force that depends on the ground direction), 288 rolls + forward falls in seconds. Own integrator; pad forces, contact points and masses read as data from d1_data.json.
fall: share of the pad force left after 0.9 m and after 1.5 m of crush (own push curves d1_long.py)."""
import sys; from d1_roll import *
@nb.njit(cache=True)
def rig(P,C,m,cg,J,R,x,v,w,g,mu,weak,T,dt,f1,f2,Sm,Scg,ro):
    n=len(P); ps=np.zeros(n); Ji=np.linalg.inv(J); r=np.zeros((n,3)); clr=9.; cw=0.; mc=0.; Fp=0.; t=0.; q0=np.zeros(n); wt=0.; it=0; x0=x[2]; jf=np.zeros(6); jm=np.zeros((2,6))
    for i in range(n): r[i]=P[i,:3]-cg
    while t<T:
        F=m*g; Tq=np.zeros(3); Fs=np.zeros(3); Ts=np.zeros(3); tilt=math.acos(min(1.,max(-1.,R[2,2]))); fr=0.
        for i in range(n):
            lg=int(P[i,6])
            if lg>=0 and tilt>weak[lg]: continue
            a=R@r[i]; pen=-(x[2]+a[2])
            if P[i,5]==6: clr=min(clr,-pen)
            if pen<=ps[i]: continue
            cp=P[i,3]
            if C[i,0]>0:
                cp=1/math.sqrt((R[2,0]/C[i,0])**2+(R[2,1]/C[i,1])**2+(R[2,2]/C[i,2])**2)
                if ps[i]>1.5: cp*=f2
                elif ps[i]>.9: cp*=f1
            k=P[i,4]; fn=k*(pen-ps[i])
            if fn>cp:
                d=max(0.,pen-cp/k-ps[i]); ps[i]+=d; fn=cp
                if P[i,5]==6: cw+=cp*d
            if C[i,0]>0: fr+=fn; mc=max(mc,ps[i])
            vp=v+cr(w,a); vt=math.sqrt(vp[0]**2+vp[1]**2); q=mu*fn/max(vt,.03); f=np.array([-q*vp[0],-q*vp[1],fn]); F+=f; Tq+=cr(a,f)
            if P[i,5]>=5 and C[i,0]==0: Fs+=f; Ts+=cr(R@(P[i,:3]-ro),f)
        Fp=max(Fp,fr); wb=R.T@w; al=R@(Ji@(R.T@Tq-cr(wb,J@wb))); rs=R@(Scg-cg); aa=F/m+cr(al,rs)+cr(w,cr(w,rs))-g; jf[:3]+=min(1.,dt/.01)*(R.T@(Sm*aa-Fs)-jf[:3]); jf[3:]+=min(1.,dt/.01)*(R.T@(cr(R@(Scg-ro),Sm*aa)-Ts)-jf[3:])
        if jf[2]>jm[0,2]: jm[0]=jf
        if jf[2]<jm[1,2]: jm[1]=jf
        v=v+dt*F/m; w=w+dt*al; x=x+dt*v; R=spin(R,w,dt); it+=1
        if it%200==0: ortho(R)
        t+=dt
        if it%500==0 and t>2.5 and .5*m*(v@v)+.5*(wb@(J@wb))<3e3 and x[2]<x0-1: break
    return clr,cw,mc,Fp,math.degrees(math.acos(min(1.,max(-1.,R[2,2])))),jm
FEET=np.array([[4.5,3.4],[1.33,3.4],[-1.83,3.4],[-5,3.4],[4.5,-3.4],[1.33,-3.4],[-1.83,-3.4],[-5,-3.4]])
def one(al,ph,w0,md,k=1.,mu=.7,f1=1.,f2=1.,hard=False,dcg=(0,0,0),Js=1.,mass=None,dt=4e-4,T=10.):
    M_,cg,J=DATA['mcj'] if mass is None else mass; cg=np.array(cg)+dcg; J=np.array(J)*Js; B=np.array(DATA['Pstiff' if hard else 'P']); pd=np.array([[*p[:3],p[3],2e7,8,-1] for p in DATA['pads']]); P=np.vstack([B,pd]); C=np.zeros((len(P),3)); C[len(B):]=np.array([p[4] for p in DATA['pads']])*k
    a=math.radians(al); d=np.array([math.cos(math.radians(ph)),math.sin(math.radians(ph))]); th=balance(B,cg,d,a)+1e-3; ax=np.array([-d[1],d[0],0.]); R=spin(np.eye(3),ax,th); wk=np.full(8,9.)
    if md: wk[(FEET-cg[:2])@d>0]=th+math.radians(5)
    r=(P[:,:3]-cg)@R.T; i=r[:,2].argmin(); x=np.array([0,0,-r[i,2]]); w=ax*w0; return rig(P,C,M_,cg,J,R,x,-np.cross(w,r[i]),w,np.array([G*math.sin(a)*d[0],G*math.sin(a)*d[1],-G*math.cos(a)]),mu,wk,T,dt,f1,f2,DATA['slew'][0],np.array(DATA['slew'][1:]),np.array([1,0,2.29]))
SET=[(al,ph,w0,md) for al in (0.,10.) for ph in range(0,360,15) for w0 in (.05,.15,.3) for md in (0,1)]        # 288
FWD=[(al,ph,w0,0) for al in (0.,10.) for ph in range(-45,46,15) for w0 in (.05,.3,.6)]
if __name__=='__main__':
    import time
    def go(lab,S_=SET,**kw):
        t=time.time(); o=[one(*s,**kw) for s in S_]; hit=[(round(q[1]/1e3),s) for q,s in zip(o,S_) if q[1]>0 or q[0]<0]; print(f"{lab:58s} touched {len(hit):3d} of {len(S_)}, most {max([h[0] for h in hit],default=0):4d} kJ; smallest clearance {min(q[0] for q in o):5.2f} m, 5 lowest {[round(float(z),2) for z in sorted(q[0] for q in o)[:5]]}; crush {max(q[2] for q in o):.2f} m, pads {max(q[3] for q in o)/1e6:.1f} MN; joint pull {-min(q[5][1,2] for q in o)/1e3:.0f} kN at {S_[int(np.argmin([q[5][1,2] for q in o]))]} press {max(q[5][0,2] for q in o)/1e3:.0f}; {sorted(hit,reverse=True)[:3]} {time.time()-t:.0f} s",flush=True)
    for a in sys.argv[1:]:
        kw=eval('dict('+a+')'); S_=FWD if kw.pop('fwd',0) else SET; S_=[q for q in S_ if q[0]>0] if kw.pop('ten',0) else S_; S_=[(*q[:2],.6,q[3]) for q in S_ if q[2]==.3] if kw.pop('fast',0) else S_; go(a,S_,**kw)
