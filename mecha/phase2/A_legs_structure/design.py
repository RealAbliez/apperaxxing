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
FW,FD,FTD,FTBW,FTW_=2.10,.86,.010,.010,.010            # spine width, depth; top deck, bottom deck and side web thickness
FX=(-5.55,4.85); FZT,FZB=2.13,1.27                    # spine ends (front recessed to 4.85 m, CR-C1); deck levels
FTM=.008; THIN=((-3.60,-2.85),(2.55,3.18)) # deck and web thickness in the calm stretches between the leg stations, and where (x)
STFT,BHM=.006,.010                                # deck stiffeners; middle bulkheads at x -3.40, -1.16 and 3.40
STR,FTWR=.018,.016                                  # deck and side web plates right round the slew ring, x -0.10 to 2.10
STL,STT=.95,.010; STS={4.5:(.017,.022),1.33:(.014,.012)}; BEH=((3.38,3.95),(-2.78,-2.28),(-4.47,-3.80),(.42,.87)); FTX=.012; FTXB=.014      # package G's thicker strips, top and bottom, at L1 and L2; BEH, FTX: spine 12 mm just behind the bays, 0.72 to 0.95 m from the station (D-50)                                      # deck strip length (x) and thickness at each leg station
LUG_T,LUG_H,LUG_W,LUG_WR,LUG_Y=.020,.16,.42,.925,1.05   # yaw bracket: top/bottom plate, depth, width at the kingpin, width at the web, y of the web
EYR=dict(hb=.108,hl=.125,kb=.140,kl=.140)              # cylinder eye outer radii, assumed (B to confirm)
KBR,KBT=.115,(.150,.200)                               # knee-cylinder bracket: eye radius, plate band in t
HBS=.215                                               # hip lug boss outer face, |t|: inside the tibia cheeks (0.229), which sweep past it
FBE=.010; FBR=.008; LUG_TF=.028; FSTL=.95; STFH=.080                                 # front end plate; L1/R1 bracket plate; front deck strip length (x 3.90 to 4.85); deck stiffener depth
CBX,CBY=(.075,1.625),(.55,1.75)                          # cab corner mounts, x and y. The cab sits 50 mm further back than in package D's drawing (outline x 0.00 to 1.70) to clear the shoulder forks: change request to D
CBB,CBT,CBW_,CBD,CBZ=.30,.018,.014,(.55,.45),2.95      # cab mount beam: width, flange, web, depth at the main plate and beyond y = 0.92, top level
WK=(-.80,.40,1.07,1.72); LAD=(-.50,-.05)               # walkway x0, x1, y0, y1 on the hip frame; ladder x0, x1
RING=dict(name='Liebherr KUD01897-040WO15-900-000',kg=886,Da=2.045,Di=1.746,H=.154,DP=1.897,La=1.985,Li=1.806,n=52,M=27,As=459e-6,pre=342e3,C0=22017e3,CD=1539e3,CUR=((0,7500,22017),(3150,6900,0)))   # S-A1, catalogue p. 124; curve read off the plot, +/-60 kNm; preload S-A1b table 6, 10.9
HM=.855; ZB=2.289                                    # torso main plate depth (45 mm less, so every level above is unchanged); underside of the torso base plate
STEP=(-.62,-.30,.20,.80,2.68); COV=(-1.01,-.55,1.05,2.40)    # CR-D10: rear step on the torso x0,x1,y0,y1 and level; package B valve cover x0,x1, half width, top level
BL=dict(n=(7,2),lx=.54,ly=.785,t=.14,pitch=.56,x0=-4.95,gap=.010,bolt=24)   # removable ballast under the spine (D-22): rows x columns, block size, pitch, rear end, washer gap under the deck
WKR=.05                                               # right-hand walkway (CR-D7) ends here so the rake post and arm pass clear at -40 deg slew
# --- SLEW CATCHER (P2-0.8, review B M2): hook ring welded under the torso; C-shaped lip ring in two halves, slipped over the hook before the torso is lowered, then bolted down from inside the frame. Bolts through the torso base plate were tried first and failed at 1.48: the plates standing on it leave too few places. Full circle, so it works at any slew angle
CAT=dict(rb=.699,rw=.751,rf=.796,zb=2.143,zf=2.193,zc=2.259,zt=2.289, ri=.755,rl=.802,ro=.860,z0=2.115,l0=2.196,l1=2.255, bi=.745,zs=2.090,ts=.045,seat=(.745,.980), fy=630.,seg=(8,27.),Mb=36,Ab=817e-6,rows=((.800,48),))      # radii and levels; lip ri-rl, wall rl-ro, base bi-ro between zs and z0 on a 45 mm (ts) frame ring plate. Running gaps 3 mm up, 4 mm down, 4 mm sideways. S690QL plate over 100 mm: yield 630 MPa (EN 10025-6 from knowledge, TO VERIFY)
# --- FRAME INSIDE (P2-0.9 shell model). Bulkheads x, m. The first model, with bulkheads at the leg station edges 0.8675 and 1.7925 and an 86 cm deep box between them, gave 864 MPa at M2 beside the ring drum: nothing stood under the front and rear of the slew ring. The two are now at 0.15 and 1.85, right under it, 12 mm thick, and side gussets hold the drum between
BHX=(-5.55,-4.5375,-3.40,-2.2925,-1.3675,-1.16,.15,1.85,3.40,4.0375,4.85); BHT=.008; BHR=.020; BHR1=.029; BHMI=(.46,.018); BHF1=.013; BHIN=(.35,1.68,.032); BHO=(.35,1.48,1.92); BHC=(.20,1.455,1.80); BHF=.07; LFE=(3.40,1.046); RFX=(-1.16,-4.5375); RFY=1.10; FIN=dict(web=((-1.30,-.90,.55),(-1.46,-1.30,.18),(-4.525,-4.15,.55),(-4.84,-4.525,.18)),h=.55,t=(.025,.025,.016,.016),y=.60,tb=(.022,.015),t2=.020,zone=((-1.48,-.60,.024),(-.60,-.10,.012)),zy=.70)      # zone: deck edges outside |y| zy and side webs between the front hoop and the ring, x0, x1, thickness: the hoop's 4.4 MN couple goes to the ring as torsion of the box      # inserts under the roll frame feet: side web x0, x1, depth from the deck (shallow above the yaw-cylinder holes of package G), thickness; bulkhead zone from |y| 0.60 outward, thickness     # feet of package D's roll frame (roll_frame_fe.py): x of the two hoops, |y|; bulkhead -1.16 is there for the front hoop
STFY=(-.70,-.35,0.,.35,.70); DRUM=(.95,1.90,.014)      # opening half width, z0, z1 in ordinary bulkheads and in the two under the ring; deck stiffener lines; ring drum radius, lower edge, plate
SCW=(.41,.77,1.755,1.975); SCR_=.05; FEW=(.28,1.06,1.575,1.825); GUX=(.57,.8675); GUY=.86; GUT=.032; STZ=.012; BTF=(1.00,.20,.010)      # slew cylinder windows in bulkhead x 0.15: |y| from-to, z from-to; FEW: windows in the front end plate, |y| and z, for the forward yaw cylinders of L1 and R1, which stand 65 mm through it; side gussets under the drum: x, inner edge |y|, thickness; bottom transverse frame: x, depth, thickness
# --- TORSO (P2-0.9 shell model). Package C's boom bosses are 162 mm thick at y 0.229-0.391, exactly where the main plates (y 0.30) stood. Each main plate now ends behind the boss, and two cheeks lap 0.41 m over it and carry the pin in double shear.
# The first version with cheeks only 0.38 m long gave 1 071 MPa at M2 where they met the main plate; the cheeks now run back past the front cab beam. The lift cylinder pins sit in plates of their own that run back to the same beam
TO=dict(yb=.30,tb=.028,ts0=.045,td=.040,tm=.020,tmf=.036,tdi=(.560,.025),tbm=.048,x0=-.20,mx=1.63,cap=(.20,.010), chi=.1945,cho=.4255,tc=.055,cx=(1.25,1.72,2.262),pin=(1.90,3.00),rc=.215,shelf=2.74,ts=.025,tr=.045,rx=2.11, xc=(.218,1.00,1.372),tx=(.036,.028,.028),te=.024,twc=.040,hx=.55, bx=((-.075,.225),(1.365,1.665)),CBTo=.016,pad=.032,td2=.010,
 lift=(2.44,2.41,.44,.35,.53),tl=.058,tw=.033,tf=.064,tz=.130,lr=(.140,.075),tci=.064,yo9=.72,tb2=.055,tst=.082,zl=2.56,wfl=.095,rfi=.200,tfi=.045,wx=.177,ti=(.185,.060),lrib=(.200,.022),hp=(.050,.180),zq=2.45,trr=.055,trt=.018,tct=.015,ph=2.77,fc=(.180,.022),twz=.056, rake=(1.650,2.272,2.40,2.74,-1.35),trk=.024, boss=(.229,.350,.188))      # boom boss: inner, outer |y|, radius. bx: cab beam boxes in x, front one stops 35 mm short of the boom bosses. lift: pin x, z, cylinder y, inner and outer lug plate y
SCZ=1.865                                             # level of the slew cylinders and crank lugs (85 mm lower than before: leaves 95 mm of plate over the cylinder windows in bulkhead x 0.15 and clears the lip ring bolts)
DWZ=1.975                                             # top of the drum windows for the slew cylinders
# slew end stops: two lugs under the torso base plate (front and rear) meet two of four blocks on the frame deck; a pure couple, so nothing goes sideways into the slew ring
STOP=dict(r=(1.08,1.26),lug=.20,z=(2.159,2.259),deg=42.,blk=.14,pin=.110)      # travel lock: one 90 mm pin through each lug from below the deck. radii, lug width, contact height, angle past the +/-40 deg range, block length
BBA,BBB,BNP=(.14,.35),(.105,.54),.070                  # ballast bolts within a block: x, y offsets; nut plate size. Moved clear of the frame's inner plates
def hook_bolts():
    """(radius, angle deg) of the M36 socket-head bolts that hold the lip ring down on the frame, put in from below. Needs 60 mm access holes in package G's upper continuation plates of legs L2 and R2 (request CR-A10): with those bolts left out the rest are loaded to 3.5 times their strength"""
    return [(r,360/n*(j+.5*k)) for k,(r,n) in enumerate(CAT['rows']) for j in range(n)]

