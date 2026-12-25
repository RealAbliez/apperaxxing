"""Review B, recheck 1: own masses from the plate outlines: triangle areas x thickness of each region; weld reinforcement from the junction length (two fillets of half the thinner plate). Run: python g_mass.py"""
from g_fe import *
G=json.load(open(H/'g_plates.json')); O={}
for k in('tibia','coxa','femur','bay','bayL1','bayL2'):
    m=Sh(G[k],60.); by={}; a=m.X[m.C[:,:3]]; w=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2*m.th*7.85e-6
    for i,q in zip(m.PI,w): by[G[k][i]['name']]=by.get(G[k][i]['name'],0)+q
    ed={}      # corner edges shared by different plates
    for e,(c,i,t) in enumerate(zip(m.C[:,:3],m.PI,m.th)):
        for u,v in((0,1),(1,2),(2,0)): ed.setdefault((min(c[u],c[v]),max(c[u],c[v])),[]).append((i,t))
    L=0;W=0
    for (u,v),q in ed.items():
        pl={}
        for i,t in q: pl[i]=max(t,pl.get(i,0))
        if len(pl)>1:
            l=np.linalg.norm(m.X[u]-m.X[v]); ts=sorted(pl.values()); 
            for t in ts[:-1]: L+=l; W+=l*2*.5*(.5*t)**2*7.85e-6
    O[k]=dict(plates=round(w.sum(),1),weld_length_m=round(L/1e3,1),weld_reinforcement=round(W,1)); print(k,O[k])
rho=7850e-9; b=2700*1045*10*2*rho+2700*850*10*rho; print('bare 10 mm spine under one bay side',round(b,1),'steel over it, L3/L4',round(O['bay']['plates']-b,1)); t=lambda D,d,l:math.pi/4*(D*D-d*d)*l*rho
an=4/3*math.pi*100**3*rho*.96+t(110,0,25)+math.pi/3*(55**2+55*85+85**2)*90*rho+t(170,0,85)+300*270*45*rho-t(50,0,270); print('ankle forging',round(an,1),'king tube',round(t(270,180,720)-t(215,180,240),1),'hubs',round(t(225,176,400)+t(215,166,400),1))
ft=dict(sole=math.pi*437**2*20*rho,ribs=8*(425-160)*(150+60)/2*20*rho,cup=t(320,0,150)-2/3*math.pi*104**3*rho); print('foot',{k:round(v,1) for k,v in ft.items()}); json.dump(O,open(H/'g_mass.json','w'),indent=1)
