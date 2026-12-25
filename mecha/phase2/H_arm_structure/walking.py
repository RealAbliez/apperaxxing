"""Damage from walking, to be added to cutting (INTERFACES P2-3.14): dead load of the arm times 0.7 to 1.3 (the 1.3 dynamic factor of case W1, taken for every step), 8 x 0.68 million steps (A-LIFE-1), in the walking pose and with the arm in every other pose as a check. Range = 0.6 x von Mises surface stress, class of the place / 1.35. Writes walking.json. Run: python walking.py tag"""
import sys,json; from design import *; import solid as S,combine as C
N=8*.68e6; O={}; S.WELD=100.
for p in ('boom','stick','hitch'):
    R=S.Sol(p,sys.argv[1]); w=C.Sweep(R,shares=(dict(S=0.,W=0.,E=0.),)); c=np.minimum(S.classes(R),160.)/1.35
    for nm,ks in (('walking pose',['walking']),('every pose',list(POSES))):
        r=max(((lambda s:.6*np.sqrt(((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)/2+3*(s[:,3:]**2).sum(1)))(np.einsum('u,unk->nk',w.M[w.key.index(k)][:,3],R.S)) for k in ks),key=lambda x:(x/c).max())
        D=.737*c; d=np.where(r>D,N*(r/c)**3/2e6,np.where(r>.549*D,N*(r/D)**5/5e6,0)); i=int((r/c).argmax()); O[f'{p}, {nm}']=dict(range_MPa=round(float(r[i]),1),cls=round(float(c[i]*1.35)),share_of_cut_off=round(float((r/(.549*D)).max()),2),damage=round(float(d.max()),4),at=np.round(R.X[i][[0,2,1]]).tolist()); print(p,nm,O[f'{p}, {nm}'],flush=True)
json.dump(O,open(HERE/'walking.json','w'),indent=1)
