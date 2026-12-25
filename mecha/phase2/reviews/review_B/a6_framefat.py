"""Method check of package A revision 6: range formula of the frame fatigue (calc_frame_fe.py line 156).
Data only: A's stored unit stresses (frame110f S/A) and A's load vectors (dumped to m6/cases.npz). Own range and damage code.
Range at a face point = largest over directions of the range of the normal stress over the stance cases."""
import numpy as np
W='/tmp/claude-0/s/358939643665/scratchpad/A_legs_structure/w/fe/'; M='/tmp/claude-0/s/358939643665/scratchpad/review_B/m6/'
c=np.load(M+'cases.npz'); a=np.load(W+'frame110fS.npz'); b=np.load(W+'frame110fA.npz'); SA,SB=a['S'],b['S']; n=SA.shape[1]; pn=a['pn'][a['pl']]; cen=a['cen']; INS=c['INS']; mine=c['mine']
F=[SA[:,:,:,[0,2]][...,[0,1,3]].reshape(len(SA),-1),SB[:,:,:,[0,2]][...,[0,1,3]].reshape(len(SB),-1)]
lab={str(c[f'n{i}']):i for i in range(12)}; use=[('level gait, six feet, level ground, x 1.3',.75),('level gait, six feet, 10 deg lean, x 1.3',.20),('W1 walking, 25 deg slope at 21 deg lean, x 1.3',.05)]
an=np.radians(np.arange(0,180,15)); C2=np.stack([np.cos(an)**2,np.sin(an)**2,2*np.cos(an)*np.sin(an)],1).astype(np.float32)
NS=675000.0; print('steps per leg',NS); DA=np.zeros(n); DT=np.zeros(n); r={}
for L,w in use:
    i=lab[L]; key=c[f'k{i}']; A,B=c[f'a{i}'].astype(np.float32),c[f'b{i}'].astype(np.float32); ba=np.zeros(n); bt=np.zeros(n)
    for sg in (1,-1):
        for k in range(0,360,45):
            e=np.nonzero(key==k)[0]
            if len(e)<2: continue
            s=(A[e]@F[0]+sg*B[e]@F[1]).reshape(len(e),n,4,2,3); d=np.ptp(s,0)
            old=(np.maximum(d[...,0],d[...,1])/2+np.sqrt((abs(d[...,0]-d[...,1])/2)**2+d[...,2]**2))*INS[:,:,None]; ba=np.maximum(ba,old.max((1,2)))
            t=np.zeros((n,4,2),np.float32)
            for q in C2: t=np.maximum(t,np.ptp(s@q,0))
            bt=np.maximum(bt,(t*INS[:,:,None]).max((1,2)))
    r[L]=(ba,bt); DA+=NS*w*2*(ba*1.35/90)**3/2e6; DT+=NS*w*2*(bt*1.35/90)**3/2e6
np.savez(M+'walkfat.npz',DA=DA,DT=DT)
for nm,D in (('A formula',DA),('true largest normal-stress range',DT)):
    e=np.nonzero(mine)[0]; best={}
    for j in e: 
        if D[j]>best.get(pn[j],(0,))[0]: best[pn[j]]=(D[j],j)
    print(nm); [print(f'   {p:28s} D {d:6.2f} at {np.round(cen[j]).astype(int).tolist()} other {DA[j]:.2f}/{DT[j]:.2f} range {[ (round(float(r[L][0][j])),round(float(r[L][1][j]))) for L,_ in use]}') for p,(d,j) in sorted(best.items(),key=lambda q:-q[1][0])[:10]]
print('ratio of ranges true/A, elements with D>0.05:',np.percentile((DT/np.maximum(DA,1e-9))[(DT>.05)&mine]**(1/3),[0,10,50,90,100]).round(2),'elements over 1:',int(((DA>1)&mine).sum()),int(((DT>1)&mine).sum()))
