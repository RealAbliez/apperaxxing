"""The four pictures. Run: python pictures.py toe crest elbow stress   (stress needs the FE result files named on the command line after 'stress')"""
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
    q=POSES['work r4.8 z3.0']; g=geo(q); p=parts(q,False); keep=('boom','stick','elbow pin','stick rod','tail pin','lift pins','lift rod L','lift rod R','stick cylinder','tilt cylinder','tilt base pin'); E=g['E']*1e3+[AX*1e3,0]; ax=q[1]; n=(-math.sin(ax),0,math.cos(ax))     # cut through the elbow pin axis, plane along the stick
    c=(E[0],0,E[1]); up=(math.cos(ax),0,math.sin(ax)); lab=[('elbow pin 150, bored 60',(E[0],0,E[1]),(0,330)),('stick: elbow tube 270/175 through both webs',(E[0]+95*up[0],170,E[1]+95*up[2]),(-390,-330)),('boom: fork cheek 50 with boss 68, one piece',(E[0]+95*up[0],-300,E[1]+95*up[2]),(290,-330)),('10 mm side gap, thrust washers',(E[0]+95*up[0],255,E[1]+95*up[2]),(-330,140)),('lift cylinder eye on its stub pin',tuple(np.array([(g['lift'][1][0]+AX)*1e3,-440,g['lift'][1][1]*1e3])),(200,170))]
    render.show({k:p[k] for k in keep if k in p},HERE/'section_elbow.png',c,(math.sin(ax),0,-math.cos(ax)),1500,up=up,cut=(c,(math.sin(ax),0,-math.cos(ax))),labels=lab,title='Section through the elbow pin, seen square to the stick (pose: drum x 5.8 m, z 3.0 m)')
def stress(names):
    import combine as C, statics as ST; from PIL import Image,ImageDraw,ImageFont; import matplotlib; cm=matplotlib.colormaps['turbo']; ims=[]; top=180.
    for n in names:
        R=C.Res(n); sw=C.Sweep(R); b,_=C.envelope(R,M2,ST.dirs(6,12),sw,1); T=[];K=[]
        for i,c in enumerate(R.E): 
            k=c[:len(c)//2]; T.append(k[:3]); K.append(b[i]); 
            if len(k)==4: T.append(k[[0,2,3]]); K.append(b[i])
        T=np.array(T); X=R.X[:,[0,2,1]]*[1,1,1]; X=np.stack([R.X[:,0],R.X[:,2],R.X[:,1]],1); Xm=X*[1,-1,1]; v=np.vstack([X,Xm]); t=np.vstack([T,T+len(X)]); c=cm(np.clip(np.r_[K,K]/top,0,1))[:,:3]; m=R.X[np.unique(np.concatenate(R.E))]; mid=(m.max(0)+m.min(0))/2; h=max(np.ptp(m[:,0])*.72,np.ptp(m[:,1])*1.5)
        f=HERE/f'_s{n}.png'; k=int(np.argmax(np.where(R.clear,b,0))); render.show({n:None},f,(mid[0],0,mid[1]),(-.45,1,-.42),h,size=(1000,760),values={n:(v,t,c)},labels=[(f'{b[k]:.0f} MPa',(R.cen[k][0],-R.cen[k][2],R.cen[k][1]),(90,-110))],title=f'{R.part}, largest {b[k]:.0f} MPa clear of welds'); ims.append(Image.open(f).copy()); f.unlink()
    W=Image.new('RGB',(2000,1580),'white'); [W.paste(im,(1000*(i%2),40+760*(i//2))) for i,im in enumerate(ims)]; d=ImageDraw.Draw(W); F=ImageFont.truetype(render.font(),24); d.text((20,8),'Mid-plate von Mises stress at M2 (141 kN), worst of all poses and all directions; limit 180 MPa',fill='black',font=F)
    for i in range(600): d.rectangle([1200+i,1200,1201+i,1240],fill=tuple(int(255*x) for x in cm(i/600)[:3]))
    for v_ in (0,60,120,180): d.text((1200+v_/180*600,1262),f'{v_}',fill='black',font=F,anchor='mm')
    d.text((1500,1175),'MPa',fill='black',font=F,anchor='mm'); W.save(HERE/'stress_M2.png')
if __name__=='__main__':
    a=sys.argv[1:]
    if 'toe' in a: pose('low','layout_toe.png','Toe: drum centre x 5.4 m, z 0.5 m, cutter hanging straight down',(3900,0,2500),6000)
    if 'crest' in a: pose('r5.32 z6.0','layout_crest.png','Crest: drum centre x 6.3 m, z 6.0 m',(4000,0,3800),6900,{'stick':(170,130),'hitch':(60,-130),'tilt cylinder 240/140':(-200,-120),'KEMROC EK 160':(60,150)})
    if 'elbow' in a: elbow()
    if 'stress' in a: stress(a[a.index('stress')+1:])
