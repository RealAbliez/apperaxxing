"""Package C (review D, lead item 4): would a larger cutter give R11 real margin on this machine? Real models, maker data typed in from the sources named. For each: drum speed the oil flow allows, mean chain force at rated power, and the
power the machine can really use, because the push is limited by sliding (R13, 1.3 at the lightest cutting mass) and by the force trip. Writes cutters_data.json. Run: python cutters.py (about 2 min)"""
import json,math,copy,numpy as np
import arm as A, slide as SL, feed_caps as F_
f=A.f; O={}; CMO=A.P['cutting_model']; RHO=A.P['rock']['density_t_m3']['value']
# name: kW, kg, drum m, maker rpm, Nm per bar, recommended and maximum oil l/min, maker's kN at bar, MPa rating, picks, width m, length m, source
C={'KEMROC EK 160 (now)':(150,3650,.85,65,34000/380,350,425,80,380,120,107,.80,2.15,'S2b'),
'KEMROC EK 220':(220,5900,.99,45,72700/380,550,650,147,380,140,102,.92,2.40,'S2b, S-C1b'),
'KEMROC KRC 160':(160,2000,.70,75,32700/380,360,360,93,380,120,52,.88,1.52,'S2b'),
'KEMROC KRC 240':(240,4300,.925,50,65300/380,560,630,141,380,140,68,1.20,1.86,'S2b'),
'KEMROC KR 250':(200,3720,.825,60,60000/380,580,600,145.3,380,140,64,1.33,1.66,'S2b'),
'Antraquip AQ-5':(200,3560,.84,60,53300/400,510,610,127.7,400,None,64,1.345,None,'S-C15'),
'Antraquip AQ-4XL':(160,2220,.71,70,38125/400,416,495,107.1,400,None,None,1.245,None,'S4'),
'Erkat/Epiroc ER 3000':(200,3500,.805,55,45800/350,450,500,98.5,350,None,64,1.33,1.65,'S3')}
def r13():
    """largest mean chain force, kN, with sliding factor 1.3 at the lightest cutting mass: any force direction, 1.25 dynamic factor, push equal to chain force, by the common Phase 1 routine"""
    c,m=SL.machine(); f.C['mass_growth_allowance']=0.; pts=c['tool']['cut_points']; b={}
    c['tool']['cut_points']={k:pts[k] for k in ('top_strip','toe_strip','high_side_L') if k in pts}; r0=float(f.mining(c)['LC1_working']['any']['sliding_fos'])
    for F in (52.,56.,60.,64.): t=copy.deepcopy(c); t['tool']['power_kW']=F*math.pi*t['tool']['drum_diameter_m']*t['tool']['rpm']/60; r=f.mining(t); b[F]=float(r['LC1_working']['any']['sliding_fos'])
    x=sorted(b); return float(np.interp(-1.3,[-b[k] for k in x],x)),b,m
def mid(kW,U,caps):
    '''middle estimate as in rate_range.py (field factor 0.69, 5 % drive loss, thinner chips, 20 % swing) for a usable power, t/h at 50/75/100 MPa; the same cutting model for chain and transverse drums'''
    o=[]
    for u in (50,75,100): x=(u/(U or 120)-CMO['ucs_ratio_full'])/(1-CMO['ucs_ratio_full']); p=0. if x>1 else 1-(1-.475)*max(0.,x); R=f.icr(kW*.95,u)*RHO*.69*p*.84**.3*(1-.025*.2/.3); o.append(round(float(np.interp(R,*caps)),1))
    return o
if __name__=='__main__':
    km=np.array(json.load(open(A.HERE/'feed_caps_data.json'))['jam_mm_s_per_l_min']); qb,qr,tr=F_.caps(F_.VSEL,km); LOW=((qb-F_.TB)/6e4/F_.Ab,(qr-tr)/6e4/F_.Ar); tb=F_.table(); F_.VTOP=.013; F_.QS=12*.95/6e4; g=[10.,18.,22.,26.,30.,34.3]; CP=(np.r_[0.,g],np.r_[0.,[F_.out(tb,*LOW,x)[0] for x in g]])
    F13,b,m=r13(); print(f'sliding factor at R13 load, {m/1e3:.1f} t, against mean chain force: {b}; 1.30 at {F13:.0f} kN'); O['R13_force_kN']=round(F13,1); O['sliding']=b
    TN=json.load(open(A.HERE/'trip_noise_data.json')); ez={float(k.split()[-1]):v for k,v in TN.items() if k.startswith('push for one trip')}; FT_=ez[.2][2]; O['trip_force_kN']=FT_; print(f'force trip, hard-rock setting, 20 % swing, at most one false trip an hour: mean push at most {FT_} kN')
    print(f'pump and engine now: cutter takes 150 kW and the engine 276 of 315 kW while cutting (package B)')
    for n,(P,kg,d,rpm,nb,q1,q2,Fm,bar,U,pk,w,l,src) in C.items():
        vg=nb*2*math.pi/1e2          # l/rev at 100 %
        o={}
        for lab,q in (('recommended',q1),('maximum',q2)):
            s=min(q/vg*.97,1e9); V=math.pi*d*s/60; Fr=P/V; Pu=min(P,F13*V); Pt=min(P,FT_*V); o[lab]=dict(oil=q,rpm=round(s),speed_m_s=round(V,2),force_at_rated_kN=round(Fr),usable_kW_sliding=round(Pu),usable_kW_trip=round(Pt),bar=round(min(Fr,FT_)/Fm*bar))
        k=min(1.,80/Fm); best=max(o['recommended']['usable_kW_trip'],o['maximum']['usable_kW_trip']); Fn=o['maximum']['force_at_rated_kN']; o['mid_rate_t_h']=mid(best,U,CP); o['mid_rate_full_power_no_caps']=mid(P,U,(np.r_[0.,999.],np.r_[0.,999.])); o['for_full_power']=dict(chain_force_kN=Fn,M1_kN=round(1.25*math.sqrt(2)*Fn),machine_t=round(m/1e3*max(1.,Fn/F13)),engine_kW=round(276+(P-150)/.87)); eng=round((o['maximum']['usable_kW_trip']-150)/.87+276); wb=math.degrees(math.acos(1-.40/(d/2))); eg=pk and pk*wb/360
        o.update(kg=kg,maker_rpm=rpm,maker_force_kN=Fm,rating_MPa=U,rating_with_80kN_cap=U and [round(U*k),round(U*k**.51)],relief_bar_for_80kN=round(bar*k),kN_per_engaged_pick=eg and round(FT_/eg,1),engine_kW=eng,source=src); O[n]=o
        print(f"{n:22} {P} kW, {kg} kg, maker {rpm} rpm, {Fm} kN; at {q1}/{q2} l/min: {o['recommended']['rpm']}/{o['maximum']['rpm']} rpm, force for rated power {o['recommended']['force_at_rated_kN']}/{o['maximum']['force_at_rated_kN']} kN; usable power, sliding limit {o['recommended']['usable_kW_sliding']}/{o['maximum']['usable_kW_sliding']} kW, trip limit {o['recommended']['usable_kW_trip']}/{o['maximum']['usable_kW_trip']} kW; rating {U} MPa, {o['rating_with_80kN_cap']} if capped at 80 kN; {o['kN_per_engaged_pick']} kN per engaged pick; engine about {eng} kW"); print(f"{'':22} middle estimate {o['mid_rate_t_h']} t/h; to use all {P} kW at the maximum flow: {o['for_full_power']}, then {o['mid_rate_full_power_no_caps']} t/h without feed caps",flush=True)
    json.dump(O,open(A.HERE/'cutters_data.json','w'),indent=1)
