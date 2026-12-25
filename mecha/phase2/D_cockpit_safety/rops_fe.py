"""Cab ROPS: elastic-plastic, large-displacement beam and shell model in CalculiX (ccx).
Follows the ISO 3471:2008 order: lateral, vertical, longitudinal, one specimen, no repair between.
Centre-line model, so plastic hinges form at joint centres (longer lever than the real clear height: conservative).
Usage: python rops_fe.py [base|plus20|t10|m90|m90_t10]   Scratch files go to the scratchpad."""
import re,sys,subprocess,os,json,pathlib,numpy as np
SCR=pathlib.Path(os.environ.get('MECHA_SCRATCH') or __import__('tempfile').gettempdir())/'fe'
CAL=0.875                                      # ccx box beam overstates plastic bending by 10-14 % against theory (own cantilever test), so yield is cut by 1/1.14
E=210e3                                        # N, mm, MPa
LX,LY,LZ=1550.,1200.,1550.                     # centre-line length (x), width (y), height (z)
H,B=200.,150.                                  # section (was 200 x 120); 200 deep in y for posts, 200 deep in z for roof and floor beams
def frac(n):
    '''end elements 4 % of the member length, so the plastic hinge forms close to the joint'''
    v=np.r_[0,.04,np.linspace(.12,.88,n-3),.96,1]; w=np.zeros(2*n+1); w[::2]=v; w[1::2]=(v[1:]+v[:-1])/2; return w
def deck(fy,t,plate,D,Flat,Fv,Fl,nx=6,ny=6,nz=6):
    N={};nid=[0]
    def nd(p):
        k=tuple(round(v,3) for v in p)
        if k not in N: nid[0]+=1; N[k]=nid[0]
        return N[k]
    def line(a,b,n):
        a,b=np.array(a,float),np.array(b,float); q=[nd(a+(b-a)*v) for v in frac(n)]; return [(q[2*i],q[2*i+1],q[2*i+2]) for i in range(n)],q
    S={}; Q={}
    for i,(x,y) in enumerate([(0,0),(LX,0),(LX,LY),(0,LY)]): S[f'P{i}'],Q[f'P{i}']=line((x,y,0),(x,y,LZ),nz)
    for nm,z in (('F',0),('R',LZ)):
        S[nm+'L'],Q[nm+'L']=line((0,LY,z),(LX,LY,z),nx); S[nm+'I'],Q[nm+'I']=line((0,0,z),(LX,0,z),nx)
        S[nm+'A'],Q[nm+'A']=line((0,0,z),(0,LY,z),ny); S[nm+'B'],Q[nm+'B']=line((LX,0,z),(LX,LY,z),ny)
    sh=[]
    X=LX*frac(nx); Y=LY*frac(ny)
    for i in range(nx):
        for j in range(ny):
            g=lambda a,b: nd((X[2*i+a],Y[2*j+b],LZ)); sh.append((g(0,0),g(2,0),g(2,2),g(0,2),g(1,0),g(2,1),g(1,2),g(0,1)))
    o=['*NODE,NSET=NALL']+[f'{i},{k[0]},{k[1]},{k[2]}' for k,i in N.items()]; e=0
    for g in ('POST','XB','YB'): o.append(f'** {g}')
    for nm,els in S.items():
        o.append(f'*ELEMENT,TYPE=B32R,ELSET=E{"POST" if nm[0]=="P" else ("XB" if nm[1] in "LI" else "YB")}')
        for q in els: e+=1; o.append(f'{e},{q[0]},{q[1]},{q[2]}')
    o.append('*ELEMENT,TYPE=S8R,ELSET=EPL')
    for q in sh: e+=1; o.append(f'{e},'+','.join(map(str,q)))
    # bilinear true stress - plastic strain, EN 10210 S355 minimum values: 355 MPa, 470 MPa nominal ultimate taken at 15 % strain (540 true)
    o+=['*MATERIAL,NAME=ST','*ELASTIC',f'{E},0.3','*PLASTIC',f'{fy*CAL:.1f},0.',f'{fy*CAL*540/355:.1f},0.14',
        '*BEAM SECTION,ELSET=EPOST,MATERIAL=ST,SECTION=BOX',f'{H},{B},{t},{t},{t},{t}','0.,1.,0.',
        '*BEAM SECTION,ELSET=EXB,MATERIAL=ST,SECTION=BOX',f'{H},{B},{t},{t},{t},{t}','0.,0.,1.',
        '*BEAM SECTION,ELSET=EYB,MATERIAL=ST,SECTION=BOX',f'{H},{B},{t},{t},{t},{t}','0.,0.,1.',
        '*SHELL SECTION,ELSET=EPL,MATERIAL=ST',f'{plate}']
    base=[Q[f'P{i}'][0] for i in range(4)]; o+=['*BOUNDARY']+[f'{b},1,3' for b in base]
    lat=[q for q in Q['RL'] if any(k for k,i in N.items() if i==q and 0.1*LX-1<=k[0]<=0.9*LX+1)]
    top=sorted(set(Q['RL']+Q['RI']+Q['RA']+Q['RB'])); fr=Q['RB'][2:-2]
    o+=['*NSET,NSET=LAT']+[f'{i},' for i in lat]+['*NSET,NSET=TOP']+[f'{i},' for i in top]+['*NSET,NSET=FR']+[f'{i},' for i in fr]+['*NSET,NSET=BASE']+[f'{i},' for i in base]
    out=['*NODE PRINT,NSET=BASE,TOTALS=ONLY','RF','*NODE PRINT,NSET=LAT','U','*NODE PRINT,NSET=FR','U','*NODE PRINT,NSET=TOP','U']
    st=lambda ini,mx: ['*STEP,NLGEOM,INC=400','*STATIC',f'{ini},1.,1e-6,{mx}']
    if Flat is None:                                   # displacement control: the full lateral curve
        o+=st(.02,.06)+['*BOUNDARY']+[f'{i},2,2,{-D}' for i in lat]+out+['*END STEP']
    else:                                              # force control: lateral, unload, vertical, unload, longitudinal
        am={'A1':'0,0,1,1,2,0,5,0','A2':'0,0,2,0,3,1,4,0,5,0','A3':'0,0,4,0,5,1'}
        for k,v in am.items(): o+=[f'*AMPLITUDE,NAME={k}',v]
        c=lambda ns,k,F,A: [f'*CLOAD,AMPLITUDE={A}']+[f'{i},{k},{F/len(ns)}' for i in ns]
        o+=['*TIME POINTS,NAME=TP','1.,2.,3.,4.,5.','*STEP,NLGEOM,INC=600','*STATIC,TIME POINTS=TP','.1,5.,1e-6,.125']+c(lat,2,-Flat,'A1')+c(top,3,-Fv,'A2')+c(fr,1,-Fl,'A3')+[x+(',TIME POINTS=TP' if x[0]=='*' else '') for x in out]+['*END STEP']
    return '\n'.join(o)+'\n',lat,fr,top
def run(fy=355.,t=12.5,plate=10.,D=300.,Flat=None,Fv=1482e3,Fl=605e3,name='rops'):
    SCR.mkdir(parents=True,exist_ok=True); s,lat,fr,top=deck(fy,t,plate,D,Flat,Fv,Fl); (SCR/f'{name}.inp').write_text(s)
    r=subprocess.run(['ccx','-i',name],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','CCX_NPROC_EQUATION_SOLVER':'1'})
    L=(SCR/f'{name}.dat').read_text().split('\n'); rec=[]; cur=None; tm=None
    for l in L:
        if 'total force' in l: tm=float(l.split()[-1]); cur=('RF',); 
        elif 'displacements' in l: w=l.split(); cur=('U',w[w.index('set')+1]); tm=float(w[-1]); acc=[]; rec.append([tm,cur[1],acc])
        elif 'S T E P' in l or 'INCREMENT' in l: cur=None
        elif l.strip() and cur:
            v=re.findall(r'[-+]?\d+\.?\d*(?:E[-+]\d+)?',l)
            if cur[0]=='RF': rec.append([tm,'RF',[float(x) for x in v]])
            else: acc.append([float(x) for x in v[1:4]])
    T={}
    for tm,k,v in rec: T.setdefault(tm,{})[k]=v if k=='RF' else np.array(v)
    return T,r.stdout[-1500:]
def lateral(T,U_req,F_req):
    """rows (displacement mm, force kN, energy kJ); and the state where both the force and the energy are met"""
    U=0;p=(0,0);R=[(0,0,0)]
    for tm in sorted(k for k in T if k<=1.0001):
        x=-T[tm]['LAT'][:,1].mean(); f=T[tm]['RF'][1]/1e3; U+=(x-p[0])*(f+p[1])/2e3; p=(x,f); R.append((x,f,U))
    A=np.array(R); fm=np.maximum.accumulate(A[:,1]); g=np.linspace(0,A[-1,0],2000); F=np.interp(g,A[:,0],A[:,1]); En=np.interp(g,A[:,0],A[:,2]); ok=(np.interp(g,A[:,0],fm)>=F_req)&(En>=U_req)&(F>=F_req)
    i=int(np.argmax(ok)) if ok.any() else None; return A,(None if i is None else (float(g[i]),float(F[i]),float(En[i])))
def sequence(U_req=153.,F_req=756.,Fv=1482e3,Fl=605e3,fy=355.,t=12.5,plate=10.):
    T,_=run(fy,t,plate,D=350.); A,hit=lateral(T,U_req,F_req); out=dict(curve=A,hit=hit)
    if hit is None: return out
    T2,_=run(fy,t,plate,Flat=hit[1]*1e3,Fv=Fv,Fl=Fl,name='seq'); g=lambda k,s,c: float(np.abs(T2[k][s][:,c]).max()) if k in T2 else None
    ks=sorted(T2); out['last_time']=ks[-1]; near=lambda x: min(ks,key=lambda k:abs(k-x))
    out['lat_end_mm']=g(near(1.),'LAT',1); out['residual_mm']=g(near(2.),'LAT',1); out['vert_uz_mm']=g(near(3.),'TOP',2); out['vert_uy_mm']=g(near(3.),'LAT',1); out['long_ux_mm']=g(near(5.),'FR',0); out['long_uy_mm']=g(near(5.),'LAT',1)
    return out
if __name__=='__main__':
    # usage: rops_fe.py [case] ; cases: base, plus20 (all four ISO loads x 1.2), t10 (10 mm wall), m90 and m90_t10 (loads for the 90 t design mass, D-66). Loads come from phase2/loads/loads.json
    import time; HERE=pathlib.Path(__file__).resolve().parent; q=json.load(open(HERE.parent/'loads/loads.json'))['cab_ROPS_ISO3471_crawler_row_over_59.5t']
    case=sys.argv[1] if len(sys.argv)>1 else 'base'; k=1.2 if case=='plus20' else 90/(q['lateral_kN']/10.) if case.startswith('m90') else 1.; t0=time.time()
    o=sequence(k*q['lateral_energy_kJ'],k*q['lateral_kN'],k*q['vertical_kN']*1e3,k*q['longitudinal_kN']*1e3,t=10. if case.endswith('t10') else 12.5)
    A=o.pop('curve'); o['curve_mm_kN_kJ']=[[round(float(v),1) for v in r] for r in A]; o['completed']=o.get('last_time',0)>4.999
    fn=HERE/'rops_fe.json'; J=json.load(open(fn)) if fn.exists() else {}; J[case]=o; json.dump(J,open(fn,'w'),indent=1)
    print(case,{k:v for k,v in o.items() if k!='curve_mm_kN_kJ'}); print('curve, mm kN kJ:',o['curve_mm_kN_kJ'][::2]); print('%.0f s'%(time.time()-t0))
