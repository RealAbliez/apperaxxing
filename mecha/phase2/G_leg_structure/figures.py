"""Pictures from the last saved models (scratch folder) and design.py: geometry.png, stress_leg.png, stress_bay.png, load_paths.png. Run after run_all.py: python figures.py [geometry] [leg] [bay] [paths]"""
import sys,pickle,types,importlib; import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import cm,colors
from design import *; from fe import SCR,Model; import loads as lo
def raster(V,F,val,view,px=900,up=(0,0,1),vmin=0,vmax=180,cmap='turbo',clip=None,box=None,edge=None):
    """orthographic picture with a depth buffer; V points mm, F triangles, val per corner (n,3)"""
    d=np.array(view,float); d/=np.linalg.norm(d); r=np.cross(d,up); r/=np.linalg.norm(r); u=np.cross(r,d); P=np.stack([V@r,V@u,-(V@d)],1); lo_,hi=(P[F.ravel(),:2].min(0),P[F.ravel(),:2].max(0)) if box is None else box; s=px/max(hi-lo_)*.96; W,H=[int(x) for x in (hi-lo_)*s+.04*px]; q=np.c_[(P[:,:2]-lo_)*s+.02*px,P[:,2]]
    Z=np.full((H,W),-1e18); C=np.ones((H,W,3)); cmf=matplotlib.colormaps[cmap]; n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; lt=np.array([.35,.25,.9])@np.stack([r,u,-d]); sh=.55+.45*abs(n@lt)
    for i,(a,b,c) in enumerate(F):
        A,B_1,C_1=q[a],q[b],q[c]; x0,x1=int(max(0,min(A[0],B_1[0],C_1[0]))),int(min(W-1,max(A[0],B_1[0],C_1[0])))+1; y0,y1=int(max(0,min(A[1],B_1[1],C_1[1]))),int(min(H-1,max(A[1],B_1[1],C_1[1])))+1
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); den=(B_1[1]-C_1[1])*(A[0]-C_1[0])+(C_1[0]-B_1[0])*(A[1]-C_1[1])
        if abs(den)<1e-9: continue
        l1=((B_1[1]-C_1[1])*(X-C_1[0])+(C_1[0]-B_1[0])*(Y-C_1[1]))/den; l2=((C_1[1]-A[1])*(X-C_1[0])+(A[0]-C_1[0])*(Y-C_1[1]))/den; l3=1-l1-l2; m=(l1>=-.02)&(l2>=-.02)&(l3>=-.02); z=l1*A[2]+l2*B_1[2]+l3*C_1[2]; S=Z[y0:y1,x0:x1]; m&=z>S
        if m.any(): S[m]=z[m]; v=l1*val[i,0]+l2*val[i,1]+l3*val[i,2]; C[y0:y1,x0:x1][m]=np.where(np.isnan(v[m])[:,None],[.75,.75,.75],cmf(np.clip((np.nan_to_num(v[m])-vmin)/(vmax-vmin),0,1))[:,:3])*sh[i]
    e=Z>-1e17; dz=np.zeros_like(Z,bool); zz=np.where(e,Z,-1e5); g=6/s+18; dz[1:]|=abs(zz[1:]-zz[:-1])>g; dz[:,1:]|=abs(zz[:,1:]-zz[:,:-1])>g; C[dz]=C[dz]*.25; return C[::-1]
def load(p): d=pickle.load(open(SCR.parent/f'{p}.pkl','rb')); m=Model.__new__(Model); m.__dict__.update(d['m']); return m,d['LC']
def stress(m,A,face=False):
    ix,mid,fc,_=m.scan(A,np.ones(len(m.xyz),bool)); o=np.full(len(m.xyz),np.nan); o[ix]=fc if face else mid; return o
def thick(P,sz=60.):
    m=Model(P,sz); ids=sorted(m.N); at={n:i for i,n in enumerate(ids)}; T=[];th=[]
    for i,t,c in m.E:
        k=3 if len(c)==6 else 4; T+=[(at[c[0]],at[c[1]],at[c[2]])]+([(at[c[0]],at[c[2]],at[c[3]])] if k==4 else []); th+=[t]*(1 if k==3 else 2)
    return np.array([m.N[n] for n in ids]),np.array(T),np.repeat(np.array(th)[:,None],3,1)
want=lambda k: len(sys.argv)<2 or k in sys.argv
bar=lambda f,ax,vmax,l,cm_='turbo':f.colorbar(matplotlib.cm.ScalarMappable(colors.Normalize(0,vmax),cm_),ax=ax,shrink=.6,label=l,pad=.01)
if want('geometry'):
    f,ax=plt.subplots(2,2,figsize=(13,10),layout='constrained')
    for a,(n,P,v,up,t) in zip(ax.flat,(('coxa',coxa_plates(),(-1,1.1,-.55),(0,0,1),'Coxa: three boxes side by side, lugs grow out of the webs'),('tibia',tibia_plates(),(.35,.75,-.8),(-1,0,0),'Tibia: closed box, lugs round the knee cylinder'),('femur',femur_plates(),(.35,1,-.45),(0,0,1),'Femur: package A box, cylinder bracket cut in one piece with the web'),('bay',[q for q in bay_plates() if q['name'] not in ('upper deck','side web')],(.55,-1,-.8),(0,0,1),'Frame bay, left half; upper deck and side web left out to show inside'))):
        V,T,th=thick(P); a.imshow(raster(V,T,th,v,up=up,vmax=50,cmap='viridis')); a.set_title(t,fontsize=10); a.axis('off')
    bar(f,ax,50,'plate thickness, mm (rings and forged nodes included)','viridis'); f.savefig(HERE/'geometry.png',dpi=110); plt.close(f)
def panel(a,p,A,view,up,title,skip=(),vmax=180): m,LC=load(p); s=stress(m,A(m,LC)); T=np.array([(x,y,z) for i,t,x,y,z in m.tri if not m.p[i]['name'].startswith(skip or '~')]); a.imshow(raster(m.xyz,T,s[T],view,up=up,vmax=vmax)); a.set_title(title,fontsize=10); a.axis('off')
if want('leg'):
    import fe_coxa,fe_tibia,fe_femur; W4=lo.cases()['W4']; h=lambda M:(lambda m,LC:(lambda A:A[:,lo.hull(A)])(M.factors(W4))); f,ax=plt.subplots(2,2,figsize=(13,10),layout='constrained')
    panel(ax[0,0],'coxa',h(fe_coxa),(-1,1.1,-.55),(0,0,1),'Coxa, W4, all released poses, from outboard'); panel(ax[0,1],'coxa',h(fe_coxa),(1,.9,-.45),(0,0,1),'Coxa, W4, from the rear'); panel(ax[1,0],'tibia',h(fe_tibia),(.35,.75,-.8),(-1,0,0),'Tibia, W4'); panel(ax[1,1],'femur',h(fe_femur),(.35,1,.45),(0,0,1),'Femur, W4, from below')
    bar(f,ax,180,'mid-plate von Mises stress, MPa, largest over all poses; dark red = 180 or more (weld lines, pin eyes)'); f.savefig(HERE/'stress_leg.png',dpi=110); plt.close(f)
if want('bay'):
    f,ax=plt.subplots(1,2,figsize=(13,5.6),layout='constrained'); g=lambda m,LC:LC['W4'][:,lo.hull(LC['W4'])]; panel(ax[0],'bay',g,(.55,-1,.7),(0,0,1),'Frame bay, W4, from outboard and below'); panel(ax[1],'bay',g,(.55,.9,-.8),(0,0,1),'Inside, upper deck left out',skip=('upper deck',)); bar(f,ax,180,'mid-plate von Mises stress, MPa'); f.savefig(HERE/'stress_bay.png',dpi=110); plt.close(f)
if want('paths'):
    f,ax=plt.subplots(2,3,figsize=(14,8.6),layout='constrained'); ln=lambda a,L,c='.25',w=2.5,**k:a.plot(*zip(*L),color=c,lw=w,solid_capstyle='butt',**k); ar=lambda a,p,q,c='#c0392b',w=2:a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',color=c,lw=w)); tx=lambda a,x,y,s,**k:a.text(x,y,s,fontsize=7.5,**k); pin=lambda a,x,y,r=.05:a.add_patch(plt.Circle((x,y),r,fc='#2c3e50'))
    a=ax[0,0]; a.set_title('Kingpin into the frame bay (section across the machine)',fontsize=9); zd,zi=BY['zd'],BY['zi']
    for s in (1,-1): ln(a,[(.0,s*zd),(1.045,s*zd)],w=2); ln(a,[(BY['ins_y'],s*zd),(1.7,s*zd)],w=5); ln(a,[(BY['cont_y'],s*zi),(1.7,s*zi)],w=3); a.fill([1.045,1.38,1.38,1.045],[s*zd,s*zd,s*zi,s*zi],color='#aed6f1'); pin(a,1.45,s*.36); ar(a,(1.45,s*.36),(1.05,s*.40)); ar(a,(1.02,s*zd-.03*s),(.45,s*zd-.03*s)); ar(a,(.95,s*zi),(.95,s*zi-s*.16),c='#2471a3')
    ln(a,[(1.045,-zd),(1.045,zd)],w=3); a.fill([0,1.04,1.04,.2,.2,1.04,1.04,0],[zd,zd,.2,.2,-.2,-.2,-zd,-zd],color='#d5dbdb'); ln(a,[(.18,.065),(.42,.065)],c='#1e8449'); ln(a,[(.18,-.065),(.42,-.065)],c='#1e8449'); ln(a,[(.35,.0),(1.3,.0)],c='#1e8449',w=6,alpha=.5)
    tx(a,.05,-.70,'the thick deck-level plate runs on into the frame as a deck insert'); a.set_aspect('equal'); tx(a,.05,-.60,'grey: full bulkhead 100 mm each side of the kingpin,\nin line with the bracket ribs: takes the vertical couple'); tx(a,.22,.10,'yaw cylinder on a tray between bulkheads',color='#1e8449')
    a=ax[0,1]; a.set_title('Coxa node: hip-cylinder lug (section across the leg)',fontsize=9); y1,y2=CO['cheek_t'],CO['web_t']
    for s in (1,-1): ln(a,[(s*y1,-.26),(s*y1,.62)],w=5); ln(a,[(s*y2,-.26),(s*y2,.62)],w=3); ln(a,[(s*y1,-.26),(s*y2,-.26)],w=3); ln(a,[(s*y1,.40),(s*y2,.40)],c='#2471a3',w=2); ar(a,(s*(y1+y2)/2,.67),(s*(y1+y2)/2,.55)); ar(a,(s*y1,.5),(s*y1,.05)); ar(a,(s*y2,.5),(s*y2,.05)); ln(a,[(s*.2,.54),(s*.45,.54)],c='#2c3e50',w=9); ar(a,(s*(y2-.01),-.21),(s*(y1+.01),-.21),c='#2471a3')
    ln(a,[(-y1,.263),(y1,.263)],w=4); ln(a,[(-y1,-.263),(y1,-.263)],w=4); tx(a,-.44,-.38,'both lug plates run down unbroken: cheek to the hip eye, outer web\nto the bottom deck; box walls close the couple between them'); a.set_aspect('equal')
    a=ax[0,2]; a.set_title('Coxa: king tube, decks, yaw arm (from above)',fontsize=9); a.add_patch(plt.Circle((CO['kr'],0),.135,fill=False,lw=5)); E=[(-.61,.227),(-.55,.29),(-.32,.408),(-.2,.408),(-.2,.229),(0,.229)]; ln(a,E); ln(a,[(x,-y) for x,y in E]); ln(a,[(-.61,-.227),(-.61,.227)]); ln(a,[(-.2,-.229),(-.2,.229)],w=4)
    for s in (1,-1): ln(a,[(-.61,s*.229),(.1,s*.229)],w=5); pin(a,CO['kr'],s*LKY,.035); ar(a,(CO['kr'],s*LKY),(CO['kr']-.0,s*.14),c='#1e8449')
    ar(a,(.02,.05),(-.18,.05)); ar(a,(-.21,.10),(-.32,.05)); tx(a,-.66,-.56,'closing plate gathers the cheeks\' pull into both decks;\ndecks ring the king tube; arm plates run through the cheeks to the tube'); a.set_aspect('equal')
    a=ax[1,0]; a.set_title('Tibia: knee cylinder lug and horns (side view)',fontsize=9); x=np.linspace(0,1.5,60); ln(a,[(q,tib_out(q)) for q in x if q>.05],w=3); ln(a,[(q,tib_in(q)) for q in x if q>.15],w=2); ln(a,[(q,tib_ramp(q)) for q in np.linspace(.05,1.04,40)],c='#2471a3',w=3); pin(a,0,0); pin(a,XL,YL); ar(a,(XL-.35,YL-.30),(XL-.03,YL-.03)); ar(a,(XL+.05,YL),(1.0,-.02)); ar(a,(XL-.02,YL+.05),(.42,.22)); ln(a,[(1.04,tib_in(1.04)),(1.04,tib_out(1.04))],w=3); tx(a,.0,.66,'cheeks carry the lug pin; ramp (blue) closes the box behind the cylinder;\nat the fold a diaphragm takes the kink of cheeks and ramp'); a.set_aspect('equal'); a.invert_yaxis()
    a=ax[1,1]; a.set_title('Femur: knee-cylinder bracket and hubs (side view)',fontsize=9); q=np.linspace(.1,1.85,80); ln(a,[(v,ip(v,A.FTOP)) for v in q],w=3); ln(a,[(v,ip(v,A.FBOT)) for v in q],w=4); [a.add_patch(plt.Circle((v,0),r,fill=False,lw=4)) for v,r in ((0,.1125),(A_,.1075),(HL,.125))]; ln(a,[(SK+FE['toe'][0],ip(SK+FE['toe'][0],A.FBOT)),(SK-FE['eye'],NK),(SK+FE['eye'],NK),(SK+FE['toe'][1],ip(SK+FE['toe'][1],A.FBOT))],w=2); pin(a,SK,NK); ar(a,(SK+.35,NK-.14),(SK+.05,NK-.02)); ar(a,(SK,NK+.06),(SK-.12,.02)); ar(a,(SK,NK+.06),(SK+.12,.02)); [ln(a,[(v,ip(v,A.FBOT)),(v,ip(v,A.FTOP))],w=1.5,c='#2471a3') for v in FE['dia']]; tx(a,.0,-.62,'bracket and web are one plate: no lap, no offset; flanges land on the hub tubes'); a.set_aspect('equal')
    a=ax[1,2]; a.set_title('Ankle: stud and socket (section)',fontsize=9); n=AN; z=[0,.085,n['z_neck'],n['z_stud'],n['z_flange'],n['z_flange'],n['z_flange']+n['flange_t']]; r=[n['neck']/2,n['neck']/2,n['neck']/2,n['stud']/2,n['stud']/2,.15,.15]
    for s in (1,-1): ln(a,[(s*b,c) for b,c in zip(r,z)],w=2); a.add_patch(plt.Polygon([(s*.105,-.02),(s*n['cup_od']/2,.0),(s*n['cup_od']/2,-.13),(s*.42,-.13),(s*.42,-.15),(0,-.15),(0,-.105)],fc='#d5dbdb',ec='.3')); ar(a,(s*.05,-.09),(s*.28,-.15)); ln(a,[(s*n['bore']/2,.0),(s*n['bore']/2,.33)],w=1,c='.6')
    a.add_patch(plt.Circle((0,0),n['ball']/2,fc='#aab7b8',ec='.2')); ar(a,(0,.30),(0,.02)); tx(a,-.42,-.24,'ball presses on the cup floor, ribs carry it to the rocks;\nneck bends: fillet 16 mm, bore 50 mm for the load gauge'); a.set_aspect('equal')
    for a in ax.flat: a.axis('off')
    f.suptitle('Load paths. Red: main force, blue: closing couple, green: yaw cylinders',fontsize=11); f.savefig(HERE/'load_paths.png',dpi=110)
