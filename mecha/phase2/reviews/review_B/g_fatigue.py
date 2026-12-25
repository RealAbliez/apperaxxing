"""Review B, recheck 1: own fatigue sum from the stored unit-load stresses. EN 1993-1-9 class 100 at the structural hot spot, factor 1.35, m 3 then 5, cut-off 1e8, thickness factor above 25 mm.
One closed cycle per step: whole range of the stress over stance AND swing, with the leg turning in yaw, and (bay) with the opposite leg and the spine forces. Own gait: level and 10 deg in diagonal pairs, 25 deg one leg at a time. Run: python g_fatigue.py bay|coxa|tibia file"""
import sys,json,math,numpy as np; from scipy.interpolate import LinearNDInterpolator; import g_loads as L,g_body as Bd; from g_fe import SCR,H
STEPS=675e3; SL={0:(.75,.25),10:(.20,.45),25:(.05,.68)}; K3=[(a*b,x*y) for a,x in((1.05,.6),(1.15,.3),(1.3,.1)) for b,y in((.8,.35),(1.,.35),(1.25,.299),(1.75,.001))]
PAIRS=[('L1','R4'),('L4','R1'),('L2','R3'),('L3','R2')]; ONE=[('L4',),('L3',),('L2',),('L1',),('R4',),('R3',),('R2',),('R1',)]
def cycles(legs,mass=76.5e3,naz=8):
    """yields (weight, leg, rows of (r,z,Fr,Ft,Fz,yaw), rows of 15 body factors) over a full gait cycle"""
    out=[]
    for sl,(w,dz) in SL.items():
        seq=ONE if sl==25 else PAIRS; S=1.0 if sl==25 else 1.1; n=len(seq); t=math.tan(math.radians(sl)); tn=t+.05; tl=math.tan(math.radians(max(0,sl-5)))+.05
        for az in (np.arange(naz)*2*np.pi/naz):
            tr=[]
            for ph in range(n):
                sw=seq[ph]; ids=[i for i in Bd.IDS if i not in sw]
                for fr in(0,.5,1.):
                    off={i:S/2-S*(((ph-k-1)%n)+fr)/(n-1) for k,q in enumerate(seq) for i in q}; tr.append((sw,Bd.state2(ids,off,az,tl,tn,mass*9.81,-.32,.2 if sl else 0.)))
            for leg in legs:
                s=1 if leg[0]=='L' else -1; rows=[]; body=[]
                for sw,st in tr:
                    F,P,sec=st
                    def one(i,mir):
                        f=F.get(i,np.zeros(3)); p=P.get(i)
                        if p is None: return (1.5,1.7,0.,0.,-0.1,0.)      # in the air: unloaded
                        x=p[0]-Bd.NOM[i][0]; y=1.95; R=math.hypot(x,y); psi=-math.atan2(x,y); c,q=math.cos(psi),math.sin(psi); fo=f[1]*(1 if i[0]=='L' else -1); ft=-f[0]      # yaw positive turns r towards t = -X
                        return (R-.45,1.7,fo*c+ft*q,-fo*q+ft*c,f[2],psi)
                    rows.append(one(leg,s)); opp=('R' if s>0 else 'L')+leg[1]; f,m=sec(Bd.NOM[leg][0]+1.35); body.append((one(opp,-s),f*[1,s,1],m*[s,1,s]))
                out.append((w/naz,sl,dz,leg,np.array(rows),body))
    return out
def state2(ids,off,az,tl,tn,W,shift,up):
    S=Bd.state(ids,off,az,tl,W,shift,up)
    F,P,_=S; g=tn/tl; F={i:f*[g,g,1] for i,f in F.items()}; w=Bd.kg*W/Bd.kg.sum(); u=np.array([math.cos(az),math.sin(az)])
    def sec(xc):
        f=np.zeros(3); m=np.zeros(3); c=np.array([xc,0,Bd.HP])
        for p,wi in zip(Bd.pos,w):
            if p[0]>xc: G=wi*np.array([tn*u[0],tn*u[1],-1.]); f+=G; m+=np.cross(p-c,G)
        for i in F:
            if Bd.NOM[i][0]>xc: f+=F[i]; m+=np.cross(np.array([*P[i],0.])-c,F[i])
        return f,m
    return F,P,sec
Bd.state2=state2
def life(G,t,fac,cyc,body=True,yaw=True,cat=100.,ripple=.5,verbose=False):
    """G (points, steps) stress per unit load, t thickness. fac(p,psi,extra)->(steps,rows)"""
    dc=cat/1.35*np.minimum(1,(25./t)**.2); dd=.737*dc; dl=.549*dd; D={}
    def dam(s,n): s=np.maximum(s,1e-6); return np.where(s>dl,n/np.where(s>=dd,2e6*(dc/s)**3,5e6*(dd/s)**5),0.)
    top=np.zeros(len(G)); per={}
    for w,sl,dz,leg,R,b in cyc:
        for d in(-dz,0,dz):
            A=fac(R,b,d,body,yaw); s=G@A; rg=s.max(1)-s.min(1); top=np.maximum(top,rg); x=D.setdefault(leg,np.zeros(len(G)))
            for k,q in K3: a=dam(rg*k,STEPS*w/3*q); x+=a; per[sl]=per.get(sl,0)+a
    C=max(D,key=lambda k:D[k].max()); return D[C],top,C
def cut(G,t,facs,ripple,cat=100.):
    """mining: 0.1 of the cycles at the M1 load, 0.9 at half, one per 10 s; chain ripple of +/-25 % of the half load at 1e8 cycles"""
    dc=cat/1.35*np.minimum(1,(25./t)**.2); dd=.737*dc; dl=.549*dd; dam=lambda s,n:np.where(s>dl,n/np.where(s>=dd,2e6*(dc/np.maximum(s,1e-6))**3,5e6*(dd/np.maximum(s,1e-6))**5),0.)
    LD=json.load(open(H.parents[1]/'loads/loads.json')); M=LD['M1_LC1']; N0=LD['machine']['weight_kN']*1e3/8; Nm,Sm=M['foot_vertical_max']*1e3,M['foot_shear_share_max']*1e3; a=np.arange(24)*np.pi/12; n=LD['fatigue']['cutting_h']*360; b=[]
    for g in(1.,.5): b.append(np.max([abs(G@(facs(1.5,1.7+d,g*Sm*np.cos(a),g*Sm*np.sin(a),N0+g*(Nm-N0))-facs(1.5,1.7+d,0*a,0*a,N0+0*a))).max(1) for d in(-.3,0,.3)],0))
    return dam(b[0],.1*n)+dam(b[1],.9*n),dam(ripple*b[1],1e8),b[1]
class Hot:
    """hot-spot stress (0.4 t and 1.0 t in front of the toe) along given lines; largest of seven directions within 60 deg of the weld normal, both faces"""
    def __init__(s,f): z=np.load(SCR.parent/f'{f}.npz'); s.z={k:z[k] for k in z}
    def line(s,plate,P0,P1,nrm,toe,t,n=9,face=None):
        z=s.z; k=np.where((z['name']==plate)&(abs(z['pt']-t)<.2))[0]; P0,P1,nrm=[np.array(q,float) for q in(P0,P1,nrm)]; e=(P1-P0)/np.linalg.norm(P1-P0); X=z['px'][k]; uv=np.c_[(X-P0)@e,(X-P0)@nrm]; keep=(abs(uv[:,1])<250)&(uv[:,0]>-200)&(uv[:,0]<np.linalg.norm(P1-P0)+200); k,uv=k[keep],uv[keep]; u=np.linspace(0,np.linalg.norm(P1-P0),n); G=[]; x=[]
        for nm in('bot','top'):
            V=np.moveaxis(z[nm][:,k],1,0); I=LinearNDInterpolator(uv,V.reshape(len(k),-1)); q=lambda f:I(np.c_[u,np.full(n,toe+f*t)]).reshape(n,V.shape[1],6); S=1.67*q(.4)-.67*q(1.)
            for a in np.radians((-60,-40,-20,0,20,40,60)): d=math.cos(a)*nrm+math.sin(a)*e; c=np.array([d[0]**2,d[1]**2,d[2]**2,2*d[0]*d[1],2*d[1]*d[2],2*d[0]*d[2]]); G.append(S@c); x+=[(P0+e*v).round().tolist() for v in u]
        G=np.concatenate(G); ok=~np.isnan(G).any(1); return G[ok],np.full(ok.sum(),float(t)),[q for q,o in zip(x,ok) if o]
def main(part,f,mass=76.5):
    H_=Hot(f); O={}
    if part=='bay':
        import g_bay as B; legs=('L3','L4','R3','R4')
        def fac(R,b,d,body,yaw):
            A=np.concatenate([B.legload(L.leg(r[0],r[1]+d,r[2],r[3],max(r[4],0.)),r[5] if yaw else 0.) for r in R],1); E=np.zeros((15,len(R)))
            if body:
                for j,(o,ff,m) in enumerate(b): E[:9,j]=(B.legload(L.leg(o[0],o[1],o[2],o[3],max(o[4],0.)),o[5])[:,0]*np.array([1,-1,1,-1,1,1,-1,1,-1])); E[9:,j]=np.r_[ff,m]/B.U
            return np.r_[A,E]
        fc=lambda r,z,fr,ft,fz:np.r_[B.legload(L.leg(r,z,fr,ft,fz)),np.zeros((15,len(fr)))]
        ln={f'upper rib x {100*s} at the web':('bracket rib upper'+f' {s}',(100*s,1045,313),(100*s,1045,420),(0,1,0),21.,28.) for s in(1,-1)}
        ln|={f'inner plate upper at rib {100*s} side {q}':('bracket inner plate upper',(100*s,1060,306),(100*s,1300,306),(q,0,0),22.5,17.) for s in(1,-1) for q in(1,-1)}
        ln|={'inner plate upper at the web':('bracket inner plate upper',(-330,1045,306),(330,1045,306),(0,1,0),19.,17.),'inner plate lower at the web':('bracket inner plate lower',(-330,1045,-306),(330,1045,-306),(0,1,0),19.,17.),'web below upper inner plate':('side web',(-350,1045,306),(350,1045,306),(0,0,-1),17.,21.,15),'web above upper inner plate':('side web',(-350,1045,306),(350,1045,306),(0,0,1),17.,21.,15),'web above lower inner plate':('side web',(-350,1045,-306),(350,1045,-306),(0,0,1),17.,21.,15),'outer bulkhead at the web, front':('outer bulkhead 1',(462.5,1045,-380),(462.5,1045,380),(0,-1,0),12.,7.),'outer bulkhead at the web, rear':('outer bulkhead -1',(-462.5,1045,-380),(-462.5,1045,380),(0,-1,0),12.,7.),**{f'outer bulkhead {a} above/below yaw tray {b}':(f'outer bulkhead {a}',(a*462.5,264,b*65),(a*462.5,415,b*65),(0,0,b),11.5,7.) for a in(1,-1) for b in(1,-1)},'lower deck at the rear outer bulkhead':('lower deck',(-462.5,700,-425),(-462.5,1000,-425),(-1,0,0),7.,22.)}
        ln|={f'upper rib x {100*s} at the inner plate':(f'bracket rib upper {s}',(100*s,1065,306),(100*s,1330,306),(0,0,1),17.,28.) for s in(1,-1)}
    if part=='coxa':
        import g_coxa as B; legs=('L1','L4','R2')
        fac=lambda R,b,d,body,yaw:np.concatenate([B.fac(L.leg(r[0],r[1]+d,r[2],r[3],max(r[4],0.)),(r[5] if yaw else 0.,)) for r in R],1); fc=lambda r,z,fr,ft,fz:B.fac(L.leg(r,z,fr,ft,fz)); Y=229
        ln={f'side box bottom at the rear wall {s}':(f'side box bottom {s}',(-320,s*240,-263),(-320,s*398,-263),(1,0,0),8.,10.) for s in(1,-1)}|{f'side box bottom at the cheek {s}':(f'side box bottom {s}',(-315,s*229,-263),(40,s*229,-263),(0,s,0),23.,10.) for s in(1,-1)}
        ln|={f'top deck (14) at the cheek {s}':('top deck',(-190,s*229,263),(-8,s*229,263),(0,-s,0),20.5,14.) for s in(1,-1)}|{f'arm plate at the cheek {s}, outside':(f'yaw arm plate 1',(-540,s*229,80),(-300,s*229,80),(0,s,0),19.,19.) for s in(1,-1)}
        ln|={f'front flange c at the cheek {s}':(f'front flange c {s}',(222,s*229,128),(248,s*229,380),(0,s,0),24.5,25.) for s in(1,-1)}
    if part=='tibia':
        import g_tibia as B; legs=('L1','L4','R2'); fac=lambda R,b,d,body,yaw:np.concatenate([B.fac(L.leg(r[0],r[1]+d,r[2],r[3],max(r[4],0.))) for r in R],1); fc=lambda r,z,fr,ft,fz:B.fac(L.leg(r,z,fr,ft,fz)); w0,w1=175,255.5
        ln={f'cheek {s} at the top plate':(f'cheek {s}',(50,180,s*245),(50,250,s*245),(1,0,0),20.,32.) for s in(1,-1)}|{f'cheek {s} at the horn root':(f'cheek {s}',(520,-243,s*241.5),(700,-216,s*241.5),(.1483,.98894,0),20.,32.) for s in(1,-1)}
    cyc=cycles(legs,float(mass)*1e3); print('largest static foot load in the gait, kN',{sl:round(max(r[4][:,4].max() for r in cyc if r[1]==sl)/1e3) for sl in SL})
    for n,a in ln.items():
        try: G,t,x=H_.line(*a)
        except Exception as e: print(n,'skipped',repr(e)[:90]); continue
        if not len(G): print(n,'no points'); continue
        r={}
        for lab,bo,ya in((('leg only, yaw 0',False,False),('leg with yaw',False,True),('all',True,True)) if part=='bay' else (('yaw 0',True,False),('with yaw',True,True))):
            D,top,leg=life(G,t,fac,cyc,bo,ya); i=D.argmax(); r[lab]=(D,top,leg,i)
        q=[cut(G,t,fc,k) for k in(.25,.5)]; tot=lambda D,k:D+q[k][0]+q[k][1]
        o={lab:dict(life_h=round(5000/max(tot(v[0],1).max(),1e-4)),range_top=round(float(v[1][tot(v[0],1).argmax()])),leg=v[2],at=x[int(tot(v[0],1).argmax())]) for lab,v in r.items()}; o['mining damage']=round(float(q[1][0].max()),3); o['ripple damage 0.25 / 0.50 range']=[round(float(q[k][1].max()),3) for k in(0,1)]; O[n]=o
        print(f'{n:44s}',' | '.join(f"{k}: {v['life_h']} h, {v['range_top']} MPa {v['leg']} {v['at']}" if isinstance(v,dict) else f'{k} {v}' for k,v in o.items()),flush=True)
    J=H/'g_fatigue.json'; Q=json.load(open(J)) if J.exists() else {}; Q[f+f' at {float(mass):g} t']=O; json.dump(Q,open(J,'w'),indent=1)
if __name__=='__main__': main(*sys.argv[1:4])
