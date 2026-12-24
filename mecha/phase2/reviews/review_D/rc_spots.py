import sys; sys.path.insert(0,'/home/user/apperaxxing/mecha/phase2/reviews/review_D')
from rc_life import *
O={}
P=Part('boom_f'); F=('fork plate inside at the lift boss step',(2332,258,-255),(.873,0,.488),(0,-1,0),50); G=('foot plate inside at the diaphragm ledge',(319,244,-166),(-1,0,0),(0,-1,0),78)
for sh,l in ((0,'elbow side force shared by both fork arms (as H)'),(1,'all on one fork arm (one thrust washer)')):
    for v,vl in ((dict(),'8 %'),(dict(z=.05),'5 %')): O[f'boom, {l}, {vl}']=report(f'{l} {vl}',P,[F,G],var=v,sharing=sh)
O['boom, 4 x drum speed']=report('4x',P,[F,G],hx={4:1.},sharing=0)
P=Part('hitch_f'); S=[('end of low ledge',(124,238,-149),(-.88,0,.48),(0,-1,0),46),('end of top ledge',(-300,238,408),(-1,0,-.06),(0,-1,0),46)]
for v,vl in ((dict(),'8 %'),(dict(z=.05),'5 %')):
    for h_ in (0,1): O[f'hitch, tilt pin {"tight" if h_ else "loose"} in its bosses, {vl}']=report(f'hitch held {h_} {vl}',P,S,var=v,held=bool(h_))
O['hitch, 4 x drum speed']=report('4x',P,S,hx={4:1.})
json.dump(O,open(H/'rc_life.json','w'),indent=1)
