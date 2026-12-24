"""Force of the ground on the arm when the whole machine rolls: package D's rigid-body roll model (roll3d.py and frame_study.py, read only) with its own cases, 4 t roll frame, 80 t, torso at zero slew. Only change, made in memory: the force picture is kept at the moment of the largest force on the boom (or on the stick, hitch and cutter) and not on the frame. Writes roll_loads.json: force vectors in machine axes and where they act. About 2 min."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,types,json,math,numpy as np; sys.dont_write_bytecode=True
from design import HERE
D=HERE.parent/'D_cockpit_safety'; sys.path.insert(0,str(D)); src=(D/'roll3d.py').read_text(); a='if gt[9]>best:\n            best=gt[9]'; assert src.count(a)==1
src=src.replace(a,'if gt[7]>best:\n            best=gt[7]').replace('@njit(cache=True)','@njit'); R=types.ModuleType('roll3d'); R.__file__=str(D/'roll3d.py'); sys.modules['roll3d']=R; exec(compile(src,'roll3d','exec'),R.__dict__)
import frame_study as FS; rd=math.radians; FS.setlev(4); m=FS.mcj(); P0=FS.pads(); out=[]
def one(part,al,ph,w,md,mu):
    P=R.points(P0); Q=P[0]; i=np.nonzero(Q[:,5]==7)[0]; bm=i[:12]; ot=i[12:]; Q[ot if part=='boom' else bm,5]=8; d=np.array([math.cos(rd(ph)),math.sin(rd(ph))]); th=R.balance(Q,m[1],d,rd(al))
    if th is None: return
    th+=1e-3; wk=np.full(8,9.)
    if md: wk[(FS.FEET-m[1][:2])@d>0]=th+rd(5)
    o=R.go(P,m,rd(ph),rd(al),w0=w,weak=wk,T=12.,th0=th,mu=mu); s=np.array(o['snap']); ff=o['P'][:,5]==7; F=s[ff]; X=o['P'][ff,:3]; t=F.sum(0)
    n=np.linalg.norm(F,axis=1); W=o['work']['arm']; return dict(part=part,al=al,ph=ph,w=w,md=md,mu=mu,F_kN=t.round(0).tolist(),at=((n@X)/n.sum()).round(2).tolist() if n.sum()>1 else None,work_kJ=round(float(W),1),cab_kJ=round(float(o['work']['cab']),1))
for part in ('boom','rest'):
    for al in (0,10):
        for ph in range(0,360,15):
            for w in ((.05,.3) if part=='boom' else (.3,)):
                for md in (0,1):
                    r=one(part,al,ph,w,md,.7)
                    if r: out.append(r)
json.dump(out,open(HERE/'roll_loads.json','w'))
for part in ('boom','rest'):
    b=[r for r in out if r['part']==part]; h=[r for r in b if r['at']]; f=np.array([r['F_kN'] for r in h]); n=np.linalg.norm(f,axis=1); print(part,'runs',len(b),'touched',len(h),'force max / median',n.max().round(),np.median(n).round(),'work max',max(r['work_kJ'] for r in b),'median',np.median([r['work_kJ'] for r in h]))
    for k,c in enumerate('xyz'): print('  ',c,'min',f[:,k].min(),'max',f[:,k].max())
    for r in sorted(h,key=lambda r:-np.linalg.norm(r['F_kN']))[:6]+[h[f[:,0].argmin()],h[f[:,0].argmax()],h[f[:,2].argmin()],h[abs(f[:,1]).argmax()]]: print('  ',{k:r[k] for k in ('al','ph','w','md','F_kN','at','work_kJ')})
