"""Fixed torso, option B: roll frame for a cab that stands further back and lower. Package D's beam model (roll_frame_fe.py), roll simulation (roll3d.py) and 288-run grid (frame_study.py), read only and unchanged in method; only the cab position, the pads and the tube layout change.
Usage: python ft_roll.py need | fe <name> [case ...] | roll <name> [arm=none|parked] [k=1] [total=80]. Writes results_ft_roll.json"""
import os; os.environ['OMP_NUM_THREADS']='1'; SC='/tmp/claude-0/s/358939643665/scratchpad/I'; os.environ['MECHA_SCRATCH']=SC
import sys,json,time,math,pathlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'D_cockpit_safety')); import roll_frame_fe as F, frame_study as S; R=S.R
fn=H/'results_ft_roll.json'; load=lambda: json.load(open(fn)) if fn.exists() else {}
def put(n,k,v,sub=None):
    J=load(); d=J.setdefault(n,{}); (d.setdefault(k,{}).__setitem__(sub,v) if sub else d.__setitem__(k,v)); fn.write_text(json.dumps(J,indent=1,default=float))
def cab(back,low): R.CAB=dict(x=(0.-back,1.75-back),y=(.45,1.85),z=(3.05-low,4.80-low))
F.FY,F.FU,F.EU=F.STEEL["S960"]; b=dict(F.LEV[107]); b.pop("_pad")
def _model(cfg):
    """nodes and members. As D's frame, but the front pad stands on its own strut from the hip frame deck between legs 1 and 2 (root x cfg xf), tied back to the mid hoop; no stay"""
    xm,xr,zt,xp,zp,xf=(cfg[k] for k in ('xm','xr','zt','xp','zp','xf')); N={}; M=[]; YB,YT,ZB,ZG=F.YB,F.YT,F.ZB,F.ZG; yq,zq=2.70,ZB+(zt-ZB)*.496
    for s,k in ((1,'L'),(-1,'R')):
        for h,x in (('M',xm),('B',xr)): N.update({f'b{h}{k}':(x,s*YB,ZB),f'g{h}{k}':(x,s*YB,ZG),f'p{h}{k}':(x,s*YB,zt),f'q{h}{k}':(x,s*yq,zq),f't{h}{k}':(x,s*YT,zt)})
        N[f'f{k}']=(xp,s*YT,zp); u=.5; N[f'bF{k}']=(xf,s*YB,ZB); N[f'qF{k}']=(xf+(xp-xf)*u,s*(YB+(YT-YB)*u),ZB+(zp-ZB)*u)
        for h in 'MB': M+=[(f'b{h}{k}',f'g{h}{k}','foot'+(h if h=='M' else '')),(f'g{h}{k}',f'p{h}{k}','post'+(h if h=='M' else '')),(f'b{h}{k}',f'q{h}{k}','strut'+(h if h=='M' else '')),(f'q{h}{k}',f't{h}{k}','strut'+(h if h=='M' else '')),(f'p{h}{k}',f't{h}{k}','tie'+(h if h=='M' else '')),(f'p{h}{k}',f'q{h}{k}','brace'+('M' if h=='M' else 'R'))]
        M+=[(f'tB{k}',f'tM{k}','rail'),(f'tM{k}',f'f{k}','frail'),(f'pM{k}',f'f{k}','front'),(f'bF{k}',f'qF{k}','fstrut'),(f'qF{k}',f'f{k}','fstrut'),(f'qF{k}',f'qM{k}','stay'),(f'pB{k}',f'tM{k}','plan'),(f'pB{k}',f'pM{k}','plan'),(f'gB{k}',f'pM{k}','brace')]
    for h in 'MB': N[f'c{h}']=((xm if h=='M' else xr),0,(ZG+zt)/2); M+=[(f'p{h}L',f'p{h}R','tie'+(h if h=='M' else ''))]+[(f'{a}{h}{k}',f'c{h}','cross'+(h if h=='M' else '')) for a in 'gp' for k in 'LR']
    return N,M
T0=dict(foot=(160,10),footM=(200,16),post=(130,6.3),postM=(200,10),strut=(120,6.3),strutM=(150,7.1),tie=(110,5),tieM=(130,6.3),cross=(130,5),crossM=(150,7.1),brace=(160,8.8),braceM=(110,5),braceR=(90,5),rail=(110,5),front=(150,8),frail=(120,5),fstrut=(180,8.8),stay=(100,5),plan=(130,6.3))
g=lambda **k:dict(xm=-1.16,xr=-4.5375,zt=5.90,xp=2.50,zp=6.40,xf=2.30,back=.6,low=0.)|k; sc=lambda T,a,bb: {k:(round(v[0]*a/5)*5,round(v[1]*bb,1)) for k,v in T.items()}
VAR={'V1':(g(low=.5,zt=5.5,zp=6.2),dict(foot=(140,10),footM=(170,14.2),post=(120,6),postM=(170,8.8),strut=(110,5),strutM=(130,6.3),tie=(100,5),tieM=(120,6),cross=(100,5),crossM=(130,6),brace=(130,7.1),braceM=(110,5),braceR=(90,5),rail=(100,5),front=(140,7.1),frail=(120,5),fstrut=(170,8),stay=(100,5),plan=(110,6)))}
VAR['V2']=(g(low=.5,zt=5.6,zp=6.4),dict(VAR['V1'][1],fstrut=(180,10),front=(160,8),frail=(140,7.1),stay=(120,6),plan=(120,6.3),brace=(140,7.1)))
VAR['V3']=(g(low=.5,zt=5.6,zp=6.4),dict(VAR['V1'][1],fstrut=(200,10),front=(160,10),frail=(160,8),stay=(130,6.3),plan=(130,6.3),brace=(150,8),strut=(100,5),post=(110,5)))
_dm=F.model      # package D's own shape, with its pads moved: V4
VAR['V4']=(g(low=.5,zt=5.6,zp=6.3,xp=2.6,shape='D'),{k:v for k,v in F.LEV[106].items() if k!='_pad'}|dict(_pad=(2.60,6.30),fstrut=(180,8.8),front=(150,8)))
VAR['V5']=(dict(VAR['V4'][0],zp=6.4,back=.65),dict(VAR['V4'][1],_pad=(2.60,6.40),front=(160,8),fstrut=(180,10)))
def setv(n):
    cfg,sec=VAR[n]
    if cfg.get('shape')=='D': F.ZT=cfg['zt']; F.model=lambda s=None:_dm(sec)
    else: F.model=lambda s=None:_model(cfg)
    return cfg,sec
def fe(n,cases):
    cfg,sec=setv(n); m,cg,mp=F.mass(sec,True); put(n,'mass_kg',round(m*F.FIT)); put(n,'centre',np.round(cg,2).tolist()); put(n,'sections',{k:list(v) for k,v in sec.items() if k!='_pad'}); put(n,'layout',cfg); print(n,'with fittings',round(m*F.FIT),'kg, centre',np.round(cg,2),{k:round(v) for k,v in mp.items()},flush=True)
    for c in cases or F.CASES:
        t=time.time(); r=F.run(c,sec); e=r['curve_mm_kN_kJ_strain'][-1]
        if e[0]<890: put(n,'fe',r,c+' | static'); q=F.run(c,sec,dyn=.5); print(f"   {c}: static push stopped at {e[0]:.0f} mm (peak {r['peak_kN']:.0f} kN); timed push instead",flush=True); r=q; e=r['curve_mm_kN_kJ_strain'][-1]      # as package D does past a snap
        pass; put(n,'fe',r,c); print(f"  {c}: peak {r['peak_kN']:.0f} kN, end {e}, {time.time()-t:.0f} s",flush=True)
def caps(n):
    J=load()[n]['fe']; S.J={f'{c} | 107 t':r for c,r in J.items()}; S.LV=107; return S.caps
def pads(cfg,c): return [(x,s*F.YT,z,c[n][1],c[n]) for s in (1,-1) for n,x,z in (('rear',cfg['xr'],cfg['zt']),('mid',cfg['xm'],cfg['zt']),('front',cfg['xp'],cfg['zp']))]
def grid(cfg,c,mf,cgf,arm='none',total=80,als=(0,10),ws=(.05,.15,.3)):
    cab(cfg['back'],cfg['low']); m=R.mass([(mf,cgf,(5.8,8.4,3.5))],ballast=0.,total=total*1e3); G=[]
    for al in als: G+=S.grid(pads(cfg,c),m,al,ws,**S.armkw(arm))
    return G
if __name__=='__main__':
    t0=time.time(); a=sys.argv[1]; kw=dict(x.split('=') for x in sys.argv[2:] if '=' in x); nm=[x for x in sys.argv[2:] if '=' not in x]
    if a=='need':                                             # which pad forces and positions the test asks for, with D's chosen frame's own force curves scaled by k
        S.setlev(107); base=S.caps()
        for lab,cfg,k in (("D's frame, cab as now",g(back=0.,xp=3.10),1.),('cab 0.6 back, same pads',g(xp=3.10),1.),('cab 0.6 back, front pad x 2.5',g(),1.),('same, force x 0.8',g(),.8),('cab 0.6 back, front pad x 2.5 and all 0.3 lower',g(zt=5.6,zp=6.1),1.),('cab 0.6 back 0.5 lower, all pads 0.5 lower',g(low=.5,zt=5.4,zp=5.9),1.),('same, force x 0.8',g(low=.5,zt=5.4,zp=5.9),.8),('cab 0.6 back 0.5 lower, all pads 0.8 lower',g(low=.5,zt=5.1,zp=5.6),1.)):
            c={q:tuple(k*x for x in v) for q,v in base.items()}; G=grid(cfg,c,5327,(-1.65,0,4.82),als=(10,)); s=S.summ(G); put('need',lab+f', k {k}',s); print(f"{lab}: k {k}: touched {s['cab_touched']} of {s['runs']}, {s['cab_work_max_kJ']} kJ, crush {s['crush_max_m']} m; {time.time()-t0:.0f} s",flush=True)
    if a=='fe': fe(nm[0],nm[1:])
    if a=='roll':
        n=nm[0]; cfg,sec=setv(n); c=caps(n)(float(kw.get('k',1))); d=load()[n]; print(n,'pad forces',{q:[round(x/1e3) for x in v] for q,v in c.items()}); T=kw.get('total','80'); arm=kw.get('arm','none')
        G=grid(cfg,c,d['mass_kg'],d['centre'],arm,float(T)); s=S.summ(G); s['hits']=[(x['al'],int(x['ph']),x['w'],x['md'],round(float(x['cabE']),1)) for x in G if x['cabF']>0]; tag=f"{arm} | {T} t | k {kw.get('k','1')}"; put(n,'roll',s,tag); print(tag,{k:v for k,v in s.items()},f'{time.time()-t0:.0f} s')
