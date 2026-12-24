"""package E's own sf02b.py (path given first), its own fault set, a deeper search: screen every pose, then many restarts on the worst poses. args: path, set (level|slope), seconds"""
import sys,os,time; p=sys.argv[1]; sys.path.insert(0,p); os.chdir(p); a=sys.argv[2:]; sys.argv=['sf02b.py']
import numpy as np, sf02b as E
E.G.LEV=E.rd(25-E.TRIP); kind=a[0]; SEC=float(a[1]); D_=dict(chA=.084,sm=70.); L2,S2=E.side()
CS,d=((E.LV+L2),dict(E.LEVEL,**D_)) if kind=='level' else ((E.SL+S2),dict(E.SLOPE,**D_)); rg=np.random.default_rng(99); KL=21.8e3
def ev(c,md,y): r=E.run(c,md,y,d,KL,.7); return r[3].max(),r[2].max(),r
def climb(c,md,y,passes):
    b=ev(c,md,y)
    for _ in range(passes):
        ok=False
        for j in rg.permutation(len(md)):
            for m_ in range(3):
                for yy in (-1,0,1):
                    if md[j]==m_ and y[j]==yy: continue
                    m2=md.copy(); y2=y.copy(); m2[j]=m_; y2[j]=yy; e=ev(c,m2,y2)
                    if e[0]>b[0]+.05: b=e; md,y=m2,y2; ok=True
        if not ok: break
    return b,md,y
def rnd(n): w=rg.random(n)<rg.uniform(.2,1); return np.where(w,rg.integers(1,3,n),0),np.where(w,rg.integers(-1,2,n),0)*(rg.random()<.6)
t0=time.time(); R=[]
for i,c in enumerate(CS): R.append((max((climb(c,*rnd(len(c['N0'])),1) for _ in range(1)),key=lambda b:b[0][0]),i))
R.sort(key=lambda r:-r[0][0][0]); print(kind,len(CS),'poses screened',round(time.time()-t0),'s; best',[round(r[0][0][0]) for r in R[:8]],flush=True); best=R[0][0]; bi=R[0][1]; pk=max(r[0][0][1] for r in R); k=0
while time.time()-t0<SEC:
    i=R[k%25][1]; k+=1; b=climb(CS[i],*rnd(len(CS[i]['N0'])),4); pk=max(pk,b[0][1])
    if b[0][0]>best[0][0]: best=b; bi=i
print(kind,'deep: settled',round(best[0][0],1),'peak seen',round(pk,1),'pose',CS[bi]['nm'],CS[bi]['t'],'modes',best[1],best[2],'restarts',k,'trip ms',best[0][2][0]*1e3,'why',best[0][2][1],'settled per foot',np.round(best[0][2][3]).tolist(),'sum',round(best[0][2][3].sum()),'weight',round(E.W))
