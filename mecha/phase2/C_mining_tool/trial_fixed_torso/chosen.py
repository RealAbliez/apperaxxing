"""Trial only: the chosen yoke (b): boom foot z 3.20, boom 3.30, stick 3.00 m, upright park 70/-60/-20; exact smallest gaps for all swings to +/-42 deg, also with every joint 1 deg off. Run: python chosen.py (40 s). Writes chosen_data.json"""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from options import *
C_={}; A_=((2.10,-1.15),3.2,3.3,3.0)
for nm,V in (('nominal',[(70,-60,-20)]),('1 deg off',[(71,-59,-19),(71,-61,-21),(69,-61,-19),(69,-59,-21),(71,-59,-21),(69,-61,-21)])):
    o={}
    for v in V:
        p,r=rake(*v,0,*A_); o['cutting arm, all poses']=min(o.get('cutting arm, all poses',(9,)),cutgap(p,r,(0,))[0]); o['cutting arm, three strips']=min(o.get('cutting arm, three strips',(9,)),cutgap(p,r,(0,),allp)[0])
        for s in (range(-42,43,6) if nm!='nominal' else range(-42,43,3)):
            d=yoke(p,s); w=still(d,r); w['uncut face, x 5.825']=5.825-float((d[:,0]+r).max()); w['broken rock at the toe']=heap(d[:-5],r[:-5])
            for k,x in w.items(): o[k]=min(o.get(k,(9,)),(round(x,2),s))
    C_[nm]=o; print(nm,o)
b=bandb(*A_,lim=(-25,11)); C_['band']=b; print('band',rng(b),b)
print('drum reach to the right at x 5.8, swing limit',{k:(O[f'c right limit {k}'],round((5.8-XP)*math.tan(rd(O[f'c right limit {k}'])),2)) for k in (3.2,3.5)}); json.dump(C_,open(HERE/'chosen_data.json','w'),indent=1,default=str)
