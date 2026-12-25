"""Force histories of the arm on the torso while cutting, from package H's own vibration model (dyn.py, statics.py: 73 kN mean, 50 % swing at 1, 2, 3 times drum speed, pick scatter, 8 % damping), run in a temporary copy so that nothing is written in H's folder.
Output in the scratch folder: arm_history.npz, columns shoulder L x z, R x z, y, lift (both cylinders) x z, kN, for each working pose and force line. Run: python -B calc_arm_history.py"""
import sys,os,shutil,tempfile,pathlib,math,numpy as np
H=pathlib.Path(__file__).resolve().parent; OUT=pathlib.Path(os.environ.get('MECHA_SCRATCH',__import__('tempfile').gettempdir()+'/A_legs_structure'))/'fe'; T=pathlib.Path(tempfile.mkdtemp(dir=OUT)); D=T/'mecha/phase2/H_arm_structure'; D.mkdir(parents=True)
for p in (H.parent/'H_arm_structure').iterdir():
    if p.suffix in ('.py','.json'): shutil.copy(p,D/p.name)
for p in (H.parents[1]).iterdir():
    if p.name!='phase2': os.symlink(p.resolve(),T/'mecha'/p.name)
for p in H.parent.iterdir():
    if p.name!='H_arm_structure': os.symlink(p.resolve(),T/'mecha/phase2'/p.name)
os.environ['NUMBA_CACHE_DIR']=str(T/'nb'); os.chdir(D); sys.path.insert(0,str(D)); sys.path=[p for p in sys.path if p!=str(H)]
from dyn import *
rng=np.random.default_rng(3); fi=np.nonzero(FQ<FCUT)[0]; O=[]; key=[]; mean=[]
def tor(q,b,p,e,g):
    o=ST.solve(q,[(b,p,e)],g); R,d=-o['S']['R'],-o['S']['dP']; f=-o['lift']*o['lift_e']; return np.array([R[0]/2+d[0],R[2]/2+d[1],R[0]/2-d[0],R[2]/2-d[1],R[1],f[0],f[1]])
for v in ('nominal',):
    for p in WORK:
        q=POSES[p]; d=Dyn(q,**VAR[v]); g=d.g; Fi=d.force(FQ[fi]); U=np.stack([tor(q,'tool',g['D'],e,g) for e in np.eye(3)]+[tor(q,b,x,e,g) for b,_,x in d.pt for e in np.eye(3)],1); dead=sum(tor(q,b,x,f,g) for b,x,f in ST.dead_loads(q,g))
        for j,(e,sh,a) in enumerate(dirset(q[2])): X=np.zeros((len(FQ),7),complex); X[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*drive(rng,HX,.5)[fi,None]; O.append(np.fft.irfft(X*NT_/2,NT_,axis=0)); key.append((p,a[0],a[1])); mean.append(U[:,:3]@e)
np.savez_compressed(OUT/'arm_history.npz',h=np.array(O,np.float32),key=np.array([str(k) for k in key]),TT=TT,unit=np.array(mean),pins=np.array([*g['S'],*g['lift'][0]])); print(len(O),'histories; poses',WORK,'; pins of H, S and lift base (r, z):',g['S'],g['lift'])
for n,c in zip(('L x','L z','R x','R z','y','lift x','lift z'),np.array(O).transpose(2,0,1)): print(f'   {n}: largest peak-to-peak {np.ptp(c,1).max():.0f} kN')
os.chdir(H); shutil.rmtree(T)
