"""Shaded pictures of solids without a graphics card: own z-buffer. A cut plane shows cut faces in a plain colour."""
import numpy as np, numba as nb
from PIL import Image,ImageDraw,ImageFont
COL={'boom':(.95,.70,.18),'stick':(.25,.55,.82),'hitch':(.80,.30,.24),'cutter':(.45,.45,.48),'pin':(.93,.93,.60),'rod':(.86,.88,.92),'cylinder':(.50,.68,.46),'hose':(.18,.18,.18),'torso':(.76,.76,.72),'cab':(.55,.78,.90),'leg':(.82,.78,.70),'hip':(.74,.72,.66),'rake':(.70,.64,.75),'rock':(.80,.77,.70),'lift':(.76,.76,.72)}
def col(n):
    if 'hose' in n or 'bundle' in n: return COL['hose']
    if 'pin' in n: return COL['pin']
    if 'rod' in n: return COL['rod']
    if 'cylinder' in n: return COL['cylinder']
    return next((c for k,c in COL.items() if n.startswith(k)),(.6,.6,.6))
def mesh(sh,tol=2.,ang=.2):
    v,t=sh.tessellate(tol,ang); return np.array([x.toTuple() for x in v]),np.array(t)
@nb.njit(cache=True)
def raster(P,T,W,cid,zb,ib,nb_,cut):
    h,w=zb.shape
    for k in range(len(T)):
        a,b,c=P[T[k,0]],P[T[k,1]],P[T[k,2]]; ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(ar)<1e-12: continue
        x0=max(0,int(min(a[0],b[0],c[0]))); x1=min(w-1,int(max(a[0],b[0],c[0]))+1); y0=max(0,int(min(a[1],b[1],c[1]))); y1=min(h-1,int(max(a[1],b[1],c[1]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                l1=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/ar; l2=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/ar; l3=1-l1-l2
                if l1<-1e-9 or l2<-1e-9 or l3<-1e-9: continue
                if cut and l1*W[T[k,0]]+l2*W[T[k,1]]+l3*W[T[k,2]]<0: continue
                z=l1*a[2]+l2*b[2]+l3*c[2]
                if z<zb[y,x]: zb[y,x]=z; ib[y,x]=cid; nb_[y,x]=k
def show(parts,fn,focus,direction,height,size=(1600,1100),up=(0,0,1),cut=None,labels=(),values=None,skip_cut=(),title=None,ss=2):
    """parallel view along 'direction'; height of the picture in mm; cut=(origin, normal) keeps the side the normal points to. values {name: (vertices, triangles, colour per triangle)} for stress plots"""
    W,H_=size[0]*ss,size[1]*ss; d=np.array(direction,float); d/=np.linalg.norm(d); r=np.cross(d,np.array(up,float)); r/=np.linalg.norm(r); uu=np.cross(r,d); f=np.array(focus,float); sc=H_/height
    pr=lambda v:np.stack([(v-f)@r*sc+W/2,H_/2-(v-f)@uu*sc,(v-f)@d],1); zb=np.full((H_,W),1e18); ib=np.full((H_,W),-1,np.int32); kb=np.zeros((H_,W),np.int32); cols=[];nrm=[]; L=np.array([.35,-.5,.8]); L=-d*.75+uu*.55-r*.3; L/=np.linalg.norm(L)
    for i,(n,s) in enumerate(parts.items()):
        if values and n in values: v,t,c=values[n]
        else: v,t=mesh(s); c=np.array(col(n))
        N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; w=(v-np.array(cut[0],float))@np.array(cut[1],float) if cut else np.zeros(len(v)); raster(pr(v),t.astype(np.int64),w,i,zb,ib,kb,cut is not None and n not in skip_cut); nrm.append(N); cols.append(c)
    im=np.ones((H_,W,3)); nm=np.zeros((H_,W,3))
    for i,(N,c) in enumerate(zip(nrm,cols)):
        m=ib==i; k=kb[m]; n_=N[k]; back=n_@d>0; sh=.45+.55*np.abs(n_@L); cc=(c if c.ndim==2 else np.broadcast_to(c,(len(N),3)))[k]; q=cc*sh[:,None]
        if cut is not None and values is None: q[back]=cc[back]*np.array([.62,.62,.62]); n_=n_.copy(); n_[back]=np.array(cut[1],float)
        im[m]=q; nm[m]=n_
    ed=np.zeros((H_,W),bool)
    for ax in (0,1): a=np.roll(ib,1,ax)!=ib; b=(np.abs(np.roll(zb,1,ax)-zb)>25)&(ib>=0); c=((np.roll(nm,1,ax)*nm).sum(2)<.75)&(ib>=0); ed|=a|b|(c if values is None else False)
    im[ed]*=.25; img=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize(size,Image.LANCZOS); dr=ImageDraw.Draw(img); F=ImageFont.truetype(font(),22)
    for txt,p,off in labels:
        q=pr(np.array([p],float))[0]/ss; e=(q[0]+off[0],q[1]+off[1]); dr.line([tuple(q[:2]),e],fill=(0,0,0),width=2); bb=dr.textbbox(e,txt,font=F,anchor='mm'); dr.rectangle([bb[0]-5,bb[1]-4,bb[2]+5,bb[3]+4],fill=(255,255,255),outline=(90,90,90)); dr.text(e,txt,fill=(0,0,0),font=F,anchor='mm')
    if title: dr.text((20,14),title,fill=(0,0,0),font=ImageFont.truetype(font(),28))
    img.save(fn); return pr
def font():
    import matplotlib,os; return os.path.join(matplotlib.get_data_path(),'fonts/ttf/DejaVuSans.ttf')
