"""Where to measure foot load (package E, SF03): knee pin, tibia wall, or two gauge bridges inside the bored ankle stud. Run: python calc_ankle.py"""
from legforce import *; from design import *; from calc_leg import CS,tib,th_,tb,tz
MPa=1e6; E_=210e9; PI=math.pi; R={}
def out(n,v): R[n]=float(v)
print('\n== foot load measurement: signal at 20 kN and at W4')
f20=grid(20e3,KH,DZ)[0]; w4=CS['W4'][0]
kn=np.linalg.norm(f20['kneepin'],axis=1)/20e3; print(f' knee pin: resultant {kn.min():.2f} to {kn.max():.2f} times the foot load, depending on pose and push direction'); out('knee pin resultant / foot load, min',kn.min()); out('knee pin resultant / foot load, max',kn.max())
x=1.2; ax=20e3/box(th_(x),tb(x),*tz(x))[0]/E_*1e6; bd=abs(tib(f20,x,True)).max()/E_*1e6; print(f' tibia wall at x {x} m: axial {ax:.1f} microstrain at 20 kN, bending up to {bd:.0f} at the same time ({bd/ax:.0f} times the wanted signal)'); out('tibia bending / axial strain',bd/ax)
# bored neck: gauges bonded in the bore, 0.105 m from the ball centre
A=PI/4*(NECK**2-SBORE**2); I=PI/64*(NECK**4-SBORE**4); LG_=.105; RAT=500e3; e0=.005*RAT; bal=.01
for n,N,k in (('20 kN',20e3,KH),('W1',N1,KH),('W4',N4,T20)):
    a_=N/A/E_*1e6; b_=k*N*LG_*(SBORE/2)/I/E_*1e6; err=math.hypot(e0,bal*b_/1.3/a_*N); print(f' stud bore, {n}: axial {a_:.0f} microstrain, bending at the gauges {b_:.0f}; error +/-{err/1e3:.1f} kN = {err/N*100:.1f} %'); out(f'stud error {n}, kN',err/1e3)
print(f'   assumed: 0.5 % of a 500 kN rating after zeroing in the air ({e0/1e3:.1f} kN) and 1 % of bending left over after gauges at 0/90/180/270 deg cancel it; bridge output at 500 kN about {RAT/A/E_*2*2.6/4*1e3:.2f} mV/V')
th=np.radians(np.arange(0,34)); hi=np.cos(th)+KH*np.sin(th); lo=np.cos(th)-KH*np.sin(th); print(f' stud leaning up to 33 deg with {KH} sideways load: reads {lo.min():.2f} to {hi.max():.2f} of the vertical load. Set the 20 kN threshold at {math.ceil((20*hi.max()+e0/1e3)*2)/2:.1f} kN'); out('threshold, kN',20*hi.max()+e0/1e3)
json.dump(R,open(H/'results_ankle.json','w'),indent=1)
