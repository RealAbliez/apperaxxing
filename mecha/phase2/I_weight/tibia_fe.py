"""Governing-part proof: the tibia, package G's shell model, loads and step spectrum (read only), with the welds moved instead of the limits.
A = package G's design and rules: plates welded at every corner; 180 MPa at mid-plate at least one thickness clear of welds, hot-spot class 100 at every weld toe.
B = two half shells machined from thick S690QL plate, joined by one full-penetration weld on the middle plane (|t| < 30 mm, ground flush, tested): 180 MPa stays the limit in that strip with class 100.
    Elsewhere the steel is unwelded: the plate FACE, notch included, stays under yield/1.21 = 537 MPa in W4D (package A's rule) and 400 in W4; class 125 for machined steel, stress x 1.2 within one thickness of an inside corner; life at least 7 500 h.
C = cast upper node instead of machined: same shape as B with 12 mm smallest wall and class 100 everywhere outside the strip.
Resizing: fully stressed, zone by zone. Run: python tibia_fe.py [mesh mm] [rounds]. About 1-2 min a round on the shared machine. Writes results_tibia.json"""
import os,sys; SC='/tmp/claude-0/s/358939643665/scratchpad/I'; os.environ.update(G_SCRATCH=SC+'/fe',G_THREADS='1',OMP_NUM_THREADS='1'); sys.dont_write_bytecode=True
import json,time,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; G=H.parent/'G_leg_structure'; sys.path.insert(0,str(G)); MESH=float(sys.argv[1]) if len(sys.argv)>1 else 50.; NR=int(sys.argv[2]) if len(sys.argv)>2 else 4; sys.argv=sys.argv[:1]
import design as d, fe_tibia as M, report_fe as rf, loads as lo, masses as ms; from fe import voigt,vm
fn=H/'results_tibia.json'; T=d.TI; KEYS=('cheek','cheeko','node','hornt','outer','ramp','ramp1','low','lowf','top','dia'); BASE={k:T[k] for k in KEYS}; SEAM=30.; rf.CASES=lo.cases()
zone={'cheek':'cheek','lower web':'low','horn':'hornt','outer flange':'outer','lower outer flange':'lowf','lower inner flange':'lowf','ramp x 0.05':'ramp1','ramp':'ramp','top plate':'top','diaphragm':'dia','lower diaphragm':'dia'}
def key(name,t):
    if name.startswith('cheek'): return min((('cheek',T['cheek']),('cheeko',T['cheeko']),('node',T['node'])),key=lambda q:abs(q[1]*1e3-t))[0]
    for k in sorted(zone,key=len,reverse=True):
        if name.startswith(k): return zone[k]
def evaluate(m,lim4,lim4d,cat,notch=1.2):
    A={c:M.factors(rf.CASES[c]) for c in ('W1','W4','W4D')}; A={c:a[:,lo.hull(a)] for c,a in A.items()}; ok=~M.eyes(m)&(m.name_of!='stud plate')&(m.xyz[:,0]<1e3*T['x_end']-20); K=np.array([key(str(n),t) or '-' for n,t in zip(m.name_of,m.th)]); seam=abs(m.xyz[:,2])<SEAM; flange=np.array([not str(n).startswith(('cheek','lower web','horn')) for n in m.name_of]); s=seam&flange; near=m.dw<m.th; o={}
    for c in ('W4','W4D'): ix,mid,face,_=m.scan(A[c],ok); o[c]=(ix,mid,face)
    ix=o['W4'][0]; f=np.where(near[ix],notch,1.); u={}; r4=np.where(s[ix],o['W4'][1]/180.,f*o['W4'][2]/lim4); rd=f*o['W4D'][2]/lim4d
    # fatigue at the 500 worst points outside eyes, normal stress in six directions on both faces
    q=ix[np.argsort(-np.maximum(r4,f*o['W4'][2]/lim4))[:500]]; Gm=[]; aa=np.array([m.fr[i][1] for i in m.pl[q]]); bb=np.array([m.fr[i][2] for i in m.pl[q]])
    for a in np.radians(range(0,180,30)):
        V=voigt(np.cos(a)*aa+np.sin(a)*bb)
        for S in (m.SB,m.ST2): Gm.append(np.einsum('spc,pc->ps',S[:,q],V))
    ff=np.where(near[q],notch,1.)[:,None]; D,_=rf.fatigue(m,M.factors,points=(np.concatenate([g*ff for g in Gm]),np.tile(m.th[q],len(Gm)),np.tile(np.where(s[q],100.,cat),len(Gm)))); D=D.reshape(-1,len(q)).max(0)
    for k in KEYS:
        w=K[ix]==k; v=K[q]==k
        if w.any(): u[k]=dict(strength=round(float(max(r4[w].max(),rd[w].max())),3),damage=round(float(D[v].max()) if v.any() else 0.,3),W4_mid=round(float(o['W4'][1][w].max())),W4_face=round(float(o['W4'][2][w].max())),W4D_face=round(float(o['W4D'][2][w].max())),seam_mid_W4=round(float(o['W4'][1][w&s[ix]].max())) if (w&s[ix]).any() else None)
    j=int(np.argmax(D)); w=int(np.argmax(np.maximum(r4,rd))); print('   worst fatigue',m.name_of[q[j]],m.xyz[q[j]].round(),'worst strength',m.name_of[ix[w]],m.xyz[ix[w]].round()); return u,float(D.max())
def kg(): return float(sum(ms.table(d.tibia_plates()).values())-ms.table(d.tibia_plates())['stud plate'])
def stiff(m): return max(float(np.linalg.norm(m.DU[i],axis=1).max()) for i in range(3))      # mm at the foot end for 100 kN
def bend_use():      # plate buckling as in package G, rule from knowledge: panels of the box; limit stress = face limit
    bt=2*(T['t_in']+T['cheek']/2); L={'outer':(bt/2,T['outer']),'ramp':(bt/2,T['ramp']),'cheeko':(.20,T['cheeko']),'low':(.40/2,T['low']),'lowf':(bt/2,T['lowf'])}; return {k:round(b/t,1) for k,(b,t) in L.items()}      # one machined rib in the middle of each wide panel in B
def run(tag,lim4,lim4d,cat,tmin,rounds):
    T.update(BASE); best=None; hist=[]
    for r in range(rounds):
        t0=time.time(); m=M.build(MESH,f'i{r}'); u,D=evaluate(m,lim4,lim4d,cat); w=kg(); ok=all(q['strength']<=1 for q in u.values()) and D<=1/1.5; hist.append((round(w),ok,round(D,2),round(max(q['strength'] for q in u.values()),2))); print(tag,r,{k:round(1e3*T[k],1) for k in KEYS},'kg',round(w),'max use',hist[-1][3],'damage',round(D,3),'ok' if ok else '',f'{time.time()-t0:.0f} s',flush=True)
        if ok and (best is None or w<best['kg']): best=dict(kg=round(w,1),t_mm={k:round(1e3*T[k],1) for k in KEYS},zones=u,damage=round(D,3),life_h=round(5000/max(D,1e-6)),nodes=len(m.N),foot_end_mm_per_100kN=round(stiff(m),2),slender=bend_use())
        for k in KEYS:
            if k in u: g=max(u[k]['strength'],(u[k]['damage']*1.5)**.25)/.97; T[k]=max(tmin.get(k,tmin['*']),T[k]*min(1.25,max(.72,g**.9)))
    T.update(BASE); return best,hist
if __name__=='__main__':
    J=json.load(open(fn)) if fn.exists() else {}; m=M.build(MESH,'base'); r=rf.evaluate(m,M.factors,'tibia',MESH,cases=('W1','W4','W4D'),skip=M.eyes,save=False); fa=rf.fatigue(m,M.factors); A=dict(kg=round(kg(),1),nodes=len(m.N),W4_mid=max(v['mid'] for v in r['zones']['W4'].values()),shortest_life_h=min(x['life_h'] for x in fa),foot_end_mm_per_100kN=round(stiff(m),2)); print('A',A,flush=True); J['A, package G']=A
    ONLY=os.environ.get('ONLY','')
    for tag,l4,ld,cat,tm in (('B, two machined halves',400.,537.,125.,{'*':.007,'outer':.008,'low':.009}),('C, cast shell',360.,480.,100.,{'*':.012})):
        if ONLY and not tag.startswith(ONLY): continue
        b,h=run(tag,l4,ld,cat,tm,NR); J[tag]=dict(best=b,history_kg_ok_damage_use=h); json.dump(J,open(fn,'w'),indent=1)
    json.dump(J,open(fn,'w'),indent=1)
