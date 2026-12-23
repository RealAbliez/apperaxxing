"""Scores the four concepts to SCORING.md. Formula scores use the anchors; judged scores carry a written reason. Lead-owned."""
import json, pathlib, itertools, copy, yaml, sys
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H/'common')); import firstpass as f
W={'stability':25,'output':20,'tech_risk':20,'mass':10,'cost':10,'operator_site':10,'energy_maint':5}
ID={'C1':'C1_hexapod_hydraulic','C2':'C2_hexapod_hybrid','C3':'C3_quadruped_breaker','C4':'C4_octopod_highforce'}
def lin(x,pts):
    pts=sorted(pts); a,b=(pts[0],pts[1]) if x<=pts[1][0] else (pts[1],pts[2]); y=a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); return round(max(0,min(5,y)),1)
# common programme cost, GBP M, identical scope for all: 150 person-years engineering+safety case 18.0, assessor and insurance 1.2,
# rigs 3.2, cutting trial on hired carrier 1.0, assembly 2.4, quarry trials 3.0, transport and rework 1.5   (A-COST-1, no quotes)
COMMON=30.3; CONT=0.30
# concept-specific: engineering delta (1 person-year per joint above/below 18; C2 +35 for new drive units) and hardware+spares from each report
SPEC={'C1':0+4.0+1.0,'C2':4.2+6.6+1.2,'C3':-0.72+5.2+1.0,'C4':0.72+4.2+1.6}
JUDGED={ # criterion: (score, reason)
 'stability':{'C1':(2.5,'meets minima; leg loss is caught at 8-9 deg against 10, not stable; stall sliding 1.07'),
   'C2':(2.0,'meets minima only with claw and spades down; sliding 1.34; leg loss caught at 5.4 deg'),
   'C3':(1.0,'leg loss is a fall unless four active pads and an interlock work'),
   'C4':(3.5,'meets all minima and is stable after losing a leg; working sliding only 1.31')},
 'tech_risk':{'C1':(3.0,'all parts exist; new integration at a scale not yet built'),
   'C2':(1.5,'leg drive units need development; hybrid adds parts without benefit'),
   'C3':(2.0,'output in massive rock extrapolated; arrest pads are new'),
   'C4':(2.5,'as C1, plus 24 joints, unproven swing circuit, heaviest')},
 'operator_site':{'C1':(3.0,'normal cutter noise and dust; cab leans 10 deg on 25 deg slope'),'C2':(3.0,'as C1; high-voltage cables on moving legs'),
   'C3':(1.0,'about 124 dB(A) source, flyrock zone, vibration likely over limit'),'C4':(2.5,'as C1; cab leans 20 deg on 25 deg slope')}}
MAINT={'C1':-0.5,'C2':-1.0,'C3':-0.5,'C4':-1.0}
rows={}
for c,d in ID.items():
    r=json.load(open(H/'concepts'/d/'results.json')); m=r['mining']; t=m['mass_t']; o=r['production']['UCS100']['net_t_h']; fuel=r['power']['shift_fuel_L']
    cost=round((COMMON+SPEC[c])*(1+CONT),1)
    s={'stability':JUDGED['stability'][c][0],'output':lin(o,[(8,1),(15,3),(25,5)]),'tech_risk':JUDGED['tech_risk'][c][0],'mass':lin(t,[(40,5),(50,3),(70,1)]),
       'cost':lin(cost,[(30,5),(40,3),(50,1)]),'operator_site':JUDGED['operator_site'][c][0],'energy_maint':round(max(0,lin(fuel,[(250,5),(350,3),(500,1)])+MAINT[c]),1)}
    rows[c]=dict(mass=t,out=[r['production'][k]['net_t_h'] for k in ('UCS50','UCS75','UCS100')],fuel=fuel,cost=cost,LC1=m['LC1_working']['axis_horizontal'],LC2=m['LC2_stall']['axis_horizontal'],
       lost=r['walking']['slope25']['min_margin_after_losing_a_stance_leg_m'],scores=s)
tot=lambda s,w: round(sum(s[k]*w[k] for k in w)/sum(w.values())*20,1)
def rank(w,mod=lambda c,s:s): return sorted(((tot(mod(c,dict(r['scores'])),w),c) for c,r in rows.items()),reverse=True)
if __name__=='__main__':
    for c,r in rows.items(): print(c,r['mass'],'t',r['out'],'t/h',r['fuel'],'L','GBP',r['cost'],'M | LC1',r['LC1']['tipping_fos'],r['LC1']['sliding_fos'],'LC2',r['LC2']['tipping_fos'],r['LC2']['sliding_fos'],'leg lost',r['lost'],r['scores'])
    print('BASE',rank(W))
    for k in W: print('double',k,rank({**W,k:2*W[k]}))
    # evidence sensitivities
    def cut7(c,s): # remove the assumed near-rating penalty A-CUT-7
        o={'C1':150,'C2':150,'C4':205}.get(c); s['output']=s['output'] if o is None else lin(f.icr(o,100)*2.5,[(8,1),(15,3),(25,5)]); return s
    def ek80(c,s): # EK range proves unusable above 80 MPa in face mining
        if c in('C1','C4'): s['output']=0
        return s
    print('no A-CUT-7',rank(W,cut7)); print('EK fails >80 MPa',rank(W,ek80))
    # crossover: EK 160 on the C4 body
    c4=yaml.safe_load(open(H/'concepts'/ID['C4']/'concept.yaml')); c1=yaml.safe_load(open(H/'concepts'/ID['C1']/'concept.yaml'))
    for k in (1.0,0.9,0.85):
        x=copy.deepcopy(c4); x['tool'].update({q:c1['tool'][q] for q in ('model','power_kW','max_cutting_force_kN','ucs_limit_MPa','drum_diameter_m','rpm')})
        for i in x['masses']: i['kg']*=k
        w,_=f.walking(x); m=f.mining(x); print('crossover EK 160 on C4 body, mass x',k,m['mass_t'],'t',m['LC1_working']['axis_horizontal']['tipping_fos'],m['LC1_working']['axis_horizontal']['sliding_fos'],'LC2',m['LC2_stall']['axis_horizontal']['tipping_fos'],m['LC2_stall']['axis_horizontal']['sliding_fos'],'leg lost',w['slope25']['min_margin_after_losing_a_stance_leg_m'],f.production(x)['UCS100'])
