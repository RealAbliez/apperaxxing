"""Package A design dimensions (m, kg). The only place where plate sizes, pins and hand-weighed parts live. Steel 7850 kg/m3."""
import math; RHO=7850.; PI=math.pi
cyl=lambda od,L,id=0.: RHO*PI/4*(od**2-id**2)*L; pl=lambda *a: RHO*math.prod(a)
# --- FEMUR: closed box 400 wide with a hub tube at each end. s from hip pin, n from the pin line
FB=.40; _f=[.21,.17,.65,.19,.04]      # top and bottom edge at the knee end, plate change position, hub half depth, extra top depth
FTOP=((.10,.25,.45,.60,1.40,1.85),(_f[3],.25,.31+_f[4],.33+_f[4],.31+_f[4],_f[0])); FBOT=((.10,.25,.45,1.30,1.85),(-_f[3],-.19,-.19,-.19,-_f[1]))
FTF,FTW,FTF2,FTW2=[.022,.022,.018,.018]; FZ0,FZ=_f[2],_f[2]      # 22 mm plate for s < 0.65, 18 mm beyond
# --- TIBIA: two cheeks straddling the femur hub, running on as the webs. x from knee pin
XH=.52; _t=[.34,.24,.275]; TB=((.0,XH,1.50),(.50,.50,_t[2])); TH=((.15,XH,1.50),(_t[0],.50,_t[1])); TTW1,TTF1=[.023,.022]; TTW2,TTF2=.012,.016; TZ=float(__import__('os').environ.get('TZ',.92)); TOPEN=(.0,TZ); XFL=.12   # outer flange starts at XFL; inner flange absent here: knee cylinder enters
# --- COXA: box with two cheeks straddling the femur hip hub (a fork on the femur failed: 210 MPa)
CBW=.50; CH=.62; CTT,CTB,CTW=[.024,.026,.022]; KSP=.72; RX=-.20     # width over cheeks, height, top deck, bottom flange, cheeks; kingpin bush spacing; closing plate position r
# --- pins: od, id, length, bush length, material yield for the size (36NiCrMo16, 1.6773 +QT, EN 10083-3: 800 MPa for 100-250 mm, search excerpts, mill certificate TO VERIFY; was 34CrNiMo6 at 700 and 600)
PIN={'hip':dict(D=.160,d=.070,L=.57,Lb=.105,sp=.29,cheek=.48,fy=800),'knee':dict(D=.130,d=.060,L=.56,Lb=.10,sp=.29,cheek=.46,fy=800),
 'hiplug':dict(D=.160,d=.100,L=.81,fy=800),'hipbase':dict(D=.110,d=.075,L=.24,fy=800),'kneebase':dict(D=.140,d=.095,L=.48,fy=800),'kneelug':dict(D=.150,d=.100,L=.54,fy=800),
 'king':dict(D=.180,d=.110,L=.24,Lb=.105,fy=800),'yawarm':dict(D=.090,d=.050,L=.20,fy=800)}
ARM=[.41,.155,.035,.022]; ARMR,ARMZ=.02,.31               # coxa cylinder arm at the deck: depth, width, flange, side; root centre r and height above the hip pin
LIMP=165.                                             # plate stress target in W1, W4 and W5, lead's round 4 (params limit 180)
EH=.33; EYE=.11; EYEK=.15                                # hip cylinder plane from the leg centre line; assumed cylinder eye widths (B to confirm)
# --- FOOT
STUD=.155; FA=.60; BALL=.180; NECK=.095; HANK=.15; SOLE=.020; RIBT,RIBH,NRIB=.018,.17,8; SBORE=.050; HUB=.285   # gauge bore in the ankle stud and neck (foot load, SF03); outside diameter of the socket forging
# --- HIP FRAME: closed box spine with eight boxed yaw brackets. z from the ground at nominal stance
FW,FD,FTD,FTBW,FTW_=2.10,.86,.008,.008,.008            # spine width, depth; top deck, bottom deck and side web thickness
FX=(-5.55,4.85); FZT,FZB=2.13,1.27                    # spine ends (front recessed to 4.85 m, CR-C1); deck levels
STL,STT=.95,.014                                      # deck strip length (x) and thickness at each leg station
LUG_T,LUG_H,LUG_W,LUG_WR,LUG_Y=.020,.16,.42,.925,1.05   # yaw bracket: top/bottom plate, depth, width at the kingpin, width at the web, y of the web
EYR=dict(hb=.108,hl=.125,kb=.140,kl=.140)              # cylinder eye outer radii, assumed (B to confirm)
KBR,KBT=.115,(.150,.200)                               # knee-cylinder bracket: eye radius, plate band in t
HBS=.215                                               # hip lug boss outer face, |t|: inside the tibia cheeks (0.229), which sweep past it
FBE=.012; LUG_TF=.028; FSTL=.95; STFH=.090                                 # front end plate; L1/R1 bracket plate; front deck strip length (x 3.90 to 4.85); deck stiffener depth
CBX,CBY=(.11,1.69),(.55,1.75)                          # cab corner mounts, x and y (package D cab outline less half a post)
CBB,CBT,CBW_,CBD,CBZ=.30,.010,.008,(.60,.45),2.95      # cab mount beam: width, flange, web, depth at the main plate and beyond y = 0.92, top level
WK=(-.80,.40,1.07,1.72); LAD=(-.50,-.05)               # walkway x0, x1, y0, y1 on the hip frame; ladder x0, x1
RING=dict(name='Liebherr KUD01897-040WO15-900-000',kg=886,Da=2.045,Di=1.746,H=.154,DP=1.897,La=1.985,Li=1.806,n=52,M=27,As=459e-6,pre=342e3,C0=22017e3,CD=1539e3,CUR=((0,7500,22017),(3150,6900,0)))   # S-A1, catalogue p. 124; curve read off the plot, +/-60 kNm; preload S-A1b table 6, 10.9
HM=.855; ZB=2.289                                    # torso main plate depth (45 mm less, so every level above is unchanged); underside of the torso base plate
STEP=(-.62,-.30,.20,.80,2.68); COV=(-1.15,-.55,1.05,2.40)    # CR-D10: rear step on the torso x0,x1,y0,y1 and level; package B valve cover x0,x1, half width, top level
BL=dict(n=(7,2),lx=.54,ly=.785,t=.14,pitch=.56,x0=-4.95,gap=.010,bolt=24)   # removable ballast under the spine (D-22): rows x columns, block size, pitch, rear end, washer gap under the deck
WKR=.05                                               # right-hand walkway (CR-D7) ends here so the rake post and arm pass clear at -40 deg slew
