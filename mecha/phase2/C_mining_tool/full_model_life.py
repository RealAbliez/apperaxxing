"""Package C: check of the 50 % swing fatigue result. The life in swinglife.py amplifies the swing as one mass on one spring with a fixed base (cautious). Here the amplification of each cylinder load comes from the full
time model of limiter.py (three joints, body on its legs), at every working pose, worst force direction. Writes full_model_life_data.json. Run: python full_model_life.py (about 1 min)"""
import io,json,math,contextlib,numpy as np
from scipy.linalg import eigh
with contextlib.redirect_stdout(io.StringIO()): import limiter as L, swinglife as S
K,A,B=S.K,S.A,S.B; DR=[np.array([math.cos(x),math.sin(x)]) for x in np.radians(range(0,360,15))]; JN=('lift','stick','tilt'); O={}; KVH=(L.KLV,L.KLH)
def amp(rpm,z,kleg=1.):
    H={}; KB=L.base(kleg*KVH[0],kleg*KVH[1])
    for k in K.GP:
        Mq,g,kc,J,_,_=L.MO[k]; Kq=np.einsum('ji,j,jk->ik',g,kc,g)+KB; w2,V=eigh(Kq,Mq); C=Mq@V@np.diag(2*z*np.sqrt(w2))@V.T@Mq; Q=np.column_stack([J.T@d for d in DR]); st=np.abs(kc[:,None]*(g@np.linalg.solve(Kq,Q))).max(1)
        for n in (1,2,3): om=2*math.pi*n*rpm/60; H[k,n]=np.abs(kc[:,None]*(g@np.linalg.solve(Kq-om**2*Mq+1j*om*C,Q))).max(1)/st
    return H
def cycles(a):      # rainflow through swinglife.SP: a mode far above the swing (1e6 Hz) adds nothing, so the amplification goes in through the amplitudes
    return S.SP(1e6,1.,65,{n:round(float(x),3) for n,x in zip((1,2,3),a)})[-0 or len(K.spectrum(K.f0))-1:]
JOF={'wrist boss hole':2,'hitch forging':2,'elbow boss hole':1,'shoulder boss hole':0}      # joint whose cylinder sets the amplification
def life(sw,rpm,z,kleg=1.):
    H=amp(rpm,z,kleg); base=list(K.spectrum(K.f0,z=z)); base.pop(-3); cy={(k,j):[(r*sw*1.,n) for r,n in cycles([S.HX[n]*H[k,n][j] for n in (1,2,3)])] for k in K.GP for j in range(3)}; f=rpm/65; r={}
    sp=lambda k,j,q:[(a*q,n) for a,n in base]+[(a*q,n*f) for a,n in cy[k,j]]
    for n,s2,cat,rt,j in S.DT:
        i=JN.index(j) if j!='one' else JOF[n]; kk=s2*rt/S.M2; r[n]=3000/max(np.mean([B.damage(cat,sp(k,i,kk*x)) for x,k in zip(S.W.RP[j] if j!='one' else [1.]*len(K.GP),K.GP)]),1e-9)
    for (b,s),G in K.GRS[K.KAP].items(): w=[(.3*K.res[b,s][3],K.NW)]; r[f'{b} {s}']=3000/max(max(np.mean([B.damage(125 if (b,s)==('stick',0.) else 92,sp(k,0 if b=='boom' else 1,g[c])+w) for g,k in zip(G,K.GP)]) for c in range(4)),1e-9)
    m=min(r,key=r.get); return m,r[m],r
if __name__=='__main__':
    H=amp(65,.08); print('amplification at 65 rpm, 8 % damping, middle/worst pose; lift, stick, tilt:',{f'{n} x drum speed':[f'{np.median([H[k,n][j] for k in K.GP]):.2f}/{max(H[k,n][j] for k in K.GP):.2f}' for j in range(3)] for n in (1,2,3)})
    print('one-mass model, 3 x drum speed:',[round(1/math.hypot(1-(3.25/f)**2,2*.08*3.25/f),2) for f in sorted(K.fr[k] for k in K.GP)][::5])
    for lab,a in (('65 rpm, 50 %, damping 8 %',(.5,65,.08)),('65 rpm, 50 %, damping 5 %',(.5,65,.05)),('65 rpm, 50 %, damping 5 %, legs half as stiff',(.5,65,.05,.5)),('65 rpm, 50 %, damping 5 %, legs twice as stiff',(.5,65,.05,2.)),('55 rpm, 50 %, damping 5 %',(.5,55,.05))):
        m,v,r=life(*a); O[lab]=[m,round(v)]; print(f'  {lab:50} weakest {m}: {v:.0f} h; '+', '.join(f'{k} {x:.0f}' for k,x in sorted(r.items(),key=lambda t:t[1])[1:5]),flush=True)
    print('largest swing for 3 000 h, damping 5 %, worst of legs half, as assumed and twice as stiff:'); O['swing_limit']={}
    for rpm in (65,60,55,50,45):
        lo,hi=.1,1.
        for _ in range(6): x=(lo+hi)/2; lo,hi=(x,hi) if min(life(x,rpm,.05,q)[1] for q in (.5,1.,2.))>=3000 else (lo,x)
        O['swing_limit'][rpm]=round(lo,2); print(f'  {rpm} rpm: {lo:.0%}',flush=True)
    json.dump(O,open(A.HERE/'full_model_life_data.json','w'),indent=1)
