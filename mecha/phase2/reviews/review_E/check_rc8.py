"""Review E, Recheck 2: package E's safety list (repair 3) with every part counted. Its V=0.10 counts only a tenth of each angle sensor and of the other legs' pressure sensors, because the set compares them with others; the same comparison is then credited again as 99 % diagnostic coverage. Here V=1, own Markov model of check_pl.py. Writes rc8_pl.json"""
import io,contextlib,json,pathlib
with contextlib.redirect_stdout(io.StringIO()): from check_pl import *
R={}; Y.update(ct=100)
L=lambda **k: dict(so=2,vB=7,ct=1,**k)
for lab,y,V_ in (('as filed, V 0.1',{},.1),('every part counted',{},1.),('every part counted, better parts (controller 300, angle 726, pressure 2090 y)',dict(ct=300,ang=726,press=2090),1.)):
    for b in (.02,.05):
        o=dict(Y); Y.update(y); Y['so']=1e9
        for n,A,B in (('SF01',dict(press=2+14*V_,so=1,vB=1,ct=1),dict(press=4+24*V_,so=1,vB=1,ct=1)),('SF02b',L(ang=3*V_,press=4),)*1+(L(ang=3*V_,press=4),),('SF04',L(incl=1),L(incl=1)),('SF12',L(incl=1,ang=9*V_),L(incl=1,ang=9*V_)),('SF23',L(incl=1,ang=9*V_,key=1),L(incl=1,ang=9*V_,key=1))):
            a,c=mttf(A),mttf(B); q=pfh(a,c,beta=b); R[f'{lab}; beta {b}; {n}']=dict(channel_y=[round(a,1),round(c,1)],PFHd=float(f'{q:.2e}'),PL=level(a,c,q,.99)); print(f'{lab:80s} beta {b} {n:6s} {a:.0f}/{c:.0f} y {q:.2e} {level(a,c,q,.99)}')
        Y.clear(); Y.update(o)
json.dump(R,open(pathlib.Path(__file__).with_name('rc8_pl.json'),'w'),indent=1)
