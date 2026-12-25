"""Free bodies of boom, stick and hitch at M2 with the forces at every node and the plates that carry them. Writes load_path.png. Run: python loadpath.py"""
from layout import *; import statics as ST, combine as C; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Circle
k='r4.4 z3.0'; q=POSES[k]; g=geo(q)
D_=[np.array([math.cos(rad(a)),0,math.sin(rad(a))]) for a in range(0,360,5)]; run=lambda e:ST.solve(q,[('tool',g['D'],M2*e)]+ST.dead_loads(q,g),g); e=max(D_,key=lambda e:abs(run(e)['stick'])); o=run(e)
fig=plt.figure(figsize=(18,15)); G_=fig.add_gridspec(2,2,height_ratios=(1.02,1)); ax=[fig.add_subplot(G_[0,:]),fig.add_subplot(G_[1,0]),fig.add_subplot(G_[1,1])]; sc=.42
def arrow(a,p,f,txt,off,c):
    f=np.array(f,float); L=np.hypot(*f); v=f/L*(120+sc*L); a.annotate('',xy=p,xytext=np.array(p)-v,arrowprops=dict(arrowstyle='-|>',lw=2.6,color=c,shrinkA=0,shrinkB=0),zorder=5); a.annotate(f'{L:.0f} kN\n{txt}',xy=np.array(p)-v,xytext=np.array(p)-v+np.array(off),fontsize=12.5,ha='center',va='center',bbox=dict(fc='white',ec='0.6',pad=2.5),zorder=6)
def poly(a,ps,c):
    for p in ps:
        if len(p): p=np.array(p); a.fill(p[:,0],p[:,1],fc=c,ec='k',lw=.9,alpha=.8)
rt=C.rot; b=boom_outline(); fo_,fk_=boom_plates(); poly(ax[0],[fo_,b['web'],fk_],'#f2c25a'); s=stick_outline(); poly(ax[1],[*s['node'],s['web']],'#7fb2dc'); poly(ax[2],[hitch_outline()],'#dd8a80')
for a,cs in ((ax[0],((0,0,180,200),(*ST_,160,150),(*LF_,150,137),(*E_,150,195))),(ax[1],((0,0,175,190),(*TL_,150,135),(*TB_,140,125),(*W_,160,140))),(ax[2],((0,0,140,145),(*TR_,140,115)))):
    for x,y,d,R in cs: a.add_patch(Circle((x,y),R,fc='none',ec='k',lw=.8)); a.add_patch(Circle((x,y),d/2,fc='white',ec='k'))
v=lambda w:np.asarray(w)[[0,2]]; a1,a2,a3=q
arrow(ax[0],(0,0),rt(v(o['S']['R']),a1),'shoulder pin: boss, one piece\nwith the %d mm foot plate'%B['foot_t'],(-330,-200),'b'); arrow(ax[0],ST_,rt(-o['stick']*o['stick_e'],a1),'stick cylinder: boss in the same foot plate,\n into top flange and foot diaphragm',(560,150),'r'); arrow(ax[0],LF_,rt(o['lift']*o['lift_e'],a1),'both lift cylinders: stub pin, cross tube\n(takes the side moment), collar, fork plate',(-150,-330),'g'); arrow(ax[0],E_,rt(-v(o['E']['R']),a1),'elbow pin: boss, one piece\nwith the %d mm fork plate'%B['fork_t'],(230,330),'b')
arrow(ax[1],(0,0),rt(v(o['E']['R']),a2),'elbow: tube through both\n43 mm node plates',(330,-130),'b'); arrow(ax[1],TL_,rt(o['stick']*o['stick_e'],a2),'stick cylinder: boss, one piece\nwith the node plate',(-120,330),'r'); arrow(ax[1],TB_,rt(-o['tilt']*o['tilt_e'],a2),'tilt cylinder base:\nboss in the same plate',(560,170),'m'); arrow(ax[1],W_,rt(-v(o['W']['R']),a2),'wrist: tube, 40 mm cheeks,\ntip plates to both flanges',(-60,300),'b')
arrow(ax[2],(0,0),rt(v(o['W']['R']),a3),'wrist load pin: boss, one piece\nwith the 52 mm side plate',(0,-80),'b'); arrow(ax[2],TR_,rt(o['tilt']*o['tilt_e'],a3),'tilt rod: boss in the same plate',(60,170),'m'); d=(g['D']-loc(g['W'],a3,(.3,EO))); Fd=M2*v(e); Mf=d[0]*Fd[1]-d[1]*Fd[0]; arrow(ax[2],(300,100),rt(Fd,a3),f'cutter flange 38 mm: tool force and\n{abs(Mf):.0f} kNm moment, plus cutter weight',(170,150),'k')
for a,t in zip(ax,('Boom','Stick','Hitch')): a.set_aspect('equal'); a.set_title(t+' (link frame, mm)',fontsize=14); a.grid(alpha=.25)
ax[0].set(xlim=(-1100,3700),ylim=(-1050,1050)); ax[1].set(xlim=(-1500,1900),ylim=(-800,1200)); ax[2].set(xlim=(-900,900),ylim=(-450,700)); fig.suptitle(f'Load path at M2, pose drum x 5.4 m, z 3.0 m, tool force {M2:.0f} kN at {math.degrees(math.atan2(e[2],e[0])):.0f} deg (largest stick-cylinder pull). Totals of both sides.',fontsize=14); fig.tight_layout(); fig.savefig(HERE/'load_path.png',dpi=80)
