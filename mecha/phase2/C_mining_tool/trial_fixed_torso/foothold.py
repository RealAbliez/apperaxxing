"""Trial only: the left foothold (5.6, 3.4) on the common yoke at +42 deg; which body is nearest, and the arm length that keeps 0.10 m. Exact. Run: python foothold.py (10 s)"""
from opt_a import *
raised(); PV=(2.10,-1.15); s=42; c,t=math.cos(rd(s)),math.sin(rd(s)); x,y=5.6,3.4; O=[]
for Z in (3.1,3.2):
    for l1,l2 in ((3.2,3.0),(3.3,3.0),(3.4,3.0),(3.3,3.1)):
        k=ik(PV,Z,l1,l2,XP+c*(x-XP)+t*y,-t*(x-XP)+c*y); q,r=rake(*k,0.,PV,Z,l1,l2); u=q[:,:2]-[XP,0]; d=np.c_[XP+c*u[:,0]-t*u[:,1],t*u[:,0]+c*u[:,1],q[:,2]]; w=slice(0,-5); g=dict(legs=capgap(d[w],r[w],STD),roll=min(capgap(d,r,TB['V5']),capgap(d,r,TB['D-48'])),**{m:float((B.dbox(d[w],*BOX[m])-r[w]).min()) for m in BOX},arm=max(float((dist(q[w,0]-XP,q[w,1],q[w,2],qq)-r[w]).min()) for z,qq in RAISED)); m=min(g,key=g.get)
        p2=rake(70,-60,-20,0,PV,Z,l1,l2); pg=min(capgap(np.c_[XP+math.cos(rd(a))*(p2[0][:,0]-XP)-math.sin(rd(a))*p2[0][:,1],math.sin(rd(a))*(p2[0][:,0]-XP)+math.cos(rd(a))*p2[0][:,1],p2[0][:,2]],p2[1],LEG35) for a in range(-42,43,6)); O.append(dict(z=Z,l1=l1,l2=l2,gap=round(g[m],3),nearest=m,swing=round(k[2],1),park_to_legs=round(pg,2))); print(O[-1])
json.dump(O,open(HERE/'foothold_data.json','w'),indent=1)
