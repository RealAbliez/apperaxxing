"""Review D: how much of the boom and stick boxes other parts sweep through, in the arm plane (C's own 30 poses). Sets the openings used in the plate models."""
from own_clash import *
bx=[];st=[]
for k,q in POS.items():
    for tp in ('sym','top'):
        P=parts(q,tp)
        B=Prism(box(S,q[0],-.35,2.65,-.40,.40),[(-.30,.30)]); X=B.pts(); X=X[np.abs(X[:,1])<.01]
        i=np.minimum(P['stick box'].sd(X),P['stick tail'].sd(X))<0; L=X[i][:,[0,2]]-S; a=L@u(q[0]); b=L@n(q[0]); top=b>.37
        bx.append((k,tp,round(a.min(),2),round(b.min(),2),round(a[top].min(),2) if top.any() else None))
        E=geo(q)['E']; Y=np.vstack([P['stick box'].pts(),P['stick tail'].pts()]); Y=Y[np.abs(Y[:,1])<.01]; i=np.minimum(np.minimum(P['tilt cylinder'].sd(Y),P['tilt rod'].sd(Y)),1); j=Prism(P['hitch horn'].p,[(-.142,.142)]).sd(Y)<0; L=Y[:,[0,2]]-E; a=L@u(q[1]); b=L@n(q[1]); i=i<0
        st.append((k,tp,'cyl',round(a[i].min(),2),round(a[i].max(),2),round(b[i].min(),2),'horn',round(a[j].min(),2) if j.any() else None,round(a[j].max(),2) if j.any() else None))
print('boom box cut by stick: along-boom start, lowest level, start on the top flange'); [print(x) for x in sorted(bx,key=lambda t:t[2])[:6]]; print('  latest start',max(x[2] for x in bx),'poses with top flange cut',sum(x[4] is not None for x in bx),'of',len(bx))
print('stick box cut by tilt cylinder (from, to, lowest level) and horn'); [print(x) for x in st[:60:7]]; print(' cylinder range',min(x[3] for x in st),max(x[4] for x in st),'lowest',min(x[5] for x in st),'horn from',min(x[7] for x in st if x[7] is not None))
json.dump(dict(boom_top_flange_opening_from_m=min(x[4] for x in bx if x[4] is not None),boom_any_from_m=min(x[2] for x in bx),stick_tilt_cylinder=[min(x[3] for x in st),max(x[4] for x in st)],stick_horn_from=min(x[7] for x in st if x[7] is not None)),open(H/'own_slots.json','w'),indent=1)
