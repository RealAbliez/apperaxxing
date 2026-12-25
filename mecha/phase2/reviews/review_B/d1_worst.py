"""Own free rolls at 90 t, frame and ground tube by tube. Arguments: law tear kf mu  then slope,dir,w0,md ... ; prints cab clearance to the ground (corners, m), tube intrusion into the cab box (m, >0 inside), forces."""
import sys,time; from d1_roll import *
law=int(sys.argv[1]); tear,kf,mu=map(float,sys.argv[2:5]); hard=sys.argv[5]=='hard'; kt=float(sys.argv[6]); import os; EL,DT=map(float,os.environ.get('MESH','.8,6e-5').split(',')); fr=frame(el=EL,dt=DT,kt=kt)
B=lambda o,k:'/'.join(f'{v/1e3:.0f}' for v in (lambda q:(np.abs(q[:,[0,3]]).max(),np.abs(q[:,[1,4]]).max(),q[:,2].max(),-q[:,5].min()))(o[9][[k,2+k]]))     # base order bML bBL bMR bBR; force of the tube on the hip frame is as listed (f of the node), kN
for a in sys.argv[7:]:
    al,ph,w0,md=map(float,a.split(',')); t=time.time(); o=roll(fr,al,ph,w0,int(md),law,tear,mu,kf,hard,T=8.,dt=DT); h=o[0]; j=o[8]
    print(f"law {law} tear {tear} kf {kf} mu {mu} kt {kt} {a:16s} clr {o[1]:6.2f} m, tube in cab {o[2]:5.2f}, cab force {o[4]/1e3:5.0f} kN work {o[5]/1e3:4.0f} kJ, frame energy by balance {h[-1,11]+h[0,8]-h[-1,8]:5.0f} (by hinges {o[6]/1e3:5.0f}) kJ, peak tube-ground {o[7]/1e3:5.0f} kN, slew pull {j[1,0]/1e3:5.0f} side {j[2,0]/1e3:5.0f}, hinge {o[10].max():.2f}, feet mid/rear max |x|,|y|,up,down {B(o,0)} / {B(o,1)}, end {h[-1,0]:.1f} s {h[-1,1]:.0f} deg KE {h[-1,8]:.0f}; {time.time()-t:.0f} s",flush=True)
