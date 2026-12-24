"""Adds the 'work in progress' band to a picture. Usage: python label.py IN.png OUT.png "title" "note" [key]"""
import sys; from PIL import Image,ImageDraw,ImageFont; import matplotlib
f=lambda s,b='':ImageFont.truetype(matplotlib.get_data_path()+f'/fonts/ttf/DejaVuSans{b}.ttf',s); a=Image.open(sys.argv[1]).convert('RGB'); W,H=a.size; o=Image.new('RGB',(W,H+92),(24,27,31)); o.paste(a,(0,0)); d=ImageDraw.Draw(o)
d.text((28,H+16),sys.argv[3],font=f(24,'-Bold'),fill=(255,255,255)); d.text((28,H+52),sys.argv[4],font=f(17),fill=(196,201,207)); t='WORK IN PROGRESS'; w=d.textlength(t,font=f(18,'-Bold')); d.rounded_rectangle((W-w-60,H+16,W-28,H+48),6,fill=(232,130,20)); d.text((W-w-44,H+21),t,font=f(18,'-Bold'),fill=(20,20,20))
if len(sys.argv)>5:
    y=28
    for c,s in (((58,112,176),'Shape worked out in detail (being checked)'),((232,140,40),'New roll frame'),((172,174,176),'Size only, not detailed yet')): d.rectangle((28,y,54,y+26),fill=c); d.text((66,y+2),s,font=f(19),fill=(35,38,42)); y+=38
o.save(sys.argv[2])
