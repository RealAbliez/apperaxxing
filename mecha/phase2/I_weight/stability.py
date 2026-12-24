"""What the mass package does to the machine: centre of mass, lost-leg margin and worst foot on 25 deg, sliding and tipping at the lightest state, energy to start a roll. Uses package D's stability_d.py and roll3d.py and the lead's phase-1 mining check, read only.
Run after ledger.py: python stability.py [text in the state name]. About 2-4 min a state on the shared machine. Writes results_stability.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MECHA_SCRATCH']='/tmp/claude-0/s/358939643665/scratchpad/I'; sys.dont_write_bytecode=True
import json,math,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; P=H.parent; sys.path[:0]=[str(P/'common'),str(P/'D_cockpit_safety')]
import stability_d as SD, roll3d as R; from machine import f,M
S=json.load(open(H/'results_ledger.json'))['states']; fn=H/'results_stability.json'; O=json.load(open(fn)) if len(sys.argv)>1 and fn.exists() else {}      # argument: only states whose name contains it
def items(st,walk=True,light=False):
    c=M(); T=S[st]; m={i['name']:i for i in c['masses']}; L=[]
    def put(names,kg):
        s=sum(m[n]['kg'] for n in names)
        for n in names: i=dict(m[n]); i['kg']=kg*i['kg']/s; L.append(i)
    legs=[n for n in m if n.startswith('leg ')]; power=[n for n in m if n.startswith(('engine','cooling','pumps','fuel','hydraulic oil','central valves'))]; armn=[n for n in m if n.startswith(('stick with','boom with','tool adapter'))]
    put(legs,T['legs']); put(power,T['power']); put(armn,T['arm']); put(['cutting tool'],T['cutter']+T.get('fold rake',0)); put(['hip frame'],T['frame']); put(['torso frame and arm mounts'],T['torso']); put([n for n in m if n.startswith('slew ring')],T['slew']); put([n for n in m if n.startswith('cab with')],T['cab']); put([n for n in m if n.startswith('access')],T['access']); put([n for n in m if n.startswith('electrics')],T['electrics']); put([n for n in m if n.startswith('fasteners')],T['fasteners'])
    if T['rake arm']: put([n for n in m if n.startswith('brace')],T['rake arm'])
    L.append(dict(name='roll frame',kg=T['roll frame'],pos=[-2.35,0.,4.84]))
    if T.get('ballast'): b=dict(m['ballast, ten removable blocks']); b['kg']=T['ballast']; L.append(b)
    if light:
        for i in L:
            if i['name'].startswith('access'): i['kg']-=T['water']
            if i['name'].startswith('fuel'): i['kg']-=.7*T['fuel_l']*.84
    return L
for st in S:
    if len(sys.argv)>1 and sys.argv[1] not in st: continue
    L=items(st); kg=np.array([i['kg'] for i in L]); pos=np.array([i.get('pos_walk',i['pos']) for i in L],float); m=kg.sum(); cg=kg@pos/m; o=dict(ready_t=round(m/1e3,2),cog_walk=np.round(cg,2).tolist())
    for nm,dz in (('',0.),(', body 0.3 m lower',-.30)):
        if dz and st!=list(S)[-1]: continue
        SD.cg=cg+[0,0,dz]; SD.W=m*9.81e-3; a=SD.case(25,21,load=True); b=SD.case(10,5,load=True); o['lost leg'+nm]={'25 deg margin m':round(a[0],2),'25 deg worst foot kN, best share':round(a[1]),'least-norm share':round(a[2]),'10 deg margin m':round(b[0],2),'10 deg worst foot kN':round(b[1])}
    # lightest cutting state: empty water, 30 % fuel, no growth
    c=M(); c.pop('max_mass_kg',None); f.C['mass_growth_allowance']=0.; c['masses']=items(st,light=True); q=f.mining(c); o['lightest cutting t']=round(q['mass_t'],1); o['sliding, tipping factor']={f"{k}, {l}":(q[k][l]['sliding_fos'],q[k][l]['tipping_fos']) for k in ('LC1_working','LC1w_worn_picks','LC2_stall') for l in ('any',)}
    # energy to lift the machine to its balance point, legs standing, worst direction
    e={}
    for al in (0,10):
        v=[]
        for ph in range(0,360,15):
            p=R.points(); d=(math.cos(math.radians(ph)),math.sin(math.radians(ph))); th=R.balance(p,cg,d,math.radians(al)); h=[]
            for t in (0,th):
                cc,s=math.cos(t),math.sin(t); r=p[:,:3]-cg; rx=r[:,0]*d[0]+r[:,1]*d[1]; z=-rx*s+r[:,2]*cc; i=int(np.argmin(z)) if t else int(np.argmax(rx-1e3*(z>z.min()+1e-6))); h.append(-z[i]*math.cos(math.radians(al))+(rx[i]*cc+r[i,2]*s)*math.sin(math.radians(al)))
            v.append(m*9.81*(h[1]-h[0])/1e3)
        e[f'{al} deg']=round(min(v))
    o['energy to start a roll kJ']=e; O[st]=o; print(st,json.dumps(o),flush=True)
    json.dump(O,open(H/'results_stability.json','w'),indent=1)
