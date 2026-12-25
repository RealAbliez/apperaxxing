"""Review B, recheck 1: package G's tibia, own shell model. Axes X down, Y outboard, Z=-t. Run: python g_tibia.py size local [free|lug]"""
import sys,time; from g_fe import *; import g_loads as L
G=json.load(open(H/'g_plates.json')); T=G['TI']; PN=G['PIN']; XL,YL=1e3*G['XL'],1e3*G['YL']; U=1e5
def build(h,loc,free=False):
    P=G['tibia']; z=1e3*(T['t_in']+T['cheek']/2); rf=[((440,-227,s*z),90,loc) for s in(1,-1)]+[((640,-227,s*200),90,loc) for s in(1,-1)]+[((50,176,s*z),70,loc) for s in(1,-1)]+[((1080,-150,s*z*.9),70,loc) for s in (1,-1)]
    m=Sh(P,h,rf); R=[(m.ring((0,0,s*z),500*PN['knee']['D']),(0,0,s*z)) for s in(1,-1)]+[(m.ring((XL,YL,s*z),500*PN['kneelug']['D']),(XL,YL,s*z)) for s in(1,-1)]
    e=np.unique(m.C[[P[i]['name']=='stud plate' for i in m.PI]]); R.append((e,(1800.,0,0))); b=500*PN['knee']['sp']; c=1e3*G['EYEK']/4
    if free is True: bm=[]; bc=[(0,'T',1,3),(1,'T',1,2),(0,'R',3,3)]; cy=lambda d:[(2,'T',d,U/2),(3,'T',d,U/2)]
    else:
        bm=[dict(st=[((0,0,q),k) for q,k in((z,0),(b,None),(0,None),(-b,None),(-z,1))],D=1e3*PN['knee']['D'],d=1e3*PN['knee']['d']),dict(st=[((XL,YL,q),k) for q,k in((z,2),(c,None),(0,None),(-c,None),(-z,3))],D=1e3*PN['kneelug']['D'],d=1e3*PN['kneelug']['d'])]
        bc=[(1,'B',1,2),(3,'B',1,2),(0,'T',3,3),(0,'R',3,3)]; cy=lambda d:[(101,'B',d,U/2),(103,'B',d,U/2)]
    if free=='lug': bm=bm[:1] if bm else []; cy=lambda d:[(2,'T',d,U/2),(3,'T',d,U/2)]      # only the lug pin slides
    m.run('gt',R,bc,[[(4,'T',d,U)] for d in(1,2,3)]+[cy(1),cy(2)],bm); return m
def fac(p):
    v,w=p['v'],p['w']; d=lambda a,b,q:a*q[0]+b*q[1]; e=p['ek']; return np.stack([d(p['Fr'],p['Fz'],v),d(p['Fr'],p['Fz'],w),-p['Ft'],p['Fk']*d(*e,v),p['Fk']*d(*e,w)])/U
def skip(m): x,y,_=m.px.T; c=np.char.startswith(m.name.astype(str),'cheek'); return c&((np.hypot(x,y)<1e3*T['eye'][0])|(np.hypot(x-XL,y-YL)<1e3*T['lug'][0]))
def cases(): return {'W1':L.grid(263e3,.47),'W4':L.W4(),'W4 any direction':L.W4(own_dir=False),'W4 409 kN':L.W4(409e3),'W4D':L.grid(485e3,.384,drop=.68)}
def report(m,fac,skip,CS,name,key):
    J=H/'g_results.json'; D=json.load(open(J)) if J.exists() else {}; r=D.setdefault(name,{})[key]=dict(nodes=len(m.X),mass=round(m.mass()))
    for c,p in CS.items():
        A=fac(p) if callable(fac) else p; A=A[:,prune(A)]; t=m.table(A,skip(m),5); r[c]={str(q):v for q,v in t.items()}
        for q,v in t.items(): print(f'{c:18s} clear {q:3.1f} t:',' | '.join(f'{a:.0f}/{b:.0f} {n} {x}' for a,b,n,x,_ in v[:4]),flush=True)
    json.dump(D,open(J,'w'),indent=1)
if __name__=='__main__':
    h,l=map(float,sys.argv[1:3]); f='lug' if 'lug' in sys.argv else 'free' in sys.argv; t0=time.time(); m=build(h,l,f); print(h,l,f or 'pins',len(m.X),'nodes',round(m.mass()),'kg',round(time.time()-t0),'s'); report(m,fac,skip,cases(),'tibia',f'{h:g}/{l:g}'+(' lug pin sliding' if f=='lug' else ' free' if f else '')); print(round(time.time()-t0),'s'); m.save(f'gt_{h:g}_{l:g}'+('_lug' if f=='lug' else '_free' if f else ''))
