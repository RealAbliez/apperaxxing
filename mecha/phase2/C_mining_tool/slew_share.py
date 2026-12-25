"""Package C: share of cutting time by slew angle, for the fatigue spectrum (D-71), from the cutting pattern of report section 2: stations 2.2 m apart, webs at drum centre x 5.8 and 6.2, strips at y 0 and +/-0.72, slew axis x 1.0, drum 0.80 m wide.
Time goes with rock volume (same rock, same feed). Side strips are only needed where a face ends at a wall and the machine must clear ground for its own feet. Run: python slew_share.py. Writes slew_share_data.json"""
import json,math,arm as A
AX,WD,P,ST=1.0,.80,.72,2.2; an=lambda x,y:math.degrees(math.atan2(y,x-AX)); O={}
o={x:round(an(x,P),1) for x in (5.8,6.2)}; mid=WD; side=(ST-WD)/2; O['angles']=o; O['share, middle strip first']=[round(v/ST,2) for v in (side,mid,side)]; print('swing of the side strips, deg, by web:',o,'; share right/middle/left, middle strip cut first:',O['share, middle strip first'],'; if a side strip comes first it takes',round(.8/ST,2))
FOOT=3.4+math.sqrt(.6/math.pi); HALF=ST/2
s=[]; y=HALF
while y<min(FOOT,3.6): w=min(P,min(FOOT,3.6)-y); s.append((round(an(5.8 if y+w/2<2.7 else 5.5,y+w-.4),1),round(w,2))); y+=w
extra=sum(w for _,w in s); print(f'ground to clear for the outer feet: to y {FOOT:.2f} m; from the station {HALF} m; side strips at one closed end (deg, width m):',s,f'= {extra:.2f} m'); O['side strips, closed end']=s; O['share of time in side strips']={}
for W_ in (12,18,30):
    r=[round(k*extra/W_,2) for k in (1,2)]; O['share of time in side strips'][W_]=r; print(f'  lift {W_} m wide: one closed end {r[0]:.0%}, both ends {r[1]:.0%}, open face 0 %')
json.dump(O,open(A.HERE/'slew_share_data.json','w'),indent=1)
