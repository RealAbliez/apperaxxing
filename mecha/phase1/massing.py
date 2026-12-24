"""Massing views of the recommended concept from its concept.yaml. Joint and foot positions are exact; box sizes around masses are illustrative."""
import yaml,math,pathlib,sys; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle,Circle
H=pathlib.Path(__file__).resolve().parent; c=yaml.safe_load(open(H/'concepts'/'C4b_octopod_ek160'/'concept.yaml'))
g=c['leg_geometry']; m={i['name']:i for i in c['masses']}; P=lambda k:[i for n,i in m.items() if k in n][0]
def leg(f):
    s=1 if f[1]>0 else -1; y0=f[1]-s*(g['nominal_reach_m']+g['coxa_m']); h=(f[0],y0+s*g['coxa_m'],g['femur_joint_height_m']); d=g['nominal_reach_m']; z=h[2]
    L=math.hypot(d,z); a=math.atan2(-z,d)+math.acos((g['femur_m']**2+L*L-g['tibia_m']**2)/(2*g['femur_m']*L))
    return [(f[0],y0,z),h,(f[0],h[1]+s*g['femur_m']*math.cos(a),z+g['femur_m']*math.sin(a)),(f[0],f[1],0)]
BOX={'hip frame':(9.6,2.6,.6,'#6b7280'),'torso frame':(3.0,2.4,1.1,'#d97706'),'cab with':(1.7,1.3,1.8,'#2563eb'),'engine with':(2.2,1.3,1.3,'#9a6b2f'),'cooling pack':(.6,2.0,1.5,'#9a6b2f'),'slew ring':(1.8,1.8,.35,'#374151')}
fig,ax=plt.subplots(1,3,figsize=(17,6.4),gridspec_kw={'width_ratios':[1.45,.95,1.45]})
def view(a,i,j,mir=1):
    for k,(lx,ly,lz,col) in BOX.items():
        p=P(k)['pos']; d=(lx,ly,lz); a.add_patch(Rectangle((p[i]-d[i]/2,p[j]-d[j]/2),d[i],d[j],fc=col,ec='k',lw=.6,alpha=.75,zorder=3))
    for l in c['legs']:
        q=leg(l['foot']); a.plot([v[i] for v in q],[v[j] for v in q],'-o',c='#111827',lw=4,ms=5,zorder=4)
        r=math.sqrt(c['foot_area_m2']/math.pi)
        if j==2: a.plot([q[3][i]-r,q[3][i]+r],[0,0],c='#111827',lw=6)
        else: a.add_patch(Circle((q[3][0],q[3][1]),r,fc='none',ec='#111827'))
    sh=(1.6,0,3.3); el=(3.6,0,5.0); t=c['tool']; tp=(c['tool']['cut_points']['high'][0],0,4.2); ar=[sh,el,(4.75,0,3.9),tp]
    a.plot([v[i] for v in ar],[v[j] for v in ar],c='#b45309',lw=7,zorder=5)
    r=t['drum_diameter_m']/2
    if i==0: a.add_patch(Circle(tp[:2] if j==1 else (tp[0],tp[2]),r,fc='#dc2626',ec='k',zorder=6))
    else: a.add_patch(Rectangle((-.4,tp[2]-r),.8,2*r,fc='#dc2626',ec='k',zorder=6))
    br=[(1.8,-1.15,2.7),(3.2,-1.15,3.0),(4.2,-1.15,1.2)]; a.plot([v[i] for v in br],[v[j] for v in br],c='#047857',lw=6,zorder=5)
    if j==2:
        x=-7.4 if i==0 else 5.0; a.plot([x,x],[0,1.5],c='k',lw=5); a.add_patch(Circle((x,1.63),.12,fc='k')); a.text(x,1.9,'1.75 m',ha='center',fontsize=9); a.axhline(0,c='#78716c',lw=1.5)
    a.set_aspect('equal'); a.grid(alpha=.25); a.autoscale_view()
view(ax[0],0,2); ax[0].set(title='Side (front to the right)',xlabel='x, m',ylabel='z, m',xlim=(-8.2,7),ylim=(-.4,6.5))
view(ax[1],1,2); ax[1].set(title='Front',xlabel='y, m',xlim=(-5,6),ylim=(-.4,6.5))
view(ax[2],0,1); ax[2].set(title='Plan',xlabel='x, m',ylabel='y, m',xlim=(-7,7),ylim=(-4.6,4.6))
for a in ax: a.title.set_fontsize(12)
fig.suptitle('C4b massing: legs and feet to scale from concept.yaml; bodies and arm pose are illustrative blocks, not CAD',fontsize=12)
fig.tight_layout(); fig.savefig(H/'massing_C4b.png',dpi=110)
