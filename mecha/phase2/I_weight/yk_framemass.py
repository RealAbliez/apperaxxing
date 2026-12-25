"""Third study: net mass change of the hip frame between x -2.25 and 3.40: the model of yk_torso.py against package A's own plates there, same mesher. Slew ring, drum and lip are left out of both: ft_ledger.py already counts them as removed. Run: python yk_framemass.py. Writes results_yk_framemass.json"""
import sys; sys.dont_write_bytecode=True; sys.argv=['x','90','m','55']; import yk_torso as T,numpy as np,json,math
FM,fe=T.FM,T.fe; RING=('seat','catcher','ring drum'); SKIP=('bracket','continuation','yaw tray','bay web ring')     # the last group is the same in both and stays
def orig():
    o=[]; ex=0.
    for p in FM.plates():
        n=p['name']
        if n.startswith(RING+SKIP): continue
        if 'ring' in p: x,y,z,ro,ri=p['ring']; ex+=math.pi*(ro**2-ri**2)*p['t']*7.85e-6; continue          # deck inside the ring, whole disc
        if 'pts' not in p: continue
        q=FM.clip(FM.clip(list(p['pts']),0,T.XA,False),0,T.XB,True); a=np.array(q)
        if len(q)<3 or np.ptp(a,0).max()<30 or max(a[:,0])<=T.XA+1 or min(a[:,0])>=T.XB+1 or sum(np.ptp(a,0)<1)>1: continue
        r=dict(p,pts=q,holes=[h for h in p.get('holes',[]) if h[3]>900 or T.XA+200<h[0]<T.XB-200])
        if abs(a[:,1]).max()<1: r['t']=2*p['t']; o.append(dict(r,half=1)); continue
        o.append(r)
    return o,ex
def mass(P,mirror):
    m=0; import gmsh
    fe_assert=fe.Model
    M=fe.Model(P,90.); w=np.array([ (.5 if q.get('half') else 1.) for q in P])[M.pl]; return float((M.A*M.t[M.pl]*w).sum()*7.85e-6)*(2 if mirror else 1)
if __name__=='__main__':
    P,ex=orig(); a=mass(P,True)+ex; TP,yt,xf=T.torso(); N=T.new(yt,xf); F=T.frame(); m=fe.Model(N+TP+F,90.); pn=np.array(m.names)[m.pl]; k=np.array([x[:2] in ('F ','N ') for x in pn]); b=float((m.A*m.t[m.pl])[k].sum()*7.85e-6); O=dict(A_now=round(a),with_torso=round(b),net_added=round(b-a),of_which_new=round(float((m.A*m.t[m.pl])[[x[:2]=='N ' for x in pn]].sum()*7.85e-6))); print(O); json.dump(O,open(T.H/'results_yk_framemass.json','w'),indent=1)
