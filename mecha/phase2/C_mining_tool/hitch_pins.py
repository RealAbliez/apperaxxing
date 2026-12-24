"""Package C: what the hitch load pins read, and what the PL e feed limiter needs from them. Free body: hitch and cutter, held by two wrist pins (left, right) and the tilt rod pin.
Tool force at the drum centre in the arm plane, side share 0.2, every pose of calc.py. Readings are tared with the arm free. Writes hitch_pins_data.json. Run: python hitch_pins.py (about 5 s)"""
import io,json,math,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import calc as K
A=K.A; O={}; TRIP=100.; PEAK=180.; SPR=.44; GAIN=.01; FR=.03   # trip push; wrist boss spacing; bridge gain error 1 % (A); tilt cylinder friction 3 % of its force (A)
rows=[]
for k,(q,_) in K.Q.items():
    p=A.pts(q); ar=A.arms(q)['tilt'][1]; lv=p['D']-p['W']; x,y=A.tilt(q[1],q[2],p['W']); u=(y-x)/np.hypot(*(y-x))
    for d in range(0,360,5):
        e=TRIP*np.array([math.cos(math.radians(d)),math.sin(math.radians(d))]); f=-(lv[0]*e[1]-lv[1]*e[0])/ar; R=e+f*u; s=.2*TRIP*lv/SPR   # R: both wrist pins together; f: tilt rod
        rows.append((k,d,np.hypot(*R),abs(f),np.hypot(*(R/2+s)),np.hypot(*(R/2-s)),GAIN*(np.abs(R/2+s)+np.abs(R/2-s)),GAIN*abs(f)*np.abs(u),FR*abs(f)))
rr=np.array([x[2:6] for x in rows]); g1=np.array([np.hypot(*(x[6]+x[7])) for x in rows]); g2=np.array([np.hypot(*x[6])+x[8] for x in rows])
i=int(rr[:,0].argmin()); j=int(rr[:,0].argmax())
print(f"tool push {TRIP:.0f} kN: both wrist pins together read {rr[i,0]:.0f} ({rows[i][0]}, {rows[i][1]} deg) to {rr[j,0]:.0f} kN ({rows[j][0]}, {rows[j][1]} deg), because the tilt cylinder pulls on the same joint (up to {rr[:,1].max():.0f} kN)")
print(f"  so a trip on the wrist pins alone would act at a push of {TRIP*TRIP/rr[j,0]:.0f} to {TRIP*TRIP/rr[i,0]:.0f} kN; share of poses and directions read too low: {np.mean(rr[:,0]<TRIP):.0%}")
print(f"  one side only, side share 0.2: twice the lower side reads {2*np.minimum(rr[:,2],rr[:,3]).min():.0f} to {2*np.minimum(rr[:,2],rr[:,3]).max():.0f} kN")
print(f"  push from wrist pins plus a tilt rod pin, tared, 1 % gain error on every bridge, all adding up: error at most {g1.max():.1f} kN; with tilt pressure instead of the pin (3 % friction): {g2.max():.1f} kN")
W=A.GROW*(K.m['cutter']+K.m['hitch'])*9.81e-3; print(f"  free-arm check before each pass: hitch and cutter weigh {W:.0f} kN, seen by every channel")
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import lugs_welds as LW_
TW,TT=A.LG['wrist']['t']*1e3,A.LG['tilt']['t']*1e3; FW,FT_=LW_.P_['W']['M2'][0],LW_.Ft; PKF=PEAK/A.FM['M2']; print('fit and pin strength, wrist and tilt loads scaled from M2 to the fast trip peak'); pi=math.pi
for n,F,d,L,planes in ((f'wrist pin, one each side: stick boss {TW:.0f} + gap 5 + hitch boss {TW:.0f} mm',FW*PKF,130,2*TW+5,1),(f'tilt rod pin on the hitch horn: cheeks 2 x {TT/2:.0f}, cylinder eye 110 (A), gaps 10 mm',FT_*PKF,120,TT+120,2)):
    bore,gr=40,2; di=d-2*gr; At=pi/4*(di*di-bore*bore); I_=pi/64*(di**4-bore**4); M=F*1e3*(TW/2+5)/2 if planes==1 else F*1e3/2*(TT/4+5+110/4); tau=F*1e3/planes/At; b_=M*di/2/I_; print(f"  {n}: diameter {d}, bore {bore}, sensing groove {gr} mm deep (A): grip {L:.0f} mm, about {L+60:.0f} long with keeper and connector; at the fast trip peak shear {tau:.0f} (150), bending {b_:.0f} (350) MPa"); O[n.split(',')[0].split(' on')[0]]=dict(diameter=d,length_mm=round(L+60),shear=round(tau),bending=round(b_))
print(f'  free width between the hitch bosses {440-2*TW:.0f} mm (shear planes 440 mm apart): both pins are drawn outwards, no clash at the wrist')
# single-axis pins only
s1=np.array([.2*TRIP*np.hypot(*(A.pts(q)['D']-A.pts(q)['W']))/SPR for q,_ in K.Q.values()]).max(); print(f"single-axis pins at right angles, one in each wrist boss: the 20 % side force shifts {s1:.0f} kN from one boss to the other, more than the trip can tolerate, and there is no second channel: rejected")
w=[]; REL=dict(lift=2*614,stick=2*314,tilt=570)          # pin measuring ranges, about cylinder force at 350 bar rounded down to M2 use (A)
for k,(q,_) in K.Q.items():
    p=A.pts(q); G=[]
    for jj,J in (('lift','S'),('stick','E'),('tilt','W')): lv=p['D']-p[J]; G.append([lv[1]/A.arms(q)[jj][1],-lv[0]/A.arms(q)[jj][1]])
    G=np.array(G); Gi=np.linalg.pinv(G)
    for d in range(0,360,5):
        e=TRIP*np.array([math.cos(math.radians(d)),math.sin(math.radians(d))]); c=G@e; er=[np.hypot(*(Gi@(np.array(sg)*(GAIN*np.abs(c)+.0025*np.array(list(REL.values())))))) for sg in ((1,1,1),(1,1,-1),(1,-1,1),(-1,1,1))]; w.append((max(er),k,d,np.linalg.cond(G)))
b=max(w); print(f"single-axis pins in the rod eyes of all five arm cylinders (load always along the cylinder): push found from the three joint moments; error with 1 % gain and 0.25 % range error {b[0]:.1f} kN at worst ({b[1]}, {b[2]} deg), median {np.median([x[0] for x in w]):.1f}"); FB=dict(worst_error_kN=round(b[0],1),pose=b[1],median_error_kN=round(float(np.median([x[0] for x in w])),1)); O0=dict(O)
O=dict(**O0,single_axis_fallback=FB,trip_push_kN=TRIP,wrist_pins_together_kN=[round(rr[i,0]),round(rr[j,0])],tilt_rod_kN=round(rr[:,1].max()),wrist_only_trip_at_push_kN=[round(TRIP**2/rr[j,0]),round(TRIP**2/rr[i,0])],read_low_share=round(float(np.mean(rr[:,0]<TRIP)),2),error_three_pins_kN=round(float(g1.max()),1),error_tilt_pressure_kN=round(float(g2.max()),1),check_weight_kN=round(W),pins=dict(wrist='2, diameter 130 mm',tilt_rod='1, diameter 120 mm'),bridges_per_pin=2,axes=2)
json.dump(O,open(A.HERE/'hitch_pins_data.json','w'),indent=1)
