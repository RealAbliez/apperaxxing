"""Package C (review D, M5): output while cutting, a real low, middle and high estimate and the chance of meeting R11, for both maker ratings (120 and 80 MPa). Common Phase 1 cutting model, then: field factor of the three chain-cutter rates on file (0.47, 0.78, 0.90;
geometric mean 0.69), drum speed at the maker's oil flow, mean push eased so that the force trip acts at most once an hour, drive losses, thinner chips of the 0.40 m web, force swing, package B's line caps and the shared cap. Nothing here is a test result.
Needs trip_noise_data.json, cutters_data.json. Writes rate_range_data.json. Run: python rate_range.py (about 4 min)"""
import json,math,sys,numpy as np
import arm as A, feed_caps as F_
f,P=A.f,A.P; CMO=P['cutting_model']; RHO=P['rock']['density_t_m3']['value']; TG={50:30,75:20,100:10}; O={}; D=.85; VG=34000/38e6*2*math.pi*1e3    # l/rev
TN=json.load(open(A.HERE/'trip_noise_data.json')); EZ={float(k.split()[-1]):v for k,v in TN.items() if k.startswith('push for one trip')}; SWS=sorted(EZ); F13=json.load(open(A.HERE/'cutters_data.json'))['R13_force_kN']
push=lambda sw,i: float(np.interp(sw,SWS,[EZ[s][i] for s in SWS]))       # i: 0 soft-rock trip, 1 same with pins high, 2 hard-rock trip, 3 same with pins high
rpm=lambda q,vol=.97: q*vol/VG
RAT=json.load(open(A.HERE/'feed_caps_data.json')); km=np.array(RAT['jam_mm_s_per_l_min']); qb,qr,tr=F_.caps(F_.VSEL,km); LOW=((qb-F_.TB)/6e4/F_.Ab,(qr-tr)/6e4/F_.Ar); TB_=F_.table(); GR=np.r_[2.,6.,10.,14.,18.,22.,26.,30.,34.3]; CAPS={}
for lab,v in (('soft',.013),('hard',.010)):
    F_.VTOP=v; F_.QS=getattr(A,'QCAP',12)*.95/6e4; g=[x for x in GR if x<=v*39.6*.4/.3/.02*1.001]; g=np.r_[g,v*39.6*.4/.3/.02]; CAPS[lab]=(g,[F_.out(TB_,*LOW,float(x))[0] for x in g])
def capped(R,lab): g,o=CAPS[lab]; return float(np.interp(min(R,g[-1]),np.r_[0.,g],np.r_[0.,o]))
def rate(u,U,field,q,eta,chip,sw,floor,hi):
    """t/h while cutting; U maker rating MPa; q oil l/min; eta drive efficiency; chip: exponent of specific energy with chip depth (web 0.40 against 0.30 m gives 0.84 of the depth); hi: pins read high"""
    V=math.pi*D*rpm(q)/60; x=(u/U-CMO['ucs_ratio_full'])/(1-CMO['ucs_ratio_full']); pen=0. if x>1 else 1-(1-floor)*max(0.,x); b=0.
    for i,lab in ((0,'soft'),(2,'hard')):
        Fm=min(150/V,F13,push(sw,i+hi)); b=max(b,capped(f.icr(Fm*V*eta,u)*RHO*field*pen*.84**chip*(1-.025*sw/.3),lab))      # last factor: easing at the arm reliefs, from swing_output.py
    return b
CASES={'low':dict(field=.47,q=290,eta=.90,chip=.5,sw=.30,floor=.40,hi=1),'middle':dict(field=.69,q=330,eta=.95,chip=.3,sw=.20,floor=.475,hi=0),'high':dict(field=.90,q=350,eta=1.,chip=0.,sw=.10,floor=.55,hi=0)}
if __name__=='__main__':
    print(f'oil per turn {VG:.2f} l; 3 % leakage: 290 / 330 / 350 / 425 l/min give '+' / '.join(f'{rpm(q):.0f}' for q in (290,330,350,425))+f' rpm; push limit from sliding {F13:.0f} kN')
    for lab,v in CAPS.items(): print(f'  {lab}-rock setting: rock-limited rate -> with all caps, t/h: '+', '.join(f'{a:.0f}->{b:.1f}' for a,b in zip(*v)))
    for n,k in CASES.items(): V=math.pi*D*rpm(k['q'])/60; print(f"  {n}: {k}; {rpm(k['q']):.0f} rpm, push {min(150/V,F13,push(k['sw'],0+k['hi'])):.0f} (soft) / {min(150/V,F13,push(k['sw'],2+k['hi'])):.0f} kN (hard), power {min(150/V,F13,push(k['sw'],2+k['hi']))*V:.0f} kW")
    for U in (120,80): O[f'rating {U} MPa']={n:{u:round(rate(u,U,**k),1) for u in TG} for n,k in CASES.items()}; print(f'rating {U} MPa, t/h while cutting at 50/75/100 MPa: '+'; '.join(f"{n} "+' / '.join(f'{x:.1f}' for x in v.values()) for n,v in O[f'rating {U} MPa'].items()))
    rng=np.random.default_rng(5); N=6000; s=dict(field=.69*np.exp(.34*math.sqrt(4/3)*rng.standard_normal(N)),q=rng.uniform(290,350,N),eta=rng.uniform(.9,1.,N),chip=rng.uniform(0,.5,N),sw=rng.uniform(.05,.4,N),floor=rng.uniform(.4,.55,N),hi=rng.integers(0,2,N))
    for U in (120,80):
        for u in TG: r=np.array([rate(u,U,*[s[k][j] for k in s]) for j in range(N)]); q=np.percentile(r,[10,50,90]).round(1).tolist(); c=float((r>=TG[u]).mean()); O[f'spread, rating {U}, {u} MPa']=dict(p10_50_90=q,chance=round(c,2)); print(f'  rating {U}, rock {u} MPa: 1 in 10 below {q[0]}, middle {q[1]}, 1 in 10 above {q[2]} t/h; chance of {TG[u]} t/h: {c:.0%}',flush=True)
    s['q']=rng.uniform(395,425,N)
    for U in (120,80):
        for u in TG: r=np.array([rate(u,U,*[s[k][j] for k in s]) for j in range(N)]); q=np.percentile(r,[10,50,90]).round(1).tolist(); c=float((r>=TG[u]).mean()); O[f'spread at 395-425 l/min, rating {U}, {u} MPa']=dict(p10_50_90=q,chance=round(c,2)); print(f'  same with 395 to 425 l/min (68 to 73 rpm), rating {U}, rock {u} MPa: {q} t/h; chance of {TG[u]} t/h: {c:.0%}',flush=True)
    b=CASES['middle']; print('what one change does to the middle case, rating 120, 50/75/100 MPa:')
    for n,k in (('as is',{}),('425 l/min, maker maximum',dict(q=425)),('drive loss already in the field rates',dict(eta=1.)),('no swing',dict(sw=0.)),('30 % swing',dict(sw=.3)),('50 % swing',dict(sw=.5)),('chips no worse',dict(chip=0.)),('field factor 0.90',dict(field=.9)),('field factor 0.47',dict(field=.47))): v=[round(rate(u,120,**{**b,**k}),1) for u in TG]; O['middle, '+n]=v; print(f'  {n:40}',v)
    for n,k in CASES.items(): O[f'{n} at 425 l/min']={U:[round(rate(u,U,**{**k,'q':425}),1) for u in TG] for U in (120,80)}; print(f'  {n} case at 425 l/min, rating 120 / 80:',O[f'{n} at 425 l/min'])
    W=26.4      # t per station of the 0.40 m pattern (production.py)
    for n,v in (('middle',O['rating 120 MPa']['middle'].values()),('middle at 425 l/min',O['middle at 425 l/min'][120]),('low',O['rating 120 MPa']['low'].values()),('high',O['rating 120 MPa']['high'].values())): x=[round(W/(W/r_+7.1/60),1) for r_ in v]; O[n+', with raising and moving']=x; print(f'  {n}, with raising and moving, t/h {x}; t in 6 h {[round(6*q) for q in x]}; in 3.6 h of cutting {[round(3.6*q) for q in v]}')
    json.dump(O,open(A.HERE/'rate_range_data.json','w'),indent=1)
