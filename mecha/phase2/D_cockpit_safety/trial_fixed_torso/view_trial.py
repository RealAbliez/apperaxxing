"""Trial only (fixed torso and cab, both arms on a yoke at x 1.45): what the operator and the cameras see, against today's layout. Method, eye points, head movement, measures and ground/foot points: ../visibility.py (read only).
New here: the cutting arm is package H's real outline (package C, trial_fixed_torso/geo.py: oriented boxes and cylinders) in its real poses, the drum stands at the face x 5.8 at every height, the rake arm stands in package C's parks, and the roll frames are in the picture (D-48 today, V5 in the trial).
+ swing is to the left, the cab side. Run: python view_trial.py [drum | round | options] . About 1 min a part. Writes view_trial.json"""
import os,sys,json,math,pathlib,io,contextlib,numpy as np
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('W',os.environ.get('MECHA_SCRATCH','/tmp')); sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; D=H.parent; sys.path[:0]=[str(D),str(D.parent/'common'),str(D.parent/'C_mining_tool'/'trial_fixed_torso')]
with contextlib.redirect_stdout(io.StringIO()): import geo as GEO, visibility as V
rd=math.radians; HD=GEO.H; XP=GEO.XP; CAB0=dict(V.CAB)
LAY={'today':dict(ax=1.0,back=0.,low=0.,left=0.,turns=True,rake=((2.10,-1.15),2.70,3.20,3.00),frame='D-48'),'trial':dict(ax=XP,back=.65,low=.50,left=0.,turns=False,rake=((2.10,-1.15),3.20,3.30,3.00),frame='V5')}
PARK={('today','walk'):(36,-68,4),('trial','walk'):(26,-74,8),('today','cut'):(70,-60,-20),('trial','cut'):(70,-60,-20)}
def cut_pose(z,sw,x=5.8,ax=XP):
    """H's arm with the drum at height z on the face line x, swung by sw; if the arm cannot get there, as far as it reaches. Pitch: package C's law, else the nearest pitch inside the joint limits. r from the post at x 1.45"""
    y=(x-ax)*math.tan(rd(sw)); r0=math.hypot(x-ax,y)-(XP-ax)
    for r in np.arange(r0,2.5,-.05):
        for db in sorted(np.arange(-40,41,2.5),key=abs):
            q=HD.ik(r,z,rd(GEO.A.beta(z)+db))
            if q is not None and GEO.inside(q): return q,round(float(r),2)
    return None,None
WALK=GEO.ALL['walking']
class Scene:
    def __init__(s,lay,q,sw,park,opt=None,frame=True):
        L=dict(LAY[lay],**(opt or {})); s.L=L; s.sw=rd(sw); s.ax=np.array([L['ax'],0.]); V.AX=s.ax; V.CAB=dict(x=tuple(v-L['back'] for v in CAB0['x']),y=tuple(v+L['left'] for v in CAB0['y']),z=tuple(v-L['low'] for v in CAB0['z']),sip=(CAB0['sip'][0]-L['back'],CAB0['sip'][1]+L['left'],CAB0['sip'][2]-L['low'])); s.sip=np.array(V.CAB['sip']); s.sc={}
        for direct in (True,False):
            o=[]
            for ob in V.scene('walk',direct):
                if ob[-1] in ('boom','stick','tool','drum','brace') or (ob[-1]=='torso' and not L['turns']) or (ob[-1]=='roof' and L.get('roof_window')): continue
                o.append(ob if L['turns'] or not ob[-2] else (*ob[:-2],False,ob[-1]))
            if L.get('roof_window') and direct: X,Y,Z=V.CAB['x'],V.CAB['y'],V.CAB['z']; o+=[V.box(X[0],X[1],y0,y0+.15,Z[1]-.2,Z[1],L['turns'],'roof') for y0 in (Y[0],Y[1]-.15)]+[V.box(X[1]-.12,X[1],*Y,Z[1]-.15,Z[1],L['turns'],'roof'),V.box(X[0],X[1]-.75,*Y,Z[1]-.2,Z[1],L['turns'],'roof')]       # glass over the front 0.63 m of the roof, front ring tube 150 x 120 kept (A)
            if not L['turns']: o+=[V.box(-.69,1.22,-.30,.30,2.13,3.08,False,'torso'),V.box(-.69,1.22,-1.05,1.05,2.13,2.45,False,'torso'),V.cap((1.80,-.42,3.26),(2.10,-1.15,3.26),.22,True,'yoke bracket')]
            pv,zp,l1,l2=L['rake']; q1,q2,w=[rd(v) for v in park]; e=np.array([math.cos(w),math.sin(w),0]); m=np.array([-e[1],e[0],0]); z=np.array([0,0,1.]); u=lambda a:math.cos(a)*e+math.sin(a)*z; O_=np.array([*pv,zp]); E_=O_+l1*u(q1); W_=E_+l2*u(q2)
            o+=[V.cap(O_-.3*z,O_+.4*z,.21,True,'rake'),V.cap(O_,E_,.18,True,'rake'),V.cap(E_-.65*u(q2),W_,.15,True,'rake')]+[V.cap(W_-v*z-.83*m,W_-v*z+.83*m,.07,True,'rake') for v in np.linspace(-.2,.38,6)]
            if frame: o+=[V.cap(a,b,r/1.2*1.1,False,'roll frame') for a,b,r,n in GEO.TB[L['frame']]]
            s.sc[direct]=o
        bx,cp,s.D=GEO.bodies(q); s.bx=bx[:5]+([] if L['turns'] else bx[5:]); s.cp=[V.cap((XP+a[0],y,a[1]),(XP+b[0],y,b[1]),r,True,'cylinder') for a,b,y,r in cp]+[V.cap((XP+s.D[0],-.2,s.D[1]),(XP+s.D[0],.2,s.D[1]),.42,True,'drum')]; s.q=q
    def turn(s,p,back=False): V.AX=s.ax; return V.rot(p,-s.sw if back else s.sw)
    def hidden(s,eye,P,direct,skip=()):
        V.AX=s.ax; h=V.hidden(eye,P,s.sc[direct]+s.cp,s.sw,skip); e,p=s.turn(np.asarray(eye,float),True),s.turn(P,True)
        for o,a,s0,s1,n0,n1,hw,yc in s.bx:
            c,k=math.cos(a),math.sin(a); f=lambda v:np.stack([(v[...,0]-XP-o[0])*c+(v[...,2]-o[1])*k,v[...,1]-yc,-(v[...,0]-XP-o[0])*k+(v[...,2]-o[1])*c],-1); h|=V.hidden(f(e),f(p),[('b',np.array([s0,-hw,n0]),np.array([s1,hw,n1]),False,'arm')],0.)
        return h
    def direct(s,P,skip=(),eyes=V.EYES):
        h=np.ones(len(P),bool)
        for dx,dy in eyes: e=np.array([s.sip[0]+dx,s.sip[1]+dy,s.sip[2]+V.EYE_H]); h&=s.hidden(s.turn(e) if s.L['turns'] else e,P,True,skip)
        return ~h
    def cam(s,k,P):
        n,p,d,hf,mv=k; p,d=np.array(p,float),np.array(d,float); d/=np.linalg.norm(d)
        if mv=='tool':                                                      # fixed to the hitch: position (s, y, n) and direction in the cutter's own axes
            a=s.q[2]; W=HD.geo(s.q)['W']; g=lambda v,o:np.array([o[0]+v[0]*math.cos(a)-v[2]*math.sin(a),v[1],o[1]+v[0]*math.sin(a)+v[2]*math.cos(a)]); p,d=g(p,(XP+W[0],W[1])),g(d,(0,0)); mv=True
        if mv: q=s.turn(p+d); p=s.turn(p); d=q-p
        v=P-p; n_=np.linalg.norm(v,axis=1); return (np.degrees(np.arccos(np.clip(v@d/n_,-1,1)))<=hf)&(n_<=20)&~s.hidden(p,P,False)
    def drum(s):
        """points on the drum's side facing the machine and on both end rims, 0.45 m from its axis, without those covered by the cutter's own housing (H's outline)"""
        t=np.radians(np.arange(75,286,15)); f=lambda y:np.array([(XP+s.D[0]+.45*math.cos(a),q,s.D[1]+.45*math.sin(a)) for a in t for q in y]); o,a,s0,s1,n0,n1,hw,yc=s.bx[4]
        def bare(p): dr,dz=p[:,0]-XP-o[0],p[:,2]-o[1]; S_,N=dr*math.cos(a)+dz*math.sin(a),-dr*math.sin(a)+dz*math.cos(a); return p[~((S_>s0-.03)&(S_<s1+.03)&(N>n0-.03)&(N<n1+.03)&(np.abs(p[:,1]-yc)<hw+.03))]
        return {'drum':s.turn(bare(f(np.r_[-.43,np.linspace(-.40,.40,17),.43]))),'left end':s.turn(bare(f([.43]))),'right end':s.turn(bare(f([-.43])))}
def cams(lay,extra=(),drop=()):
    b,l=(LAY[lay]['back'],LAY[lay]['low']); o=[]
    for n,p,d,hf,sl in V.CAMS:
        if n in drop: continue
        if lay=='trial' and n in ('L high','tool left'): p,sl=(p[0]-b,p[1],p[2]-l),False
        if lay=='trial' and n=='R high': sl=False
        o.append((n,p,d,hf,sl))
    return o+list(extra)
FRAME=[('frame L',(2.45,4.05,6.10),(.62,-.66,-.42),60,False),('frame R',(2.45,-4.05,6.10),(.62,.66,-.42),60,False)]         # under the front arms of the roll frame, 0.15 m behind the pads
TOOL=[('hitch L',(.30,.42,.10),(1,-.05,0),60,'tool'),('hitch R',(.30,-.42,.10),(1,.05,0),60,'tool')]
FINAL=cams('trial',FRAME)
def report(sc,cs,names=None):
    r={}; 
    for k,P in sc.drum().items():
        d=sc.direct(P); c=np.array([sc.cam(x,P) for x in cs]); n=c.sum(0); r[k]=dict(eye=round(float(d.mean()),2),cameras=round(float((n>0).mean()),2),two_cameras=round(float((n>1).mean()),2),best=sorted(((round(float(v.mean()),2),x[0]) for v,x in zip(c,cs)),reverse=True)[:3])
    return r
SW=(0,20,42,-20,-42); ZS=(.425,1.,2.,3.,4.,5.,6.)
if __name__=='__main__':
    part=sys.argv[1] if len(sys.argv)>1 else 'drum'; fn=H/'view_trial.json'; O=json.load(open(fn)) if fn.exists() else {}
    if part=='drum':
        o={}
        for lay,cs in (('today',cams('today')),('trial',cams('trial')),('trial + 2 frame cameras',cams('trial',FRAME))):
            L=lay.split()[0]; print(f'== {lay}: drum side facing the machine / left end / right end; eye | any camera | two cameras')
            for z in ZS:
                for sw in SW:
                    if L=='today' and abs(sw)>37.5: sw=math.copysign(37.3,sw)
                    q,r=cut_pose(z,sw,ax=LAY[L]['ax']); s=Scene(L,q,sw,PARK[L,'cut']); v=report(s,cs); o[f'{lay} | z {z} | swing {sw:+.0f}']=dict(r_from_post=r,**v)
                    print(f'  z {z:4} swing {sw:+4.0f} r {r}:',' / '.join(f"{x['eye']:.2f}|{x['cameras']:.2f}|{x['two_cameras']:.2f}" for x in v.values()),v['drum']['best'][:3],flush=True)
        O['drum']=o
    if part=='final':
        # drum side facing the machine: share seen by eye; by the worst set with one camera lost; both, for the filed cameras today and the trial with the two roll frame cameras. 9.4 deg is the outer strip of the normal pattern (y 0.72 at x 5.8)
        o={}
        for lay,cs in (('today',cams('today')),('trial',FINAL)):
            print('==',lay,'eye | all cameras | worst camera lost | best single camera, by swing')
            for z in ZS:
                row=[]
                for sw in (42,20,9.4,0,-9.4,-20,-42):
                    w=math.copysign(37.3,sw) if lay=='today' and abs(sw)>37.5 else sw; q,r=cut_pose(z,w,ax=LAY[lay]['ax']); sc=Scene(lay,q,w,PARK[lay,'cut']); P=sc.drum()['drum']; C=np.array([sc.cam(k,P) for k in cs]); n=C.sum(0); v=[round(float(x),2) for x in (sc.direct(P).mean(),(n>0).mean(),min(((n-c)>0).mean() for c in C),C.mean(1).max())]; o[f'{lay} | z {z} | {w:+.1f}']=v; row.append(f'{w:+.0f}: '+'|'.join(f'{x:.2f}' for x in v))
                print('  z',z,'  '.join(row),flush=True)
        # raking: blade line 0.1 m above the ground at x 5.6, cutting arm raised (H's pose 'high'), yoke turned so that the rake arm needs 7 deg of its own swing outwards
        for lay,cs in (('today',cams('today')),('trial',FINAL)):
            L=LAY[lay]; pv,zp,l1,l2=L['rake']; ax=L['ax']; print('== raking,',lay)
            for y in (3.4,2.,0.,-2.,-3.4):
                b=None
                for sw in np.arange(-42 if lay=='trial' else -40,42.1 if lay=='trial' else 40.1,.5):
                    c,k=math.cos(rd(sw)),math.sin(rd(sw)); px,py=ax+c*(5.6-ax)+k*y,-k*(5.6-ax)+c*y; w=math.degrees(math.atan2(py-pv[1],px-pv[0])); e=abs(w+7)+.001*abs(sw)
                    if b is None or e<b[0]: b=(e,sw,w,math.hypot(px-pv[0],py-pv[1]))
                _,sw,w,R=b; dz=.52-zp; d=math.hypot(R,dz); 
                if d>l1+l2-.02: print('   y',y,'out of reach'); continue
                q1=math.atan2(dz,R)+math.acos((l1*l1+d*d-l2*l2)/(2*l1*d)); q2=math.atan2(dz-l1*math.sin(q1),R-l1*math.cos(q1)); pk=(math.degrees(q1),math.degrees(q2),w); sc=Scene(lay,GEO.ALL['high'],sw,pk); m=np.array([-math.sin(rd(sw+w)),math.cos(rd(sw+w)),0]); P=np.vstack([np.array([5.6,y,h])+m*np.linspace(-.8,.8,21)[:,None] for h in (.1,.75)])-np.array([.12*math.cos(rd(sw+w)),.12*math.sin(rd(sw+w)),0]); C=np.array([sc.cam(k,P) for k in cs]); n=C.sum(0); v=[round(float(x),2) for x in (sc.direct(P).mean(),(n>0).mean(),min(((n-c)>0).mean() for c in C))]; o[f'raking {lay} | blade at y {y}']=dict(yoke_or_slew=sw,rake_swing=round(w,1),eye_all_worst=v); print('   blade y',y,'swing',sw,'rake',round(w),v)
        O['final']=o
    if part=='options':
        # what brings the drum back into direct sight: smallest swing to the right at which the eye loses it, and the share seen, for changes of the cab
        o={}
        for nm,opt in (('trial as proposed',{}),('cab 0.3 m further left',dict(left=.3)),('cab 0.6 m further left',dict(left=.6)),('cab 0.5 m higher (height as today)',dict(low=0.)),('cab 0.5 m further forward (clashes with the arm at left swings)',dict(back=.15)),('glass in the front of the roof',dict(roof_window=True)),('cab on the centre line, 1.1 m higher',dict(left=-1.15,low=-.6)),('rake arm left out',dict(rake=((2.10,-9.),3.2,3.3,3.0)))):
            t={}
            for sw in range(20,-43,-4):
                v=[]
                for z in ZS: q,r=cut_pose(z,sw); sc=Scene('trial',q,sw,PARK['trial','cut'],opt); v.append(float(sc.direct(sc.drum()['drum']).mean()))
                t[sw]=[round(x,2) for x in v]
            o[nm]=t; print(nm); [print('   swing',k,'z',dict(zip(ZS,v))) for k,v in t.items()]
        O['options']=o
    if part=='round':
        feet={l['id']:np.array(l['foot'],float) for l in V.c['legs']}; a=np.radians(np.arange(0,360,1.)); circ=np.c_[1+12*np.cos(a),12*np.sin(a),np.zeros(len(a))]; x0,x1,y0,y1=-5-V.Rf-1,6.7,-4.84,4.84; g=lambda u,v:np.arange(u,v,.2)
        per=np.vstack([np.c_[g(x0,x1),np.full(len(g(x0,x1)),y)] for y in (y0,y1)]+[np.c_[np.full(len(g(y0,y1)),x),g(y0,y1)] for x in (x0,x1)]); per=np.c_[per,np.zeros(len(per))]; X,Y=np.meshgrid(np.arange(5.,13,.3),np.arange(-6,6.1,.3)); fr=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]; up=lambda P,z:P+np.array([0,0,z]); o={}
        SETS=(('today',cams('today')),('trial',cams('trial')),('trial, final cameras',FINAL))
        for lay,cs in SETS:
            L=lay.split(',')[0]
            for nm,z,sw in (('walk',None,0),('cut',6.,0),('cut',6.,20),('cut',6.,42),('cut',6.,-20),('cut',6.,-42),('cut',.425,0),('cut',.425,42),('cut',.425,-42)):
                if L=='today' and abs(sw)>37.5: sw=math.copysign(37.3,sw)
                q=WALK if z is None else cut_pose(z,sw,ax=LAY[L]['ax'])[0]; sc=Scene(L,q,sw,PARK[L,nm]); r={}
                r['eye: ground 12 m']=sc.direct(circ).mean(); v=sc.direct(up(circ,1.5)); r['eye: person 1.5 m at 12 m']=v.mean(); m=np.r_[~v,~v]; b=c=0
                for k in m: c=c+1 if k else 0; b=max(b,c)
                r['widest blind strip at 12 m, m']=min(b,360)*rd(1)*12; r['eye: ground ahead']=sc.direct(fr).mean(); r['eye: person ahead']=sc.direct(up(fr,1.5)).mean()
                for t,P in (('12 m',up(circ,1.)),('1 m from the machine',up(per,1.)),('ground ahead',up(fr,.01))):
                    d=sc.direct(P); C=np.array([sc.cam(k,P) for k in cs]); n=C.sum(0); r[f'eye or camera: {t}']=(d|(n>0)).mean(); r[f'same, worst camera lost: {t}']=min((d|((n-C[i])>0)).mean() for i in range(len(cs)))
                F=[(V.ring(p)) for p in feet.values()]; r['feet, eye: '+' '.join(feet)]=[round(float(sc.direct(P).mean()),2) for P in F]; CF=[np.array([sc.cam(k,P) for k in cs]) for P in F]; r['feet, all cameras, worst foot']=min(c.any(0).mean() for c in CF); r['feet, second-best camera, worst foot']=min(sorted(c.mean(1))[-2] for c in CF)
                r={k:(round(float(v),3) if not isinstance(v,list) else v) for k,v in r.items()}; o[f'{lay} | {nm} z {z} swing {sw:+.0f}']=r; print(f'{lay} | {nm} z {z} swing {sw:+.0f}',list(r.values()),flush=True)
        print(list(r)); O['round']=o
    fn.write_text(json.dumps(O,indent=1,default=float))
