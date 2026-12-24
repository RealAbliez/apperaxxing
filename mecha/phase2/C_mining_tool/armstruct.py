"""Section forces, stress, fatigue, cylinder mass for the cutting arm. Arm axes: r forward, y left, z up; kN, m, MPa."""
import math,numpy as np
import arm as A
RHO=7850.
def cyl_mass(bore,rod,stroke):
    """tube OD 1.22 x bore, rod, two eyes and glands; reproduces the 180 kg C4 weight-up of a 160/110 x 0.71 cylinder"""
    D,d=bore/1e3,rod/1e3; o=1.22*D; return RHO*(math.pi/4*((o*o-D*D)*(stroke+.20)+d*d*(stroke+.35))+.5*o**3)
def box(b,h,tf,tw):
    a=2*(b*tf+(h-2*tf)*tw); Iy=(b*h**3-(b-2*tw)*(h-2*tf)**3)/12; Iz=(h*b**3-(h-2*tf)*(b-2*tw)**3)/12; Am=(b-tw)*(h-tf)
    return dict(b=b,h=h,tf=tf,tw=tw,A=a,Wy=Iy/(h/2),Wz=Iz/(b/2),Iy=Iy,Iz=Iz,Am=Am,kgm=a*RHO)
def v3(p): return np.array([p[0],0.,p[1]])
def resultant(q,body,s,F,dead=0.,m=None):
    """N (tension +), Vn, Vy, T, My (in plane), Mz (lateral) at distance s along 'boom' (from shoulder) or 'stick' (from elbow); F = (r,y,z) at the drum centre"""
    p=A.pts(q); t1,t2,b=q; F=np.asarray(F,float); a=A.arms(q); W=A.weights(q,m); Dd=v3(p['D']); th=t1 if body=='boom' else t2
    P=v3((A.S if body=='boom' else p['E'])+s*A.u(th)); L=[(F,Dd)]
    inb=lambda n,x:(n in ('stick','tiltcyl','hitch','cutter') or (n in('boom','stickcyl','hoses') and (x-A.S)@A.u(t1)>s)) if body=='boom' else (n in('hitch','cutter') or (n in('stick','tiltcyl') and (x-p['E'])@A.u(t2)>s))
    for n,w,x in W:
        if dead and inb(n,x): L.append((np.array([0,0,-w*dead]),v3(x)))
    # cylinder forces (push +) that balance the joints for this load
    def cf(k,J): 
        lev=p['D']-p[J]; M=lev[0]*F[2]-lev[1]*F[0]+dead*A.dead(q,J,m); return -M/a[k][1]
    def add(k,J,base,lug,base_d,lug_d):
        e=(lug-base)/np.hypot(*(lug-base)); f=cf(k,J)
        if lug_d and not base_d: L.append((v3(e*f),v3(lug)))
        if base_d and not lug_d: L.append((v3(-e*f),v3(base)))
    Bs,Ls=A.stick(t1,t2); Bl,Ll=A.lift(t1); Bt,Lt=A.tilt(t2,b,p['W'])
    if body=='boom':
        add('stick','E',Bs,Ls,(Bs-A.S)@A.u(t1)>s,True); add('lift','S',Bl,Ll,False,A.LIFT['lug'][0]>s)
    else: add('tilt','W',Bt,Lt,A.TILT['base'][0]>s,True); 
    if body=='stick' and s<A.STICK['lug'][0]: raise ValueError
    ax,no,ey=v3(A.u(th)),v3(A.nrm(th)),np.array([0,1.,0]); R=sum(f for f,_ in L); Mo=sum(np.cross(x-P,f) for f,x in L)
    return np.array([R@ax,R@no,R@ey,Mo@ax,Mo@ey,Mo@no])
def matrix(q,body,s,m=None):
    """6x3 influence of the tool force and 6-vector of dead load (weights incl. growth)"""
    d=resultant(q,body,s,(0,0,0),1.,m); return np.stack([resultant(q,body,s,e,0.,m) for e in np.eye(3)],1),d
SG=np.array([(1,1),(1,-1),(-1,1),(-1,-1)])
def stress(X,Fm,dead,kd=1.):
    """worst von Mises at corners for |F|=Fm in any direction; and stress gradient per kN (for fatigue)"""
    K,d=dead; sg=[];ta=[]
    g=[K[0]/X['A']+a*K[4]/X['Wy']+c*K[5]/X['Wz'] for a,c in SG]; s0=[d[0]/X['A']+a*d[4]/X['Wy']+c*d[5]/X['Wz'] for a,c in SG]
    tw=[(K[1]/(2*X['h']*X['tw'])+a*K[3]/(2*X['Am']*X['tw'])) for a in(1,-1)]; td=[(d[1]/(2*X['h']*X['tw'])+a*d[3]/(2*X['Am']*X['tw'])) for a in (1,-1)]
    tf=[(K[2]/(2*X['b']*X['tf'])+a*K[3]/(2*X['Am']*X['tf'])) for a in(1,-1)]
    vm=0
    for gi,si in zip(g,s0):
        for tk,t0 in list(zip(tw,td))+[(t,0.) for t in tf]:
            for ax in (gi,3*tk): 
                e=ax/max(np.linalg.norm(ax),1e-12)*Fm
                for sgn in(1,-1): vm=max(vm,math.sqrt((si*kd+sgn*gi@e)**2+3*(t0*kd+sgn*tk@e)**2)/1e3)
    return vm,max(np.linalg.norm(x) for x in g)/1e3,max(np.linalg.norm(x) for x in tw+tf)/1e3,max(abs(x) for x in s0)/1e3
def corner_grad(X,K):
    """normal-stress gradient (MPa per kN of r, y, z tool force) at the four corners"""
    return np.array([K[0]/X['A']+a*K[4]/X['Wy']+c*K[5]/X['Wz'] for a,c in SG])/1e3
def damage(cat,blocks,gam=1.35):
    """Miner sum, EN 1993-1-9 curve: m=3 to 5e6, m=5 to 1e8, cut-off below. blocks: (range MPa, cycles)"""
    c=cat/gam; D=.737*c; Lc=.549*D; o=0
    for r,n in blocks:
        if r>D: o+=n*(r/c)**3/2e6
        elif r>Lc: o+=n*(r/D)**5/5e6
    return o
def rayleigh(sd,n,k=40):
    """narrow-band response with standard deviation sd: list of (range, cycles)"""
    e=np.linspace(0,5.5,k+1); return [(2*sd*(a+b)/2,n*(math.exp(-a*a/2)-math.exp(-b*b/2))) for a,b in zip(e[:-1],e[1:])]
