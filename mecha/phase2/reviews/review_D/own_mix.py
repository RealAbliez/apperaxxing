"""Review D: does the assumed split of the swing over 1, 2, 3 times drum speed matter? Same total swing (50 %), other splits; and other drum speeds. Lift, stick, tilt lug holes, own 10-freedom model."""
import own_dyn as D,json
O={}
for lab,mix in (('C and D: 72/16/12 % of energy',{1:.85,2:.40,3:.34}),('all at drum speed',{1:1.}),('equal thirds',{1:.577,2:.577,3:.577}),('all at 2x',{2:1.}),('all at 3x',{3:1.}),('all at 4x',{4:1.})):
    D.HX=mix
    for z,kh in ((.08,5e6),(.05,1.1e6)):
        a,L,_=D.cyl_study(kh,14.8e6,z); O[f'{lab}, damping {z}, legs {kh/1e6}']={k:round(v) for k,v in L.items() if 'hole' in k or 'root' in k}; print(f'{lab:32s} damping {z:.0%} legs {kh/1e6} MN/m', {k:round(v) for k,v in L.items() if 'hole' in k}, 'fillet root, class 36',{k:round(v) for k,v in L.items() if 'root' in k})
json.dump(O,open(D.H/'own_mix.json','w'),indent=1)
