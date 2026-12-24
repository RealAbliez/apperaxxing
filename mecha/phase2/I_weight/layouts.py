"""Two layout ideas tested with quick statics. 1: hip cylinder base moved onto the yaw axis, so it does not bend the coxa. 2: the spine as a truss instead of a plate box, same section forces. Run: python layouts.py. About 1 min. Writes results_layouts.json"""
import os,sys; os.environ.update(OMP_NUM_THREADS='1',G_SCRATCH='/tmp/claude-0/s/358939643665/scratchpad/I/fe',G_THREADS='1'); sys.dont_write_bytecode=True
import json,math,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'G_leg_structure')); sys.argv=['x']; import loads as lo; O={}
K=lo.LK['hip']; C=lo.cases(); th=np.concatenate([C[k]['th'] for k in ('W1','W4')]); F=np.concatenate([C[k]['Fh'] for k in ('W1','W4')]); lim=np.concatenate([np.full(len(C['W1']['th']),320.),np.full(len(C['W4']['th']),350.)])
def arm(a,b,g): L=np.sqrt(a*a+b*b-2*a*b*np.cos(g)); return a*b*np.sin(g)/L,L
a0=np.radians(65); arm0,L0=arm(K['base_arm_m'],K['lug_arm_m'],a0-th); chk=np.abs(L0-np.concatenate([C[k]['Lh'] for k in ('W1','W4')])).max(); T=F*arm0; A2=2*math.pi/4*.19**2; print(f'length check against the project model {chk*1e3:.1f} mm; present worst pressure / limit {(F/A2/1e5/lim).max():.2f}, pin length {L0.min():.2f}-{L0.max():.2f} m')
best=[]
for z in np.arange(.4,1.05,.05):
    for b in np.arange(.8,1.65,.1):
        r=-lo.CX; a=math.hypot(r,z); g=math.atan2(z,r)-th; A_,L=arm(a,b,g); st=L.max()-L.min()+.04; dead=L.min()-st
        if g.max()>math.radians(170) or dead<.55: continue
        f=T/A_; best.append((float((f/A2/1e5/lim).max()),round(float(z),2),round(float(b),2),round(float(st),2),round(float(L.min()),2)))
best.sort(); O['hip cylinder on the yaw axis']=dict(present_use=float((F/A2/1e5/lim).max()),best_three=[dict(use_of_limit_with_190_mm_bore=round(q[0],2),height_m=q[1],lug_arm_m=q[2],stroke_m=q[3],closed_m=q[4],bore_needed_mm=round(190*math.sqrt(q[0]))) for q in best[:3]]); print(O['hip cylinder on the yaw axis'])
# spine
import fe_bay as B; sec={}
for k in ('W1','W4'): g,_=B.machine(k); g=np.abs(g[7:])*1e5; sec[k]=g.max(1)
S=np.maximum(sec['W1'],sec['W4'])/1e3; print('largest section force kN and moment kNm (Fx Fy Fz Mx My Mz):',S.round()); w,h=2.10,.86; s=180e3; Mx,My,Mz=S[3:]; Vz,Vy=S[2],S[1]
Nc=My/(2*h)+Mz/(2*w); chord=Nc/s; q=Mx/(2*w*h); p=1.0; ds=math.hypot(h,p); dw=math.hypot(w,p); fs=(q*h+Vz/2)*ds/h; fw=(q*w+Vy/2)*dw/w; hs=300e3   # diagonals: X bracing shares by 2; buckling taken at the same 180
kgm=7850*(4*chord+(2*2*fs/2/s*ds+2*2*fw/2/s*dw)/p+(2*h+2*w)*.6*fs/s/p); fr=json.load(open(H.parent/'A_legs_structure/results_frame_fe.json'))['plates_kg']; now=sum(v for k,v in fr.items() if k in ('top deck','bottom deck','side web','stiffener','deck strip','bottom strip'))/10.4
O['truss spine']=dict(section_forces=dict(zip(('Fx','Fy','Fz','Mx','My','Mz'),S.round().tolist())),chord_cm2=round(1e4*chord),ideal_kg_per_m=round(kgm),with_nodes_x1_35=round(1.35*kgm),box_now_kg_per_m=round(now),clear_length_between_bays_m=3*.9,closing_plate_kg_per_m=round(7850*.004*(2*w+2*h))); print(O['truss spine'])
for t in (.010,.008): sg=(My/(w*h*t)+Mz/(w*h*t))/1e3; ta=Mx/(2*w*h*t)/1e3; O[f'box spine, corner stress at {1e3*t:.0f} mm plate, MPa']=round(math.hypot(sg,math.sqrt(3)*ta)); print(t,O[f'box spine, corner stress at {1e3*t:.0f} mm plate, MPa'])
json.dump(O,open(H/'results_layouts.json','w'),indent=1)
