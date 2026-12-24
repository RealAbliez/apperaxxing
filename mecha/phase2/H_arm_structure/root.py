"""Closing welds that can only be made from outside: root of a one-sided full-penetration weld, class 71 (with ultrasonic test), against the same life. Writes root.json. Run: python root.py stick34 boom42"""
import sys,json; from dyn import *; import dyn
if __name__=='__main__':
    O={}; dyn.CAT['flush']=(71.,71.,80.)
    for n in sys.argv[1:]:
        R=C.Res(n); S,info=toes(R); last={'boom':('foot diaphragm','closing plate'),'stick':('rear plate',),'hitch':()}[R.part]
        for p in last:
            q=[i for i,x in enumerate(info) if x[4]==2 and p in (x[0],*x[2])]; r,_=life(R,TS=(S[np.stack([2*np.array(q),2*np.array(q)+1],1).ravel()],[info[i] for i in q]),top=1,verbose=False); O[f'{n} {p}']=r[0]; print(n,p,r[0])
    json.dump(O,open(HERE/'root.json','w'),indent=1)
