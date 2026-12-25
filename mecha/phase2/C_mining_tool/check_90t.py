"""Package C: does the heavier machine (D-66, design mass 90 t) change cutting stability, sliding, slew torque, feed trips, jams or the parked rake arm? The mass list is put together from the packages' own files (read only); positions as in params, new items as package A places them.
Lightest cutting state: no ballast, no growth, water tank empty, fuel at 30 %. Also with 8 t of everything saved, in case the weight saving goes on. My other scripts are used unchanged.
Run: python check_90t.py stab | slew | slide | rake ; QCAP=12 python check_90t.py jams   (one part at a time, 1-8 min each). Adds to check_90t_data.json (jams: check_90t_H_data.json)"""
import sys,json,math,yaml,numpy as np
import arm as A
from arm import f,M,P
P2=A.HERE.parent; J=lambda q:json.load(open(P2/q)); part=sys.argv[1]; FN=A.HERE/'check_90t_data.json'; O=json.load(open(FN)) if FN.exists() else {}; O[part]={}
H=J('H_arm_structure/masses.json'); WATER=350.; NEW={'boom with':H['boom']['kg']+2*H['lift']['kg']+H['hoses']['kg'],'stick with':H['stick']['kg']+H['stickcyl']['kg']+H['tiltcyl']['kg']+H['guards']['kg'],'tool adapter':H['hitch']['kg'],'brace and rake':2097.,'torso frame':8840.,'cab with':2507.,'slew ring':1612.-32,'hip frame':16295.+1049}; LEG=J('G_leg_structure/results_mass.json')['leg_total']+J('B_actuators_power/system.json')['leg_mass']; PW=J('B_actuators_power/system.json')['power_mass']
def items(save=0.,light=True):
    c=M(); c.pop('max_mass_kg',None); L=[i for i in c['masses'] if not i['name'].startswith('ballast')]; pw=[i for i in L if i['name'].startswith(('engine','cooling','pumps','fuel','hydraulic oil','central valves'))]; s=sum(i['kg'] for i in pw)
    for i in pw: i['kg']*=PW/s
    for i in L:
        n=i['name']
        for k,v in NEW.items():
            if n.startswith(k): i['kg']=v
        if n.startswith('leg '): i['kg']=LEG
        if n.startswith('torso frame'): i['pos']=[.89,0.,2.76]      # A: 4 083 kg added at x 1.0, z 2.6
        if n.startswith('brace and rake'): i['pos_mine']=[3.01,-1.48,3.87]      # upright park, brace_park.py
        if n.startswith('access'): i['kg']-=WATER      # D-40: 350 l tank
    L.append(dict(name='roll frame',kg=5583.,pos=[-1.65,0.,4.84])); full=sum(i['kg'] for i in L)
    if light:
        for i in L:
            if n_(i,'access'): i['kg']-=WATER
            if n_(i,'fuel'): i['kg']-=.7*550*.84
    k=1-save/sum(i['kg'] for i in L if n_(i,'leg ') or n_(i,'hip frame') or n_(i,'torso') or n_(i,'roll frame'))
    for i in L:
        if n_(i,'leg ') or n_(i,'hip frame') or n_(i,'torso') or n_(i,'roll frame'): i['kg']*=k
    c['masses']=L; c['tool']['cut_points'].update(top_strip=[6.2,.72,6.0],toe_strip=[6.2,.72,.425]); return c,full-save,sum(i['kg'] for i in L)
n_=lambda i,s:i['name'].startswith(s)
f.C['mass_growth_allowance']=0.; ST=(('today',0.),('8 t saved',8000.)); c0,full,li=items(); print(f'ready to work {full/1e3:.1f} t, lightest while cutting {li/1e3:.1f} t'); O['mass_t']=dict(ready=round(full/1e3,1),lightest=round(li/1e3,1))
if part=='stab':
    for n,s in ST:
        c,a,b=items(s); r=f.mining(c); q={f'{l} {k}':(round(float(r[l][k]['tipping_fos']),2),round(float(r[l][k]['sliding_fos']),3)) for l in ('LC1_working','LC1w_worn_picks','LC2_stall') for k in ('any',)}; O[part][n]=dict(t=round(b/1e3,1),tipping_sliding=q); print(n,f'{b/1e3:.1f} t',q,flush=True)
        Mx=b; th=math.radians(P['site']['slope_mine_deg']['value']); dr=np.array([u for _,u in f.tool_forces(c['tool'],np.array([-1.,0,0]),1.,1.,'any')]); L=c['legs']; FW=f.working_force_kN(c['tool']); w=(99,)      # R29 as in stability_check.py: one leg lost
        for i in range(8):
            ids=[j for j in range(8) if j!=i]
            for cn,p in c['tool']['cut_points'].items():
                p=np.array(p,float); cg=f.cog_slewed(c,f.heading(c,p)); h=f.hull([L[j]['foot'] for j in ids])
                for a_,e in zip(h,np.roll(h,-1,0)):
                    o=np.array([*a_,0.]); t=np.array([*(e-a_),0.]); t/=np.linalg.norm(t); v=np.cross(t,cg-o); mg=Mx*9.81e-3*(math.sin(th)*math.hypot(v[0],v[1])-math.cos(th)*v[2]); mf=(np.cross(p-o,dr)@t).max()*FW*P['cutting_model']['tool_dynamic_factor']
                    if mf>0: w=min(w,(round(float(-mg/mf),2),L[i]['id'],cn))
        O[part][n]['one leg lost, tipping']=w; print('   one leg lost, tipping',w,flush=True)
if part in('slew','slide'):
    import slide as SL
if part=='slew':
    OLD=SL.machine()
    for n,m in (('as filed, 72.4 t',OLD),*[(n,(lambda x:(x[0],x[2]))(items(s))) for n,s in ST]):
        SL.machine=lambda m=m:m; sys.modules.pop('slew',None); import slew as S
        half=dict(bench=math.sin(math.radians(5))/math.sin(S.TH)); b,q=S.worst(); fs=np.array([x['f'] for x in q]); r=dict(slope_kNm=round(max(x['grav'] for x in q)),modes_Hz=[[round(float(fs[:,i].min()),2),round(float(fs[:,i].max()),2)] for i in range(4)])
        for lab,k in (('as designed',{}),('damper',dict(shunt=True)),('levelled',half),('damper and levelled',dict(shunt=True,**half))): r[lab]=[round(S.worst(S.K0,s_,62,.2,**k)[0]['tot']) for s_ in (.15,.3,.45,.5)]
        O[part][n]=r; print(n,r,flush=True)
if part=='slide':
    for n,s in ST:
        c,a,b=items(s); cs=SL.cases(c); O[part][n]={}
        for KH in (5e6,1.1e6):
            SL.KH=KH; s0,t0,_=SL.run(c,cs,200e3,.2,side=40e3); kp=np.unique(np.r_[np.argsort(-s0)[:150],np.argsort(-t0)[:40]]); c2=[cs[i] for i in kp]
            for Pk in (141e3,200e3):
                r=[]
                for tau in (.1,.5): x,y,l=SL.run(c,c2,Pk,tau,side=.2*Pk); r.append((round(float(x.max())),round(float(y.max()),2)))
                O[part][n][f'legs {KH/1e6} MN/m, {Pk/1e3:.0f} kN']=r; print(n,f'legs {KH/1e6}, {Pk/1e3:.0f} kN, 0.1/0.5 s: slide mm, tilt deg',r,flush=True)
if part=='jams':
    if A.QCAP if hasattr(A,'QCAP') else 0: pass
    import arm_h
    _M=A.M; A.M=lambda:(lambda c:(c.pop('max_mass_kg',None),c)[1])(items()[0]) if ON[0] else _M(); jm=J('C_mining_tool/jams_H_data.json')['shared']['12']['jam']; T1,T2=[x*1e3 for x in A.TRIPS]
    for lab,on in (('as filed',0),('90 t',1)):
        ON=[on]; sys.modules.pop('limiter',None); f.C['mass_growth_allowance']=.15 if not on else 0.
        import limiter as L
        C=[(g,u_,False) for g in (None,0.)+L.GAPS for u_ in (100.,200.,300.)]+[(0.,u_,True) for u_ in (100.,200.,300.)]; r={}
        for n,v,T,k in (('soft 13 mm/s, pins low',.013,T1+7e3,{}),('hard 10 mm/s, pins low',.010,T2+7e3,{}),('three jams, 12 l/min cap, pins low, stop 72 ms',jm[2]/1e3,T2+7e3,dict(delay=.072)),('three jams, both trips dead',jm[2]/1e3,0,dict(stop=False))):
            k=dict(k); 
            if 'stop' not in k: k['trip']=T
            x=L.runs(v,C,fixed=True,lock=None if 'stop' in k else 380.,**k); r[n]=round(float(L.R(x[2]).max()),1); print(lab,round(L.MB),n,r[n],'kN',flush=True)
        O[part][lab]=r
if part=='rake':
    import brace_park as B
    s=B.F.LEV[108]; N,Mm=B.F.model(s); T=[(np.array(N[a],float),np.array(N[b],float),s[g][0]/2e3*1.2,a+'-'+b) for a,b,g in Mm]; pk=B.BD['park']; pw=B.BD['park_walking']; K=('boom_deg','stick_deg','swing_deg','blade_tilt_deg'); rd=math.radians
    for nm,d,sw in (('upright, slew to +/-40 deg',pk,range(-40,41,5)),('walking, slew locked',pw,(0,))):
        p,r=B.pts(*[rd(d[k]) for k in K]); g=(9,)
        for a in sw:
            c_,s_=math.cos(rd(a)),math.sin(rd(a)); q=np.c_[1+c_*(p[:,0]-1)-s_*p[:,1],s_*(p[:,0]-1)+c_*p[:,1],p[:,2]]; g=min(g,min((round(float((A.dseg(q,x,y)-w-r).min()),2),a,n) for x,y,w,n in T))
        l=min(float((A.dseg(p,c[0],c[1])-c[2]-r).min()) for c in (B.legcaps() if nm.startswith('walk') else B.STD)); O[part][nm]=dict(roll_frame_90t=g,legs=round(l,2),legs_with_12_mm_wider_barrels=round(l-.006,2)); print(nm,O[part][nm])
json.dump(O,open(FN,'w'),indent=1)
