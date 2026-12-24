"""Femur, shell model, with the knee-cylinder bracket at its new place. Axes X from the hip pin to the knee pin, Y = t, Z up from the pin line. Hub and boss tubes are rigid (stiff tubes welded through both webs), so stress inside a tube is not a result here.
Fixed at the hip hub. Unit loads: force (3) and moment (2) at the knee hub, knee cylinder at the bracket eyes (2), hip cylinders at the lug tube (2). Run: python fe_femur.py [mesh mm]"""
import sys,time; from fe import *; from design import *; import loads as lo; from report_fe import *
U=1e5
def build(sz,name='femur',**k):
    m=Model(femur_plates(),sz,**k); y=1e3*FE['web_t']; both=lambda x,z,r:m.circle((x,y,z),r)+m.circle((x,-y,z),r); x1,z1=1e3*SK,1e3*NK; rb=500*A.PIN['kneebase']['D']; e_=1e3*FE['land']; tube=lambda x,r:m.where(lambda q:abs(abs(q[0]-x)-e_)<.6 and abs(q[2]**2-r*r+e_*e_)<200 and abs(q[1])<y+1)
    rig=[(both(0,0,500*FE['hub'][0])+tube(0,500*FE['hub'][0]),(0,0,0)),(both(1e3*A_,0,500*FE['knee'][0])+tube(1e3*A_,500*FE['knee'][0]),(1e3*A_,0,0)),(both(1e3*HL,0,500*FE['lug'][0]),(1e3*HL,0,0)),(m.circle((x1,y,z1),rb),(x1,y,z1)),(m.circle((x1,-y,z1),rb),(x1,-y,z1))]
    names=[p['name'] for p in m.p]; m.tubes=[(names.index(f'web {s}'),(x,s*y,0),r,n) for s in (1,-1) for x,r,n in ((0,500*FE['hub'][0],'web at hip hub tube'),(1e3*A_,500*FE['knee'][0],'web at knee hub tube'),(1e3*HL,500*FE['lug'][0],'web at hip-lug boss'))]
    return m.solve(name,rig,[(0,'T',1,3),(0,'R',1,3)],[[(1,'T',d,U)] for d in (1,2,3)]+[[(1,'R',d,1e3*U)] for d in (1,3)]+[[(3,'T',d,U/2),(4,'T',d,U/2)] for d in (1,3)]+[[(2,'T',d,U)] for d in (1,3)])
def factors(p):
    d=lambda a,b:(a*b).sum(1); u,n=p['u'],p['n']; K=p['kneepin']; M=p['Mlat_knee']; Bk=-p['Fk'][:,None]*p['ek']; H=p['Fh'][:,None]*p['eh']
    return np.stack([d(K,u),K[:,1],d(K,n),d(M,u),d(M,n),d(Bk,u),d(Bk,n),d(H,u),d(H,n)])/U
def eyes(m): x,y,z=m.xyz.T; w=np.char.startswith(m.name_of.astype(str),'web'); return w&(np.hypot(x-1e3*SK,z-1e3*NK)<1e3*FE['eye'])
if __name__=='__main__':
    lo_cases=lo.cases(); sz=float(sys.argv[1]) if len(sys.argv)>1 else 45.; t0=time.time(); m=build(sz,f'femur{sz:g}'); t1=time.time(); r=evaluate(m,factors,'femur',sz,skip=eyes,save='nosave' not in sys.argv); print(f'{sz:g} mm, {len(m.N)} nodes, solve {t1-t0:.0f} s, plates {mass(m):.0f} kg'); show(r,14); [print('  tube welds',c,m.tube_hot(factors(lo_cases[c]))) for c in ('W1','W4')]; o=fatigue(m,factors); showf(o)
    if 'MAP' in sys.argv: grid_map(m,factors,'web 1',[0,2],cell=100); [print(k,round(v)) for k,v in masses(m).items()]
