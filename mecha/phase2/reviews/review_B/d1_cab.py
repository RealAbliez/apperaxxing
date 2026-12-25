"""Own hand checks: cab frame RHS 200x150x12.5 S355 at 90 t, FOPS plate, S960 wall classes, mass centre/inertia with the present mass list."""
import math,yaml,json,numpy as np,pathlib
H=pathlib.Path(__file__).resolve().parent; m=90.; Flat,U,Fv,Fx=10*m,2.03*m,19.61*m,8*m
def rhs(h,b,t,ro=1.5,ri=1.):                                   # hot finished tube with rounded corners (EN 10210-2 radii 1.5t and 1.0t)
    def solid(h,b,r): A=h*b-(4-math.pi)*r*r; g=(10-3*math.pi)/(12-3*math.pi)*r; return A,(b*h*h/4)-(4-math.pi)*r*r*(h/2-g)      # g: distance of the corner cut-out centroid from the edge
    A1,W1=solid(h,b,ro*t); A2,W2=solid(h-2*t,b-2*t,ri*t); return A1-A2,W1-W2
for t in (12.5,14.2):
    A,Wy=rhs(200,150,t); _,Wz=rhs(150,200,t); My,Mz=Wy*355e-6,Wz*355e-6; F,G=8*My/1.55,8*Mz/1.55; print(f'{t} mm: A {A:.0f} mm2, Wpl {Wy/1e3:.0f}/{Wz/1e3:.0f} cm3; lateral {F:.0f} kN ({100*(F/Flat-1):+.0f} %), lengthways {G:.0f} kN ({100*(G/Fx-1):+.0f} %), energy to 362 mm {F*(.362-F/62e3/2):.0f} kJ of {U:.0f}; roof travel for the energy {1e3*(U/F+F/62e3/2):.0f} mm; P-delta of the vertical load at that travel {Fv*(U/F)/1.55:.0f} kN')
tp,fy=10e-3,355e6; Pc=math.pi*fy*tp**2; km=2*math.pi*fy*tp/math.log(.58/.1); d=(-Pc+math.sqrt(Pc**2+2*km*11.6e3))/km; print('roof plate, 11.6 kJ: dent',round(d*1e3),'mm; strain in the plate, membrane mean (slope^2/2)',round(.5*(d/(.58-.1))**2,4))
eps=math.sqrt(235/864)
for h,t in ((200,16),(200,10),(180,8.8),(180,8),(160,8.8),(150,7.1),(150,6.3),(140,6.3),(130,6.3),(120,6.3),(110,5),(90,5),(130,5)): c=(h-3*t)/t; print(f'{h}x{t}: c/t {c:.1f}, with fy 960 class',1 if c<33*math.sqrt(235/960) else 2 if c<38*math.sqrt(235/960) else 3 if c<42*math.sqrt(235/960) else 4,'| with 864 class',1 if c<33*eps else 2 if c<38*eps else 3 if c<42*eps else 4,end='; ')
print(); C=yaml.safe_load(open(H.parents[2]/'00_master/params.yaml'))['machine']; L=[(i['kg'],i.get('pos_walk',i['pos'])) for i in C['masses']]; L=[(k,p) for (k,p),i in zip(L,C['masses'])]
print('sum of the list',sum(k for k,_ in L)); q=[(3457.,p) if 0 else (k,p) for k,p in L]; bal=[i['kg'] for i in C['masses'] if 'ballast' in i['name']][0]
def cgof(L): M=sum(k for k,_ in L); return M,sum(k*np.array(p) for k,p in L)/M
print('list',cgof(L)); D=json.load(open(H/'d1_data.json')); print('D at 90 t',D['mcj'][:2])
# present state (D-66..D-72): frame 17.3 t with roll-frame feet, torso 8.84 t, roll frame 5.58 t at (-1.59,0,4.85), cab 2.507 t, legs 8 x (3457+95) kg, no ballast
new=[]
for i in C['masses']:
    k,p,n=i['kg'],i.get('pos_walk',i['pos']),i['name']
    if 'ballast' in n: continue
    if n.startswith('hip frame'): k=17300.
    if n.startswith('torso frame'): k=8840.
    if n.startswith('cab with'): k=2507.
    if n.startswith('leg '): k=3552.
    new.append((k,p))
new.append((5583.,(-1.59,0,4.85))); M,c=cgof(new); J=sum(k*((np.array(p)-c)@(np.array(p)-c)*np.eye(3)-np.outer(np.array(p)-c,np.array(p)-c)) for k,p in new); print('present parts',round(M),'kg, centre',c.round(3),'point inertia',np.diag(J).round(0),'D',np.diag(D['mcj'][2]).round(0))
