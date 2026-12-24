"""Runs one part at one mesh, saves stresses, hot spots and fatigue to results_<part>.json and the model to the scratch folder for the pictures. Run: python run_all.py coxa|tibia|femur|bay <mesh mm>"""
import sys,json,pickle,time; from fe import SCR; import report_fe as rf; from design import HERE
part,sz=sys.argv[1],float(sys.argv[2]); t0=time.time()
if part=='bay':
    import fe_bay as M; sys.argv=['x']; m,LC,t=M.run_all(sz); r=M.ev(m,LC,sz); far=abs(m.H['x'][:,0])>600; m.hB[:,far]=0; m.hT[:,far]=0; o=rf.fatigue(m,M.fat_factors); hull=LC; M.show(r)
else:
    import importlib; M=importlib.import_module('fe_'+part); m=M.build(sz,f'{part}{sz:g}'); r=rf.evaluate(m,M.factors,part,sz,skip=M.eyes); o=rf.fatigue(m,M.factors); hull=None; rf.show(r)
rf.showf(o); f=HERE/f'results_{part}.json'; J=json.load(open(f)); J[f'{sz:g} mm']['fatigue']=json.loads(json.dumps(o,default=lambda v:v.tolist() if hasattr(v,'tolist') else str(v))); json.dump(J,open(f,'w'),indent=1)
pickle.dump(dict(m={k:v for k,v in m.__dict__.items() if not callable(v)},LC=hull),open(SCR.parent/f'{part}.pkl','wb')); print(f'{part} {sz:g} mm done, {len(m.N)} nodes, {time.time()-t0:.0f} s')
