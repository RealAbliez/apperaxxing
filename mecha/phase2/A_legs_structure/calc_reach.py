"""Leg stress and cylinder pressure at package E's manoeuvre poses and loads, and the load limit against reach.
Run: python calc_reach.py (about 15 s). Writes results_reach.json."""
import sys; K_=float(sys.argv[1]) if len(sys.argv)>1 else 1.; sys.argv=[sys.argv[0]]      # load factor
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from calc_leg import *
import poses
def util(p,static=False):
    """per pose: use of each limit (1 = at the limit). static: lost-leg limits for pins, bushes and pressure"""
    o={}; y=1.5 if static else 2.; bl=(210 if static else 140)*1e6; one=lambda q,V,M_: np.sqrt((M_/(PI/32*(q['D']**4-q['d']**4)/q['D']))**2+3*(V/(PI/4*(q['D']**2-q['d']**2)))**2)
    o['femur']=np.max([stress([abs(x) for x in femur(p,s,(ft(s)+fb(s))/2)],ft(s)-fb(s),FB,*fz(s))[1] for s in SS],0)/SIG; o['tibia']=np.max([tib(p,x) for x in XS],0)/SIG; o['coxa']=stress([abs(x) for x in coxa(p,-.21)],CH,CBW,CTT,CTW)[1]/SIG
    F=-(p['Fh']/2)[:,None]*p['eh']; X=np.array([ARMR,0,ARMZ]); A,Wp,*_=box(*ARM); o['coxa cylinder arm']=(np.linalg.norm(F,axis=1)/A+abs(np.cross(BASE_H-X,F)[:,1])/Wp)/SIG
    u,Ty,Fz=king(p); q=PIN['king']; o['kingpin']=one(q,u,u*.09)/(q['fy']*1e6/y); o['kingpin bush']=u/q['D']/q['Lb']/bl
    for nm in ('hip','knee'):
        q=PIN[nm]; F,m=vec(p,nm); b=np.maximum(*[np.linalg.norm(F/2+s*m/q['sp'],axis=1) for s in (1,-1)]); c=np.maximum(*[np.linalg.norm(F/2+s*m/q['cheek'],axis=1) for s in (1,-1)]); o[nm+' pin']=one(q,c,c*(q['cheek']-q['sp'])/2)/(q['fy']*1e6/y); o[nm+' bush']=b/q['D']/q['Lb']/bl; o[nm+' cylinder']=cylbar(nm,p['F'+nm[0]])/(350 if static else 320)
    q=PIN['hiplug']; f_=abs(p['Fh'])/2; o['hip lug pin']=one(q,f_,f_*(EH-FB/2+.01))/(q['fy']*1e6/y); yb=LK['yaw']; o['yaw cylinder']=Ty/yb['arm_m']/(2*AR(yb['bore']/1e3)-AR(yb['rod']/1e3))/1e5/(350 if static else 320); return o
out={}
def line(nm,Q,static):
    p=pose(Q[:,0],Q[:,1]-Hh,Q[:,2]*1e3*K_,Q[:,3]*1e3*K_,Q[:,4]*1e3*K_); u=util(p,static); w=max(u,key=lambda k:u[k].max()); i=int(u[w].argmax()); s={k:u[k].max()*180 for k in ('femur','tibia','coxa')}
    L=[p['Lh'].min(),p['Lh'].max(),p['Lk'].min(),p['Lk'].max()]; fit=L[0]>=LCL['hip']-1e-3 and L[1]<=LOP['hip']+1e-3 and L[2]>=LCL['knee']-1e-3 and L[3]<=LOP['knee']+1e-3; ok='OK' if u[w].max()<=1 and fit else 'FAIL'
    out[nm]=dict(use=float(u[w].max()),by=w,reach=float(Q[i,0]),depth=float(Q[i,1]),N=float(Q[i,2]),MPa={k:round(float(v)) for k,v in s.items()},bar=[round(float(u[k+' cylinder'].max()*(350 if static else 320))) for k in ('hip','knee','yaw')],lengths=[round(float(x),3) for x in L],ok=ok)
    print(f"{nm:34s} femur {s['femur']:4.0f} tibia {s['tibia']:4.0f} coxa {s['coxa']:4.0f} MPa; hip/knee/yaw {out[nm]['bar']} bar; pins {L[0]:.3f}-{L[1]:.3f}, {L[2]:.3f}-{L[3]:.3f} m; highest use {u[w].max():.2f} ({w}) at reach {Q[i,0]:.2f}, depth {Q[i,1]:.2f}, {Q[i,2]:.0f} kN  {ok}")
if __name__=='__main__':
    B=poses.build(); print(f'== E manoeuvres at E poses and loads, load factor {K_}. stand: 1.3 included, W1 limits; lost: static, W4 limits')
    for k,Q in B.items(): line(k,Q,k.endswith('lost'))
    al=np.concatenate([q for k,q in B.items() if k.endswith('stand') and 'recovery' not in k]); wd=al[(al[:,0]<1.40)|(al[:,0]>1.86)]; line('all released, only outside 1.40-1.86',wd,False); lw=np.concatenate([q for k,q in B.items() if k.endswith('lost') and 'recovery' not in k]); line('lost leg, only outside 1.40-1.86',lw[(lw[:,0]<1.40)|(lw[:,0]>1.86)],True)
    print('\n== load limit against reach: vertical foot load with 0.47 of it sideways in the worst direction (W1 rule), and with 0.40 for a static lost leg. Depth range as E uses at that reach, +/-0.15 m rough ground')
    tab=[]
    for r in (1.07,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.86,1.9,1.95,2.03):
        z=al[abs(al[:,0]-r)<.06][:,1]; z0,z1=max(.77,z.min()-.15),min(2.63,z.max()+.15); g=[x.ravel() for x in np.meshgrid(np.linspace(z0,z1,13)-Hh,AN,indexing='ij')]; row=[r,z0,z1]
        for k,st in ((KH,False),(T20,True)):
            u=util(pose(np.full(len(g[0]),r),g[0],1e5*np.ones(len(g[0])),k*1e5*np.cos(g[1]),k*1e5*np.sin(g[1])),st); w=max(u,key=lambda q:u[q].max()); row+=[100/u[w].max(),w]
        m=(abs(al[:,0]-r)<.06); ml=abs(lw[:,0]-r)<.06; row+=[al[m][:,2].max()*K_,lw[ml][:,2].max()*K_ if ml.any() else 0]; ok='OK' if row[3]>=row[7] and row[5]>=row[8] else 'FAIL'; tab.append(row+[ok]); print(f' reach {r:.2f}, depth {z0:.2f}-{z1:.2f}: walking limit {row[3]:.0f} kN ({row[4]}), E uses {row[7]:.0f}; lost-leg limit {row[5]:.0f} kN ({row[6]}), E uses {row[8]:.0f}  {ok}')
    json.dump({'manoeuvres':out,'limit_vs_reach':tab},open(H/'results_reach.json','w'),indent=1); print('\nFAILS:',[k for k,v in out.items() if v['ok']=='FAIL'],[t[0] for t in tab if t[-1]=='FAIL'])
