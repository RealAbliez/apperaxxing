"""Review E, Recheck 2. usage: check_rc6.py part. Parts: spool (one cylinder of the landing foot at full speed, knee bore filling from the prefill ring; motion trip alone or 105 ms; set B late), yaw (yaw pressure with six feet left on 25 deg), rubble (does the count of 3 mm refuse correct landings on soft ground; own leg geometry). Writes rc6_<part>.json"""
import sys,json; from check_rc5 import *
part=sys.argv[1]
if part=='spool':
    for m,d in ((80000.,0),(80000.,10),(76500.,10),(80000.,25)):
        k=KND(d); tr=trips(k)
        for pre in (0.,.5,.9,1.):
            CS=P(d,m,pre,'landed')
            for nm,kw in (('node lies, load trip only',dict(trip=tr)),('node reports, 105 ms',dict(trip=tr,tforce=.105))):
                w=(0,);pk=0;n=ov=0
                for c in CS:
                    for j in np.where(c['landed']>0)[0]:
                        for a in range(3):
                            for v in (1.,-1.):
                                x=np.zeros((c['n'],3)); x[j,a]=v; r=run(c,x,k,lim=lim(k),rule=(0.,1e9,0.,KNF),**kw); n+=1; s=float(r[3].max()); pk=max(pk,float(r[2].max())); ov+=s>373 or r[2].max()>463
                                if s>w[0]: w=(round(s),round(float(r[2].max())),'hip knee yaw'.split()[a],v,c['nm'],c['az'],c['up'],round(float(r[0]),3),int(r[1]))
                O[f'{d} {m} {pre} {nm}']=dict(worst=w,peak=pk,runs=n,over=ov); print(f'one spool of the landing foot, {d} deg, {m/1e3:g} t, foot at {pre*100:.0f} %, {nm}: {w[0]}/{pk:.0f}, over {ov} of {n}; {w}',flush=True)
        search(f'set B, landing foot at 90 %, knee from the ring, {d} deg, {m/1e3:g} t',P(d,m,.9,'landed'),k,5.,mask=B_,lim=lim(k),tforce=.075,rule=(0.,1e9,0.,KNF))
if part=='yaw':
    for m in (76500.,78000.,80000.):
        W=m*G/1e3; w=(0,); wn=0; n=0; F2=0
        for sh in (.26,.34):
            for nm,g,a,b,s,h in gaits(25,range(0,360,15),sh)+[('curve',Gait(W1,.6,turn=3.,deg=25,az=a,sig=SIG8,shift=sh,lev=4.),8,16,0,0.) for a in range(0,360,15)]:
                for t,up,la in g.events(a,b):
                    if not up: continue
                    p=ankle(g.pose(t,up),h); F,c,R=p['F'],p['c'],p['R']; N7=share(F,c,W)
                    for q in range(len(F)):
                        K_=np.delete(F,q,0); ids=[x for x in range(len(F)) if x!=q]; ug=np.array([math.cos(math.radians(g.az)),math.sin(math.radians(g.az))])
                        for d in (-ug,ug,np.array([-ug[1],ug[0]]),np.array([ug[1],-ug[0]])):
                            N=share(K_,np.r_[c[:2]+.05*(c[2]-K_[:,2].mean())*d,c[2]],W)
                            if N is None: continue
                            for i,x in enumerate(ids):
                                j0,_,rho,t_,e=legkin(p['B'][x],p['ids'][x]); ya=math.radians(legpose(p['B'][x],p['ids'][x])[0]); f=N[i]*np.r_[-.05*d,1.]*1e3; pr=abs(f@(R@j0[:,2]))/(AY*math.cos(ya))/1e5; n+=1
                                if pr>w[0]: w=(round(float(pr)),nm,g.az,sh,round(t,2),'+'.join(up)+' up, lose '+IDS[p['ids'][q]],IDS[p['ids'][x]],round(float(N[i])),round(math.degrees(ya),1),round(rho,2))
        O[f'{m/1e3:g} t']=w; print(f'{m/1e3:g} t, {n} cases, relief 304: highest yaw pressure {w}; per cent spare {100*(304/w[0]-1):.1f}',flush=True)
if part=='rubble':
    rg=np.random.default_rng(4); CS=[c for c in P(25,80000.) if not c['la']] ; CL=[c for c in P(10,80000.) if not c['la']]
    for d,CC,T0_ in ((25,CS,.60),(10,CL,.53)):
        for sg in (.1,.3,.5):
            H=[]
            for _ in range(3000):
                c=CC[rg.integers(len(CC))]; n=c['n']; e=np.radians(rg.normal(0,sg*math.sqrt(2),(n,3))); V=[]
                for j in range(n):
                    r_=c['F'][j]-(c['c']); U=c['R'][:,2]; T_=c['T'][j]; ax=T_; hip=np.cross(ax,c['R'][:,2])      # set and gait computer disagree on the leg: foot speed turned by the angle errors
                    v=-c['v0'][:3]-np.cross(c['v0'][3:],c['rf'][j]); th=e[j,0]+e[j,1]; V.append(v+np.cross(U,v)*e[j,2]+np.cross(ax,v)*th)
                V=np.array(V); A=np.zeros((3*n,6))
                for j in range(n): x,y,z=c['rf'][j]; A[3*j:3*j+3]=[[-1,0,0,0,-z,y],[0,-1,0,z,0,-x],[0,0,-1,-y,x,0]]
                s=np.linalg.lstsq(A,V.ravel(),rcond=None)[0]; r=(V.ravel()-A@s).reshape(n,3); r-=np.outer(r@c['nn'],c['nn']); H.append(np.linalg.norm(r,axis=1).max()*1e3)
            H=np.array(H); O[f'{d} deg {sg}']=q=dict(mm_s=[round(float(np.quantile(H,x)),1) for x in (.5,.99)],**{f'over 3 mm in {T} s':round(float((H*T>3).mean()),4) for T in (T0_,.75,1.0,1.5,2.)}); print(d,'deg, angle error',sg,q,flush=True)
json.dump(O,open(HERE/f'rc6_{part}.json','w'),indent=1,default=float)
