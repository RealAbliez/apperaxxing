"""Side and plan view of frame, torso, legs and equipment, drawn from the same solids as the clash test. Writes leg_layout.png. Run: python make_figure.py"""
import os; os.environ['CLASH_NOTEST']='1'
from calc_clash import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from scipy.spatial import ConvexHull; from matplotlib.collections import PolyCollection
COL=[('hip frame','#8a96a3',lambda n: n.startswith(('frame','bay plates','yaw bracket','catcher lip'))),('torso','#d08c3c',lambda n: n in Tp and not n.startswith(('cab (','slew','rake post and','catcher','rear'))),('catcher and slew ring','#b03030',lambda n: 'catcher' in n or n.startswith('slew ring')),
 ('ballast, 14 blocks','#4d4d4d',lambda n: n.startswith('ballast')),('power equipment (envelopes assumed)','#6fa8c9',lambda n: n in EQ),('cab, arm, rake post','#7fae7f',lambda n: n.startswith(('cab (','boom','lift cyl','rake post and'))),('walkways, ladders, step','#c9b458',lambda n: n.startswith(('walk','ladder','rear','valve'))),('legs','#c4c9ce',lambda n: n.startswith('leg:'))]
B=[(n,s) for D_ in (FI,Tp) for n,L in D_.items() for s in L]; A=armset(35); B+=list(zip(A.n,A.p))
legs=[(x,q) for x in (4.5,1.33,-1.83,-5.0) for q in (1,-1)]
fig,ax_=plt.subplots(2,1,figsize=(11,11.5),gridspec_kw={'height_ratios':[5.6,6.6]})
for k,(a,ij) in enumerate(zip(ax_,((0,2),(0,1)))):
    L=list(B)+[('leg: x',p) for x,q in legs for p in leg(1.58,0.,0,x,q).p if k==1 or q==1]; rows=[]
    for n,p in L:
        i=next((i for i,(_,c,f) in enumerate(COL) if f(n)),None)
        if i is None: continue
        v=p['V'][:,ij]
        try: h=v[ConvexHull(v).vertices]
        except Exception: continue
        rows.append((p['V'][:,1].mean() if k==0 else p['V'][:,2].max(),h,COL[i][1]))
    rows.sort(key=lambda r:r[0]); a.add_collection(PolyCollection([r[1] for r in rows],facecolors=[r[2] for r in rows],edgecolors='#333333',linewidths=.25,alpha=.85)); a.set_aspect('equal'); a.autoscale(); a.set_xlabel('x, m (forward)'); a.set_ylabel('z, m' if k==0 else 'y, m (left)'); a.grid(alpha=.25)
ax_[0].plot([RFX[0],RFX[1]],[2.13,2.13],'v',color='k',ms=8); ax_[1].plot([x for x in RFX for s in (1,-1)],[s*RFY for x in RFX for s in (1,-1)],'kv',ms=8)
ax_[0].legend([plt.Rectangle((0,0),1,1,fc=c) for _,c,_ in COL]+[plt.Line2D([],[],marker='v',color='k',ls='')],[n for n,_,_ in COL]+['feet of the outer roll frame (package D)'],fontsize=8,ncol=3,loc='upper left',bbox_to_anchor=(0,1.17)); ax_[0].set_title('From the left; legs at reach 1.58 m, arm raised 35 deg',fontsize=9,loc='right'); plt.tight_layout(); plt.savefig(H/'leg_layout.png',dpi=120)
