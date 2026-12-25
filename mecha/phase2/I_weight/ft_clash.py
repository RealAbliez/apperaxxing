"""Fixed torso: smallest gap between the swung cutting arm and the tubes of roll frame V5, and package D's present frame for comparison. Sampled bodies from ft_arm.py, tubes as straight cylinders. Read only outside this folder. Run: python ft_clash.py. Writes results_ft_clash.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,math,pathlib,numpy as np; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import ft_arm as FA; A,D=FA.A,FA.D; fn=H/'results_ft_clash.json'
import ft_roll as FR; O={}; rad=math.radians
def tubes(sec,zt): FR.F.ZT=zt; N,M=FR._dm(sec); return [(m[0]+'-'+m[1],np.array(N[m[0]],float),np.array(N[m[1]],float),sec[m[2]][0]/2e3) for m in M]
def seg(p,a,b): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1)
zt0=FR.F.ZT; V5=tubes(FR.VAR['V5'][1],FR.VAR['V5'][0]['zt']); FA.setx(1.45)
P=dict(D.POSES); 
for z in (.425,1.,2.,3.,4.5,6.):
    q=A.ik(5.8-1.45,z)
    if q is not None and FA.inside(q): P[f'cutting at x 5.8, z {z}']=q
for s in (0,10,20,30,40):
    b=(9,)
    for n,q in P.items():
        for sg in (1,-1):
            for p,h in FA.bodies(tuple(q),rad(sg*s),1.45):
                for m,a,c,r in V5:
                    g=float(seg(np.asarray(p,float).reshape(-1,3),a,c).min())-h-r
                    if g<b[0]: b=(round(g,2),n,m,sg*s)
    O[f'swing {s}']=b; print(s,b,flush=True)
fn.write_text(json.dumps(O,indent=1,default=str))
# ---- the rake arm, which used to slew with the cutting arm and now stands still on the torso. Positions as in package D's visibility.py: upright 70/-60, travel 36/-68; swing sideways on its own post, + is towards the cutting arm
R={}; 
def rake(b,st,sw):
    q1,q2,s=map(rad,(b,st,sw)); e=np.array([math.cos(s),math.sin(s),0]); z=np.array([0,0,1.]); u=lambda a:math.cos(a)*e+math.sin(a)*z; m=np.array([-e[1],e[0],0]); p0=np.array([2.10,-1.15,2.70]); E=p0+3.2*u(q1); W=E+3.0*u(q2)
    return [('boom',p0,E,.18),('stick',E-.65*u(q2),W,.15),('rake',W-.83*m,W+.83*m,.25)]
for nm,b,st,sws in (('upright',70,-60,(0,-20,-40,-60,-80)),('travel',36,-68,(4,-20,-40,-60,-80)),('reaching low',10,-50,(0,-40,-80))):
    for sw in sws:
        T=rake(b,st,sw); ok=[]
        for s in range(40,-41,-5):
            g=min((float(seg(np.asarray(p,float).reshape(-1,3),a,c).min())-h-r,n,m) for n,q in P.items() for p,h in FA.bodies(tuple(q),rad(s),1.45) for m,a,c,r in T); ok.append((s,round(g[0],2),g[1],g[2]))
        lim=next((s for s,g,_,_ in ok if g<.10),None); R[f'{nm}, rake arm swung {sw}']=dict(first_swing_under_0p10_m=lim,at_minus_10=[o for o in ok if o[0]==-10][0],at_minus_40=ok[-1]); print(nm,sw,'gap under 0.10 m from swing',lim,'| -10:',[o for o in ok if o[0]==-10][0],'| -40:',ok[-1],flush=True)
O['rake arm']=R; fn.write_text(json.dumps(O,indent=1,default=str))
