"""Package H, cutting arm structure: the only place where the arm's sizes live. Kinematics in m and rad, plate sizes in mm. Every other script reads this file.
Arm plane: r from the waist axis (x = 1.0 + r at zero slew), z up. Link frames: s along the link, n normal to it (up / away from the machine), y to the left.
Boom frame at the shoulder pin, stick frame at the elbow pin, tool frame at the wrist pin with s along the cutter axis."""
import math,json,pathlib,sys,numpy as np
sys.dont_write_bytecode=True; HERE=pathlib.Path(__file__).resolve().parent; SCR=pathlib.Path('/tmp/claude-0/s/358939643665/scratchpad/H')
u=lambda a:np.array([math.cos(a),math.sin(a)]); nv=lambda a:np.array([-math.sin(a),math.cos(a)]); loc=lambda o,a,p:np.asarray(o)+p[0]*u(a)+p[1]*nv(a); rad=math.radians; deg=math.degrees
pol=lambda r,a:(r*math.cos(rad(a)),r*math.sin(rad(a))); G=9.81e-3; RHO=7850.
# ------------------------------------------------------------------ fixed by others
S=np.array([.90,3.00]); AX=1.0                 # shoulder pin (r,z)
LT,RD,DW=2.025,.425,.80                        # wrist to drum centre along the cutter axis, drum radius, cutting width (package C, KEMROC EK 160)
FACE=.30                                       # wrist pin to KEMROC mounting face
M1,M2,ACC=91.7,141.4,200.; FMEAN=91.7/1.25     # tool force, kN; mean 73.4
RELIEF=dict(push=dict(lift=130,stick=58,tilt=130),pull=dict(lift=122,stick=99,tilt=51))     # package B, bar
# ------------------------------------------------------------------ geometry chosen here
L1,L2=2.65,1.15; EO=.10                        # boom, stick; the wrist pin sits EO below the cutter axis (machine side at the toe)
LUG=dict(lift=((.54,-.59),(2.18,-.34)),         # base from the shoulder in the TORSO frame (fixed by A), lug in the boom frame
         stick=((.26,.56),pol(.90,155)),        # base in the boom frame, lug in the stick frame
         tilt=((-.30,.46),pol(.58,142)))        # base in the stick frame, lug in the tool frame
CYL=dict(lift=dict(n=2,bore=200,rod=140,y=.44),stick=dict(n=1,bore=260,rod=180,y=0.),tilt=dict(n=1,bore=240,rod=140,y=0.))
ORDER=(('lift','S'),('stick','E'),('tilt','W'))
def geo(q):
    a1,a2,a3=q; E=S+L1*u(a1); W=E+L2*u(a2); g=dict(S=S,E=E,W=W,D=loc(W,a3,(LT,EO)),CT=loc(W,a3,(LT-.75,EO)))
    g['lift']=(S+np.array(LUG['lift'][0]),loc(S,a1,LUG['lift'][1])); g['stick']=(loc(S,a1,LUG['stick'][0]),loc(E,a2,LUG['stick'][1])); g['tilt']=(loc(E,a2,LUG['tilt'][0]),loc(W,a3,LUG['tilt'][1])); return g
def ik(r,z,b):
    """joint angles for the drum centre at (r,z) with the cutter axis at angle b (rad)"""
    W=np.array([r,z])-LT*u(b)-EO*nv(b); d=W-S; D=float(np.hypot(*d))
    if D>.985*(L1+L2) or D<abs(L1-L2)*1.02: return None
    a1=math.atan2(d[1],d[0])+math.acos((L1**2+D*D-L2**2)/(2*L1*D)); E=S+L1*u(a1); return a1,math.atan2(*(W-E)[::-1]),b
cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
def length(g,k): return float(np.hypot(*(g[k][1]-g[k][0])))
def lever(g,k,J): b,a=g[k]; e=(a-b)/np.hypot(*(a-b)); return cr(a-g[J],e),e
AB=lambda k:math.pi/4*(CYL[k]['bore']/1e3)**2; AR=lambda k:math.pi/4*((CYL[k]['bore']/1e3)**2-(CYL[k]['rod']/1e3)**2)
bar=lambda k,f:(f/(CYL[k]['n']*AB(k)) if f>0 else -f/(CYL[k]['n']*AR(k)))/100
# joint limits, deg: the cushioned stroke ends of the cylinders are the hard stops (no extra blocks on the structure)
LIM=json.load(open(HERE/'limits.json')) if (HERE/'limits.json').exists() else None
POSES={k:tuple(v) for k,v in json.load(open(HERE/'poses.json')).items()} if (HERE/'poses.json').exists() else {}
# ------------------------------------------------------------------ boom, mm (all main plates of one side lie in one plane, y = BY)
BY=283.; B=dict(foot_t=78.,web_t=26.,fork_t=50.,flange_t=28.,x_foot=600.,x_fork=1850.,
 sh_hole=160.,sh_R=200.,sh_y=(229.,350.),st_hole=160.,st_R=150.,st_y=(245.,325.),                            # shoulder and stick-cylinder base bosses: hole, radius, |y| range
 el_hole=150.,el_R=195.,el_y=(262.,330.),tube=(275.,150.),tube_y=360.,lf_R=175.,lf_t=62.,lf_y=(246.,308.),lift_pin=140.,                         # elbow boss; lift cross tube outside and inside diameter, half length
 bot=[(330,-265),(420,-300),(2180,-340)],top=[(430,350),(1480,350),(2090,232)],close=[(2090,232),(2262,-250)], close_t=22.,dia=(1150.,1900.),dia_t=16.,ledge=60.)
# ------------------------------------------------------------------ stick, mm
SY=210.; K=dict(node_t=43.,web_t=24.,flange_t=25.,x_node=330.,el_tube=(270.,175.),el_y=248.,el_R=190.,wr_tube=(250.,160.),wr_y=225.,wr_R=140.,
 tail_hole=150.,tail_R=135.,tail_y=(165.,245.),tb_hole=140.,tb_R=125.,tb_y=(165.,245.),
 rear=[(-90,268),(-190,-178)],close_t=20.,dia=(560.,),bot=[(-640,115),(-190,-178),(1010,-178)],top=[(-90,268),(560,262),(1040,140)],
 ledge=60.,scoop=170.,x_cheek=900.,cheek_t=36.,tip_t=35.,tip_ledge=100.)
# ------------------------------------------------------------------ hitch, mm (tool frame at the wrist pin)
HY=261.; Hh=dict(side_t=46.,wr_hole=140.,wr_R=152.,wr_y=(238.,304.),ti_hole=140.,ti_R=115.,ti_y=(208.,294.),flange=(700.,45.,340.),top_t=20.,low_t=54.,low_ledge_t=54.,top=[(255,439),(-300,408)],rf=20.,scoop_top=170.,scoop_low=115.,scoop_m=4.,wr_act=268.,pocket_r=50.,ledge=90.,pocket=[(-215,378),(-240,270),(-60,195),(160,195),(160,405),(-150,388)],pocket_t=28.,pin_bore=60.,low=[(262,-226),(45,-226)],stub=205.)
PIN_BORE=60.                                   # every pin of the arm is bored through: grease passage, extraction thread, weight
PIN=dict(elbow=150.,wrist=140.,tail=150.,tiltbase=140.,tiltrod=140.,stickbase=160.,lift=140.,shoulder=160.)
EYE=dict(lift=dict(w=110.,R=130.),stick=dict(w=150.,R=150.),tilt=dict(w=140.,R=130.))           # rod and base eyes: width, radius; maker to confirm

# mass ceilings (lead): never above LIMIT, aim at or below TODAY (package C's present figures)
LIMIT=dict(boom=4200,stick=3000,hitch=650); TODAY=dict(boom=3473,stick=2455,hitch=399)
# bosses machined in one piece with their plate (no weld): plate -> bosses. Everything else that meets is a full-penetration weld, toes ground
ONE_PIECE={'boom':[('foot plate','shoulder boss'),('foot plate','cylinder base boss'),('fork plate','elbow boss'),('foot plate','foot plate'),('foot plate','ledge'),('fork plate','ledge'),('fork plate','lift collar'),('fork plate','lift boss'),('lift boss','lift collar'),('lift boss','ledge'),('lift collar','ledge'),('ledge','cylinder base boss')],'stick':[('node plate','tail boss'),('node plate','tilt base boss'),('node plate','node plate'),('tail boss','tilt base boss'),('node plate','ledge'),('wrist cheek','wrist boss'),('wrist cheek','ledge'),('wrist collar','wrist boss'),('wrist collar','ledge'),('wrist collar','wrist cheek')],'hitch':[('side plate','wrist boss'),('side plate','tilt boss'),('flange upstand','cutter flange'),('flange upstand','wrist boss'),('side plate','ledge'),('flange upstand','ledge'),('cutter flange','ledge'),('side plate','low ledge'),('flange upstand','low ledge'),('cutter flange','low ledge'),('side plate','side pocket'),('side pocket','ledge'),('side pocket','tilt boss')]}
# butt welds in the plate plane, ground flush on both faces
FLUSH=[{'web','foot plate'},{'web','fork plate'},{'lift collar','lift tube'},{'web','node plate'},{'wrist collar','wrist tube'},{'web','wrist cheek'},{'side plate','flange upstand'},{'low ledge','lower plate'},{'ledge','top plate'},{'ledge','bottom flange'},{'ledge','top flange'},{'ledge','closing plate'},{'ledge','foot diaphragm'},{'ledge','rear plate'},{'ledge','tip plate'}]
CAT=dict(flush=(112.,112.,100.),weld=(100.,100.,80.),parent=(125.,125.,100.))     # hot-spot classes across, along, shear (EN 1993-1-9 / IIW as commonly quoted, standards not read: TO VERIFY)
