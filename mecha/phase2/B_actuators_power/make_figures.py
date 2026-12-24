"""Figures: circuit.svg/png (one leg and the supply) and gait_flows.png (computed by calc_gait.py). Run: python make_figures.py"""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle,Circle,Polygon; import numpy as np
plt.rcParams.update({'svg.fonttype':'none','font.size':7.5,'font.family':'DejaVu Sans'})
BL,OR,AQ,GY,INK='#257de0','#f47230','#00b894','#8a8a8a','#191919'
def circuit():
    fg,ax=plt.subplots(figsize=(17,11.2)); ax.set_xlim(-.35,17); ax.set_ylim(0,11.6); ax.axis('off')
    L=lambda p,c=INK,w=1.3,ls='-':ax.plot([a for a,_ in p],[b for _,b in p],c=c,lw=w,ls=ls,solid_joinstyle='miter',zorder=1)
    T=lambda x,y,s,**k:ax.text(x,y,s,color=k.pop('color',INK),ha=k.pop('ha','center'),va=k.pop('va','center'),zorder=5,**k)
    B=lambda x,y,w,h,s='',**k:(ax.add_patch(Rectangle((x,y),w,h,fc=k.pop('fc','white'),ec=INK,lw=1.1,zorder=3)),T(x+w/2,y+h/2,s,**k))
    dot=lambda x,y,c=INK:ax.add_patch(Circle((x,y),.05,fc=c,ec=c,zorder=4))
    def pocv(x,y,tag,c=INK,s=.13):   # seat valve: triangle on seat, free flow downward to the cylinder
        ax.add_patch(Rectangle((x-.24,y-.24),.48,.48,fc='white',ec=INK,lw=1,zorder=3)); ax.add_patch(Circle((x,y+.03),.09,fc='white',ec=INK,lw=1,zorder=4)); ax.plot([x-.12,x,x+.12],[y+.13,y-.09+.05,y+.13],c=INK,lw=1,zorder=3); T(x+.29,y+.02,tag,ha='left',fontsize=6.8)
    ht,sw,tk,pr=10.2,9.75,9.3,.75
    for y,c,n in ((ht,OR,'STANCE RAIL  up to 320 bar'),(sw,BL,'SWING RAIL  150-170 bar'),(tk,GY,'TANK LINE')): L([(3.9,y),(16.8,y)],c,2.4); T(16.75,y+.13,n,ha='right',color=INK,fontsize=7.5)
    L([(3.9,pr),(16.8,pr)],AQ,2.4); T(16.75,pr-.17,'PREFILL RAIL  10-16 bar',ha='right')
    # supply
    B(.15,9.3,.95,.8,'M1 diesel\nTAD1183VE\n315 kW',fontsize=6.5); B(1.3,9.0,.4,1.4,'G1',fontsize=7); L([(1.1,9.7),(1.3,9.7)],INK,2)
    for y,n in ((10.1,'P1 stance\nA11VLO260'),(8.75,'P2 swing or\ncutter A11VLO260')):
        ax.add_patch(Circle((2.15,y),.25,fc='white',ec=INK,lw=1.1,zorder=3)); ax.add_patch(Polygon([(2.15,y+.25),(2.05,y+.1),(2.25,y+.1)],fc=INK,zorder=4)); ax.annotate('',(2.42,y+.27),(1.88,y-.27),arrowprops=dict(arrowstyle='->',lw=.8),zorder=5); L([(1.7,9.3 if y<9 else 10.1),(1.8,9.3 if y<9 else 10.1),(1.8,y),(1.9,y)],INK,2); T(2.15,y-.42,n,fontsize=6.3)
    L([(2.15,10.35),(2.15,10.75),(3.55,10.75),(3.55,ht),(3.9,ht)],OR,2); L([(2.15,9.0),(2.15,9.25),(2.75,9.25)],BL,2); B(2.75,8.95,.6,.55,'MV',fontsize=7); L([(3.35,9.35),(3.55,9.35),(3.55,sw),(3.9,sw)],BL,2); L([(3.05,8.95),(3.05,8.1)],BL,2)
    B(2.55,7.35,1.0,.75,'CUTTER\nEK 160\nRV3 345 bar\nRV4 350 bar',fontsize=6)
    for x,y,n in ((4.35,10.75,'RV1 350'),(5.35,10.75,'AC1 20 l'),(6.35,10.75,'RV2 210'),(7.35,10.75,'AC2 32 l')):
        ax.add_patch(Rectangle((x-.35,y-.16),.7,.32,fc='white',ec=INK,lw=1,zorder=3)); T(x,y,n,fontsize=6.3); L([(x,y-.16),(x,ht if x<6 else sw)],OR if x<6 else BL,1.1); dot(x,ht if x<6 else sw,OR if x<6 else BL)
    # pilot block
    B(.15,4.4,2.6,2.25,''); T(1.45,6.45,'PILOT BLOCK, one per leg',fontsize=7,weight='bold'); 
    for y,a,b in ((5.75,'SE1','SE2'),(4.85,'WE1','WE2')): B(.35,y-.2,.7,.4,a,fontsize=7); B(1.35,y-.2,.7,.4,b,fontsize=7); L([(1.05,y),(1.35,y)],INK,1); L([(.0,y),(.35,y)],INK,1); L([(2.05,y),(2.75,y)],INK,1)
    T(1.45,6.13,'SE1 gait computer, SE2 safety controller',fontsize=6); T(1.45,5.32,'WE1 gait computer, WE2 safety controller',fontsize=6); T(1.45,4.52,'springs vent both pilot lines on power loss',fontsize=6); T(-.02,5.62,'120\nbar',ha='right',fontsize=6); T(-.02,4.72,'14\nbar',ha='right',fontsize=6)
    # leg inlet
    P=8.55; L([(4.6,P),(16.3,P)],INK,2); B(4.35,8.75,.5,.4,'V1',fontsize=7); L([(4.6,ht),(4.6,9.15)],OR,1.5); L([(4.6,8.75),(4.6,P)]); dot(4.6,ht,OR); T(4.92,8.97,'normally closed seat',fontsize=6,ha='left')
    B(6.6,8.75,.5,.4,'V2',fontsize=7); L([(6.85,sw),(6.85,9.15)],BL,1.5); L([(6.85,8.75),(6.85,P)]); dot(6.85,sw,BL); T(7.17,8.97,'check',fontsize=6,ha='left')
    # sections and cylinders
    S=[('S1 hip',5.05,1.5),('S2 + S5 knee',9.45,1.7),('S3 yaw 1',12.0,1.5),('S4 yaw 2',14.45,1.5)]; SE,WE=6.75,1.75
    for n,x,w in S:
        B(x,7.35,w,.75,f'{n}\nCMA200, each port\nown spool',fontsize=6.3); L([(x+w/2-.2,P),(x+w/2-.2,8.1)]); dot(x+w/2-.2,P); L([(x+w/2+.2,8.1),(x+w/2+.2,tk)],GY); dot(x+w/2+.2,tk,GY)
    L([(2.75,5.75),(3.5,5.75),(3.5,SE),(16.2,SE)],INK,.9,'--'); T(3.6,SE-.12,'release pilot',fontsize=6,ha='left'); L([(2.75,4.85),(3.75,4.85),(3.75,WE),(16.0,WE)],INK,.9,'--'); T(5.0,WE+.12,'swing pilot, 14-16 bar only',fontsize=6,ha='left')
    def cylh(x,y,n,w=1.6):
        ax.add_patch(Rectangle((x,y),w,.6,fc='white',ec=INK,lw=1.3,zorder=3)); ax.add_patch(Rectangle((x+.55,y),.14,.6,fc=INK,zorder=4)); ax.add_patch(Rectangle((x+.69,y+.2),w-.69+.35,.2,fc='white',ec=INK,lw=1,zorder=4)); T(x+w/2+.1,y-.14,n,fontsize=6.8)
    HV=6.1; CY=3.6
    def port(xs,xc,tag,flowtag=None,orf=False):   # from section x to cylinder port x
        L([(xs,7.35),(xs,7.0),(xc,7.0),(xc,HV+.24)]) if xs!=xc else L([(xs,7.35),(xs,HV+.24)]); pocv(xc,HV,tag); L([(xc,SE),(xc-.24,SE),(xc-.24,HV+.1)],INK,.7,'--'); dot(xc-.24,SE)
        if orf: L([(xc,HV-.24),(xc,5.55)]); ax.plot([xc-.1,xc-.04],[5.62,5.5],c=INK,lw=1); ax.plot([xc+.1,xc+.04],[5.62,5.5],c=INK,lw=1); L([(xc,5.55),(xc,CY+.6)]); T(xc+.12,5.56,'OR',ha='left',fontsize=6)
        else: L([(xc,HV-.24),(xc,CY+.6)])
        y=4.75; L([(xc,y),(xc+.3,y)],INK,.9); ax.add_patch(Rectangle((xc+.3,y-.12),.42,.24,fc='white',ec=INK,lw=.9,zorder=3)); T(xc+.51,y,'RV5',fontsize=5.6); dot(xc,y)
    def pre(x,tag,from_y=CY):
        L([(x,from_y),(x,2.65)]); pocv(x,2.4,tag); L([(x,2.16),(x,pr)],AQ,1.5); dot(x,pr,AQ); L([(x-.24,2.3),(x-.24,WE)],INK,.7,'--'); dot(x-.24,WE)
    # hip two cylinders
    cylh(4.4,CY,'hip 1  180/125'); cylh(6.75,CY,'hip 2  180/125')
    port(5.3,4.65,'HV1',orf=True); port(6.25,5.8,'HV3'); L([(5.3,7.0),(5.3,7.12),(6.95,7.12),(6.95,HV+.24)]); pocv(6.95,HV,'HV2'); L([(6.71,SE),(6.71,HV+.1)],INK,.7,'--'); dot(6.71,SE); L([(6.95,HV-.24),(6.95,CY+.6)]); T(7.07,5.56,'OR',ha='left',fontsize=6); ax.plot([6.85,6.91],[5.62,5.5],c=INK,lw=1); ax.plot([7.05,6.99],[5.62,5.5],c=INK,lw=1); L([(6.95,4.75),(7.25,4.75)],INK,.9); ax.add_patch(Rectangle((7.25,4.63),.42,.24,fc='white',ec=INK,lw=.9,zorder=3)); T(7.46,4.75,'RV5',fontsize=5.6); dot(6.95,4.75)
    pre(4.65,'PF1'); pre(6.95,'PF2'); pre(8.15,'PF3')
    cylh(9.45,CY,'knee  220/160',1.7); port(9.75,9.7,'HV4',orf=True); port(10.85,10.85,'HV5'); pre(9.7,'PF4')
    cylh(11.95,CY,'yaw 1  160/110'); port(12.2,12.2,'HV6',orf=True); port(13.3,13.3,'HV7'); pre(12.2,'PF5')
    cylh(14.4,CY,'yaw 2  160/110'); port(14.65,14.65,'HV8',orf=True); port(15.75,15.75,'HV9'); pre(14.65,'PF6')
    B(3.95,.12,1.3,.34,'AC3 50 l, one per corner',fontsize=5.8); L([(4.2,.46),(4.2,pr)],AQ); dot(4.2,pr,AQ); B(5.7,.12,.9,.34,'RV6 16 bar',fontsize=6); L([(6.1,.46),(6.1,pr)],AQ); dot(6.1,pr,AQ); B(7.1,.12,1.6,.34,'PR1 make-up from swing rail',fontsize=5.8); L([(7.9,.46),(7.9,pr)],AQ); dot(7.9,pr,AQ)
    T(.1,3.9,'SWING: SE and WE on, V1 shut. All bores and hip\nrod 2 float on the prefill rail; the swing rail drives\nhip rod 1, knee rod and yaw rods only.\nSTANCE: WE off, prefill valves seated by the load.\nV1 open; S1-S5 meter through the holding valves.\nSE on only while the leg moves. PF3 opens with\nSE or WE (hip rod 2 never carries stance load).\nPOWER LOSS: SE, WE and V1 drop out; every port\nis shut by a seat valve at the cylinder.\nOnly seat valves HV, PF and RV5 touch cylinder oil.\nOR: outflow limit, 150 l/min at 320 bar for the hip\npair; free flow inwards.',ha='left',va='top',fontsize=6.4,linespacing=1.4)
    T(.1,11.4,'Leg circuit, one of eight legs, with common supply. Simplified symbols; tags match components.yaml',ha='left',fontsize=9,weight='bold')
    fg.savefig('circuit.svg',bbox_inches='tight'); fg.savefig('circuit.png',dpi=130,bbox_inches='tight'); plt.close(fg)
def flows():
    from calc_gait import balance,B
    fg,ax=plt.subplots(2,2,figsize=(10,5),sharey='row',gridspec_kw=dict(hspace=.28,wspace=.08))
    for j,(n,r) in enumerate((('Level, 0.25 m/s, two legs swinging',balance('level',.25)),('25 deg up-slope, 0.10 m/s, one leg swinging',balance('slope',.10)))):
        t=np.linspace(0,r['Tc'],len(r['Q'])); a=ax[0,j]; a.plot(t,r['Q'],c=BL,lw=1.8); ts=np.linspace(0,r['Tc'],len(r['HPn'])); a.plot(ts,r['HPn'],c=OR,lw=1.8); a.axhline(r['q_swing_mean']*1.05,c=BL,lw=1,ls=(0,(4,3))); a.set_title(n,loc='left',fontsize=9.5,color=INK); a.set_ylim(0,1250)
        a.text(r['Tc']*.99,r['q_swing_mean']*1.05+25,'swing pump',ha='right',fontsize=8); b=ax[1,j]; b.plot(t,np.where(r['need_t']>0,r['need_t'],np.nan),c=BL,lw=1.8); b.axhspan(139,170,color=BL,alpha=.13,lw=0); b.text(r['Tc']*.99,173,'rail band with accumulator',ha='right',va='bottom',fontsize=8); b.set_ylim(0,200); b.set_xlabel('time in one gait cycle, s',fontsize=8.5)
        for x in (a,b): x.grid(axis='y',color='#e4e4e4',lw=.7); x.set_axisbelow(True); [x.spines[s].set_visible(False) for s in ('top','right')]; x.set_xlim(0,r['Tc']); x.tick_params(labelsize=8)
    ax[0,0].set_ylabel('flow, l/min',fontsize=8.5); ax[1,0].set_ylabel('swing-rail pressure needed, bar',fontsize=8.5); from matplotlib.lines import Line2D
    ax[0,1].legend(handles=[Line2D([],[],c=BL,lw=2,label='swing cylinders demand'),Line2D([],[],c=OR,lw=2,label='stance cylinders demand')],frameon=False,fontsize=8,loc='upper right'); fg.savefig('gait_flows.png',dpi=140,bbox_inches='tight')
if __name__=='__main__': circuit(); flows()
