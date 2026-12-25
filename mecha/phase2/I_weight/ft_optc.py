"""Option C: what closer leg stations or a narrower stance do to the machine that has lost one leg on 25 deg. Package D's stability_d.py, read only, with its 0.05 m and 0.05 g allowances and leaning 21 deg; centre of mass from its own file.
'limit t' is the mass at which the worst foot reaches 373 kN (best load sharing), so it compares variants only; package E's mass limits come from its own model. Run: python ft_optc.py. Writes results_ft_optc.json"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; sys.dont_write_bytecode=True
import json,pathlib,time; H=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(H.parent/'D_cockpit_safety'),str(H.parent/'common')]
import stability_d as SD, numpy as np; F=SD.F0.copy(); cg=SD.cg.copy(); O={}; t0=time.time()
for nm,dx,dy,up in (('as filed',0,0,.20),('as filed, 0.30 m uphill (package E new setting)',0,0,.30),('stations 0.2 m closer (body 0.6 m shorter), 0.30 uphill',.2,0,.30),('stations 0.4 m closer (body 1.2 m shorter), 0.30 uphill',.4,0,.30),('feet 0.2 m further in each side, 0.30 uphill',0,.2,.30),('feet 0.4 m further in each side, 0.30 uphill',0,.4,.30)):
    c=F[:,0].mean(); r=(9.5-3*dx)/9.5; SD.F0=np.c_[c+(F[:,0]-c)*r,np.sign(F[:,1])*(np.abs(F[:,1])-dy)]; a=SD.case(25,21,up=up,load=True,az=range(0,360,30)); O[nm]=dict(margin_m=round(float(a[0]),2),worst_foot_kN_per_t=round(float(a[1]/SD.W*9.81),2),limit_t=round(float(373*SD.W/9.81/a[1]),1)); print(nm,O[nm],f'{time.time()-t0:.0f} s',flush=True)
json.dump(O,open(H/'results_ft_optc.json','w'),indent=1)
