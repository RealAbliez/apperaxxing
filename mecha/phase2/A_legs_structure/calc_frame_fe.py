"""Whole hip frame, shell model: combines the unit results of frame_mesh.py for walking, W4, W4D, M1, M2, uneven ground, lifting and the catcher in a roll-over. Every case balances itself; the small remainder is taken by inertia.
Zones inside a leg bay (within 0.55 m of a leg station in x and beyond |y| 0.50 m) belong to package G: reported, no pass claimed. Run after frame_mesh.py: python calc_frame_fe.py [mesh mm] [load factor]"""
from legforce import *; from design import *; import fe; from fe import vm
SZ=int(sys.argv[1]) if len(sys.argv)>1 else 110; K=float(sys.argv[2]) if len(sys.argv)>2 else 1.; R={}; z=[np.load(fe.SCR/f'frame{SZ}{q}.npz') for q in 'SA']; NM=[[str(n) for n in q['names']] for q in z]; US=[q['S'] for q in z]; ns=[len(n) for n in NM]; ix=[{n:i for i,n in enumerate(q)} for q in NM]
cen=z[0]['cen']; pn=z[0]['pn'][z[0]['pl']]; res=[q['res'] for q in z]; ST4=[l['foot'][0] for l in C['legs'][:4]]; ZK=(2.066,1.334); hK=(ZK[0]-ZK[1])/2; Wt=C['max_mass_kg']*9.81; Mm,cg=f.masses(C,'walk'); lean=math.radians(LEAN)
bay=np.zeros(len(cen),bool)
for s in ST4: bay|=(abs(cen[:,0]/1e3-s)<.55)&(cen[:,1]>500)
bay|=np.array([str(n).startswith(('bracket','continuation','bay','yaw tray')) for n in pn]); mine=~bay&~np.char.startswith(pn.astype(str),'catcher wall')&~np.char.startswith(pn.astype(str),'catcher lip')      # the lip ring itself is judged by the solid model in calc_catcher.py
def say(n,v,lim=None,u='MPa',hi=True,g=False):
    ok='' if lim is None else 'G' if g else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:104s} {v:8.1f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
FEET=np.array([[*l['foot'],0.] for l in C['legs']],float); LM=next(i['kg'] for i in C['masses'] if i['name']=='leg L1')*KM; LC_=np.array([i['pos'] for i in C['masses'] if i['name'].startswith('leg')],float)
def vec(kp,ringF,ringM,g,al=(0,0,0),extra=()):
    """kp: 8 legs x (F3, M3) about the kingpin centre, N and N m. Returns the two coefficient vectors (symmetric, antisymmetric)"""
    a=[np.zeros(ns[0]),np.zeros(ns[1])]
    def leg(q): F,M=q[:3],q[3:]; return np.array([(F[0]+M[1]/hK)/2,(F[1]-M[0]/hK)/2,F[2],(F[0]-M[1]/hK)/2,(F[1]+M[0]/hK)/2,M[2]])/np.array([1e5]*5+[1e5])      # Mz unit is 1e8 N mm = 1e5 N m
    mir=np.array([1,-1,1,-1,1,-1.])
    for i in range(4):
        l,r=leg(kp[i]),leg(np.asarray(kp[i+4])*mir)
        for k,n in enumerate(('upper x','upper y','upper z','lower x','lower y','Mz')): a[0][ix[0][f'L{i} {n}']]+=(l[k]+r[k])/2; a[1][ix[1][f'L{i} {n}']]+=(l[k]-r[k])/2
    for q,n,v in ((0,'ring Fx',ringF[0]),(1,'ring Fy',ringF[1]),(0,'ring Fz',ringF[2]),(1,'ring Mx',ringM[0]),(0,'ring My',ringM[1]),(1,'ring Mz',ringM[2])): a[q][ix[q][n]]+=v/1e5
    for q,n,v in ((0,'g x',g[0]),(1,'g y',g[1]),(0,'g z',g[2]),(1,'alpha x',al[0]),(0,'alpha y',al[1]),(1,'alpha z',al[2])): a[q][ix[q][n]]+=v
    for q,n,v in extra: a[q][ix[q][n]]+=v
    return a
def total(a): s,t=2*a[0]@res[0],2*a[1]@res[1]; return np.array([s[0],t[1],s[2],t[3]/1e3,s[4]/1e3,t[5]/1e3])      # about the origin on the ground, N and N m
YWF=(FW-FTW_)/2*1e3
KP=np.array([[l['foot'][0],math.copysign(1.45,l['foot'][1]),1.70] for l in C['legs']])
def legw(a0,al): return np.array([(lambda F,r: np.r_[F,np.cross(r,F)])(LM*(np.array(a0)+np.cross(al,LC_[i]-[0,0,1.7])),LC_[i]-KP[i]) for i in range(8)])
def relief(a,torso=None):
    """adds the rigid acceleration that balances what is left. torso: (mass, cog) moving with the frame, or None"""
    B=[]
    for k in range(6):
        e=np.eye(6)[k]; g,al=e[:3]*9.81,e[3:]; rF=rM=np.zeros(3)
        if torso: c_=np.array(torso[1]); rF=torso[0]*(g+np.cross(al,c_-[0,0,1.7])); rM=np.cross(c_-[1.,0,2.135],rF)
        B.append(vec(legw(g,al),rF,rM,g/9.81,al))
    x=np.linalg.solve(np.array([total(b) for b in B]).T,-total(a)); return [a[q]+sum(x[k]*B[k][q] for k in range(6)) for q in (0,1)],x
BAYS={}
def case(lab,sup,L,g,fac=1.,pose_='walk',tool=None,psi=0.,key=None):
    """sup: {leg index: foot xyz}, L vertical loads N, g gravity direction, fac dynamic factor"""
    g=np.array(g,float); A=np.array([1.,0,0]); F=np.zeros(3); M=np.zeros(3); c0=np.array([1.,0,2.135]); ct,st=math.cos(psi),math.sin(psi)
    for i in C['masses']:
        if not i.get('slews'): continue
        p=np.array(i.get('pos_'+pose_,i['pos']),float)-A; p=A+np.array([p[0]*ct-p[1]*st,p[0]*st+p[1]*ct,p[2]]); w=i['kg']*KM*9.81*fac*g; F+=w; M+=np.cross(p-c0,w)
    if tool: F=F+np.array(tool[1]); M=M+np.cross(np.array(tool[0])-c0,tool[1])
    H_=-(Wt*fac*g+(np.array(tool[1]) if tool else 0)); L=np.array(L); ids=list(sup); fr_=np.stack([H_[0]*L/L.sum(),H_[1]*L/L.sum(),L],1); P_=np.array([sup[i] for i in ids]); d=P_[:,:2]-P_[:,:2].mean(0)
    kp=legw(9.81*fac*g,(0,0,0)); a=vec(kp,F,M,fac*g)
    def addfeet(fr): k=np.zeros((8,6)); [k.__setitem__(i,np.r_[f_,np.cross(p-KP[i],f_)]) for i,f_,p in zip(ids,fr,P_)]; return k
    t=total([a[q]+vec(addfeet(fr_),np.zeros(3),np.zeros(3),np.zeros(3))[q] for q in (0,1)]); rot=-t[5]/(d**2).sum()*np.stack([-d[:,1],d[:,0],0*d[:,0]],1); k=addfeet(fr_+rot); b=vec(k,np.zeros(3),np.zeros(3),np.zeros(3)); a=[a[q]+b[q] for q in (0,1)]
    t=total(a); a,x=relief(a,(sum(i['kg'] for i in C['masses'] if i.get('slews'))*KM,[1.6,0,3.6])); q=k+kp; up=np.stack([(q[:,0]+q[:,4]/hK)/2,(q[:,1]-q[:,3]/hK)/2],1); lo=np.stack([(q[:,0]-q[:,4]/hK)/2,(q[:,1]+q[:,3]/hK)/2],1)
    for i in range(8):
        n='L'+str(i%4+1); o=BAYS.setdefault(lab,{}).setdefault(n,dict(upper_kN=0,lower_kN=0,pull_out_kN=0,push_in_kN=0,vertical_kN=0,yaw_kNm=0)); s=math.copysign(1,KP[i][1]); r=(np.hypot(*up[i]),np.hypot(*lo[i])); o['upper_kN']=max(o['upper_kN'],r[0]/1e3*K); o['lower_kN']=max(o['lower_kN'],r[1]/1e3*K); o['pull_out_kN']=max(o['pull_out_kN'],s*up[i][1]/1e3*K,s*lo[i][1]/1e3*K); o['push_in_kN']=max(o['push_in_kN'],-s*up[i][1]/1e3*K,-s*lo[i][1]/1e3*K); o['vertical_kN']=max(o['vertical_kN'],abs(q[i,2])/1e3*K); o['yaw_kNm']=max(o['yaw_kNm'],abs(q[i,5])/1e3*K)
    CASE.setdefault(lab,[]).append((a[0]*K,a[1]*K,abs(x[:3]).max())); KEY.setdefault(lab,[]).append(key)
CASE={}; KEY={}
def gait(cl,deg,up,facs,labs):
    sh=np.array(cl['gait']['body_shift_xy_per_phase'],float); tn=math.tan(math.radians(deg))+.05; I={l['id']:k for k,l in enumerate(C['legs'])}
    for ph in range(len(sh)):
        for fr in (0,.5,1):
            ft=f.gait_feet(cl,ph,fr); ids=list(ft)
            for az in range(0,360,45):
                u=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); g=(tn*u[0],tn*u[1],-1.); b={I[i]:np.r_[ft[i]-sh[ph]+up*u,0.] for i in ids}; q=cg[:2]+cg[2]*tn*u; pts=[v[:2] for v in b.values()]
                if f.margin(pts,q)>0: case(labs[0],b,f.loads(pts,q,Wt)*facs[0],g,facs[0],key=az)
                if len(labs)>1 and fr!=.5:
                    for k in b:
                        bb={j:v for j,v in b.items() if j!=k}; pp=[v[:2] for v in bb.values()]
                        if f.margin(pp,q)>0: case(labs[1],bb,f.loads(pp,q,Wt),g)
def peak(cs,right=(0,1)):
    """largest mid-plane and face stress of every element over the cases"""
    Y=[US[q].reshape(ns[q],-1) for q in (0,1)]; mid=np.zeros(len(cen)); face=np.zeros(len(cen)); km=np.zeros(len(cen),int); kf=np.zeros(len(cen),int)
    for sg in (1,-1):
        for i in range(0,len(cs),40):
            c=cs[i:i+40]; s=(np.array([a[0] for a in c],np.float32)@Y[0]+sg*np.array([a[1] for a in c],np.float32)@Y[1]).reshape(len(c),len(cen),4,3,6); v=vm(s); m=v[:,:,:,1].max(2); w=v[:,:,:,[0,2]].max((2,3)); j=m.argmax(0); mm=m.max(0); t=mm>mid; mid[t]=mm[t]; km[t]=i+j[t]; j=w.argmax(0); mm=w.max(0); t=mm>face; face[t]=mm[t]; kf[t]=i+j[t]
    return mid,face,km,kf
def show(lab,cs,lim,limf,groups=True):
    mid,face,km,kf=peak(cs); tabs={}
    for own,tag in ((mine,'A'),(bay,'G bay, for information')):
        o=[]
        for n in sorted(set(pn[own])):
            e=np.nonzero((pn==n)&own)[0]; g=n.split(' ')[0]+(' '+n.split(' ')[1] if not n.startswith(('bulkhead','continuation')) and ' ' in n else ''); o.append((mid[e].max(),face[e].max(),n,cen[e[mid[e].argmax()]],cen[e[face[e].argmax()]]))
        o.sort(key=lambda x:-x[0]); 
        if own is mine:
            say(f'{lab}: mid-plane, worst in {o[0][2]}',o[0][0],lim); q=max(o,key=lambda x:x[1]); say(f'{lab}: plate face (membrane + bending), worst in {q[2]}',q[1],limf); print('     mid / face by plate:',' | '.join(f'{x[2]} {x[0]:.0f}/{x[1]:.0f}' for x in o[:9])); print(f'     at {np.round(o[0][3]).astype(int).tolist()} and {np.round(q[4]).astype(int).tolist()} mm; {len(cs)} cases; largest left-over acceleration {max(c[2] for c in cs):.4f} g')
        else: print('     G bays, not judged here:',' | '.join(f'{x[2]} {x[0]:.0f}/{x[1]:.0f}' for x in o[:5]))
    return mid,face
if __name__=='__main__':
    print(f'== hip frame shell model, {len(cen)} elements a half, mesh {SZ} mm, load factor {K}; loads at {C["max_mass_kg"]} kg, power equipment at 7 000 kg'); CL=dict(C); CL['gait']=dict(C['gait'],phases=C['gait_level']['pairs'],body_shift_xy_per_phase=C['gait']['body_shift_xy_per_phase'][:4])
    gait(C,LEAN,C['gait']['uphill_shift_m'],(1.3,),('W1 walking, 25 deg slope at 21 deg lean, x 1.3','W4 one more leg lost, 21 deg lean, static')); gait(CL,10,0.,(1.3,),('level gait, six feet, 10 deg lean, x 1.3','level gait, five feet, 10 deg lean, static'))
    gait(CL,0,0.,(1.3,),('level gait, six feet, level ground, x 1.3',)); I={l['id']:k for k,l in enumerate(C['legs'])}
    for lab,ids in (('uneven ground: L1, L2, R3, R4 only',('L1','L2','R3','R4')),('uneven ground: four corner feet only',('L1','L4','R1','R4')),('uneven ground: middle four feet only',('L2','L3','R2','R3'))):
        b={I[i]:FEET[I[i]] for i in ids}; p=[v[:2] for v in b.values()]; case(lab,b,np.linalg.lstsq(np.array([[1]*4,[q[0] for q in p],[q[1] for q in p]]),Wt*np.array([1,cg[0],cg[1]]),rcond=None)[0],(0,0,-1.))
    t=C['tool']; FA_=[q[:2] for q in FEET]
    for lab,F0 in (('M2 stall',LD['M2_LC2']['tool_force_resultant_incl_1.25']),('accidental tool force 200 kN',200.)):
        for cn,p in t['cut_points'].items():
            p=np.array(p,float); psi=f.heading(C,p); cs=f.cog_slewed(C,psi)
            for k,Fv in f.tool_forces(t,np.array([-1.,0,0]),F0*1e3,1.,'any'):
                if k[0]%45 or k[1]%45: continue
                N=Wt-Fv[2]; Mo=np.cross(cs,[0,0,-Wt])+np.cross(p,Fv); q=np.array([Mo[1],-Mo[0]])/N
                if f.margin(FA_,q)>0: case(lab,dict(enumerate(FEET)),f.loads(FA_,q,N),(0,0,-1.),pose_='mine',tool=(p,Fv),psi=psi)
    # lift on four eyes, 1.5, all four and the worst diagonal pair rule (two carry everything): legs hanging
    sl=sum(i['kg'] for i in C['masses'] if i.get('slews'))*KM
    kp=legw((0,0,-9.81*1.5),(0,0,0)); F=np.zeros(3); M=np.zeros(3)
    for i in C['masses']:
        if i.get('slews'): w=i['kg']*KM*9.81*1.5*np.array([0,0,-1.]); F+=w; M+=np.cross(np.array(i.get('pos_walk',i['pos']))-[1,0,2.135],w)
    T=Wt*1.5; af=(cg[0]+3.4)/6.8; a=vec(kp,F,M,(0,0,-1.5),extra=((0,'eye front',T*af/2/1e5),(0,'eye rear',T*(1-af)/2/1e5))); a,x=relief(a); CASE['lifting on four eyes, x 1.5']=[(a[0]*K,a[1]*K,abs(x[:3]).max())]; print('lift: front eyes',round(T*af/2e3),'kN each, rear',round(T*(1-af)/2e3))
    CC=json.load(open(H/'results_catcher.json'))['cases']; k0=next(iter(CC)); fo=1.2
    for lab,ex in (('roll-over through the catcher, sideways',((0,'catch along y, even part',fo),(1,'catch along y, odd part',fo))),('roll-over through the catcher, sideways, other side',((0,'catch along y, even part',fo),(1,'catch along y, odd part',-fo))),('roll-over through the catcher, lengthways',((0,'catch along x',fo),))):
        a=vec(np.zeros((8,6)),np.zeros(3),np.zeros(3),(0,0,-1.),extra=ex); a=[a[q]+vec(legw((0,0,-9.81),(0,0,0)),np.zeros(3),np.zeros(3),np.zeros(3))[q] for q in (0,1)]; a,x=relief(a); CASE[lab]=[(a[0],a[1],0.)]; print(f'{lab}: {k0} x 1.2; the frame, its load and the legs are accelerated {np.round(x[:3],2).tolist()} g, {np.round(x[3:],1).tolist()} rad/s2')
    print(); 
    for lab,cs in CASE.items():
        roll=lab.startswith('roll'); acc=lab.startswith('accid'); show(lab,cs,650. if roll else 650/1.21 if acc else 180.,650. if roll else 650/1.21 if acc else 180.)
        if lab.startswith('W4'): s_=N4D/N4; cw=[(a*s_,b*s_,c) for a,b,c in cs]; show("W4D sudden loss, 1.3 x the static case, once",cw,650/1.21,650/1.21)
    # stiffness: twist between end stations in the torsion case; seat flatness under dead load
    U=[q['U'] for q in z]; a=CASE['uneven ground: L1, L2, R3, R4 only'][0]; X=z[0]['X']; used=np.unique(z[0]['E']); u=np.tensordot(a[0],U[0],1)+np.tensordot(a[1],U[1],1); ua=np.tensordot(a[1],U[1],1); e=lambda x: used[(abs(X[used,0]-x*1e3)<60)&(X[used,2]>2100)&(X[used,1]>1000)&(X[used,1]<1100)]; tw=(ua[e(4.5),2].mean()-ua[e(-5.0),2].mean())/1046; say('twist between the end leg stations in the torsion case',math.degrees(abs(tw)),None,'deg')
    r=used[(abs(np.hypot(X[used,0]-1000,X[used,1])-905)<40)&(abs(X[used,2]-(FZT*1e3-FTD*500))<2)]
    def flat(a):
        o=[]
        for sg in (1,-1): v=np.tensordot(a[0],U[0],1)+sg*np.tensordot(a[1],U[1],1); o.append(np.c_[X[r,0]-1000,sg*X[r,1],v[r,2]])
        q=np.vstack(o); A=np.c_[q[:,:2],np.ones(len(q))]; e_=q[:,2]-A@np.linalg.lstsq(A,q[:,2],rcond=None)[0]; return float(np.ptp(e_))
    fl={k:max(flat(a) for a in v[::max(1,len(v)//60)]) for k,v in CASE.items() if k.startswith(('W1','M2','level gait, six','W4'))}; print(' ring seat out of flat under load, mm (peak to valley, bare seat, ring stiffness ignored):',{k[:28]:round(v,2) for k,v in fl.items()}); R['seat flatness mm']=fl
    # fatigue, hot-spot style on the plate faces: range over the gait at each element, 1.3 at every step (cautious), two ranges a gait cycle, category 90
    D=np.zeros(len(cen)); rg={}
    for lab,sh_ in (('level gait, six feet, level ground, x 1.3',.75),('level gait, six feet, 10 deg lean, x 1.3',.20),('W1 walking, 25 deg slope at 21 deg lean, x 1.3',.05)):
        cs=CASE[lab]; best=np.zeros(len(cen))
        for sg in (1,-1):
            for k in range(0,360,45):
                c=[q for q,w in zip(cs,KEY[lab]) if w==k];
                if len(c)<2: continue
                s=np.array([a[0] for a in c],np.float32)@US[0].reshape(ns[0],-1)+sg*np.array([a[1] for a in c],np.float32)@US[1].reshape(ns[1],-1); d=np.ptp(s,0).reshape(len(cen),4,3,6)[:,:,[0,2]]; best=np.maximum(best,(np.maximum(d[...,0],d[...,1])/2+np.sqrt((abs(d[...,0]-d[...,1])/2)**2+d[...,3]**2)).max((1,2)))
        D+=LD['fatigue']['leg_steps_per_leg']*sh_*2*(best*1.35/90)**3/2e6; rg[lab]=best
    e=np.nonzero(mine)[0]; i=e[D[e].argmax()]; say(f'fatigue on the plate face, category 90, 5 000 h, damage, worst in {pn[i]}',D[i],1.,'-'); print(f'     at {np.round(cen[i]).astype(int).tolist()}, range {[round(float(v[i])) for v in rg.values()]} MPa; next:',' | '.join(f'{pn[j]} {D[j]:.2f}' for j in e[np.argsort(-D[e])][1:8]))
    # plates by group, both halves, and what the roll frame of package D may put into the frame at each mount
    PK={}; [PK.__setitem__(str(n),2*float((z[0]['A'][pn==n]*z[0]['t'][z[0]['pl']][pn==n]).sum()*7.85e-6)) for n in sorted(set(map(str,pn)))]; print('\n shell plates, kg, both halves:',{n:round(v) for n,v in PK.items()},'total',round(sum(PK.values())))
    if any(n.startswith('foot') for n in NM[0]):      # package D's roll frame: foot forces at its peak load, from its own model
        RD=json.load(open(H.parent/'D_cockpit_safety/roll_frame_fe.json')); tm=(sum(i['kg'] for i in C['masses'] if i.get('slews'))*KM,[1.6,0,3.6]); O_={}; print('\n outer roll frame of package D, its foot loads at peak, the machine held by its own inertia; limit 650 MPa, once. "bracket zone" is the 0.6 x 0.45 m of side web and bulkhead the foot bracket sits on')
        for cn,q in RD.items():
            B_=q.get('base_at_peak_kN',{}) if isinstance(q,dict) else {}
            if 'bML' not in B_: continue
            ex=[]
            for h_,x_ in zip('MB',RFX):
                L_,R_=np.array(B_[f'b{h_}L'],float),np.array(B_[f'b{h_}R'],float)*[1,-1,1]
                for k,ax_ in enumerate('xyz'): ex+=[(0,f'foot {x_} {ax_}',(L_[k]+R_[k])/200),(1,f'foot {x_} {ax_}',(L_[k]-R_[k])/200)]
            a=relief(vec(np.zeros((8,6)),(0,0,0),(0,0,0),(0,0,0),extra=ex),tm)[0]; u=np.tensordot(a[0],US[0],1); w=np.tensordot(a[1],US[1],1); v=np.maximum(vm(u+w).max((1,2)),vm(u-w).max((1,2)))
            near=np.zeros(len(v),bool)
            for x_ in RFX: near|=(abs(cen[:,0]-x_*1e3)<300)&(cen[:,1]>YWF-300)&(cen[:,2]>FZT*1e3-460)
            t_=[(z_,int(np.where(m_,v,0).argmax())) for z_,m_ in (('frame',~near),('bracket zone',near))]; O_[cn]={z_:(float(v[i]),str(pn[i]),np.round(cen[i]).tolist()) for z_,i in t_}; print(f"   {cn:36s} push {q['peak_kN']:.0f} kN: "+'; '.join(f'{z_} {v[i]:.0f} MPa in {pn[i]} at {np.round(cen[i]).astype(int).tolist()}' for z_,i in t_))
        R['roll frame of package D']=O_
    print('\n bay loads for package G, kN and kNm, largest at any leg:'); [print('  ',k,{q:{a:round(b) for a,b in v.items()} for q,v in o.items()}) for k,o in BAYS.items() if k.startswith(('W1','W4','M2'))]
    json.dump({'R':R,'bays':BAYS,'plates_kg':PK,'mesh':SZ,'K':K},open(H/f"results_frame_fe{'' if K==1 else '_x'+str(K)}{'' if SZ==110 else '_mesh'+str(SZ)}.json",'w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if isinstance(v,tuple) and v[3]=='FAIL'])
