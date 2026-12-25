"""One-off roll-over case: ground force on the parked arm (package D), torso locked at zero slew. Plastic deformation allowed, no break and no folding into the cab. Hand calculation with fully plastic sections; the collapse run is roll_fe.py. Writes roll.json. Run: python roll.py"""
import json,math,numpy as np; from design import *; from statics import solve; from layout import boom_outline,at
FY=dict(web=690.,thick=650.,pin=700.,rod=500.)          # MPa: S690QL up to 50 mm and over; pins 34CrNiMo6 +QT, 700 at 100 to 160 mm (sources H-7); rod steel (assumed, TO VERIFY)
b=B; q0=POSES['walking']; TOP=rad(LIM['boom'][1]) if isinstance(LIM,dict) and 'boom' in LIM else rad(78.24); LOW=rad(-2.87)
RL={'push':2*AB('lift')*100*RELIEF['push']['lift'],'pull':2*AR('lift')*100*RELIEF['pull']['lift']}
def sphere(n=400): k=np.arange(n)+.5; p=np.arccos(1-2*k/n); t=math.pi*(1+5**.5)*k; return np.c_[np.cos(t)*np.sin(p),np.sin(t)*np.sin(p),np.cos(p)]
def section(s):
    """plastic capacities of the box at s mm from the shoulder: N, V in the webs, V in the flanges (sideways), in-plane M, sideways M, torsion; kN and m"""
    t=b['foot_t'] if s<b['x_foot'] else b['web_t'] if s<b['x_fork'] else b['fork_t']; f=FY['thick'] if t>50 else FY['web']; h=at(b['top'],s)-at(b['bot'],s); tf=b['flange_t'] if s<2090 else 0.; w=2*BY; Aw=2*t*h; Af=2*tf*(w-t); hm=h-tf
    N=(Aw*f+Af*FY['web'])/1e3; Vw=Aw*f/3**.5/1e3; Vf=Af*FY['web']/3**.5/1e3; My=(2*t*h*h/4*f+Af/2*hm*FY['web'])/1e6; Mz=(Aw/2*w*f+2*tf*w*w/4*FY['web'])/1e6; T=2*w*hm*min(t*f,tf*FY['web'])/3**.5/1e6 if tf else 0
    return dict(h=h,N=N,Vw=Vw,Vf=Vf,My=My,Mz=Mz,T=T)
def sect_use(F,x,q,s,o):
    """use of the plastic section at s (forces from the outer end): linear sum of the moment uses, shear and torsion added by the square"""
    a=q[0]; c=section(s); P=loc(S,a,(s/1e3,(at(b['top'],s)+at(b['bot'],s))/2e3)); L=[(x,F)]
    if s<LUG['lift'][1][0]*1e3: ev=o['lift_e']; L.append((loc(S,a,LUG['lift'][1]),np.array([ev[0],0,ev[1]])*o['lift']))
    f=sum(l[1] for l in L); r=lambda v:np.array([v[0]*math.cos(a)+v[2]*math.sin(a),v[1],-v[0]*math.sin(a)+v[2]*math.cos(a)]); M=np.zeros(3)
    for p,g in L: d=np.array([p[0]-P[0],0,p[1]-P[1]]); M=M+np.cross(r(d),r(g))
    f=r(f); m=abs(f[0])/c['N']+abs(M[1])/c['My']+abs(M[2])/c['Mz']; v=abs(f[2])/c['Vw']+abs(f[1])/max(c['Vf'],1e-9 if s<2090 else c['Vw']*.2)+(abs(M[0])/c['T'] if c['T'] else 0); return math.hypot(m,v)
def pinuse(F,d,y0,y1,i_,u_,fy=FY['pin']):
    c=(y0+y1)/2; M=F*1e3*max(0,(c-i_)*(u_-c)/(u_-i_)-(y1-y0)/8); Mp=fy*(d**3-PIN_BORE**3)/6; V=F*1e3*max(u_-c,c-i_)/(u_-i_); Vp=fy/3**.5*math.pi/4*(d*d-PIN_BORE**2); return math.hypot(M/Mp,V/Vp)
def check(F,where,q,cap=True):
    """F: kN (r,y,z). where: elbow or middle of the boom. cap: lift cylinders give way at their relief pressure while there is stroke"""
    g=geo(q); x=g['E'] if where=='elbow' else loc(S,q[0],(L1/2,0)); o=solve(q,[('stick' if where=='elbow' else 'boom',x,F)],g); lf=o['lift']; free=abs(lf)>(RL['push'] if lf>0 else RL['pull']); R=o['S']['R']; dP=o['S']['dP']; side=max(np.hypot(abs(R[0]/2+k*dP[0]),abs(R[2]/2+k*dP[1])) for k in (1,-1)); Fl=abs(lf)/2
    lug=2*(b['sh_R']-15-b['sh_hole']/2)*(b['sh_y'][1]-b['sh_y'][0])*FY['thick']/1e3; rod=math.pi/4*140**2*FY['rod']/1e3
    # lift stub: the eye force acts at |y| 440 on a pin held in the cross tube to |y| 360
    Mp=FY['pin']*(b['lift_pin']**3-LI_BORE**3)/6; stub=Fl*1e3*(CYL['lift']['y']*1e3-b['lf_seat'][1])/Mp; euler=math.pi**2*2.1e5*math.pi/64*140**4/(length(g,'lift')*1e3)**2/1e3
    u_=dict(section=max(sect_use(F,x,q,s,o) for s in ((250.,590.,620.,1150.,1840.,1860.,2060.) if where=='elbow' else (250.,590.,620.,1150.))),shoulder_boss=side/lug,shoulder_pin=pinuse(side,PIN['shoulder'],*b['sh_y'],194.5,425.5),shoulder_thrust_kN=abs(R[1]))
    return dict(lift_total=lf,free=free,lift_each=Fl,shoulder_side=side,use=u_,lift_use=dict(stub_pin=stub,rod_pull=Fl/rod if lf<0 else 0,buckling=Fl/euler if lf>0 else 0,bar=Fl/(AB('lift') if lf>0 else AR('lift'))/100),R=R,dP=dP,x=x)
def worst(FF,where,q):
    A=[check(f,where,q) for f in FF]; pk=lambda k:max(range(len(A)),key=k); r={}
    for n in ('section','shoulder_boss','shoulder_pin'): i=pk(lambda i:A[i]['use'][n]); r[n]=(round(A[i]['use'][n],2),np.round(FF[i]).tolist())
    i=pk(lambda i:A[i]['shoulder_side']); r['shoulder kN a side']=(round(A[i]['shoulder_side']),np.round(FF[i]).tolist())
    for n,sg in (('push',1),('pull',-1)): i=pk(lambda i:sg*A[i]['lift_total']); r['lift '+n+' if locked, kN each']=(round(A[i]['lift_each']),round(A[i]['lift_use']['bar']),'stub pin %.2f, rod %.2f, buckling %.2f'%(A[i]['lift_use']['stub_pin'],A[i]['lift_use']['rod_pull'],A[i]['lift_use']['buckling']),np.round(FF[i]).tolist())
    return r
if __name__=='__main__':
    out={}; print('relief holds, kN for the pair',RL); D=[r for r in json.load(open(HERE/'roll_loads.json')) if r['at'] and r['part']=='boom']; real=np.array([r['F_kN'] for r in D if np.linalg.norm(r['F_kN'])>50]); real=np.r_[real,real*[1,-1,1]]
    for a,n in ((q0[0],'walking, boom at %.1f deg'%deg(q0[0])),(TOP,'boom against its upper stop, %.1f deg'%deg(TOP)),(rad(30),'boom sunk to 30 deg')):
        q=(a,a+q0[1]-q0[0],a+q0[2]-q0[0])
        for ln,FF,w in (('1.6 MN any direction',1600*sphere(),'elbow'),('1.6 MN any direction',1600*sphere(),'middle'),('forces from the roll runs',real,'elbow')):
            k=f'{n}; {ln}; at the {w}'; out[k]=worst(FF,w,q); print(k); [print('    ',x,y) for x,y in out[k].items()]
    json.dump(out,open(HERE/'roll.json','w'),indent=1,default=float)
