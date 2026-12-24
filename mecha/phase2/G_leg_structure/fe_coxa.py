"""Coxa, shell model. Axes X = r outboard, Y = t, Z up, origin at the hip pin. Pins and king tube are beams, tight in their eyes.
Unit loads: hip pin at the two femur bushes (4), side thrust on one cheek (1), hip cylinders at their base pins (2), yaw cylinders (2). Held at the two frame bushes (z +/-0.37) sideways, thrust at the upper one.
Run: python fe_coxa.py [mesh mm]"""
import sys,time; from fe import *; from design import *; import loads as lo; from report_fe import *
U=1e5
def build(sz,name='coxa',**k):
    P=coxa_plates(); m=Model(P,sz,**k); C=CO; y1,y2=1e3*C['cheek_t'],1e3*C['web_t']; b=1e3*BASE_H[[0,2]]; kr=1e3*C['kr']; zd=1e3*C['zd']; za=1e3*C['yarm_z']; ay=1e3*LKY; ko=500*C['king_od']; H=A.PIN['hip']; B=A.PIN['hipbase']; sp=500*H['sp']; e=1e3*A.EH; ew=1e3*A.EYE/4
    rig=[(m.circle((0,s*y1,0),500*H['D']),(0,s*y1,0)) for s in (1,-1)]+[(m.circle((b[0],s*y,b[1]),500*B['D']),(b[0],s*y,b[1])) for s in (1,-1) for y in (y1,y2)]
    rig+=[(m.circle((kr,0,z),ko),(kr,0,z)) for z in (zd,za,-za,-zd)]+[(m.circle((kr,s*ay,za),500*A.PIN['yawarm']['D'])+m.circle((kr,s*ay,-za),500*A.PIN['yawarm']['D']),(kr,s*ay,0)) for s in (1,-1)]
    pins=[dict(st=[((0,y1,0),0),((0,sp,0),None),((0,0,0),None),((0,-sp,0),None),((0,-y1,0),1)],od=1e3*H['D'],id=1e3*H['d'])]
    for i,s in ((2,1),(4,-1)): pins.append(dict(st=[((b[0],s*y1,b[1]),i),((b[0],s*(e-ew),b[1]),None),((b[0],s*(e+ew),b[1]),None),((b[0],s*y2,b[1]),i+1)],od=1e3*B['D'],id=1e3*B['d']))
    zk=1e3*C['zking']; pins.append(dict(st=[((kr,0,z),r) for z,r in ((zk,None),(zd,6),(za,7),(-za,8),(-zd,9),(-zk,None))],od=1e3*C['king_od'],id=1e3*C['king_id']))
    bc=[('N',[700301,700311],1,2),(6,'T',3,3),(6,'R',3,3)]; n=lambda q,j:700001+100*q+2*j
    st=[[(n(0,1),'P',1,U)],[(n(0,1),'P',3,U)],[(n(0,3),'P',1,U)],[(n(0,3),'P',3,U)],[(0,'T',2,U)]]+[[(n(q,j),'P',d,U/2) for q in (1,2) for j in (1,2)] for d in (1,3)]+[[(10,'T',1,U)],[(11,'T',1,U)]]
    return m.solve(name,rig,bc,st,pins=pins)
def factors(p):
    F=p['hippin']; M=p['Mlat_hip']; a=A.PIN['hip']['sp']; fz1,fz2=F[:,2]/2+M[:,0]/a,F[:,2]/2-M[:,0]/a; fr1,fr2=F[:,0]/2-M[:,2]/a,F[:,0]/2+M[:,2]/a; c=-(p['Fh']/2)[:,None]*p['eh']
    T=(p['foot'][:,0]+CX)*p['F'][:,1]; Ab=lo.AR(LK['yaw']['bore']/1e3); An=Ab-lo.AR(LK['yaw']['rod']/1e3); s=Ab/(Ab+An); q=T/LKY; f1=np.where(q>0,s*q,(1-s)*q); f2=np.where(q>0,-(1-s)*q,-s*q)      # the pushing cylinder has the full bore area
    return np.stack([fr1,fz1,fr2,fz2,F[:,1],c[:,0],c[:,2],f1,f2])/U
def eyes(m): x,y,z=m.xyz.T; b=1e3*BASE_H; n=m.name_of.astype(str); return (np.char.startswith(n,'cheek')&(np.hypot(x,z)<1e3*CO['eye'][0]))|((np.char.startswith(n,'cheek')|np.char.startswith(n,'outer web'))&(np.hypot(x-b[0],z-b[2])<1e3*CO['base'][0]))|((np.char.startswith(n,'top deck')|np.char.startswith(n,'bottom deck'))&(np.hypot(x-1e3*CO['kr'],y)<1e3*CO['boss'][0]))|(np.char.startswith(n,'yaw arm')&(np.hypot(x-1e3*CO['kr'],abs(y)-1e3*LKY)<1e3*CO['yarm_r']))
if __name__=='__main__':
    sz=float(sys.argv[1]) if len(sys.argv)>1 else 45.; t0=time.time(); m=build(sz,f'coxa{sz:g}'); t1=time.time(); r=evaluate(m,factors,'coxa',sz,skip=eyes); print(f'{sz:g} mm, {len(m.N)} nodes, solve {t1-t0:.0f} s, total {time.time()-t0:.0f} s, plates {mass(m):.0f} kg'); show(r)
