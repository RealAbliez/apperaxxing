"""Frame bay with both pairs of yaw brackets, shell model of 2.7 m of the spine. Axes X along the machine, Y outboard (left leg positive), Z up from the hip-pin level.
Half model with mirror and anti-mirror runs. Rear end fixed, front end loaded with the section forces of the whole machine. Bush housings rigid, radial force at z +/-0.36, thrust at the upper housing. Run: python fe_bay.py [mesh mm]"""
import sys,time; from fe import *; from design import *; import loads as lo; from report_fe import *; import report_fe as rf
from legforce import f,C
KIND=next((k for k in ('L1','L2') if k in sys.argv),'std'); FRAME='frame' in sys.argv      # package A's bottom frame at x 1.00: this package asks for it to go, see report
U=1e5; ZK=CO['zking']; B=BY
def plates_of(kind):
    """this package's plates plus package A's plates that stand round stations L1 and L2, all from A's design.py. L1: end plate with the window for the yaw cylinder. L2: slew ring seat, drum (as flat facets), side gussets, bottom frame and A's 18 mm bulkheads under the ring.
    The catcher wall and lip, the deck inside the ring and the deck stiffeners are left out (cautious)"""
    P=bay_plates(kind); D=A; L=1e3*B['L']; h=1e3*B['zd']; yw=1e3*B['yw']; V=lambda x,y0,y1,z0,z1:[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]; H0=1e3*lo.Hh
    if kind=='L1':
        X=1e3*B['L1']['front']; c=1e3*(B['slotc']-B['slotr']); r=1e3*B['slotr']
        for p in P:
            if p['name'].endswith('deck') or p['name']=='side web': p['pts']=[(min(q[0],X),q[1],q[2]) for q in p['pts']]
            if p['name']=='side web': p['holes']=p['holes'][1:]; p['rings']=p['rings'][1:]; p['cuts']=[[(c,yw,-r),(X+9,yw,-r),(X+9,yw,r),(c,yw,r)]]
        y0,y1,z0,z1=[1e3*q for q in D.FEW]; P.append(dict(name='dummy (A)',t=10.,pts=[(900,500,0),(950,500,0),(950,550,0),(900,550,0)])); P.append(dict(name='end plate (A)',t=1e3*D.FBE,pts=V(X,0,yw,-h,h),cuts=[V(X,y0,yw+9,z0-H0,z1-H0)],zones=[(V(X,-9,1e3*B['L1']['endz'][0],-1e3*B['L1']['endz'][1],1e3*B['L1']['endz'][1]),1e3*B['L1']['endt'])]))
    if kind=='L2':
        s=1e3*C['slew']['axis'][0]-1330.; RD,DZ,DT=1e3*D.DRUM[0],1e3*D.DRUM[1]-H0,1e3*D.DRUM[2]; n=16
        for p in P:
            if p['name']=='upper deck':      # one insert thickness and a polygon for the ring keep the mesh sound; 
                q=lambda x,y:[(-x,y,h),(x,y,h),(x,yw+100,h),(-x,yw+100,h)]; c_=lambda r:[(s+r*math.cos(math.pi*(i-1)/16),r*math.sin(math.pi*(i-1)/16),h) for i in range(19)]
                p['t']=1e3*D.STR; p['cuts']=p.get('cuts',[])+[c_(873.)]; p['zones']=[(q(720.,700.),1e3*B['L2']['edgu']),(q(560.,700.),1e3*B['L2']['insu']),(c_(980.),50.)]
        g=[(s+RD*math.cos(math.pi*i/n),RD*math.sin(math.pi*i/n)) for i in range(n+1)]; w=1e3*D.DWZ-H0
        for i in range(n): (x0,y0),(x1,y1)=g[i],g[i+1]; P.append(dict(name=f'ring drum (A) {i}',t=DT,pts=[(x0,max(y0,0),DZ),(x1,max(y1,0),DZ),(x1,max(y1,0),h),(x0,max(y0,0),h)],cuts=[]))
        zp=1e3*(D.CAT['zs']-D.CAT['ts']/2)-H0; c2_=lambda r,z:[(s+r*math.cos(math.pi*(i-1)/16),r*math.sin(math.pi*(i-1)/16),z) for i in range(19)]
        P.append(dict(name='ring plate (A)',t=1e3*D.CAT['ts'],pts=c2_(873.,zp),cuts=[c2_(1e3*D.CAT['bi'],zp)]))      # frame ring forging: seat 50 mm, step 100 mm, 45 mm ring plate one step lower
        for i in range(n):
            (x0,y0),(x1,y1)=[(s+873*math.cos(math.pi*k/n),max(0.,873*math.sin(math.pi*k/n))) for k in (i,i+1)]; P.append(dict(name=f'seat step (A) {i}',t=100.,pts=[(x0,y0,zp),(x1,y1,zp),(x1,y1,h),(x0,y0,h)],cuts=[]))
        for x in D.GUX: q=1e3*x-1330; P.append(dict(name=f'ring gusset (A) {x}',t=1e3*D.GUT,pts=V(q,1e3*D.GUY,yw,-h,h),cuts=[]))
        for x in (.15,1.85):
            q=1e3*x-1330; a_,b_,c_=[1e3*v for v in D.BHC]; cu=[V(q,-99,a_,b_-H0,c_-H0),V(q,-99,math.sqrt(873**2-(q-s)**2),zp,h+10)]
            if x==.15: y0,y1,z0,z1=[1e3*v for v in D.SCW]; cu.append(V(q,y0,y1,z0-H0,z1-H0))
            P.append(dict(name=f'bulkhead (A) {x}',t=1e3*D.BHR,pts=V(q,0,yw,-h,h),cuts=cu))
        q=1e3*D.BTF[0]-1330; FRAME and P.append(dict(name='bottom frame (A)',t=1e3*D.BTF[2],pts=V(q,0,yw,-h,-h+1e3*D.BTF[1])))
        e=520.
        for p in P:
            if p['name'].startswith('yaw tray') and not p['name'].endswith(('tongue','flange')): p['pts']=[(e if q[0]>400 else q[0],q[1],q[2]) for q in p['pts']]
    return P
def build(sz,name='bay',kind='std',**k):
    """half model, run once symmetric and once antisymmetric about the middle of the spine; the two halves are combined into: left leg alone, right leg alone (seen from the left half), section forces"""
    P=plates_of(kind); m=Model(P,2.*sz,refine=[((0,1e3*B['yw'],s*330.),420,sz) for s in (1,-1)],**k); rig=[]; ry=1e3*(B['yaw']-math.sqrt(B['eye']**2-B['rib_x']**2)); X=1e3*B['anc_x']; Y=1e3*B['anc_y']; tz=1e3*B['tray_z']
    for s in (1,-1):
        c=lambda z:(0,1e3*B['yaw'],1e3*s*z); n=m.circle(c(B['zd']),1e3*B['eye'])+m.circle(c(B['zi']),1e3*B['eye'])+m.where(lambda x:abs(x[1]-ry)<.5 and abs(abs(x[0])-1e3*B['rib_x'])<.5 and s*x[2]>1e3*B['zi']-1); rig.append((sorted(set(n)),c(ZK)))
    for x in (-1,1): rig.append((m.circle((x*X,Y,tz),45.)+m.circle((x*X,Y,-tz),45.),(x*X,Y,0)))
    L=1e3*B['L']; XF=L if kind!='L1' else 1e3*B['L1']['front']; rig.append((m.where(lambda x:abs(x[0]-XF)<.5) if kind!='L1' else m.where(lambda x:x[0]>890),(XF,0,0))); rear=m.where(lambda x:abs(x[0]+L)<.5); mid=m.where(lambda x:abs(x[1])<.5 and abs(x[0]+L)>1 and abs(x[0]-XF)>1)
    ls=[[(0,'T',1,U)],[(0,'T',2,U)],[(1,'T',1,U)],[(1,'T',2,U)],[(0,'T',3,U)],[(2,'T',2,U)],[(3,'T',2,U)]]; out={}
    for w,bc,gl in (('S',[('N',mid,2,2),('N',mid,4,4),('N',mid,6,6),(4,'T',2,2),(4,'R',1,1),(4,'R',3,3)],[(('T',1),U/2),(('T',3),U/2),(('R',2),5e2*U)]),('A',[('N',mid,1,1),('N',mid,3,3),('N',mid,5,5),(4,'T',1,1),(4,'T',3,3),(4,'R',2,2)],[(('T',2),U/2),(('R',1),5e2*U),(('R',3),5e2*U)])):
        if kind=='L1': bc=[q for q in bc if q[0]!=4]+[(4,'T',1,3),(4,'R',1,3)]
        m.solve(name+w,rig,[('N',rear,1,3)]+bc,ls+[[(4,*a,v)] for a,v in gl]); out[w]={k:getattr(m,k) for k in ('SB','ST2','SM','HB','HT','hB','hT')}
    for k in out['S']:      # order: left leg 7, right leg 7, then Fx, Fy, Fz, Mx, My, Mz at the front section
        s_,a_=out['S'][k],out['A'][k]; setattr(m,k,np.concatenate([(s_[:7]+a_[:7])/2,(s_[:7]-a_[:7])/2,s_[[7]],a_[[7]],s_[[8]],a_[[8]],s_[[9]],a_[[9]]]).astype(np.float32))
    return m
def leg(p,psi=0.):
    """seven load factors of one leg: upper bush x, y, lower bush x, y, thrust, anchor at -x, anchor at +x. psi: leg yaw. A right leg is seen in the mirror, so the same expressions hold"""
    F=p['F']; R=p['foot'][:,0]+CX; z=p['foot'][:,2]; Mr=-z*F[:,1]; Mt=z*F[:,0]-R*F[:,2]; T=R*F[:,1]; Ab=lo.AR(LK['yaw']['bore']/1e3); An=Ab-lo.AR(LK['yaw']['rod']/1e3); s=Ab/(Ab+An); q=T/LKY; f1=np.where(q>0,s*q,(1-s)*q); f2=np.where(q>0,-(1-s)*q,-s*q)
    Sr,Dr=F[:,0]+(f1+f2)*0,Mt/ZK; St,Dt=F[:,1],-Mr/ZK; ur,lr=(Sr+Dr)/2,(Sr-Dr)/2; ut,lt=(St+Dt)/2,(St-Dt)/2; c,s_=math.cos(psi),math.sin(psi); fx=lambda r,t:r*s_-t*c; fy=lambda r,t:r*c+t*s_; N=(f1+f2)/2      # the cylinders pull along y; the bushes return their net force
    return np.stack([fx(ur,ut),fy(ur,ut)+N,fx(lr,lt),fy(lr,lt)+N,F[:,2],-f1,-f2])/U
def machine(kind):
    """whole-machine load sets for each leg station from the gait of params: section force and moment 1.35 m ahead of the station, and the opposite leg at its own load. kind W1: 1.3 x standing legs; W4: a further leg lost, static. 21 deg lean plus 0.05 g, all directions"""
    ms=C['masses']; W=C['max_mass_kg']*9.81; g=W/sum(i['kg'] for i in ms); pos=np.array([i.get('pos_walk',i['pos']) for i in ms],float); w=np.array([i['kg'] for i in ms])*g; cg=(pos*w[:,None]).sum(0)/w.sum(); tn=math.tan(math.radians(lo.LEAN if hasattr(lo,'LEAN') else 21))+.05
    sh=np.array(C['gait']['body_shift_xy_per_phase'],float); up=C['gait']['uphill_shift_m']; out={}
    for ph in range(8):
        for fr in (0,1):
            ft=f.gait_feet(C,ph,fr); ids=list(ft)
            for az in range(0,360,45):
                u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); b=[ft[i]-sh[ph]+up*u for i in ids]; q=cg[:2]+cg[2]*tn*u; G=np.array([tn*u[0],tn*u[1],-1.])
                sets=[(ids,b,1.3)] if kind=='W1' else [([i for j,i in enumerate(ids) if j!=x],[v for j,v in enumerate(b) if j!=x],1.) for x in range(len(ids))]
                for ii,bb,k in sets:
                    if f.margin(bb,q)<=0: continue
                    N=np.array(f.loads(bb,q,W))*k; H=-G[:2]*N[:,None]
                    for st,(l,r) in enumerate((('L1','R1'),('L2','R2'),('L3','R3'),('L4','R4'))):
                        if KIND!='std' and l!=KIND: continue      # the standard bay is judged with the loads of all four stations
                        xs=next(v['foot'][0] for v in C['legs'] if v['id']==l); xc=xs+B['L']; F=np.zeros(3); M=np.zeros(3)
                        for p_,F_ in [(pos[i],w[i]*k*G) for i in range(len(w))]+[(np.array([*bb[j],0.]),np.array([H[j,0],H[j,1],N[j]])) for j in range(len(ii))]:
                            leg_x=p_[0] if F_[2]<0 else next(v['foot'][0] for v in C['legs'] if v['id']==ii[[tuple(x) for x in bb].index(tuple(p_[:2]))]); 
                            if leg_x>xc: F+=F_; M+=np.cross(p_-np.array([xc,0,1.70]),F_)
                        for a,o in ((l,r),(r,l)):      # loaded leg a on the left of the model; mirror if it is a right leg
                            s=1 if a==l else -1; Fm=F*[1,s,1]; Mm=M*[s,1,s]; op=np.zeros(7)
                            if o in ii:
                                j=ii.index(o); nom=np.array(next(v['foot'] for v in C['legs'] if v['id']==o),float); R=abs(bb[j][1])-1.45-CX; pz=lo.pose(np.clip(R,1.0,2.0),0.,N[j],H[j,1]*np.sign(nom[1]),-H[j,0]); op=leg(pz)[:,0]
                            out.setdefault('g',[]).append(np.r_[op,Fm/U,Mm/U]); out.setdefault('N',[]).append(N[ii.index(a)] if a in ii else 0.)
    return np.array(out['g']).T,np.array(out['N'])
def combos(p,kind,scale=1.):
    A=np.concatenate([leg(p,q) for q in np.radians((-35,0,35))],1); A=A[:,lo.hull(A,60)]; g,N=machine(kind); g=g[:,N>.6*N.max()]*scale; k=lo.hull(g,40); g=g[:,k]; return np.concatenate([np.r_[A,np.repeat(g[:,[j]],A.shape[1],1)] for j in range(g.shape[1])],1)
OWN=lambda n:'(A)' not in n
def eyes(m): x,y,z=m.xyz.T; n=m.name_of.astype(str); return (np.char.startswith(n,'bracket')&(np.hypot(x,abs(y)-1e3*B['yaw'])<1e3*B['eyer']))|(abs(x)>600)|(np.char.startswith(n,'yaw tray')&(np.hypot(abs(x)-1e3*B['anc_x'],y-1e3*B['anc_y'])<1e3*B['lugr']))
def run_all(sz,cases=('W1','W4','W4D','leg W4'),fat=True):
    t0=time.time(); m=build(sz,f'bay{sz:g}',KIND); t1=time.time(); CS=lo.cases(); z7=lambda A:np.r_[A,np.zeros((13,A.shape[1]))]; LC={'W1':combos(CS['W1'],'W1'),'W4':combos(CS['W4'],'W4'),'W4D':combos(CS['W4D'],'W4',1.3),'leg W4':z7((lambda A:A[:,lo.hull(A)])(np.concatenate([leg(CS['W4'],q) for q in np.radians((-35,0,35))],1)))}
    rf.CASES={k:k for k in cases}; r=evaluate(m,lambda k:LC[k],'bay',sz,cases=cases,skip=eyes,save=False) if 0 else None; return m,LC,t1-t0
def ev(m,LC,sz,save=True):
    """like report_fe.evaluate, but on ready-made load combinations"""
    n=lambda s:s.rstrip(' -1').rstrip(); names=[n(p['name']) for p in m.p]; m.name_of=np.array(names)[m.pl] if 0 else np.array([p['name'] for p in m.p])[m.pl]; ok=clear(m)&~eyes(m); R=dict(mesh_mm=sz,nodes=len(m.N),plates_kg=round(mass(m)),zones={},hot={}); lab=np.array(names)[m.pl]
    for c,A in LC.items():
        ix,mid,face,arg=m.scan(A,ok); R['zones'][c]={}
        for z in dict.fromkeys(names):
            k=np.where(lab[ix]==z)[0]
            if len(k): i=k[mid[k].argmax()]; j=k[face[k].argmax()]; R['zones'][c][z]=dict(mid=round(float(mid[i]),1),face=round(float(face[j]),1),at=[round(float(v)) for v in m.xyz[ix[i]]],face_at=[round(float(v)) for v in m.xyz[ix[j]]],pose='')
        sel=np.where(abs(m.H['x'][:,0])<600)[0]; v=np.zeros(len(sel))
        for H in (m.hB,m.hT): v=np.maximum(v,abs(H[:,sel].T@A).max(1))
        o=[];seen=set()
        for j in np.argsort(-v)[:3000]:
            k=(names[m.H['plate'][sel[j]]],'+'.join(sorted({n(q) for q in str(m.H['others'][sel[j]]).split('+')})))
            if k in seen: continue
            seen.add(k); o.append(dict(plate=k[0],to=k[1],hot=round(float(v[j]),1),at=[round(float(q)) for q in m.H['x'][sel[j]]]))
            if len(o)>=14: break
        R['hot'][c]=o
    if save:
        import json; fn=HERE/'results_bay.json'; J=json.load(open(fn)) if fn.exists() else {}; J[f'{sz:g} mm'+('' if KIND=='std' else ' '+KIND)]=R; json.dump(J,open(fn,'w'),indent=1)
    return R
def fat_factors(p): return np.r_[leg(p),np.zeros((13,len(p['th'])))]
if __name__=='__main__':
    sz=float(sys.argv[1]) if len(sys.argv)>1 else 50.; m,LC,t=run_all(sz); r=ev(m,LC,sz,'nosave' not in sys.argv); print(f'{sz:g} mm, {len(m.N)} nodes, solve {t:.0f} s, {({k:v.shape[1] for k,v in LC.items()})} load combinations'); show(r); far=abs(m.H['x'][:,0])>600; m.hB[:,far]=0; m.hT[:,far]=0; showf(fatigue(m,fat_factors)); M=masses(m); print({k:round(v) for k,v in M.items()})
