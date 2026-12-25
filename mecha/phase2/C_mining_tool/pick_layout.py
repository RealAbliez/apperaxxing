"""Package C: how large can the part of the cutting force at 4 x drum speed be, from the pick layout alone? KEMROC gives the counts only (44 picks on the two side drums, 63 on the chain, sources.md S-C1); **the angles are not published, so every layout here is assumed.**
Each pick passes through the cut over one arc per turn (drum 0.85 m, web 0.40 m, feed downwards). Its force = share of blunt pick + chip thickness, along and across its path in equal parts. The swing at k x drum speed = 2 x (arc factor k) x (layout factor k), as a share of the mean, measured along the mean force.
Layout factor: 0 when the picks are spread evenly round the drum, 1 when they all sit on k straight rows. Run: python pick_layout.py. Writes pick_layout_data.json"""
import json,math,pathlib,numpy as np
R=.425; ND,NC=44,63; KS=np.arange(1,7); O={}; rng=np.random.default_rng(11); HERE=pathlib.Path(__file__).resolve().parent
def arc(web=.40,blunt=.2):
    """2 x |Fourier part k| / mean of one pick's force over a turn, along the mean force; psi from the horizontal down to where the pick leaves the face"""
    e=math.acos((R-web)/R); p=np.linspace(0,e,4001); g=blunt+np.sin(p); er=np.stack([np.cos(p),-np.sin(p)]); et=np.stack([-np.sin(p),-np.cos(p)]); F=g*(er+et); m=np.trapezoid(F,p,axis=1); s=(m/np.hypot(*m))@F
    return np.array([2*abs(np.trapezoid(s*np.exp(1j*k*p),p))/np.trapezoid(s,p) for k in KS]),math.degrees(e)
def drums(m,wrap,off,scat,lost,tol=2.):
    """layout factor of both side drums (22 picks each): m spirals, each wrapped over `wrap` deg, right drum turned by off; scat: lasting difference in force between picks (wear, line spacing); lost: picks missing"""
    c=np.zeros(len(KS),complex)
    for s in (0,1):
        n=ND//2; i=np.arange(n); a=np.radians((i%m)*360/m+(i//m)*wrap/max(1,math.ceil(n/m)-1)*1.+s*off+rng.normal(0,tol,n)); w=np.maximum(0,1+scat*rng.standard_normal(n)); c+=np.array([(w*np.exp(1j*k*a)).sum() for k in KS])
        c0=n if s==0 else c0+n
    return c/c0
def chain(L,q,var,scat,turns=30):
    """swing of the chain picks per turn of the drum: loop length L, lateral pattern repeating every q picks with force differences var; spectrum in bands of +/-0.5 around k x drum speed (rarely an exact multiple), as the amplitude of one sine of the same energy"""
    p=L/NC; w=np.tile(1+var*rng.standard_normal(q),NC//q+1)[:NC]*np.maximum(0,1+scat*rng.standard_normal(NC)); N=int(turns*math.pi*2*R/p); x=2*math.pi*np.arange(N)*p/(math.pi*2*R); W=w[np.arange(N)%NC]; f=np.arange(.5,6.5,1/turns); C=abs(np.exp(1j*np.outer(f,x))@(W-W.mean()))/W.sum()
    return np.array([math.sqrt((C[abs(f-k)<=.5]**2).sum()) for k in KS])
if __name__=='__main__':
    for w in (.30,.40,.45):
        for b in (0.,.2,1.): a,e=arc(w,b); O[f'arc factor, web {w} m, blunt share {b}']=a.round(2).tolist(); print(f'web {w} m, arc {e:.0f} deg, blunt part {b}: arc factor at 1-6 x drum speed',a.round(2))
    a4,_=arc(); sd=ND/(ND+31); print(f'share of the force on the side drums taken as {sd:.2f}: about 31 chain picks pass per turn if the chain loop is 5.4 m (assumed)')
    rows=[]
    def put(n,f):
        x=np.array([f() for _ in range(800)])*a4; r=dict(median=(100*np.median(x,0)).round(1).tolist(),one_in_ten=(100*np.percentile(x,90,0)).round(1).tolist()); O[n]=r; print(f'{n:66} % of mean at 1-6 x: median',r['median'],' 1 in 10 above',r['one_in_ten'],flush=True)
    ch=lambda q=None,v=.2,s=.1:(1-sd)*chain(rng.uniform(4.4,6.4),q or int(rng.integers(4,13)),v,s)
    both=lambda d,c:np.hypot(sd*abs(d),c)
    put('side drums, picks spread evenly, new',lambda:sd*abs(drums(1,360*21/22,rng.uniform(0,360),.1,0))); put('side drums, spread evenly, uneven wear 30 %',lambda:sd*abs(drums(1,360*21/22,rng.uniform(0,360),.3,0)))
    put('chain alone',lambda:ch())
    for m in (1,2,3,4,6): put(f'{m} spirals, wrap 60-360 deg, any offset between drums, with chain',lambda:both(drums(m,rng.uniform(60,360),rng.uniform(0,360),.2,0),ch()))
    put('4 spirals, both drums in step, wrap 60-120 deg, with chain',lambda:both(drums(4,rng.uniform(60,120),0.,.2,0),ch()))
    put('4 spirals, drums half a pitch (45 deg) apart, wrap 60-120 deg, with chain',lambda:both(drums(4,rng.uniform(60,120),45.,.2,0),ch()))
    put('4 straight rows, both drums in step (worst)',lambda:both(drums(4,0.,0.,.2,0),ch()))
    json.dump(O,open(HERE/'pick_layout_data.json','w'),indent=1)
