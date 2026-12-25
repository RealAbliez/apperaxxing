"""Method check of package A revision 6: W4 with package G's pose loads. Rerun of A's load vectors; own question: do the other feet have to pull on the ground to keep the balance, and what is left when such cases are dropped?"""
import sys,numpy as np
A='/home/user/apperaxxing/mecha/phase2/A_legs_structure'; sys.path.insert(0,A); sys.argv=['calc_frame_fe.py','110']; L=open(A+'/calc_frame_fe.py').read().split('\n'); cut=next(i for i,l in enumerate(L) if l.startswith("    for lab,F0 in (('M2 stall'")); g={'__name__':'__main__','__file__':A+'/calc_frame_fe.py'}
s='\n'.join(L[:cut]).replace("POSE_N.append((k+d)[:,2].min())","POSE_N.append(((k+d)[:,2].min(),i,(k+d)[i,2],np.hypot(*(k+d)[:,:2].T),(k+d)[:,2],np.hypot(*(k)[:,:2].T),k[:,2]))").replace("min(POSE_N)/1e3","min(q[0] for q in POSE_N)/1e3"); exec(compile(s,'c','exec'),g)
N=g['POSE_N']; cs=g['CASE']["W4 with package G's pose loads, 373 kN on a foot"]; v=np.array([q[0] for q in N]); print('cases',len(v),'; with a foot pulling on the ground:',int((v<-1e3).sum()),'; pulling more than 50 kN:',int((v<-5e4).sum()))
fr=np.array([max((h[j]/max(z[j],1.)) if z[j]>2e4 else 0 for j in range(8) if j!=q[1]) for q in N for h,z in [(q[3],q[4])]]); print('largest push / vertical at another standing foot: median',np.median(fr).round(2),'; over 0.7:',int((fr>.7).sum()))
US=[u[...,[0,1,3]][:,:,:,1].reshape(len(u),-1) for u in g['US']]; n=len(g['cen']); pn,cen,mine,INS=g['pn'],g['cen'],g['mine'],g['INS']; good=v>=0
vm=lambda s:np.sqrt(s[...,0]**2-s[...,0]*s[...,1]+s[...,1]**2+3*s[...,2]**2); out={}
for lab,m in (('all',v>-1e9),('no foot pulling',v>=0),('no foot pulling, other feet push under 0.7 of their load',(v>=0)&(fr<.7))):
    c=[cs[i] for i in np.nonzero(m)[0]]; best=np.zeros(n)
    for sg in (1,-1):
        for i in range(0,len(c),60): q=c[i:i+60]; best=np.maximum(best,(vm((np.array([a[0] for a in q],np.float32)@US[0]+sg*np.array([a[1] for a in q],np.float32)@US[1]).reshape(len(q),n,4,3))*INS).max((0,2)))
    out[lab]=best; print(lab,len(c),'cases:',' | '.join(f'{p} {best[(pn==p)].max():.0f}' for p in ('bulkhead 3.40 inner','bottom deck','top deck','side web','hoop to ring zone')))
