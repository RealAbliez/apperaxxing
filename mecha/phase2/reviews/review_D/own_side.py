"""Review D: sideways response of the arm (slewing), left out of package C's full model. Side share 0.2 of the 50 % swing, harmonics as C. Slew spring torque and lateral moment at the shoulder against static."""
from own_dyn import *
O={}
def side(kh,kv,z,rpm=65,ks=1.):
    r={}
    for k in GRID:
        M,K,JD,G,kc,arm,g=model(POS[k],kh,kv); K=K.copy(); K[6,6]*=ks; e=np.array([0,1.,0]); Fg=JD.T@e; f=np.array([1,2,3])*rpm/60; A=frf(M,K,z,f)@Fg; w=2*math.pi*f
        lev=g['D']-g['S']; Ms=np.array([lev[1]*-1,0,lev[0]])          # moment about shoulder x and z axes from a unit y force: (-dz, 0, dr)
        T=np.abs(K[6,6]*(A[:,6]))/abs(g['D'][0])                       # slew cylinder torque over static torque
        mo=[]
        for i in range(3):
            m=Ms.astype(complex)
            for nm,ma,p,Jp in arm:
                a=-w[i]**2*(Jp@A[i]); q=p-g['S']; m=m-ma*np.array([-q[1]*a[1],0,q[0]*a[1]])
            mo.append(abs(m[2])/abs(Ms[2]))
        fr=modes(M,K)[0]; r[k]=(T,np.array(mo),g['D'][0],fr[:4])
    return r
for lab,a in (('legs 5 MN/m, 8 %',(5e6,14.8e6,.08)),('legs 5, 5 %',(5e6,14.8e6,.05)),('legs 2.5, 5 %',(2.5e6,7.4e6,.05)),('legs 1.1 fore-aft, 5 %',(1.1e6,14.8e6,.05)),('body fixed, 8 %',(1e11,1e11,.08))):
    r=side(*a); T=np.array([v[0] for v in r.values()]); m=np.array([v[1] for v in r.values()]); am=.5*.2*FM/1e3
    pk=[sum(HX[n]*v[0][n-1] for n in (1,2,3))*am*v[2] for v in r.values()]
    O[lab]=dict(slew_torque_amp_max=[round(float(x),2) for x in T.max(0)],lateral_moment_amp_max=[round(float(x),2) for x in m.max(0)],median=[round(float(x),2) for x in np.median(m,0)],slew_torque_peak_kNm=round(max(pk)),body_first_modes_Hz=[round(float(min(v[3][i] for v in r.values())),2) for i in range(4)])
    print(lab,O[lab])
json.dump(O,open(H/'own_side.json','w'),indent=1)
