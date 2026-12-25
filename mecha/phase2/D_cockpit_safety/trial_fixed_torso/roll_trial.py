"""Trial only: roll frames for the fixed torso and the cab 0.65 m back, 0.50 m down, in package D's own model and unchanged test (../frame_study.py, ../roll3d.py, ../roll_frame_fe.py, read only): 288 rolls, cab never touched. Package I's frame V5 and its pad force curves are read from I_weight (read only).
Changed against today: cab and seat place, torso contact points (low box, tower and swing post instead of the slewing torso), mass list (torso and cab moved), rake arm in package C's new walking park (26/-74/8, foot z 3.20, boom 3.30), true arm resistance of package H.
Usage: python roll_trial.py mass | fe <frame> [case ...] | roll <frame> [arm=none,parked,"no rake" (neither arm)] [k=1] [total=80] | extra <frame> [total=80]. About 1 min a roll set, 20-90 s an FE case. Writes roll_trial.json"""
import os,sys,json,math,time,pathlib,numpy as np
os.environ.setdefault('OMP_NUM_THREADS','1'); SC=os.environ.get('MECHA_SCRATCH','/tmp'); sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; D=H.parent; os.environ.setdefault('NUMBA_CACHE_DIR',SC+'/numba'); sys.path[:0]=[str(D.parent/'I_weight'),str(D),str(D.parent/'C_mining_tool')]
import ft_roll as I; os.environ['MECHA_SCRATCH']=SC; F,S,R=I.F,I.S,I.R; F.SCR=pathlib.Path(SC)/'rf_trial'; rd=math.radians
BACK,LOW=.65,.50; fn=H/'roll_trial.json'; load=lambda: json.load(open(fn)) if fn.exists() else {}
def put(n,k,v,sub):
    J=load(); J.setdefault(n,{}).setdefault(k,{})[sub]=v; fn.write_text(json.dumps(J,indent=1,default=float))
base={k:v for k,v in I.VAR['V5'][1].items() if k!='_pad'}
FR={'V5':(I.VAR['V5'][0],I.VAR['V5'][1])}
FR['V6']=(dict(I.VAR['V5'][0]),dict(F.LEV[105],front=(160,8),fstrut=(180,10),_pad=(2.60,6.40)))          # V5's shape and pad places with the stronger mid and rear hoops of package D's set 105
def frame(n):
    cfg,sec=FR[n]; F.ZT=cfg['zt']; F.model=lambda s=None:I._dm(sec); m,cg,_=F.mass(sec,True); return cfg,sec,m*F.FIT,cg
def fe(n): return json.load(open(D.parent/'I_weight/results_ft_roll.json'))[n]['fe'] if n=='V5' else load()[n]['fe']
def pads(n,k=1.): cfg=FR[n][0]; S.J={f'{c} | 107 t':r for c,r in fe(n).items()}; S.LV=107; return I.pads(cfg,S.caps(k))
# ---- machine of the trial
I.cab(BACK,LOW); SIP=np.array([.80-BACK,1.15,3.57-LOW]); R.go.__defaults__=tuple(SIP if v is R.SIP else v for v in R.go.__defaults__)
A1,A2,SW=rd(26),rd(-74),rd(8); e_=np.array([math.cos(SW),math.sin(SW),0]); m_=np.array([-e_[1],e_[0],0]); z_=np.array([0,0,1.]); d_=lambda q:math.cos(q)*e_+math.sin(q)*z_; O_=np.array([2.10,-1.15,3.20]); E_=O_+3.3*d_(A1); W_=E_+3.0*d_(A2)
RAKE=[tuple(p) for p in [c+s_*h*m_+t_*h*np.cross(m_,d_(q)) for c,h,q in ((O_+2.1*d_(A1),.21,A1),(E_,.21,A1),(E_-.75*d_(A2),.13,A2),(E_+1.5*d_(A2),.19,A2)) for s_ in (-1,1) for t_ in (-1,1)]+[W_+s_*.87*m_+h*z_+g_*.07*e_ for s_ in (-1,0,1) for h in (.20,-.42) for g_ in (-1,1)]]
bm=json.load(open(D.parent/'C_mining_tool/brace_data.json'))['mass_kg']; x=[(bm['boom'],O_+.45*3.3*d_(A1)),(bm['stick'],E_+.42*3*d_(A2)),(bm['blade'],W_-.1*z_),(bm['swing_post'],O_),(bm['cylinders'],O_+.4*3.3*d_(A1)),(bm['pins_and_bushes']+bm['hoses_with_oil']+bm['guards']+bm['holding_valves'],O_+.7*3.3*d_(A1))]; RCG=sum(a*b for a,b in x)/sum(a for a,b in x)
for i in R.C['masses']:
    if i['name'].startswith('brace and rake'): i['kg']=2097+150; i['pos_walk']=[float(v) for v in RCG]          # 150 kg: bracket and longer boom, package C (E)
    if i['name'].startswith('cab with'): i['pos']=[i['pos'][0]-BACK,i['pos'][1],i['pos'][2]-LOW]; i.pop('pos_walk',None)
    if i['name'].startswith('torso frame'): i['pos']=[1.0,.1,2.55]                                             # package I's place of the new torso
_pts=R.points; TOR=[(-.69,.30,3.08),(-.69,-.30,3.08),(1.22,-.30,3.08),(1.22,.30,3.08),(1.45,0.,3.25)]
def points(*a,**k):
    o=_pts(*a,**k); P=o[0] if isinstance(o,tuple) else o; i=np.where(P[:,5]==R.ID['torso'])[0]; assert len(i)==len(TOR); P[i,:3]=TOR; return o
R.points=points
def armkw(v,stiff=False):
    U=dict(rakepts=RAKE,rakecap=2e5 if stiff else 45e3/6)
    if v=='no rake': return dict(armcap=0,rakecap=0)
    if v=='none': return dict(armcap=0,**U)
    q,A=R.armdata(v); return dict(q=q,arm=A,**U)
def mcj(n,total): _,_,m,cg=frame(n); return R.mass([(m,cg,(5.8,8.4,3.5))],ballast=0.,total=total)
hits=lambda G:[(x['al'],int(x['ph']),x['w'],int(x['md']),round(float(x['cabE']),1)) for x in G if x['cabF']>0]
if __name__=='__main__':
    t0=time.time(); a=sys.argv[1]; kw=dict(v.split('=') for v in sys.argv[2:] if '=' in v); nm=[v for v in sys.argv[2:] if '=' not in v]; tot=1e3*float(kw.get('total',80)); T=f'{tot/1e3:.0f} t'
    if a=='mass':
        for n in nm or FR: c,s,m,cg=frame(n); print(n,round(m),'kg with fittings, centre',np.round(cg,2),'pads front x, z',c['xp'],c['zp'],'others z',c['zt'],'; machine centre at 80 t',np.round(mcj(n,80e3)[1],3),'rake centre',np.round(RCG,2))
    if a=='fe':
        n=nm[0]; c,sec,m,cg=frame(n); put(n,'mass',dict(kg=round(m),centre=np.round(cg,2).tolist(),sections={k:list(v) for k,v in sec.items()},pads=dict(front=[c['xp'],c['zp']],others_z=c['zt'])),'frame'); print(n,round(m),'kg')
        for q in nm[1:] or F.CASES:
            t=time.time(); r=F.run(q,sec); e=r['curve_mm_kN_kJ_strain'][-1]
            if e[0]<890: r=F.run(q,sec,dyn=.5); e=r['curve_mm_kN_kJ_strain'][-1]                            # past a snap, as in frame_study.py
            put(n,'fe',r,q); print(f"  {q}: peak {r['peak_kN']:.0f} kN, end {e}, {time.time()-t:.0f} s",flush=True)
    if a=='roll':
        n=nm[0]; k=float(kw.get('k',1)); P=pads(n,k); print(n,'pad forces x, y, z, kN',{q:[round(v/1e3) for v in P[i][4]] for i,q in enumerate(('rear','mid','front'))})
        for v in kw.get('arm','none,parked').split(','):
            G=[x for al in (0,10) for x in S.grid(P,mcj(n,tot),al,(.05,.15,.3),**armkw(v))]; s=dict(S.summ(G),hits=hits(G)); put(n,'roll',s,f'{v} | {T} | k {k:g}'); print(n,v,T,'k',k,s,f'{time.time()-t0:.0f} s',flush=True)
    if a=='extra':
        n=nm[0]; P=pads(n)
        for st in (False,True): G=[x for al in (0,10) for x in S.grid(P,mcj(n,tot),al,(.05,.15,.3,.6),range(-30,31,5),**armkw('none',st))]; s=dict(S.summ(G),hits=hits(G),blade_hits=sum(x['rake'][0]>0 for x in G),blade_force_max_kN=round(max(x['rake'][0] for x in G))); put(n,'roll',s,f'forward fall, blade {"hard" if st else "soft"} | {T}'); print(n,'forward fall, hard' if st else 'forward fall, soft',s,flush=True)
        G=S.grid(P,mcj(n,tot),10,(.15,.3),[p+q for p in range(0,360,15) for q in (5,10)],**armkw('none')); s=dict(S.summ(G),hits=hits(G)); put(n,'roll',s,f'between the 15 deg steps | {T}'); print(n,'between',s,f'{time.time()-t0:.0f} s',flush=True)
