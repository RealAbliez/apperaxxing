"""Package A design dimensions (m, kg). The only place where plate sizes, pins and hand-weighed parts live. Steel 7850 kg/m3."""
import math; RHO=7850.; PI=math.pi
cyl=lambda od,L,id=0.: RHO*PI/4*(od**2-id**2)*L; pl=lambda *a: RHO*math.prod(a)
# --- FEMUR: closed box 400 wide with a hub tube at each end. s from hip pin, n from the pin line
FB=.40; FTOP=((.10,.25,.45,.60,1.40,1.85),(.180,.24,.31,.33,.31,.17)); FBOT=((.10,.25,.45,1.30,1.85),(-.180,-.19,-.19,-.19,-.16))
FTF,FTW=.018,.018; FTF2,FTW2=.016,.016; FZ0,FZ=.40,.40      # 18 mm plate for s < 0.40, 16 mm flange and web beyond
# --- TIBIA: two cheeks straddling the femur hub, running on as the webs. x from knee pin
XH=.52; TB=((.0,XH,1.50),(.50,.50,.26)); TH=((.15,XH,1.50),(.34,.50,.22)); TTW1,TTF1=.021,.020; TTW2,TTF2=.010,.014; TZ=float(__import__('os').environ.get('TZ',.92)); TOPEN=(.0,TZ)   # inner flange absent here: knee cylinder enters
# --- COXA: box with two cheeks straddling the femur hip hub (a fork on the femur failed: 210 MPa)
CBW=.50; CH=.62; CTT,CTB,CTW=.022,.022,.018; KSP=.72; RX=-.20     # width over cheeks, height, top deck, bottom flange, cheeks; kingpin bush spacing; closing plate position r
# --- pins: od, id, length, bush length, material yield for the size (EN 10083-3 34CrNiMo6+QT: 700 MPa for 100-160 mm, 600 for 160-250; quoted from general knowledge, TO VERIFY)
PIN={'hip':dict(D=.160,d=.070,L=.57,Lb=.105,sp=.29,cheek=.48,fy=700),'knee':dict(D=.130,d=.050,L=.56,Lb=.10,sp=.29,cheek=.46,fy=700),
 'hiplug':dict(D=.160,d=.090,L=.81,fy=700),'hipbase':dict(D=.110,d=.030,L=.24,fy=700),'kneebase':dict(D=.140,d=.070,L=.48,fy=700),'kneelug':dict(D=.150,d=.075,L=.54,fy=700),
 'king':dict(D=.180,d=.090,L=.24,Lb=.105,fy=600),'yawarm':dict(D=.090,d=0.,L=.20,fy=700)}
EH=.33; EYE=.11; EYEK=.15                                # hip cylinder plane from the leg centre line; assumed cylinder eye widths (B to confirm)
# --- FOOT
FA=.60; BALL=.180; NECK=.095; HANK=.15; SOLE=.020; RIBT,RIBH,NRIB=.018,.17,8
# --- HIP FRAME: closed box spine with eight boxed yaw brackets. z from the ground at nominal stance
FW,FD,FTD,FTBW,FTW_=2.10,.86,.008,.008,.007            # spine width, depth; top deck, bottom deck and side web thickness
FX=(-5.55,4.85); FZT,FZB=2.13,1.27                    # spine ends (front recessed to 4.85 m, CR-C1); deck levels
STL,STT=.95,.012                                      # deck strip length (x) and thickness at each leg station
LUG_T,LUG_H,LUG_W,LUG_WR,LUG_Y=.018,.16,.42,.90,1.05   # yaw bracket: top/bottom plate, depth, width at the kingpin, width at the web, y of the web
EYR=dict(hb=.108,hl=.125,kb=.140,kl=.140)              # cylinder eye outer radii, assumed (B to confirm)
KBR,KBT=.115,(.150,.200)                               # knee-cylinder bracket: eye radius, plate band in t
HBS=.262                                               # hip lug boss outer face, |t|
FBE=.012; LUG_TF=.022                                 # front end plate; plate thickness of the L1/R1 brackets, whose root ends with the recessed spine
CBX,CBY=(.11,1.69),(.55,1.75)                          # cab corner mounts, x and y (package D cab outline less half a post)
CBB,CBT,CBW_,CBD,CBZ=.30,.010,.008,(.60,.45),2.95      # cab mount beam: width, flange, web, depth at the main plate and beyond y = 0.92, top level
WK=(-.80,.40,1.07,1.72); LAD=(-.50,-.05)               # walkway x0, x1, y0, y1 on the hip frame; ladder x0, x1
WKR=.05                                               # right-hand walkway (CR-D7) ends here so the rake post and arm pass clear at -40 deg slew
