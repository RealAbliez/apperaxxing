"""Package C (review D, M6): sideways motion of the arm on the slew cylinders while cutting. Rigid body on eight feet (sway, roll, yaw) plus the slewing group turning about x 1.0; slew oil spring; side force at the drum = SIDE x chain force with
the same swing as the cutting force. Finds the modes, the slew torque (10 deg bench + mean side force + swing) against the relief, and what moves the mode. Leg stiffness sideways and fore-aft per foot swept as package D does.
Writes slew_data.json. Run: python slew.py (10 s)"""
import json,math,itertools,numpy as np
import arm as A, slide as SL
G=9.81; MIX=((1,.85),(2,.4),(3,.34)); F0=51.9e3; SIDE=.2; O={}; TH=math.radians(10); LOW,HIGH=147.,245.        # kNm, relief 140 bar +/-10 %
c,_=SL.machine(); IT=[(i['kg'],np.array(i.get('pos_mine',i['pos']),float),bool(i.get('slews')),i['name']) for i in c['masses']]; FE=np.array([[*l['foot'],0.] for l in c['legs']]); AX=np.array([1.,0,0]); OWN=[.8*m for m,*_ in IT]
def kslew(bore=140,rod=90,L=.87,n=2,lug=.65): a=math.pi/4*bore**2*1e-6; b=a-math.pi/4*rod**2*1e-6; return n*1.2e9*(a+b)/(L/2+.05)/1.35*lug**2      # Nm/rad, both sides of each cylinder at mid stroke
K0=kslew()
def system(r,z,ks,kx,ky,kv=14.8e6):
    """mass, stiffness, force vector for a unit side force at the drum (r, z in the arm plane); unknowns y, roll, yaw of the body and slew angle"""
    q=A.ik(r,z,-45.)
    if q is None: q=A.ik(r,z,0.)
    p=A.pts(q); cp={'cutting tool':p['W']+(p['D']-p['W'])*A.CG_T/A.LT,'tool adapter':p['W']+.06*(p['D']-p['W']),'stick with':p['E']+.42*(p['W']-p['E']),'boom with':p['S']+.52*(p['E']-p['S'])}; m_=[]
    for m,x,s,n in IT:
        for k,v in cp.items():
            if n.startswith(k): x=np.array([1+v[0],0.,v[1]])
        m_.append((m,x,s))
    M0=sum(m for m,*_ in m_); cg=sum(m*x for m,x,_ in m_)/M0
    def row(x,s): d=x-cg; return np.array([1.,-d[2],d[0],(x[0]-AX[0]) if s else 0.])       # sideways move of a point per unit y, roll, yaw, slew
    def rx(x,s): d=x-cg; return np.array([0.,0.,-d[1],-(x[1]-AX[1]) if s else 0.])         # fore-aft
    def rz(x): d=x-cg; return np.array([0.,d[1],0.,0.])
    M=np.zeros((4,4)); K=np.zeros((4,4)); arm=[]
    for (m,x,s),i0 in zip(m_,OWN): 
        for v in (row(x,s),rx(x,s),rz(x)): M+=m*np.outer(v,v)
        t=np.array([0,0,1.,1. if s else 0.]); M+=i0*np.outer(t,t); M[1,1]+=i0
    for f in FE: K+=ky*np.outer(row(f,0),row(f,0))+kx*np.outer(rx(f,0),rx(f,0))+kv*np.outer(rz(f),rz(f))
    K[3,3]+=ks; mo=sum(m*(x[0]-1) for m,x,s in m_ if s)            # moment of the slewing group about the slew axis
    myx=sum(m*x[1] for m,x,s in m_ if s); return M,K,row(np.array([1+r,0,z]),1),math.hypot(mo,myx)*G*math.sin(TH)/1e3
def case(r,z,ks=K0,kx=5e6,ky=5e6,ze=.08,sw=.3,rpm=62,side=SIDE,shunt=False,bench=1.):
    M,K,f,gr=system(r,z,ks,kx,ky); Li=np.linalg.inv(np.linalg.cholesky(M)); w2,V=np.linalg.eigh(Li@K@Li.T); P=Li.T@V; am=[]
    D_=M@P@np.diag(2*ze*np.sqrt(w2))@P.T@M
    for k,a in MIX:
        w=2*math.pi*k*rpm/60; kd=ks
        if shunt: wc=1j*w/(2*math.pi*2.1)*math.sqrt(2)*ks; kd=ks*(ks+wc)/(2*ks+wc)      # each cylinder port joined through an orifice to an accumulator as stiff as the oil column, orifice tuned at 2.1 Hz
        Kd=K.astype(complex); Kd[3,3]+=kd-ks; x=np.linalg.solve(Kd-w*w*M+1j*w*D_,f); am.append(abs(kd*x[3])/r)
    T0=side*F0*r/1e3; dyn=sum(a*A_ for (_,a),A_ in zip(MIX,am))*sw*T0; return dict(f=np.sqrt(w2)/2/math.pi,amp=am,grav=gr,mean=T0,dyn=dyn,tot=gr*bench+T0+dyn)
PTS=[(r,z) for r in (4.62,4.8,5.2,5.32) for z in (.6,1.5,3.,4.5,6.) if A.ik(r,z,-45.) is not None or A.ik(r,z,0.) is not None]; LEG=[(kx,ky,z) for kx in (1.1e6,2.5e6,5e6) for ky in (1.5e6,3e6,6e6) for z in (.05,.08)]
def worst(ks=K0,sw=.3,rpm=62,side=SIDE,**k):
    q=[case(r,z,ks,kx,ky,ze,sw,rpm,side,**k) for r,z in PTS for kx,ky,ze in LEG]; b=max(q,key=lambda x:x['tot']); return b,q
if __name__=='__main__':
    print(f'slew oil spring {K0/1e6:.0f} MNm/rad; relief stays shut to {LOW:.0f} kNm, open by {HIGH:.0f}'); b,q=worst(); fs=np.array([x['f'] for x in q]); print('modes, Hz, all poses and leg stiffnesses: '+'; '.join(f'{fs[:,i].min():.2f}-{fs[:,i].max():.2f}' for i in range(4)))
    b2,_=worst(K0*1e3); fl=np.array([x['f'] for x in _]); print('slew locked: '+'; '.join(f'{fl[:,i].min():.2f}-{fl[:,i].max():.2f}' for i in range(3))); O['modes_Hz']=[[round(float(fs[:,i].min()),2),round(float(fs[:,i].max()),2)] for i in range(4)]; O['modes_locked_Hz']=[[round(float(fl[:,i].min()),2),round(float(fl[:,i].max()),2)] for i in range(3)]
    print(f"largest static parts: bench slope {max(x['grav'] for x in q):.0f} kNm, mean side force {max(x['mean'] for x in q):.0f} kNm at side share {SIDE}")
    print('slew torque, kNm, worst of poses, leg stiffness, 5-8 % damping (relief shut to 147)')
    for lab,ks in (('as filed, 140/90 cylinders',K0),('180/110 cylinders',kslew(180,110)),('220/140 cylinders',kslew(220,140)),('slew brake on',K0*1e3)):
        for sd in (.1,.2):
            t={(s_,n):round(worst(ks,s_,n,sd)[0]['tot']) for s_ in (.15,.3,.5) for n in (45,52,58,62,65)}; O[f'{lab}, side share {sd}']={f'{a}, {n} rpm':v for (a,n),v in t.items()}
            print(f'  {lab}, side share {sd}: '+' | '.join(f'{s_:.0%} swing, 45/52/58/62/65 rpm: '+'/'.join(str(t[s_,n]) for n in (45,52,58,62,65)) for s_ in (.15,.3,.5)),flush=True)
    print('as filed cylinders, side share 0.2 unless stated, 62 rpm'); half=dict(bench=math.sin(math.radians(5))/math.sin(TH))
    for lab,kw in (('shunt damper',dict(shunt=True)),('body levelled by 5 deg',half),('shunt damper and body levelled',dict(shunt=True,**half))):
        t=[round(worst(K0,s_,62,sd,**kw)[0]['tot']) for sd in (.1,.2) for s_ in (.15,.3,.5)]; O[lab]=t; print(f'  {lab}: side share 0.1, swing 15/30/50 %: {t[:3]}; side share 0.2: {t[3:]}')
    for sd in (.1,.2):
        t=[]
        for s_ in (.3,.5): t.append(round(max(min(case(r,z,K0,kx,ky,ze,s_,n,sd)['tot'] for n in (55,58,60,62,65)) for r,z in PTS for kx,ky,ze in LEG)))
        O[f'speed tuned 55-65 rpm at every pose, side share {sd}']=t; print(f'  best speed of 55-65 rpm chosen at every pose, side share {sd}: 30/50 % swing {t}')
    b=worst(K0,.3,62)[0]; O['worst_as_filed']=dict(grav=round(b['grav']),mean=round(b['mean']),swing=round(b['dyn']),amp=[round(float(x),1) for x in b['amp']],modes=[round(float(x),2) for x in b['f']]); print('worst case as filed, 30 % swing, 62 rpm:',O['worst_as_filed'])
    json.dump(O,open(A.HERE/'slew_data.json','w'),indent=1)
