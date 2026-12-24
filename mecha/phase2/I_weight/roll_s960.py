"""Roll frame in S960 instead of S690: package D's own beam model and roll simulation (read only), with other steel and wall sizes. Machine 80 t, 0 and 10 deg, all directions, 288 runs a frame.
S960 is cut to 90 % at the joints for the soft zone beside welds (assumption), true stress 954 MPa at 6 % strain. Run: python roll_s960.py fe|roll <name>. Writes results_roll.json"""
import os; os.environ['OMP_NUM_THREADS']='1'; SC='/tmp/claude-0/s/358939643665/scratchpad/I'; os.environ['MECHA_SCRATCH']=SC
import sys,json,time,pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'D_cockpit_safety')); import roll_frame_fe as F
STEEL={'S690':(690.,830.,.08),'S960':(960*.9,1060*.9,.06)}
def scaled(base,kb,kt): return {k:(round(b*kb),round(t*kt,1)) for k,(b,t) in F.LEV[base].items()}
VAR={'S690 5.3 t (D)':('S690',F.LEV[5]),'S960 4.2 t':('S960',F.LEV[4]),'S960 3.6 t':('S960',scaled(4,.93,.93))}
fn=H/'results_roll.json'
def load(): return json.load(open(fn)) if fn.exists() else {}
def put(n,k,v): J=load(); J.setdefault(n,{})[k]=v; fn.write_text(json.dumps(J,indent=1,default=float))
def fe(n):
    st,sec=VAR[n]; F.FY,F.FU,F.EU=STEEL[st]; m,cg,_=F.mass(sec,True); put(n,'mass_kg',round(m*F.FIT)); put(n,'sections',{k:list(v) for k,v in sec.items()}); print(n,round(m*F.FIT),flush=True)
    for c in F.CASES:
        if c in load().get(n,{}).get('fe',{}): continue
        t0=time.time()
        try: r=F.run(c,sec,900.,3)
        except SystemExit as e: print(c,'failed',str(e)[:200]); continue
        q=load().get(n,{}).get('fe',{}); q[c]=dict(peak_kN=r['peak_kN'],curve_mm_kN_kJ_strain=r['curve_mm_kN_kJ_strain']); put(n,'fe',q); print(f"{c}: peak {r['peak_kN']:.0f} kN, end {r['curve_mm_kN_kJ_strain'][-1]}, {time.time()-t0:.0f} s",flush=True)
def roll(n):
    import frame_study as S; st,sec=VAR[n]; F.LEV[9]=sec; S.J={f'{c} | 9 t':r for c,r in load()[n]['fe'].items()}; S.setlev(9); print(n,'pad forces kN',{k:[round(x/1e3) for x in v] for k,v in S.caps().items()}); o={}
    for nm,k in (('nominal',1.),('pads 30 % weaker',.7)):
        g=[x for al in (0,10) for x in S.grid(S.pads(k),S.mcj(),al,(.05,.15,.3))]; sd=[r for r in g if S.sid(r)]; o[nm]=dict(runs=len(g),cab_touched=sum(r['cabF']>0 for r in g),largest_kJ=round(max(r['cabE'] for r in g),1),side_rolls=len(sd),stop_on_side=sum(r['rest']<=130 and r['turn']<=180 for r in sd),largest_crush_m=round(max(max(r['crush']) for r in g)/1e3,2),frame_force_MN=round(max(r['frF'] for r in g)/1e3,2)); print(nm,o[nm],flush=True); put(n,'roll',o)
if __name__=='__main__':
    for n in sys.argv[2:] or list(VAR): {'fe':fe,'roll':roll}[sys.argv[1]](n)
