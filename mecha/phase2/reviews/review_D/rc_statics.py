"""Review D, recheck 1: own statics of package H's arm. Geometry and masses are typed in from H's report, design.py and masses.json (the design under review); poses.json is read as input. No project module is imported.
Arm plane r,z (m), y to the left, kN. Each joint: moment balance of everything outboard, side moments carried by a couple on the two side bearings."""
import math,json,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; PH=H.parents[1]/'H_arm_structure'
S=np.array([.90,3.00]); L1,L2,LT,EO=2.65,1.15,2.025,.10; G=9.81e-3; GROW=1.15; AX=1.0
u=lambda a:np.array([math.cos(a),math.sin(a)]); n=lambda a:np.array([-math.sin(a),math.cos(a)]); loc=lambda o,a,p:o+p[0]*u(a)+p[1]*n(a); P=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
CY=dict(lift=(2,.200,.140),stick=(1,.260,.180),tilt=(1,.240,.140)); AB=lambda k:CY[k][0]*math.pi/4*CY[k][1]**2; AR=lambda k:CY[k][0]*math.pi/4*(CY[k][1]**2-CY[k][2]**2)
bar=lambda k,f:np.where(f>0,f/AB(k),-f/AR(k))/100
M1,M2=150/(math.pi*.85*65/60)*1.25*2**.5,80*1.25*2**.5
cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
def geo(q):
    a1,a2,a3=q; E=S+L1*u(a1); W=E+L2*u(a2)
    return dict(S=S,E=E,W=W,D=loc(W,a3,(LT,EO)),lift=(S+[.54,-.59],loc(S,a1,(2.18,-.34))),stick=(loc(S,a1,(.26,.56)),loc(E,a2,P(.90,155))),tilt=(loc(E,a2,(-.30,.46)),loc(W,a3,P(.58,142))))
MS=json.load(open(PH/'masses.json')); KG={k:v['kg'] for k,v in MS.items()}; CG={k:v.get('cg') for k,v in MS.items()}
def masses(q,g):      # name, kg, point, link that carries it (1 boom 2 stick 3 tool); cylinders half on each pin
    a1,a2,a3=q; return [('boom',KG['boom'],loc(S,a1,CG['boom']),1),('hoses',KG['hoses'],loc(S,a1,CG['hoses']),1),('stick',KG['stick'],loc(g['E'],a2,CG['stick']),2),('guards',KG['guards'],loc(g['E'],a2,CG['guards']),2),('hitch',KG['hitch'],loc(g['W'],a3,CG['hitch']),3),('cutter',KG['cutter'],loc(g['W'],a3,(1.275,EO)),3),
        ('lift',KG['lift'],g['lift'][1],1),('sc1',KG['stickcyl']/2,g['stick'][0],1),('sc2',KG['stickcyl']/2,g['stick'][1],2),('tc1',KG['tiltcyl']/2,g['tilt'][0],2),('tc2',KG['tiltcyl']/2,g['tilt'][1],3)]
HB=dict(S=.2895,E=.290,W=.250)      # line of action of the pin force: boss middle at the shoulder (double shear); elbow and wrist: one stiff pin in two sockets, lever shared by the tilting stiffness of the two sockets from my solid models (elbow 290-292, wrist 241-255 mm)
JT=(('tilt','W',3),('stick','E',2),('lift','S',1))
def forces(q,F,dead=1.):
    """F: array (N,3) tool force (r,y,z) at the drum centre. Returns cylinder forces (push +, pair total) and largest one-side pin force"""
    g=geo(q); ms=masses(q,g); F=np.atleast_2d(F); o={}
    for k,J,l in JT:
        c=g[J]; b,a=g[k]; L=math.hypot(*(a-b)); e=(a-b)/L; arm=cr(a-c,e); d=g['D']-c; w=[(m*GROW*G*dead,x) for _,m,x,li in ms if li>=l]
        # stick cylinder and tilt cylinder push the inner body too, so their pin force is internal except for the one crossing this joint
        mom=d[0]*F[:,2]-d[1]*F[:,0]-sum(m*(x[0]-c[0]) for m,x in w); f=-mom/arm; o[k]=f
        Rr=-(F[:,0]+f*e[0]); Rz=-(F[:,2]+f*e[1]-sum(m for m,_ in w)); mr=-d[1]*F[:,1]; mz=d[0]*F[:,1]      # moments of the side force about r and z
        dz=mr/(2*HB[J]); dr=-mz/(2*HB[J]); o[J]=np.maximum(np.hypot(Rr/2+dr,Rz/2+dz),np.hypot(Rr/2-dr,Rz/2-dz))
    return o,g
def sph(nl=13,na=36): return np.array([(math.cos(b)*math.cos(a),math.sin(b),math.cos(b)*math.sin(a)) for b in np.linspace(-math.pi/2,math.pi/2,nl) for a in np.linspace(0,2*math.pi,na,False)])
POS={k:tuple(v) for k,v in json.load(open(PH/'poses.json')).items()}
PU,PL=dict(lift=130,stick=58,tilt=130),dict(lift=122,stick=99,tilt=51)
def hold(q,tilt=51,f=.95,step=3):
    """largest in-plane tool force along each direction the arm PUSHES before a relief opens"""
    o0,g=forces(q,np.zeros(3)); a=np.radians(np.arange(-180,180,step)); D=-np.stack([np.cos(a),0*a,np.sin(a)],1); o1,_=forces(q,D,0.); r=np.full(len(a),9e9)
    for k in CY: hi=f*PU[k]*AB(k)*100; lo=-f*(PL|dict(tilt=tilt))[k]*AR(k)*100; c0,c1=o0[k][0],o1[k]; r=np.minimum(r,np.where(c1>1e-9,(hi-c0)/np.maximum(c1,1e-9),np.where(c1<-1e-9,(lo-c0)/np.minimum(c1,-1e-9),9e9)))
    return np.degrees(a),r
if __name__=='__main__':
    O={}; D=sph()
    for c,F in (('M2',M2),('200',200.),('260',260.)):
        w={}
        for k,q in POS.items():
            o,g=forces(q,F*D)
            for J in 'WES': w[J]=max(w.get(J,(0,)),(float(o[J].max()),k))
            for y in CY:
                b=bar(y,o[y])
                for s,m in (('push',o[y]>0),('pull',o[y]<0)):
                    if m.any(): i=np.argmax(np.where(m,abs(o[y]),0)); w[y+' '+s]=max(w.get(y+' '+s,(0,)),(float(b[i]),k,round(float(abs(o[y][i])/CY[y][0]))))
        O[c]={k:[round(v[0]),*v[1:]] for k,v in w.items()}; print(c,O[c])
    for t in (51,75):
        r={}
        for k,q in POS.items():
            if not k.startswith('work'): continue
            a,h=hold(q,t); z=float(k.split('z')[1])
            for lab,m in (('down and back -150..-105',(a>=-150)&(a<=-105)),('down -90',abs(a+90)<4),('crest sump -60..-30 (z>=5.5)',(a>=-60)&(a<=-30)&(z>=5.5)),('forward 0',abs(a)<2)):
                if m.any(): i=np.argmin(np.where(m,h,9e9)); r[lab]=min(r.get(lab,(9e9,)),(round(float(h[i]),1),k,float(a[i])))
        O[f'hold, tilt {t}']=r; print('hold at .95 relief, tilt pull',t,r)
    x=(0,)
    for k,q in POS.items(): a,h=hold(q,75,1.05); m=(a>=-135)&(a<=90); x=max(x,(round(float(h[m].max())),k))
    print('largest push into the rock at 1.05 relief, tilt 75:',x); O['push at 1.05, tilt 75']=x
    f=None
    for k,q in POS.items():
        o,_=forces(q,np.zeros(3))
        for y in CY: b=float(bar(y,o[y])[0]); f=min(f,(.95*(PU if o[y][0]>0 else PL)[y]/b,k,y)) if f else (.95*(PU if o[y][0]>0 else PL)[y]/b,k,y)
    print('relief over need, holding itself:',f); O['self hold']=f; json.dump(O,open(H/'rc_statics.json','w'),indent=1)
