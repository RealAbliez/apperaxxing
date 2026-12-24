"""Tibia, shell model. Axes X down the tibia, Y outboard, Z = -t. Unit loads: foot force (3), knee-cylinder force (2).
Knee pin and lug pin are beams, tight in the cheek eyes. The knee pin rests on the two femur bushes (points, free to tilt); side thrust goes into one cheek only. Ankle stud and stud plate rigid at x 1.50.
Run: python fe_tibia.py [mesh mm] [free|held]   free: eyes may tilt freely, no pins (lower bound of restraint); held: eyes fixed against tilt (upper bound)"""
import sys,time,json; from fe import *; from design import *; import loads as lo; from report_fe import *; EYEK=A.EYEK
def build(sz,name='tibia',**k):
    P=tibia_plates(); m=Model(P,sz,**k); z=1e3*tib_z(0); RK,RL=500*A.PIN['knee']['D'],500*A.PIN['kneelug']['D']; rig=[(m.circle((0,0,s*z),RK),(0,0,s*z)) for s in (1,-1)]+[(m.circle((1e3*XL,1e3*YL,s*z),RL),(1e3*XL,1e3*YL,s*z)) for s in (1,-1)]
    e=[n for i,t,c in m.E if P[i]['name']=='stud plate' for n in c]; rig.append((sorted(set(e)),(1e3*B_,0,0)))
    pk=A.PIN['knee']; pl=A.PIN['kneelug']; b_=500*pk['sp']; ec=1e3*EYEK/4; mode=next((k for k in ('free','held') if k in sys.argv),'pins'); F=1e5
    if mode=='pins':      # knee pin on two bushes in the femur hub, thrust on one cheek; lug pin with the cylinder eye in the middle
        pins=[dict(st=[((0,0,z),0),((0,0,b_),None),((0,0,0),None),((0,0,-b_),None),((0,0,-z),1)],od=1e3*pk['D'],id=1e3*pk['d']),dict(st=[((1e3*XL,1e3*YL,q),r) for q,r in ((z,2),(ec,None),(0,None),(-ec,None),(-z,3))],od=1e3*pl['D'],id=1e3*pl['d'])]
        bc=[('N',[700003,700007],1,2),(0,'T',3,3),(0,'R',3,3)]; cyl=[[(700103,'P',d,F/2),(700107,'P',d,F/2)] for d in (1,2)]
    else:
        pins=[]; bc=[(0,'T',1,3),(1,'T',1,2 if mode=='free' else 3)]+([(0,'R',1,2),(1,'R',1,2)] if mode=='held' else [(0,'R',3,3)]); cyl=[[(2,'T',d,F/2),(3,'T',d,F/2)] for d in (1,2)]
    m.solve(name,rig,bc,[[(4,'T',d,F)] for d in (1,2,3)]+cyl,pins=pins); return m
def factors(p):
    v,w=p['v'],lo.rows(-p['v'][:,2],0*p['th'],p['v'][:,0]); d=lambda a,b:(a*b).sum(1); return np.stack([d(p['F'],v),d(p['F'],w),-p['F'][:,1],p['Fk']*d(p['ek'],v),p['Fk']*d(p['ek'],w)])/1e5
lo.rows=lambda *a: np.stack([np.asarray(x,float) for x in np.broadcast_arrays(*a)],-1)
def eyes(m):      # the pin eyes themselves are checked in eyes.py, not here: a rigid pin gives no true contact stress
    x,y=m.xyz[:,0],m.xyz[:,1]; c=np.char.startswith(m.name_of.astype(str),'cheek'); return c&((np.hypot(x,y)<1e3*TI['eye'][0])|(np.hypot(x-1e3*XL,y-1e3*YL)<1e3*TI['lug'][0]))
if __name__=='__main__':
    sz=float(sys.argv[1]) if len(sys.argv)>1 else 40.; t0=time.time(); m=build(sz,f'tibia{sz:g}'); t1=time.time()
    r=evaluate(m,factors,'tibia',sz,skip=eyes); print(f'{sz:g} mm, {len(m.N)} nodes, solve {t1-t0:.0f} s, total {time.time()-t0:.0f} s, plates {mass(m):.0f} kg'); show(r)
