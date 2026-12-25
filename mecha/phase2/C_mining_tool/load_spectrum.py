"""Package C: load spectrum of the cutting force for 3 000 h, from my own push rule (push_limit_data.json), and what it is worth against package H's load (50 % swing at the full mean of 73.4 kN, 65 rpm, 5 % damping).
Mean push = the least of: rule of at most one false trip an hour, 150 kW at that drum speed times the push/chain ratio, sliding limit; in 50 MPa rock also the force that the feed cap can use. Chain force = push / ratio (new picks 1.0, worn 1.2, the change limit).
Comparison: package H's own vibration model and rainflow count (dyn.py, imported, read only) on the forces of lift, stick and tilt cylinders; equal-damage range with slope 5 (3 in brackets), worst direction, four working poses. **Not a life of the steel.**
Time shares and swing bands are ASSUMED. Run: python load_spectrum.py (about 10 min). Writes load_spectrum_data.json"""
import sys,json,math,numpy as np
import arm as A
sys.path.insert(0,str(A.HERE.parent/'H_arm_structure')); import dyn as Y
PL=json.load(open(A.HERE/'push_limit_data.json')); D=.85; O={}; HX=dict(Y.HX); BAND=((.1,.15),(.2,.30),(.3,.30),(.4,.15),(.5,.10)); f=A.f; CMO=A.P['cutting_model']; RHO=A.P['rock']['density_t_m3']['value']
V=lambda n:math.pi*D*n/60
def push(sw,rpm,trip,z=5,pins='exact'):
    if pins=='low': return push(sw,rpm,trip,z)*(trip+7)/trip      # pins read 7 kN low: the trip acts that much later, worst for fatigue
    d=PL[f'{65 if rpm>61 else 57} rpm, {z} %']; s=sorted(d,key=float); return float(np.interp(sw,[float(x) for x in s],[d[x][f'{trip} kN, pins {pins}'] for x in s]))
def capforce(rpm,field,eta=.95,cap=31.3,u=50):
    """chain force at which the feed caps already hold the output, 50 MPa"""
    x=(u/120-CMO['ucs_ratio_full'])/(1-CMO['ucs_ratio_full']); pen=0. if x>1 else 1-(1-.475)*max(0.,x); g=np.linspace(20e3,90e3,141); r=[f.icr(q/1e3*V(rpm)*eta,u)*RHO*field*pen*.84**.3 for q in g]; return float(np.interp(cap,r,g/1e3))
def force(u,ratio,sw,rpm,z=5,field=.69,pins='exact'):
    p=min(push(sw,rpm,89 if u==50 else 94,z,pins),ratio*150/V(rpm),60.6)
    if u==50: p=min(p,ratio*capforce(rpm,field))
    return p/ratio,p,math.hypot(p,p/ratio)
NM=('lift','stick','tilt'); CA={}
def unit(sw,rpm,hx,scale=1.,var='damp5'):
    """damage sums of the cylinder forces per unit mean force: [slope 5 or 3, cylinder], worst direction, and mean over poses"""
    key=(round(sw,3),rpm,tuple(sorted(hx.items())),var)
    if key in CA: return CA[key]
    Y.RPM=float(rpm); fi=np.nonzero(Y.FQ<Y.FCUT)[0]; S=np.zeros((2,8,3)); rng=np.random.default_rng(3)
    for k in Y.WORK:
        d=Y.Dyn(Y.POSES[k],**Y.VAR[var]); G=d.kc[:,None]*d.G; X=d.x(Y.FQ[fi])
        for j,(e,_,_) in enumerate(Y.dirset(Y.POSES[k][2])):
            H=np.zeros((len(Y.FQ),3),complex); H[fi]=np.einsum('ij,fj->fi',G,X@e)*Y.drive(rng,hx,sw)[fi,None]; q=np.fft.irfft(H*Y.NT_/2,Y.NT_,axis=0).T/Y.FMEAN; q=np.ascontiguousarray(q)
            for m,five in enumerate((True,False)): S[m,j]+=Y.many(q,np.full(3,1e-6),1.,five)/len(Y.WORK)
    CA[key]=S; return S
REF=unit(.5,65,HX)
def rel(cases):
    """equal-damage load of a mix [(share, mean resultant, swing, rpm, split)] over package H's: {cylinder: (slope 5, slope 3)}"""
    T=np.zeros((2,8,3))
    for w,F,sw,rpm,hx in cases: S=unit(sw,rpm,hx); T[0]+=w*S[0]*(F/Y.FMEAN)**5; T[1]+=w*S[1]*(F/Y.FMEAN)**3
    return {n:(round(float((T[0,:,i].max()/REF[0,:,i].max())**.2),2),round(float((T[1,:,i].max()/REF[1,:,i].max())**(1/3)),2)) for i,n in enumerate(NM)}
def plus4(x,sw,k=4):      # assumed split plus a part at k x drum speed of x times the mean force
    return {**HX,k:x/sw}
def mix(rpm,z=5,x4=0.,x5=0.,pins='exact',band=BAND,field=.69):
    o=[]
    for u in (50,75,100):
        for r in (1.,1.2):
            for sw,w in band: hx={**HX}; hx.update({4:x4/sw} if x4 else {}); hx.update({5:x5/sw} if x5 else {}); o.append((w/6,force(u,r,sw,rpm,z,field,pins)[2],sw,rpm,hx))
    return o
if __name__=='__main__':
    for rpm in (65,57):
        print(f'== {rpm} rpm, 5 % damping, pins exact; 150 kW gives {150/V(rpm):.0f} kN chain force; feed cap at 50 MPa reached at {capforce(rpm,.69):.0f} kN (field factor 0.69), {capforce(rpm,.90):.0f} (0.90)')
        for u in (50,75,100):
            for r in (1.,1.2):
                row=[]
                for sw,w in BAND: c,p,R=force(u,r,sw,rpm); row.append(dict(swing=sw,time=round(w/6,3),chain=round(c,1),push=round(p,1),resultant=round(R,1),of_H=round(R/Y.FMEAN,2),range_kN={k:round(2*a*sw*R,1) for k,a in HX.items()}))
                O[f'{rpm} rpm, {u} MPa, push/chain {r}']=row; print(f'  {u} MPa, ratio {r}: '+'; '.join(f"{q['swing']:.0%}: {q['chain']:.0f}/{q['push']:.0f} R {q['resultant']:.0f} ({q['of_H']})" for q in row))
    F5={(z,p):force(75,1.,.5,65,z,pins=p)[2]/Y.FMEAN for z in (5,8) for p in ('low','exact','high')}; O['mean at 50 % swing over 73.4 kN, 75 MPa, new']={f'{z} %, pins {p}':round(v,2) for (z,p),v in F5.items()}; print('mean at 50 % swing, share of 73.4 kN:',O['mean at 50 % swing over 73.4 kN, 75 MPa, new'])
    print('== EQUAL-DAMAGE LOAD against package H (1.0 = 50 % swing, 73.4 kN, all 3 000 h): slope 5, slope 3')
    def show(n,c): r=rel(c); O['against H: '+n]=r; print(f'  {n:70}',r,flush=True)
    for z in (5,8): show(f'50 % swing all the time, eased, 65 rpm, rule at {z} % damping',[(1.,force(75,1.,.5,65,z)[2],.5,65,HX)])
    show('50 % swing all the time, eased, 57 rpm',[(1.,force(75,1.,.5,57)[2],.5,57,HX)])
    show('30 % swing all the time, eased, 65 rpm',[(1.,force(75,1.,.3,65)[2],.3,65,HX)])
    show('30 % swing all the time, NOT eased, 65 rpm',[(1.,Y.FMEAN,.3,65,HX)])
    show('assumed swing bands, 65 rpm',mix(65)); show('assumed bands, 65 rpm, pins 7 kN low, rule at 8 %',mix(65,8,pins='low')); show('50 % swing all the time, 65 rpm, pins 7 kN low',[(1.,force(75,1.,.5,65,5,pins='low')[2],.5,65,HX)]); show('assumed swing bands, 57 rpm',mix(57)); show('assumed bands, 65 rpm, rule at 8 % damping',mix(65,8))
    show('swing 40-50 % most of the time (10/20/70 % at 30/40/50), 65 rpm',mix(65,band=((.3,.1),(.4,.2),(.5,.7))))
    print('== PART AT 4 x DRUM SPEED, share of the mean, on top of the rest')
    for rpm in (65,57):
        for x in (.03,.05,.075,.10): show(f'bands, {rpm} rpm, 4 x part {x:.1%}',mix(rpm,x4=x))
    for x in (.05,.075,.10): show(f'50 % swing eased, 65 rpm, 4 x part {x:.1%}',[(1.,force(75,1.,.5,65)[2],.5,65,plus4(x,.5))]); show(f'50 % swing NOT eased, 65 rpm, 4 x part {x:.1%}',[(1.,Y.FMEAN,.5,65,plus4(x,.5))])
    for rpm in (50,53,55,57,65):
        F=force(75,1.,.5,rpm,5,pins='low')[2]
        for a,b in ((0,0),(.05,.03),(.05,.05),(.10,.05)): show(f'50 % swing eased, pins 7 kN low, {rpm} rpm, 4 x {a:.0%}, 5 x {b:.0%}',[(1.,F,.5,rpm,{**HX,4:a/.5,5:b/.5} if a else HX)])
    json.dump(O,open(A.HERE/'load_spectrum_data.json','w'),indent=1)
    print('== DRUM SPEED: cylinder force at k x drum speed over the same force standing still, 5 % damping, worst pose and direction'); S5=[]
    for rpm in range(45,81,1):
        m=np.zeros((3,6))
        for k in Y.WORK:
            d=Y.Dyn(Y.POSES[k],**Y.VAR['damp5']); G=d.kc[:,None]*d.G; s=G@np.linalg.solve(d.K,d.JD.T); X=G@d.x(np.arange(1,7)*rpm/60)
            for e,_,_ in Y.dirset(Y.POSES[k][2])[::2]:
                for i in range(3): m[i]=np.maximum(m[i],abs(X[:,i]@e)/max(np.linalg.norm(s[i]),1e-9))
        S5.append((rpm,m.round(2).tolist())); 
        if rpm%2: print(f'  {rpm} rpm: lift',m[0].round(1),'stick',m[1].round(1),flush=True)
    O['amplification by drum speed, [lift, stick, tilt] at 1-6 x']=S5
    print('== DRUM SPEED: assumed bands with 5 % of the mean at 4 x and 3 % at 5 x')
    for rpm in (47,50,52,55,57,59,61,63,65,68,71,74): show(f'bands, {rpm} rpm, 4 x 5 %, 5 x 3 %',mix(rpm,x4=.05,x5=.03))
    json.dump(O,open(A.HERE/'load_spectrum_data.json','w'),indent=1)
