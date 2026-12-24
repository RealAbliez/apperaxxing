import sys; sys.path.insert(0,'/home/user/apperaxxing/mecha/phase2/reviews/review_D')
from rc_loads import *
H_,K_=Part('hitch_f'),Part('stick_c'); B_=Part('boom_c')
fl=lambda P,k:[P.sl[P.sk.index(k),c,P.names.index(k+' '+x+'m')] for c,x in enumerate('xz')]
a,b=fl(H_,'W'),fl(K_,'W'); print('bore slope per 100 kNm: hitch W',a,'stick W',b); L=271-175; print('pin force line y, mm (elastic parts, tight pin):',[round(271-L*sb/(sa+sb)) for sa,sb in zip(a,b)])
a,b=fl(B_,'E'),fl(K_,'E'); print('elbow: boom',a,'stick',b); L=296-198; print('y',[round(296-L*sb/(sa+sb)) for sa,sb in zip(a,b)])
