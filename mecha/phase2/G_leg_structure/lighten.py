"""STUDY, not the present design: how light each part could be if its plates were machined to a smooth thickness and its welds stood away from the peaks, with NO limit relaxed:
W1 and W4 at most 180 MPa von Mises at mid-plate at every point clear of corners, W4D at most yield/1.21 = 537, 5 000 h on package A's spectrum.
Corners are machined fillets: class 125 on the face stress x 1.2 for the notch, thickness and 1.35 factors as before (about the same demand as class 100 on the hot-spot stress). The remaining long weld must lie where the stress is low; it is not modelled.
Method: fully stressed sizing, then repair rounds. Every shell element gets its own thickness in 1 mm steps, at least 8 mm (7 in thin diaphragms), smoothed over 60 mm to the larger value. Pin eyes and package A's plates keep their thickness.
A shell model does not show the true stress inside a corner: solid models are needed before anyone relies on it. Run: python lighten.py tibia|coxa|femur|bay <mesh> [rounds]"""
import sys,json,time,numpy as np; from scipy.spatial import cKDTree
part,sz=sys.argv[1],float(sys.argv[2]); NR=int(sys.argv[3]) if len(sys.argv)>3 else 5; sys.argv=['x']
import fe,report_fe as rf,loads as lo,design as d; from fe import voigt
if part=='bay': import fe_bay as M
else: import importlib; M=importlib.import_module('fe_'+part)
FIELD={}; E0=[]; solve0=fe.Model.solve
def solve(s,*a,**k):
    cen=np.array([np.mean([s.N[n] for n in c],0) for _,_,c in s.E]); pl=np.array([i for i,_,_ in s.E]); t=np.array([q for _,q,_ in s.E]); s.cen,s.epl=cen,pl; s.t0=t.copy()
    for i,(T,v) in FIELD.items(): j=np.where(pl==i)[0]; t[j]=v[T.query(cen[j])[1]]
    s.E=[(i,float(q),c) for (i,_,c),q in zip(s.E,t)]; return solve0(s,*a,**k)
fe.Model.solve=solve; CS=lo.cases(); rf.CASES=CS
def build():
    if part!='bay': m=M.build(sz,f'li{part}'); A={c:M.factors(CS[c]) for c in ('W1','W4','W4D')}; return m,{c:a[:,lo.hull(a)] for c,a in A.items()},M.factors,M.eyes(m)
    m=M.build(sz,'libay',M.KIND); return m,LCB,M.fat_factors,M.eyes(m)|np.char.find(m.name_of.astype(str),'(A)').__ge__(0)
if part=='bay': LCB={'W1':M.combos(CS['W1'],'W1'),'W4':M.combos(CS['W4'],'W4'),'W4D':M.combos(CS['W4D'],'W4',1.3)}
def t00(m):
    o=np.zeros(len(m.key))
    for i in set(m.epl.tolist()): j=np.where(m.epl==i)[0]; k=np.where(m.pl==i)[0]; o[k]=m.t0[j][cKDTree(m.cen[j]).query(m.xyz[k])[1]]
    return o
def judge(m,A,fac,skip):
    ok=~skip&(m.dw>0); u=np.zeros(len(m.key)); r={}
    clear=m.dw>np.minimum(m.th,t00(m))      # distance from a corner in the ORIGINAL thickness: thickening a spot must not take it out of the check
    for c,l in (('W1',180.),('W4',180.),('W4D',537.)):
        ix,mid,face,_=m.scan(A[c],ok); k=clear[ix]; r[c]=round(float(mid[k].max()),1); v=np.where(k,mid/l,0.); u[ix]=np.maximum(u[ix],v)
        if c=='W4': r['at']=(str(m.name_of[ix[k][mid[k].argmax()]]),m.xyz[ix[k][mid[k].argmax()]].round().tolist()); q=ix[np.argsort(-face)[:900]]
    aa=np.array([m.fr[i][1] for i in m.pl[q]]); bb=np.array([m.fr[i][2] for i in m.pl[q]]); G=[]
    for a in np.radians(range(0,180,30)):
        V=voigt(np.cos(a)*aa+np.sin(a)*bb); G+=[np.einsum('spc,pc->ps',X[:,q],V) for X in (m.SB,m.ST2)]
    f=np.where(m.dw[q]<np.maximum(m.th[q],t00(m)[q]),1.2,1.)[:,None]; D,_=rf.fatigue(m,fac,points=(np.concatenate([g*f for g in G]),np.tile(m.th[q],len(G)),np.full(len(q)*len(G),125.))); D=D.reshape(-1,len(q)).max(0); r['life_h']=round(5000/float(D.max())); r['fatigue_at']=(str(m.name_of[q[D.argmax()]]),m.xyz[q[D.argmax()]].round().tolist()); u[q]=np.maximum(u[q],D**.25); return u,r
hist=[]; best=None
for r in range(NR+8):      # NR sizing rounds, then up to seven repair rounds that only add steel where a limit is still exceeded
    t0=time.time(); m,A,fac,skip=build(); u,o=judge(m,A,fac,skip); kg=rf.mass(m); good=o['W1']<=180 and o['W4']<=180 and o['W4D']<=537 and o['life_h']>=5000; hist.append(dict(round=r,plates_kg=round(kg,1),passes=good,**o)); print(part,hist[-1],f'{time.time()-t0:.0f} s',flush=True)
    if good and r and (best is None or kg<best['plates_kg']): best=hist[-1]
    if good and r>=NR: break
    # largest use of each element, then a fully stressed step
    own=~np.array([('(A)' in p['name'] or p['name']=='stud plate') for p in m.p])[m.epl]; keyi={}
    T=np.array([t for _,t,_ in m.E]); sk={}; 
    for k,(i,t,n) in enumerate(m.key): keyi[(i,t,n)]=k
    ue=np.array([max(u[keyi[(i,t,n)]] for n in c) for i,t,c in m.E]); se=np.array([any(skip[keyi[(i,t,n)]] for n in c) for i,t,c in m.E]); lim=.97
    for i in set(m.epl):
        j=np.where((m.epl==i)&own)[0]
        if not len(j): continue
        K=cKDTree(m.cen[j]); nb=K.query_ball_point(m.cen[j],60.); un=np.array([ue[j][q].max() for q in nb]); tm=np.minimum(8.,m.t0[j].min()); n_=np.maximum(tm,T[j]*np.clip((np.maximum(un,.02)/lim)**.8,.72,1.25)); n_=np.where(se[j],m.t0[j],n_); n_=np.array([n_[q].mean() for q in nb])*.5+n_*.5; n_=np.where(se[j],m.t0[j],np.ceil(n_-.25))
        if r>=NR-1: ur=np.array([ue[j][q].max() for q in K.query_ball_point(m.cen[j],80.)]); n_=np.where(ur>.985,np.ceil(T[j]*np.clip((ur/.95)**1.2,1.04,1.35)),T[j])      # also next to pin eyes
        FIELD[i]=(K,n_)
f=d.HERE/'results_lighten.json'; J=json.load(open(f)) if f.exists() else {}; J[part if part!='bay' else 'bay '+M.KIND]=dict(mesh_mm=sz,present=hist[0],best=best,history=hist); json.dump(J,open(f,'w'),indent=1); print('best',best)
