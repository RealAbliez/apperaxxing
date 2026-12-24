"""Leg and frame general arrangement, drawn from design.py. Writes leg_layout.png."""
from legforce import *; from design import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle
fig,ax=plt.subplots(1,2,figsize=(13,5.6),gridspec_kw={'width_ratios':[1.15,1]}); a=ax[0]
ft=lambda s:np.interp(s,*FTOP); fb=lambda s:np.interp(s,*FBOT); O=np.array([1.90,1.70])
def P2(v): return O+np.array([v[...,0],v[...,2]]).T
def poly(x,q,c,al=.9,z=3): q.add_patch(Polygon(x,closed=True,fc=c,ec='#333333',lw=.8,alpha=al,zorder=z))
def draw(r,d,al,lab):
    p=pose(r,d,1,0,0); u,n,v=[p[k][0] for k in 'unv']; w=np.array([-v[2],0,v[0]]); s=np.linspace(0,2,60)
    F=np.array([x*u+max(.17,ft(x))*n for x in s]+[x*u+min(-.16,fb(x))*n for x in s[::-1]]); poly(P2(F),a,'#9db7cf',al)
    x=np.linspace(0,1.5,30); T=np.array([p['knee'][0]+i*v+np.interp(i,*TH)/2*w for i in x]+[p['knee'][0]+i*v-np.interp(i,*TH)/2*w for i in x[::-1]]); poly(P2(T),a,'#c9d6b0',al)
    f_=p['foot'][0]+np.array([0,0,.15]); A,B=P2(BASE_H),P2(p['lugh'][0]); C1,D=P2(p['basek'][0]),P2(p['lugk'][0])
    for (m,q,wd) in ((A,B,228),(C1,D,264)): e=(q-m)/np.linalg.norm(q-m); L_=np.linalg.norm(q-m); t=np.array([-e[1],e[0]])*wd/2000; poly(np.array([m+.17*e+t,m+L_*.68*e+t,m+L_*.68*e-t,m+.17*e-t]),a,'#e3b778',al*.85,4); a.plot(*zip(m,q),color='#7a5a20',lw=4*al,zorder=3,alpha=al)
    g=P2(f_); a.add_patch(Circle(g,.09,fc='#888888',ec='k',alpha=al,zorder=6)); poly(np.array([g+[-.437,-.15],g+[.437,-.15],g+[.437,-.10],g+[.15,.05],g+[-.15,.05],g+[-.437,-.10]]),a,'#777777',al,5)
    if lab:
        for q,t,o in ((P2(np.zeros(3)),'hip pin 160',(-.75,-.75)),(P2(p['knee'][0]),'knee pin 130',(.12,.22)),(B,'hip lug pin 160',(-.2,.5)),(C1,'knee cyl. base 140',(-.55,-.62)),(D,'knee lug 150',(-.95,-.2)),(A,'hip cyl. base 110',(-.2,.28)),(g,'ankle ball 180',(-1.2,.1))): a.add_patch(Circle(q,.045,fc='w',ec='k',zorder=8)); a.annotate(t,q,q+np.array(o),fontsize=8,arrowprops=dict(arrowstyle='-',lw=.6),zorder=9)
poly(np.array([[0,FZB],[1.05,FZB],[1.05,FZT],[0,FZT]]),a,'#dddddd'); zb_=FZB-BL['gap']; poly(np.array([[.015,zb_-BL['t']],[.015+BL['ly'],zb_-BL['t']],[.015+BL['ly'],zb_],[.015,zb_]]),a,'#6b6b6b'); a.text(.05,zb_-BL['t']-.13,'ballast',fontsize=8); 
for z in (2.06,1.34): poly(np.array([[1.05,z-.08],[1.66,z-.08],[1.66,z+.08],[1.05,z+.08]]),a,'#bbbbbb')
poly(np.array([[1.29,1.42],[1.75,1.39],[2.07,1.45],[2.07,1.95],[1.95,2.01],[2.26,2.22],[2.22,2.35],[2.04,2.35],[1.70,2.01],[1.29,1.98]]),a,'#d9a6a0',.8,2); a.plot([1.45]*2,[1.15,2.35],'k-.',lw=.8); a.text(1.47,1.12,'yaw axis',fontsize=8)
draw(1.5,0.,.95,True); a.axhline(0,color='#8b7355',lw=2); a.set_xlim(-.05,4.6); a.set_ylim(-.25,3.1); a.set_aspect('equal'); a.set_title('Leg at nominal stance, view along x',fontsize=10); a.set_xlabel('y, m'); a.set_ylabel('z, m')
b=ax[1]; pl=lambda Q,yaw,x: np.stack([x+Q[:,0]*math.sin(yaw)+Q[:,1]*math.cos(yaw),1.45+Q[:,0]*math.cos(yaw)-Q[:,1]*math.sin(yaw)],1); R4=lambda x0,x1,h:np.array([[x0,-h],[x1,-h],[x1,h],[x0,h]])
poly(np.array([[-3.2,0],[3.2,0],[3.2,1.05],[-3.2,1.05]]),b,'#dddddd'); b.add_patch(Circle((1.,0),1.0225,fc='none',ec='#b03030',lw=2,zorder=6)); b.text(.55,.35,'slew ring',fontsize=8,color='#b03030',zorder=7)
for x,y in ((1.33,27),(-1.83,6)):
    poly(np.array([[x-.45,1.05],[x+.45,1.05],[x+.21,1.45],[x+.15,1.6],[x,1.66],[x-.15,1.6],[x-.21,1.45]]),b,'#bbbbbb'); yw=math.radians(y); p=pose(1.5,0,1,0,0); kn=.45+p['knee'][0][0]
    poly(pl(R4(-.16,.3,.27),yw,x),b,'#d9a6a0',.8,4)
    for sg in (1,-1): Q=np.array([[.30,sg*.33-.0775],[.80,sg*.33-.0775],[.80,sg*.33+.0775],[.30,sg*.33+.0775]]); poly(pl(Q,yw,x),b,'#d9a6a0',.9,5); Q=np.array([[.72,sg*.33-.114],[1.5,sg*.33-.114],[1.5,sg*.33+.114],[.72,sg*.33+.114]]); poly(pl(Q,yw,x),b,'#e3b778',.9,6)
    poly(pl(R4(.45,kn,.20),yw,x),b,'#9db7cf',.9,5); c0=pl(np.array([[1.95,0]]),yw,x)[0]; b.add_patch(Circle(c0,.437,fc='none',ec='#555555',ls='--',zorder=7)); poly(pl(R4(kn-.2,kn+.17,.25),yw,x),b,'#c9d6b0',.9,6)
poly(np.array([[WK[0],WK[2]],[WK[1],WK[2]],[WK[1],WK[3]],[WK[0],WK[3]]]),b,'#e8e0a0',.8,2); poly(np.array([[LAD[0],WK[3]],[LAD[1],WK[3]],[LAD[1],2.15],[LAD[0],2.15]]),b,'#f0c040',.9,3); b.text(-.78,1.35,'walkway',fontsize=7,zorder=9); b.text(-.46,1.88,'ladder',fontsize=7,zorder=9); [b.add_patch(Polygon(np.array([[x0_,sy*.015],[x0_+BL['lx'],sy*.015],[x0_+BL['lx'],sy*(.015+BL['ly'])],[x0_,sy*(.015+BL['ly'])]]),closed=True,fc='none',ec='#555555',ls=':',lw=1,zorder=4)) for sy in (1,) for x0_ in [BL['x0']+BL['pitch']*i for i in range(BL['n'][0])] if x0_>-3.2]; b.text(-3.1,.86,'ballast under frame (dotted)',fontsize=7,zorder=9); b.axhline(1.75,color='k',ls=':',lw=.8); b.text(-3.15,1.80,'3.5 m limit',fontsize=8); b.set_xlim(-3.2,3.2); b.set_ylim(-.1,4.2); b.set_aspect('equal'); b.set_title('Plan: L2 at 27 deg, L3 at 6 deg (extremes of the gait)',fontsize=10); b.set_xlabel('x, m'); b.set_ylabel('y, m')
plt.tight_layout(); plt.savefig(H/'leg_layout.png',dpi=130)
