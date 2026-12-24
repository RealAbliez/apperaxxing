"""Pins, eyes and bushes of the parts in this package, by formula (the shell models leave the eyes out). Eye: tension across the pin with the peak at the bore from Peterson-type curve K = 1.9 + 0.6 (hole / width) on the net section, fatigue on that peak; W4D: net section and bearing.
Pins: beam in double shear with the real spans, von Mises. Run: python eyes.py"""
import json; from design import *; import loads as lo
AR=lo.AR; PI=math.pi; R=[]
CS=lo.cases(); mx=lambda v:float(np.abs(v).max())
def forces(c):
    p=CS[c]; F=p['hippin']; M=p['Mlat_hip']; a=A.PIN['hip']['cheek'] if 0 else 2*(CO['cheek_t']+.012); c1=np.linalg.norm(np.stack([F[:,0]/2-M[:,2]/a,F[:,2]/2+M[:,0]/a],1),axis=1); c2=np.linalg.norm(np.stack([F[:,0]/2+M[:,2]/a,F[:,2]/2-M[:,0]/a],1),axis=1)
    K=p['kneepin']; Mk=p['Mlat_knee']; b=2*(TI['t_in']+.008); u,n=p['u'],p['n']; d=lambda x,y:(x*y).sum(1); k1=np.hypot(d(K,u)/2-d(Mk,n)/b,d(K,n)/2+d(Mk,u)/b); k2=np.hypot(d(K,u)/2+d(Mk,n)/b,d(K,n)/2-d(Mk,u)/b)
    zk=CO['zking']; from_=p['foot'][:,0]+CX; Mr=-p['foot'][:,2]*p['F'][:,1]; Mt=p['foot'][:,2]*p['F'][:,0]-from_*p['F'][:,2]; kp=np.maximum(np.hypot(p['F'][:,0]/2+Mt/2/zk,p['F'][:,1]/2-Mr/2/zk),np.hypot(p['F'][:,0]/2-Mt/2/zk,p['F'][:,1]/2+Mr/2/zk)); q=mx(from_*p['F'][:,1])/LKY; Ab=AR(LK['yaw']['bore']/1e3); An=Ab-AR(LK['yaw']['rod']/1e3)
    return dict(hip=max(mx(c1),mx(c2)),knee=max(mx(k1),mx(k2)),hipbase=mx(p['Fh'])/2,kneecyl=mx(p['Fk']),king=mx(kp),yaw=q*Ab/(Ab+An))
def eye(name,F,Rr,D,t,lim=None):
    """F in N on one eye of radius Rr, bore D, thickness t (m)"""
    net=F/((2*Rr-D)*t)/1e6; k=1.9+.6*D/(2*Rr); return dict(name=name,net=net,peak=k*net,bearing=F/(D*t)/1e6)
def pin(F,q,a,span=None):
    """bending moment F/2 x a for each end; section od, id"""
    D,d=q['D'],q['d']; W=PI/32*(D**4-d**4)/D; Ar=AR(D)-AR(d); s=F/2*a/W; tau=F/2/Ar; return math.sqrt(s*s+3*tau*tau)/1e6
if __name__=='__main__':
    P=A.PIN; out={}; FF={c:forces(c) for c in ('W1','W4','W4D')}; print('largest force on one eye or pin, kN:'); [print(' ',c,{k:round(v/1e3) for k,v in q.items()}) for c,q in FF.items()]
    E=[('coxa hip eye','hip',1.,CO['eye'][0],P['hip']['D'],CO['eye'][1]),('coxa lug eye of the hip cylinder (cheek side)','hipbase',.5,CO['base'][0],P['hipbase']['D'],CO['base'][1]),('tibia knee eye','knee',1.,TI['eye'][0],P['knee']['D'],TI['eye'][1]),('tibia lug of the knee cylinder','kneecyl',.5,TI['lug'][0],P['kneelug']['D'],TI['lug'][1]),
       ('femur bracket of the knee cylinder','kneecyl',.5,FE['eye'],P['kneebase']['D'],FE['eyet']),('bracket housings, both plates','king',1.,BY['eyer'],2*BY['eye'],2*BY['eyet']),('yaw tray lug, one of two','yaw',.5,BY['lugr'],.090,BY['lugt']),('coxa yaw arm eye, one of two','yaw',.5,CO['yarm_r'],P['yawarm']['D'],CO['yarm_t'])]
    print('eyes, MPa: net section, peak at the bore, bearing')
    for n,k,s,Rr,D,t in E:
        r={c:eye(n,FF[c][k]*s,Rr,D,t) for c in FF}; ok=r['W4']['net']<=180 and r['W4D']['net']<=537 and r['W4D']['bearing']<=1.5*650/1.21; out[n]=dict(radius=Rr,bore=D,thickness=t,**{c:{q:round(v,1) for q,v in r[c].items() if q!='name'} for c in r},ok=bool(ok)); print(f"  {n:48s}"+' | '.join(f"{c} {r[c]['net']:4.0f} {r[c]['peak']:4.0f} {r[c]['bearing']:4.0f}" for c in r),'OK' if ok else 'FAIL')
    # pins: arm from the middle of the eye to the middle of the inner reaction
    ek=A.EYEK; eh=A.EYE; T=[('hip pin','hip',2.,P['hip'],CO['cheek_t']+.012-P['hip']['sp']/2),('knee pin','knee',2.,P['knee'],TI['t_in']+.008-P['knee']['sp']/2),('hip-cylinder base pin','hipbase',1.,P['hipbase'],(CO['web_t']-CO['cheek_t']+.020)/2-eh/4),('knee-cylinder base pin','kneecyl',1.,P['kneebase'],.175-ek/4),('knee-cylinder lug pin','kneecyl',1.,P['kneelug'],TI['t_in']+TI['cheek']/2-ek/4),('yaw arm pin','yaw',1.,P['yawarm'],CO['yarm_z']-.025),
       ('kingpin in the king tube','king',2.,P['king'],CO['zking']-CO['zd']-.0)]
    print('pins, von Mises MPa (yield 800; limits 400 in W1, 533 in W4, 661 in W4D)')
    for n,k,s,q,a in T: v={c:pin(FF[c][k]*s,q,a) for c in FF}; ok=v['W1']<=400 and v['W4']<=533 and v['W4D']<=661; out[n]=dict(od=q['D'],id=q['d'],arm=round(a,4),**{c:round(x) for c,x in v.items()},ok=bool(ok)); print(f"  {n:30s} arm {1e3*a:4.0f} mm "+' '.join(f'{c} {x:4.0f}' for c,x in v.items()),'OK' if ok else 'FAIL')
    kb=FF['W4']['king']/(P['king']['D']*P['king']['Lb'])/1e6; hb=max(mx(np.linalg.norm(CS['W4']['hippin'],axis=1))/2+mx(CS['W4']['Mlat_hip'][:,[0,2]])/P['hip']['sp'],0)/(P['hip']['D']*P['hip']['Lb'])/1e6; print(f'kingpin bush pressure W4 {kb:.0f} MPa, W1 {kb*FF["W1"]["king"]/FF["W4"]["king"]:.0f}, W4D {kb*FF["W4D"]["king"]/FF["W4"]["king"]:.0f}'); out['kingpin bush pressure']={c:round(FF[c]['king']/(P['king']['D']*P['king']['Lb'])/1e6) for c in FF}
    # fatigue at the bore, peak stress, on the spectrum; the force turns with the pose, so eight points round the bore are followed
    from report_fe import spectrum_blocks,dam
    def comp(p):
        F=p['hippin']; M=p['Mlat_hip']; a=2*(CO['cheek_t']+.012); K=p['kneepin']; Mk=p['Mlat_knee']; b=2*(TI['t_in']+.008); v=p['v']; w=np.stack([-v[:,2],0*v[:,0],v[:,0]],1); u,n=p['u'],p['n']; d=lambda x,y:(x*y).sum(1); zk=CO['zking']; f=p['foot']; Q=p['F']; Mr=-f[:,2]*Q[:,1]; Mt=f[:,2]*Q[:,0]-(f[:,0]+CX)*Q[:,2]; e=p['Fk'][:,None]*p['ek']; h=p['Fh'][:,None]*p['eh']/2; T=(f[:,0]+CX)*Q[:,1]/LKY/2
        return np.stack([F[:,0]/2-M[:,2]/a,F[:,2]/2+M[:,0]/a, d(K,v)/2+d(Mk,w)/b,d(K,w)/2-d(Mk,v)/b, h[:,0],h[:,2], d(e,v),d(e,w), d(e,u),d(e,n), Q[:,0]/2+Mt/2/zk,Q[:,1]/2-Mr/2/zk, T,0*T])
    B,cut,sp=spectrum_blocks(comp); th=np.arange(8)*PI/4; ix={'hip':0,'knee':2,'hipbase':4,'kneecyl':6,'king':10,'yaw':12}
    print('fatigue at the bore, class 160 on the peak stress (machined, no weld), 5 000 h')
    for n,k,s,Rr,D,t in E:
        g=eye(n,s,Rr,D,t)['peak']; j=ix[k]+(2 if n.startswith('femur bracket') else 0); Dm={}
        for l,nn,a_ in B:
            q=np.maximum(np.outer(np.cos(th),a_[j])+np.outer(np.sin(th),a_[j+1]),0)*g; r=np.ptp(q,1); x=Dm.setdefault(l,np.zeros(8))
            for kk,wk in sp.K3: x+=dam(160,r*kk,nn*wk,1e3*t)
        dm=float(max(v.max() for v in Dm.values())); out[n].update(fatigue_damage=round(dm,2),life_h=round(5000/max(dm,1e-6))); print(f'  {n:48s} damage {dm:.2f}, life {5000/max(dm,1e-6):.0f} h')
    json.dump(dict(forces_kN={c:{k:round(v/1e3) for k,v in q.items()} for c,q in FF.items()},checks=out),open(HERE/'results_eyes.json','w'),indent=1)
