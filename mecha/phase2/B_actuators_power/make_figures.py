"""Figures: circuit.svg/png (one leg and the supply) and gait_flows.png (computed by calc_gait.py). Run: python make_figures.py"""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle,Circle,Polygon; import numpy as np,pathlib; HERE=pathlib.Path(__file__).resolve().parent
plt.rcParams.update({'svg.fonttype':'none','font.size':7.5,'font.family':'DejaVu Sans'})
BL,OR,AQ,GY,INK='#257de0','#f47230','#00b894','#8a8a8a','#191919'
def circuit():
    fg,ax=plt.subplots(figsize=(17,12.36)); ax.set_xlim(-.35,17); ax.set_ylim(0,12.8); ax.axis('off')
    L=lambda p,c=INK,w=1.3,ls='-':ax.plot([a for a,_ in p],[b for _,b in p],c=c,lw=w,ls=ls,solid_joinstyle='miter',zorder=1)
    T=lambda x,y,s,**k:ax.text(x,y,s,color=k.pop('color',INK),ha=k.pop('ha','center'),va=k.pop('va','center'),zorder=5,**k)
    B=lambda x,y,w,h,s='',**k:(ax.add_patch(Rectangle((x,y),w,h,fc=k.pop('fc','white'),ec=INK,lw=1.1,zorder=3)),T(x+w/2,y+h/2,s,**k))
    dot=lambda x,y,c=INK:ax.add_patch(Circle((x,y),.05,fc=c,ec=c,zorder=4))
    def pocv(x,y,tag,c=INK,s=.13):   # seat valve: triangle on seat, free flow downward to the cylinder
        ax.add_patch(Rectangle((x-.24,y-.24),.48,.48,fc='white',ec=INK,lw=1,zorder=3)); ax.add_patch(Circle((x,y+.03),.09,fc='white',ec=INK,lw=1,zorder=4)); ax.plot([x-.12,x,x+.12],[y+.13,y-.09+.05,y+.13],c=INK,lw=1,zorder=3); T(x+.29,y+.02,tag,ha='left',fontsize=6.8)
    ht,sw,tk,pr=10.2,9.75,9.3,.75
    for y,c,n in ((ht,OR,'STANCE RAIL  300 bar walking, 320 bar cutting'),(sw,BL,'SWING RAIL  190-210 bar'),(tk,GY,'TANK LINE')): L([(3.9,y),(16.8,y)],c,2.4); T(16.75,y+.13,n,ha='right',color=INK,fontsize=7.5)
    L([(3.9,pr),(16.8,pr)],AQ,2.4); T(16.75,pr-.17,'PREFILL RING  12-15 bar, always charged by P3',ha='right')
    # supply
    B(.15,9.3,.95,.8,'M1 diesel\nCummins X12\n1 750 rpm',fontsize=6.5); B(1.3,9.0,.4,1.4,'P1, P2, P3 in line',fontsize=6,rotation=90); L([(1.1,9.7),(1.3,9.7)],INK,2)
    for y,n in ((10.1,'P1 stance\nA15VLO280'),(8.75,'P2 swing or\ncutter A15VLO280')):
        ax.add_patch(Circle((2.15,y),.25,fc='white',ec=INK,lw=1.1,zorder=3)); ax.add_patch(Polygon([(2.15,y+.25),(2.05,y+.1),(2.25,y+.1)],fc=INK,zorder=4)); ax.annotate('',(2.42,y+.27),(1.88,y-.27),arrowprops=dict(arrowstyle='->',lw=.8),zorder=5); L([(1.7,9.3 if y<9 else 10.1),(1.8,9.3 if y<9 else 10.1),(1.8,y),(1.9,y)],INK,2); T(2.15,y-.42,n,fontsize=6.3)
    L([(2.15,10.35),(2.15,10.75),(3.55,10.75),(3.55,ht),(3.9,ht)],OR,2); L([(2.15,9.0),(2.15,9.25),(2.75,9.25)],BL,2); B(2.75,8.95,.6,.55,'MV',fontsize=7); L([(3.35,9.35),(3.55,9.35),(3.55,sw),(3.9,sw)],BL,2); L([(3.05,8.95),(3.05,8.1)],BL,2)
    B(2.55,7.35,1.0,.75,'CUTTER\nEK 160\n45-65 rpm\nRV3, RV4 324',fontsize=6)
    for x,y,n in ((4.35,10.75,'RV1 350'),(5.35,10.75,'AC1 20 l'),(6.35,10.75,'RV2 240'),(7.35,10.75,'AC2 2x32 l')):
        ax.add_patch(Rectangle((x-.35,y-.16),.7,.32,fc='white',ec=INK,lw=1,zorder=3)); T(x,y,n,fontsize=6.3); L([(x,y-.16),(x,ht if x<6 else sw)],OR if x<6 else BL,1.1); dot(x,ht if x<6 else sw,OR if x<6 else BL)
    # arm supply
    L([(9.0,ht),(9.0,10.8),(9.3,10.8)],OR,1.5); dot(9.0,ht,OR); B(9.3,10.6,1.0,.4,'AV1 supply',fontsize=6.3); L([(10.3,10.8),(10.7,10.8)],OR,1.5); B(10.7,10.55,1.9,.9,'S7 arm valve\nCMA200, 8 sections\nslew lines: 2 dampers SD',fontsize=6.5); B(9.3,11.05,1.0,.36,'AV2 return',fontsize=6.3); L([(10.3,11.23),(10.7,11.23)],GY,1.5); L([(9.3,11.23),(8.75,11.23)],GY,1.5); T(8.7,11.23,'tank',ha='right',fontsize=6.3); L([(12.6,11.0),(14.0,11.0)]); B(14.0,10.7,1.05,.6,'RV9, six arm\nports, to tank',fontsize=6); L([(15.05,11.0),(15.25,11.0)]); B(15.25,10.7,1.5,.6,'holding valves,\narm cylinders (C)',fontsize=6)
    T(9.8,12.8,'two shared caps with the 3 micron filter between, two shut-off pairs in series',fontsize=5.8); L([(9.0,10.8),(9.0,12.05),(9.3,12.05)],OR,1.5); dot(9.0,10.8,OR); B(9.3,11.87,1.0,.36,'FCS FF FCS2\nSV1 SV3',fontsize=5.6); B(9.3,12.32,1.0,.36,'SV2+SV4 return',fontsize=6.3); L([(9.3,12.5),(8.75,12.5)],GY,1.5); T(8.7,12.5,'tank',ha='right',fontsize=6.3); L([(10.3,12.05),(10.7,12.05)],OR,1.5); L([(10.3,12.5),(10.7,12.5)],GY,1.5); B(10.7,11.82,1.9,.9,'FV cutting feed valves\n3 monitored spools, 201.7 bar',fontsize=6.3); L([(12.6,12.27),(12.85,12.27)]); B(12.85,11.97,.85,.6,'FC, six\nline caps',fontsize=6); L([(13.7,12.27),(13.85,12.27),(13.85,11.0)]); dot(13.85,11.0); T(14.0,12.3,'cutter running: only this path, AV1 and AV2 held shut',ha='left',fontsize=6.2)
    # pilot block
    B(.15,4.3,2.75,2.55,''); T(1.52,6.7,'PILOT BLOCK, one per leg, 135 bar',fontsize=7,weight='bold')
    for y,n,t in ((6.2,'SE1','coil: gait computer, supply cut by safety'),(5.55,'SE2','coil: safety controller of the diagonal pair')): B(.35,y-.18,.6,.36,n,fontsize=7); L([(.0,y),(.35,y)],INK,1); L([(.95,y),(2.9,y)],INK,1); ax.add_patch(Circle((2.35,y),.11,fc='white',ec=INK,lw=1,zorder=4)); T(2.35,y,'p',fontsize=6); T(1.55,y-.29,t,fontsize=5.6)
    y=4.85; B(.35,y-.18,.6,.36,'WE1',fontsize=7); B(1.2,y-.18,.6,.36,'WE2',fontsize=7); L([(0,y),(.35,y)],INK,1); L([(.95,y),(1.2,y)],INK,1); L([(1.8,y),(2.9,y)],INK,1); ax.add_patch(Circle((2.35,y),.11,fc='white',ec=INK,lw=1,zorder=4)); T(2.35,y,'p',fontsize=6); T(1.55,y-.29,'WE1 gait, WE2 pair controller; separate supplies',fontsize=5.3); T(1.52,4.4,'own drains, one per stage; no freewheel diodes',fontsize=5.6)
    # leg inlet
    P=8.55; L([(4.6,P),(16.3,P)],INK,2); B(4.35,8.75,.5,.4,'V1',fontsize=7); L([(4.6,ht),(4.6,9.15)],OR,1.5); L([(4.6,8.75),(4.6,P)]); dot(4.6,ht,OR); T(4.28,8.95,'spring\nshut',fontsize=6,ha='right')
    B(6.6,8.75,.5,.4,'V2',fontsize=7); L([(6.85,sw),(6.85,9.15)],BL,1.5); L([(6.85,8.75),(6.85,P)]); dot(6.85,sw,BL); T(7.17,8.97,'check when LE is on,\nshut when off',fontsize=6,ha='left'); T(6.85,7.72,'V3: bypass of the hip limiter, two cap\nstages in series, each 88 l/min, 144 on\nthe level (LV1; LV3); oil in only. LE\nopens it, V2 and the +30 rod limiter,\none diagonal pair at a time',fontsize=6,ha='left')
    # sections and cylinders
    S=[('S1 hip; S6 A with S1 B',5.05,1.7),('S2 A bore; S2 B, S5, S6 B rod',9.35,1.95),('S3 yaw 1',12.0,1.5),('S4 yaw 2',14.45,1.5)]; SB,SA,WE=6.85,5.93,1.75
    for n,x,w in S:
        B(x,7.35,w,.75,f'{n}\nCMA200, each port\nown spool',fontsize=6.3); L([(x+w/2-.2,P),(x+w/2-.2,8.1)]); dot(x+w/2-.2,P); L([(x+w/2+.2,8.1),(x+w/2+.2,tk)],GY); dot(x+w/2+.2,tk,GY)
    L([(2.9,6.2),(3.3,6.2),(3.3,SB),(15.51,SB)],INK,.9,'--'); T(3.38,SB+.1,'stage B release',fontsize=6,ha='left'); L([(2.9,5.55),(3.5,5.55),(3.5,SA),(15.51,SA)],INK,.9,'--'); T(3.38,SA+.1,'stage A release',fontsize=6,ha='left')
    L([(2.9,4.85),(3.75,4.85),(3.75,WE),(16.0,WE)],INK,.9,'--'); T(9.98,WE+.12,'swing pilot 135 bar',fontsize=6,ha='left'); T(9.98,WE-.13,'opens PF only below about 41 bar',fontsize=6,ha='left')
    def cylh(x,y,n,w=1.6):
        ax.add_patch(Rectangle((x,y),w,.6,fc='white',ec=INK,lw=1.3,zorder=3)); ax.add_patch(Rectangle((x+.55,y),.14,.6,fc=INK,zorder=4)); ax.add_patch(Rectangle((x+.69,y+.2),w-.69+.35,.2,fc='white',ec=INK,lw=1,zorder=4)); T(x+w/2+.1,y-.14,n,fontsize=6.8)
    HB,HA=6.4,5.48; CY=3.6
    def port(xs,xc,tag,orf=False,two=True,rv='RV5',ty=6.98):   # section port at xs, cylinder port at xc; stage B above stage A
        L([(xs,7.35),(xs,ty),(xc,ty),(xc,HB+.24)]) if xs!=xc else L([(xs,7.35),(xs,HB+.24)])
        for y,pl,sx in ((HB,SB,'B'),(HA,SA,'A')):
            if y==HA and not two: L([(xc,HB-.24),(xc,HA-.24)]); continue
            pocv(xc,y,tag+(sx if two else '')); L([(xc,pl),(xc-.24,pl),(xc-.24,y+.1)],INK,.7,'--') if False else L([(xc-.24,pl),(xc-.24,y+.1)],INK,.7,'--'); dot(xc-.24,pl)
        if two: L([(xc,HB-.24),(xc,HA+.24)])
        L([(xc,HA-.24),(xc,CY+.6)]); y=4.5; L([(xc,y),(xc+.3,y)],INK,.9); ax.add_patch(Rectangle((xc+.3,y-.12),.42,.24,fc='white',ec=INK,lw=.9,zorder=3)); T(xc+.51,y,rv,fontsize=5.6); dot(xc,y)
        if orf: ly=6.98; ax.add_patch(Rectangle((xc-.13,ly-.12),.26,.24,fc='#fff3e8',ec=OR,lw=1.2,zorder=6)); ax.annotate('',(xc+.1,ly+.1),(xc-.1,ly-.1),arrowprops=dict(arrowstyle='<->',lw=.8,color=INK),zorder=7); T(xc+.17,ly-.02,orf,ha='left',fontsize=5.8)
    def pre(x,tag,from_y=CY):
        L([(x,from_y),(x,2.65)]); pocv(x,2.4,tag); L([(x,2.16),(x,pr)],AQ,1.5); dot(x,pr,AQ); L([(x-.24,2.3),(x-.24,WE)],INK,.7,'--'); dot(x-.24,WE)
    # hip two cylinders
    cylh(4.4,CY,'hip 1  190/130'); cylh(6.95,CY,'hip 2  190/130')
    port(5.3,4.65,'HV1'); port(6.3,5.85,'HV3',two=False,ty=7.16); port(5.3,7.15,'HV2'); ax.add_patch(Rectangle((5.15,7.07),.3,.2,fc='#fff3e8',ec=OR,lw=1.2,zorder=6)); ax.annotate('',(5.4,7.25),(5.2,7.09),arrowprops=dict(arrowstyle='<->',lw=.8,color=INK),zorder=7); T(5.1,7.17,'LIM 2 x 14',ha='right',fontsize=5.8); pre(4.65,'PF1'); pre(7.15,'PF2'); L([(8.35,CY),(8.35,pr)],AQ,1.5); dot(8.35,pr,AQ); T(8.45,2.55,'hip rod 2:\nno valve, open\nto ring, RV6',ha='left',fontsize=6)
    cylh(9.45,CY,'knee  220/160',1.7); port(9.75,9.7,'HV4',orf='LIM 44/78'); port(10.85,10.85,'3xHV5'); T(11.13,HB-.42,'LIM 19 (SE1)\nLIM +30 (LE)\n2 wide (WE)',ha='left',fontsize=5.2); pre(9.7,'PF4 x2')
    cylh(11.95,CY,'yaw 1  160/110'); port(12.2,12.2,'HV6',orf='LIM 26/71'); port(13.3,13.3,'2xHV7',rv='RV8'); pre(12.2,'PF5')
    cylh(14.4,CY,'yaw 2  160/110'); port(14.65,14.65,'HV8',orf='LIM 26/71'); port(15.75,15.75,'2xHV9',rv='RV8'); pre(14.65,'PF6')
    B(3.95,.12,1.3,.34,'AC3 50 l, one per corner',fontsize=5.8); L([(4.2,.46),(4.2,pr)],AQ); dot(4.2,pr,AQ); B(5.7,.12,.9,.34,'RV6 13.5 x4',fontsize=6); L([(6.1,.46),(6.1,pr)],AQ); dot(6.1,pr,AQ); B(7.1,.12,1.6,.34,'PR1 make-up, set 13 bar',fontsize=5.8); L([(7.9,.46),(7.9,pr)],AQ); dot(7.9,pr,AQ)
    ax.add_patch(Circle((9.7,.29),.17,fc='white',ec=INK,lw=1.1,zorder=3)); ax.add_patch(Polygon([(9.7,.46),(9.63,.36),(9.77,.36)],fc=INK,zorder=4)); L([(9.7,.46),(9.7,pr)],AQ); dot(9.7,pr,AQ); T(9.95,.29,'P3 PVV5-154, 252 l/min, cooled tank oil',ha='left',fontsize=5.8)
    B(16.0,tk-.42,.75,.3,'RC1 3 bar',fontsize=5.8); L([(16.4,tk),(16.4,tk-.12)],GY)
    T(.1,3.95,'SWING: all pilots on, V1 shut. Bores float on the prefill\nring; the swing rail drives hip rod 1, knee rod, yaw rods.\nHIP ROD 2: joined to the ring in every state.\nMOVING STANCE: V1 on, LE off. S1-S6 meter through both\nholding stages, which are OPEN by command. Protection: flow\nlimiters LIM and package E\'s trip, not two seats.\nLANDING: bores pumped with SE1, SE2, V1, LE on and every\nrod spool open to tank; then all shut for the hold.\nLOCKED, HOLD, POWER OFF: every loaded port has two\nshut seat valves; either holds the leg.\nPAIRS: L1+R4, L4+R1, L2+R3, L3+R2, own controller\nand supply; 3 micron filter per pilot stage.\nBoth stages: Danfoss checks, Rexroth pilots.\nLIM, l/min, +/-5 %: hip pair 28, knee bore 44, knee rod out 19\n(49 with LE), yaw bores 26.5; level (LV1+LV2 open, both safety sets):\nknee out 78, yaw 71. Press-down 116, level 172.\nRV5 341 bar (332-350) behind a 1.5 mm orifice.\nRV8 320 bar +/-5 %, 250 l/min.',ha='left',va='top',fontsize=6.2,linespacing=1.38)
    B(2.45,2.0-1.75,1.3,.52,'T1 tank 380 l\nspring-shut remote\nshut-offs, all outlets',fontsize=5.4)
    T(.1,12.55,'One leg of eight, common supply and arm supply. Tags match components.yaml',ha='left',fontsize=9,weight='bold')
    fg.savefig(HERE/'circuit.svg',bbox_inches='tight'); fg.savefig(HERE/'circuit.png',dpi=130,bbox_inches='tight'); plt.close(fg)
def flows():
    from calc_gait import balance,B
    fg,ax=plt.subplots(2,2,figsize=(10,5),sharey='row',gridspec_kw=dict(hspace=.28,wspace=.08))
    for j,(n,r) in enumerate((('Level, 0.25 m/s, two legs swinging',balance('level',.25)),('25 deg up-slope, 0.10 m/s, one leg swinging',balance('slope',.10)))):
        t=np.linspace(0,r['Tc'],len(r['Q'])); a=ax[0,j]; a.plot(t,r['Q'],c=BL,lw=1.8); ts=np.linspace(0,r['Tc'],len(r['HPn'])); a.plot(ts,r['HPn'],c=OR,lw=1.8); a.axhline(r['q_p2'],c=BL,lw=1,ls=(0,(4,3))); a.set_title(n,loc='left',fontsize=9.5,color=INK); a.set_ylim(0,1500)
        a.text(r['Tc']*(.25 if j else .245),720 if j else 700,'dashed: swing pump, %.0f l/min'%r['q_p2'],ha='right' if False else 'left',va='bottom',fontsize=8,bbox=dict(fc='white',ec='none',pad=1)); b=ax[1,j]; b.plot(t,np.where(r['need_t']>0,r['need_t'],np.nan),c=BL,lw=1.8); b.axhspan(190,210,color=BL,alpha=.13,lw=0); b.text(r['Tc']*.99,213,'rail band with accumulator',ha='right',va='bottom',fontsize=8); b.set_ylim(0,245); b.set_xlabel('time in one gait cycle, s',fontsize=8.5)
        for x in (a,b): x.grid(axis='y',color='#e4e4e4',lw=.7); x.set_axisbelow(True); [x.spines[s].set_visible(False) for s in ('top','right')]; x.set_xlim(0,r['Tc']); x.tick_params(labelsize=8)
    ax[0,0].set_ylabel('flow, l/min',fontsize=8.5); ax[1,0].set_ylabel('swing-rail pressure needed, bar',fontsize=8.5); from matplotlib.lines import Line2D
    ax[0,1].legend(handles=[Line2D([],[],c=BL,lw=2,label='swing cylinders demand'),Line2D([],[],c=OR,lw=2,label='stance cylinders demand')],frameon=False,fontsize=8,loc='upper right'); fg.savefig(HERE/'gait_flows.png',dpi=140,bbox_inches='tight')
if __name__=='__main__': circuit(); flows()
