"""Masses from the plate outlines (exact areas, no mesh): plate area by polygons, thickness by zones and rings as in the shell model. Run: python masses.py"""
import json; from shapely.geometry import Polygon,Point; from shapely.ops import unary_union; from design import *
cyl=lambda D,L,d=0.:math.pi/4*(D*D-d*d)*L*RHO
def frame(p):
    P=np.array(p['pts'],float); o=P[0]; n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a-o,b-o)
    n/=np.linalg.norm(n); u=P[np.argmax(np.linalg.norm(P-o,axis=1))]-o; u=u-n*(u@n); u/=np.linalg.norm(u); v=np.cross(n,u); return lambda q:(float((np.array(q,float)-o)@u),float((np.array(q,float)-o)@v))
def plate(p):
    f=frame(p); C=lambda c,r:Point(f(c)).buffer(r,64); G=lambda L:Polygon([f(q) for q in L]).buffer(0)
    s=unary_union([G(p['pts'])]+[C(*d) for d in p.get('disks',[])]); s=s.difference(unary_union([C(*h) for h in p.get('holes',[])]+[G(c) for c in p.get('cuts',[])])); left=s; m=0.      # later zones win, rings win over zones
    for g,t in [(C(c,r),t) for c,r,t in p.get('rings',[])][::-1]+[(G(z),t) for z,t in p.get('zones',[])][::-1]: m+=left.intersection(g).area*t; left=left.difference(g)
    return (m+left.area*p['t'])*RHO*1e-9
def table(P):
    o={}
    for p in P: n=p['name']; n=n[:-2].rstrip() if n[-1] in '10' and n[-2] in ' -' else n; o[n]=o.get(n,0)+plate(p)
    return o
def leg():
    A_=json.load(open(A_DIR/'results_leg.json')); a=AN; b,c=FE['hub'],FE['knee']; D=AN; rp=lambda r0,r1,z:math.pi/3*(r0*r0+r0*r1+r1*r1)*z*RHO
    bo=math.pi/4*D['bore']**2*RHO; stud=4/3*math.pi*(D['ball']/2)**3*RHO*.96+cyl(D['neck'],D['z_neck']-.085)+rp(D['neck']/2,D['stud']/2,D['z_stud']-D['z_neck'])+cyl(D['stud'],D['z_flange']-D['z_stud'])+.30*.27*D['flange_t']*RHO-bo*.27
    end=[p for p in tibia_plates() if p['name']=='stud plate']; cup=cyl(D['cup_od'],.150)-2/3*math.pi*D['seat']**3*RHO; rr=D['rib_r']-D['cup_od']/2
    q=dict(femur={'plates':sum(table(femur_plates()).values()),'hip and knee hub tubes':cyl(b[0],.40,b[1])+cyl(c[0],.40,c[1]),'hip-cylinder boss':2*cyl(FE['lug'][0],.045,FE['lug'][1]),'stops, hose clips, weld':12},
     tibia={'plates and forged nodes':sum(table(tibia_plates()).values())-table(end)['stud plate'],'ankle forging: ball, neck, stud, flange':stud,'weld, clips':6},
     coxa={'plates and forged nodes':sum(table(coxa_plates()).values()),'king tube, bored out between the pins':cyl(CO['king_od'],2*CO['zking'],CO['king_id'])-cyl(CO['king_mid'],2*(CO['zking']-A.PIN['king']['L']),CO['king_id']),'weld, stops':12},
     foot={'sole, 450 HB':math.pi*D['foot_r']**2*D['sole']*RHO,'ribs':D['nrib']*rr*(D['rib_h']+D['rib_he'])/2*D['rib_t']*RHO,'cup forging':cup,'upper ring and skirt':math.pi*.84*.05*.010*RHO+math.pi*.5*.10*.008*RHO,'retaining ring, bolts':cyl(.30,.04,.19)+4,'cleats':20.8,'centring springs, boot':8},
     pins={'package A sizes':sum(A_['pins'].values())},bearings={'package A':34.}); return q
def bay(kind='std'):
    t=table(bay_plates(kind)); B=BY; bare=2*(plate(dict(t=1e3*B['deckt'],pts=mm([(-B['L'],0,0),(B['L'],0,0),(B['L'],B['yw'],0),(-B['L'],B['yw'],0)]))))+plate(dict(t=1e3*B['webt'],pts=mm([(-B['L'],0,-B['zd']),(B['L'],0,-B['zd']),(B['L'],0,B['zd']),(-B['L'],0,B['zd'])]))); return t,sum(t.values())-bare,bare
if __name__=='__main__':
    q=leg(); T={k:sum(v.values()) for k,v in q.items()}; print('per leg, kg:',{k:round(v) for k,v in T.items()},'total',round(sum(T.values())),'working allowance 2800'); [print(' ',k,{a:round(b) for a,b in v.items()}) for k,v in q.items()]
    for n,P in (('tibia',tibia_plates()),('coxa',coxa_plates()),('femur',femur_plates())): print(n,{k:round(v) for k,v in table(P).items()})
    t,x,b=bay(); print('frame bay, one leg side, kg:',{k:round(v) for k,v in t.items()}); print(f'steel over the bare {1e3*BY["deckt"]:.0f} mm spine {x:.0f} kg (package A had 562 in the same place: brackets 345, front extra 23, strips 94, anchors 22, station bulkheads 78; working allowance 930)')
    json.dump(dict(leg={k:{a:round(b,1) for a,b in v.items()} for k,v in q.items()},leg_total=round(sum(T.values()),1),leg_limit=2800,plates={n:{k:round(v,1) for k,v in table(P).items()} for n,P in (('tibia',tibia_plates()),('coxa',coxa_plates()),('femur',femur_plates()))},bay={k:round(v,1) for k,v in t.items()},bay_extra=round(x,1),bay_limit=930),open(HERE/'results_mass.json','w'),indent=1)
