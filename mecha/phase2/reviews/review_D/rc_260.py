import sys; sys.path.insert(0,'/home/user/apperaxxing/mecha/phase2/reviews/review_D')
from rc_loads import *
O={}
FY=dict(boom=lambda X:np.where(np.hypot(X[:,0],X[:,2])<200,630,np.where(X[:,0]<600,650,690)),stick=lambda X:690+0*X[:,0],hitch=lambda X:690+0*X[:,0])
for nm in ('boom_f','hitch_f','stick_f'):
    P=Part(nm)
    for sh,l in (((1,0,-1),'side force on one side'),((0,),'side force shared')):
        w,who=envelope(P,260.,POS,sh,sph(7,12)); fy=FY[P.part](P.X); A=np.zeros(len(w)); np.add.at(A,P.F[:,:3].ravel(),np.repeat(P.fa/3,3)); y=(w>fy)&P.cut; far=(P.edge>12)&P.cut; r=dict(largest_12mm_off=spots(P,w,who,far,3),face_area_over_yield_mm2=round(float(P.fa[(w[P.F[:,:3]]>fy[P.F[:,:3]]).all(1)].sum())),over_yield_farthest_from_edge_mm=round(float(P.edge[y].max())) if y.any() else 0); O[f'{nm[:-2]}, {l}']=r; print(nm,l,r)
        if nm=='boom_f': m=(np.hypot(P.X[:,0],P.X[:,2])<215)&far; print('   shoulder boss',spots(P,w,who,m,2))
json.dump(O,open(H/'rc_260.json','w'),indent=1,default=str)
