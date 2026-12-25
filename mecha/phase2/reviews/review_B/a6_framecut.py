"""Method check of package A revision 6: cutting loads left out of the frame's fatigue sum.
A's stored force histories (arm_history.npz, from package H's model) go through own statics: shoulder and lift forces -> ring forces and moments -> eight feet (least squares), then onto A's stored unit stresses.
Own rainflow, class 90, factor 1.35, normal stress in 12 directions, at the elements that matter in walking or in cutting."""
import numpy as np,numba as nb,sys
W='/tmp/claude-0/s/358939643665/scratchpad/A_legs_structure/w/fe/'; M='/tmp/claude-0/s/358939643665/scratchpad/review_B/m6/'
c=np.load(M+'cases.npz'); a=np.load(W+'frame110fS.npz'); b=np.load(W+'frame110fA.npz'); n=a['S'].shape[1]; pn=a['pn'][a['pl']]; cen=a['cen']; INS=c['INS']; mine=c['mine']; w=np.load(M+'walkfat.npz'); KP=c['KP']; hK=.366
nS,nA=[str(x) for x in c['nS']],[str(x) for x in c['nA']]; iS={k:i for i,k in enumerate(nS)}; iA={k:i for i,k in enumerate(nA)}
q=np.load(W+'arm_history.npz'); h=q['h'].astype(np.float32); TT=float(q['TT']); px,pz,lx,lz=q['pins']; np_=len(h)//8
FEET=np.array([[x,s*3.4,0] for s in (1,-1) for x in (4.5,1.33,-1.83,-5.)]); X=lambda v: np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0.]])
def coef(F,Mo):
    """ring force F and moment Mo about (1, 0, 2.135) on the frame, feet in balance (least squares, equal stiffness): vectors for the two half models, 1e5 N units"""
    r0=np.array([1,0,2.135]); A=np.concatenate([np.r_[np.eye(3),X(p)] for p in FEET],1); f=np.linalg.pinv(A)@-np.r_[F,Mo+np.cross(r0,F)]; f=f.reshape(8,3); k=np.c_[f,np.cross(FEET-KP,f)]; s,t=np.zeros(len(nS)),np.zeros(len(nA)); mir=np.array([1,-1,1,-1,1,-1.])
    leg=lambda q: np.array([(q[0]+q[4]/hK)/2,(q[1]-q[3]/hK)/2,q[2],(q[0]-q[4]/hK)/2,(q[1]+q[3]/hK)/2,q[5]])/1e5
    for i in range(4):
        l,r=leg(k[i]),leg(k[i+4]*mir)
        for j,m in enumerate(('upper x','upper y','upper z','lower x','lower y','Mz')): s[iS[f'L{i} {m}']]+=(l[j]+r[j])/2; t[iA[f'L{i} {m}']]+=(l[j]-r[j])/2
    s[iS['ring Fx']]=F[0]/1e5; t[iA['ring Fy']]=F[1]/1e5; s[iS['ring Fz']]=F[2]/1e5; t[iA['ring Mx']]=Mo[0]/1e5; s[iS['ring My']]=Mo[1]/1e5; t[iA['ring Mz']]=Mo[2]/1e5; return s,t
def ringunits(psi):
    P=[(px,.2895,pz,0),(px,.2895,pz,2),(px,-.2895,pz,0),(px,-.2895,pz,2),(px,0,pz,1),(lx,0,lz,0),(lx,0,lz,2)]; o=[]; R=np.array([[np.cos(psi),-np.sin(psi),0],[np.sin(psi),np.cos(psi),0],[0,0,1]])
    for x,y,z,k in P: f=np.eye(3)[k]*1e3; r=np.array([x,y,z-2.135]); o.append(coef(R@f,R@np.cross(r,f)))
    return o
@nb.njit
def rain(x,c):
    D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    for v in x:
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]):
            r=abs(st[n-2]-st[n-3]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.); st[n-3]=st[n-1]; n-=2
    for i in range(n-1): r=abs(st[i+1]-st[i]); dm+=.5*((r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.))
    return dm
FS=a['S'][:,:,:,[0,2]][...,[0,1,3]].reshape(len(nS),-1); FA=b['S'][:,:,:,[0,2]][...,[0,1,3]].reshape(len(nA),-1); an=np.radians(np.arange(0,180,15)); C2=np.stack([np.cos(an)**2,np.sin(an)**2,2*np.cos(an)*np.sin(an)],1).astype(np.float32); cl=90/1.35; reps=3000*3600/TT/np_
for s_,t_ in ringunits(.5):      # everything must balance: resultant of A's unit loads
    assert max(abs((s_@a['res'])[[0,2,4]]*[1,1,1e-3]).max(),abs((t_@b['res'])[[1,3,5]]*[1,1e-3,1e-3]).max())<2,((s_@a['res']),(t_@b['res']))
print('unit loads balance within 1 N per kN'); cv=[np.cov(x.T) for x in h]
for psi in [float(x) for x in sys.argv[1:]] or [0.]:
    U=ringunits(np.radians(psi)); out={}
    for sg in (1,-1):
        S=np.stack([(s.astype(np.float32)@FS+sg*(t.astype(np.float32)@FA)).reshape(n,4,2,3)@C2.T for s,t in U]); S=S*INS[None,:,:,None,None]; S=S.reshape(7,n,-1); rk=np.zeros((8,)+S.shape[1:])
        for i in range(len(h)): va,ve=np.linalg.eigh(cv[i]); p=((ve*np.sqrt(np.maximum(va,0))).T).astype(np.float32); rk[i%8]+=(np.tensordot(p,S,1)**2).sum(0)**2.5
        v=rk.max(0); bd=v.argmax(1); top=v.max(1)*mine; sel=set(np.argsort(-top)[:25])|set(np.argsort(-w['DT']*mine)[:10])
        for k in sel:
            s=S[:,k,bd[k]]; d=np.zeros(8); g=0
            for i in range(len(h)): x=(h[i]@s).astype(float); d[i%8]+=reps*rain(x,cl); g=max(g,np.ptp(x))
            if d.max()>out.get(k,(0,))[0]: out[k]=(d.max(),d.mean(),g)
    print(f'slew {psi:.0f} deg'); seen={}
    for k,(d,m,g) in sorted(out.items(),key=lambda q:-q[1][0]):
        if seen.setdefault(pn[k],0)>=2: continue
        seen[pn[k]]+=1; print(f'   {pn[k]:26s} {np.round(cen[k]).astype(int).tolist()} cutting D worst line {d:.2f}, mean of 8 lines {m:.2f}, largest range {g:.0f} MPa; walking D {w["DT"][k]:.2f}; sum {d+w["DT"][k]:.2f}')
