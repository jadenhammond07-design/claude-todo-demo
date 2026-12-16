# 3 thumbnails for the 4x100 video (1280x720), 3D sprinter renders + relay graphics
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC='../evolution/renders'
W,H=1280,720
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,122,26); WHT=(255,255,255); BK=(9,11,20); GOLD=(255,200,40); RED=(235,40,40)
LC=[(64,160,255),(60,220,120),(255,197,49),(255,90,60)]
def load(n,box,size): return Image.open(f'{SRC}/{n}.png').convert('RGB').crop(box).resize(size,Image.LANCZOS)
def fade(w,h,x0,x1,left=True):
    xs=np.arange(w); r=np.clip((xs-x0)/(x1-x0),0,1); m=np.repeat((r if left else 1-r)[None,:],h,0)
    return Image.fromarray((m*255).astype(np.uint8))
def T(d,xy,s,f,fill,a='mm',sw=10,sf=BK): d.text(xy,s,font=f,fill=fill,anchor=a,stroke_width=sw,stroke_fill=sf)
def shadowtext(im,xy,s,f,fill,a='mm',sw=10):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.text((xy[0]+8,xy[1]+10),s,font=f,fill=(0,0,0,210),anchor=a,stroke_width=sw,stroke_fill=(0,0,0,210))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); d=ImageDraw.Draw(im); T(d,xy,s,f,fill,a,sw)
def logo(d):
    d.text((28,36),'SLIDER',font=AN(38),fill=WHT,anchor='lm',stroke_width=3,stroke_fill=BK); d.text((30,68),'ACADEMY',font=RU(15),fill=OR,anchor='lm',stroke_width=2,stroke_fill=BK)
def base(n,box,x,w):
    im=Image.new('RGBA',(W,H),BK+(255,)); r=load(n,box,(w,H)); b=Image.new('RGB',(W,H),BK); b.paste(r,(x,0))
    im.paste(b.convert('RGBA'),(0,0),fade(W,H,x,x+140,True)); return im
def baton(im,cx,cy,ang,L=230,w=46,col=OR):
    S=Image.new('RGBA',(L+60,L+60),(0,0,0,0)); d=ImageDraw.Draw(S)
    d.rounded_rectangle((30,(L+60)/2-w/2,30+L,(L+60)/2+w/2),w//2,fill=col,outline=BK,width=6)
    d.line([(60,(L+60)/2-w/4),(30+L-30,(L+60)/2-w/4)],fill=(255,190,120),width=6)
    S=S.rotate(ang,resample=Image.BICUBIC); im.alpha_composite(S,(int(cx-S.size[0]/2),int(cy-S.size[1]/2)))
# A: THIS IS WHY / YOU LOSE + dropped baton
im=base('s2',(380,260,1820,2060),600,576)
d=ImageDraw.Draw(im,'RGBA')
for i,y in enumerate((560,600,640)): d.line([(560,y),(760,y-30)],fill=OR+(150,),width=6)
baton(im,640,560,-28,260,52)
d=ImageDraw.Draw(im)
for k in range(3): d.arc((560-k*26,470-k*26,720+k*26,650+k*26),200,320,fill=WHT,width=6)
shadowtext(im,(330,170),'THIS IS WHY',AN(96),WHT)
shadowtext(im,(330,340),'YOU LOSE',AN(170),OR,sw=12)
d=ImageDraw.Draw(im)
logo(d); im.convert('RGB').save('../../relay-thumb-A.jpg',quality=93)
# B: PERFECT 4x100 with mini relay track
im=base('s4',(260,140,1980,1960),640,680)
d=ImageDraw.Draw(im)
cx,cy,Ls,R=320,545,190,70
for k,c in ((0,(150,58,44)),):
    d.rounded_rectangle((cx-Ls/2-R-40,cy-R-40,cx+Ls/2+R+40,cy+R+40),R+40,fill=c)
d.rounded_rectangle((cx-Ls/2-R,cy-R,cx+Ls/2+R,cy+R),R,fill=(22,52,36))
def tp(s,r):
    xr=cx+Ls/2; xl=cx-Ls/2
    if s<100: a=math.pi/2-math.pi*s/100; return (xr+r*math.cos(a),cy+r*math.sin(a))
    if s<200: return (xr-Ls*(s-100)/100,cy-r)
    if s<300: a=-math.pi/2-math.pi*(s-200)/100; return (xl+r*math.cos(a),cy+r*math.sin(a))
    return (xl+Ls*(s-300)/100,cy+r)
for i in range(4): d.line([tp(i*100+k,R+20) for k in range(0,101,2)],fill=LC[i],width=16,joint='curve')
shadowtext(im,(310,130),'THE PERFECT',AN(88),WHT)
shadowtext(im,(310,275),'4x100',AN(190),OR,sw=12)
d=ImageDraw.Draw(im); logo(d); im.convert('RGB').save('../../relay-thumb-B.jpg',quality=93)
# C: 12s ON ANCHOR?
im=base('s3',(380,80,1780,1980),700,531)
d=ImageDraw.Draw(im,'RGBA')
shadowtext(im,(350,190),'12s',AN(250),RED,sw=12)
shadowtext(im,(350,420),'ON ANCHOR?',AN(120),WHT)
d=ImageDraw.Draw(im)
L=Image.new('RGBA',(420,110),(0,0,0,0)); dl=ImageDraw.Draw(L); dl.rounded_rectangle((4,4,416,106),18,outline=OR,width=10); dl.text((210,55),'NAH.',font=AN(80),fill=OR,anchor='mm')
L=L.rotate(-8,expand=True,resample=Image.BICUBIC); im.alpha_composite(L,(140,520))
d=ImageDraw.Draw(im); logo(d); im.convert('RGB').save('../../relay-thumb-C.jpg',quality=93)
