"""Life of the pin bores (net-section stress x 3 beside the hole, class 160 / 1.35, as package C) and stress range of the pins, with the vibration model's force history of each pin side. Writes holes.json. Run: python holes.py hitch28 stick34 boom42"""
import sys,json; from dyn import *; from design import *
b,k,h=B,K,Hh; NET=dict(boom=dict(E=('elbow boss',b['el_R'],b['el_hole'],b['el_y']),S=('shoulder boss',b['sh_R']-15,b['sh_hole'],b['sh_y']),ST=('cylinder base boss',b['st_R']-10,b['st_hole'],b['st_y']),LF=('lift cross tube',b['lf_R'],b['tube'][1],(0,((b['tube'][0]-b['tube'][1])*130+2*(b['lf_R']-b['tube'][0]/2)*b['lf_t'])/1.31/(2*b['lf_R']-b['tube'][1])))),   # stub pin: outer reaction 1.31 F over half the seat, wall and collar together
 stick=dict(TL=('tail boss',k['tail_R'],k['tail_hole'],k['tail_y']),TB=('tilt base boss',k['tb_R'],k['tb_hole'],k['tb_y'])),hitch=dict(W=('wrist boss',h['wr_R'],h['wr_hole'],h['wr_y']),TR=('tilt boss',h['ti_R'],h['ti_hole'],h['ti_y'])))
def run(name,var='nominal'):
    R=C.Res(name); v=VAR[var]; hx=v.get('hx',HX); rng=np.random.default_rng(3); fi=np.nonzero(FQ<FCUT)[0]; ix={n:i for i,n in enumerate(R.names)}; o={}; reps=3000*3600/TT/len(WORK); acc={}
    for p in WORK:
        q=POSES[p]; d=Dyn(q,**v); Fi=d.force(FQ[fi]); um={s:unitmap(R,q,d,dict(S=float(s),W=float(s),E=0.)) for s in (1,-1)}
        for j,(e,sh,_) in enumerate(dirset(q[2])):
            U=um[int(sh['S'])]; X=np.zeros((len(FQ),U.shape[0]),complex); X[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*drive(rng,hx,.5)[fi,None]; Lt=np.fft.irfft(X*NT_/2,NT_,axis=0); st=U[:,:3]@e
            for key,(nm,Ro,dh,y) in NET[R.part].items():
                A=(2*Ro-dh)*(y[1]-y[0])
                for c in 'xy':
                    f=100*(Lt[:,ix[f'sym {key} {c}']]+Lt[:,ix[f'anti {key} {c}']]); s0=100*abs(st[ix[f'sym {key} {c}']]+st[ix[f'anti {key} {c}']]); s=f*1e3/A*3; D=reps*damage(s,160.,1.35,False)
                    for F,nn in ((2**.5*M1,40*3000),(1.3*M2,5*3000)): D+=nn/len(WORK)*damage(np.array([0,F*s0*1e3/A*3,0]),160.,1.35,False)
                    a=acc.setdefault((nm,c,j),[0.,0.]); a[0]+=D; a[1]=max(a[1],np.ptp(f))
    for (nm,c,j),(D,r) in acc.items():
        x=o.setdefault(nm,dict(life_h=1e9,range_kN=0)); x['life_h']=min(x['life_h'],round(3000/max(D,1e-9))); x['range_kN']=max(x['range_kN'],round(r))
    return o
if __name__=='__main__':
    O={}
    for n in sys.argv[1:]:
        for v in ('nominal','damp5'): O[f'{n} {v}']=run(n,v); print(n,v,O[f'{n} {v}'],flush=True)
    json.dump(O,open(HERE/'holes.json','w'),indent=1)
