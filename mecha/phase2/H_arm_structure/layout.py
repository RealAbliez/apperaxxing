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
def tangent(cs,extra=()):
    """polygon that, together with the round discs cs, gives the exact outline around them: tangent points and the extra corners only"""
    from scipy.spatial import ConvexHull
    n=2880; P=[(c[0]+R*math.cos(a),c[1]+R*math.sin(a),i) for i,(c,R) in enumerate(cs) for a in np.linspace(0,2*math.pi,n,endpoint=False)]+[(*e,-1-j) for j,e in enumerate(extra)]; P=np.array(P); v=P[ConvexHull(P[:,:2]).vertices]; k=len(v); o=[]
    for i in range(k):
        a,b,c=v[i-1],v[i],v[(i+1)%k]
        if b[2]<0 or a[2]!=b[2] or c[2]!=b[2] or np.hypot(*(b[:2]-a[:2]))>9*cs[int(b[2])][1]*2*math.pi/n or np.hypot(*(b[:2]-c[:2]))>9*cs[int(b[2])][1]*2*math.pi/n: o.append(b[:2])
    return np.array(o)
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
def band(poly,t,x0,x1,yy):
    """flange: poly is its middle line, thickness t measured along z, flush with the plate edges"""
    P=[(x0,at(poly,x0))]+[p for p in poly if x0<p[0]<x1]+[(x1,at(poly,x1))]; return prism([(a,b+t/2) for a,b in P]+[(a,b-t/2) for a,b in P[::-1]],-yy,yy)
def bevel(w,x,up,y,h0,h1,L,zz=900):
    """plate |y| = y +/- h0 worked down to +/- h1 over the length L (1 : 4) at its end x; up +1: the plate lies at smaller x"""
    for s in (1,-1): w=w.cut(cq.Workplane('XY',origin=(0,0,-zz)).polyline([(x-up*L,y+s*h0),(x,y+s*h1),(x+up*5,y+s*h1),(x+up*5,y+s*(h0+40)),(x-up*L,y+s*(h0+40))]).close().extrude(2*zz))
    return w
def fade(poly,x1,t,yf,ye,r):
    """root radius carried on along the 1:4 taper of the side plate, so that it runs out into the web instead of ending bluntly at x1"""
    L=4*r+44; w=flare((x1-L,at(poly,x1-L)),(x1+6,at(poly,x1+6)),t,yf,ye,r); return cq.Workplane(obj=w.val().transformGeometry(cq.Matrix([[1,0,0,0],[-.25,1,0,x1/4],[0,0,1,0]])))
def b_neck(): b=B; return (b['neck'],at(b['top'],b['neck'])+b['flange_t']/2)
def boom_plates():
    """foot plate and fork plate outlines with their radii, before bosses; also the place of every radius"""
    b=B; xf,xk=b['x_foot'],b['x_fork']; h=b['flange_t']/2; top=lambda s:at(b['top'],s)+h; bot=lambda s:at(b['bot'],s)-h; xt=b['x_toe']
    foot=[(-60,-170),b['heel'],(b['bot'][1][0],bot(b['bot'][1][0])),(xf,bot(xf)),(xf,top(xf)),b_neck(),(ST_[0]+b['st_R'],560),(262,560),(120,520),b['crotch'],(-60,170)]; fork=tangent([(LF_,b['lf_R']),(E_,b['el_R'])],[(xk,top(xk)),(2090,top(2090)),(xt,bot(xt))]); return foot,fork
def boom():
    b=B; y=BY; hf=b['foot_t']/2; hw=b['web_t']/2; hk=b['fork_t']/2; xf,xk=b['x_foot'],b['x_fork']; t=b['flange_t']; o=boom_outline(); pl=lambda p,tt:prism(p,y-tt/2,y+tt/2); fo,fk=boom_plates(); top=lambda s:at(b['top'],s)+t/2
    foot=fuse(pl(fo,b['foot_t']),disc((0,0),b['sh_R'],y-hf,y+hf),disc(ST_,b['st_R'],y-hf,y+hf)).clean(); foot=round_y(foot,[(b['heel'],b['r_heel']),(b['crotch'],b['r_crotch']),(b_neck(),b['r_neck'])]); inF=both(foot.translate((0,3-b['foot_t'],0))); foot=bevel(foot,xf,1,y,hf,hw,4*(hf-hw))
    bot=lambda s:at(b['bot'],s)-t/2; fork=pl(fk,b['fork_t']).union(pl([(xk,bot(xk)),(b['x_toe'],bot(b['x_toe'])),(b['x_toe'],top(b['x_toe'])),(xk,top(xk))],b['fork_t'])).union(disc(LF_,b['lf_R'],y-hk,y+hk)).union(disc(E_,b['el_R'],y-hk,y+hk)).clean(); fork=round_y(fork,[((b['x_toe'],at(b['bot'],b['x_toe'])-t/2),b['r_toe'])]); inK=both(fork.translate((0,3-b['fork_t'],0))); fork0=fork.translate((0,b['fork_t']-2,0)); fork=bevel(fork,xk,-1,y,hk,hw,4*(hk-hw))
    side=fuse(foot,pl(o['web'],b['web_t']),fork,disc((0,0),b['sh_R']-15,*b['sh_y']),disc(ST_,b['st_R']-b['st_step'],*b['st_y']),disc(E_,b['el_R'],y,b['el_y'][1]),cq.Workplane(cq.Plane(origin=(LF_[0],y+hk-1,LF_[1]),xDir=(1,0,0),normal=(0,1,0))).circle(b['lf_ring'][0]).extrude(b['lf_ring'][1]+1,taper=b['lf_ring'][2]).intersect(fork0) if b['lf_ring'][1] else pl(o['web'],b['web_t'])); od,idd=b['tube']
    ri=b['lf_ring_in']; fork1=fork.translate((0,2-b['fork_t'],0)); side=side if not ri[1] else side.union(cq.Workplane(cq.Plane(origin=(LF_[0],y-hk+1,LF_[1]),xDir=(1,0,0),normal=(0,-1,0))).circle(ri[0]).extrude(ri[1]+1,taper=ri[2]).intersect(fork1))          # raised ring on the inner face round the lift tube
    side=side.union(disc(LF_,b['stub_od']/2,y,b['tube_y'])).union(disc(LF_,od/2,0,y))
    for yy,r_,d_ in ((y-hk-ri[1],b['r_tube_in'],od),(y+hk+b['lf_ring'][1],b['r_tube'],b['stub_od'])):          # inside less: the folded stick passes there; outside the closed lift cylinder
        e=side.edges('%CIRCLE').filter(lambda e:abs(e.radius()-d_/2)<.1 and abs(e.Center().y-yy)<.5); assert e.size()==1,e.size(); side=e.fillet(r_)
    for pts,dp,h_ in ((b['pk_foot'],b['pk_foot_d'],hf),(b['pk_fork'],b['pk_fork_d'],hk)):          # shallow pockets in the unloaded middle of both plates, outer face
        if dp: side=side.cut(rpoly(pts,45.).extrude(-(dp+1)).faces('<Y').edges().fillet(12.).translate((0,y+h_-dp,0)))
    w=both(side)
    cl=[(b['x_heel'],at(b['bot'],b['x_heel'])),(b['x_heel'],b['z_kink']),(b['x_neck'],at(b['top_fl'],b['x_neck']))]; tc=b['close_t']; tu=b['top_t']; tfp=[(x,z+(t-tu)/2) for x,z in b['top_fl']]
    for poly,tt,x0,x1 in ((tfp,tu,b['x_neck']-tc/2,2090),(b['bot'],t,b['x_heel']-tc/2,b['x_bot_end'])): w=w.union(band(poly,tt,x0,x1,y))
    w=w.union(strip(b['close'],tc,-y,y)); dt=b['dia_t']
    e_=(np.array(cl[2])-cl[1])/math.dist(cl[2],cl[1])*150; ring=both(flare((cl[0][0],cl[0][1]-90),cl[1],tc*.96,y-hf,y-hf-b['led_foot'],b['rf_end'],ri=b['rf']).union(flare(cl[1],tuple(np.array(cl[2])+e_),tc*.96,y-hf,y-hf-b['led_foot'],b['rf_end'],ri=b['rf'])).union(flare((b['x_neck']-tc/2,at(tfp,b['x_neck'])),(b['x_foot']-4*(hf-hw)-1,at(tfp,b['x_foot']-4*(hf-hw))),tu*.96,y-hf,y-hf-b['led_foot'],b['rf_fork']))).intersect(inF); w=w.union(strip(cl,tc,-y,y)).union(ring); x0=xk+4*(hk-hw); far=prism([(x0,-600),(3500,-600),(3500,700),(x0,700)],-600,600); fr=both(flare((x0-6,at(b['bot'],x0-6)),(LF_[0]-b['tube'][0]/2+15,at(b['bot'],LF_[0]-b['tube'][0]/2+15)),t*.96,y-hk,y-hk-b['led_fork'],b['rf_fork'])).intersect(inK).intersect(far); w=w.union(fr).union(both(fade(b['bot'],x0,t*.96,y-hk,y-hk-24,b['rf_fork']).union(fade(tfp,x0,tu*.96,y-hk,y-hk-24,b['rf_fork'])).intersect(prism([(x0-140,bot(x0-140)),(x0,bot(x0)),(x0,top(x0)),(x0-140,top(x0-140))],0,y))))
    ct=tuple(map(float,b['close'][0])); cb=tuple(map(float,b['close'][1])); uc=(np.array(cb)-ct)/math.dist(ct,cb); c0=tuple(np.array(ct)-uc*0.); tt_=(2090.+tc/2-1,at(tfp,2090))          # the same root radii on the upper flange and the closing plate where they meet the fork plates
    w=w.union(both(flare((x0-6,at(tfp,x0-6)),tt_,tu*.96,y-hk,y-hk-b['led_fork'],b['rf_fork'],ri=b['rf_fork'])).union(both(flare(c0,cb,tc*.96,y-hk,y-hk-b['led_fork'],b['rf_fork'],ri=b['rf_fork']))).intersect(inK).intersect(far).cut(disc(LF_,b['tube'][0]/2-1,-600,600)))
    for x in b['dia']: w=w.union(prism([(x-dt/2,at(b['bot'],x)),(x+dt/2,at(b['bot'],x)),(x+dt/2,at(b['top'],x)),(x-dt/2,at(b['top'],x))],-y,y).cut(prism([(x-dt,-120),(x+dt,-120),(x+dt,150),(x-dt,150)],-130,130)))
    # machined radius between the lower flange and the round lift tube, both faces
    Rf=b['r_lt']; xs=1980.; m_=(at(b['bot'],xs+1)-at(b['bot'],xs)); u=np.array([1,m_])/math.hypot(1,m_); n0=np.array([-u[1],u[0]]); C_=np.array(LF_,float)
    for sg in (-1,1):
        p0=np.array([xs,at(b['bot'],xs)+sg*t/2]); q0=p0+sg*n0*Rf; v=q0-C_; bb=v@u; cc=v@v-(od/2+Rf)**2; c0_=q0+u*(-bb-math.sqrt(bb*bb-cc)); t1=c0_-sg*n0*Rf; t2=C_+(c0_-C_)*(od/2)/(od/2+Rf); a1=math.atan2(*(t1-c0_)[::-1]); a2=math.atan2(*(t2-c0_)[::-1]); da=(a2-a1+math.pi)%(2*math.pi)-math.pi; am=a1+da/2; mid=c0_+Rf*np.array([math.cos(am),math.sin(am)]); sh=.1*(mid-c0_)/Rf; t1,t2,mid=t1+sh,t2+sh,mid+sh;          # sunk 0.1 mm: no exactly tangent faces for the solid modeller
        in1=t1-sg*n0*12; in2=C_+(t2-C_)*(od/2-20)/(od/2)
        f3=lambda q:(float(q[0]),-float(q[1])); w=w.union(both(cq.Workplane(cq.Plane(origin=(0,0,0),xDir=(1,0,0),normal=(0,1,0))).moveTo(*f3(t1)).threePointArc(f3(mid),f3(t2)).lineTo(*f3(in2)).lineTo(*f3(in1)).close().extrude(y-hk+2)))
    for p,d in (((0,0),b['sh_hole']),(ST_,b['st_hole']),(E_,b['el_hole']),(LF_,idd)): w=w.cut(disc(p,d/2,-600,600))
    return w
def stick_outline():
    k=K; h=k['flange_t']/2; top=lambda s:at(k['top'],s)+h; bot=lambda s:at(k['bot'],s)-h; x=k['x_node']
    tail=hull([(TL_,k['tail_R']),(TB_,k['tb_R'])],[(-150,-60)]); node=[(-790,-190.5+600*(k['bot'][0][1]+178)/450),(-190,-178-h),(x,bot(x)),(x,top(x)),(-90,top(-90)),TB_,TL_]
    return dict(node=[tail,node],web=[(x,bot(x)),*[(p[0],bot(p[0])) for p in k['bot'] if x<p[0]<1040],(1040,bot(1040)),(1150,-k['wr_R']+5),(1150,k['wr_R']-5),(1040,top(1040)),(560,top(560)),(x,top(x))])
def touch(p,c,R,side):
    """tangent point on the circle (c,R) of the line from p; side +1: circle to the right of the line"""
    p,c=np.array(p,float),np.array(c,float); d=c-p; L=np.hypot(*d); a=math.atan2(d[1],d[0])+side*math.asin(R/L); q=p+math.sqrt(L*L-R*R)*np.array([math.cos(a),math.sin(a)]); return tuple(map(float,q))
def stick():
    k=K; o=stick_outline(); y=SY; hn,hw,hc=k['node_t']/2,k['web_t']/2,k['cheek_t']/2; xn,xc=k['x_node'],k['x_cheek']; t=k['flange_t']; pl=lambda p,tt:prism(p,y-tt/2,y+tt/2); top=lambda s:at(k['top'],s)+t/2; bot=lambda s:at(k['bot'],s)-t/2
    R=k['tail_R']; p0=(float(k['bot'][1][0]),k['bot'][1][1]-t/2); sh=(k['x_saddle'],top(k['x_saddle'])); tp=touch(p0,TL_,R,-1 if touch(p0,TL_,R,-1)[0]<touch(p0,TL_,R,1)[0] else 1); ts=max((touch(sh,TB_,k['tb_R'],s) for s in (1,-1)),key=lambda q:q[0])
    node=fuse(pl([tp,p0,(xn,bot(xn)),(xn,top(xn)),sh,ts,TB_,TL_],k['node_t']),pl(tangent([(TL_,R),(TB_,k['tb_R'])]),k['node_t']),disc(TL_,R,y-hn,y+hn),disc(TB_,k['tb_R'],y-hn,y+hn)).clean(); node=round_y(node,[(sh,k['r_saddle']),(p0,k['r_belly'])] if k['r_belly'] else [(sh,k['r_saddle'])])
    inN=both(node.translate((0,3-k['node_t'],0))); node=bevel(node,xn,1,y,hn,hw,4*(hn-hw))
    cheek=bevel(pl(o['web'],k['cheek_t']).intersect(cq.Workplane('XY').box(2000,2000,2000,centered=(False,True,True)).translate((xc,0,0))),xc,-1,y,hc,hw,4*(hc-hw))
    side=fuse(node,pl(o['web'],k['web_t']),cheek,disc(TL_,R,*k['tail_y']),disc(TB_,k['tb_R'],*k['tb_y']),disc((0,0),k['el_R'],SY-32,SY+28),disc(W_,k['wr_R'],SY-hc,k['wr_y'])).union(disc(W_,k['wr_tube'][0]/2,0,k['wr_y'])); e=side.edges('%CIRCLE').filter(lambda e:abs(e.radius()-k['wr_tube'][0]/2)<.1 and abs(e.Center().y-(SY-hc))<.5); assert e.size()==1,e.size(); side=e.fillet(k['r_wr'])
    inC=both(pl(o['web'],k['cheek_t']).translate((0,3-k['cheek_t'],0)))
    w=both(side).union(disc((0,0),k['el_tube'][0]/2,-k['el_y'],k['el_y'])); r=k['wr_tube'][0]/2-k['tip_t']/2; tip=lambda a:(W_[0]+r*math.cos(rad(a)),r*math.sin(rad(a)))
    def tipp(pol,e,s,t=t):          # tip plate: flush with the flange at 1040, thicker towards the wrist tube on the inside
        z=at(pol,1040); d=np.array(e)-[1040,z]; L=np.hypot(*d); n=np.array([-d[1],d[0]])/L*s; e0=np.array(e); return prism([(1040,z+s*t/2),tuple(e0+n*k['tip_t']/2),tuple(e0-n*k['tip_t']/2),(1040,z-s*t/2)],-y,y).union(both(flare((1030,z),tuple(e0),t*.90,y-hc,y-hc-k['tip_ledge']+30,k['rf'])).intersect(inC))
    xs=k['x_scoop']; bf=k['bot_fl']; q0,q1=tuple(map(float,bf[0])),tuple(map(float,bf[1])); x9=xn-4*(hn-hw)-1
    f=both(flare(q0,q1,t*.96,y-hn,y-hn-60,k['rf'])).intersect(inN); tu=k['top_t']; tf=[(x_,z_+(t-tu)/2) for x_,z_ in k['top_fl']]
    w=w.union(band(tf,tu,tf[0][0],1040,y)).union(tipp(tf,tip(97),1,tu)).union(both(flare((tf[0][0],at(tf,tf[0][0])),(x9,at(tf,x9)),tu*.96,y-hn,y-hn-40,k['rf'])).intersect(inN))
    w=w.union(band(bf,t,xs,1040,y).union(f).cut(scoop(q0,q1,y-hn,k['scoop'],k['scoop_m']))).union(tipp(k['bot'],tip(263),-1))
    re=[tuple(map(float,p)) for p in k['rear']]; u_=np.array(re[0])-re[1]; u_/=np.hypot(*u_); w=w.union(strip(re,k['close_t'],-y,y)).union(both(flare(re[1],tuple(np.array(re[0])+60*u_),k['close_t']*.96,y-hn,y-hn-60,k['rf_end'],ri=k['rf'])).intersect(inN))           # closing plate behind the elbow tube
    if k['dia']: w=w.union(fuse(*[prism([(s-8,at(k['bot'],s)),(s+8,at(k['bot'],s)),(s+8,at(tf,s)),(s-8,at(tf,s))],-y,y).cut(prism([(s-60,-90),(s+60,-90),(s+60,110),(s-60,110)],-90,90)) for s in k['dia']]))
    if k['r_tip']:       # radius in the hollow corner between lower flange and wrist boss, over the full width
        P=np.array([1040.,bot(1040)]); p_=[a_ for a_ in k['bot'] if a_[0]<1040][-1]; u1=np.array([p_[0],bot(p_[0])])-P; u1/=np.hypot(*u1); u2=np.array(touch(P,W_,k['wr_R'],-1)); u2=(u2 if u2[1]<0 else np.array(touch(P,W_,k['wr_R'],1)))-P; u2/=np.hypot(*u2); hb=math.acos(u1@u2)/2; T_=k['r_tip']/math.tan(hb); bi=(u1+u2)/np.linalg.norm(u1+u2); c_=P+bi*k['r_tip']/math.sin(hb); m_=c_-bi*k['r_tip']
        a_,b_=P+u1*T_,P+u2*T_; w=w.union(both(cq.Workplane(cq.Plane(origin=(0,-1,0),xDir=(1,0,0),normal=(0,-1,0))).moveTo(a_[0],a_[1]).threePointArc((m_[0],m_[1]),(b_[0],b_[1])).lineTo(b_[0],b_[1]+12).lineTo(P[0],P[1]+12).lineTo(a_[0],a_[1]+12).close().extrude(-(y+hc+1))))
    for p,d in ((TL_,k['tail_hole']),(TB_,k['tb_hole']),((0,0),k['el_tube'][1]),(W_,k['wr_tube'][1])): w=w.cut(disc(p,d/2,-400,400))
    return w
def hitch_corners(): h=Hh; x=300-h['flange'][1]; return [(x,-250),(x,450),(h['low'][1][0],-250.)]
def hitch_outline(): h=Hh; return hull([((0,0),h['wr_R']),(TR_,h['ti_R'])],hitch_corners())
def rpoly(pts,r):
    """polygon with rounded corners, as a wire in the XZ plane"""
    P=[np.array(p,float) for p in pts]; n=len(P); w=None
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; e,f=(a-b)/np.linalg.norm(a-b),(c-b)/np.linalg.norm(c-b); an=math.acos(np.clip(e@f,-1,1)); l=min(r/math.tan(an/2),.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); rr=l*math.tan(an/2); m=(e+f)/np.linalg.norm(e+f); o=b+m*rr/math.sin(an/2); q=o-m*rr; s,g=b+e*l,b+f*l
        w=(cq.Workplane('XZ').moveTo(*s) if w is None else w.lineTo(*s)).threePointArc(tuple(q),tuple(g))
    return w.close()
def tapers(w,x,z0,z1,faces,L,up=1):
    """1 in L/step taper of a thick plate towards a thin one that starts at x: cuts a wedge from each face. faces: (|y| thick face, |y| thin face); up: +1 thick plate lies at smaller x"""
    for a,b in faces: w=w.cut(cq.Workplane('XY',origin=(0,0,z0)).polyline([(x-up*L,a),(x+up*20,a+(b-a)*(1+20/L)),(x+up*20,a+(a-b)),(x-up*L,a+(a-b))]).close().extrude(z1-z0))
    return w
def round_y(w,spots,tol=3.):
    """radii on edges that run along y, picked by place: [((x,z),R)]"""
    for (x,z),R in spots: 
        e=w.edges('|Y').filter(lambda e:math.hypot(e.Center().x-x,e.Center().z-z)<tol); assert e.size()>0,(x,z,R); w=e.fillet(R)
    return w
def hitch():
    h=Hh; ya,yb=h['side_y']; yf=ya; yi=yf-h['ledge']; ol=hitch_outline(); side=fuse(prism(tangent([((0,0),h['wr_R']),(TR_,h['ti_R'])],hitch_corners()),ya,yb),disc(TR_,h['ti_R'],ya,yb),disc((0,0),h['wr_R'],*h['wr_y']),disc(TR_,h['ti_R'],*h['ti_y'])); m=(ya+yb)/2+h['pocket_off']; pk=h['pocket_t']/2
    yp=h['pad_y']; pad=cq.Workplane(cq.Plane(origin=(0,ya+1,0),xDir=(1,0,0),normal=(0,-1,0))).polyline([tuple(map(float,p)) for p in h['pad']]).close().extrude(ya+1-yp,taper=h['pad_taper']).intersect(prism(tangent([((0,0),h['wr_R']),(TR_,h['ti_R'])],hitch_corners()),yp-1,yb)); side=side.union(pad)
    if h['foot_y']>yb: side=side.union(cq.Workplane(cq.Plane(origin=(0,yb-1,0),xDir=(1,0,0),normal=(0,1,0))).polyline([(x,-z) for x,z in h['foot_pad']]).close().extrude(h['foot_y']-yb+1,taper=h['pad_taper']).intersect(prism(tangent([((0,0),h['wr_R']),(TR_,h['ti_R'])],hitch_corners()),ya,h['foot_y']+1)))
    for y0,y1,fl in ((yp-1,m-pk,'>Y'),(m+pk,yb+1,'<Y')): side=side.cut(rpoly(h['pocket'],h['pocket_r']).extrude(-(y1-y0)).faces(fl).edges().fillet(h['pocket_rf']).translate((0,y0,0)))
    side=fuse(side,disc(TR_,h['ti_R'],*h['ti_y'])); rf=h['rf']
    q=tangent([((0,0),h['wr_R']),(TR_,h['ti_R'])],hitch_corners()); q=q[np.argsort(-q[:,1])][:2]; q=q[np.argsort(-q[:,0])]; d=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); n_=np.array([d[1],-d[0]]); n_*=-np.sign(n_[1]); f=lambda x:tuple(q[0]+d*(x-q[0][0])/d[0]+n_*h['top_t']/2)
    top=[f(270.),f(h['top_end'])]           # the top plate lies flush with the edge of the side plates
    w=both(side); a,t,hol=h['flange']
    xe,zb=h['low'][1][0],-250.; t0,t1=h['low_t'],h['low_t_end']; xf=300-t; tk=lambda x:t1+(t0-t1)*(x-xe)/(xf-xe); up=[(270.,zb+tk(270.)-t0/2),(xe,zb+t1-t0/2)]; dn=[(270.,zb+t0/2),(xe,zb+t0/2)]     # low plate: flat underside, thicker towards its free end
    for lines,tt,sc,m_,yf,led in (((top,),h['top_t'],h['scoop_top'],h['scoop_m'],yp,h['ledge']),((dn,up),t0,h['scoop_low'],h['scoop_ml'],ya,h['ledge_low'])):
        yi=ya-led; c=None
        for pl in lines: k=both(flare(pl[1],pl[0],tt,yf,max(yi,0),rf if lines[0] is top else h['rf_low'])).union(strip([pl[1],pl[0]],tt,-yi-2,yi+2)); c=k if c is None else c.union(k)
        c=c.intersect(prism(ol,-HY-90,HY+90)); pl=lines[0]; w=w.union(c.cut(scoop(pl[1],pl[0],yf,sc,m_)))
    w=w.union(cq.Workplane('YZ',origin=(300-t,0,EO*1e3)).rect(a,a).circle(hol/2).extrude(t))
    r=h['r_fl']; xf=300-t; olp=prism(ol,-HY-90,HY+90)          # root radius between side plates and mounting flange, both faces
    for y0,sg,z0,z1 in ((yp,-1,195,h['zc_fl']),(ya,-1,-250,215),(yb,1,-110,600),(h['foot_y'],1,-250,-105)):
        q=math.sqrt(.5); c=cq.Workplane('XY',origin=(0,0,z0)).moveTo(xf+1,y0-sg*1).lineTo(xf-r,y0-sg*1).lineTo(xf-r,y0).threePointArc((xf-r*(1-q),y0+sg*r*(1-q)),(xf,y0+sg*r)).lineTo(xf+1,y0+sg*r).close().extrude(z1-z0); w=w.union(both(c).intersect(olp))
    R=h['rf']; p0,p1=np.array(top[0]),np.array(top[1]); d=(p0-p1)/np.linalg.norm(p0-p1); nn=np.array([d[1],-d[0]]); nn*=-np.sign(nn[1]); lo=p0+nn*(h['top_t']/2+R); xc=xf-R; zc=lo[1]+(xc-lo[0])*d[1]/d[0]; zu=zc+R+14          # top plate to flange, and the ball corner where three radii meet
    blk=prism([(xc,zc),(xf+1,zc),(xf+1,zu),(xc,zu)],-yp-1,yp+1); bal=lambda s:cq.Workplane('XY').sphere(R).translate((xc,s*(yp-R),zc)); w=w.union(blk.cut(disc((xc,zc),R,-(yp-R),yp-R)).cut(bal(1)).cut(bal(-1)).intersect(olp))
    for p,d in (((0,0),h['wr_hole']),(TR_,h['ti_hole'])): w=w.cut(disc(p,d/2,-400,400))
    assert w.val().Solids()[0].isInside(cq.Vector(xf-5,0,zc+R-5),1e-3),'root radius of the top plate lost by the solid modeller'
    return w
# ------------------------------------------------------------------ cylinders in their own frame: X from base pin to rod pin
LIMD=LIM or {}
def cylinder(k):
    """barrel (with base eye, holding valves) and rod (with eye at its own origin). Sizes: tube outside 1.22 x bore; closed length = stroke + dead length as in package C (maker to confirm)"""
    c,e=CYL[k],EYE[k]; b=c['bore']; st=LIMD[k]['stroke']*1e3; a0=205 if k=='lift' else e['R']+35; dead=LIMD[k]['pin_min']*1e3-st; Lb=st+dead-a0-e['R']-(55 if k=='lift' else 35); ro=.61*b; pin={'lift':(100,140),'stick':(160,150),'tilt':(140,150)}[k]
    ba=disc((0,0),e['R'],-e['w']/2,e['w']/2,pin[0]).union(prism([(e['R']*.75,-e['R']*.7),(a0+5,-e['R']*.7),(a0+5,e['R']*.7),(e['R']*.75,e['R']*.7)],-e['w']/2,e['w']/2)).union(cyl((a0,0,0),(a0+Lb,0,0),ro))
    v={'lift':((0,1),110,70),'stick':((1,0),120,90),'tilt':((1,0),110,60)}[k]      # holding valve blocks: outboard on lift, on top for the others
    for x0 in (a0+20,a0+Lb-140): 
        bx=cq.Workplane('XY').box(110,v[1],v[1],centered=(False,True,True)); d=ro+v[2]/2-15; ba=ba.union(cq.Workplane('XY').box(110,v[1] if v[0][0] else v[2]+20,v[2]+20 if v[0][0] else v[1],centered=(False,True,True)).translate((x0,v[0][1]*d,v[0][0]*d)))
    rr=c['rod']/2; ba=ba.cut(cyl((a0+25,0,0),(a0+Lb-60,0,0),b/2)).cut(cyl((a0+Lb-61,0,0),(a0+Lb+5,0,0),rr+.5)); ey=disc((0,0),e['R'],-e['w']/2,e['w']/2,pin[1]); rod=ey.union(cyl((-(e['R']*.8),0,0),(-(LIMD[k]['pin_max']*1e3-a0-Lb+60),0,0),rr)); return ba,rod
def pins():
    g=lambda p,d,y0,y1,bo=PIN_BORE:disc(p,d/2-.5,y0,y1).cut(disc(p,bo/2,-900,900)); P=PIN; b=B
    ye=b['el_y'][1]; ke=KEEP; ring=lambda R,r,a,c:disc(E_,R,a,c).cut(disc(E_,r,a-1,c+1)); rk=P['elbow']/2-ke['groove']
    return dict(boom={'elbow pin':g(E_,P['elbow'],-ye-22,ye+22).cut(both(ring(P['elbow'],rk,ye,ye+ke['t']))),'elbow keepers':both(ring(ke['R'],rk+.5,ye,ye+ke['t'])),'stick cylinder base pin':g(ST_,P['stickbase'],-b['st_y'][1]-10,b['st_y'][1]+10),'lift pins':both(g(LF_,P['lift'],b['lf_seat'][0]+1,520,LI_BORE))},
        stick={'tail pin':g(TL_,P['tail'],-K['tail_y'][1]-18,K['tail_y'][1]+18),'tilt base pin':g(TB_,P['tiltbase'],-K['tb_y'][1]-6,K['tb_y'][1]+6)},
        hitch={'wrist load pin':g((0,0),P['wrist'],-Hh['wr_y'][1]-35,Hh['wr_y'][1]+35,WR_BORE),'tilt load pin':g(TR_,P['tiltrod'],-Hh['ti_y'][1]-30,Hh['ti_y'][1]+30,TI_BORE)})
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
FRAME={'boom':'boom','elbow pin':'boom','elbow keepers':'boom','stick cylinder base pin':'boom','lift pins':'boom','stick':'stick','tail pin':'stick','tilt base pin':'stick','hitch':'tool','wrist load pin':'tool','tilt load pin':'tool','cutter':'tool'}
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
    print('cylinders kg each, solid rods (package C rule)',ck); ck=CYLKG; print('package B final cylinders (D-64), used',ck)
    add=lambda a,ns:[(L[n].val().Volume()*RHO*1e-9,L[n].val().Center()) for n in ns]
    for body,ns in (('boom',('elbow pin','elbow keepers','stick cylinder base pin','lift pins')),('stick',('tail pin','tilt base pin')),('hitch',('wrist load pin','tilt load pin'))):
        it=[(m[body]['kg'],m[body]['cg'])]+[(w,(c.x/1e3,c.z/1e3)) for w,c in add(body,ns)]; W=sum(a for a,_ in it); m[body]=dict(steel=m[body]['kg'],kg=round(W+{'boom':25,'stick':25,'hitch':15}[body]),cg=[round(sum(a*c[i] for a,c in it)/W,3) for i in (0,1)])      # bushes, thrust washers, keepers, stop pads (hand weight)
    m.update(cutter=dict(kg=3650,cg=[LT-.75,EO]),lift=dict(kg=ck['lift']),stickcyl=dict(kg=ck['stick']),tiltcyl=dict(kg=ck['tilt']),hoses=dict(kg=250,cg=[1.45,.30]),guards=dict(kg=60,cg=[.5,.35]))
    json.dump(m,open(HERE/'masses.json','w'),indent=1)
    if 'step' in sys.argv:
        for k,f in (('low','layout_toe.step'),('r5.32 z6.0','layout_crest.step')):
            a=cq.Assembly(name='cutting arm '+k); [a.add(cq.Workplane(obj=s),name=n.replace(' ','_')) for n,s in parts(POSES[k]).items()]; a.save(str(HERE/f))
    print('assemblies: boom',m['boom']['kg']+2*ck['lift']+250,'of 4200; stick',m['stick']['kg']+ck['stick']+ck['tilt']+60,'of 3000; hitch',m['hitch']['kg'],'of 650')
