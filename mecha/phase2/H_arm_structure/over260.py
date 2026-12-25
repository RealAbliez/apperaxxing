"""Information case: tool force with both safety trips dead (package C with this arm: 271 and 302 kN; 212 and 237 kN with a cap stuck open), any direction, every pose. Pins and bores against fully plastic values, cylinder pressures against the 380 bar holding valve reliefs. Plate stresses: strength.py. Writes over260.json. Run: python over260.py 212 237 260 271 302"""
import sys,json,math,numpy as np; from design import *; import statics as ST,checks as CK; from statics import solve,dead_loads
O={}; FY=700.
def plastic(P,b):
    """share of the fully plastic strength of a bored pin, bending and shear added by the square"""
    d=P['d_mm']; W=math.pi/32*(d**4-b**4)/d; Zp=(d**3-b**3)/6; return round(math.hypot(P['bend_MPa']*W/(Zp*FY),P['shear_MPa']*.75*3**.5/FY),2)
P=CK.lin()
for t in (51,75): RELIEF['pull']['tilt']=t; r=CK.reliefs(P); O[f'reliefs, tilt pull {t} bar']={k:v for k,v in r.items() if k!='self_hold_bar'}; print(t,O[f'reliefs, tilt pull {t} bar'])
for F0 in map(float,sys.argv[1:]):
    w={}; ov={}; n=0; hd={k:9e9 for k in ('lift','stick','tilt')}
    for k,q in POSES.items():
        g=geo(q)
        for e in ST.dirs():
            o=solve(q,[('tool',g['D'],F0*e)]+dead_loads(q,g),g); n+=1; m=0
            for J in 'WES': w[J]=max(w.get(J,(0,)),(float(o[J+'max']),k))
            for c in ('lift','stick','tilt'): s='push' if o[c]>0 else 'pull'; pr=float(bar(c,o[c])); w[f'{c} {s}']=max(w.get(f'{c} {s}',(0,)),(float(abs(o[c])/CYL[c]['n']),k,round(pr))); m=max(m,pr); hd[c]=min(hd[c],F0*HOLD/max(pr,1))
            ov['cases over the holding relief']=ov.get('cases over the holding relief',0)+(m>HOLD)
    S_={a:max(v[0] for k,v in w.items() if k.split()[0]==a) for a in ('lift','stick','tilt','W','E','S')}; pn=CK.pins(S_); [x.__setitem__('plastic_use',plastic(x,WR_BORE if a[:5]=='wrist' else TI_BORE if a[:9]=='tilt load' else LI_BORE if a[:4]=='lift' else PIN_BORE)) for a,x in pn.items() if a[:8]!='shoulder']
    O[f'{F0:g} kN']=dict(forces={k:(round(v[0]),*v[1:]) for k,v in w.items()},share_of_cases_over_380_bar=round(ov['cases over the holding relief']/n,3),pins=pn,bores=CK.tube_and_bores(S_)); print(F0,O[f'{F0:g} kN']['forces'],O[f'{F0:g} kN']['share_of_cases_over_380_bar']); print('  ',{a:(x['bend_MPa'],x['shear_MPa'],x.get('plastic_use')) for a,x in pn.items()}); print('  ',O[f'{F0:g} kN']['bores'])
json.dump(O,open(HERE/'over260.json','w'),indent=1)
