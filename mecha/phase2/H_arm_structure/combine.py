"""Turns the real loads of every pose into factors on the unit loads of solid.py. N, mm, MPa inside; loads kN, m."""
import sys,json,math,numpy as np
from design import *; import statics as ST; from statics import solve,dead_loads,MASS,GROW
rot=lambda v,a:np.array([v[0]*math.cos(a)+v[-1]*math.sin(a),-v[0]*math.sin(a)+v[-1]*math.cos(a)])      # (r,z) -> (s,n)
ZB_={('boom','E'):BY/1e3,('boom','S'):BY/1e3,('stick','E'):(150+K['el_y'])/2e3,('stick','W'):(120+K['wr_y'])/2e3,('hitch','W'):Hh['wr_act']/1e3}      # where the pin force of one side acts, m
XF=.300-Hh['flange'][1]/2000
def partload(part,q,loads,own=np.zeros(3),g=None,o=None,share=dict(S=1.,W=1.,E=0.)):
    """{unit step: factor} for the left half (z > 0) with the side force of each joint on the left boss (share 1) or on both alike (share 0). loads: external loads for statics.solve; own: force (r,y,z) spread over the part itself (also contained in loads)"""
    g=g or geo(q); o=o or solve(q,loads,g); a=dict(boom=q[0],stick=q[1],hitch=q[2])[part]; L={}
    def put(k,f2,d2=None,y=0.):
        s=rot(f2,a); 
        for i,c in enumerate('xy'): L[f'sym {k} {c}']=L.get(f'sym {k} {c}',0)+s[i]/200     # half of the joint force on this half; unit step 100 kN
        if d2 is not None:
            d=rot(d2,a)*ST.BW[k]/ZB_[part,k]; 
            for i,c in enumerate('xy'): L[f'anti {k} {c}']=L.get(f'anti {k} {c}',0)+d[i]/100
            sh=share[k]; L[f'anti {k} z']=y/200; L[f'sym {k} z']=y/200*sh
    ext=lambda b,pt:sum((np.asarray(f) for bb,x,f in loads if bb==b and np.hypot(*(np.asarray(x)-pt))<1e-6),np.zeros(3))      # cylinder half weights act at the pins
    J=lambda k,sg:(sg*o[k]['R'][[0,2]],sg*o[k]['dP'],sg*o[k]['R'][1])
    if part=='boom':
        put('E',*J('E',-1)); put('S',*J('S',1)); put('ST',-o['stick']*o['stick_e']+ext('boom',g['stick'][0])[[0,2]]); put('LF',o['lift']*o['lift_e']+ext('boom',g['lift'][1])[[0,2]])
    elif part=='stick':
        put('E',*J('E',1)); put('W',*J('W',-1)); put('TL',o['stick']*o['stick_e']+ext('stick',g['stick'][1])[[0,2]]); put('TB',-o['tilt']*o['tilt_e']+ext('stick',g['tilt'][0])[[0,2]])
    else:
        put('W',*J('W',1)); put('TR',o['tilt']*o['tilt_e']+ext('tool',g['tilt'][1])[[0,2]]); PF=loc(g['W'],q[2],(XF,EO)); F=np.zeros(3,complex); mz=0; ds=dn=0.; mx=my=0
        hit=loc(g['W'],q[2],MASS['hitch']['cg'])
        for b,x,f in loads:
            if b!='tool' or np.hypot(*(x-hit))<1e-6 or np.hypot(*(x-g['tilt'][1]))<1e-6: continue
            d=rot(np.asarray(x)-PF,a); fl=rot(np.asarray(f),a); F=F+np.array([fl[0],f[1],fl[1]]); mz+=d[0]*fl[1]-d[1]*fl[0]; mx+=d[1]*f[1]; my+=-d[0]*f[1]
        re=lambda v:v if np.iscomplexobj(np.asarray(o['tilt'])) else np.real(v)
        L['sym FL x'],L['sym FL y'],L['anti FL z']=re(F[0])/200,re(F[2])/200,re(F[1])/200; L['sym FL mz']=re(mz)/200; L['anti FL my'],L['anti FL mx']=re(my)/100,re(mx)/100
    return L,own
class Res:
    def vec(s,L,own,a):
        v=np.zeros(len(s.names),complex if any(np.iscomplexobj(np.asarray(x)) for x in L.values()) or np.iscomplexobj(own) else float); ix={n:i for i,n in enumerate(s.names)}
        for k,x in L.items(): v[ix[k]]=x
        w=s.mass*9.81e-3; f=rot(np.asarray(own),a); v[ix['sym g x']],v[ix['sym g y']],v[ix['anti g z']]=f[0]/w,f[1]/w,own[1]/w; return v
class Sweep:
    """load matrix of every pose: 3 columns for the tool force, one for the dead load; for both ends of the side-force sharing"""
    def __init__(s,R,poses=None,shares=(dict(S=1.,W=1.,E=0.),dict(S=0.,W=0.,E=0.),dict(S=-1.,W=-1.,E=0.))):
        s.R=R; s.M=[]; s.key=[]; a_={'boom':0,'stick':1,'hitch':2}[R.part]; nm=dict(boom='boom',stick='stick',hitch='tool')[R.part]
        for k,q in (poses or POSES).items():
            g=geo(q); dl=dead_loads(q,g); own=sum((f for b,x,f in dl if (b==nm and any(np.hypot(*(x-loc(*dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),hitch=(g['W'],q[2]))[R.part],MASS[c]['cg'])))<1e-6 for c in dict(boom=('boom','hoses'),stick=('stick','guards'),hitch=('hitch',))[R.part]))),np.zeros(3))
            for sh in shares:
                cols=[R.vec(*partload(R.part,q,[('tool',g['D'],e)],g=g,share=sh),q[a_]) for e in np.eye(3)]; cols.append(R.vec(*partload(R.part,q,dl,own,g=g,share=sh),q[a_])); s.M.append(np.stack(cols,1)); s.key.append(k)
        s.M=np.array(s.M)
def fy(t): return 690 if t<=50 else 650 if t<=100 else 630      # S690QL by thickness, standard not read: TO VERIFY
