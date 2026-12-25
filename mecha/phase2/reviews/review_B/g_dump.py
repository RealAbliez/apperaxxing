"""Review B: dumps package G's plate outlines and fixed dimensions once, as data. Run: python g_dump.py"""
import sys,json,pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'G_leg_structure'))
import numpy as np; import design as d
j=lambda o:o.tolist() if hasattr(o,'tolist') else (list(o) if isinstance(o,(tuple,set)) else float(o))
q=lambda P:[{k:v for k,v in p.items()} for p in P]
R=dict(tibia=q(d.tibia_plates()),coxa=q(d.coxa_plates()),femur=q(d.femur_plates()),bay=q(d.bay_plates('std')),bayL1=q(d.bay_plates('L1')),bayL2=q(d.bay_plates('L2')),PIN=d.A.PIN,CO=d.CO,BY=d.BY,TI=d.TI,XL=d.XL,YL=d.YL,EYEK=d.A.EYEK,EYE=d.A.EYE,EH=d.A.EH,BASE=d.BASE_H,LKY=d.LKY,FW=d.A.FW,FD=d.A.FD,LK=d.LK,CX=d.CX)
json.dump(R,open(H/'g_plates.json','w'),default=j); print({k:len(v) for k,v in R.items() if isinstance(v,list)},R['PIN'])
