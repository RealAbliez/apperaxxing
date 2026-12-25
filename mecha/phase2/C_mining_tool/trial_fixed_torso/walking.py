"""Trial only: walking park (top at most 5.6 m, lowest point at least 1.27 m, front as short as possible with 0.12 m gaps; today's front is at 5.99 m, a result, not a limit) and upright park with the longer booms; exact. Also what a 0.1 m longer boom and higher foot do to the post moment. Run: python walking.py (30 s)"""
from opt_a import *
O={}
for nm,Z,l1,l2 in (('today',2.7,3.2,3.0),('(b)',3.2,3.3,3.0),('(b) foot 3.1',3.1,3.3,3.0),('(c)',2.7,3.5,3.0)):
    b=[]
    for q1 in range(4,60,2):
        for q2 in range(-120,-40,2):
            for sw in range(-24,13,4):
                p,r=rake(q1,q2,sw,0,(2.10,-1.15),Z,l1,l2); w=slice(0,-5); t=float((p[:,2]+r).max()); lo=float((p[w,2]-r[w]).min()); fx=float((p[:,0]+r).max())
                if t>5.6 or lo<1.27: continue
                g=[float((dist(*turn(p,0.),ALL['walking'])-r).min()),fstill(p[w],r[w],'leg'),fstill(p,r,'rf'),fstill(p,r,'rf2'),fstill(p[w],r[w],'bx')]; b.append((round(min(g),2),(q1,q2,sw),round(t,2),round(lo,2),round(fx,2),round(float((p[:,1]-r).min()),2)))
    b=sorted([x for x in b if x[0]>=.12],key=lambda x:x[4]); print(nm,'walking parks',len(b),b[:1])
    if b:
        p,r=rake(*b[0][1],0,(2.10,-1.15),Z,l1,l2); w=slice(0,-5); e=dict(arm=cutgap(p,r,(0,),{'walking':ALL['walking']})[0][0],legs=round(capgap(p[w],r[w],LEG35),2),rest=round(min(v for k,v in still(p,r).items() if k!='legs, all poses, yaw to 35 deg'),2)); print('   exact',e); O[nm]=dict(park=b[0],exact=e)
    zb=Z+.06; h=[(math.hypot(x,z-zb)) for x in np.arange(1.5,.985*(l1+l2),.05) for z in np.arange(0,4,.25) if math.hypot(x,z+.45-Z)<=.985*(l1+l2)]; print('   largest lever of the blade force about the post mid-height:',round(max(h),2),'m ->',round(45*max(h)),'kNm')
json.dump(O,open(HERE/'walking_data.json','w'),indent=1)
