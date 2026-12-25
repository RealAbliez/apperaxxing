"""Pull at the slew joint, forward falls on 10 deg, directions -30 to 30 in steps of 5, blade holding (hard) or giving way; time step halved for the worst one."""
import warnings; warnings.filterwarnings('ignore'); from d1_pads import *
for hard in (True,False):
    o=[(-one(10,ph,w,0,hard=hard)[5][1,2]/1e3,ph,w) for ph in range(-30,31,5) for w in (.3,.6)]; b=max(o); q=one(10,b[1],b[2],0,hard=hard,dt=1e-4)[5][1]/1e3; print('blade holds' if hard else 'blade gives way',f'pull {b[0]:.0f} kN at {b[1:]}; with a quarter time step {-q[2]:.0f}, sideways {math.hypot(q[0],q[1]):.0f}, overturning {math.hypot(q[3],q[4]):.0f}, twist {q[5]:.0f}; next',[round(z[0]) for z in sorted(o)[-6:-1]],flush=True)
