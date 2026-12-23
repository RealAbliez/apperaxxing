"""Scores the concepts to SCORING.md after the reviews (P1-0.4). Formula scores use the published anchors; judged scores carry a reason. Lead-owned."""
import json, pathlib
H=pathlib.Path(__file__).resolve().parent
W={'stability':25,'output':20,'tech_risk':20,'mass':10,'cost':10,'operator_site':10,'energy_maint':5}
ID={'C1':'C1_hexapod_hydraulic','C4':'C4_octopod_highforce','C4b':'C4b_octopod_ek160'}
OUT={'C2':'INELIGIBLE: GBP 55.0 M on the common cost basis (R21)','C3':'INELIGIBLE: arrest pads press at 2 140 kPa against 500 kPa (R06, R09); a fall is not stopped if the ground carries only 1 000 kPa'}
def lin(x,pts):
    pts=sorted(pts); a,b=(pts[0],pts[1]) if x<=pts[1][0] else (pts[1],pts[2]); return round(max(0,min(5,a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]))),1)
# common programme cost, GBP M, identical scope: 150 person-years engineering+safety case 18.0, assessor and insurance 1.2, rigs 3.2,
# cutting trial on hired carrier 1.0, assembly 2.4, quarry trials 3.0, transport and rework 1.5   (A-COST-1, no quotes)
COMMON=30.3; CONT=0.30
SPEC={'C1':0+4.3+1.0,'C4':0.72+4.3+1.6,'C4b':0.72+4.3+1.6}   # joint-count engineering delta + hardware + spares, from the reports
JUDGED={
 'stability':{'C1':(3.5,'meets minima with good cutting margins; stays up after losing a leg only while active sway and 23.5 deg levelling work, margin 0.06-0.08 m'),
   'C4':(3.0,'meets all minima; stall sliding 1.03 needs spades; stands after losing a leg without active help, 0.24 m'),
   'C4b':(4.5,'at least 1.45x every cutting minimum; stands after losing a leg without active help, 0.20 m')},
 'tech_risk':{'C1':(2.5,'all parts exist, but a safety-critical balance controller, 1 819 l/min and accumulator power are needed'),
   'C4':(2.0,'24 joints, unproven swing circuit, and a force cap that may defeat the cutter'),
   'C4b':(2.5,'24 joints and unproven swing circuit; cutter used at full rating')},
 'operator_site':{'C1':(3.0,'normal cutter noise and dust; cab near level on slopes'),'C4':(2.5,'as C1 but cab leans 20 deg on a 25 deg slope'),'C4b':(2.5,'as C4')}}
MAINT={'C1':-0.75,'C4':-1.0,'C4b':-1.0}
def rows(which):
    out={}
    for c,d in ID.items():
        r=json.load(open(H/'concepts'/d/'results.json')); m=r['mining']; p=r['production']['UCS100']; lo,hi=p['low_net_t_h'],p['net_t_h']
        o={'low':lo,'mid':(lo+hi)/2,'high':hi}[which]; fuel=r['power']['shift_fuel_L']; cost=round((COMMON+SPEC[c])*(1+CONT),1)
        s={'stability':JUDGED['stability'][c][0],'output':lin(o,[(8,1),(15,3),(25,5)]),'tech_risk':JUDGED['tech_risk'][c][0],'mass':lin(m['mass_t'],[(40,5),(50,3),(70,1)]),
           'cost':lin(cost,[(30,5),(40,3),(50,1)]),'operator_site':JUDGED['operator_site'][c][0],'energy_maint':round(max(0,lin(fuel,[(250,5),(350,3),(500,1)])+MAINT[c]),1)}
        out[c]=dict(mass=m['mass_t'],out=(lo,hi),fuel=fuel,cost=cost,s=s,LC1=[m['LC1_working']['axis_horizontal'][k] for k in ('tipping_fos','sliding_fos')],LC2=[m['LC2_stall']['axis_horizontal'][k] for k in ('tipping_fos','sliding_fos')],
            lost=r['walking']['slope25']['min_margin_after_losing_a_stance_leg_m'],engine=r['power']['engine_shaft_kW_needed'])
    return out
tot=lambda s,w: round(sum(s[k]*w[k] for k in w)/sum(w.values())*20,1)
rank=lambda R,w=W:sorted(((tot(r['s'],w),c) for c,r in R.items()),reverse=True)
if __name__=='__main__':
    for c,t in OUT.items(): print(c,t)
    R=rows('mid')
    for c,r in R.items(): print(c,r)
    for k in ('low','mid','high'): print('BASE, output at 100 MPa taken as',k,rank(rows(k)))
    for k in W: print('weight doubled:',k,rank(R,{**W,k:2*W[k]}))
    R2=rows('mid')
    for c in R2: R2[c]['s']['stability']=3.5
    print('all stability scores equal',rank(R2))
    print('C4b lead over C1 is worth',round((tot(R['C4b']['s'],W)-tot(R['C1']['s'],W))/(25/100*20),2),'stability points of 5')
