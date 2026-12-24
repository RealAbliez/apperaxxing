"""Package C (review D, M3): one, two and three jammed feed spools over every void width and three rock strengths, no spool check, 90 kN trip, stop in 60 ms (the stop is the second supply shut-off, so it works with the spools jammed).
Then what lowers the force: smaller caps, lower or quicker reliefs, quicker stop. Writes jams_data.json. Run: python jams.py"""
import io,json,contextlib,sys,numpy as np
import arm as A
with contextlib.redirect_stdout(io.StringIO()): import limiter as L
GAP=(None,0.,.005,.0075,.01,.0125,.015,.0175,.02,.025,.03,.05,.1,.2); O={}
def worst(v,gaps=GAP,ucs=(100.,200.,300.),**k):
    """largest resultant at the hitch, the arm and the picks, kN, with the void and rock that give it"""
    o=(0,)
    for g in gaps:
        for u in ucs:
            r=L.run(v,gap=g,ucs=u,**k); h,a,p=[float(L.R(x).max()) for x in (r[2],r[1],r[0])]
            if max(h,a)>max(o[:2] or (0,)) if len(o)>1 else True: i=int((r[2] if h>=a else r[1]).argmax()); o=(round(h),round(a),round(p),g,u,L.cases[i])
    return o
def line(n,v,**k): o=worst(v,**k); O[n]=dict(hitch=o[0],arm=o[1],picks=o[2],void_m=o[3],rock_MPa=o[4],pose=str(o[5])); print(f'{n:78s} hitch {o[0]} arm {o[1]} picks {o[2]} kN; void {o[3]}, {o[4]:.0f} MPa, {o[5]}',flush=True); json.dump(O,open(A.HERE/'jams_data.json','w'),indent=1); return o
if __name__=='__main__':
    B=dict(fixed=True)
    for n,v in (('normal feed',.020),('one spool',.025),('two spools',.049),('three spools',.067)):
        line(f'{n} {v*1e3:.0f} mm/s, 90 kN trip, 60 ms',v,**B)
        if v>.02: line(f'{n} {v*1e3:.0f} mm/s, stop fails too, reliefs only',v,stop=False,**B)
