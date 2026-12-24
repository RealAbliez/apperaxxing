"""Free bodies of the arm: pin and cylinder forces for any load on tool, stick and boom. kN, m; arrays are (r, y, z). Linear in the loads, so it also serves the vibration model."""
import json,numpy as np; import design as D; from design import *
# masses kg before growth: CAD volumes written by layout.py; first guesses until that exists
MF=HERE/'masses.json'
MASS=json.load(open(MF)) if MF.exists() else dict(boom=dict(kg=2700,cg=[1.25,0]),stick=dict(kg=1500,cg=[.3,.05]),hitch=dict(kg=620,cg=[.05,.12]),cutter=dict(kg=3650,cg=[LT-.75,EO]),lift=dict(kg=378),stickcyl=dict(kg=690),tiltcyl=dict(kg=305),hoses=dict(kg=250,cg=[1.55,.3]),guards=dict(kg=120,cg=[.5,.3]))
GROW=1.15
v3=lambda p,y=0.: np.array([p[0],y,p[1]],float)
BW=dict(W=.2358,E=.266,S=.2895); PJ=dict(W=('tilt','tool','stick'),E=('stick','stick','boom'),S=('lift','boom','torso'))
def bodies(q,g):
    """(body, mass kg, point) with each cylinder split between its two pins"""
    a=dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); at=lambda n,b:loc(*a[b],MASS[n]['cg']); m=MASS
    return [('boom',m['boom']['kg'],at('boom','boom')),('boom',m['hoses']['kg'],at('hoses','boom')),('stick',m['stick']['kg'],at('stick','stick')),('stick',m['guards']['kg'],at('guards','stick')),('tool',m['hitch']['kg'],at('hitch','tool')),('tool',m['cutter']['kg'],at('cutter','tool')),
            ('boom',m['lift']['kg'],g['lift'][1]),('boom',m['stickcyl']['kg']/2,g['stick'][0]),('stick',m['stickcyl']['kg']/2,g['stick'][1]),('stick',m['tiltcyl']['kg']/2,g['tilt'][0]),('tool',m['tiltcyl']['kg']/2,g['tilt'][1])]
def dead_loads(q,g,grow=GROW): return [(b,x,np.array([0,0,-w*grow*G])) for b,w,x in bodies(q,g)]
def solve(q,loads,g=None):
    """loads: [(body, (r,z), (Fr,Fy,Fz) may be complex)]. Returns cylinder forces (push +, total of the pair) and for each joint the force and moment that the inner body gives the outer body"""
    g=g or geo(q); o={}; ext={'tool':[],'stick':[],'boom':[]}
    for b,x,f in loads: ext[b].append((np.asarray(x,float),np.asarray(f)))
    for J in ('W','E','S'):
        k,out,inn=PJ[J]; ar,e=lever(g,k,J); L=ext[out]; c=g[J]
        M=sum((x[0]-c[0])*f[2]-(x[1]-c[1])*f[0] for x,f in L); fc=-M/ar; ev=np.array([e[0],0,e[1]]); sF=sum(f for _,f in L); R=-(sF+fc*ev)
        Mr=-sum(-(x[1]-c[1])*f[1] for x,f in L); Mz=-sum((x[0]-c[0])*f[1] for x,f in L)      # moments about r and z that the inner body gives
        o[k]=fc; b=BW[J]; dz=Mr/(2*b); dr=-Mz/(2*b)
        o[J]=dict(R=R,dP=np.array([dr,dz]),M=(Mr,Mz)); o[J+'max']=max(np.hypot(abs(R[0]/2+s*dr),abs(R[2]/2+s*dz)) for s in (1,-1)); o[k+'_e']=e
        if J!='S':      # hand over to the next body: minus the reaction, side moment carried by a y-force pair is kept as moment load
            ext[inn].append((c,-R)); ext[inn].append((g[k][0],-fc*ev))
            # side moment at the joint: represent by two equal and opposite y forces far apart, exact for the next free body
            ext[inn]+= [(c+np.array([0,1.]),np.array([0,Mr,0])),(c,np.array([0,-Mr,0])),(c+np.array([1.,0]),np.array([0,-Mz,0])),(c,np.array([0,Mz,0]))]
    return o
def dirs(n=8,m=16):
    o=[]
    for el in np.linspace(-90,90,n+1):
        for az in (np.arange(0,360,360/m) if abs(el)<89 else (0,)): a,b=rad(el),rad(az); o.append((math.cos(a)*math.cos(b),math.sin(a),math.cos(a)*math.sin(b)))
    return np.array(o)          # (r,y,z); first angle leans sideways
if __name__=='__main__':
    O={}
    for n,F in (('M1',M1),('M2',M2),('ACC',ACC)):
        w={}
        for k,q in POSES.items():
            g=geo(q)
            for e in dirs():
                o=solve(q,[('tool',g['D'],F*e)]+dead_loads(q,g),g)
                for J in 'WES': v=o[J+'max']; w[J]=max(w.get(J,(0,)),(float(v),k)); w[J+' side']=max(w.get(J+' side',(0,)),(float(abs(o[J]['R'][1])),k))
                for c in ('lift','stick','tilt'): s='push' if o[c]>0 else 'pull'; w[f'{c} {s}']=max(w.get(f'{c} {s}',(0,)),(float(abs(o[c])/CYL[c]['n']),k,round(float(bar(c,o[c])))))
        print(n,{a:(round(b[0]),*b[1:]) for a,b in w.items()}); O[n]={a:[round(b[0]),*b[1:]] for a,b in w.items()}
    # arm holding itself, walking 1.3 and lifting 1.5
    h={}
    for k,q in POSES.items():
        o=solve(q,dead_loads(q,geo(q)))
        for c in ('lift','stick','tilt'): s='push' if o[c]>0 else 'pull'; h[f'{c} {s}']=max(h.get(f'{c} {s}',(0,)),(float(bar(c,o[c])),k))
    O['hold']={a:[round(b[0],1),b[1],round(.95*RELIEF[a.split()[1]][a.split()[0]]/b[0],2)] for a,b in h.items()}; print('holding itself, bar, pose, earliest relief / need:',O['hold'])
    json.dump(O,open(HERE/'statics.json','w'),indent=1)
