"""One fixed half-shell design (thicknesses below, m) checked at the given meshes with tibia_fe.py's rules, plus plate buckling (EN 1993-1-5 form, from knowledge). Run: python tibia_check.py 56 40"""
import sys; ms_=[float(x) for x in sys.argv[1:]] or [56.]; sys.argv=['x',str(ms_[0]),'1']
import json,math,tibia_fe as t; NEW=dict(cheek=.014,cheeko=.009,node=.042,hornt=.018,outer=.009,ramp=.008,ramp1=.045,low=.010,lowf=.009,top=.032,dia=.007); J=json.load(open(t.fn)) if t.fn.exists() else {}; o=J.setdefault('B fixed design',{})
def buck(u):
    T=t.T; bt=2*T['t_in']+T['cheek']; r={}
    for k,z,b,kk in (('outer flange, one middle rib','outer',bt/2,4.),('ramp, one middle rib','ramp',bt/2,4.),('cheek, thin zone','cheeko',.20,4.),('cheek, free inner edge','cheek',.17,.43),('lower web','low',.40/2,4.),('lower flanges, one middle rib','lowf',bt/2,4.)):
        s=u[z]['W4_mid']; cr=kk*.904*210e3*(T[z]/b)**2; lp=math.sqrt(690/cr); red=1. if lp<=(.673 if kk>1 else .748) else min(1,(lp-(.22 if kk>1 else .188))/lp**2); r[k]=dict(b_over_t=round(b/T[z],1),use_W4D=round(1.3*s/(red*650/1.21),2))
    return r
for sz in ms_:
    t.MESH=sz; t.T.update(t.BASE)
    if f'{sz:g} mm' in J.setdefault('A same rules',{}): pass
    else: mA=t.M.build(sz,'cA'); fa=t.rf.fatigue(mA,t.M.factors); J['A same rules'][f'{sz:g} mm']=dict(kg=round(t.kg(),1),life_h=min(x['life_h'] for x in fa),foot_mm_100kN=round(t.stiff(mA),2))
    t.T.update(NEW); m=t.M.build(sz,'c'); u,D=t.evaluate(m,400.,537.,125.); o[f'{sz:g} mm']=dict(nodes=len(m.N),kg=round(t.kg(),1),max_use=max(q['strength'] for q in u.values()),damage=round(D,3),life_h=round(5000/D),seam_W4_MPa=max(q['seam_mid_W4'] or 0 for q in u.values()),foot_mm_100kN=round(t.stiff(m),2),zones=u,buckling=buck(u)); print(sz,J['A same rules'][f'{sz:g} mm'],{k:v for k,v in o[f'{sz:g} mm'].items() if k!='zones'},flush=True); [print('  ',k,v) for k,v in u.items()]
o['t_mm']={k:1e3*v for k,v in NEW.items()}; json.dump(J,open(t.fn,'w'),indent=1)
