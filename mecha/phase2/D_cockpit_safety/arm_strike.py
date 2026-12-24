"""Can the machine hit itself with its own arm? Scans every arm position the cylinder strokes allow (package C geometry, arm.py, read only) at every slew angle, and takes the gap to cab, front legs and hip frame.
Negative gap = contact. Front legs in the nominal stance and with the foot 0.4 m further back. Writes arm_strike.json. About 10 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,pathlib,io,contextlib,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'C_mining_tool'))
with contextlib.redirect_stdout(io.StringIO()): import arm as A
R_=dict(lift=(1.626,2.682),stick=(2.216,3.334),tilt=(1.200,1.718)); Q=[]     # pin centres, package C report
for a in np.arange(-60,111,3.):
    l=A.ln(A.lift(math.radians(a)))
    if not R_['lift'][0]<=l<=R_['lift'][1]: continue
    for b in np.arange(-150,120,4.):
        l=A.ln(A.stick(math.radians(a),math.radians(b)))
        if l is None or not R_['stick'][0]<=l<=R_['stick'][1]: continue
        for t in np.arange(A.REL[0],A.REL[1]+1,6.): Q.append((math.radians(a),math.radians(b),math.radians(b+t)))
g0=[A.clearance(q,0.) for q in Q]; n=len(Q); O={'arm positions inside the strokes':n,'boom angle range deg':[round(math.degrees(min(q[0] for q in Q))),round(math.degrees(max(q[0] for q in Q)))]}
up=[i for i,g in enumerate(g0) if g['ground']>0]; cab=[i for i in up if g0[i]['cab']<=0]; O['share of positions above ground that touch the cab']=round(len(cab)/len(up),3); O['smallest cab gap m']=round(min(g0[i]['cab'] for i in up),2)
if cab: O['touching cab: boom angle range deg']=[round(math.degrees(min(Q[i][0] for i in cab))),round(math.degrees(max(Q[i][0] for i in cab)))]
s=up[::max(1,len(up)//700)]
for nm,dx in (('front feet nominal',0.),('front feet 0.4 m back',.4)):
    L=A.legs(0.,dx); hit={}
    for psi in (0,10,20,30,40):
        c=[A.clearance(Q[i],math.radians(psi),L) for i in s]; hit[psi]=[round(float(np.mean([x['legs']<=0 for x in c])),3),round(float(np.mean([x['frame']<=0 for x in c])),3)]
    O[f'{nm}: share of positions touching a front leg / the hip frame at slew 0-40 deg']=hit
v=400/6e4/(2*math.pi/4*(.2**2)); arm_=.61; O['drum speed at 400 l/min fast raise, m/s']=round(v/arm_*4.6,2); O['time over the 0.15 m cab gap, s']=round(.15/(v/arm_*4.6),2)
json.dump(O,open(H/'arm_strike.json','w'),indent=1); [print(k,':',v) for k,v in O.items()]
