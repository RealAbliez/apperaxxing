"""Does CalculiX give the same answer for a load step run alone and inside a job with several steps? (package H reports that it may not.) Every model of this package, every step, mid-plate and face stresses and displacements. Run: python fe_steps.py <part> <mesh>"""
import sys,json,importlib; import fe; from fe import np; from design import HERE
part,sz=sys.argv[1],float(sys.argv[2]); sys.argv=['x']; o={}; res=[]; fe.Model._post0=fe.Model._post; log=[]
def post(s,X,EL): log.append((s.ST.copy(),s.U.copy())); s._post0(X,EL)
fe.Model._post=post
if part in ('stud','socket'):
    import fe_ankle as M; real=M.solid      # same mesh both ways
    def both(*a):
        fe.MULTI=True; r=real(*a); log.append((r[2],r[2]*0)); fe.MULTI=False; r=real(*a); log.append((r[2],r[2]*0)); return r
    M.solid=both; getattr(M,part)(sz)
else:
    M=importlib.import_module('fe_'+part); solve=fe.Model.solve
    def both(s,*a,**k): fe.MULTI=True; solve(s,*a,**k); fe.MULTI=False; return solve(s,*a,**k)
    fe.Model.solve=both; M.build(sz,f'st{part}')
log=log[0::2]+log[1::2]; n=len(log)//2
for j in range(n):
    (a,ua),(b,ub)=log[j],log[n+j]; v=lambda q:np.sqrt((q**2).sum(-1))
    for k in range(len(a)): o[f'run {j+1} step {k+1}']=dict(largest_stress_alone=round(float(v(b[k]).max()),2),largest_difference_stress=round(float(v(a[k]-b[k]).max()),3),share=round(float(v(a[k]-b[k]).max()/v(b[k]).max()),4),displacement_share=round(float(v(ua[k]-ub[k]).max()/max(v(ub[k]).max(),1e-9)),4))
w=max(o.values(),key=lambda q:q['share']); print(part,sz,'steps',len(o),'worst difference',w); [print(' ',k,q) for k,q in o.items()]
f=HERE/'results_steps.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{part} {sz:g} mm']=o; json.dump(J,open(f,'w'),indent=1)
