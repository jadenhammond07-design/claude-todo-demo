from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, math
W,H=1280,720
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,122,26); WHT=(250,250,250); BK=(10,10,12); GOLD=(255,197,49)
def t(d,xy,s,f,fill,a='mm',sw=8): d.text(xy,s,font=f,fill=fill,anchor=a,stroke_width=sw,stroke_fill=BK)
def logo(d):
    d.text((30,40),'SLIDER',font=AN(40),fill=WHT,anchor='lm',stroke_width=3,stroke_fill=BK); d.text((32,74),'ACADEMY',font=RU(16),fill=OR,anchor='lm')
def runner(d,cx,cy,s,col,w):
    P=lambda x,y:(cx+x*s,cy+y*s)
    d.ellipse([P(0.18,-1.02),P(0.42,-0.78)],fill=col)
    d.line([P(0.26,-0.76),P(0.0,-0.2)],fill=col,width=w)
    d.line([P(0.0,-0.2),P(0.45,0.05),P(0.38,0.55)],fill=col,width=w); d.line([P(0.0,-0.2),P(-0.3,0.2),P(-0.65,0.25)],fill=col,width=w)
    d.line([P(0.2,-0.62),P(0.5,-0.45),P(0.7,-0.65)],fill=col,width=w); d.line([P(0.2,-0.62),P(-0.15,-0.4),P(-0.25,-0.15)],fill=col,width=w)
# A: split 1896 sepia vs today
im=Image.new('RGB',(W,H),BK); d=ImageDraw.Draw(im)
d.rectangle((0,0,640,H),fill=(92,74,52)); rng=np.random.default_rng(2)
a=np.array(im).astype(np.float32); a[:, :640]+=rng.normal(0,10,(H,640,1)); im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
d.polygon([(600,0),(W,0),(W,H),(680,H)],fill=(20,14,10))
for k in range(10): d.line([(760+k*60,H),(900+k*60,0)],fill=(40,22,10),width=3)
runner(d,330,470,200,(40,30,22),22); runner(d,960,470,220,OR,24)
for k in range(5): d.line([(700-k*10,300+k*45),(800-k*10,300+k*45)],fill=OR,width=6)
t(d,(320,110),'1896',AN(120),(235,215,180)); t(d,(960,110),'NOW',AN(120),WHT)
t(d,(320,630),'12.0',AN(150),(235,215,180)); t(d,(960,630),'9.58',AN(150),GOLD)
d.ellipse((560,280,720,440),fill=OR,outline=BK,width=6); t(d,(640,360),'VS',AN(70),BK,sw=0)
logo(d); im.save('evolution-thumb-A.jpg',quality=92)
# B: "HOW DID WE GET THIS FAST?" with record line plunging
im=Image.new('RGB',(W,H),BK); d=ImageDraw.Draw(im)
g=np.zeros((H,W,3),np.float32); yy,xx=np.mgrid[0:H,0:W]; e=np.exp(-(((xx-900)/500)**2+((yy-420)/300)**2)); g[...,0]=e*90; g[...,1]=e*40; g[...,2]=e*8
im=Image.fromarray(np.clip(np.array(im)+g,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
pts=[(80,200),(260,250),(400,280),(560,320),(700,360),(820,420),(940,470),(1060,560),(1200,660)]
d.line(pts,fill=OR,width=16,joint='curve')
for p in pts[::2]: d.ellipse((p[0]-12,p[1]-12,p[0]+12,p[1]+12),fill=WHT)
t(d,(90,180),'10.6',AN(70),WHT,a='lm'); t(d,(1210,620),'9.58',AN(90),GOLD,a='rm')
t(d,(640,90),'HOW DID WE GET',AN(96),WHT); t(d,(640,210),'THIS FAST?',AN(150),OR)
t(d,(90,650),'1912 TO 2009',RU(40),WHT,a='lm',sw=4)
logo(d); im.save('evolution-thumb-B.jpg',quality=92)
# C: FASTEST GEN EVER? with motion runner + phone
im=Image.new('RGB',(W,H),(14,10,8)); d=ImageDraw.Draw(im)
for k in range(40): y=40+k*17; d.line([(0,y),(W*0.55-(k%5)*40,y)],fill=(40,20,8),width=5)
runner(d,420,450,300,OR,28)
d.rounded_rectangle((830,150,1110,640),36,fill=(20,20,24),outline=WHT,width=8)
d.polygon([(930,330),(930,450),(1030,390)],fill=OR)
t(d,(970,560),'240 FPS',RU(30),WHT,sw=3)
t(d,(640,90),'THE FASTEST',AN(110),WHT); t(d,(640,640),'GENERATION EVER?',AN(110),GOLD)
logo(d); im.save('evolution-thumb-C.jpg',quality=92)
