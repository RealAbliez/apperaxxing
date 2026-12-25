"""Own push curves of D's frame (set 108): force and energy at 0.3, 0.9 m and beyond, against package D's curves."""
import sys,json,time; from d1_roll import *
J=json.load(open(H.parents[1]/'D_cockpit_safety/roll_frame_fe.json')); fr=frame(el=.8,dt=6e-5); print(len(fr['X']),'nodes',len(fr['c']),'elements',round(fr['mass']),'kg'); D=float(sys.argv[1]) if len(sys.argv)>1 else .9; laws=[int(q) for q in sys.argv[2].split(',')] if len(sys.argv)>2 else [0,1]
for n,(p,d) in CASES.items():
    q=J.get(f'{n} | dyn 0.5 s | 108 t') or J[f'{n} | 108 t']; c=np.array(q['curve_mm_kN_kJ_strain']); f=lambda x,j:np.interp(x,c[:,0],c[:,j]); print(f"{n:26s} D: peak {q['peak_kN']:.0f}, F(.9) {f(900,1):.0f}, energy at .3/.9 m {f(300,2):.0f}/{f(900,2):.0f} kJ, plastic strain {f(900,3):.2f}")
    for law in laws:
        t0=time.time(); o=push(fr,p,d,law,D=D,dt=6e-5); h=o[0]; k=np.convolve(h[:,2],np.ones(5)/5,'same'); g=lambda x,j:np.interp(x,h[:,1],h[:,j]); print(f"{'':26s} mine, law {law}: peak {k.max():.0f}, F(.9) {np.interp(.88,h[:,1],k):.0f}, energy "+'/'.join(f'{g(x,3):.0f}' for x in np.r_[.3,.9,np.arange(1.5,D+.1,.6)] if x<=D+.01)+f", hinge turn at .3/.9 m {g(.3,4):.2f}/{g(.9,4):.2f}; {time.time()-t0:.0f} s",flush=True)
