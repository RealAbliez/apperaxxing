"""Common evaluation of a solved shell model: mid-plate and face von Mises clear of welds, hot-spot stress and fatigue damage at every weld toe."""
import json,pathlib,sys,numpy as np
from fe import vm; import loads as lo
HERE=pathlib.Path(__file__).resolve().parent; CASES=None; PH=np.radians(np.arange(-60,61,20))
def mass(m): X=m.xyz; T=np.array([(a,b,c,i) for i,_,a,b,c in m.tri]); a,b,c=X[T[:,0]],X[T[:,1]],X[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; th=np.array([t for _,t,*_ in m.tri]); return float((ar*th).sum()*7.85e-6)
def clear(m,f=1.): return m.dw>f*m.th      # at least one plate thickness from every weld toe
def evaluate(m,factors,part,sz,cases=('W1','W4','W4D','M2','ACC','REL','LOST'),skip=lambda m:np.zeros(len(m.key),bool),save=True,extra={}):
    global CASES; CASES=CASES or lo.cases(); ok=clear(m)&~skip(m); mx=np.max([m.th],0); R=dict(mesh_mm=sz,nodes=len(m.N),plates_kg=round(mass(m)),zones={},hot={}); names=[p['name'] for p in m.p]
    for c in cases:
        p=CASES[c]; Af=factors(p); h=lo.hull(Af); Af=Af[:,h]; ix,mid,face,arg=m.scan(Af,ok); z=R['zones'][c]={}
        for n in dict.fromkeys(x.rstrip(' -01').rstrip() if x[-1] in '10' else x for x in names):
            q=np.array([m.name_of[i].startswith(n) for i in ix]); 
            if not q.any(): continue
            k=np.where(q)[0]; i=k[mid[k].argmax()]; j=k[face[k].argmax()]; ph=h[arg[i]]; z[n]=dict(mid=round(float(mid[i]),1),face=round(float(face[j]),1),at=[round(float(v)) for v in m.xyz[ix[i]]],face_at=[round(float(v)) for v in m.xyz[ix[j]]],pose=[round(float(p['reach'][ph]),2),round(float(p['drop'][ph]),2),round(float(np.degrees(p['ang'][ph])))])
        if len(m.H['x']):
            g=lambda H:np.einsum('spc,sq->qpc',H,Af.astype(np.float32),optimize=True); v=np.zeros(len(m.H['x']))
            for H in (m.hB,m.hT): v=np.maximum(v,abs(H.T@Af).max(1))
            i=np.argsort(-v)[:400]; o=[];seen=set()
            for j in i:
                k=(names[m.H['plate'][j]].rstrip(' -01').rstrip(),str(m.H['others'][j]))
                kk=(k[0],k[1].replace(' -1',' 1'))
                if kk in seen: continue
                seen.add(kk); o.append(dict(plate=k[0],to=k[1],hot=round(float(v[j]),1),at=[round(float(q)) for q in m.H['x'][j]]))
                if len(o)>=12: break
            R['hot'][c]=o
    R.update(extra)
    if save:
        f=HERE/f'results_{part}.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{sz:g} mm']=R; json.dump(J,open(f,'w'),indent=1)
    return R
def show(R,n=30):
    c=list(R['zones']); print('  mid-plate / face von Mises, MPa, clear of welds:',*c)
    for z in sorted(R['zones'][c[1] if len(c)>1 else c[0]],key=lambda z:-R['zones'][c[1] if len(c)>1 else c[0]][z]['mid'])[:n]: print(f'  {z:34s}'+'  '.join(f"{R['zones'][q][z]['mid']:4.0f}/{R['zones'][q][z]['face']:4.0f}" for q in c),R['zones'][c[1]][z]['at'],R['zones'][c[1]][z]['pose'])
    for q in ('W1','W4'):
        if q in R['hot']: print(f'  hot spots {q}:',' | '.join(f"{h['plate']} at {h['to']} {h['hot']:.0f} {h['at']}" for h in R['hot'][q][:8]))
def masses(m):
    X=m.xyz; o={}
    for i,t,a,b,c in m.tri: n=m.p[i]['name']; n=n[:-2].rstrip() if n[-1] in '10' and n[-2] in ' -' else n; o[n]=o.get(n,0)+np.linalg.norm(np.cross(X[b]-X[a],X[c]-X[a]))/2*t*7.85e-6
    return o
def grid_map(m,factors,plate,ax,cell=60,case='W4'):
    """mid-plate von Mises on a coarse grid of one plate: helps to place steel"""
    global CASES; CASES=CASES or lo.cases(); A=factors(CASES[case]); A=A[:,lo.hull(A)]; k=np.array([str(n)==plate for n in m.name_of]); ix,mid,face,_=m.scan(A,k&(m.dw>5)); P=m.xyz[ix][:,ax]/cell; u=np.unique(np.floor(P[:,0])); v=np.unique(np.floor(P[:,1]))[::-1]; print(plate,'cols',[int(x*cell) for x in u])
    for b in v: print(f'{int(b*cell):6d}',' '.join((lambda q:f'{q.max():4.0f}' if len(q) else '   .')(mid[(np.floor(P[:,0])==a)&(np.floor(P[:,1])==b)]) for a in u))
_SP=None
def spectrum_blocks(factors):
    """load-factor histories of package A's step spectrum (spectrum.py): one block per leg, slope, direction and foot height; plus the two cutting blocks"""
    global _SP
    import spectrum as sp; from loads import pose
    if _SP is None: _SP=sp.stance()
    out=[]
    for i,sl,az,w,h in _SP:
        for d in sp.ROUGH[sl]: out.append((i,sp.STEPS*w/3,factors(pose(h[:,1],d,h[:,2],h[:,3],h[:,4]))))
    N0=sp.LD['machine']['weight_kN']*1e3/8; M=sp.LD['M1_LC1']; Nm,Sm=M['foot_vertical_max']*1e3,M['foot_shear_share_max']*1e3; a=sp.AN; r=sp.LG['nominal_reach_m']; cut=[]
    for j,g in enumerate((1.,.5)): cut.append([factors(pose(np.full(len(a),r),d,N0+g*(Nm-N0),g*Sm*np.cos(a),g*Sm*np.sin(a)))-factors(pose(r,d,N0,0,0)) for d in (-.3,0,.3)])
    return out,cut,sp
def dam(cat,s,n,t,gam=1.35):
    dc=cat/gam*np.minimum(1,(25./t)**.2); dd=.737*dc; dl=.549*dd; s=np.maximum(s,1e-3); return np.where(s>dl,n/np.where(s>=dd,2e6*(dc/s)**3,5e6*(dd/s)**5),0.)
def fatigue(m,factors,cat=100.,top=400,load=1.,points=None):
    """damage in 5 000 h at the weld toes (structural hot-spot stress, safe-life factor 1.35). The stress is taken in seven directions within 60 deg of the normal to the weld. points: (stress matrix (point,step), t, cat) instead of toes"""
    B,cut,sp=spectrum_blocks(factors); res=None
    if points is None:
        A=np.concatenate([a for *_,a in B],1); A=A[:,lo.hull(A)]; v=np.zeros(m.hB.shape[1])
        for H in (m.hB,m.hT): v=np.maximum(v,abs(H.T@A).max(1))
        ix=np.argsort(-v)[:top]; n=m.nrm[ix]; d=m.H['dir'][ix]; tau=np.cross(n,d); from_=[]
        for ph in PH:
            V=__import__('fe').voigt(np.cos(ph)*d+np.sin(ph)*tau)
            for S in (m.HB,m.HT): from_.append(np.einsum('spc,pc->ps',S[:,ix],V))
        G=np.concatenate(from_); t=np.tile(m.H['t'][ix],len(from_)); cat=np.full(len(G),cat)
    else: G,t,cat=points; ix=None
    D={}; G=G*load; top_=np.zeros(len(G))
    for i,n,a in B:
        s=G@a; rg=np.maximum(s.max(1),0)-np.minimum(s.min(1),0); x=D.setdefault(i,np.zeros(len(G)))
        for k,wk in sp.K3: x+=dam(cat,rg*k,n*wk,t)
        top_=np.maximum(top_,rg)
    D=np.max(list(D.values()),0); nc=sp.CUT_H*360; best=[np.max([abs(G@c).max(1) for c in q],0) for q in cut]; Dc=dam(cat,best[0],.1*nc,t)+dam(cat,best[1],.9*nc,t)+dam(cat,.25*best[1],1e8,t); D=D+Dc
    if ix is None: return D,top_
    D=D.reshape(-1,len(ix)).max(0); top_=top_.reshape(-1,len(ix)).max(0); o=[]; seen=set(); names=[p['name'] for p in m.p]
    for j in np.argsort(-D):
        a=names[m.H['plate'][ix[j]]]; b=str(m.H['others'][ix[j]]); k=(a.replace(' -1',' 1'),b.replace(' -1',' 1'))
        if k in seen: continue
        seen.add(k); o.append(dict(plate=a,to=b,damage=round(float(D[j]),3),life_h=round(min(5000/max(D[j],1e-6),9.9e5)),range_top=round(float(top_[j])),at=[round(float(q)) for q in m.H['x'][ix[j]]]))
        if len(o)>=12: break
    return o
def showf(o):
    for q in o[:9]: print(f"  fatigue: {q['plate']:24s} at {q['to']:44s} damage {q['damage']:.2f}, life {q['life_h']} h, largest stance range {q['range_top']} MPa, {q['at']}")
