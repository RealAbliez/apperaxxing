"""Cutting stability at the LIGHTEST machine: no growth allowance, water tank empty, fuel at 30 %. argv: chain force kN set by the cutter relief, extra ballast kg beyond params.
Needed because weight resists sliding: growth allowance must never be counted as ballast (independent review A, finding C1)."""
import sys,json; sys.path.insert(0,'../common'); from machine import f,M
F=float(sys.argv[1]); B=float(sys.argv[2]) if len(sys.argv)>2 else 0.; c=M(); c.pop('max_mass_kg',None); f.C['mass_growth_allowance']=0.
for i in c['masses']:
    if 'water tank' in i['name']: i['kg']-=700
    if i['name'].startswith('fuel'): i['kg']-=round(.7*550*.84)
c['masses'].append(dict(name='ballast',kg=B,pos=[-0.25,0.,1.35]))
c['tool']['max_cutting_force_kN']=F; m=f.mining(c)
r=dict(chain_force_kN=F,ballast_kg=B,mass_t=m['mass_t'],**{f'{l}_{k}':(m[l][k]['tipping_fos'],m[l][k]['sliding_fos']) for l in ('LC1_working','LC1w_worn_picks','LC2_stall') for k in ('axis_horizontal','any')}); print(json.dumps(r))
