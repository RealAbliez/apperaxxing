"""Outer roll frame (client decision D-31): shape, member sizes, mass, and elastic-plastic large-displacement beam model in CalculiX. One pad at a time is pushed in, as the ground does in a roll.
Usage: python roll_frame_fe.py [case ...] (none: all cases) [mesh=n] [t=2|3|4|5: frame mass in tonnes] [D=push, mm] [bow=1/n of length]. Writes roll_frame_fe.json. About 20-60 s a case.
Frame is bolted to the hip frame deck (z 2.13 m); nothing touches the slewing torso."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,re,json,math,subprocess,pathlib,time,numpy as np; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; SCR=pathlib.Path(os.environ.get('MECHA_SCRATCH') or __import__('tempfile').gettempdir())/'rf'
E=210e3; CAL=.875; FY,FU,EU=690.,830.,.08            # MPa: S690 tube, true stress 830 at 8 % plastic strain (A; mill data TO VERIFY). CAL: box beam correction found for the cab model
XM,XR,XF=-1.16,-4.5375,1.30; YB,YT,ZB,ZT=1.10,4.20,2.13,5.90; YQ,ZQ=2.70,4.00; ZG=2.75            # mid hoop between tanks and valve cover, rear hoop on package A's bulkhead; posts on the frame side webs; pads at y 4.2, z 5.6; front pad beside the cab roof; ZG foot of the cross bracing, above the accumulators
LEV={2:dict(foot=(140,8),post=(120,5.6),strut=(110,5),tie=(100,5),cross=(100,4),rail=(100,4),front=(110,5),plan=(70,3),brace=(80,4)),          # square tube: side, wall, mm, for a frame of about 2, 3, 4 and 5 t with fittings
 3:dict(foot=(160,10),post=(140,7.1),strut=(130,6.3),tie=(120,6.3),cross=(120,5),rail=(120,5),front=(130,6.3),plan=(80,4),brace=(100,5)),
 4:dict(foot=(180,12.5),post=(160,8),strut=(150,7.1),tie=(140,7.1),cross=(140,6),rail=(140,6),front=(150,7.1),plan=(90,5),brace=(120,6)),
 5:dict(foot=(200,12.5),post=(180,8.8),strut=(160,8),tie=(150,8.8),cross=(150,7.1),rail=(150,7.1),front=(160,8.8),plan=(100,6),brace=(130,7.1))}
CHOSEN=4; SEC=LEV[CHOSEN]; FIT=1.18                      # FIT: pads, base plates, flanges, gussets and bolts over bare tube (A)
def model(sec=SEC):
    N={}; M=[]
    for s,k in ((1,'L'),(-1,'R')):
        for h,x in (('M',XM),('B',XR)): N.update({f'b{h}{k}':(x,s*YB,ZB),f'g{h}{k}':(x,s*YB,ZG),f'p{h}{k}':(x,s*YB,ZT),f'q{h}{k}':(x,s*YQ,ZQ),f't{h}{k}':(x,s*YT,ZT)})
        N[f'f{k}']=(XF,s*YT,ZT)
        for h in 'MB': M+=[(f'b{h}{k}',f'g{h}{k}','foot'),(f'g{h}{k}',f'p{h}{k}','post'),(f'b{h}{k}',f'q{h}{k}','strut'),(f'q{h}{k}',f't{h}{k}','strut'),(f'p{h}{k}',f't{h}{k}','tie'),(f'p{h}{k}',f'q{h}{k}','brace')]
        M+=[(f'tB{k}',f'tM{k}','rail'),(f'tM{k}',f'f{k}','rail'),(f'pM{k}',f'f{k}','front'),(f'qM{k}',f'f{k}','front'),(f'pB{k}',f'tM{k}','plan'),(f'pB{k}',f'pM{k}','plan'),(f'gB{k}',f'pM{k}','brace')]
    for h in 'MB': N[f'c{h}']=((XM if h=='M' else XR),0,(ZG+ZT)/2); M+=[(f'p{h}L',f'p{h}R','tie')]+[(f'{a}{h}{k}',f'c{h}','cross') for a in 'gp' for k in 'LR']
    return N,M
def mass(sec=SEC,parts=False):
    N,M=model(); m={}; cg=np.zeros(3)
    for a,b,g in M: 
        L=np.linalg.norm(np.subtract(N[a],N[b])); w=4*(sec[g][0]-sec[g][1])*sec[g][1]*1e-6*7850*L; m[g]=m.get(g,0)+w; cg+=w*(np.array(N[a])+N[b])/2
    t=sum(m.values()); return (t,cg/t,m) if parts else t
CASES={ # name: pads pushed, direction of the ground force on the frame (body axes)
 'side, mid pad':(['tML'],(0,-1,0)),'side, rear pad':(['tBL'],(0,-1,0)),'side, front pad':(['fL'],(0,-1,0)),'side with friction, mid pad':(['tML'],(.57,-.82,0)),'45 deg down, mid pad':(['tML'],(0,-.707,-.707)),'45 deg down, rear pad':(['tBL'],(0,-.707,-.707)),
 'on its back, front pads':(['fL','fR'],(0,0,-1)),'pitch back, rear pads':(['tBL','tBR'],(.8,0,-.6)),'pitch forward, front pad':(['fL'],(-.8,0,-.6))}
def run(name,sec=SEC,D=900.,n=3,bow=1/500.,keep=False):
    N,M=model(); pads,d=CASES[name]; d=np.array(d,float); d/=np.linalg.norm(d); nd={}; pos=[]
    def nid(p):
        k=tuple(np.round(np.array(p)*1e3,2))
        if k not in nd: nd[k]=len(nd)+1; pos.append(k)
        return nd[k]
    el={g:[] for g in sec}; e=0; o=[]; secs=[]
    for i,(a,b,g) in enumerate(M):
        A,B=np.array(N[a],float),np.array(N[b],float); u=(B-A)/np.linalg.norm(B-A); v=np.cross(u,(1,0,0) if abs(u[0])<.9 else (0,0,1)); v/=np.linalg.norm(v); L=np.linalg.norm(B-A)
        s=np.r_[0,.06,np.linspace(.15,.85,2*n-3),.94,1] if n>2 else np.linspace(0,1,2*n+1); q=[nid(A+(B-A)*t+v*L*bow*math.sin(math.pi*t)) for t in s]; E_=[]
        for j in range(n): e+=1; E_.append(f'{e},{q[2*j]},{q[2*j+1]},{q[2*j+2]}')
        o+=[f'*ELEMENT,TYPE=B32R,ELSET=M{i}',*E_]; h,t=sec[g]; secs+=[f'*BEAM SECTION,ELSET=M{i},MATERIAL=ST,SECTION=BOX',f'{h},{h},{t},{t},{t},{t}',','.join(f'{x:.6f}' for x in v)]
    base=[nid(N[k]) for k in N if k[0]=='b']; pd=[nid(N[k]) for k in pads]; T=np.eye(3); 
    # local axes at the pads: 1 along the push
    y=np.cross(d,(1,0,0) if abs(d[0])<.9 else (0,1,0)); y/=np.linalg.norm(y)
    I=['*NODE,NSET=NALL']+[f'{i+1},{p[0]},{p[1]},{p[2]}' for i,p in enumerate(pos)]+o+['*MATERIAL,NAME=ST','*ELASTIC',f'{E},0.3','*PLASTIC',f'{FY*CAL:.1f},0.',f'{FU*CAL:.1f},{EU}',f'{FU*CAL*1.02:.1f},0.3']+secs
    I+=['*NSET,NSET=BASE']+[f'{b},' for b in base]+['*NSET,NSET=PAD']+[f'{b},' for b in pd]+['*TRANSFORM,NSET=PAD,TYPE=R',','.join(f'{x:.6f}' for x in (*d,*y)),'*BOUNDARY']+[f'{b},1,3' for b in base]
    I+=['*STEP,NLGEOM,INC=500','*STATIC','.02,1.,1e-7,.05','*BOUNDARY']+[f'{b},1,1,{D}' for b in pd]+['*NODE PRINT,NSET=PAD','RF','*NODE PRINT,NSET=BASE,GLOBAL=YES','RF','*NODE PRINT,NSET=PAD','U','*EL PRINT,ELSET=EALL','PEEQ','*END STEP']
    k=I.index('*MATERIAL,NAME=ST'); I[k:k]=['*ELSET,ELSET=EALL']+[f'M{i},' for i in range(len(M))]
    SCR.mkdir(parents=True,exist_ok=True); fn=re.sub(r'\W+','_',name)+f'_{os.getpid()}'; (SCR/f'{fn}.inp').write_text('\n'.join(I)+'\n'); r=subprocess.run(['ccx','-i',fn],cwd=SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','CCX_NPROC_EQUATION_SOLVER':'1'})
    C=[(0,0,0,0.)]; RB=[]; cur=None; t=0; pf=0; R={}; pe=0
    for l in (SCR/f'{fn}.dat').read_text().split('\n'):
        if ' set ' in l and 'time' in l:
            w=l.split(); t=float(w[-1]); st=w[w.index('set')+1]; cur=('RF' if 'forces' in l else 'U' if 'displ' in l else 'PE',st)
        elif l.strip() and cur:
            v=[float(x) for x in re.findall(r'[-+]?\d+\.?\d*(?:E[-+]\d+)?',l)]
            if cur==('RF','PAD'): R.setdefault(t,[0,{},0.])[0]+=v[1]
            elif cur==('RF','BASE'): R.setdefault(t,[0,{},0.])[1][int(v[0])]=v[1:4]
            elif cur[0]=='PE' and t in R and len(v)==3: R[t][2]=max(R[t][2],v[-1])
    U=0; p=(0,0); out=[]; 
    for t in sorted(R): F=R[t][0]/1e3; x=D*t; U+=(x-p[0])*(F+p[1])/2e3; p=(x,F); out.append((round(x,1),round(F,1),round(U,1),round(R[t][2],4)))
    if not out: raise SystemExit(name+' failed\n'+r.stdout[-1500:])
    ip=max(range(len(out)),key=lambda i:out[i][1]); tb=sorted(R)[ip]; bs={k:[round(x/1e3) for x in R[tb][1][b]] for k,b in zip([k for k in N if k[0]=='b'],base)}
    if not keep: [f.unlink() for f in SCR.glob(fn+'.*')]
    return dict(curve_mm_kN_kJ_strain=out,peak_kN=out[ip][1],at_mm=out[ip][0],base_at_peak_kN=bs,done=round(sorted(R)[-1],3))
def at(c,x,j): a=np.array([(0,0,0,0)]+c['curve_mm_kN_kJ_strain']); return float(np.interp(x,a[:,0],a[:,j]))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if '=' not in x] or list(CASES); kw=dict(x.split('=') for x in sys.argv[1:] if '=' in x); n=int(kw.get('mesh',3)); ks=int(kw.get('t',CHOSEN)); sec=LEV[ks]; D=float(kw.get('D',900))
    m,cg,mp=mass(sec,True); print(f'{ks} t frame: bare tube {m:.0f} kg, with fittings {m*FIT:.0f}, centre {np.round(cg,2)}',{k:round(v) for k,v in mp.items()}); fn=H/'roll_frame_fe.json'
    for c in a:
        t0=time.time(); bw=float(kw.get('bow',500)); r=run(c,sec,D,n,1/bw); tag=c+('' if n==3 else f' | mesh {n}')+('' if bw==500 else f' | bow 1/{bw:.0f}')+f' | {ks} t'
        print(f"{tag}: peak {r['peak_kN']:.0f} kN at {r['at_mm']:.0f} mm; force / energy at 100, 300, 600, 900 mm "+', '.join(f'{at(r,x,1):.0f}/{at(r,x,2):.0f}' for x in (100,300,600,900))+f"; strain {at(r,300,3):.3f}; done {r['done']}; base {r['base_at_peak_kN']}; {time.time()-t0:.0f} s",flush=True)
        if kw.get('save','1')=='1': J=json.load(open(fn)) if fn.exists() else {}; J[tag]=r; json.dump(J,open(fn,'w'))
