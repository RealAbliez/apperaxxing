"""FOR INFORMATION ONLY, NOT ADOPTED: masses if W4 (rare, static) were judged at the static limit of EN 13001-3-1 instead of 180 MPa, with W1 at 180 MPa, fatigue 5 000 h and W4D at yield/1.21 unchanged.
Static limit used: yield 650 / material factor 1.1 / load factor 1.1 = 537 MPa on the unfactored load; W4D (1.3 x W4 at the same 537) is then always harder than W4, so W4 stops governing.
Every plate thickness is scaled by the factors below and the part is run again. Run: python info_w4.py coxa|tibia|femur|bay <mesh>"""
import sys,json; import design as d, masses as ms
SC=dict(tibia={'*':.86,'hornt':1.,'node':.97,'ramp1':1.,'top':1.,'end':1.,'dia':1.,'low':.80,'lowf':.80},femur={'*':.88,'web':.95,'webn':.95,'web2':.92,'diat':1.},coxa={'*':.98,'deck':1.,'ffc':1.,'side':1.,'bots':1.,'win':1.,'cheekb':.95,'bot':.95},bay={'*':.90,'rib':1.,'bdu':.95,'bi':1.,'cont':1.,'blk':1.,'blk2':1.,'mid':1.})
KEYS=dict(tibia=(d.TI,('cheek','cheeko','outer','ramp','ramp1','low','lowf','top','dia','end','node','hornt')),femur=(d.FE,('web','web2','webn','top','top2','bot','bot2','diat')),coxa=(d.CO,('cheek','cheekb','cheekr','cheekt','web','lugt','deck','deckfr','bot','botfr','bots','post','closet','side','rf','rfm','ff','ffc','yarm','win')),bay=(d.BY,('edget','edgew','mid','web','bd','bdu','bi','rib','cont','ins','insu','insw','inswu','blk','blk2','blkt','tray')))
def scale(p):
    D,K=KEYS[p]; s=SC[p]
    for k in K: D[k]=D[k]*s.get(k,s['*'])
if __name__=='__main__':
    part,sz=sys.argv[1],float(sys.argv[2]); base=dict(leg=ms.leg(),bay=ms.bay()[1]); scale(part); new=dict(leg=ms.leg(),bay=ms.bay()[1]); f=lambda q:q['bay'] if part=='bay' else sum(q['leg'][part].values()); import report_fe as rf
    if part=='bay':
        import fe_bay as M; sys.argv=['x']; m,LC,t=M.run_all(sz); r=M.ev(m,LC,sz,False); far=abs(m.H['x'][:,0])>600; m.hB[:,far]=0; m.hT[:,far]=0; o=rf.fatigue(m,M.fat_factors)
    else:
        import importlib; M=importlib.import_module('fe_'+part); m=M.build(sz,f'info{part}'); r=rf.evaluate(m,M.factors,part,sz,skip=M.eyes,save=False); o=rf.fatigue(m,M.factors)
    top={c:max((v['mid'],k) for k,v in r['zones'][c].items()) for c in ('W1','W4','W4D')}; rf.showf(o[:3] if isinstance(o,list) else o); out=dict(mesh_mm=sz,mass_now_kg=round(f(base),1),mass_info_kg=round(f(new),1),highest_mid_plate_MPa=top,shortest_life_h=min(x['life_h'] for x in o) if isinstance(o,list) and 'life_h' in o[0] else None); print(out)
    fn=d.HERE/'results_info_w4.json'; J=json.load(open(fn)) if fn.exists() else {}; J[part]=out; json.dump(J,open(fn,'w'),indent=1)
