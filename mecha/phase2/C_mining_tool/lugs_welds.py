"""Package C: hand checks of the stick tail, cylinder lugs and pin bosses, and the governing boom weld: toe treatment, crack growth, inspection interval.
Imports calc.py (printout suppressed). Writes lugs_welds_data.json. Run: python lugs_welds.py (about 10 s)"""
import io,json,math,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import calc as K
A,B=K.A,K.B; FM=K.FM; O={}; LIM=180.
print('== 1. JOINT PIN FORCES, kN, tool force in any direction in space, dead load with growth; per side at the boss spacing')
def pin(J,spr,c):
    """largest force on one boss of joint J: outboard body cut at the pin; cylinder(s) that hold the joint included"""
    b=(0,); sh=0; k3={'S':'lift','E':'stick','W':'tilt'}[J]
    for k,(q,_) in K.Q.items():
        p=A.pts(q); ar=A.arms(q)[k3][1]; W=sum(w for n,w,_ in A.weights(q,K.mw) if n in A.DIST[J]); lv=p['D']-p[J]; x,y={'S':A.lift(q[0]),'E':A.stick(q[0],q[1]),'W':A.tilt(q[1],q[2],p['W'])}[J]; u_=(y-x)/np.hypot(*(y-x))
        for az in range(0,360,30):
            for el in range(-90,91,30):
                e=np.array([math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))])*FM[c]; f=-(lv[0]*e[2]-lv[1]*e[0]+A.dead(q,J,K.mw))/ar
                R=np.array([e[0],e[2]-W])+f*u_
                for s in(1,-1): v=float(np.hypot(*(R/2+s*e[1]*lv/spr))); b=max(b,(v,k,abs(f),float(np.hypot(*R))))
    for k,(q,_) in K.Q.items():
        p=A.pts(q); ar=A.arms(q)[k3][1]; lv=p['D']-p[J]; x,y={'S':A.lift(q[0]),'E':A.stick(q[0],q[1]),'W':A.tilt(q[1],q[2],p['W'])}[J]; u_=(y-x)/np.hypot(*(y-x))
        for el in range(0,360,15): e=np.array([math.cos(math.radians(el)),math.sin(math.radians(el))]); sh=max(sh,float(np.hypot(*(e+u_*-(lv[0]*e[1]-lv[1]*e[0])/ar))/2+K.KAP*np.hypot(*lv)/spr))
    return b+(sh*FM[c],)      # last: in-plane force plus the 20 % side share, worst pose
def lug(n,F,d,t,Ro,gauge=1.,weld=None):
    """F kN on one lug of total thickness t, hole d, outer radius Ro (mm): bearing, net section, shear-out, hoop with curved-bar factor"""
    br=F*1e3/(d*t); net=F*1e3/(2*(Ro-d/2)*t); so=F*1e3/(2*t*(Ro-d/4)); vm=max(net,math.sqrt(3)*so); ok=br<=250 and vm<=LIM; s=f"  {n:40} {F:5.0f} kN, hole {d}, {t} mm thick, outer radius {Ro}: bearing {br:4.0f} (250), net {net:4.0f}, shear-out {so:4.0f} MPa"; r=dict(F=round(F),bearing=round(br),net=round(net,1),shear=round(so))
    if weld: a,L,e,Zf=weld; w=math.sqrt((F*1e3/(2*a*L))**2*1.5+(F*1e3*e/(2*a*L*L/6))**2); s+=f", weld to plate {w:4.0f}"; r['weld']=round(w,1); ok&=w<=LIM
    print(s,'OK' if ok else 'FAIL'); O[n]=r; return ok
P_={J:{c:pin(J,s,c) for c in FM} for J,s in (('S',.62),('E',.52),('W',.44))}
for J,n in (('S','shoulder'),('E','elbow'),('W','wrist')): print(f"  {n}: M1 {P_[J]['M1'][0]:.0f}, M2 {P_[J]['M2'][0]:.0f} per side at {P_[J]['M2'][1]}; whole joint {P_[J]['M2'][3]:.0f}"); O[n+'_pin_kN_per_side']=[round(P_[J][c][0]) for c in FM]
print('== 2. PIN BOSSES (each side, S690 plates and collars) and cylinder lugs, at M2, limit 180 MPa')
cf=lambda j,g: max(K.worst['M2',j,'push'][0]*A.cap(g,True,1),K.worst['M2',j,'pull'][0]*A.cap(g,False,1)); Fs=cf('stick',A.STICK)/2; Fl=K.best['M2']['lift_base_each'][0]; Ft=cf('tilt',A.TILT)
mm=lambda k:[A.LG[k]['d']*1e3,round(A.LG[k]['t']*1e3),A.LG[k]['R']*1e3]; wl=lambda k,L_,e_:(2*A.WELD[k]*1e3,L_,e_,0)
lug('shoulder boss, boom side',P_['S']['M2'][0],*mm('shoulder')); lug('elbow boss, boom fork cheek',P_['E']['M2'][0],*mm('elbow')); lug('elbow boss, stick',P_['E']['M2'][0],*mm('elbow')); lug('wrist boss, stick',P_['W']['M2'][0],*mm('wrist')); lug('wrist boss, hitch',P_['W']['M2'][0],*mm('wrist'))
# fillet both sides: throat a, length L, eccentricity e (mm). The stick tail is one forging with its lugs, so only the boom has a stick cylinder lug weld
lug('stick tail lug, each cylinder, two cheeks',Fs,*mm('tail')); lug('stick cylinder base lug on boom, two cheeks',Fs,*mm('tail'),weld=wl('tail',360,125)); lug('lift lug on boom, each cylinder, two cheeks',Fl,*mm('lift'),weld=wl('lift',480,130)); lug('tilt horn on hitch, two cheeks',Ft,*mm('tilt')); lug('tilt base lug on stick, two cheeks',Ft,*mm('tilt'),weld=wl('tilt',420,130))
for n,F,d,a,b in (('elbow pin 140, per side',P_['E']['M2'][0],140,mm('elbow')[1],15),('wrist pin 130, per side',P_['W']['M2'][0],130,mm('wrist')[1],15),('stick cylinder pin 100',Fs,100,mm('tail')[1],15)):
    if 'per side' in n: tau=F*1e3/(math.pi*d*d/4); M=F*1e3*(a/2+b)/2
    else: tau=F*1e3/2/(math.pi*d*d/4); M=F*1e3/2*(mm('tail')[1]/4+b+20)
    print(f"  {n}: shear {tau:.0f} (150), bending {M/(math.pi*d**3/32):.0f} (350) MPa"); O[n]=dict(shear=round(tau),bending=round(M/(math.pi*d**3/32)))
print('== 3. STICK TAIL as a box cantilever behind the elbow pin, one-piece forging'); TF,TW=A.BOX['tail'][1:]
for s,h in ((0.,.74),(.40,.55),(.70,.40)):
    X=B.box(.58,h,TF,TW); arm=max(abs(A.arms(q)['stick'][1]) for q,_ in K.Q.values()); F=2*Fs; M=F*(arm*(.85-s)/.85); sg=M/X['Wy']/1e3+F/X['A']/1e3; ta=F/(2*h*TW)/1e3; vm=math.sqrt(sg**2+3*ta**2)
    print(f"  {s:.2f} m behind the pin, {h*1e3:.0f} deep: bending {sg:.0f}, shear {ta:.0f}, combined {vm:.0f} MPa (180)"); O[f'tail_{s}']=dict(normal=round(sg,1),combined=round(vm))
print('== 4. FATIGUE of the new details, class per detail (92 = 71 x 1.3, toe ground or TIG dressed; 125 = machined forging without welds; from general knowledge, TO VERIFY), 3 000 h')
def lifeK(kk,cat):     # stress proportional to the in-plane tool force, kk MPa per kN, worst pose all the time, whole fluctuating force
    return 3000/max(B.damage(cat,[(r*kk,n) for r,n in K.spectrum(K.f0)]),1e-9)
def poses(j,Jn): v={k:np.hypot(*(A.pts(q)['D']-A.pts(q)[Jn]))/abs(A.arms(q)[j][1]) for k,(q,_) in K.Q.items()}; mx=max(v.values()); return [v[k]/mx for k in K.GP]
RP=dict(lift=poses('lift','S'),stick=poses('stick','E'),tilt=poses('tilt','W'),one=[1.])      # cylinder force per kN of tool push at each grid pose, over its largest value
def lifeG(kk,cat,j,**k): return 3000/max(np.mean([B.damage(cat,[(r*kk*x,n) for r,n in K.spectrum(K.f0,**k)]) for x in RP[j]]),1e-9)
split=lambda J:P_[J]['M2'][4]/P_[J]['M2'][0]
for n,s2,cat,rt,j in (('stick tail at the elbow, one-piece forging',O['tail_0.0']['normal'],125,1,'stick'),('stick tail 0.4 m behind, forging',O['tail_0.4']['normal'],125,1,'stick'),('stick cylinder lug weld on boom, treated',O['stick cylinder base lug on boom, two cheeks']['weld'],92,1,'stick'),('lift lug weld on boom',O['lift lug on boom, each cylinder, two cheeks']['weld'],71,1,'lift'),('tilt base lug weld on stick, treated',O['tilt base lug on stick, two cheeks']['weld'],92,1,'tilt'),('shoulder boss hole edge, net x 3',O['shoulder boss, boom side']['net']*3,160,split('S'),'one'),('elbow boss hole edge, net x 3',O['elbow boss, stick']['net']*3,160,split('E'),'one'),('wrist boss hole edge, net x 3',O['wrist boss, stick']['net']*3,160,split('W'),'one'),('tail lug hole edge, net x 3',O['stick tail lug, each cylinder, two cheeks']['net']*3,160,1,'stick'),('lift lug hole edge, net x 3',O['lift lug on boom, each cylinder, two cheeks']['net']*3,160,1,'lift'),('tilt lug hole edge, net x 3',O['tilt horn on hitch, two cheeks']['net']*3,160,1,'tilt')):
    L1,L2=lifeG(s2*rt/FM['M2'],cat,j,cov=1.2*K.COV),lifeG(s2*rt/FM['M2'],cat,j,z=.05); L,Lb=lifeG(s2*rt/FM['M2'],cat,j),lifeK(s2/FM['M2'],cat); print(f"  {n:38} {s2:4.0f} MPa at M2, class {cat}: assumed spectrum {L:8.0f} h {'OK' if L>=3000 else 'BELOW 3 000'}; worst pose and direction all the time {Lb:8.0f} h | scatter +20 % {L1:7.0f}, damping 5 % {L2:7.0f}"); O.setdefault('detail_life_h',{})[n]=[round(x) for x in (L,Lb,L1,L2)]
print('== 5. BOOM FOOT WELD, worst pose and worst direction for every hour')
for c,n in ((71,'class 71'),(80,'class 80, as in report'),(104,'class 80 x 1.3: toe ground or TIG dressed'),(90,'class 90: attachments moved off the flange')):
    print(f"  {n:46}"+''.join(f"{b} {s:.1f} m {K.life(c,b,s,True):6.0f} h   " for b,s in (('boom',0.),('boom',.4),('boom',1.1),('stick',0.)))); O.setdefault('bound_life_h',{})[n]={f'{b}_{s}':round(K.life(c,b,s,True)) for b,s in (('boom',0.),('boom',.4),('boom',1.1),('stick',0.))}
def growth(a0,ac,rate,C=5.21e-13,Y=.8): return (a0**-.5-ac**-.5)*2/(C*(Y*math.sqrt(math.pi))**3*rate)      # hours; rate = sum(n x range^3) per hour, N and mm; threshold ignored
gr=K.res['boom',0.][1][0]; h=3000
for n,scale in (('worst pose and direction all the time',1.),('assumed spectrum, averaged over the grid',None)):
    sp=K.spectrum(K.f0); rt=(sum(k*(r*gr)**3 for r,k in sp) if scale else max(np.mean([sum(k*(r*g_)**3 for r,k in sp) for g_ in K.GRS[K.KAP]['boom',0.][:,c]]) for c in range(4)))/h
    v={a:growth(a,24.,rt) for a in (1.,2.,3.)}; print(f"  crack growth, {n}: from 1 / 2 / 3 mm deep to through 24 mm in {v[1.]:.0f} / {v[2.]:.0f} / {v[3.]:.0f} h; one third from 2 mm: {v[2.]/3:.0f} h"); O.setdefault('crack_growth_h',{})[n]={str(a):round(x) for a,x in v.items()}
json.dump(O,open(A.HERE/'lugs_welds_data.json','w'),indent=1)
