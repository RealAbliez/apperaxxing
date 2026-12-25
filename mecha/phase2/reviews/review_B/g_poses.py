"""Review B, recheck 1: effect of package E's pose file, which changed at 23:18 on 24 Dec while this recheck ran. W4 peaks with the new file, and with the poses cached by G only (no outline poses). Run: python g_poses.py"""
import json,numpy as np,g_loads as L,g_tibia as T,g_coxa as C; from g_fe import *
O={}; z=lambda f:np.load(SCR.parent/f'{f}.npz')
def Model(f): m=Sh.__new__(Sh); q=z(f); m.bot,m.top,m.px,m.pt,m.name,m.d=[q[k] for k in('bot','top','px','pt','name','d')]; return m
a=L.W4(); r=lambda p:(p['r']>.92)&(p['r']<2.06); b=L.pick(a,r(a)); c=L.W4(outline=False)
for part,M,f in(('tibia',T,'gt_45_18'),('coxa',C,'gc_50_28')):
    m=Model(f); sk=M.skip(m)
    for n,p in(('new pose file',a),('same, reach 0.92 to 2.06 m only',b),('without the outline poses',c)):
        A=M.fac(p); A=A[:,prune(A)]; t=m.table(A,sk,3,(1.,))[1.]; O[f'{part}, {n}']=t; print(part,n,p['r'].min().round(2),p['r'].max().round(2),t,flush=True)
json.dump(O,open(H/'g_poses.json','w'),indent=1)
