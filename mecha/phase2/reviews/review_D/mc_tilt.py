"""Review D, method check of H repair 1: tilt of the boom's bosses under load (own solid model, mc_boom.py fe) against the pin tilt that H assumes with rigid bosses (solid.pinfit), at M1. mrad. Sign +: outer end of the bore moves further along the force than the inner end. Run: python mc_tilt.py life"""
from mc_boom import *
ix={k:i for i,k in enumerate(P.names)}; HB.update(S=.2815,E=.2815); SH['ST']=0.; d=NS['sph'](7,16); w={}
for k,q in st.POS.items():
    if k=='walking': continue
    B=NS['basis']('boom',q,P.names,1.); f=B[:len(P.names),:3]@(st.M1*d).T+B[:len(P.names),[3]]      # symmetric part only
    for j,s in enumerate(P.sk):
        F=100*np.stack([f[ix[s+' x']],f[ix[s+' z']]]); t=P.sl[j]@f*1e3; n=np.hypot(*F); al=(t*F).sum(0)/np.maximum(n,1); i=np.argmax(np.where(n>.6*n.max(),abs(al),0)); w.setdefault(s,[]).append((abs(al[i]),round(float(al[i]),2),round(float(n[i])),k))
for s,v in w.items(): x=max(v); print(s,'boss tilt along the force',x[1],'mrad at',x[2],'kN a side,',x[3])
