"""Fixed torso: (1) gap between the moved cab with its beams and the legs beside it (hip cylinders, femur, knee) at any yaw within +/-35 deg; (2) what the operator sees when only the arm swings, against today's slewing torso.
(1) uses package G's joint points and barrel sizes, sampled bodies, not its solid check; (2) uses package D's visibility.py unchanged, with its illustrative arm shapes. Read only. Run: python ft_view.py. About 2 min. Writes results_ft_view.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; os.environ['MECHA_SCRATCH']='/tmp/claude-0/s/358939643665/scratchpad/I'; sys.dont_write_bytecode=True
import json,math,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; P=H.parent; O={}
XP=1.45; BACK,LOW=.65,.50
def legs():
    sys.path[:0]=[str(P/'G_leg_structure')]; import design as G; A=G.A; L=G.LK['hip']; Rb=L['bore']/1e3*.6; zb=sum((.108,.017,.090,.110))+L['stroke_m']+.06; HL=G.HL; B=np.array(G.BASE_H,float); e=A.EH; pts=[]
    for rch in np.arange(1.0,2.01,.1):
        for h in np.arange(.75,2.6,.1):
            d=math.hypot(rch,h-.17)
            if not .6<d<3.7: continue
            c=(4+d*d-3.24)/(4*d); 
            if abs(c)>1: continue
            al=math.atan2(-(h-.17),rch)+math.acos(c); u=np.array([math.cos(al),0,math.sin(al)]); n=np.array([-u[2],0,u[0]]); lug=u*HL; w=(lug-B); ln=np.linalg.norm(w); w=w/ln
            if not (ln>=zb-.02): continue                               # not reachable: barrel longer than the pin distance
            for t in np.linspace(0,zb,9): pts+=[(*(B+w*t+np.array([0,s*e,0])),Rb) for s in (1,-1)]
            for t in np.linspace(0,2,11): pts+=[(*(u*t+np.array([0,s*.12,0])),.27) for s in (1,-1)]
    q=np.unique(np.round(np.array(pts),2),axis=0); Z0=1.70; out={}
    boxes={'cab':((.05-BACK,1.75-BACK),(.45,1.85),(3.05-LOW,4.80-LOW)),'cab beam, front':((.875,1.075),(1.05,1.65),(2.13,2.45)),'cab beam, rear':((-.675,-.475),(1.05,1.87),(2.13,2.45))}
    if '--now' in sys.argv: boxes={'cab':((.05,1.75),(.45,1.85),(3.05,4.80))}
    for nm,(bx,by,bz) in boxes.items():
        for x0,s in ((1.33,'L2'),(-1.83,'L3')):
            best=(9,)
            for yaw in range(-35,36,5):
                a=math.radians(yaw); r=.45+q[:,0]; X=x0+r*math.sin(a)+q[:,1]*math.cos(a); Y=1.45+r*math.cos(a)-q[:,1]*math.sin(a); Z=Z0+q[:,2]
                g=np.sqrt(sum(np.maximum(np.maximum(lo-v,v-hi),0)**2 for v,(lo,hi) in ((X,bx),(Y,by),(Z,bz))))-q[:,3]; i=int(np.argmin(g)); best=min(best,(float(g[i]),yaw,[round(float(v[i]),2) for v in (X,Y,Z)]))
            out[f'{nm}, {s}']=dict(gap_m=round(best[0],2),yaw=best[1],at=best[2]); print(f'  {nm}, {s}: gap {best[0]:.2f} m at yaw {best[1]}, {best[2]}')
    print('  front cab beam 0.2 m wide, gap to L2 and L3 (m) by beam centre x and outer end y; beam z 2.13-2.45, or 2.30-2.55')
    S={}
    for z0,z1 in ((2.13,2.45),(2.30,2.55)):
        for xc in np.arange(.2,1.41,.1):
            row=[]
            for ye in (1.87,1.75,1.65,1.55):
                b=9
                for x0 in (1.33,-1.83):
                    for yaw in range(-35,36,5):
                        a=math.radians(yaw); r=.45+q[:,0]; X=x0+r*math.sin(a)+q[:,1]*math.cos(a); Y=1.45+r*math.cos(a)-q[:,1]*math.sin(a); Z=Z0+q[:,2]
                        b=min(b,float((np.sqrt(sum(np.maximum(np.maximum(lo-v,v-hi),0)**2 for v,(lo,hi) in ((X,(xc-.1,xc+.1)),(Y,(1.05,ye)),(Z,(z0,z1)))))-q[:,3]).min()))
                row.append(round(b,2))
            S[f'z {z0}-{z1}, x {xc:.1f}']=row; print('   ',f'z {z0}-{z1} x {xc:.1f}',dict(zip((1.87,1.75,1.65,1.55),row)))
    out['front beam scan, outer end y 1.87/1.75/1.65/1.55']=S
    print('  highest point of hip barrels above ground datum',round(float((q[:,2]+q[:,3]).max()+Z0),2),'m; zb',round(zb,2)); return out
def view():
    sys.path[:0]=[str(P/'D_cockpit_safety'),str(P/'common')]; import visibility as V; AR=('boom','stick','tool','drum'); sc0=V.scene; keep=dict(V.CAB); feet={l['id']:l['foot'] for l in V.c['legs']}
    a=np.radians(np.arange(0,360,1.)); R={}
    for lab,fixed in (('today, torso slews',False),('fixed torso, arm swings',True)):
        V.AX=np.array([XP if fixed else 1.,0.]) if len(V.AX)==2 else V.AX; V.CAB=dict(keep)
        if fixed: V.CAB.update(x=tuple(v-BACK for v in keep['x']),z=tuple(v-LOW for v in keep['z']),sip=(keep['sip'][0]-BACK,keep['sip'][1],keep['sip'][2]-LOW))
        ax=V.AX.copy()
        def scene(pose,direct=True):
            o=sc0(pose,direct)
            if not fixed: return o
            q=[]
            for ob in o:
                if ob[-1]=='torso': continue
                q.append(ob if ob[-1] in AR else (*ob[:-2],False,ob[-1]))
            return q+[V.box(-.69,1.22,-.30,.30,2.13,3.08,False,'torso'),V.box(-.69,1.22,-1.05,1.05,2.13,2.45,False,'torso')]
        V.scene=scene
        def seen(Pt,pose,sl,both=False):
            s=V.CAB['sip']; h=np.ones(len(Pt),bool); sc=scene(pose)
            for dx,dy in V.EYES:
                eye=np.array([s[0]+dx,s[1]+dy,s[2]+V.EYE_H]); h&=V.hidden(eye if fixed else V.rot(eye,sl),Pt,sc,sl)
            return ~h
        cams=[(k[0],tuple(np.array(k[1])-([BACK,0,LOW] if k[0] in ('L high','tool left') else 0)),k[2],k[3],k[4] if not fixed else k[0]=='tool right') for k in V.CAMS]
        for pose,dg in [('walk',0)]+[(p,d) for p in ('high','low') for d in (0,20,37,-20,-37)]:
            sl=math.radians(dg); t=np.array(V.c['tool']['cut_points'][pose if pose!='walk' else 'low'],float); circ=np.c_[1+12*np.cos(a),12*np.sin(a),np.full(len(a),1.5)]; front=np.abs((np.degrees(a)+180)%360-180)<=60; r={}; v=seen(circ,pose,sl); r['12 m circle at 1.5 m, all round']=round(float(v.mean()),2); r['12 m circle at 1.5 m, front 120 deg']=round(float(v[front].mean()),2)
            f={i:round(float(seen(V.ring(p),pose,sl).mean()),2) for i,p in feet.items()}; r['feet, direct, L1 L2 R1 R2']=[f[i] for i in ('L1','L2','R1','R2')]
            r['feet, direct or camera, worst']=round(min(float((seen(V.ring(p),pose,sl)|np.any([V.seen_by(k,V.ring(p),pose,sl) for k in cams],0)).mean()) for p in feet.values()),2)
            if pose!='walk':
                y=np.linspace(-.42,.42,15)
                for nm,dx,dz in (('drum, rear lower edge',-.32,-.32),('drum, upper edge',-.1,.44)): p=V.rot(np.c_[np.full(15,t[0]+dx),y,np.full(15,t[2]+dz)],sl); d=seen(p,pose,sl); r[nm]=round(float(d.mean()),2); r[nm+', with cameras']=round(float((d|np.any([V.seen_by(k,p,pose,sl) for k in cams],0)).mean()),2)
            R[f'{lab}: {pose}, arm at {dg:+d} deg']=r; print(f'  {lab}: {pose} {dg:+d}',r,flush=True)
    return R
if __name__=='__main__':
    print('1 gaps to the legs'); O['gaps']=legs(); [sys.modules.pop(k,None) for k in ('design','fe','loads','machine')]
    if '--gaps' in sys.argv: J=json.load(open(H/'results_ft_view.json')); J['gaps']=O['gaps']; json.dump(J,open(H/'results_ft_view.json','w'),indent=1)
    elif '--now' not in sys.argv: print('2 view (+ is to the left, the cab side)'); O['view']=view(); json.dump(O,open(H/'results_ft_view.json','w'),indent=1)
