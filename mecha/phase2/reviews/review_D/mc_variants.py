"""Review D, method check of H repair 1. Runs package H's OWN code (a copy of its folder in my scratch directory, file times in REVIEW.md) with one assumption changed at a time, at the spots that H itself reports as the worst. Not an independent model: that is mc_boom.py.
Changes: finer reading of the peaks, 36 stress directions instead of 8, other random numbers, drum speed, share of the swing at 4 x drum speed, joint cases. Run: python mc_variants.py boom|stick|hitch"""
import sys,json,time,math,pathlib,numpy as np
CP=pathlib.Path('/tmp/claude-0/s/358939643665/scratchpad/review_D/m/phase2/H_arm_structure'); sys.path.insert(0,str(CP)); OUT=pathlib.Path(__file__).resolve().parent
from design import *; import solid as S,dyn as Y
def cut(R,at,r=14.):
    k=np.zeros(len(R.X),bool)
    for p in at: k|=np.linalg.norm(R.X-np.array(p,float),axis=1)<r
    c=S.classes(R)[k]; import copy; q=copy.copy(R); q.X,q.N,q.S=R.X[k],R.N[k],R.S[:,k].astype(float); return q,c
def nstress(R,na):
    t,q=S.tangent(R.N); a=np.arange(na)*math.pi/na; s=R.S; M=np.stack([np.stack([s[...,0],s[...,3],s[...,5]],-1),np.stack([s[...,3],s[...,1],s[...,4]],-1),np.stack([s[...,5],s[...,4],s[...,2]],-1)],-2); d=np.cos(a)[None,:,None]*t[:,None]+np.sin(a)[None,:,None]*q[:,None]; return np.einsum('nai,unij,naj->una',d,M,d,optimize=True)
def life(R,cl,var='damp5',na=8,pad=1,seed=3,rpm=65.,hx=None,sw=.5,share=0.,wsh=1.,gam=1.35,top=1,mean=1.):
    """lowest life over the nodes of R; every node and every direction gets the full count when few enough"""
    v=Y.VAR[var]; hx=hx or Y.HX; Y.RPM=rpm; Q=nstress(R,na); nu,nn,_=Q.shape; Qf=Q.reshape(nu,-1); rng=np.random.default_rng(seed); fi=np.nonzero(Y.FQ<Y.FCUT)[0]; HL=[]; rank=np.zeros((8,Qf.shape[1]))
    for k in Y.WORK:
        q=POSES[k]; d=Y.Dyn(q,**v); Fi=d.force(Y.FQ[fi]); um={s:Y.unitmap(R,q,d,dict(S=float(s),W=float(s)*wsh,E=share*s)) for s in (1,-1)}; N=Y.NT_*pad
        for j,(e,sh,_) in enumerate(Y.dirset(q[2])):
            U=um[int(sh['S'])]; H=np.zeros((N//2+1,nu),complex); H[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*Y.drive(rng,hx,sw)[fi,None]*mean; L=np.fft.irfft(H*N/2,N,axis=0); HL.append((j,L,U[:,:3]@e)); w,V=np.linalg.eigh(np.cov(L.T)); P=(V*np.sqrt(np.maximum(w,0))).T; rank[j]+=np.einsum('ij,ij->j',P@Qf,P@Qf)**2.5
    val=rank.max(0).reshape(nn,na); ang=val.argmax(1); val=val.max(1)*(160/cl)**5; p=np.argsort(-val)[:40]; q=Qf[:,p*na+ang[p]]; ca=cl[p]; D=np.zeros((8,len(p))); reps=3000*3600/Y.TT/len(Y.WORK)
    for j,L,st in HL:
        D[j]+=reps*Y.many(np.ascontiguousarray((L@q).T),ca,gam,False); s0=abs(st@q)
        for F,m in ((2**.5*M1,120000.),(1.3*M2,15000.)): D[j]+=m/len(Y.WORK)*Y.many(np.stack([0*s0,F*s0,0*s0],1),ca,gam,False)
    Y.RPM=65.; T=D.max(0); i=T.argmax(); return round(3000/T[i]),R.X[p[i]].round().astype(int).tolist()
if __name__=='__main__':
    p=sys.argv[1]; J=json.load(open(CP/'fatigue_solid.json')); f=OUT/'mc_variants.json'; O=json.load(open(f)) if f.exists() else {}
    R=S.Sol(p,'final_b'); fit=S.pinfit(R); at=[r['at'] for k in ('damp5','pins loose damp5','damp5 welds 100','x4','soft','half') for r in J[f'{p} b {k}'][:4]]; at=[a for i,a in enumerate(at) if all(math.dist(a,b)>12 for b in at[:i])]
    W=S.moved(R,fit['loose']); A,cA=cut(R,at); B_,cB=cut(W,at); w100=lambda c:np.where(c<120,c*100/112,c); print(p,len(at),'spots',len(A.X),'nodes',flush=True)
    def go(n,*a,**k): t=time.time(); O[f'{p} | {n}']=x=life(*a,**k); json.dump(O,open(f,'w'),indent=0); print(n,x,round(time.time()-t,1),'s',flush=True)
    if len(sys.argv)<3:
     for lab,M,c in (('design place',A,cA),('worn pins',B_,cB)):
         go(f'{lab}: as H',M,c); go(f'{lab}: 4 x finer time steps',M,c,pad=4); go(f'{lab}: 36 directions, 4 x finer',M,c,na=36,pad=4)
     for s in (11,12,13): go(f'worn pins: other random numbers {s}',B_,cB,seed=s)
     go('worn pins, weld class 100',B_,w100(cB)); go('worn pins, weld class 100, legs half as stiff',B_,w100(cB),var='half'); go('worn pins, weld class 100, soft legs',B_,w100(cB),var='soft')
     for r in (50.,57.,60.,70.,73.): go(f'design place: {r:.0f} rpm',A,cA,rpm=r)
     for a in (.05,.1,.2): go(f'design place: extra {a:.2f} at 4 x drum speed',A,cA,hx=Y.HX|{4:a})
    for a in (4,):
        go('design place: all swing at 4 x, 5 %',A,cA,hx={4:1.}); go('design place: all swing at 4 x, 57 rpm',A,cA,hx={4:1.},rpm=57.); go('design place: all swing at 4 x, 50 rpm',A,cA,hx={4:1.},rpm=50.)
    go('design place: extra 0.15 at 4 x drum speed',A,cA,hx=Y.HX|{4:.15})
    if p=='boom': go('one fork arm alone, 5 %',A,cA,share=1.); go('one fork arm alone, worn pins, 5 %',B_,cB,share=1.)
    m140=lambda c:np.where(c>150,140.,w100(c)); go('design place: machined parent class 140, welds 100',A,m140(cA)); go('worn pins: machined parent class 140, welds 100',B_,m140(cB))
    go('worn pins, 60 rpm',B_,cB,rpm=60.); go('worn pins, 73 rpm',B_,cB,rpm=73.); go('design place: mean force x 0.83 (C eases the push at 50 % swing)',A,cA,mean=.83); go('worn pins, welds 100: mean force x 0.83',B_,w100(cB),mean=.83)
