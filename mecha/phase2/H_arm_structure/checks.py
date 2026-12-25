"""Hand checks: reliefs against the new linkage, cylinder pressures, rod buckling, pins, bushes, boss bores, accidental load, room to the rock face. Uses statics.py. Writes checks.json. Run: python checks.py"""
import json,math,numpy as np
from design import *; import statics as ST; from statics import solve,dead_loads
K3=('lift','stick','tilt'); O={}; dg=np.arange(-180,180,3)
def lin():
    """cylinder force (kN, push +, pair together) = c0 + F*c1(direction the tool pushes) for every pose"""
    r={}
    for k,q in POSES.items(): g=geo(q); c0=np.array([solve(q,dead_loads(q,g),g)[j] for j in K3]); ex=-np.array([[solve(q,[('tool',g['D'],e)],g)[j] for j in K3] for e in (np.array([1.,0,0]),np.array([0,0,1.]))]); r[k]=(c0,np.stack([np.cos(np.radians(dg)),np.sin(np.radians(dg))],1)@ex)
    return r
def reliefs(P):
    nm=list(P); c0=np.array([P[k][0] for k in nm]); c1=np.array([P[k][1] for k in nm]); n=np.array([CYL[j]['n'] for j in K3]); Cu=n*[AB(j)*100 for j in K3]; Cd=n*[AR(j)*100 for j in K3]; pu=np.array([RELIEF['push'][j] for j in K3]); pd=np.array([RELIEF['pull'][j] for j in K3])
    def hold(f):
        hi,lo=pu*Cu*f,-pd*Cd*f
        with np.errstate(divide='ignore',invalid='ignore'): return np.where(c1>1e-9,(hi-c0[:,None])/c1,np.where(c1<-1e-9,(lo-c0[:,None])/c1,1e9)).min(2)
    x,lo=hold(1.05),hold(.95); wk=np.array([k.startswith('work') for k in nm]); top=np.array([k.startswith('work') and float(k.split('z')[1])>=5.5 for k in nm]); rock=(dg>=-135)&(dg<=90); s=lambda a,b:(dg>=a)&(dg<=b)
    up,dn=np.maximum(c0,0)/Cu,np.maximum(-c0,0)/Cd; return dict(into_rock_kN=round(float(np.where(rock,x,0).max())),pull_back_kN=round(float(np.where(~rock,x,0).max())),hold_cutting_down_back_kN=round(float(lo[wk][:,s(-150,-105)].min()),1),hold_straight_down_kN=round(float(lo[wk][:,s(-90,-87)].min()),1),hold_crest_sump_kN=round(float(lo[top][:,s(-60,-30)].min()),1),raise_factor=round(float(min((.95*pu/np.maximum(up,1)).min(),(.95*pd/np.maximum(dn,1)).min())),2),self_hold_bar=dict(push=up.max(0).round().tolist(),pull=dn.max(0).round().tolist()))
def buckling(k,F):
    """guided on pins at both ends: Euler on rod and tube in series (stepped strut, energy method), and rod squash with 1/500 crookedness; F kN per cylinder"""
    c=CYL[k]; E=2.05e11; L=LIM[k]['pin_max']; Lr=LIM[k]['stroke']+.25; Lt=L-Lr; I1=math.pi/64*(c['rod']/1e3)**4; D=1.22*c['bore']/1e3; I2=math.pi/64*(D**4-(c['bore']/1e3)**4)
    x=np.linspace(0,L,2001); v=np.sin(math.pi*x/L); EI=np.where(x<Lt,E*I2,E*I1)
    for _ in range(30): c_=v/EI; s1=np.cumsum(c_)*(x[1]-x[0]); s2=np.cumsum(s1)*(x[1]-x[0]); w=s2[-1]*x/L-s2; lam=(v*w).sum()/(w*w).sum(); v=w/abs(w).max()
    Pc=lam; A=math.pi/4*(c['rod']/1e3)**2; e=L/500; sig=F*1e3/A*(1+0)+F*1e3*e/(1-F*1e3/Pc)/(I1/(c['rod']/2e3)); return dict(length_m=L,load_kN=round(F),euler_kN=round(Pc/1e3),factor=round(Pc/1e3/F,1),rod_stress_MPa=round(sig/1e6))
def pins(S):
    """pin as a beam: eye of width w in the middle (or cantilever stub), bosses either side; steel 34CrNiMo6 +QT, yield 700 MPa at 100 to 160 mm (sources H-7), bored through 80"""
    r={}; b,h,k=B,Hh,K; ov=lambda name,F,eye,y0,y1,d,cant=None,bo=PIN_BORE:r.__setitem__(name,(lambda W,A,M,p1,p2:dict(force_kN=round(F),d_mm=d,bend_MPa=round(M/W),shear_MPa=round(F*1e3/2/A*4/3) if cant is None else round(F*1e3/A*4/3),eye_bearing_MPa=round(p1),boss_bearing_MPa=round(p2)))(math.pi/32*(d**4-bo**4)/d,math.pi/4*(d*d-bo**2),(F*1e3/2*((y0+y1)/2-eye/4) if cant is None else F*1e3*cant),F*1e3/(eye*d),(F*1e3/2 if cant is None else F*1e3*(1+cant/(y1-y0)*2))/((y1-y0)*d)))
    ov('stick cylinder base',S['stick'],EYE['stick']['w'],*b['st_y'],PIN['stickbase']); ov('stick tail',S['stick'],EYE['stick']['w'],*k['tail_y'],PIN['tail']); ov('tilt base',S['tilt'],EYE['tilt']['w'],*k['tb_y'],PIN['tiltbase']); ov('tilt load pin',S['tilt'],EYE['tilt']['w'],*h['ti_y'],PIN['tiltrod'],bo=TI_BORE)
    ov('lift stub',S['lift'],EYE['lift']['w'],*b['lf_seat'],PIN['lift'],cant=440.-b['lf_seat'][1],bo=LI_BORE)
    # wrist and elbow: through pins; one side carries J+, no help from bosses or bushes (pin loose): full couple between bush and boss as bending
    for n,F,d,y0,y1,yi in (('elbow',S['E'],PIN['elbow'],*b['el_y'],k['el_y']),('wrist load pin',S['W'],PIN['wrist'],*h['wr_y'],k['wr_y'])):
        L1_=100.; bo=WR_BORE if n[0]=='w' else PIN_BORE; M=F*1e3*((y0+y1)/2-(yi-L1_/2)); W=math.pi/32*(d**4-bo**4)/d; A=math.pi/4*(d*d-bo**2); r[n]=dict(force_kN=round(F),d_mm=d,bend_MPa=round(M/W),shear_MPa=round(F*1e3/A*4/3),eye_bearing_MPa=round(F*1e3/(L1_*d)),boss_bearing_MPa=round(F*1e3/((y1-y0)*d)))
    F=S['S']; d=PIN['shoulder']; y0,y1=b['sh_y']; c=(y0+y1)/2; i_,u_=194.5,425.5; M=F*1e3*((c-i_)*(u_-c)/(u_-i_)-(y1-y0)/8); r['shoulder pin (package A), per side']=dict(force_kN=round(F),d_mm=d,bend_MPa=round(M/(math.pi/32*d**3)),shear_MPa=round(F*1e3*(u_-c)/(u_-i_)/(math.pi/4*d*d)*4/3),boss_bearing_MPa=round(F*1e3/((y1-y0)*d)),inner_cheek_kN=round(F*(u_-c)/(u_-i_)),outer_cheek_kN=round(F*(c-i_)/(u_-i_)))
    return r
def tube_and_bores(S):
    b,k,h=B,K,Hh; W=math.pi/32*(b['tube'][0]**4-b['tube'][1]**4)/b['tube'][0]; o={'lift cross tube bending':round(S['lift']*1e3*(440-BY)/W)}
    net=lambda F,R,d,t:round(F*1e3/((2*R-d)*t)); o.update({'net section beside bore, elbow boss':net(S['E'],b['el_R'],b['el_hole'],b['el_y'][1]-b['el_y'][0]),'wrist boss':net(S['W'],h['wr_R'],h['wr_hole'],h['wr_y'][1]-h['wr_y'][0]),'tilt boss':net(S['tilt']/2,h['ti_R'],h['ti_hole'],h['ti_y'][1]-h['ti_y'][0]),'tail boss':net(S['stick']/2,k['tail_R'],k['tail_hole'],k['tail_y'][1]-k['tail_y'][0]),'tilt base boss':net(S['tilt']/2,k['tb_R'],k['tb_hole'],k['tb_y'][1]-k['tb_y'][0]),'cylinder base boss':net(S['stick']/2,b['st_R']-10,b['st_hole'],b['st_y'][1]-b['st_y'][0]),'shoulder boss':net(S['S'],b['sh_R']-15,b['sh_hole'],b['sh_y'][1]-b['sh_y'][0])}); return o
def rock():
    """parts other than the cutter against the face just cut (vertical at the drum front) and, below the drum, the face still standing 0.4 m further out"""
    import clash as CL,render; from layout import local,FRAME; L=local(); V={n:render.mesh(L[n].val(),2.,.3)[0] for n in FRAME if n!='cutter'}; w=(9e9,); 
    for k,q in POSES.items():
        if k=='walking': continue
        g=geo(q); fr=dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); D=g['D']*1e3
        for n,f in FRAME.items():
            if n=='cutter': continue
            R,t=CL.Tf(*fr[f]); p=V[n]@R.T+t; f0=np.where(p[:,2]<D[1]-RD*1e3,D[0]+RD*1e3-400,D[0]+RD*1e3); d=(f0-p[:,0]).min(); w=min(w,(round(float(d)),n,k))
    return dict(smallest_gap_mm=w[0],part=w[1],pose=w[2])
if __name__=='__main__':
    P=lin(); O['reliefs']=reliefs(P); print('reliefs unchanged, new linkage:',O['reliefs']); st=json.load(open(HERE/'statics.json')); hi=lambda c,n:max(v[0] for k,v in st[c].items() if k.split()[0]==n and 'side' not in k)
    O['pressure_bar']={c:{k:v[2] for k,v in st[c].items() if len(v)>2 and k.split()[0] in K3} for c in ('M1','M2','ACC')}; print(O['pressure_bar'])
    O['buckling']={}
    for k in K3:
        push=max([v[0] for a,v in st['M2'].items() if a==f'{k} push']); acc=max([v[0] for a,v in st['ACC'].items() if a==f'{k} push']); O['buckling'][k]=dict(M2=buckling(k,push),accident=buckling(k,acc))
    print(O['buckling'])
    for c in ('M2','ACC'): S={n:hi(c,n) for n in ('lift','stick','tilt','W','E','S')}; O['pins '+c]=pins(S); O['bores '+c]=tube_and_bores(S); print(c,S); [print('  ',a,b) for a,b in O['pins '+c].items()]; print('  ',O['bores '+c])
    O['rock']=rock(); print('rock',O['rock']); json.dump(O,open(HERE/'checks.json','w'),indent=1)
