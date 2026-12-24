"""One solid layout of the whole cutting arm (mm), every part, driven by design.py. Link frames: X along the link, Y left, Z normal. World at zero slew: x forward, y left, z up, origin on the ground (INTERFACES 1).
parts(q) gives {name: solid in world axes}; context() the torso, cab, legs, frame, rake arm. Run: python layout.py -> masses.json, STEP files."""
import math,json,sys,numpy as np, cadquery as cq
from design import *
import design as D, hoses as H
V=cq.Vector
def prism(pts,y0,y1): return cq.Workplane('XZ',origin=(0,max(y0,y1),0)).polyline([tuple(map(float,p)) for p in pts]).close().extrude(abs(y1-y0))
def disc(p,R,y0,y1,hole=0):
    w=cq.Workplane('XZ',origin=(p[0],max(y0,y1),p[1])).circle(R)
    if hole: w=w.circle(hole/2)
    return w.extrude(abs(y1-y0))
def strip(pts,t,y0,y1,side=0):
    """plate of thickness t along a polyline (mid-line), mitred at the kinks"""
    P=np.array(pts,float); d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); m=[n[0]]+[(a+b)/(1+a@b) for a,b in zip(n,n[1:])]+[n[-1]]; m=np.array(m)*t/2
    return prism([*(P+m),*(P-m)[::-1]],y0,y1)
def cyl(p0,p1,r):     # round bar between 3D points
    a,b=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(b-a); return cq.Workplane(cq.Plane(tuple(a),normal=tuple((b-a)/L))).circle(r).extrude(L)
def flare(p0,p1,t,yf,ye,r,run0=0.,run1=0.,ri=None):
    """weld ledge machined from the side plate: bar of thickness t along p0-p1, from the plate face |y| = yf inwards to ye, floor radius r on both sides (ri: the side to the right of p0-p1). run0, run1: arc radius of the run-out at that end, tangent to the plate face, 0 for none"""
    p0,p1=np.array(p0,float),np.array(p1,float); L=np.linalg.norm(p1-p0); d=(p1-p0)/L; H_=yf-ye; ov=3.; ri=r if ri is None else ri
    # local plane: u along the thickness, v height above the plate face
    w=cq.Workplane(cq.Plane(origin=(p0[0],yf,p0[1]),xDir=(-d[1],0,d[0]),normal=(d[0],0,d[1])))      # local y then is n x xDir = -Y (inwards)
    s=1 if w.plane.yDir.y<0 else -1; q=math.sqrt(.5); P=lambda a,b:(a,s*b); k=w.moveTo(*P(-t/2-ri,-ov)).lineTo(*P(-t/2-ri,0)).threePointArc(P(-t/2-ri*(1-q),ri*(1-q)),P(-t/2,ri)).lineTo(*P(-t/2,H_)).lineTo(*P(t/2,H_)).lineTo(*P(t/2,r)).threePointArc(P(t/2+r*(1-q),r*(1-q)),P(t/2+r,0)).lineTo(*P(t/2+r,-ov)).close().extrude(L)
    for R,o,e in ((run0,p0,d),(run1,p1,-d)):
        if R:       # cylinder of radius R above the plate face; it dips 0.4 mm into the face, so the run-out ends at a clean line
            dl=math.sqrt(max(0,2*R*H_-H_*H_)) if H_<R else R; pl=cq.Plane(origin=(o[0],yf,o[1]),xDir=(e[0],0,e[1]),normal=(-e[1],0,e[0])); c=cq.Workplane(pl); sg=1 if pl.yDir.y<0 else -1; a=.25; v=lambda x:R-.4-math.sqrt(R*R-x*x)
            k=k.cut(c.moveTo(-50,sg*v(0)).lineTo(0,sg*v(0)).threePointArc((dl*.55,sg*v(dl*.55)),(dl,sg*v(dl))).lineTo(dl,sg*(H_+40)).lineTo(-50,sg*(H_+40)).close().extrude(300,both=True))
    return k
def scoop(p0,p1,yf,a,m=4.):
    """tool that hollows the free end of a cross plate and its ledges in one sweep: depth a*sqrt(1-(|y|/yf)^m), nearly flat in the middle and running out into the side plate faces at |y| = yf with radius m a^2/(2 yf). p0: free end, towards p1"""
    p0,p1=np.array(p0,float),np.array(p1,float); d=(p1-p0)/np.linalg.norm(p1-p0); b=yf+.4; pl=cq.Plane(origin=(p0[0],0,p0[1]),xDir=(d[0],0,d[1]),normal=(-d[1],0,d[0])); th=np.linspace(-math.pi/2,math.pi/2,25); q=[(a*math.cos(k),b*np.sign(math.sin(k))*abs(math.sin(k))**(2/m)) for k in th]; q[0]=(0.,-b); q[-1]=(0.,b)
    return cq.Workplane(pl).moveTo(-90,-b).lineTo(0,-b).spline(q[1:],includeCurrent=True).lineTo(-90,b).close().extrude(130,both=True)
def fuse(*w):
    o=w[0]
    for x in w[1:]: o=o.union(x)
    return o
mir=lambda w:w.mirror('XZ')
both=lambda w:w.union(mir(w))
mm=lambda p:np.array(p,float)*1e3
def hull(cs,extra=()):
    """outline round circles (centre, R) and points"""
    from scipy.spatial import ConvexHull
    P=np.array([(c[0]+R*math.cos(a),c[1]+R*math.sin(a)) for c,R in cs for a in np.linspace(0,2*math.pi,48,endpoint=False)]+[tuple(e) for e in extra]); return P[ConvexHull(P).vertices]
E_,ST_,LF_=(L1*1e3,0.),tuple(mm(LUG['stick'][0])),tuple(mm(LUG['lift'][1])); TL_,TB_,W_=tuple(mm(LUG['stick'][1])),tuple(mm(LUG['tilt'][0])),(L2*1e3,0.); TR_=tuple(mm(LUG['tilt'][1]))
def at(poly,s): P=np.array(poly,float); return float(np.interp(s,P[:,0],P[:,1]))
# ------------------------------------------------------------------ outlines of the side plates (also used by the finite element models)
def boom_outline():
    b=B; xf,xk=b['x_foot'],b['x_fork']; h=b['flange_t']/2; top=lambda s:at(b['top'],s)+h; bot=lambda s:at(b['bot'],s)-h
    return dict(foot=[[(-60,-180),(240,-200),(330,bot(330)),(420,bot(420)),(xf,bot(xf)),(xf,top(xf)),(430,top(430)),(400,520),(262,560),(128,470),(140,268),(-60,186)],[]],
        web=[(xf,bot(xf)),(xk,bot(xk)),(xk,top(xk)),(1480,top(1480)),(xf,top(xf))],
        fork=[(xk,bot(xk)),(LF_[0],LF_[1]-165),(LF_[0]+95,LF_[1]-150),(E_[0]-20,-b['el_R']),(E_[0]+10,b['el_R']),(2090,top(2090)),(xk,top(xk))])
def boom():
    b=B; o=boom_outline(); y=BY; pl=lambda p,t:prism(p,y-t/2,y+t/2); hf=b['foot_t']/2; hw=b['web_t']/2; hk=b['fork_t']/2; xf,xk=b['x_foot'],b['x_fork']; t=b['flange_t']
    side=fuse(pl(o['foot'][0],b['foot_t']),disc((0,0),b['sh_R'],y-hf,y+hf),disc(ST_,b['st_R'],y-hf,y+hf),pl(o['web'],b['web_t']),pl(o['fork'],b['fork_t']),disc((0,0),b['sh_R']-15,*b['sh_y']),disc(ST_,b['st_R']-10,*b['st_y']),disc(E_,b['el_R'],*b['el_y']),disc(LF_,b['lf_R'],*b['lf_y']))
    w=both(side); od,idd=b['tube']; w=w.union(disc(LF_,od/2,-b['tube_y'],b['tube_y']))
    def fl(poly,x0,x1,yy): 
        P=[(x0,at(poly,x0))]+[p for p in poly if x0<p[0]<x1]+[(x1,at(poly,x1))]; return strip(P,t,-yy,yy)
    for poly,x0,x1 in ((b['top'],430,2090),(b['bot'],330,2180)): w=w.union(fl(poly,x0,xf,y-hf)).union(fl(poly,xf,xk,y-hw)).union(fl(poly,xk,x1,y-hk))
    w=w.union(strip(b['close'],b['close_t'],-(y-hk),y-hk)); dt=b['dia_t']
    w=w.union(strip([(330,-265),(330,250),(430,350)],b['close_t'],-(y-hf),y-hf))
    for x in b['dia']: w=w.union(prism([(x-dt/2,at(b['bot'],x)),(x+dt/2,at(b['bot'],x)),(x+dt/2,at(b['top'],x)),(x-dt/2,at(b['top'],x))],-(y-hw),y-hw).cut(prism([(x-dt,-120),(x+dt,-120),(x+dt,150),(x-dt,150)],-130,130)))
    for p,d in (((0,0),b['sh_hole']),(ST_,b['st_hole']),(E_,b['el_hole']),(LF_,idd)): w=w.cut(disc(p,d/2,-600,600))
    return w
def stick_outline():
    k=K; h=k['flange_t']/2; top=lambda s:at(k['top'],s)+h; bot=lambda s:at(k['bot'],s)-h; x=k['x_node']
    tail=hull([(TL_,k['tail_R']),(TB_,k['tb_R'])],[(-150,-60)]); node=[(-790,-190.5+600*(k['bot'][0][1]+178)/450),(-190,-178-h),(x,bot(x)),(x,top(x)),(-90,top(-90)),TB_,TL_]
    return dict(node=[tail,node],web=[(x,bot(x)),(1010,bot(1010)),(1150,-k['wr_R']+5),(1150,k['wr_R']-5),(1040,top(1040)),(560,top(560)),(x,top(x))])
def stick():
    k=K; o=stick_outline(); y=SY; hn,hw,hc=k['node_t']/2,k['web_t']/2,k['cheek_t']/2; xn,xc=k['x_node'],k['x_cheek']; t=k['flange_t']; pl=lambda p,tt:prism(p,y-tt/2,y+tt/2)
    cheek=pl(o['web'],k['cheek_t']).intersect(cq.Workplane('XY').box(2000,2000,2000,centered=(False,True,True)).translate((xc,0,0)))
    side=fuse(pl(o['node'][0],k['node_t']),pl(o['node'][1],k['node_t']),pl(o['web'],k['web_t']),cheek,disc(TL_,k['tail_R'],*k['tail_y']),disc(TB_,k['tb_R'],*k['tb_y']),disc((0,0),k['el_R'],SY-32,SY+28),disc(W_,k['wr_R'],SY-hc,k['wr_y']))
    w=both(side).union(disc((0,0),k['el_tube'][0]/2,-k['el_y'],k['el_y'])).union(disc(W_,k['wr_tube'][0]/2,-k['wr_y'],k['wr_y'])); r=k['wr_tube'][0]/2-8; tip=lambda a:(W_[0]+r*math.cos(rad(a)),r*math.sin(rad(a)))
    for poly,x0,x1,end in ((k['top'],-90,1040,tip(120)),(k['bot'],-560,1010,tip(240))):
        for a,b,yy in ((x0,xn,y-hn),(xn,xc,y-hw),(xc,x1,y-hc)):
            P=[(a,at(poly,a))]+[p for p in poly if a<p[0]<b]+[(b,at(poly,b))]; f=strip(P,t,-yy,yy); f=f.union(strip([P[-1],end],k['tip_t'],-yy,yy)) if b==x1 else f
            if a==-560: q=[(-700,-yy),*[(x0+k['scoop']*.82*(1-abs(v)**3),v*yy) for v in np.linspace(-1,1,21)],(-700,yy)]; f=f.cut(cq.Workplane('XY',origin=(0,0,-400)).polyline(q).close().extrude(900))      # .82: slope of that plate, seen in plan
            w=w.union(f)
    w=w.union(strip(k['rear'],k['close_t'],-(y-hn),y-hn))           # closing plate behind the elbow tube
    w=w.union(prism([(560-8,-178),(560+8,-178),(560+8,262),(560-8,262)],-(y-hw),y-hw).cut(prism([(500,-70),(620,-70),(620,150),(500,150)],-90,90)))
    for p,d in ((TL_,k['tail_hole']),(TB_,k['tb_hole']),((0,0),k['el_tube'][1]),(W_,k['wr_tube'][1])): w=w.cut(disc(p,d/2,-400,400))
    return w
def hitch_outline():
    h=Hh; return hull([((0,0),h['wr_R']),(TR_,h['ti_R'])],[(255,-250),(255,450),(h['low'][1][0],h['low'][1][1]-h['low_t']/2)])
def rpoly(pts,r):
    """polygon with rounded corners, as a wire in the XZ plane"""
    P=[np.array(p,float) for p in pts]; n=len(P); w=None
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; e,f=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b); an=math.acos(np.clip(e@f,-1,1)); l=min(r/math.tan(an/2),.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); rr=l*math.tan(an/2); m=(e+f)/np.linalg.norm(e+f); o=b+m*rr/math.sin(an/2); q=o-m*rr; s,g=b+e*l,b+f*l
        w=(cq.Workplane('XZ').moveTo(*s) if w is None else w.lineTo(*s)).threePointArc(tuple(q),tuple(g))
    return w.close()
def hitch():
    h=Hh; y=HY; s=h['side_t']/2; yf=y-s; yi=yf-h['ledge']; ol=hitch_outline(); side=fuse(prism(ol,yf,y+s),disc((0,0),h['wr_R'],*h['wr_y']),disc(TR_,h['ti_R'],*h['ti_y'])); pk=h['pocket_t']/2
    for y0,y1 in ((yf-1,y-pk),(y+pk,y+s+1)): side=side.cut(rpoly(h['pocket'],h['pocket_r']).extrude(-(y1-y0)).translate((0,y0,0)))
    rf=h['rf']; top,low=h['top'],h['low']
    w=both(side); a,t,hol=h['flange']; cr=None
    for pl,tt,sc in ((top,h['top_t'],h['scoop_top']),(low,h['low_t'],h['scoop_low'])):
        if not tt: continue
        c=both(flare(pl[1],pl[0],tt,yf,yi,rf)).intersect(prism(ol,-y-90,y+90)).union(strip([pl[1],pl[0]],tt,-yi-2,yi+2)); w=w.union(c.cut(scoop(pl[1],pl[0],yf,sc,h['scoop_m'])))
    w=w.union(cq.Workplane('YZ',origin=(300-t,0,EO*1e3)).rect(a,a).circle(hol/2).extrude(t))
    for p,d in (((0,0),h['wr_hole']),(TR_,h['ti_hole'])): w=w.cut(disc(p,d/2,-400,400))
    return w
# ------------------------------------------------------------------ cylinders in their own frame: X from base pin to rod pin
LIMD=LIM or {}
def cylinder(k):
    """barrel (with base eye, holding valves) and rod (with eye at its own origin). Sizes: tube outside 1.22 x bore; closed length = stroke + dead length as in package C (maker to confirm)"""
    c,e=CYL[k],EYE[k]; b=c['bore']; st=LIMD[k]['stroke']*1e3; a0=205 if k=='lift' else e['R']+35; dead=LIMD[k]['pin_min']*1e3-st; Lb=st+dead-a0-e['R']-35; ro=.61*b; pin={'lift':(100,140),'stick':(160,150),'tilt':(140,140)}[k]
    ba=disc((0,0),e['R'],-e['w']/2,e['w']/2,pin[0]).union(prism([(e['R']*.75,-e['R']*.7),(a0+5,-e['R']*.7),(a0+5,e['R']*.7),(e['R']*.75,e['R']*.7)],-e['w']/2,e['w']/2)).union(cyl((a0,0,0),(a0+Lb,0,0),ro))
    v={'lift':((0,1),110,70),'stick':((1,0),120,90),'tilt':((1,0),110,60)}[k]      # holding valve blocks: outboard on lift, on top for the others
    for x0 in (a0+20,a0+Lb-140): 
        bx=cq.Workplane('XY').box(110,v[1],v[1],centered=(False,True,True)); d=ro+v[2]/2-15; ba=ba.union(cq.Workplane('XY').box(110,v[1] if v[0][0] else v[2]+20,v[2]+20 if v[0][0] else v[1],centered=(False,True,True)).translate((x0,v[0][1]*d,v[0][0]*d)))
    rr=c['rod']/2; ba=ba.cut(cyl((a0+25,0,0),(a0+Lb-60,0,0),b/2)).cut(cyl((a0+Lb-61,0,0),(a0+Lb+5,0,0),rr+.5)); ey=disc((0,0),e['R'],-e['w']/2,e['w']/2,pin[1]); rod=ey.union(cyl((-(e['R']*.8),0,0),(-(LIMD[k]['pin_max']*1e3-a0-Lb+60),0,0),rr)); return ba,rod
def pins():
    g=lambda p,d,y0,y1:disc(p,d/2-.5,y0,y1).cut(disc(p,PIN_BORE/2,-900,900)); P=PIN; b=B
    return dict(boom={'elbow pin':g(E_,P['elbow'],-b['el_y'][1]-22,b['el_y'][1]+22),'stick cylinder base pin':g(ST_,P['stickbase'],-b['st_y'][1]-10,b['st_y'][1]+10),'lift pins':both(g(LF_,P['lift'],b['tube_y']-260,520))},
        stick={'tail pin':g(TL_,P['tail'],-K['tail_y'][1]-18,K['tail_y'][1]+18),'tilt base pin':g(TB_,P['tiltbase'],-K['tb_y'][1]-6,K['tb_y'][1]+6)},
        hitch={'wrist load pins':both(g((0,0),P['wrist'],95,Hh['wr_y'][1]+35)),'tilt load pin':g(TR_,P['tiltrod'],-Hh['ti_y'][1]-30,Hh['ti_y'][1]+30)})
def cutter():
    e=EO*1e3; a=LT*1e3; w=cq.Workplane('XY').box(a-300-430,700,700,centered=(False,True,True)).translate((302,0,e)); arm=cq.Workplane('XY').box(460,90,560,centered=(False,True,True)).translate((a-470,0,e)); return w.union(arm).union(disc((a,e),RD*1e3,-DW*500,DW*500))
def guards():      # bolted 12 mm covers over the tilt cylinder rod end and hose side of the stick
    return both(prism([(380,300),(640,300),(640,560),(380,560)],190,202)) 
_C={}
def local():
    """parts that do not change shape, in their link frames"""
    if not _C:
        p=pins(); _C.update(boom=boom(),stick=stick(),hitch=hitch(),cutter=cutter()); [_C.update(v) for v in p.values()]
    return _C
FRAME={'boom':'boom','elbow pin':'boom','stick cylinder base pin':'boom','lift pins':'boom','stick':'stick','tail pin':'stick','tilt base pin':'stick','hitch':'tool','wrist load pins':'tool','tilt load pin':'tool','cutter':'tool'}
def place(w,org,ang,y=0.):
    return (w.val() if isinstance(w,cq.Workplane) else w).moved(cq.Location(V((AX+org[0])*1e3,y,org[1]*1e3),V(0,1,0),-math.degrees(ang)))
_K={}
def parts(q,hose=True):
    g=geo(q); fr=dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); L=local(); o={n:place(L[n],*fr[f]) for n,f in FRAME.items()}
    for k in ('lift','stick','tilt'):
        b,a=g[k]; Ln=length(g,k)*1e3; an=math.atan2(*(a-b)[::-1])
        if k not in _K: _K[k]=cylinder(k)
        ba,rod=_K[k]; n={'lift':'lift cylinder','stick':'stick cylinder','tilt':'tilt cylinder'}[k]; rl=rod.translate((Ln,0,0))
        # visible rod only as long as the stroke needs
        if k=='lift':
            for s,t in ((1,'L'),(-1,'R')): bb,rr=(ba,rl) if s==1 else (mir(ba),mir(rl)); o[f'{n} {t}']=place(bb,b,an,s*440.); o[f'{n[:-9]} rod {t}']=place(rr,b,an,s*440.)
        else: o[n]=place(ba,b,an); o[n[:-9]+' rod']=place(rl,b,an)
    if hose:
        for n,(P,r) in hose_lines(q).items(): o[n]=tube(P,r)
    return o
def hose_lines(q):
    """{name: (points of the hose centre line, mm, world; radius)}: free loops from hoses.py joined by the clamped lengths between them"""
    lp=H.loops(q); P=np.vstack([lp['shoulder'][1],lp['elbow'][1],lp['wrist'][1]]); o={}
    for n,od,y,_ in H.RUN: o[n]=(np.stack([(AX+P[:,0])*1e3,np.full(len(P),y),P[:,1]*1e3],1),od/2)
    return o
def tube(P,r):
    keep=[0]
    for i in range(1,len(P)):
        if np.linalg.norm(P[i]-P[keep[-1]])>45: keep.append(i)
    Q=P[keep]; w=cq.Wire.assembleEdges([cq.Edge.makeSpline([V(*p) for p in Q])]); t=Q[1]-Q[0]
    return cq.Workplane(cq.Plane(tuple(Q[0]),xDir=(0,1,0),normal=tuple(t/np.linalg.norm(t)))).circle(r).sweep(cq.Workplane(obj=w)).val()
# ------------------------------------------------------------------ what the arm must miss: torso and cab turn with it, legs and frame do not
def context():
    b=lambda x0,x1,y0,y1,z0,z1:cq.Workplane('XY').box((x1-x0)*1e3,(y1-y0)*1e3,(z1-z0)*1e3,centered=False).translate((x0*1e3,y0*1e3,z0*1e3)); T={}
    pr=lambda pts,y0,y1:prism([(a*1e3,c*1e3) for a,c in pts],y0*1e3,y1*1e3); px,pz=1.90,3.00; rc=.215; t=.0225
    arc=[(px+rc*math.cos(a),pz+rc*math.sin(a)) for a in np.linspace(-.35,math.pi-.30,13)]; low=[(1.25,2.33),(2.29,2.33),(2.29,2.54),(2.155,2.585),(2.135,2.76)]
    T['torso shoulder cheeks']=both(fuse(pr(low+[(max(a,1.25),c) for a,c in arc]+[(1.25,3.14)],.1945-t,.1945+t),pr(low+[(max(a,1.72),c) for a,c in arc]+[(1.72,2.94),(1.25,2.94)],.4255-t,.4255+t))).cut(disc((1900,3000),80,-600,600)).val()
    T['torso shoulder pins']=both(disc((1900,3000),79.5,165,448)).val()
    T['torso main plates and shelf']=both(fuse(b(-.20,1.63,.2875,.3125,2.33,3.14),b(-.20,1.63,.20,.40,3.14,3.165),b(1.64,2.11,.217,.403,2.7275,2.7525),b(2.095,2.125,.217,.403,2.33,2.7275))).val()
    T['torso lift base']=both(fuse(b(1.64,2.559,.3325,.3675,2.33,2.54),b(1.64,2.559,.5125,.5475,2.33,2.54))).union(b(2.28,2.569,-.35,.35,2.33,2.55)).cut(disc((2440,2410),50,-600,600)).val(); T['lift base pins']=both(disc((2440,2410),49.5,310,570)).val()
    T['torso cab beams']=fuse(b(1.365,1.665,-.4255,1.85,2.40,2.95),b(-.075,.225,-.4255,1.85,2.40,2.95)).val()
    T['cab']=b(0.0,1.75,.45,1.85,3.05,4.80).val()                                             # package D: x 0.05-1.75; package A set it 50 mm back: the union of both
    T['rake post']=b(1.665,2.29,-1.35,-.45,2.30,2.74).union(cyl((2100,-1150,2300),(2100,-1150,3050),130)).val()
    # parked rake arm (review D's reading of package C): swung 20 deg outwards, boom 3.2 m, stick 3.0 m, blade at z 3.2, reach 2.5 m
    c,s=math.cos(rad(-20)),math.sin(rad(-20)); R,hh=2.5,.95; Dd=math.hypot(R,hh); a=math.atan2(hh,R)+math.acos((3.2**2+Dd**2-9)/(2*3.2*Dd)); P=lambda r,z:(2100+r*c*1e3,-1150+r*s*1e3,z*1e3); e=(3.2*math.cos(a),2.70+3.2*math.sin(a))
    def beam(p,q_,w,h): p,q_=np.array(p),np.array(q_); L=np.linalg.norm(q_-p); return cq.Workplane(cq.Plane(tuple(p),xDir=(-s,c,0),normal=tuple((q_-p)/L))).rect(w,h).extrude(L)
    T['rake arm parked']=fuse(beam(P(0,2.70),P(*e),400,500),beam(P(*e),P(R,3.65),340,420)).val()
    F={'hip frame':fuse(b(-5.55,4.85,-1.05,1.05,1.27,2.13),b(4.0,4.975,1.05,1.85,1.27,2.13),b(4.0,4.975,-1.85,-1.05,1.27,2.13)).val()}
    import arm_legs
    for n,cs in arm_legs.legs().items(): F[n]=fuse(*[cyl(np.array(p)*1e3,np.array(q_)*1e3,r*1e3) for p,q_,r in cs]).val()
    return T,F
if __name__=='__main__':
    q=POSES['reach']; L=local(); m={}
    for n in ('boom','stick','hitch'): v=L[n].val(); c=v.Center(); m[n]=dict(kg=round(v.Volume()*RHO*1e-9,1),cg=[round(c.x/1e3,3),round(c.z/1e3,3)]); print(n,m[n],'solids',len(L[n].solids().vals()))
    pk={n:L[n].val().Volume()*RHO*1e-9 for n in FRAME if 'pin' in n}; print({k:round(v) for k,v in pk.items()})
    ck={}
    for k in CYL: ba,r=cylinder(k); st=LIM[k]['stroke']*1e3; b,ro=CYL[k]['bore'],CYL[k]['rod']; tub=math.pi/4*((1.22*b)**2-b*b)*(st+200); rodm=math.pi/4*ro*ro*(st+350); ck[k]=round((tub+rodm+.5*(1.22*b)**3)*RHO*1e-9)
    print('cylinders kg each (package C rule)',ck)
    add=lambda a,ns:[(L[n].val().Volume()*RHO*1e-9,L[n].val().Center()) for n in ns]
    for body,ns in (('boom',('elbow pin','stick cylinder base pin','lift pins')),('stick',('tail pin','tilt base pin')),('hitch',('wrist load pins','tilt load pin'))):
        it=[(m[body]['kg'],m[body]['cg'])]+[(w,(c.x/1e3,c.z/1e3)) for w,c in add(body,ns)]; W=sum(a for a,_ in it); m[body]=dict(steel=m[body]['kg'],kg=round(W+{'boom':25,'stick':25,'hitch':15}[body]),cg=[round(sum(a*c[i] for a,c in it)/W,3) for i in (0,1)])      # bushes, thrust washers, keepers, stop pads (hand weight)
    m.update(cutter=dict(kg=3650,cg=[LT-.75,EO]),lift=dict(kg=ck['lift']),stickcyl=dict(kg=ck['stick']),tiltcyl=dict(kg=ck['tilt']),hoses=dict(kg=250,cg=[1.45,.30]),guards=dict(kg=60,cg=[.5,.35]))
    json.dump(m,open(HERE/'masses.json','w'),indent=1)
    if 'step' in sys.argv:
        for k,f in (('low','layout_toe.step'),('r5.32 z6.0','layout_crest.step')):
            a=cq.Assembly(name='cutting arm '+k); [a.add(cq.Workplane(obj=s),name=n.replace(' ','_')) for n,s in parts(POSES[k]).items()]; a.save(str(HERE/f))
    print('assemblies: boom',m['boom']['kg']+2*ck['lift']+250,'of 4200; stick',m['stick']['kg']+ck['stick']+ck['tilt']+60,'of 3000; hitch',m['hitch']['kg'],'of 650')
