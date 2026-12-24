"""Whole-body vibration at the seat: rigid machine on its feet, fore-aft + pitch and sideways + roll, steady response to cutting force harmonics.
Replaces the first estimate, which multiplied force/mass by the resonance factor only and left out (frequency ratio)^2. That overstated motion below resonance and
hid the real problem, which is resonance itself. Frequency weighting Wd typed from memory of ISO 2631-1, TO VERIFY. Stiffness, damping and force content are assumed (A). About 5 s."""
import sys,json,math,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); sys.dont_write_bytecode=True; from machine import f,P,M
c=M(); m,cg=f.masses(c,'mine'); L=json.load(open(H.parent/'loads/loads.json')); Fw=L['M1_LC1']['tool_force_resultant_incl_1.25']/1.25*1e3; D=P['duty']['time_split']; F0=np.array([l['foot'] for l in c['legs']],float)
SIP=np.array([.80,1.15,3.57]); TP=np.array([c['tool']['cut_points']['high'][0],0,c['tool']['cut_points']['high'][2]]); z=.10; WALK=.35*1.4; TW=(D['repositioning_walking']+D['clearing'])*8; TC=D['cutting']*8; SEAT=1.0   # damping ratio (A); 0.35 m/s2 weighted walking limit x 1.4; seat passes fore-aft motion unchanged
def inertia(a,b): return sum(i['kg']*1.15*((i.get('pos_mine',i['pos'])[a]-cg[a])**2+(i.get('pos_mine',i['pos'])[b]-cg[b])**2+.8) for i in c['masses'])
WD=np.array([[.5,.853],[.63,.944],[.8,.992],[1,1.011],[1.25,1.008],[1.6,.968],[2,.89],[2.5,.776],[3.15,.642],[4,.512],[5,.409],[6.3,.323],[8,.253],[10,.212],[20,.1]])
wd=lambda fr: np.exp(np.interp(math.log(fr),np.log(WD[:,0]),np.log(WD[:,1])))
def model(kh,kv,a):          # a=0 fore-aft, a=1 sideways; state = horizontal move of mass centre, rotation
    zc=cg[2]; d=F0[:,a]-cg[a]; K=np.array([[8*kh,8*kh*zc],[8*kh*zc,8*kh*zc**2+kv*(d**2).sum()-m*9.81*zc]]); return np.diag([m,inertia(a,2)]),K
def freqs(kh,kv,a): A,K=model(kh,kv,a); return np.sqrt(np.linalg.eigvals(np.linalg.solve(A,K)).real)/2/math.pi
def seat(fr,kh,kv,a):        # weighted rms m/s2 x 1.4 at the seat per newton amplitude; force horizontal or vertical at the tool, whichever is worse. rotation positive moves points above the mass centre backwards
    A,K=model(kh,kv,a); w=2*math.pi*fr; Z=-w*w*A+K*(1+2j*z); best=0
    for F in (np.array([1,-(TP[2]-cg[2])]),np.array([0,(TP[a]-cg[a])])): x=np.linalg.solve(Z,F); best=max(best,abs(x[0]-x[1]*(SIP[2]-cg[2]))*w*w)
    return best/math.sqrt(2)*wd(fr)*1.4*SEAT
ISO=.8   # Hz, fore-aft and sideways slide under the seat cradle (0.8 Hz is the practical lower limit quoted from ASABE, search excerpt)
tr=lambda r,q=.2: math.sqrt((1+(2*q*r)**2)/((1-r*r)**2+(2*q*r)**2))
def cut(swing,mix,rpm,kh,kv,a,iso=False): return Fw*swing*math.sqrt(sum((q*seat(k*rpm/60,kh,kv,a)*(tr(k*rpm/60/ISO) if iso else 1))**2 for k,q in mix.items()))
MIX={'all at drum speed':{1:1.},'half at drum speed, rest at 2 and 3 times':{1:.85,2:.4,3:.34}}      # amplitudes, squares sum to 1 (A)
hours=lambda a: min(TC,(.25*8-WALK**2*TW)/a**2)
A8=lambda a,t=TC: math.sqrt((a*a*t+WALK**2*TW)/8)
if __name__=='__main__':
    O={}; print(f'cutting force {Fw/1e3:.0f} kN, mass {m:.0f} kg, pitch inertia {inertia(0,2)/1e3:.0f}, roll inertia {inertia(1,2)/1e3:.0f} t m2')
    print('  yaw oil spring from package B gives about 1.1 MN/m fore-aft per foot; swept 0.7-3 fore-aft, 1.5-6 sideways, 5-15 vertical')
    KX,KY,KV=(.7e6,1.06e6,1.5e6,2e6,3e6),(1.5e6,3e6,6e6),(5e6,10e6,14.8e6); print('  natural frequencies, Hz: fore-aft',[f'{freqs(k,10e6,0).min():.2f}' for k in KX],'sideways',[f'{freqs(k,10e6,1).min():.2f}' for k in KY])
    cases=[(k,v,0) for k in KX for v in KV]+[(k,v,1) for k in KY for v in KV]
    for n,mix in MIX.items():
        for sw in (.25,.5):
            r=[cut(sw,mix,65,*x) for x in cases]; w=max(r); best=[min(cut(sw,mix,rp,*x) for rp in range(45,66)) for x in cases]; b=max(best); O[f'{n}, {sw}']=dict(worst=round(w,2),median=round(float(np.median(r)),2),A8=round(A8(w),2),hours=round(hours(w),1),tuned=round(b,2),A8_tuned=round(A8(b),2),hours_tuned=round(hours(b),1))
            i0=max(cut(sw,mix,65,*x,iso=True) for x in cases); ib=max(min(cut(sw,mix,rp,*x,iso=True) for rp in range(45,66)) for x in cases); O[f'{n}, {sw}'].update(iso=round(i0,2),A8_iso=round(A8(i0),2),hours_iso=round(hours(i0),1),both=round(ib,2),A8_both=round(A8(ib),2),hours_both=round(hours(ib),1)); print(f'    with the {ISO} Hz slide: 65 rpm {i0:.2f}, A(8) {A8(i0):.2f}, {hours(i0):.1f} h; slide and best speed {ib:.2f}, A(8) {A8(ib):.2f}, {hours(ib):.1f} h')
            print(f'  swing +/-{sw*100:.0f} %, {n}: at 65 rpm {min(r):.2f}-{w:.2f} m/s2 (median {np.median(r):.2f}), worst A(8) {A8(w):.2f}, cutting allowed {hours(w):.1f} h; best speed 45-65 rpm for each stiffness: worst {b:.2f}, A(8) {A8(b):.2f}, {hours(b):.1f} h')
    w=Fw*.25*max(max(seat(fr,*x) for fr in np.arange(.8,6,.05)) for x in cases); O['bound']=dict(worst=round(w,2),hours=round(hours(w),1)); print(f'  bound, +/-25 % all at a resonance: {w:.2f} m/s2, cutting allowed {hours(w):.1f} h')
    O['table']={}
    for a in (.4,.56,.7,.9,1.2,1.5): O['table'][a]=round(hours(a),1); print(f'  measured cutting value {a} m/s2: cutting allowed {hours(a):.1f} h a shift of {TC:.1f} (with walking and clearing at {WALK:.2f} for {TW:.1f} h)')
    for fs in (.8,1.5): print(f'  fore-aft seat isolator at {fs} Hz passes', ' / '.join(f'{tr(fr/fs):.2f}' for fr in (1.08,1.5,2.17,3.25)),'of the motion at 1.08 / 1.5 / 2.17 / 3.25 Hz'); O[f'iso_{fs}']=[round(tr(fr/fs),2) for fr in (1.08,1.5,2.17,3.25)]
    print(f'  slide travel: static {9.81*math.sin(math.radians(5))/(2*math.pi*ISO)**2*1e3:.0f} mm at 5 deg of pitch; 1.0 m/s2 rms at 1.08 Hz adds {1.0*1.414/(2*math.pi*1.08)**2*1e3:.0f} mm')
    json.dump(O,open(H/'vibration.json','w'),indent=1)
