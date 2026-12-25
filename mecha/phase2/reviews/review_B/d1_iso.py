"""The outer frame taken as the ROPS at 90 t: own push curves for the three directions of ISO 3471, against 900 kN + 183 kJ sideways, 1 765 kN down, 720 kN lengthways. Each push on a new frame, not in sequence."""
from d1_roll import *
fr=frame(el=.8,dt=6e-5)
for n,p,d,F,U in (('sideways, mid pad',['tML'],(0,-1,0),900,183),('sideways, front pad',['fL'],(0,-1,0),900,183),('sideways, rear pad',['tBL'],(0,-1,0),900,183),('down, four hoop pads',['tML','tMR','tBL','tBR'],(0,0,-1),1765,0),('down, front pads',['fL','fR'],(0,0,-1),1765,0),('lengthways from the front, front pads',['fL','fR'],(-1,0,0),720,0),('lengthways from the rear, rear pads',['tBL','tBR'],(1,0,0),720,0),('lengthways, one front pad',['fL'],(-1,0,0),720,0)):
    for law in (0,1):
        h=push(fr,p,d,law,D=.6,dt=6e-5)[0]; k=np.convolve(h[:,2],np.ones(5)/5,'same'); i=np.argmax(k>=F) if (k>=F).any() else -1; j=np.argmax(h[:,3]>=U); print(f"{n:38s} law {law}: peak {k.max():5.0f} kN at {1e3*h[k.argmax(),1]:3.0f} mm; needed {F} reached at {1e3*h[i,1] if i>=0 else -1:.0f} mm"+(f", {U} kJ at {1e3*h[j,1]:.0f} mm" if U else ''),flush=True)
