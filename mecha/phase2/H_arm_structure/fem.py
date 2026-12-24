"""Shell models of boom, stick and hitch in CalculiX (8-node quads, half model: symmetric and antisymmetric unit loads, then any load case by adding). Model axes: X along the link, Y normal, Z to the left; N, mm, MPa.
Openings, bosses and tubes as in design.py; each plate sits at its mid-surface. Run: python fem.py boom|stick|hitch size [solve]"""
import sys,json,math,time,numpy as np
from design import *; import design as D, fe; from fe import vm
from layout import boom_outline,stick_outline,hitch_outline,at,E_,ST_,LF_,TL_,TB_,W_,TR_
Z=(0,0,1.)
P3=lambda p,z:[(float(a),float(b),float(z)) for a,b in p]
def strips(name,t,pts,z): return [dict(name=name,t=t,pts=[(*a,0.),(*b,0.),(*b,z),(*a,z)]) for a,b in zip([tuple(map(float,p)) for p in pts],[tuple(map(float,p)) for p in pts[1:]])]
def ledged(P,w,xs=((-1e9,1e9),)):
    """splits plates of a strip lying inside the ranges xs at w from the side plate: the outer part is machined with the side plate"""
    out=[]
    for r in P:
        A,Bb,C_,D_=[np.array(x) for x in r['pts']]; m=(A[0]+Bb[0])/2; k=1-w/C_[2]
        if w and any(a<=m<=b for a,b in xs): m1,m2=Bb+(C_-Bb)*k,A+(D_-A)*k; out+=[{**r,'pts':[tuple(A),tuple(Bb),tuple(m1),tuple(m2)]},{**r,'name':'ledge','pts':[tuple(m2),tuple(m1),tuple(C_),tuple(D_)]}]
        else: out.append(r)
    return out
def scoop(P,dp,ledge=0.):
    """hollows the free end of the last plate of a strip: dp short in the middle, full length at the side plates, so the weld ends fade out. ledge: width next to the side plate that is machined in one piece with it; the weld is then at its edge"""
    p=P[-1]; a,b,c,d=[np.array(x) for x in p['pts']]; v=(a-b)/np.linalg.norm(a-b); z=c[2]; f=lambda q:tuple(b+(c-b)*q+v*dp*(1-q**3)); k=1-ledge/z; e=lambda q:tuple(a+(d-a)*q)
    if not ledge: p['pts']=[tuple(a)]+[f(q) for q in np.linspace(0,1,9)]+[tuple(d)]; return P
    out=[]
    for r in P[:-1]: A,Bb,C_,D_=[np.array(x) for x in r['pts']]; m1,m2=Bb+(C_-Bb)*k,A+(D_-A)*k; out+=[{**r,'pts':[tuple(A),tuple(Bb),tuple(m1),tuple(m2)]},{**r,'name':'ledge','pts':[tuple(m2),tuple(m1),tuple(C_),tuple(D_)]}]
    return out+[{**p,'pts':[tuple(a)]+[f(q) for q in np.linspace(0,k,7)]+[e(k)]},{**p,'name':'ledge','pts':[e(k)]+[f(q) for q in np.linspace(k,1,4)]+[tuple(d)]}]
def cutpoly(poly,x0,x1): return [(x0,at(poly,x0))]+[p for p in poly if x0<p[0]<x1]+[(x1,at(poly,x1))]
def tocirc(c,p,r): c,p=np.array(c,float),np.array(p,float); d=p-c; return tuple(c+d/np.hypot(*d)*r)
def boom_model():
    b=B; o=boom_outline(); y=BY; od,idd=b['tube']; rm,tt=(od+idd)/4,(od-idd)/2; hl=[(LF_[0],LF_[1],y,rm,Z)]; ho=lambda *h:[(p[0],p[1],y,d/2,Z) for p,d in h]
    P=[dict(name='lift boss',t=b['lf_t'],ring=(*LF_,y,b['lf_R'],rm)),dict(name='elbow boss',t=b['el_y'][1]-b['el_y'][0],ring=(*E_,y,b['el_R'],b['el_hole']/2)),dict(name='shoulder boss',t=b['sh_y'][1]-b['sh_y'][0],ring=(0,0,y,b['sh_R']-15,b['sh_hole']/2)),dict(name='cylinder base boss',t=b['st_y'][1]-b['st_y'][0],ring=(*ST_,y,b['st_R']-10,b['st_hole']/2)),
       dict(name='foot plate',t=b['foot_t'],ring=(0,0,y,b['sh_R'],b['sh_R']-15)),dict(name='foot plate',t=b['foot_t'],ring=(*ST_,y,b['st_R'],b['st_R']-10)),dict(name='lift tube',t=tt,cyl=(*LF_,0,y-b['ledge'],rm)),dict(name='lift collar',t=tt,cyl=(*LF_,y-b['ledge'],b['tube_y'],rm)),
       dict(name='foot plate',t=b['foot_t'],pts=P3(o['foot'][0],y),holes=ho(((0,0),b['sh_hole']),(ST_,b['st_hole']))),dict(name='web',t=b['web_t'],pts=P3(o['web'],y)),dict(name='fork plate',t=b['fork_t'],pts=P3(o['fork'],y),holes=hl+ho((E_,b['el_hole'])))]
    lg=b['ledge']; brk=lambda pol,x0,x1:sorted(set(cutpoly(pol,x0,x1)+[(x,at(pol,x)) for x in (b['x_foot'],b['x_fork']) if x0<x<x1])); ends=((-1e9,b['x_foot']),(b['x_fork'],1e9))
    P+=ledged(strips('top flange',b['flange_t'],brk(b['top'],430,2090),y),lg,ends)
    P+=ledged(strips('bottom flange',b['flange_t'],brk(b['bot'],330,2180)[:-1]+[tocirc(LF_,(LF_[0]-300,at(b['bot'],LF_[0]-300)),rm)],y),lg,ends)
    P+=ledged(strips('closing plate',b['close_t'],[b['close'][0],tocirc(LF_,b['close'][1],rm)],y),lg)+ledged(strips('foot diaphragm',b['close_t'],[(330,-265),(330,250),(430,350)],y),lg)
    for x in b['dia']: P.append(dict(name='diaphragm',t=b['dia_t'],pts=[(x,at(b['bot'],x),0),(x,at(b['top'],x),0),(x,at(b['top'],x),y),(x,at(b['bot'],x),y)],cuts=[[(x,-120,-1),(x,150,-1),(x,150,130),(x,-120,130)]]))
    load=dict(E=('elbow boss',E_,b['el_hole']/2,y),S=('shoulder boss',(0,0),b['sh_hole']/2,y),ST=('cylinder base boss',ST_,b['st_hole']/2,sum(b['st_y'])/2),LF=('lift (tube|collar)',LF_,rm,440.)); return P,load
def stick_model():
    k=K; o=stick_outline(); y=SY; P=[]; T={n:((a+b)/4,(a-b)/2) for n,(a,b) in (('el',k['el_tube']),('wr',k['wr_tube']))}
    P+=[dict(name='elbow boss',t=60.,ring=(0,0,y,k['el_R'],T['el'][0])),dict(name='wrist boss',t=35.+k['web_t']/2,ring=(*W_,y,k['wr_R'],T['wr'][0])),dict(name='tail boss',t=k['tail_y'][1]-k['tail_y'][0],ring=(*TL_,y,k['tail_R'],k['tail_hole']/2)),dict(name='tilt base boss',t=k['tb_y'][1]-k['tb_y'][0],ring=(*TB_,y,k['tb_R'],k['tb_hole']/2)),
        dict(name='elbow tube',t=T['el'][1],cyl=(0,0,0,k['el_y'],T['el'][0])),dict(name='wrist tube',t=T['wr'][1],cyl=(*W_,0,y-k['tip_ledge'],T['wr'][0])),dict(name='wrist collar',t=T['wr'][1],cyl=(*W_,y-k['tip_ledge'],y,T['wr'][0]))]
    ho=[(0,0,y,T['el'][0],Z),(*W_,y,T['wr'][0],Z),(*TL_,y,k['tail_hole']/2,Z),(*TB_,y,k['tb_hole']/2,Z)]
    from shapely.geometry import Polygon,box; W_o=Polygon(o['web']); xc=k['x_cheek']; pc=lambda a,b_:P3([tuple(p) for p in W_o.intersection(box(a,-900,b_,900)).exterior.coords][:-1],y); lg=k['ledge']; wc=lambda q:(W_[0]+T['wr'][0]*math.cos(rad(q)),W_[1]+T['wr'][0]*math.sin(rad(q)))
    P+=[dict(name='node plate',t=k['node_t'],pts=P3(o['node'][0],y),holes=ho),dict(name='node plate',t=k['node_t'],pts=P3(o['node'][1],y),holes=ho),dict(name='web',t=k['web_t'],pts=pc(-900,xc),holes=ho),dict(name='wrist cheek',t=k['cheek_t'],pts=pc(xc,3000),holes=ho)]
    brk=lambda pol,x0,x1:sorted(set(cutpoly(pol,x0,x1)+[(x,at(pol,x)) for x in (k['x_node'],xc) if x0<x<x1])); ends=((-1e9,k['x_node']),(xc,1e9))
    P+=ledged(strips('top flange',k['flange_t'],brk(k['top'],-90,1040),y),lg,ends)+ledged(strips('tip plate',k['tip_t'],[(1040,at(k['top'],1040)),wc(120)],y),k['tip_ledge'])
    b_=strips('bottom flange',k['flange_t'],[(1010,-178)]+brk(k['bot'],-560,1010)[-2::-1],y); P+=ledged([q for q in b_[:-1] if q['pts'][0][0]>k['x_node']],lg,ends)+scoop([q for q in b_ if q['pts'][0][0]<=k['x_node']],k['scoop'],lg)+ledged(strips('tip plate',k['tip_t'],[(1010,-178),wc(240)],y),k['tip_ledge'])
    P+=ledged(strips('rear plate',k['close_t'],k['rear'],y),lg)
    for x in k['dia']: P.append(dict(name='diaphragm',t=16.,pts=[(x,at(k['bot'],x),0),(x,at(k['top'],x),0),(x,at(k['top'],x),y),(x,at(k['bot'],x),y)],cuts=[[(x,-70,-1),(x,150,-1),(x,150,90),(x,-70,90)]]))
    if k.get('end'): P+=strips('end plate',k['end_t'],k['end'],y)
    load=dict(E=('elbow tube',(0,0),T['el'][0],(150.,k['el_y'])),W=('wrist (tube|collar)',W_,T['wr'][0],(120.,k['wr_y'])),TL=('tail boss',TL_,k['tail_hole']/2,sum(k['tail_y'])/2),TB=('tilt base boss',TB_,k['tb_hole']/2,sum(k['tb_y'])/2)); return P,load
def hitch_model():
    h=Hh; y=HY; e=EO*1e3; a,t,hol=h['flange']; xf=300-t/2; P=[dict(name='wrist boss',t=h['wr_y'][1]-h['wr_y'][0],ring=(0,0,y,h['wr_R'],h['wr_hole']/2)),dict(name='tilt boss',t=h['ti_y'][1]-h['ti_y'][0],ring=(*TR_,y,h['ti_R'],h['ti_hole']/2))]
    o=[tuple(p) for p in hitch_outline()]; o=[(xf,p[1]) if p[0]>250 else p for p in o]
    from shapely.geometry import Polygon,box; sh=Polygon(simplify(o)); up=h['stub']; ho=[(0,0,y,h['wr_hole']/2,Z),(*TR_,y,h['ti_hole']/2,Z)]
    ring=lambda g:simplify([tuple(p) for p in g.exterior.coords][:-1]); lo,hi_=e-a/2,e+a/2
    P.append(dict(name='side plate',t=h['side_t'],pts=P3(ring(sh.intersection(box(-3000,-3000,up,3000))),y),holes=ho,cuts=[P3(c,y) for c in h.get('win',[])])); P[-1]['cuts'].append(P3(h['pocket'],y)); P.append(dict(name='side pocket',t=h['pocket_t'],pts=P3(h['pocket'],y))); P.append(dict(name='flange upstand',t=h['side_t'],pts=P3(ring(sh.intersection(box(up,-3000,3000,3000))),y),holes=ho))
    P.append(dict(name='cutter flange',t=t,pts=[(xf,e-a/2,0),(xf,e+a/2,0),(xf,e+a/2,a/2),(xf,e-a/2,a/2)],cuts=[[(xf,e+hol/2*math.cos(q),max(-1.,hol/2*math.sin(q))) for q in np.linspace(-.02,math.pi+.02,25)]]))
    P+=scoop(strips('top plate',h['top_t'],[(xf,hi_)]+h['top'][1:],y),h['scoop'][0],h['ledge'])+[{**p,'name':'low ledge','t':h['low_ledge_t']} if p['name']=='ledge' else p for p in scoop(strips('lower plate',h['low_t'],[(xf,lo)]+h['low'][1:],y),h['scoop'][1],h['ledge'])]
    load=dict(W=('wrist boss',(0,0),h['wr_hole']/2,h['wr_act']),TR=('tilt boss',TR_,h['ti_hole']/2,sum(h['ti_y'])/2),FL=('cutter flange',None,None,None)); return P,load
def simplify(o,tol=.4):
    o=list(o); k=0
    while k<len(o):
        a,b,c=np.array(o[k-1]),np.array(o[k]),np.array(o[(k+1)%len(o)]); d=c-a
        if abs(d[0]*(b-a)[1]-d[1]*(b-a)[0])/max(np.hypot(*d),1e-9)<tol: o.pop(k)
        else: k+=1
    return o
MODEL=dict(boom=boom_model,stick=stick_model,hitch=hitch_model)
class Part:
    def __init__(s,part,size,refine=(),tag=''):
        s.part=part; s.size=size; P,s.load=MODEL[part](); s.m=fe.Model(P,size,refine); s.name=f'{part}{size:g}{tag}'; s.file=fe.SCR/f'{s.name}.npz'
    def nodes(s,k):
        n,c,r,z=s.load[k]; m=s.m
        if k=='FL': return m.on('cutter flange',fn=lambda x:np.hypot(x[:,1]-EO*1e3,x[:,2])>250)       # bolt zone outside a 500 mm circle; LB40 pattern TO VERIFY
        f=lambda x:abs(np.hypot(x[:,0]-c[0],x[:,1]-c[1])-r)<1.5
        ns=m.on(n,fn=f)
        if k=='LF': ns=ns[m.X[ns,2]>99]
        if isinstance(z,tuple): ns=ns[(m.X[ns,2]>=z[0]-1)&(m.X[ns,2]<=z[1]+1)]
        return ns
    def point(s,k):
        if k=='FL': return (300.-Hh['flange'][1]/2,EO*1e3,0.)
        n,c,r,z=s.load[k]; z=sum(z)/2 if isinstance(z,tuple) else z; return (*c,z)
    def solve(s):
        m=s.m; e=np.eye(3)*1e5; t0=time.time(); keys=list(s.load); out={}; Sall=[]; nm=[]; Uall=[]
        g=lambda v:(m.used,(m.nm[m.used]*9.81)[:,None]*np.array(v,float))
        U_=m.X[m.used]; z0=m.used[abs(U_[:,2])<.5]
        for kind in ('sym','anti'):
            m.steps=[];m.sname=[]
            for k in keys:
                ns=s.nodes(k); p=s.point(k)
                if k=='FL':       # half of a force (and of a moment) on the whole mounting face
                    for d in ((0,1) if kind=='sym' else (2,)): m.step(f'{kind} {k} {"xyz"[d]}',[m.spread(ns,(p[0],p[1],0.) if False else (p[0],p[1],m.X[ns,2].mean()),e[d])])
                    if kind=='sym': m.step(f'{kind} {k} mz',[m.spread(ns,(p[0],p[1],m.X[ns,2].mean()),(0,0,0),(0,0,1e8))])
                    else:
                        # moments about x and y: antisymmetric in-plane forces on this half with lever z; exact for the half, twice for the whole
                        x=m.X[ns]; w=x[:,2]/(x[:,2]**2).sum(); F=np.zeros((len(ns),3)); F[:,0]=w*1e8/2; m.step(f'{kind} {k} my',[(ns,F)]); q=(x[:,1]-EO*1e3); I=(x[:,2]**2+q**2).sum(); F=np.zeros((len(ns),3)); F[:,1]=-x[:,2]/I*1e8/2; F[:,2]=q/I*1e8/2; m.step(f'{kind} {k} mx',[(ns,F)])
                    continue
                for d in (0,1): m.step(f'{kind} {k} {"xyz"[d]}',[m.spread(ns,p,e[d])])
                if k in ('E','S','W'): m.step(f'{kind} {k} z',[m.spread(ns,p,e[2])])
            if kind=='sym': m.step('sym g x',[g((1,0,0))]); m.step('sym g y',[g((0,1,0))])
            else: m.step('anti g z',[g((0,0,1))])
            a=m.used[np.argmin(U_[:,0])]; b=m.used[np.argmax(U_[:,0])]; far=m.used[np.argmax(U_[:,1]-1e-3*U_[:,2])]
            bc=[(n,d) for n in z0 for d in ((3,4,5) if kind=='sym' else (1,2,6))]; bc+=[(a,1),(a,2),(b,2)] if kind=='sym' else [(a,3),(b,3),(far,3)]
            m.run(f'{s.name}_{kind}',bc=sorted(set(bc))); Sall.append(m.S); Uall.append(m.U); nm+=list(m.sname)
        np.savez_compressed(s.file,S=np.concatenate(Sall),U=np.concatenate(Uall),names=nm,X=m.X,cen=m.cen,pl=m.pl,pn=np.array(m.names),t=m.t,E=np.array([list(c)+[-1]*(8-len(c)) for c in m.E]),mass=2*m.mass); print(s.name,len(m.E),'elements',len(m.used),'nodes, steel',round(2*m.mass),'kg,',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    Part(sys.argv[1],float(sys.argv[2])).solve()
