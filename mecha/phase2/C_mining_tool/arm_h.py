"""Package C (CR-B30): puts package H's arm, package B's bored cylinders, line caps and 10 l/min shared cap into my own scripts, so that they run unchanged. Read from H_arm_structure (design.py, limits.json, masses.json) and B_actuators_power/weight.json.
Results go to *_H_data.json; my filed results for the old arm stay. Run: python arm_h.py jams.py | jam_peaks | trip_noise.py | swing_output.py | reliefs_check.py | rate_range.py"""
import os,sys,json,math,builtins,importlib.util,pathlib,runpy,numpy as np
import arm as A
rd,dg=math.radians,math.degrees; HP=A.HERE.parent/'H_arm_structure'; sp=importlib.util.spec_from_file_location('h_design',HP/'design.py'); H=importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
LM=json.load(open(HP/'limits.json')); MS=json.load(open(HP/'masses.json')); BW=json.load(open(A.HERE.parent/'B_actuators_power/weight.json')); EO=H.EO
assert np.allclose(H.S,A.S) and (H.L1,H.L2)==(A.L1,A.L2) and abs(H.LT-A.LT)<1e-9
_o=builtins.open
def open_(f,mode='r',*a,**k):
    p=pathlib.Path(str(f))
    if p.parent==A.HERE and p.name.endswith('_data.json') and '_H' not in p.name:
        q=p.with_name(p.name.replace('_data.json','_H_data.json' if A.QCAP==10 or 'rate_range' not in p.name else '_H12_data.json')); f=q if 'w' in mode or q.exists() else f
    return _o(f,mode,*a,**k)
c=H.CYL; lug=lambda k,i:tuple(float(x) for x in H.LUG[k][i])
A.LIFT.update(n=2,bore=c['lift']['bore'],rod=c['lift']['rod'],base=lug('lift',0),lug=lug('lift',1)); A.STICK.update(n=1,bore=c['stick']['bore'],rod=c['stick']['rod'],base=lug('stick',0),lug=lug('stick',1))
t=lug('tilt',1); A.TILT.update(n=1,bore=c['tilt']['bore'],rod=c['tilt']['rod'],base=lug('tilt',0),hlen=math.hypot(*t),hoff=dg(math.atan2(t[1],t[0])))
u,nrm=A.u,A.nrm; ARM_KG=BW['arm_kg']
def pts(q): t1,t2,b=q; E=A.S+A.L1*u(t1); W=E+A.L2*u(t2); return dict(S=A.S,E=E,W=W,D=W+A.LT*u(b)+EO*nrm(b),CT=W+A.CG_T*u(b)+EO*nrm(b))
def ik(r,z,b=None): return H.ik(r,z,rd(A.beta(z) if b is None else b))
OLD=json.load(open(A.HERE/'arm_data.json')); parts=dict(boom=MS['boom']['kg'],stick=MS['stick']['kg'],liftcyl=2*ARM_KG['lift'],stickcyl=ARM_KG['stick'],tiltcyl=ARM_KG['tilt'],hoses=MS['hoses']['kg'],guards=MS['guards']['kg'],cutter=MS['cutter']['kg'],hitch=MS['hitch']['kg'])
DATA={**OLD,'mass_kg':{**OLD['mass_kg'],'parts':parts},'cylinders':{k:dict(OLD['cylinders'][k],n=c[k]['n'],bore=c[k]['bore'],rod=c[k]['rod'],stroke=LM[k]['stroke'],pin_min=LM[k]['pin_min'],pin_max=LM[k]['pin_max']) for k in ('lift','stick','tilt')}}
A.pts,A.ik=pts,ik; A.W0.update(boom=parts['boom'],stick=parts['stick']+parts['guards'],hitch=parts['hitch'],liftcyl=parts['liftcyl'],stickcyl=parts['stickcyl'],tiltcyl=parts['tiltcyl'],hoses=parts['hoses'],cutter=parts['cutter'])
A.REL=tuple(LM['joint_deg']['tool_to_stick']); A.RELIEF_BAR=(130,58,130,122,99,75); A.QCAP=float(os.environ.get('QCAP',10)); A.TRIPS=(89.,96.)
def inside(q):
    a=A.arms(q); return a is not None and all(LM[k]['pin_min']-.001<=a[k][0]<=LM[k]['pin_max']+.001 for k in a)
_pose=A.pose
def pose(r,z,psi=0.,need=.10,L=None):
    b0=A.beta(z); best=None
    for b in sorted(np.arange(-95,61,2.5),key=lambda b:abs(b-b0)):
        q=ik(r,z,b)
        if q is None or not A.REL[0]<=dg(q[2]-q[1])<=A.REL[1] or not inside(q): continue
        g=A.clearance(q,psi,L); m=min(g['frame'],g['legs'],g['cab'])
        if m>=need: return q,g
        if best is None or m>best[2]: best=(q,g,m)
    return (best[0],best[1]) if best else None
A.pose=pose
for q in H.POSES.values():      # same lengths and levers as package H's own model
    a=A.arms(q); g=H.geo(q)
    for k,J in H.ORDER: assert abs(a[k][0]-H.length(g,k))<1e-6 and abs(abs(a[k][1])-abs(H.lever(g,k,J)[0]))<1e-4
_o(A.HERE/'arm_H_data.json','w').write(json.dumps(DATA,indent=1)); builtins.open=open_
import feed_caps as F
CB,CR=[np.array(BW['caps'][k]) for k in ('chosen_bore','chosen_rod')]; TB,TR=np.array([.02*16,.02*25,.02*16]),np.full(3,.2); F.TB=TB; F.caps=lambda V,km:(CB,CR,TR)
def jam_peaks():
    """limiter peaks with H's arm: normal trips, then one, two and three jammed spools with the shared cap and with it stuck open; holding valve relief 380 bar once the feed has stopped"""
    import limiter as L; J=json.load(open(A.HERE/'jams_data.json')); O={}; j10,jl=J['shared']['10']['jam'],J['jam_mm_s']['line caps']; bad=dict(delay=.072); T1,T2=[x*1e3 for x in A.TRIPS]
    C=[(g,u_,False) for g in (None,0.)+L.GAPS for u_ in (100.,200.,300.)]+[(0.,u_,True) for u_ in (100.,200.,300.)]
    def go(n,v,**k):
        for lab,l in (('port reliefs still act after the stop',None),('holding valves shut, 380 bar',380.)):
            if l and k.get('stop') is False: continue
            r=L.runs(v,C,fixed=True,lock=l,**k); x=float(L.R(r[2]).max()); O.setdefault(n,{})[lab]=dict(hitch=round(x,1),arm=round(float(L.R(r[1]).max())),at=L.cases[int(r[2].max(0).argmax())])
        print(n,{a:(b['hitch'],b['arm'],b['at']) for a,b in O[n].items()},flush=True)
    for n,v,T in (('soft 13 mm/s, 89 kN',.013,T1),('hard 10 mm/s, 96 kN',.010,T2)): go(n+', exact pins',v,trip=T); go(n+', pins 7 kN low',v,trip=T+7e3); go(n+', pins low, stop 72 ms',v,trip=T+7e3,**bad)
    for i,m in enumerate(('one','two','three')):
        for lab,v in (('shared cap 10',j10[i]),('shared cap stuck open',jl[i])):
            h=f'{m} jammed, {lab}, {v} mm/s, '; v/=1e3; go(h+'force trip only',v,trip=T2); go(h+'force trip only, pins low, 72 ms',v,trip=T2+7e3,**bad); go(h+'speed trip, 110 ms',v,trip=0.,mean=0.,delay=.110); go(h+'no trip, port reliefs only',v,stop=False)
    v=J['shared']['12']['jam'][2]; h=f'two or three jammed, shared cap 12, {v} mm/s, '; v/=1e3; go(h+'force trip only',v,trip=T2); go(h+'force trip only, pins low, 72 ms',v,trip=T2+7e3,**bad)
    json.dump(O,open(A.HERE/'jam_peaks_data.json','w'),indent=1)
if __name__=='__main__' and len(sys.argv)>1:
    n=sys.argv[1]; sys.argv=sys.argv[1:]
    if n=='jam_peaks': jam_peaks()
    else: runpy.run_path(str(A.HERE/n),run_name='__main__')
