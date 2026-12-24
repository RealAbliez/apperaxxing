"""Package C (review D, M3): how fast can the drum move when one, two or three arm feed spools stick open, with package B's six line caps and with one more cap shared by the whole arm feed supply; and what the caps cost in output.
The force for every void width and rock strength is in limiter.py, part B. Writes jams_data.json. Run: python jams.py (3 min), then limiter.py"""
import json,numpy as np
import arm as A, feed_caps as F
km,_=F.kmax(); qb,qr,tr=F.caps(F.VSEL,km); F.VTOP=.013; O=dict(caps_bore=qb.round(1).tolist(),caps_rod=qr.round(1).tolist(),jam_mm_s={'line caps':F.jam(qb+F.TB,qr+tr)}); print('caps, l/min: bore',O['caps_bore'],'rod',O['caps_rod'],'| one, two, three jammed, line caps only:',O['jam_mm_s']['line caps'],'mm/s')
tb=F.table(); LO=((qb-F.TB)/6e4/F.Ab,(qr-tr)/6e4/F.Ar); O['shared']={}
QC=getattr(A,'QCAP',12)      # l/min, shared cap in force; 10 with arm_h.py
for Q in (None,18,16,14,12,10):
    F.QS=Q and Q*.95/6e4; j=F.jam(qb+F.TB,qr+tr,Q and Q*1.05); t=[round(float(F.out(tb,*LO,R)[0]),1) for R in (24,28,32,34.3)]; O['shared'][str(Q)]=dict(jam=j,t_h=t); print(f'shared cap {Q} l/min +/-5 %: jammed 1/2/3 spools {j} mm/s; output {t} t/h where the rock alone would allow 24/28/32/34.3, feed at most 13 mm/s',flush=True)
O['jam_mm_s']['shared cap']=O['shared'][f'{QC:g}']['jam']; json.dump(O,open(A.HERE/'jams_data.json','w'),indent=1)
