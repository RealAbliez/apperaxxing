"""The four pictures. Run: python pictures.py toe crest elbow stress   (stress needs the mesh tag after 'stress': toe crest elbow stress final_a)"""
import sys; from layout import *; import render
def machine(p,cab=True):
    T,F=context(); T.pop('rake arm parked'); T.pop('cab') if not cab else None; p.update(T); p['hip frame']=F['hip frame']; return p
W3=lambda q,f,pt,y=0.:(lambda o,a:tuple(np.array([*(loc(o,a,np.array(pt)/1e3)*1e3),y])[[0,2,1]]+np.array([AX*1e3,0,0])))(*dict(boom=(geo(q)['S'],q[0]),stick=(geo(q)['E'],q[1]),tool=(geo(q)['W'],q[2]))[f])
def pose(k,fn,title,focus,height,crest=None):
    q=POSES[k]; p=machine(parts(q)); g=geo(q); D=g['D']*1e3; f=D[0]+RD*1e3+AX*1e3
    rock=cq.Workplane('XY').box(700,1900,min(D[1]+400,6000)+0,centered=(False,True,False)).translate((f,0,0)).val(); p['rock']=rock
    lab=[('boom',W3(q,'boom',(1250,0),-300),(-60,170)),('stick',W3(q,'stick',(600,0),-220),(-190,90)),('hitch',W3(q,'tool',(-60,230),-280),(170,-60)),('KEMROC EK 160',W3(q,'tool',(900,100),-350),(-230,40)),('one stick cylinder 260/180',W3(q,'boom',(1100,700),-150),(-120,-150)),('lift cylinders 200/140',tuple(((g['lift'][0]+g['lift'][1])/2*1e3+[AX*1e3,0]).tolist()[:1])+(-560.,)+tuple(((g['lift'][0]+g['lift'][1])/2*1e3).tolist()[1:]),(60,210)),('tilt cylinder 240/140',W3(q,'stick',(250,440),-150),(230,-70))]
    if crest: lab=[(a,b,crest.get(a,c)) for a,b,c in lab]
    render.show(p,HERE/fn,focus,(-.25,1,-.16),height,labels=lab,title=title)
def elbow():
    q=POSES['work r4.8 z3.0']; g=geo(q); p=parts(q,False); keep=('boom','stick','elbow pin','stick rod','tail pin','lift pins','lift rod L','lift rod R','elbow keepers','stick cylinder','tilt cylinder','tilt base pin'); E=g['E']*1e3+[AX*1e3,0]; ax=q[1]; n=(-math.sin(ax),0,math.cos(ax))     # cut through the elbow pin axis, plane along the stick
    c=(E[0],0,E[1]); up=(math.cos(ax),0,math.sin(ax)); lab=[('elbow pin 150, bored 80, keeper plate at both ends',(E[0],0,E[1]),(0,330)),('stick: elbow tube 270/175 through both webs',(E[0]+95*up[0],170,E[1]+95*up[2]),(-390,-330)),('boom: fork plate %.0f with boss %.0f, one piece'%(B['fork_t'],B['el_y'][1]-B['el_y'][0]),(E[0]+95*up[0],-300,E[1]+95*up[2]),(290,-330)),('10 mm side gap, thrust washers',(E[0]+95*up[0],255,E[1]+95*up[2]),(-330,140)),('lift cylinder eye on its stub pin',tuple(np.array([(g['lift'][1][0]+AX)*1e3,-440,g['lift'][1][1]*1e3])),(200,170))]
    render.show({k:p[k] for k in keep if k in p},HERE/'section_elbow.png',c,(math.sin(ax),0,-math.cos(ax)),1500,up=up,cut=(c,(math.sin(ax),0,-math.cos(ax))),labels=lab,title='Section through the elbow pin, seen square to the stick (pose: drum x 5.8 m, z 3.0 m)')
def stress(tag):
    """left: surface stress at M2 on the solid models; right: fatigue stress over the stress that lasts 3 000 h"""
    import solid as S,pmap; import matplotlib.pyplot as plt; ps=('boom','stick','hitch'); fig,ax=plt.subplots(3,2,figsize=(15,15.5)); V=dict(boom=(-.3,-1.5,.6),stick=(-.3,-1.5,-.6),hitch=(-.6,1.4,.45))
    for i,p in enumerate(ps):
        R=S.Sol(p,tag); z=np.load(S.SD/f'{p}_{tag}_M2.npz')
        if not pmap.outward(R): R.F=R.F[:,[0,2,1,5,4,3]]
        o,rg=pmap.scale(R)
        for a,v,c,t in ((ax[i,0],z['surf'],(0,350),f'{p}: surface stress at M2, MPa; mid-plate at most {z["mid"].max():.0f}'),(ax[i,1],rg,(0,1),f'{p}: use of the 3 000 h fatigue stress, at most {1/o[0]["reserve"]:.2f}')): pmap.draw(a,R,v,V[p],c); a.set_title(t,fontsize=13)
    for k,(c,l) in enumerate((((0,350),'MPa'),((0,1),'1.0 = 3 000 h'))): fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(*c),'turbo'),ax=ax[:,k],orientation='horizontal',fraction=.03,pad=.02,label=l)
    fig.savefig(HERE/'stress_M2.png',dpi=65,bbox_inches='tight')
if __name__=='__main__':
    a=sys.argv[1:]
    if 'toe' in a: pose('low','layout_toe.png','Toe: drum centre x 5.4 m, z 0.5 m, cutter hanging straight down',(3900,0,2500),6000)
    if 'crest' in a: pose('r5.32 z6.0','layout_crest.png','Crest: drum centre x 6.3 m, z 6.0 m',(4000,0,3800),6900,{'stick':(170,130),'hitch':(60,-130),'tilt cylinder 240/140':(-200,-120),'KEMROC EK 160':(60,150)})
    if 'elbow' in a: elbow()
    if 'stress' in a: stress(a[a.index('stress')+1])
