"""Review D: tilt horn on the hitch as a cantilever. C gives it only a mass: calc.py line 72, 2 plates 0.80 x 0.25 x 0.020 m. Its lug hole is checked, its bending is not.
Bending at the point where the horn leaves the 500 mm hitch box (0.25 m from the wrist pin) and at the edge of the wrist bosses (0.14 m)."""
from own_arm import *; from own_dyn import dmg,FM,HX,rain
O={}
W=lambda t:2*t*.25**2/6
for x0,nm in ((.25,'face of the hitch box'),(.14,'edge of the wrist bosses')):
    for c,F in (('M1/1.25 mean',M1/1.25),('M1',M1),('M2',M2),('180',180.)):
        b=(0,)
        for k,q in POS.items():
            for a in np.radians(range(0,360,5)):
                o,g=cyl(q,F*u(a)); f,arm,L,e=o['tilt']; tip=g['tilt'][1]; w=tip-g['W']; h=w/np.hypot(*w); P=g['W']+h*x0; Mb=abs(cr(tip-P,f*e)); Nn=abs(f*(e@h)); b=max(b,(Mb/W(.020)/1e3+Nn/(2*.02*.25)/1e3,Mb,k,Mb/W(.082)/1e3+Nn/(2*.082*.25)/1e3,abs(f)))
        O[f'{nm} {c}']=[round(b[0]),round(b[1]),b[2],round(b[3])]; print(f'{nm:28s}{c:13s} tilt force {b[4]:4.0f} kN, moment {b[1]:4.0f} kNm, 2 x 20 mm plates {b[0]:4.0f} MPa, 2 x 82 mm (full lug thickness all along) {b[3]:4.0f} MPa, {b[2]}')
    # fatigue at 50 % swing, no amplification, grid average, steady direction, harmonics only
    d={125:[],92:[]}; rng=np.random.default_rng(1)
    for k in [k for k in POS if k.startswith('r')]:
        best=0
        for a in np.radians(range(0,360,10)):
            f0=cyl(POS[k],np.zeros(2))[0]['tilt'][0]; o,g=cyl(POS[k],u(a)); f,_,_,e=o['tilt']; tip=g['tilt'][1]; w=tip-g['W']; h=w/np.hypot(*w); best=max(best,abs(cr(tip-g['W']-h*x0,(f-f0)*e))/W(.020)/1e3)
        t=np.arange(0,60,.02); x=sum(HX[n_]*np.sin(2*np.pi*n_*65/60*t+p) for n_,p in zip((1,2,3),(0,1,2)))*.5*FM/1e3*best; r=rain(x)
        for cat in d: d[cat].append(3000*60*dmg(r,cat))
    O[f'{nm} life h, class 125 / 92, no resonance']=[round(3000/np.mean(d[c])) for c in (125,92)]; print('   life at 50 % swing without any resonance, class 125 / 92:',O[f'{nm} life h, class 125 / 92, no resonance'],'h')
m20=2*.80*.25*.020*7850; print(f'horn mass at 20 mm {m20:.0f} kg, at 82 mm {m20*4.1:.0f} kg: +{m20*3.1:.0f} kg on a hitch at 399 of 400 kg'); json.dump(O,open(H/'own_horn.json','w'),indent=1)
