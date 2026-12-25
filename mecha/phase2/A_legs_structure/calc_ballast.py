"""Removable steel ballast under the hip frame (D-22): size, centre, how many blocks, bolts, belly clearance, handling, stability shift. Run after calc_frame.py, BAL=14 calc_frame.py and calc_torso_fe.py. Run: python calc_ballast.py"""
from spectrum import *; from design import *
import calc_frame as cf
MPa=1e6; G=9.81; RHOs=7850; R={}
def say(n,v,lim=None,u='-',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f'{n:88s} {v:9.2f} {u:4s}'+(f' limit {lim:g}  {ok}' if lim is not None else ''))
nr,nc=BL['n']; mb=BL['lx']*BL['ly']*BL['t']*RHOs-4*math.pi/4*(.052**2*.030+.027**2*.11)*RHOs; N=nr*nc; hang=.0; zc=FZB-BL['gap']-BL['t']/2; xs=[BL['x0']+BL['pitch']*(i+.5) for i in range(nr)]
print(f"== {N} blocks {BL['ly']*1e3:.0f} x {BL['lx']*1e3:.0f} x {BL['t']*1e3:.0f} mm, {nc} across, {nr} rows"); say('one block',mb,500,'kg'); say('full set',N*mb,6500,'kg')
print(f" full set centre x {np.mean(xs):.2f}, y 0, z {zc:.2f} m; rows at x",[round(x,2) for x in xs]); R['centre']=[float(np.mean(xs)),0.,zc]
print(' fewer rows, rearmost kept (rows, kg, centre x):',[(k,round(k*nc*mb),round(float(np.mean(xs[:k])),2)) for k in range(nr,0,-1)]); R['part sets, rows/kg/x']=[(k,k*nc*mb,float(np.mean(xs[:k]))) for k in range(nr,0,-1)]
# ---- how much is needed: master list WITHOUT its ballast line, plus changes agreed or calculated since that list was written. No growth allowance anywhere: weight that may never come must not be counted on
LEG0=2242.      # leg structure in the master list (revision 4)
F=json.load(open(H/'results_frame.json'))['R']; ms=[i for i in C['masses'] if not i['name'].startswith('ballast')]; kg=lambda n: sum(i['kg'] for i in ms if i['name'].startswith(n)); m0=sum(i['kg'] for i in ms); fitted=sum(i['kg'] for i in C['masses'])-m0; power=sum(kg(n) for n in ('engine','cooling','pumps','fuel','hydraulic oil','central valves'))
dl=[('hip frame with catcher lip ring (A)',F['hip frame mass'][0]-kg('hip frame'),-.2,1.7),('torso with catcher hook ring (A)',F['torso frame mass'][0]-kg('torso frame'),1.0,2.6),('stronger cab, 2 507 kg (D)',2507-kg('cab'),.9,3.9),('power group (B, D-42)',6773-power,-2.4,2.2),('leg services 1 103 kg a leg (B, D-47)',8*(1103-1215),-.25,1.5),('water 350 l instead of 700 (D-40)',-350,-1.0,2.3),('rake arm (C, D-46)',2097-kg('brace and rake'),2.9,2.3),('outer roll frame, S960 (D, D-48)',5327,-1.65,4.82),('legs as package G has them today',8*(json.load(open(H.parent/'G_leg_structure/results_mass.json'))['leg_total']-LEG0),-.25,1.5),('new arm, boom, stick and hitch 6 302 kg (H, D-38)',6302-6600,3.0,4.7)]; add=sum(k for _,k,*_ in dl); print(f' master list without ballast {m0} kg; changes since, kg:',{n:round(k) for n,k,*_ in dl},'total',round(add)); pass
fuel=.7*550*.84; cut=m0+add-350-fuel; need=72000-cut; print(f' lightest cutting weight without ballast: {m0} {add:+.0f} - water 350 - 70 % of fuel {fuel:.0f} = {cut:.0f} kg'); k=2*math.ceil(max(need,0)/mb/2); say('ballast needed for 72 t at the lightest cutting state, today\'s estimates',need,N*mb,'kg'); print(f' that is {k} blocks in left and right pairs; the master list carries {fitted:.0f} kg'); R['needed']=need; R['blocks today']=k; R['lightest cutting weight without ballast']=cut
mx=m0+add+k*mb; print(' changes to the list, kg:',{n:round(k_) for n,k_,*_ in dl},'sum',round(add)); R['changes']={n:k_ for n,k_,*_ in dl}; say('ready to work with those blocks, tanks full',mx/1e3,76.5,'t'); say('list as it stands with ten blocks, tanks full',(m0+add+10*mb)/1e3,76.5,'t'); say('all 14 blocks would be over the ceiling by',(m0+add+14*mb-76500)/1e3,None,'t')
M_,cg=f.masses(C,'walk'); M_=sum(i['kg'] for i in C['masses'])
def cog(kgb,n):
    x=np.mean(np.repeat(xs,nc)[:n]) if n else 0.; W_=[(M_,cg[0],cg[2]),(-fitted,-3.55,1.19),(kgb,x,zc)]+[(k_,x_,z_) for _,k_,x_,z_ in dl]; t=sum(w[0] for w in W_); return sum(w[0]*w[1] for w in W_)/t,sum(w[0]*w[2] for w in W_)/t
print(' walking centre of mass, x and z:',{f'{n} blocks':[round(float(v),2) for v in cog(n*mb,n)] for n in (0,k,10)}); R['cog']={n:[float(v) for v in cog(n*mb,n)] for n in (0,k,10)}
# ---- clearance
low=FZB-BL['gap']-BL['t']; say('underside of the ballast at nominal stance (E assumes 1.05 m)',low,1.05,'m',False); print(' lowest belly gap in E gait results is with 1.05 m, so the ballast adds 0.07 m to it. Bolt heads are sunk 30 mm into the blocks')
say('ballast edge inside the spine side, each side',FW/2-BL['ly']-.015,.10,'m',False)
# ---- bolts: 4 x M24-10.9 a block into loose nut plates inside the box; two keeper bars a row take fore-aft knocks
As=353e-6; Fp=.7*1000e6*As; w=mb*G
Ft=lambda n: n*w*1.0/4*1.5      # 1.5: uneven share between four bolts
say('bolt tension / preload, walking 1.3',Ft(1.3)*1.0/Fp,.8); say('bolt tension / preload, W4D, 1.3 x 1.3 on the block',Ft(1.69)/Fp,.8); say('bolt tension / tension resistance, roll-over at 10 g (assumed)',Ft(10)/(.9*1000e6*As/1.25),1); say('sideways 10 g by bolt shear alone (threads in the plane, friction ignored)',10*w/4*1.5/(.5*1000e6*As/1.25),1)
say('one block hung on two diagonal bolts (two lost), 1.69 g / resistance',1.69*w/2*1.5/(.9*1000e6*As/1.25),1)
say('deck bending between stiffeners from one bolt at 10 g, 100 mm nut plate',6*.16*Ft(10)/FTM**2/MPa,650,'MPa')
# rock strike: one block set down on a rock while the machine rests on its belly at that point
P_=.25*76.5e3*G; say('block on a rock point carrying a quarter of the machine: pressure on the deck over one block',P_/(BL['lx']*BL['ly'])/MPa,None,'MPa'); say('   web and bulkhead shear for that load, 8 mm plates, one block perimeter half supported',P_/((BL['lx']+BL['ly'])*.008)/MPa,650/math.sqrt(3)/1.21,'MPa')
# ---- holes in the bottom deck, fatigue: level gait stress range in the deck at the ballast
B=json.load(open(H/'results_frame_ballast14.json'))['R']; a_,b_=[max(v[0] for k,v in X.items() if k.startswith('spine') and v[1]==180 and 'lift' not in k and 'pull' not in k) for X in (F,B)]; say('spine stress, worst case, with the master list of ten blocks',a_,180,'MPa'); say('spine stress, worst case, with all 14 blocks at the same 76.5 t',b_,180,'MPa')
print(' package B keep-out: blocks lie outside the closed bottom deck, within 0.80 m of the centre line; only the nut plates and bolt ends stand 45 mm above the deck inside the frame. Drains must leave at |y| above 0.85 m'); print(' the deck is not welded to: holes 26 mm, loose nut plates')
# deck stress range at the ballast over one gait cycle, corners of the bottom deck, 1.3 on every step, worst push direction, 6.5 t fitted
Mm,cgw=cf.f.masses(C,'walk'); mt=N*mb-fitted*KM;      # blocks beyond those already in the list
W=Mm*G; _,yb,Iy=cf.sec(.75)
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
p_=P_/(BL['lx']*BL['ly']); say('deck bending between stiffeners under that rock load, block bearing on full-face packers',p_*.30**2/(2*FTM**2)/MPa,650/1.21,'MPa')
json.dump(R,open(H/'results_ballast.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if isinstance(v,tuple) and v[3]=='FAIL'])
