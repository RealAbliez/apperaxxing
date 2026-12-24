"""Foot poses and loads of package E's released manoeuvres, taken by running E's own gait model (read only, nothing written there).
Keeps every (reach, depth, outboard, sideways, vertical) row, 1.3 factor included for standing cases, static for a further lost leg. Used by calc_reach.py (about 7 s)."""
import sys,os,math,pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent
import numpy as np; sys.path.insert(0,str(H.parent/'E_controls_sensors')); import gait_check as g
rec={}
def rows(sim,name):
    for k,Q in (('stand',sim.Q),('lost',sim.Ql)):
        if Q: rec.setdefault((name,k),[]).append(np.concatenate(Q))
    return sim
S,T,W,rd=g.Sim,g.Terr,g.walk,math.radians; A=range(0,360,15); SW=.10
def P(n,path,ph,deg=25,N=8,**k):
    for a in A: s=S(T(g.slope(a,deg)),path,ph,**k); s.run(N); rows(s,n)
def build():
    for d in (0,180): s=S(T(),W(1.,4,rd(d)),g.PAIR); s.run(4); rows(s,'level pairs')
    P('10 deg pairs',W(1.,4),g.PAIR,10,4); P('10 deg pairs',W(1.,4,math.pi),g.PAIR[::-1],10,4); P('25 ahead',W(1.,8),g.WAVE,sway=SW); P('25 astern',W(1.,8,math.pi),g.AFT,sway=SW); P('25 sideways',W(.5,8,rd(90)),g.CRAB_L,sway=.15)
    P('25 turn',W(0,8,turn=rd(6)),g.TURN_L,sway=SW); P('25 turn',W(0,8,turn=-rd(6)),g.TURN_R,sway=SW); P('25 curve',W(.6,8,turn=-rd(3)),g.WAVE,sway=SW); P('25 curve',W(.6,8,turn=rd(3)),g.WAVE[4:]+g.WAVE[:4],sway=SW)
    F2=(0,1.); g25=math.tan(rd(25))
    for kind,ds in (('toe',(1,)),('crest',(1,-1))):
        for h in (0,15):
            for d in ds: psi=rd(h)+(math.pi if d<0 else 0); s=S(T((g25,0),kind=kind),W(.8,8,0,psi,(-7*d,0)),g.WAVE,up=.1,sway=SW); s.run(int(14/.114/max(math.cos(rd(h)),.3)),F2); rows(s,'toe and crest')
    for a in range(0,360,30):
        for y0 in (0,1.5):
            for z in (1,-1): s=S(T(g.slope(a),z*g.STEP,(0,1),y0),W(.8,8),g.WAVE,up=.1); s.run(8,F2); rows(s,'along a step')
    def cross(az,h,z,st=1.0567,off=0.):
        d=(math.cos(rd(h)),math.sin(rd(h))); x0=g.FT[0,0]+.55-g.XR; pc=1/math.sqrt(1+(g.slope(az,25)[0] if az is not None else 0)**2); t=T(g.slope(az,25) if az is not None else (0,0),z*g.STEP,d,0.); q0=(-(x0+4*st)*pc+off,0)
        s=S(t,lambda t_:(np.array([q0[0]+st*pc*t_,0.]),0.),g.WAVE,shift=.55,up=.1); s.run_stop(17,st); return s
    for z in (1,-1):
        for h in (-5,0,5): rows(cross(None,h,z),'0.5 m step')
        for a in (0,90,180,270): rows(cross(a,0,z),'step on 25 deg')
    for x in g.IDS:
        for a in range(0,360,30): s=S(T(g.slope(a)),W(.5,7),[p for p in g.WAVE if p!=[x]],sway=.3,dead=x); s.run(7,F2); rows(s,'recovery, seven legs')
    return {f'{n}|{k}':np.concatenate(v) for (n,k),v in rec.items()}
