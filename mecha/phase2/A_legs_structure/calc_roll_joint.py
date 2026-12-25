"""Forces at the slew joint in a roll with package D's outer frame, all six at the same moment. Runs package D's own model (frame_study.py, roll3d.py) in a temporary copy of its folder, with a few lines added that store the joint forces and the torso's accelerations when one of them peaks. Nothing in package D's folder is changed.
Run: python calc_roll_joint.py [machine mass, t]. About 60 s, needs numba. Writes results_roll_joint.json. Units kN, kNm, m/s2; axes of the machine body; point (1.0, 0, 2.29); force of the frame on the torso, so +z means the frame pushes the torso up"""
import sys,os,json,shutil,tempfile,pathlib,subprocess; H=pathlib.Path(__file__).resolve().parent; P2=H.parent; TOT=sys.argv[1] if len(sys.argv)>1 else '80'
T=pathlib.Path(tempfile.mkdtemp()); (T/'phase2').mkdir()
for f in P2.parent.iterdir():
    if f.name!='phase2': os.symlink(f.resolve(),T/f.name)
for f in P2.iterdir():
    if f.name!='D_cockpit_safety': os.symlink(f.resolve(),T/'phase2'/f.name)
D=T/'phase2/D_cockpit_safety'; shutil.copytree((P2/'D_cockpit_safety').resolve(),D); s=(D/'roll3d.py').read_text()
def r(a,b):
    global s
    if s.count(a)!=1: raise SystemExit('package D changed roll3d.py, look for: '+a)
    s=s.replace(a,b)
r('jpk=np.zeros(9)','jpk=np.zeros(9+7*20); gf_=np.zeros(12)')
r('jb+=q*(b[:2]-jb)','''jb+=q*(b[:2]-jb)
            po=R@ro; o1=np.array([w[1]*po[2]-w[2]*po[1],w[2]*po[0]-w[0]*po[2],w[0]*po[1]-w[1]*po[0]])
            bo=R.T@np.array([ac[0]-sx*dx+al[1]*po[2]-al[2]*po[1]+w[1]*o1[2]-w[2]*o1[1],ac[1]-sx*dy+al[2]*po[0]-al[0]*po[2]+w[2]*o1[0]-w[0]*o1[2],ac[2]+sz+al[0]*po[1]-al[1]*po[0]+w[0]*o1[1]-w[1]*o1[0]])
            wn_=R.T@w; an=R.T@al; W_=np.array([[0.,-wn_[2],wn_[1]],[wn_[2],0.,-wn_[0]],[-wn_[1],wn_[0],0.]]); A_=np.array([[0.,-an[2],an[1]],[an[2],0.,-an[0]],[-an[1],an[0],0.]]); GG=A_+W_@W_
            for iz in range(3):
                gf_[iz]+=q*(bo[iz]-gf_[iz])
                for iy in range(3): gf_[3+3*iz+iy]+=q*(GG[iz,iy]-gf_[3+3*iz+iy])''')
r('jpk[7]=max(jpk[7],math.sqrt(jb[0]**2+jb[1]**2))','''jpk[7]=max(jpk[7],math.sqrt(jb[0]**2+jb[1]**2))
            D1=jf[2]+a1/.39; D2=-jf[2]+a1/.39; qq=(a0,-jf[2],a1,D1,D2,D1+2*a0,D2+2*a0)
            for iq in range(7):
                if qq[iq]>jpk[9+20*iq]:
                    jpk[9+20*iq]=qq[iq]
                    for iz in range(6): jpk[10+20*iq+iz]=jf[iz]
                    for iz in range(12): jpk[16+20*iq+iz]=gf_[iz]''')
(D/'roll3d.py').write_text(s); (D/'joint.py').write_text('''import json,sys,numpy as np, frame_study as Q, roll3d as R
TOT=1e3*float(sys.argv[1]); Q.TOT=TOT; Q.rake_mass('walk'); G=[]; m=Q.mcj(total=TOT)
o=R.go(R.points(Q.pads()),m,0.,0.,w0=0.,weak=np.full(8,9.),th0=0.,T=2.,joint=Q.slewing(TOT)); print('sign check, machine standing still: vertical joint force between',-o['slew'][4].round(),'and',o['slew'][3].round(),'kN, so + presses the torso on the frame')
for al in (0,10): G+=Q.grid(Q.pads(),m,al,(.05,.15,.3),joint=Q.slewing(TOT),**Q.armkw('none','walk'))
s=np.array([g['slew'] for g in G]); print(len(G),'rolls; peaks, each for itself: sideways, x, y, pressing, pulling away, overturning, slewing torque:',s[:,:7].max(0).round().tolist()); D={}
for iq,n in enumerate(('sideways','torso pulls away','overturning','uplift line','down line','uplift line + side','down line + side')):
    i=s[:,9+20*iq].argmax(); v=s[i,9+20*iq:29+20*iq]; D[n]=dict(H=v[1:4].tolist(),M=v[4:7].tolist(),a0=(v[7:10]*1e3).tolist(),G=(v[10:19]*1e3).tolist(),run=[float(G[i][q]) for q in ('al','ph','w','md')]); print(f'{n:20s} sideways {np.hypot(*v[1:3]):5.0f}, vertical {v[3]:6.0f}, overturning {np.hypot(*v[4:6]):5.0f}, torque {v[6]:6.0f}; slope, direction, start rad/s, legs giving way:',D[n]['run'])
json.dump(D,open(sys.argv[2],'w'),indent=1)
''')
try: subprocess.run([sys.executable,'joint.py',TOT,str(H/('results_roll_joint.json' if TOT=='80' else f'results_roll_joint_{TOT}.json'))],cwd=D,check=True,env={**os.environ,'MECHA_SCRATCH':str(T),'NUMBA_CACHE_DIR':str(T/'nb')})
finally: shutil.rmtree(T)
