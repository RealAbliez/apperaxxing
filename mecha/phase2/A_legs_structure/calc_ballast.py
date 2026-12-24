"""Removable steel ballast under the hip frame (D-22): size, centre, how many blocks, bolts, belly clearance, handling, stability shift. Run after calc_leg.py, calc_frame.py and BAL=1 calc_frame.py. Run: python calc_ballast.py"""
from spectrum import *; from design import *
import calc_frame as cf
MPa=1e6; G=9.81; RHOs=7850; R={}
def say(n,v,lim=None,u='-',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f'{n:88s} {v:9.2f} {u:4s}'+(f' limit {lim:g}  {ok}' if lim is not None else ''))
nr,nc=BL['n']; mb=BL['lx']*BL['ly']*BL['t']*RHOs-4*math.pi/4*(.052**2*.030+.027**2*.11)*RHOs; N=nr*nc; hang=.0; zc=FZB-BL['gap']-BL['t']/2; xs=[BL['x0']+BL['pitch']*(i+.5) for i in range(nr)]
print(f"== {N} blocks {BL['ly']*1e3:.0f} x {BL['lx']*1e3:.0f} x {BL['t']*1e3:.0f} mm, {nc} across, {nr} rows"); say('one block',mb,500,'kg'); say('full set',N*mb,6500,'kg')
print(f" full set centre x {np.mean(xs):.2f}, y 0, z {zc:.2f} m; rows at x",[round(x,2) for x in xs]); R['centre']=[float(np.mean(xs)),0.,zc]
print(' fewer rows, rearmost kept (rows, kg, centre x):',[(k,round(k*nc*mb),round(float(np.mean(xs[:k])),2)) for k in range(nr,0,-1)]); R['part sets, rows/kg/x']=[(k,k*nc*mb,float(np.mean(xs[:k]))) for k in range(nr,0,-1)]
# ---- how much is needed
L=json.load(open(H/'results_leg.json'))['mass']; F=json.load(open(H/'results_frame.json'))['R']; ms=C['masses']; m0=sum(i['kg'] for i in ms)
dA={'legs':8*(sum(L.values())-2150),'hip frame':F['hip frame mass'][0]-10050,'torso':F['torso frame mass'][0]-4760,'slew ring and bolts':RING['kg']-762+146-108}; print(' package A change against the mass list, kg:',{k:round(v) for k,v in dA.items()},'total',round(sum(dA.values()))); say('package A share of the growth allowance',sum(dA.values()),3500,'kg')
gen=445; arm=620; fuel=.7*550*.84+.7*40*1.09; cut=m0+sum(dA.values())+gen+arm-700-fuel; need=72000-cut
print(f" cutting weight without ballast: list {m0} + A {sum(dA.values()):.0f} + fasteners, paint, markings {gen} + arm {arm} (lead) - water 700 - 70 % of fuel and DEF {fuel:.0f} = {cut:.0f} kg"); k=2*math.ceil(max(need,0)/mb/2); say('ballast needed for 72 t, at today\'s estimates',need,N*mb,'kg'); print(f' that is {k} blocks, always in left and right pairs'); R['needed']=need; R['blocks today']=k
mx=m0+sum(dA.values())+gen+arm+k*mb; say('ready to work with those blocks',mx/1e3,76.5,'t')
M_,cg=f.masses(C,'walk'); M_=m0; d=lambda kg,x: (M_*cg[0]+arm*3.5+kg*x)/(M_+arm+kg); xk=np.mean((np.repeat(xs,nc))[:k]); print(f' walking centre of mass x: {cg[0]:.2f} now, {d(0,0):.2f} with the heavier arm (at about x 3.5, assumed), {d(k*mb,xk):.2f} with {k} blocks'); R['cog x']=[float(cg[0]),float(d(0,0)),float(d(k*mb,xk))]
zz=lambda kg: (M_*cg[2]+arm*4.6+kg*zc)/(M_+arm+kg); print(f' centre of mass height: {zz(0):.2f} to {zz(k*mb):.2f} m')
# ---- clearance
low=FZB-BL['gap']-BL['t']; say('underside of the ballast at nominal stance (E assumes 1.05 m)',low,1.05,'m',False); print(' lowest belly gap in E gait results is with 1.05 m, so the ballast adds 0.07 m to it. Bolt heads are sunk 30 mm into the blocks')
say('ballast edge inside the spine side, each side',FW/2-BL['ly']-.015,.10,'m',False)
# ---- bolts: 4 x M24-10.9 a block into loose nut plates inside the box; two keeper bars a row take fore-aft knocks
As=353e-6; Fp=.7*1000e6*As; w=mb*G
Ft=lambda n: n*w*1.0/4*1.5      # 1.5: uneven share between four bolts
say('bolt tension / preload, walking 1.3',Ft(1.3)*1.0/Fp,.8); say('bolt tension / preload, W4D, 1.3 x 1.3 on the block',Ft(1.69)/Fp,.8); say('bolt tension / tension resistance, roll-over at 10 g (assumed)',Ft(10)/(.9*1000e6*As/1.25),1); say('sideways 10 g by bolt shear alone (threads in the plane, friction ignored)',10*w/4*1.5/(.5*1000e6*As/1.25),1)
say('one block hung on two diagonal bolts (two lost), 1.69 g / resistance',1.69*w/2*1.5/(.9*1000e6*As/1.25),1)
say('deck bending between stiffeners from one bolt at 10 g, 100 mm nut plate',6*.16*Ft(10)/FTBW**2/MPa,650,'MPa')
# rock strike: one block set down on a rock while the machine rests on its belly at that point
P_=.25*76.5e3*G; say('block on a rock point carrying a quarter of the machine: pressure on the deck over one block',P_/(BL['lx']*BL['ly'])/MPa,None,'MPa'); say('   web and bulkhead shear for that load, 8 mm plates, one block perimeter half supported',P_/((BL['lx']+BL['ly'])*.008)/MPa,650/math.sqrt(3)/1.21,'MPa')
# ---- holes in the bottom deck, fatigue: level gait stress range in the deck at the ballast
B=json.load(open(H/'results_frame_ballast.json'))['R']; a_,b_=[max(v[0] for k,v in X.items() if k.startswith('spine') and v[1]==180 and 'lift' not in k and 'pull' not in k) for X in (F,B)]; say('spine stress, worst case, without ballast',a_,180,'MPa'); say('spine stress, worst case, with 6.5 t ballast at the same 76.5 t',b_,180,'MPa')
print(' package B keep-out: blocks lie outside the closed bottom deck, within 0.80 m of the centre line; only the nut plates and bolt ends stand 45 mm above the deck inside the frame. Drains must leave at |y| above 0.85 m'); print(' the deck is not welded to: holes 26 mm, loose nut plates')
# deck stress range at the ballast over one gait cycle, corners of the bottom deck, 1.3 on every step, worst push direction, 6.5 t fitted
Mm,cgw=cf.f.masses(C,'walk'); mt=N*mb; gf=1+P['calc']['mass_growth_allowance']; W=Mm*G; _,yb,Iy=cf.sec(.75)
def cyc(phases,shifts,deg,az):
    CL=dict(C); CL['gait']=dict(C['gait'],phases=phases,body_shift_xy_per_phase=shifts); sh=np.array(shifts,float); out=[]; t=math.tan(math.radians(deg)); u=np.array([math.cos(az),math.sin(az)]); g=np.array([t*u[0],t*u[1],-1.])
    pm=cf.massload('walk',g,1.3); pm=[(p,F*(1-mt/Mm)) for p,F in pm]+[(np.array([np.mean(xs),0.,zc]),mt*G*1.3*g)]; Wt=-sum(F for _,F in pm); q0=sum(p*(-F[2]) for p,F in pm)/Wt[2]
    for ph in range(len(phases)):
        for fr in (0,.5,1):
            ft=cf.f.gait_feet(CL,ph,fr); up=C['gait']['uphill_shift_m'] if deg>=20 else 0.; b=[ft[i]-sh[ph]+up*u for i in ft]; Lz=np.array(cf.f.loads(b,q0[:2]+q0[2]*t*u,Wt[2])); fr_=[np.array([Wt[0]*n/Lz.sum(),Wt[1]*n/Lz.sum(),n]) for n in Lz]
            sp=np.array(b); d_=sp-sp.mean(0); mz=-(sum(np.cross(p,F)[2] for p,F in pm)+sum(p[0]*F[1]-p[1]*F[0] for p,F in zip(b,fr_))); Q=pm+[((p[0],p[1],0.),F+mz/(d_**2).sum()*np.array([-e[1],e[0],0])) for p,F,e in zip(b,fr_,d_)]
            el=cf.solve(Q)[1]; row=[]
            for e,q in enumerate(el):
                if cf.XN[e+1]<xs[0]-.3 or cf.XN[e]>xs[-1]+.3: continue
                for my,mzz,nn in ((-q[4],-q[5],-q[0]),(q[10],q[11],q[6])): row+=[nn/cf.As+my*yb/Iy*sy+mzz*(BL['ly']+.015)/cf.Iz*sz for sy in (1,) for sz in (1,-1)]
            out.append(row)
    o=np.array(out); return float(np.ptp(o,0).max()*1.10/MPa)
lv=(C['gait_level']['pairs'],C['gait']['body_shift_xy_per_phase'][:4]); sl=(C['gait']['phases'],C['gait']['body_shift_xy_per_phase']); rg={}
for deg,(ph,sh) in ((0,lv),(10,lv),(25,sl)): rg[deg]=max(cyc(ph,sh,deg,math.radians(a)) for a in range(0,360,45))
net=FW/(FW-4*.026); D=sum(675000*SLOPES[d]*2*(rg[d]*net/(90/1.35))**3/2e6 for d in rg); print(' deck stress range at the ballast in one gait cycle, MPa, by slope:',{d:round(v) for d,v in rg.items()}); say('fatigue at the bolt holes, category 90, two full ranges a gait cycle, 5 000 h, damage',D,1)
p_=P_/(BL['lx']*BL['ly']); say('deck bending between stiffeners under that rock load, block bearing on full-face packers',p_*.30**2/(2*FTBW**2)/MPa,650/1.21,'MPa')
json.dump(R,open(H/'results_ballast.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if isinstance(v,tuple) and v[3]=='FAIL'])
