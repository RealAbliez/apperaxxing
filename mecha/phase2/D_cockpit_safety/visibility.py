"""Ground visibility from the operator's eye: ray casting against boxes and capsules (ISO 5006 style, plus the
ground-area 'risk zone' idea of HSE RR1156). Feet, frame, masses and cut points come from params.yaml; body, arm and post
sizes are illustrative (A), because packages A and C have not issued CAD. Writes visibility.json and visibility.png."""
import sys,math,json,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); from machine import M
c=M(); g=c['leg_geometry']; AX=np.array(c['slew']['axis'],float); Rf=math.sqrt(c['foot_area_m2']/math.pi)
# cab: x, y ranges, floor-beam bottom to roof top; eye: ISO 5006 height 0.68 m above SIP (RR1156), small slumped operator 0.585 m
CAB=dict(x=(.05,1.75),y=(.45,1.85),z=(3.05,4.80),sip=(.80,1.15,3.57)); EYE_H=.68; EYE_S=.585
def box(x0,x1,y0,y1,z0,z1,sl=False,tag=''): return ('b',np.array([x0,y0,z0]),np.array([x1,y1,z1]),sl,tag)
def cap(a,b,r,sl=False,tag=''): return ('c',np.array(a,float),np.array(b,float),r,sl,tag)
def leg(f,name):
    s=1 if f[1]>0 else -1; h=np.array([f[0],s*(abs(f[1])-g['nominal_reach_m']),g['femur_joint_height_m']]); d,z=g['nominal_reach_m'],h[2]; L=math.hypot(d,z)
    a=math.atan2(-z,d)+math.acos((g['femur_m']**2+L*L-g['tibia_m']**2)/(2*g['femur_m']*L)); k=np.array([f[0],h[1]+s*g['femur_m']*math.cos(a),z+g['femur_m']*math.sin(a)])
    y=h[1]-s*g['coxa_m']; return k,[box(f[0]-.3,f[0]+.3,min(y,h[1])-.1,max(y,h[1])+.1,1.3,2.3,tag=name),cap(h,k,.27,tag=name),cap(k,(f[0],f[1],.25),.20,tag=name),box(f[0]-.39,f[0]+.39,f[1]-.39,f[1]+.39,0,.2,tag='foot'+name)]
def scene(pose,direct=True):
    o=[]
    for l in c['legs']: o+=leg(l['foot'],l['id'])[1]
    o+=[box(-5,4.6,-1.3,1.3,1.3,1.9,tag='frame'),box(-4.0,-1.8,-.65,.65,1.9,2.95,tag='engine'),box(-4.4,-4.0,-1,1,1.9,3.15,tag='cooling'),box(-1.7,-.2,-.9,.9,1.9,2.4,tag='tanks')]
    o+=[box(-.5,2.1,-1.1,.40,2.3,3.55,True,'torso'),box(-.5,2.1,.40,1.1,2.3,2.95,True,'torso')]
    e,h={'walk':((3.09,0,5.37),(4.1,0,4.82)),'high':((2.62,0,5.55),(3.68,0,6.0)),'low':((3.5,0,4.4),(4.4,0,1.8))}[pose]
    t={'walk':(4.2,0,2.8),'high':c['tool']['cut_points']['high'],'low':c['tool']['cut_points']['low']}[pose]
    o+=[cap((1.9,0,3.0),e,.32,True,'boom'),cap(e,h,.27,True,'stick'),cap(h,t,.25,True,'tool'),cap((t[0],-.2,t[2]),(t[0],.2,t[2]),.42,True,'drum')]
    # package C's rake arm: 'walk' hanging ahead of the frame nose (boom 36, stick -68, swing 4 deg inwards), otherwise parked upright (70, -60, -20); shapes as in its brace_park.py
    q1,q2,sw=[math.radians(v) for v in ((36,-68,4) if pose=='walk' else (70,-60,-20))]; e_=np.array([math.cos(sw),math.sin(sw),0]); m_=np.array([-e_[1],e_[0],0]); z_=np.array([0,0,1.]); u_=lambda a:math.cos(a)*e_+math.sin(a)*z_
    E_=np.array([2.10,-1.15,2.70])+3.2*u_(q1); W_=E_+3.0*u_(q2); o+=[cap((2.10,-1.15,2.70),E_,.18,True,'brace'),cap(E_-.65*u_(q2),W_,.15,True,'brace')]+[cap(W_-v*z_-.83*m_,W_-v*z_+.83*m_,.07,True,'brace') for v in np.linspace(-.2,.38,6)]
    X,Y,Z=CAB['x'],CAB['y'],CAB['z']
    if direct:                                         # own cab: 4 posts 120 x 200, roof and floor ring, solid door/rear lower panels to 0.45 m above floor
        for x0 in (X[0],X[1]-.15):
            for y0 in (Y[0],Y[1]-.2): o.append(box(x0,x0+.15,y0,y0+.2,Z[0],Z[1],True,'post'))
        o+=[box(X[0],X[1],Y[0],Y[1],Z[1]-.20,Z[1],True,'roof'),box(X[0],X[1],Y[0],Y[1],Z[0],Z[0]+.09,True,'floor'),box(X[1]-.15,X[1],Y[0],Y[1],Z[0],Z[0]+.2,True,'sill'),
            box(X[0],X[0]+.15,Y[0],Y[1],Z[0],Z[0]+.65,True,'rear panel'),box(X[0],X[1],Y[1]-.15,Y[1],Z[0],Z[0]+.2,True,'side sill'),box(X[0],X[1],Y[0],Y[0]+.15,Z[0],Z[0]+.2,True,'side sill')]
    else: o.append(box(X[0],X[1],Y[0],Y[1],Z[0],Z[1],True,'cab'))
    return o
def rot(p,a):
    p=np.asarray(p,float); q=p.copy(); d=p[...,:2]-AX; ca,sa=math.cos(a),math.sin(a); q[...,0]=AX[0]+ca*d[...,0]-sa*d[...,1]; q[...,1]=AX[1]+sa*d[...,0]+ca*d[...,1]; return q
def hidden(eye,P,sc,slew,skip=(),t0=.12):
    """True where the segment eye -> P is blocked. Slewing bodies are handled by rotating the ray back."""
    P=np.atleast_2d(np.asarray(P,float)); out=np.zeros(len(P),bool); E0=np.asarray(eye,float)
    F={False:(E0,P),True:(rot(E0,-slew),rot(P,-slew))}
    for ob in sc:
        if ob[-1] in skip: continue
        e,p=F[bool(ob[-2])]; d=p-e; n=np.linalg.norm(d,axis=1); ta=t0/n; tb=1-.03/n
        if ob[0]=='b':
            with np.errstate(divide='ignore',invalid='ignore'):
                a=(ob[1]-e)/d; b=(ob[2]-e)/d
            lo=np.maximum(np.nanmax(np.minimum(a,b),1),ta); hi=np.minimum(np.nanmin(np.maximum(a,b),1),tb); out|=lo<hi
        else:
            u=ob[2]-ob[1]; w=e-ob[1]; A=(d*d).sum(1); B=d@u; C=u@u; D=d@w; Ee=u@w; den=A*C-B*B
            s=np.clip(np.where(den>1e-9,(B*Ee-C*D)/np.maximum(den,1e-9),0),ta,tb); t=np.clip((B*s+Ee)/C,0,1); s=np.clip((B*t-D)/A,ta,tb)
            out|=np.linalg.norm(w+s[:,None]*d-t[:,None]*u,axis=1)<ob[3]
    return out
EYES=[(0,0),(0,.1),(0,-.1),(.12,0)]                    # head movement: 0.1 m each side, 0.12 m forward lean (A)
def direct(P,pose,slew,eh=EYE_H,skip=()):
    sc=scene(pose); h=np.ones(len(P),bool); s=CAB['sip']
    for dx,dy in EYES: h&=hidden(rot(np.array([s[0]+dx,s[1]+dy,s[2]+eh]),slew),P,sc,slew,skip)
    return ~h
# cameras: name, position, pointing direction, half field of view deg, on the slewing torso?
CAMS=[]
for s,n in ((1,'L'),(-1,'R')):
    for x,k in ((2.9,'12'),(-.25,'23'),(-3.4,'34')): CAMS.append((n+k,(x,s*1.42,1.75),(0,s*.85,-.5),92,False))
    CAMS+=[(n+'F',(5.25,s*1.3,1.85),(-.1,s*.8,-.55),92,False),(n+'B',(-5.75,s*1.3,1.85),(.1,s*.8,-.55),92,False),(n+' high rear',(-4.2,s*1.08,3.3),(-.2,s*.8,-.6),92,False)]
CAMS+=[('L high',(.3,1.95,4.75),(0,.8,-.6),92,True),('R high',(.8,-1.2,3.75),(0,-.8,-.6),92,True),('rear',(-5.15,0,1.95),(-1,0,-.35),92,False),
       ('front low L',(4.75,.75,1.85),(1,-.1,-.45),92,False),('front low R',(5.10,-.75,1.25),(1,0,-.35),92,False),('tool right',(2.2,-.75,3.7),(.93,.18,.33),60,True),('tool left',(1.85,.42,4.95),(.97,-.1,.2),60,True)]
def seen_by(cam,P,pose,slew,skip=()):
    n,p,d,hf,sl=cam; p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d)
    if sl: p=rot(p,slew); d=rot(np.r_[d[:2]+AX,d[2]],slew); d[:2]-=AX
    v=P-p; ang=np.degrees(np.arccos(np.clip(v@d/np.linalg.norm(v,axis=1),-1,1))); return (ang<=hf)&(np.linalg.norm(v,axis=1)<=20)&~hidden(p,P,scene(pose,False),slew,skip)
def ring(f,n=48): a=np.linspace(0,2*math.pi,n,False); return np.vstack([np.c_[f[0]+r*np.cos(a),f[1]+r*np.sin(a),np.full(n,.01)] for r in (Rf+.12,Rf+.35)])
def run():
    O={}; feet={l['id']:l['foot'] for l in c['legs']}
    a=np.radians(np.arange(0,360,.5)); circ=np.c_[AX[0]+12*np.cos(a),12*np.sin(a),np.zeros(len(a))]
    x0,x1,y0,y1=-5-Rf-1,6.7,-3.84-1,3.84+1; per=np.vstack([np.c_[np.arange(x0,x1,.1),np.full(len(np.arange(x0,x1,.1)),y)] for y in (y0,y1)]+[np.c_[np.full(len(np.arange(y0,y1,.1)),x),np.arange(y0,y1,.1)] for x in (x0,x1)]); per=np.c_[per,np.zeros(len(per))]
    lift=lambda P,z: P+np.array([0,0,z])
    for pose,sd in (('walk',0),('high',0),('high',37.3),('high',-37.3)):
        sl=math.radians(sd); r={}
        for nm,P in (('circle_12m',circ),('perimeter_1m',per)):
            for z in (0,1.5):
                v=direct(lift(P,z),pose,sl); r[f'{nm}_direct_visible_{z}m']=round(float(v.mean()),3)
                if nm=='circle_12m' and z==1.5:
                    m=~v; best=cur=0
                    for q in np.r_[m,m]: cur=cur+1 if q else 0; best=max(best,cur)
                    r['circle_widest_masking_m']=round(min(best,len(m))*math.radians(.5)*12,2)
            cv=[seen_by(k,lift(P,1.0),pose,sl) for k in CAMS]; al=np.any(cv,0)|direct(lift(P,1.0),pose,sl); r[f'{nm}_direct_or_camera_1.0m']=round(float(al.mean()),3)
            r[f'{nm}_worst_with_one_camera_lost']=round(min(float((np.any([cv[j] for j in range(len(cv)) if j!=i],0)|direct(lift(P,1.0),pose,sl)).mean()) for i in range(len(cv))),3)
        r['foot_ring_direct']={i:round(float(direct(ring(f),pose,sl).mean()),2) for i,f in feet.items()}
        r['foot_ring_direct_small_operator']={i:round(float(direct(ring(f),pose,sl,EYE_S).mean()),2) for i,f in feet.items()}
        cc={i:[float(seen_by(k,ring(f),pose,sl).mean()) for k in CAMS] for i,f in feet.items()}
        r['foot_ring_best_camera']={i:round(max(v),2) for i,v in cc.items()}; r['foot_ring_second_camera']={i:round(sorted(v)[-2],2) for i,v in cc.items()}
        r['foot_ring_all_cameras']={i:round(float(np.any([seen_by(k,ring(f),pose,sl) for k in CAMS],0).mean()),2) for i,f in feet.items()}
        O[f'{pose}_slew{sd:+.0f}']=r
    # the cut: rear lower quadrant of the drum, and its top edge
    for pose in ('high','low'):
        t=np.array(c['tool']['cut_points'][pose]); y=np.linspace(-.42,.42,15); q={}
        for nm,P in (('rear_lower_quadrant',np.c_[np.full(15,t[0]-.32),y,np.full(15,t[2]-.32)]),('upper_edge',np.c_[np.full(15,t[0]-.1),y,np.full(15,t[2]+.44)])):
            d=direct(P,pose,0.); q[nm+'_direct']=round(float(d.mean()),2); q[nm+'_with_cameras']=round(float((d|np.any([seen_by(k,P,pose,0.) for k in CAMS],0)).mean()),2)
        e=np.array(CAB['sip'])+[0,0,EYE_H]; q['sight_line_up_deg']=round(math.degrees(math.atan2(t[2]-e[2],t[0]-e[0])),1); O['cut_'+pose]=q
    O['cameras']=[(k[0],k[1],k[2],2*k[3]) for k in CAMS]; return O
def plot():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import ListedColormap; from matplotlib.patches import Patch,Circle,Rectangle
    xs=np.arange(-12,14.01,.15); ys=np.arange(-12.5,12.51,.15); X,Y=np.meshgrid(xs,ys); P=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]
    d0=direct(P,'walk',0.); d1=direct(P+[0,0,1.5],'walk',0.); cam=np.any([seen_by(k,P+[0,0,.01],'walk',0.) for k in CAMS],0); cols=['#cce3fd','#84b9f3','#1757ac','#ec4647']
    fig,ax=plt.subplots(1,2,figsize=(11.5,5.7),sharey=True); ink='#191919'
    for a,z,t in ((ax[0],np.where(d0,0,np.where(d1,1,3)),'Operator alone'),(ax[1],np.where(d0,0,np.where(cam,2,np.where(d1,1,3))),'Operator and 19 cameras')):
        a.pcolormesh(xs,ys,z.reshape(X.shape),cmap=ListedColormap(cols),vmin=-.5,vmax=3.5,shading='nearest',rasterized=True)
        for l in c['legs']: a.add_patch(Circle(l['foot'],Rf,fc='white',ec=ink,lw=1.2)); a.text(*l['foot'],l['id'],ha='center',va='center',fontsize=7,color=ink)
        a.add_patch(Rectangle((-5,-1.3),9.6,2.6,fc='white',ec=ink,lw=1)); a.add_patch(Rectangle((.05,.45),1.7,1.4,fc='#666666',ec=ink)); a.text(.9,1.15,'cab',color='white',ha='center',va='center',fontsize=7)
        a.add_patch(Circle((1,0),12,fc='none',ec='#666666',lw=1,ls='--')); a.set(title=t,xlabel='x, m (forward to the right)',aspect='equal',xlim=(-12,14),ylim=(-12.5,12.5)); a.tick_params(colors='#666666')
        for s in a.spines.values(): s.set_visible(False)
    for k in CAMS: ax[1].plot(k[1][0],k[1][1],marker='^',ms=5,c='#f47230',mec='white',mew=.6)
    ax[0].set_ylabel('y, m')
    fig.legend(handles=[Patch(fc=cols[0],label='ground seen directly'),Patch(fc=cols[1],label='only the upper part of a 1.5 m person seen'),Patch(fc=cols[2],label='ground seen by camera only'),Patch(fc=cols[3],label='not seen'),plt.Line2D([],[],marker='^',c='#f47230',ls='',label='camera')],loc='lower center',ncol=5,frameon=False,fontsize=8.5)
    fig.suptitle('Calculated ground visibility, walking pose, 0.68 m eye height (dashed: 12 m circle). Body and arm shapes are illustrative.',fontsize=10.5,color=ink); fig.tight_layout(rect=(0,.075,1,.98)); fig.savefig(H/'visibility.png',dpi=130)
if __name__=='__main__':
    O=run(); json.dump(O,open(H/'visibility.json','w'),indent=1); plot(); print(json.dumps(O,indent=1))
