"""Method check of package A revision 6: rerun of A's own load vectors for the roll (feet of the roll frame, joint loads) and own reading: (mid / 650)^2 + bending / 975 <= 1. Also foot loads and joint loads together. Reads A's files, writes nothing there."""
import sys,json,numpy as np
A='/home/user/apperaxxing/mecha/phase2/A_legs_structure'; sys.path.insert(0,A); sys.argv=['calc_frame_fe.py','110']; src=open(A+'/calc_frame_fe.py').read().split('\n'); m=next(i for i,l in enumerate(src) if l.startswith("if __name__=='__main__'")); g={'__name__':'__main__','__file__':A+'/calc_frame_fe.py'}; exec(compile('\n'.join(src[:m]),'calc_frame_fe.py','exec'),g)
C,f,KM,RFX,US,INS,vec,relief,legw,cen,pn,mine=[g[k] for k in 'C f KM RFX US INS vec relief legw cen pn mine'.split()]; vm=lambda a:np.sqrt(np.maximum(.5*((a[...,0]-a[...,1])**2+a[...,1]**2+a[...,0]**2)+3*a[...,3]**2,0)); z3=np.zeros(3)
def stress(a,sg): return np.tensordot(a[0],US[0],1)+sg*np.tensordot(a[1],US[1],1)
def show(lab,S):
    mid=vm(S[:,:,1]); b=vm((S[:,:,2]-S[:,:,0])/2); u=((mid/650)**2+b/975)*mine[:,None]
    for t,k in (('outside crossing plates',INS),('all points',INS|True)): v=np.where(k,u,0); i,j=np.unravel_index(v.argmax(),v.shape); q=np.where(k&mine[:,None],mid,0); p=np.unravel_index(q.argmax(),q.shape); print(f'{lab}, {t}: section use {v[i,j]:.2f} in {pn[i]} {np.round(cen[i]).astype(int).tolist()} (mid {mid[i,j]:.0f}, bending {b[i,j]:.0f}); highest mid {q[p]:.0f} in {pn[p[0]]} {np.round(cen[p[0]]).astype(int).tolist()}; elements over 1: {int((v.max(1)>1).sum())}')
def joint(ex):
    a=vec(np.zeros((8,6)),z3,z3,(0,0,-1.),extra=ex); b=vec(legw((0,0,-9.81),(0,0,0)),z3,z3,z3); return relief([a[q]+b[q] for q in (0,1)])[0]
for lab,ex in (('joint, sideways',((0,'joint along y, even part',1.),(1,'joint along y, odd part',1.))),('joint, lengthways',((0,'joint along x',1.),))): [show(lab+f' side {sg}',stress(joint(ex),sg)) for sg in (1,-1)]
RD=json.load(open(A+'/../D_cockpit_safety/roll_frame_fe.json')); tm=(sum(i['kg'] for i in C['masses'] if i.get('slews'))*KM,[1.6,0,3.6])
for cn,q in RD.items():
    if not (isinstance(q,dict) and cn.endswith('| 107 t') and 'bML' in q.get('base_at_peak_kN',{})) or not cn.startswith(('on its','side, front','side, mid pad','pitch forw')): continue
    B=q['base_at_peak_kN']; ex=[]
    for h,x in zip('MB',RFX):
        L,R=np.array(B[f'b{h}L'],float),np.array(B[f'b{h}R'],float)*[1,-1,1]
        for k,ax in enumerate('xyz'): ex+=[(0,f'foot {x} {ax}',1.25*(L[k]+R[k])/200),(1,f'foot {x} {ax}',1.25*(L[k]-R[k])/200)]
    a=relief(vec(np.zeros((8,6)),z3,z3,z3,extra=ex),tm)[0]; S=[stress(a,s) for s in (1,-1)]; [show(cn.split(' |')[0]+f' side {s}',x) for s,x in zip((1,-1),S)]
