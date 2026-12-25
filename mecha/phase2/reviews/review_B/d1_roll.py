"""Review B, package D's roll frame at 90 t: own model. The whole frame (about 220 large-turning beam elements with plastic hinges) rides on the rigid machine and meets the ground tube by tube; there is no 'pad force'.
Explicit time steps. Read as data (d1_data.json): frame nodes, tube sizes, contact points and masses of package D. Units N, m, kg, s.
Hinge laws: 0 no loss of strength (what a beam model without folding gives); 1 wall folding, moment falls with plastic turn; 2 as 1 and the tube tears at a given turn (falls to 0.1).
Yield: |N/Np| + 0.75 m <= 1 and m <= 1 (axial force kept, moment cut back), m = (my^1.66 + mz^1.66)^(1/1.66), for square tube (EN 1993-1-1 form)."""
import json,math,pathlib,numpy as np,numba as nb
H=pathlib.Path(__file__).resolve().parent; DATA=json.load(open(H/'d1_data.json')); G=9.81
def frame(lev='108',fy=960*.9,fu=1060*.9,el=.5,dt=4e-5,fit=1.18,kt=1.,scale=None):
    """nodes and elements in body axes. kt: wall thickness factor on all tubes; scale: dict group -> (h, t) in mm"""
    D=DATA[lev]; X=[np.array(v) for v in D['N'].values()]; ix={k:i for i,k in enumerate(D['N'])}; E=[]
    for a,b,h,t,g in D['M']:
        if scale and g in scale: h,t=scale[g]
        h,t=h/1e3,t*kt/1e3; A,B=X[ix[a]],X[ix[b]]; L=np.linalg.norm(B-A); n=max(1,int(round(L/el))); last=ix[a]
        e1=(B-A)/L; r=np.array([1.,0,0]) if abs(e1[0])<.9 else np.array([0,0,1.]); e2=np.cross(r,e1); e2/=np.linalg.norm(e2); e3=np.cross(e1,e2)
        for j in range(n):
            if j==n-1: k=ix[b]
            else: X.append(A+(B-A)*(j+1)/n+e2*L/500*math.sin(math.pi*(j+1)/n)); k=len(X)-1      # bow of 1/500 as D
            E.append((last,k,h,t)); last=k
    X=np.array(X); n=len(E); c=np.array([(a,b) for a,b,_,_ in E]); h=np.array([q[2] for q in E]); t=np.array([q[3] for q in E]); A=h**2-(h-2*t)**2; I=(h**4-(h-2*t)**4)/12; W=(h**3-(h-2*t)**3)/4; Jt=t*(h-t)**3
    d=X[c[:,1]]-X[c[:,0]]; L=np.linalg.norm(d,axis=1); T0=np.zeros((n,3,3))
    for i in range(n): e1=d[i]/L[i]; r=np.array([1.,0,0]) if abs(e1[0])<.9 else np.array([0,0,1.]); e2=np.cross(r,e1); e2/=np.linalg.norm(e2); T0[i]=np.stack([e1,e2,np.cross(e1,e2)],1)
    m=np.zeros(len(X)); Ir=np.zeros(len(X)); hn=np.zeros(len(X))
    for i,(a,b) in enumerate(c):
        q=A[i]*L[i]*7850*fit/2; K=1.5*8*210e9*I[i]/L[i]*dt**2
        for k in (a,b): m[k]+=q; Ir[k]+=max(q*L[i]**2/12,K); hn[k]=max(hn[k],h[i])
    base=np.array([ix[k] for k in ix if k[0]=='b']); return dict(X=X,c=c,L=L,T0=T0,A=A,I=I,W=W,Jt=Jt,h=h,t=t,m=m,Ir=Ir,hn=hn,base=base,names=list(ix),fy=fy,fu=fu,mass=m.sum(),slender=(h-3*t)/t/math.sqrt(235e6/(fy*1e6)))
@nb.njit(cache=True)
def soft(th,law,s,tear,fuy):
    """strength factor of a hinge after plastic turn th; s: wall slenderness (h-3t)/t / eps (class 1 to 33, class 2 to 38, class 3 to 42)"""
    f=1+(fuy-1)*min(1.,th/.12)
    if law==0: return f
    r0=.10 if s<33 else .05 if s<38 else .02                    # turn at which the wall starts to fold (own estimate for S960)
    f=1+(fuy-1)*min(1.,min(th,r0)/.12)
    if th>r0: f*=max(.35,1-1.6*(th-r0)) if th<r0+.25 else max(.35,.60-.6*(th-r0-.25))
    if law==2 and th>tear: f=.1
    return f
@nb.njit(cache=True)
def cr(a,b): return np.array([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
@nb.njit(cache=True)
def spin(R,w,dt):
    n=math.sqrt(w[0]**2+w[1]**2+w[2]**2)*dt
    if n<1e-12: return R
    W=np.array([[0.,-w[2],w[1]],[w[2],0.,-w[0]],[-w[1],w[0],0.]])*dt; return R+(math.sin(n)/n)*(W@R)+((1-math.cos(n))/(n*n))*(W@(W@R))
@nb.njit(cache=True)
def ortho(R):
    a=R[:,0]/math.sqrt((R[:,0]**2).sum()); b=R[:,1]-(a@R[:,1])*a; b/=math.sqrt((b**2).sum()); c=cr(a,b); R[:,0]=a; R[:,1]=b; R[:,2]=c
@nb.njit(cache=True)
def run(X0,c,L0,T0,A,I,W,Jt,hh,tt,sl,m,Ir,hn,base,fy,fuy,law,tear,kf,P,mb,cgb,Jb,mt,cgt,Jtot,R,x,v,w,dx,dy,sg,cg_,mu,weak,T,dt,cab,push,pdir,pv,rate,Sm,Scg,ro):
    """push: list of node numbers pushed (-1: none, free roll) at speed pv along pdir with the body held."""
    n=len(X0); ne=len(c); np_=len(P); g=np.array([G*sg*dx,G*sg*dy,-G*cg_]); held=push[0]>=0; act=held; X=np.zeros((n,3)); V=np.zeros((n,3)); O=np.zeros((n,3)); Q=np.zeros((n,3,3)); ps=np.zeros(np_); wk=np.zeros(np_); pp=np.zeros((ne,6)); thp=np.zeros((ne,2)); time=0.; Ji=np.linalg.inv(Jtot); M_,cg0,J_=mt,cgt.copy(),Jtot.copy(); nh=int(T/dt)//200+2; hist=np.zeros((nh,12)); ih=0; it=0; clr=9.; intr=-9.; t_in=-1.; tact=-1.; cabF=0.; jf=np.zeros(6); jev=np.zeros((4,7)); basef=np.zeros((len(base),3)); bpk=np.zeros((len(base),6)); Eh=0.; Fp=0.; Up=0.; amax=0.; Efr=0.; Wg=0.; Wf=0.; frmax=0.; torn=0; fgk=np.zeros((n,3)); fmx=0.
    isb=np.full(n,-1); TA=T0.copy(); TB=T0.copy()                         # orientation of each element end; plastic turns are written into it, so elastic turns stay small
    for i in range(len(base)): isb[base[i]]=i
    def_=np.zeros(6)
    if held:
        for j in range(n): X[j]=X0[j]; Q[j]=np.eye(3)
    while time<T:
        h_=dt if act else 2e-4; F=M_*g; Tq=np.zeros(3); tilt=math.acos(min(1.,max(-1.,R[2,2]))); Fs=np.zeros(3); Ts=np.zeros(3); Fcab=0.
        if not held:
            for i in range(np_):
                lg=int(P[i,6])
                if lg>=0 and tilt>weak[lg]: ps[i]=0.; continue
                rb=np.array([P[i,0]-cg0[0],P[i,1]-cg0[1],P[i,2]-cg0[2]]); r=R@rb; z=x[2]+r[2]
                if P[i,5]==6 : clr=min(clr,z)
                pen=-z
                if pen<=ps[i]: continue
                k=P[i,4]; fn=k*(pen-ps[i]); cp=P[i,3]
                if fn>cp: d=max(0.,pen-cp/k-ps[i]); wk[i]+=cp*d; ps[i]+=d; fn=cp
                vp=v+cr(w,r); vt=math.sqrt(vp[0]**2+vp[1]**2); q=mu*fn/max(vt,.03); f=np.array([-q*vp[0],-q*vp[1],fn]); Wf+=q*vt*vt*h_; F+=f; Tq+=cr(r,f)
                if P[i,5]==6: Fcab+=fn
                if P[i,5]>=5: Fs+=f; Ts+=cr(R@np.array([P[i,0]-ro[0],P[i,1]-ro[1],P[i,2]-ro[2]]),f)
        cabF=max(cabF,Fcab)
        if not act:
            zm=9.
            for j in range(n): r=R@(X0[j]-cg0); zm=min(zm,x[2]+r[2]-hn[j]/2)
            if zm<.02:                                                      # hand over: frame becomes free
                act=True; tact=time; r=R@(cgb-cg0); xn=x+r; vn=v+cr(w,r)
                for j in range(n): q_=R@(X0[j]-cg0); X[j]=x+q_; V[j]=v+cr(w,q_); O[j]=w; Q[j]=R
                x=xn; v=vn; M_=mb; cg0=cgb.copy(); J_=Jb.copy(); Ji=np.linalg.inv(Jb); continue
        fgmax=0.; fgt=0.
        if act:
            FN=np.zeros((n,3)); MN=np.zeros((n,3)); Eh=0.
            for e in range(ne):
                a,b=c[e]; d=X[b]-X[a]; L=math.sqrt(d@d); e1=d/L; Ta=Q[a]@TA[e]; Tb=Q[b]@TB[e]; s=Ta[:,1]+Tb[:,1]; s=s-(s@e1)*e1; s=s/math.sqrt(s@s); e3=cr(e1,s); EE=np.zeros((3,3)); EE[:,0]=e1; EE[:,1]=s; EE[:,2]=e3
                ra=.5*(cr(e1,Ta[:,0])+cr(s,Ta[:,1])+cr(e3,Ta[:,2])); rb=.5*(cr(e1,Tb[:,0])+cr(s,Tb[:,1])+cr(e3,Tb[:,2])); q=math.sqrt(ra@ra); ra*=(math.atan2(q,.5*(e1@Ta[:,0]+s@Ta[:,1]+e3@Ta[:,2]-1))/q if q>1e-9 else 1.); q=math.sqrt(rb@rb); rb*=(math.atan2(q,.5*(e1@Tb[:,0]+s@Tb[:,1]+e3@Tb[:,2]-1))/q if q>1e-9 else 1.); ta=EE.T@ra; tb=EE.T@rb
                kA=2.1e11*A[e]/L0[e]; kI=2.1e11*I[e]/L0[e]; kT=.808e11*Jt[e]/L0[e]; u=L-L0[e]; ph=tb[0]-ta[0]
                N=kA*(u-pp[e,0]); Tt=kT*ph; ay,by,az,bz=ta[1],tb[1],ta[2],tb[2]; May,Mby,Maz,Mbz=kI*(4*ay+2*by),kI*(2*ay+4*by),kI*(4*az+2*bz),kI*(2*az+4*bz)
                Mp=W[e]*fy*kf; Np=A[e]*fy*kf; sa=soft(thp[e,0],law,sl[e],tear,fuy); sb=soft(thp[e,1],law,sl[e],tear,fuy); un=abs(N)/Np; ut=abs(Tt)/(Mp*.87)
                cn=.98*min(sa,sb); fn_=max(1.,un/cn); N/=fn_; un=min(un,cn); ma=((abs(May)/Mp)**1.66+(abs(Maz)/Mp)**1.66)**(1/1.66); mbb=((abs(Mby)/Mp)**1.66+(abs(Mbz)/Mp)**1.66)**(1/1.66); ma=math.sqrt(ma*ma+ut*ut); mbb=math.sqrt(mbb*mbb+ut*ut)
                fa=ma/(sa*min(1.,(1-un/sa)/.75)); fb=mbb/(sb*min(1.,(1-un/sb)/.75)); f=max(fa,fb,fn_)      # the axial force is kept, the moment is cut back to what the section still holds
                if f>1:
                    o=pp[e,0]; pp[e,0]=u-N/kA; dn=abs(pp[e,0]-o); Efr+=abs(N)*dn; thp[e,0]+=dn/hh[e]; thp[e,1]+=dn/hh[e]; q=max(1.,fa,fb)
                    if q>1:
                        da=np.zeros(3); db=np.zeros(3); Tt/=q; db[0]=ph-Tt/kT
                        if fa>1: May/=fa; Maz/=fa
                        if fb>1: Mby/=fb; Mbz/=fb
                        if fa>1 and fb>1: da[1]=ay-(2*May-Mby)/(6*kI); db[1]=by-(2*Mby-May)/(6*kI); da[2]=az-(2*Maz-Mbz)/(6*kI); db[2]=bz-(2*Mbz-Maz)/(6*kI)
                        elif fa>1: da[1]=ay-(May/kI-2*by)/4; da[2]=az-(Maz/kI-2*bz)/4; Mby=kI*(2*(ay-da[1])+4*by); Mbz=kI*(2*(az-da[2])+4*bz)
                        else: db[1]=by-(Mby/kI-2*ay)/4; db[2]=bz-(Mbz/kI-2*az)/4; May=kI*(4*ay+2*(by-db[1])); Maz=kI*(4*az+2*(bz-db[2]))
                        Efr+=Tt*db[0]+May*da[1]+Maz*da[2]+Mby*db[1]+Mbz*db[2]; thp[e,0]+=math.sqrt(da[1]**2+da[2]**2); thp[e,1]+=math.sqrt(db[1]**2+db[2]**2)
                        TA[e]=Q[a].T@spin(Ta,EE@(-da),1.); TB[e]=Q[b].T@spin(Tb,EE@(-db),1.); ortho(TA[e]); ortho(TB[e])
                N+=(kA*2e-5*(e1@(V[b]-V[a])) if f<=1 else 0.); Ma=EE@np.array([-Tt,May,Maz]); Mb=EE@np.array([Tt,Mby,Mbz]); S=cr(e1,Ma+Mb)/L; FN[a]+=N*e1+S; FN[b]-=N*e1+S; MN[a]-=Ma; MN[b]-=Mb
            for j in range(n):
                f=FN[j]+m[j]*g if not held else FN[j].copy(); z=X[j,2]-hn[j]/2
                if not held and z<0:
                    fn=max(0.,2e7*(-z)-2e4*V[j,2]); vt=math.sqrt(V[j,0]**2+V[j,1]**2); q=mu*fn/max(vt,.05); f[0]-=q*V[j,0]; f[1]-=q*V[j,1]; f[2]+=fn; Wf+=q*vt*vt*h_; fgt+=fn; fmx=max(fmx,fn)
                if isb[j]>=0:                                               # bolted (pinned) to the hip frame
                    r=X[j]-x; ft=f
                    if not held: F+=ft; Tq+=cr(r,ft); X[j]=x+R@(X0[j]-cg0); V[j]=v+cr(w,X[j]-x)
                    fb_=R.T@ft; i=isb[j]; basef[i]+=min(1.,h_/.005)*(fb_-basef[i])
                    for k in range(3): bpk[i,k]=max(bpk[i,k],basef[i,k]); bpk[i,3+k]=min(bpk[i,3+k],basef[i,k])
                else:
                    pushed=False
                    if held:
                        for k in push: pushed=pushed or k==j
                    if pushed:                                              # driven along pdir only, free sideways
                        q=f@pdir; Fp-=q; f=f-q*pdir; V[j]+=h_*f/m[j]; V[j]+=(pv*min(1.,time/.02)-V[j]@pdir)*pdir
                    else: V[j]+=h_*f/m[j]
                    if not held: vr=v+cr(w,X[j]-x); V[j]-=min(1.,2.*h_)*(V[j]-vr)
                    else: V[j]*=1-5.*h_
                    X[j]+=h_*V[j]
                O[j]+=h_*MN[j]/Ir[j]; wr=w if not held else np.zeros(3); O[j]-=min(1.,5.*h_)*(O[j]-wr); Q[j]=spin(Q[j],O[j],h_)
                if it%100==0: ortho(Q[j])
            frmax=max(frmax,fgt)
            if it%25==0 and not held:
                for j in range(n):
                    if isb[j]>=0: continue
                    y=R.T@(X[j]-x)+cg0; k=9.
                    for a_ in range(3): k=min(k,min(y[a_]-cab[a_,0],cab[a_,1]-y[a_])+hn[j]/2)
                    if k>intr: intr=k
                    if k>0 and t_in<0: t_in=time
        if held:
            Up+=Fp*pv*min(1.,time/.02)*h_
            if it%200==0 and ih<nh: hist[ih,0]=time; hist[ih,1]=max(0.,time-.01)*pv; hist[ih,2]=Fp/1e3; hist[ih,3]=Up/1e3; hist[ih,4]=thp.max(); ih+=1
            Fp=0.; time+=h_; it+=1; continue
        Wg+=h_*M_*(g@v)
        if act:
            for j in range(n): Wg+=h_*m[j]*(g@V[j])
        wb=R.T@w; Tb=R.T@Tq; ab=Ji@(Tb-cr(wb,J_@wb)); al=R@ab; ac=F/M_
        rs=R@(Scg-cg0); as_=ac+cr(al,rs)+cr(w,cr(w,rs))-g; Fj=Sm*as_-Fs; Tj=cr(R@(Scg-ro),Sm*as_)-Ts; hj=np.zeros(6); hj[:3]=R.T@Fj; hj[3:]=R.T@Tj; jf+=min(1.,h_/.01)*(hj-jf); vals=(jf[2],-jf[2],math.sqrt(jf[0]**2+jf[1]**2),math.sqrt(jf[3]**2+jf[4]**2))
        for k in range(4):
            if vals[k]>jev[k,0]: jev[k,0]=vals[k]; jev[k,1:]=jf
        v=v+h_*ac; w=w+h_*al; x=x+h_*v; R=spin(R,w,h_)
        if it%100==0: ortho(R)
        if it%200==0 and ih<nh: hist[ih,0]=time; hist[ih,1]=math.degrees(tilt); hist[ih,2]=x[2]; hist[ih,3]=fgt/1e3; hist[ih,11]=(Wg-Wf-wk.sum())/1e3; hist[ih,4]=clr; hist[ih,5]=intr; hist[ih,6]=math.sqrt(w@w); hist[ih,7]=Efr/1e3; hist[ih,8]=.5*M_*(v@v)/1e3+.5*(wb@(J_@wb))/1e3; hist[ih,9]=thp.max(); hist[ih,10]=Fcab/1e3; ih+=1
        time+=h_; it+=1
        if act and time>tact+1. and ih>5 and hist[ih-1,8]<3. and hist[ih-2,8]<3.: break
    cw=0.
    for i in range(np_):
        if P[i,5]==6: cw+=wk[i]
    XB=np.zeros((n,3))
    for j in range(n): XB[j]=(R.T@(X[j]-x)+cg0) if not held else X[j]
    return hist[:ih],clr,intr,t_in,cabF,cw,Efr,frmax,jev,bpk,thp,XB,R,wk,fmx
def push(fr,names,d,law,tear=.2,D=.9,pv=2.,dt=4e-5,kf=1.):
    nd=np.array([fr['names'].index(k) for k in names]); d=np.array(d,float); d/=np.linalg.norm(d); z=np.zeros(3); e=np.eye(3)
    o=run(fr['X'],fr['c'],fr['L'],fr['T0'],fr['A'],fr['I'],fr['W'],fr['Jt'],fr['h'],fr['t'],fr['slender'],fr['m'],fr['Ir'],fr['hn'],fr['base'],fr['fy']*1e6,fr['fu']/fr['fy'],law,tear,kf,np.zeros((1,7)),1.,z,e,1.,z,e,e.copy(),z.copy(),z.copy(),z.copy(),0.,0.,0.,1.,.7,np.full(8,9.),D/pv+.01,dt,np.zeros((3,2)),nd,d,pv,0.,1.,z,z); return o
def balance(P,cg,d,al):
    for th in np.radians(np.arange(0,120,.05)):
        c,s=math.cos(th),math.sin(th); r=P[:,:3]-cg; q=r[:,:2]@d; z=-q*s+r[:,2]*c; h=q*c+r[:,2]*s; lo=z<z.min()+1e-3
        if z.min()*math.sin(al)-h[lo].max()*math.cos(al)>0: return th
MASS=(DATA['body'],DATA['MF'],DATA['cgf'],DATA['slew'])
def roll(fr,al,ph,w0,md,law,tear=.2,mu=.7,kf=1.,hard=False,T=9.,dt=4e-5,mass=MASS):
    (mb,cb,Jb),mf,cf,sl=mass; cb,Jb=np.array(cb),np.array(Jb); m=fr['m']; X=fr['X']; mf=m.sum(); cf=(m[:,None]*X).sum(0)/mf; Jf=np.zeros((3,3))
    for q,p in zip(m,X-cf): Jf+=q*((p@p)*np.eye(3)-np.outer(p,p))
    mt=mb+mf; cg=(mb*cb+mf*cf)/mt; par=lambda M,r: M*((r@r)*np.eye(3)-np.outer(r,r)); J=Jb+par(mb,cb-cg)+Jf+par(mf,cf-cg)
    P=np.array(DATA['Pstiff' if hard else 'P']); a=math.radians(al); d=np.array([math.cos(math.radians(ph)),math.sin(math.radians(ph))]); th=balance(P[P[:,5]!=8],cg,d,a)+1e-3; ax=np.array([-d[1],d[0],0.]); R=spin(np.eye(3),ax,th); feet=np.array([[4.5,3.4],[1.33,3.4],[-1.83,3.4],[-5,3.4],[4.5,-3.4],[1.33,-3.4],[-1.83,-3.4],[-5,-3.4]]); wk=np.full(8,9.)
    if md: wk[(feet-cg[:2])@d>0]=th+math.radians(5)
    r=(P[:,:3]-cg)@R.T; i=r[:,2].argmin(); x=np.array([0,0,-r[i,2]]); w=ax*w0; v=-np.cross(w,r[i])
    return run(X,fr['c'],fr['L'],fr['T0'],fr['A'],fr['I'],fr['W'],fr['Jt'],fr['h'],fr['t'],fr['slender'],m,fr['Ir'],fr['hn'],fr['base'],fr['fy']*1e6,fr['fu']/fr['fy'],law,tear,kf,P,mb,cb,Jb,mt,cg,J,R,x,v,w,d[0],d[1],math.sin(a),math.cos(a),mu,wk,T,dt,np.array([[0,1.75],[.45,1.85],[3.05,4.80]]),np.array([-1]),np.zeros(3),0.,0.,sl[0],np.array(sl[1:]),np.array([1,0,2.29]))
CASES={'side, mid pad':(['tML'],(0,-1,0)),'side, rear pad':(['tBL'],(0,-1,0)),'side, front pad':(['fL'],(0,-1,0)),'45 deg down, mid pad':(['tML'],(0,-.707,-.707)),'45 deg down, rear pad':(['tBL'],(0,-.707,-.707)),'on its back, front pads':(['fL','fR'],(0,0,-1)),'pitch back, rear pads':(['tBL','tBR'],(.8,0,-.6)),'pitch forward, front pad':(['fL'],(-.8,0,-.6))}
