"""Review A check 2b: starts from the square stance that package E does not list, at normal lean (20 deg, 0.12 m) and at the trip (22 deg, 0.10 m)."""
from gait_own import *
def rp(f,Rr=8): return lambda t:f(t/2 if 0<t<=Rr else (t-Rr/2 if t>Rr else 0))
R={}
for nm,o,p in (('ahead, stride 1.0',AH,line(1,8)),('astern, stride 0.8',AS,line(-.8,8)),('astern, stride 1.0',AS,line(-1,8)),('sideways, stride 0.5',SW,line(.5,8,90)),('turn 6 deg',TL,turn(6,8))):
    for t,le,sw in (('normal',20,.12),('trip',22,.10)): R[nm+', '+t]=x=study(o,rp(p),25,le,sw,azs=range(0,360,15),start=True,n=16,frs=(0,1),press=True); print(nm,t,x,flush=True)
json.dump(R,open(pathlib.Path(__file__).parent/'gait_starts.json','w'),indent=1,default=str)
