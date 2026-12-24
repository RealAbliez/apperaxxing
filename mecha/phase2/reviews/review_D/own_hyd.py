"""Review D: what the fixed arm reliefs hold, and whether the arm lifts itself. Reliefs 130/58/130 bar push and 122/99/51 pull for lift/stick/tilt. Poses: C's 30 plus the cutting path x 5.6-6.0 m, own pitch choice."""
from own_arm import *
UP=dict(lift=130,stick=58,tilt=130); DN=dict(lift=122,stick=99,tilt=51); O={}
path={f'path r{r} z{z}':pose(max(r,4.62) if z>5.5 else r,z) for r in (4.6,4.8,5.0,5.2) for z in (.425,1,1.5,2,2.5,3,3.5,4,4.5,5,5.5,6.)}; ALL={**POS,**{k:v for k,v in path.items() if v}}
def hold(q,d,k=1.):   # largest static push F the drum can put on the rock along direction d (deg, 0 into face, -90 down) before a relief opens
    b,_=cyl(q,np.zeros(2)); r,_=cyl(q,-u(math.radians(d)),0.); o=1e9
    for j in UP:
        c0,c1=b[j][0],r[j][0]; hi=UP[j]*k*100*CY[j][0]*AB(j); lo=-DN[j]*k*100*CY[j][0]*AR(j); o=min(o,(hi-c0)/c1 if c1>1e-9 else (lo-c0)/c1 if c1<-1e-9 else 1e9)
    return o
for nm,ps,ds in (('cutting down and back',ALL,range(-150,-104,5)),('straight down',ALL,(-90,)),('crest sump: down and into the face, z 5.5-6',{k:q for k,q in ALL.items() if geo(q)['D'][1]>=5.4},range(-60,-29,5)),('straight into the face',ALL,(0,)),('up',ALL,(30,60,90))):
    v=[(hold(q,d),hold(q,d,.95),k,d) for k,q in ps.items() for d in ds]; a=min(v); O[nm]=[round(a[0]),round(min(x[1] for x in v)),a[2],a[3],round(float(np.mean([x[1]<M1 for x in v])),2)]; print(f'{nm:45s} holds at least {a[0]:4.0f} kN at the setting, {O[nm][1]} at 5 % low ({a[2]}, {a[3]} deg); below M1 {M1:.0f} kN in {O[nm][4]:.0%}')
v=max((max(hold(q,d,1.05) for d in range(-135,91,3)),k) for k,q in ALL.items()); w=max((max(hold(q,d,1.05) for d in list(range(93,181,3))+list(range(-180,-135,3))),k) for k,q in ALL.items()); print('largest static push the reliefs allow: into rock',v,'pulling back',w); O['cap']=[round(v[0]),round(w[0])]
r={}
for k,q in ALL.items():
    b,_=cyl(q,np.zeros(2))
    for j in UP: s='push' if b[j][0]>0 else 'pull'; p=bar(j,b[j][0]); r[j,s]=max(r.get((j,s),(0,)),(p,k))
O['self hold bar']={' '.join(k):[round(x[0]),x[1]] for k,x in r.items()}; print('pressure to hold the arm with growth 1.15:',O['self hold bar']); O['relief over holding, tilt pull']=round(.95*51/r['tilt','pull'][0],2); print('smallest factor, tilt:',O['relief over holding, tilt pull'],' lift',round(.95*130/r['lift','push'][0],2))
for bp in (8,15,20): # moving: 15 % friction, back pressure on the other side; tilt pull
    x=[(1.15*bar('tilt',b)+bp*AB('tilt')/AR('tilt'),k) for k,q in ALL.items() for b in (cyl(q,np.zeros(2))[0]['tilt'][0],) if b<0]; O[f'tilt pull while moving, return {bp} bar']=[round(max(x)[0]),round(float(np.mean([y[0]>48.5 for y in x])),2)]; print('tilt pull moving, return pressure',bp,'bar:',round(max(x)[0]),'bar at',max(x)[1],f'; above the 48 bar earliest opening in {np.mean([y[0]>48.5 for y in x]):.0%} of poses')
json.dump(O,open(H/'own_hyd.json','w'),indent=1)
