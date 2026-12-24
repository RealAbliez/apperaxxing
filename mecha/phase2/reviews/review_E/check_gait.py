"""Review E: support margins of every released walking pattern, own code. sig=1: package E's convention (body moves only while a leg is in the air). sig=0.6: real timing, 0.80 s swing and 0.53 s transfer."""
import json,time,pathlib; from own_gait import *; t0=time.time(); O={}; A=range(0,360,15); A3=range(0,360,30)
def row(nm,mk,n0,n1): O[nm]=o=sweep(mk,n0,n1); print(f"{nm:58s} stand {o['stand']:.3f} lost {o['lost']:.3f} foot {o['foot']:.0f} / {o['foot_lost']:.0f} {o['at']} {o['lost_at']} {o['range']}",flush=True)
print('CG',CG,'items',ITEM,'inertia',INERT); 
for tag,s1,s8 in (('',1.,1.),('real timing, ',SIGP,.82/1.35)):
    for d in ((0,),(10,)):
        az=A if d[0] else (0,)
        row(f'{tag}{d[0]} deg pairs ahead, stride 1.1',[Gait(PAIR,1.1,deg=d[0],az=a,sig=s1) for a in az],4,8)
        row(f'{tag}{d[0]} deg pairs astern, stride 1.1',[Gait(PAIR[::-1],1.1,180,deg=d[0],az=a,sig=s1) for a in az],4,8)
        row(f'{tag}{d[0]} deg pairs sideways 0.5',[Gait(PAIR,.5,90,deg=d[0],az=a,sig=s1) for a in az],4,8)
        row(f'{tag}{d[0]} deg pairs turn 6 deg a cycle',[Gait(PAIR,0,turn=6*x,deg=d[0],az=a,sig=s1) for a in az for x in (1,-1)],0,4)
        row(f'{tag}{d[0]} deg pairs start and stop ahead 1.1',[Gait(PAIR,1.1,deg=d[0],az=a,sig=s1,start=True) for a in az]+[Gait(PAIR,1.1,deg=d[0],az=a,sig=s1,end=12) for a in az],0,12)
        row(f'{tag}{d[0]} deg pairs start sideways 0.5',[Gait(PAIR,.5,90*x,deg=d[0],az=a,sig=s1,start=True) for a in az for x in (1,-1)],0,8)
    for nm,sh,lev in (('',.20,5.),(' at trip',.16,4.)):
        kw=dict(deg=25,sig=s8,shift=sh,lev=lev)
        row(f'{tag}25 deg ahead 1.0{nm}',[Gait(W1,1.,az=a,**kw) for a in A],8,16)
        row(f'{tag}25 deg astern 1.0{nm}',[Gait(AFT,1.,180,az=a,**kw) for a in A3],8,16)
        row(f'{tag}25 deg sideways 0.5{nm}',[Gait(CRAB,.5,90,az=a,**kw) for a in A3],8,16)
        row(f'{tag}25 deg turn 6 deg{nm}',[Gait(TURN,0,turn=6,az=a,**kw) for a in A3],0,8)
        row(f'{tag}25 deg start ahead 1.0{nm}',[Gait(W1,1.,az=a,start=True,**kw) for a in A3],0,16)
        row(f'{tag}25 deg start sideways 0.5{nm}',[Gait(CRAB,.5,90,az=a,start=True,**kw) for a in A3],0,16)
        row(f'{tag}25 deg stop ahead 1.0{nm}',[Gait(W1,1.,az=a,end=24,**kw) for a in A3],8,24)
        row(f'{tag}25 deg stop sideways 0.5{nm}',[Gait(CRAB,.5,90,az=a,end=24,**kw) for a in A3],8,24)
json.dump(O,open(pathlib.Path(__file__).with_name('gait_own.json'),'w'),indent=1); print(time.time()-t0,'s')
