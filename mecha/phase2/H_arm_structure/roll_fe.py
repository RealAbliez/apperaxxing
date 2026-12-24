"""Boom in the roll-over case. (1) elastic plate stress for 1.6 MN in any direction at the elbow and for the forces of the roll runs, by adding unit loads of fem.py; (2) elastic-plastic push sideways at the elbow until the open fork gives way: solid elements cut from the CAD body, half model, small displacements. 'free': the pin gives the cheeks no hold against tilting; 'held': pin and cheeks are one body. The truth lies between.
Steel: 690 MPa, rising 60 MPa up to 8 % strain (assumed). Run: python roll_fe.py elastic boom42 | python roll_fe.py push 60 free"""
import sys,json,re,subprocess,os,numpy as np; from design import *; import fe,fem,combine as C,roll; from fe import vm; from statics import solve
FN=HERE/'roll_fe.json'; save=lambda k,v:FN.write_text(json.dumps({**(json.load(open(FN)) if FN.exists() else {}),k:v},indent=1)); q=POSES['walking']; g=geo(q); SH=dict(S=0.,W=0.,E=0.)
def elastic(name):
    R=C.Res(name); M=np.stack([R.vec(*C.partload('boom',q,[('stick',g['E'],e)],g=g,share=SH),q[0]) for e in np.eye(3)],1); A=R.S[:,:,:,1].mean(2).reshape(len(R.names),-1); D=[r['F_kN'] for r in json.load(open(HERE/'roll_loads.json')) if r['at'] and r['part']=='boom']; o={}
    for n,FF in (('1.6 MN any direction',1600*roll.sphere(200)),('roll runs',np.array(D+[[a,-b,c] for a,b,c in D],float))):
        v=np.array([vm((M@f@A).reshape(-1,6)) for f in FF]); b=v.max(0); w=v.argmax(0); o[n]={}
        for p in dict.fromkeys(R.el):
            e=np.nonzero((R.el==p)&R.clear)[0]
            if len(e): i=e[b[e].argmax()]; o[n][p]=dict(MPa=round(float(b[i])),at=R.cen[i].round().tolist(),F=np.round(FF[w[i]]).tolist())
        print(n); [print('   ',p,x) for p,x in sorted(o[n].items(),key=lambda t:-t[1]['MPa'])]
    save(f'elastic {name}',o)
def push(size,kind,top=2.2,x0=1300.):
    """solid model of the outer boom from the CAD body: s > x0, one half; clamped at x0; plane y = 0 antisymmetric (in-plane movements zero)"""
    import cadquery as cq,gmsh,layout as LY; w=LY.boom(); 
    if kind=='held': w=w.union(LY.disc(fem.E_,75.,-262.,262.,PIN_BORE))
    w=w.intersect(cq.Workplane('XY').box(3000,2000,3000,centered=(False,False,True)).translate((x0,0,0))); f=str(fe.SCR/f'roll_{kind}.step'); cq.exporters.export(w,f); gmsh.initialize(); O=gmsh.option.setNumber; O('General.Terminal',0); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize(); print('solids',len(gmsh.model.getEntities(3)))
    for k,v in (('MeshSizeMax',size),('MeshSizeMin',size/3),('Algorithm3D',1),('SecondOrderLinear',1)): O('Mesh.'+k,v)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); ids,xyz,_=gmsh.model.mesh.getNodes(); X=np.zeros((int(ids.max())+1,3)); X[ids.astype(int)]=np.reshape(xyz,(-1,3)); E=np.concatenate([np.array(c,int).reshape(-1,10) for ty,c in zip(*gmsh.model.mesh.getElements(3)[::2]) if ty==11]); gmsh.finalize(); E=E[:,[0,1,2,3,4,5,6,7,9,8]]
    us=np.unique(E); x=X[us]; r=np.hypot(x[:,0]-fem.E_[0],x[:,2]-fem.E_[1]); bore=us[(abs(r-75)<1)&(x[:,1]>261)] if kind=='free' else us[(abs(r-75)<1)&(x[:,1]>200)]; cen=X[E[:,:4]].mean(1); name=f'roll_{kind}{size:g}'; print(kind,len(E),'elements',len(us),'nodes',len(bore),'loaded nodes')
    o=['*NODE,NSET=NALL']+[f'{i},{a:.4f},{b:.4f},{c:.4f}' for i,(a,b,c) in zip(us,X[us])]; pin=(np.hypot(cen[:,0]-fem.E_[0],cen[:,2]-fem.E_[1])<75)&(kind=='held'); rows=lambda K:[','.join(map(str,K[i:i+12]))+',' for i in range(0,len(K),12)]
    for n,m in (('A',~pin),('C',pin)):
        if m.any(): o.append(f'*ELEMENT,TYPE=C3D10,ELSET={n}'); o+=[f'{k+1},'+','.join(map(str,E[k])) for k in np.nonzero(m)[0]]
    for n,s in (('A',690.),('C',900.)):
        if n=='A' or pin.any(): o+=[f'*MATERIAL,NAME={n}','*ELASTIC','210000.,0.3','*PLASTIC',f'{s},0.',f'{s+60},0.08',f'{s+61},1.',f'*SOLID SECTION,ELSET={n},MATERIAL={n}']
    o+=['*NSET,NSET=TIP']+rows(bore)+['*BOUNDARY']+[f'{n},1,3' for n in us[x[:,0]<x0+.1]]+[f'{n},{d}' for n in us[(x[:,1]<.1)&(x[:,0]>=x0+.1)] for d in (1,3)]
    o+=['*STEP,INC=300','*STATIC','0.1,1.,0.001,0.05','*CLOAD']+[f'{n},2,{top*8e5/len(bore):.6g}' for n in bore]+['*NODE PRINT,NSET=TIP','U','*EL PRINT,ELSET=A','PEEQ','*END STEP']; (fe.SCR/f'{name}.inp').write_text('\n'.join(o)+'\n')
    r=subprocess.run(['ccx','-i',name],cwd=fe.SCR,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1'}); T={}; mode=''
    for l in open(fe.SCR/f'{name}.dat'):
        if 'time' in l: t=float(l.split()[-1]); mode='U' if 'displ' in l else 'P'; T.setdefault(t,dict(u=[],pe=[])); continue
        c=l.split()
        if mode=='U' and len(c)==4: T[t]['u'].append(float(c[2]))
        elif mode=='P' and len(c)==3: T[t]['pe'].append((float(c[2]),int(c[0])-1))
    cur=[]
    for t,d in sorted(T.items()):
        if d['pe']: p=max(d['pe']); cur.append(dict(force_MN=round(1.6*top*t,2),elbow_mm=round(float(np.mean(d['u'])),1),strain=round(p[0],4),at=cen[p[1]].round().tolist(),yielded=round(sum(v>1e-4 for v,_ in d['pe'])/len(d['pe']),3)))
    print('job ended' if 'Job finished' in r.stdout else 'no balance found beyond the last line'); [print('   ',c) for c in cur]; save(f'push {kind} {size:g}',cur)
if __name__=='__main__':
    if sys.argv[1]=='elastic': elastic(sys.argv[2])
    else: push(float(sys.argv[2]),sys.argv[3])
