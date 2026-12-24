"""Roll-over: can the boom reach the cab? Smallest distance of arm parts to the cab with the boom at the walking angle, at its upper stop and pushed past it (as if a cylinder had broken), with the boom bent sideways towards the cab. Writes roll_cab.json"""
import json,cadquery as cq,numpy as np; from design import *; import layout as LY
q=POSES['walking']; cab=[d['cab'] for d in LY.context() if isinstance(d,dict) and 'cab' in d][0]; cab=cab.val() if hasattr(cab,'val') else cab; O={}
S0=cq.Vector((LY.AX+S[0])*1e3,0,S[1]*1e3)
for a in (66.5,78.24,85,90,95,100,105,110,115):
    d=rad(a)-q[0]; p=LY.parts((q[0]+d,q[1]+d,q[2]+d),hose=False)
    for mm in (0,25,100,300):          # sideways movement of the elbow towards the cab, turned about the shoulder
        r={}
        for n,s in p.items():
            if n.startswith(('lift cylinder','lift base')): continue
            s=s.val() if hasattr(s,'val') else s; s=s.rotate(S0,S0+cq.Vector(math.sin(rad(a)),0,-math.cos(rad(a))),-math.degrees(mm/2650)) if mm else s; r[n]=s.distance(cab)
        if mm and a==78.24 and mm==100: c=(p['boom'].val() if hasattr(p['boom'],'val') else p['boom']).rotate(S0,S0+cq.Vector(math.sin(rad(a)),0,-math.cos(rad(a))),-math.degrees(mm/2650)).BoundingBox(); print('check, boom y range',round(c.ymin),round(c.ymax))
        k=min(r,key=r.get); O[f'{a} deg, elbow {mm} mm sideways']=(k,round(r[k])); print(a,mm,k,round(r[k]),'boom',round(r['boom']))
json.dump(O,open(HERE/'roll_cab.json','w'),indent=1)
