"""Review B, recheck 1: peaks per plate of the bay from the stored unit cases, for different assumptions on the yaw cylinders. Run: python g_post.py file"""
import sys,json,math,numpy as np; import g_loads as L,g_bay as B; from g_fe import *; from g_coxa import yawf
f=sys.argv[1]; z=np.load(SCR.parent/f'{f}.npz'); m=Sh.__new__(Sh); m.bot,m.top,m.px,m.pt,m.name,m.d=[z[k] for k in('bot','top','px','pt','name','d')]; sk=B.skip(m); J={}
def sets(p,case,mode,scale=1.):
    ang={'G':(-35,0,35),'0':(0,),'23':(-23,0,23),'35':(-35,0,35),'35 relief':(-35,-23,0,23,35)}[mode]; A=[]
    for q in ang:
        r=math.radians(q); a=B.legload(p,r)
        if mode=='G':      # cylinders parallel to y at any yaw, lever 0.32: replace the cylinder part
            a0=B.legload(p,r); f1,f2,e1,e2,E,_=yawf(p,r); g1,g2,_,_,_,_=yawf(p,0.); ny=(g1+g2)-(f1*E[0][0]+f2*E[1][0]); nx=f1*E[0][1]+f2*E[1][1]; a0[0]+=nx/2/B.U; a0[2]+=nx/2/B.U; a0[1]+=ny/2/B.U; a0[3]+=ny/2/B.U; a0[5]=0; a0[7]=0; a0[6]=-g2/B.U; a0[8]=-g1/B.U; a=a0
        if mode=='35 relief': a=a[:,yawf(p,r)[5]<=304]
        A.append(a)
    A=np.concatenate(A,1); A=A[:,prune(A,200,1500)]; leg=np.r_[A,np.zeros((15,A.shape[1]))]; g,_=B.body(case); g=g[:,prune(g,40,150)]*scale; A=A[:,prune(A,120,400)]; return leg,np.concatenate([np.r_[A,np.repeat(g[:,[j]],A.shape[1],1)] for j in range(g.shape[1])],1)
W1,W4,W4D=L.grid(263e3,.47),L.W4(),L.grid(485e3,.384,drop=.68)
for c,p,case in(('W4',W4,'W4'),('W1',W1,'W1'),('W4D',W4D,'W4')):
    for mode in(('G','35 relief') if c=='W4' else ('G',)):
        for lab,A in zip(('leg','all'),sets(p,case,mode,1.3 if c=='W4D' else 1.)):
            for q in((1.,) if lab=='leg' or c=='W1' else (1.,.5)):
                ix,mid,fc,ar=m.peak(A,(m.d>=q*m.pt)&~sk); nm=m.name[ix]; o=sorted(((round(float(mid[nm==n].max())),round(float(fc[nm==n].max())),n,[round(float(v)) for v in m.px[ix[nm==n][mid[nm==n].argmax()]]]) for n in np.unique(nm)),reverse=True); J[f'{c} {mode} {lab} {q}']=o; print(f'{c} yaw model {mode:9s} {lab:3s} clear {q}:',' | '.join(f'{a}/{b} {n} {x}' for a,b,n,x in o[:9]),flush=True)
K=H/'g_post.json'; D=json.load(open(K)) if K.exists() else {}; D[f]=J; json.dump(D,open(K,'w'),indent=1)
