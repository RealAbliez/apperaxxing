"""Whole-machine stability of the Phase 2 baseline (same checks as Phase 1, on params.yaml `machine`)."""
import sys,json,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); from machine import f,M
r=f.run(M()); json.dump(r,open(H/'stability.json','w'),indent=1); m=r['mining']; w=r['walking']
print(m['mass_t'],'t; 25deg',w['slope25'],'pressure',w['worst_foot_pressure_kPa'],w['static_all_feet_pressure_kPa'],'slip',w['slip_fos_25deg'])
for l in ('LC1_working','LC2_stall'): print(l,{k:(m[l][k]['tipping_fos'],m[l][k]['sliding_fos']) for k in ('axis_horizontal','any')})
print(r['joints'],r['power'])
