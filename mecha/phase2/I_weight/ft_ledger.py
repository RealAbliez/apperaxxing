"""Second study: masses with each saving counted once, and stability of the resulting machine (method of stability.py, package D's and the lead's code, read only). Run after ft_shell.py and ft_roll.py: python ft_ledger.py. About 4 min. Writes results_ft_ledger.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import masses_now as N; SH=json.load(open(H/'results_ft_shell.json')); RO=json.load(open(H/'results_ft_roll.json')); fr=N.fr; O={}
to=SH['torso, mesh 70']['total_kg']; po=SH['post, mesh 50']['total_kg']; v5=RO['V5']['mass_kg']; f=fr['frame']; g=lambda s:next(v for k,v in f.items() if k.startswith(s)); t=fr['torso']
base={'legs':N.L[0][1],'leg cylinders and services':N.L[1][1],'hip frame, with package G newer bays':sum(f.values())-f['package G bay plates, from the shell model']+N.G['all_eight_bays'],'torso':sum(t.values()),'roll frame, D-48':5327,'roll frame mounts (A, estimate)':1000,'power':N.L[5][1],'cutter':3650,'arm':N.L[7][1],'rake arm, D-46':2097,'slew set':1612,'cab, 10 mm, with mounts':2400,'access, water':1500,'electrics':580,'fasteners':445}
gone=sum(t.values())+g('frame ring')+g('catcher lip')+g('ring drum')+g('slew stop')+1612
new={'torso box, cab beams, post lugs (calculated)':to,'swing post (calculated)':po,'weld 2 %':.02*(to+po),'rake post box (A)':t['rake post box']+t['rake post box, top'],'decking, eyes, shelf, shoulder bushes (A)':240+60+t['shoulder shelf']+45,'two post pins 170 mm, bushes, thrust washer (estimate)':165,'two swing cylinders (B)':260,'cylinder brackets, crank lugs, stops, lock pin (estimate)':200,'frame deck closed and bulkheads under torso (estimate)':300}
n=sum(new.values()); bay=2*(N.G['bays_by_station']['L2']-N.G['bays_by_station']['L3']); A=[gone-1.3*n,gone-1.1*n+bay,gone-.95*n+bay]; B=[0,5327-v5,5327-v5+150]
Gt=[1200,2400,4800]; sm={'Dust water 350 l':(0,350,350),'covers, steps, rails in aluminium':(60,150,240),'guards, walkways':(80,160,250),'foot sole 16 mm':(0,151,151)}; sm3=[sum(v[i] for v in sm.values()) for i in range(3)]
tot=sum(base.values()); fin=[tot-a-b-c-d for a,b,c,d in zip(A,B,Gt,sm3)]
O=dict(base={k:round(v) for k,v in base.items()},base_total=round(tot),removed=round(gone),new_parts={k:round(v) for k,v in new.items()},new_total=round(n),bays_uncut=round(bay),A_low_likely_high=[round(x) for x in A],B_low_likely_high=[round(x) for x in B],G_tapers=Gt,small=sm,small_total=sm3,machine_low_likely_high=[round(x) for x in fin],note='low: new parts grow 30 %, likely 10 %, high shrink 5 %; G low is half its own estimate')
O['frame_torso_mount']={'today':round(base['hip frame, with package G newer bays']+base['torso']+1612),'fixed, likely':round(base['hip frame, with package G newer bays']+base['torso']+1612-A[1])}
fn=H/'results_ft_ledger.json'; print(json.dumps(O,indent=1))
src=open(H/'stability.py').read(); i=src.index('for st in S:'); x=src[:i].replace("S=json.load(open(H/'results_ledger.json'))['states']","S=STATES").replace("'results_stability.json'","'results_ft_stability.json'")
fr0=base['hip frame, with package G newer bays']; com=dict(legs=base['legs']+base['leg cylinders and services'],power=base['power'],cutter=3650,arm=base['arm'],access=1500,electrics=580,fasteners=445,water=700,fuel_l=470); com['rake arm']=2097
now=com|{'frame':fr0+1000,'torso':base['torso'],'slew':1612,'cab':2400,'roll frame':5327}; k=1.1; sav=.2*0
lik=com|{'legs':com['legs']-151-.75*2400,'frame':fr0+1000-g('frame ring')-g('catcher lip')-g('ring drum')-g('slew stop')-bay+300*k-.25*2400-150,'torso':k*(n-300-260),'slew':260*k,'cab':2400,'roll frame':v5,'access':1500-350-160,'water':350}
STATES={'today':now,'fixed torso, likely':lik}; ex=dict(STATES=STATES,__file__=str(H/'stability.py'),__name__='x'); sys.argv=sys.argv[:1]; exec(x,ex); it=ex['items']
def items(st,walk=True,light=False):
    L=it(st,walk,light)
    for q in L:
        if q['name']=='roll frame': q['pos']=[-1.65,0.,4.82] if st=='today' else RO['V5']['centre']
        if st!='today' and q['name'].startswith('cab with'): q['pos']=[q['pos'][0]-.65,q['pos'][1],q['pos'][2]-.5]; q.pop('pos_walk',None)
        if st!='today' and q['name'].startswith('torso frame'): q['pos']=[1.0,.1,2.55]; q.pop('pos_walk',None)
    return L
ex['items']=items; ex['O']={}; exec(src[i:],ex); O['stability']=ex['O']; fn.write_text(json.dumps(O,indent=1,default=float))
