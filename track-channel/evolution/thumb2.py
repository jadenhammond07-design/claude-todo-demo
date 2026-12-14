# v2 thumbnails: 3D Slider Academy sprinter renders + bold 2-4 word text (1280x720)
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SRC=sys.argv[1]  # folder with s2.png s3.png s4.png (2160x2160 renders)
W,H=1280,720
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,122,26); WHT=(255,255,255); BK=(8,8,10); GOLD=(255,200,40); RED=(235,40,40)
def load(n,box,size):
    im=Image.open(f'{SRC}/{n}.png').convert('RGB').crop(box); return im.resize(size,Image.LANCZOS)
def sepia(im,seed=1):
    a=np.array(im).astype(np.float32).mean(2); a=(a-a.mean())*1.15+a.mean()
    rng=np.random.default_rng(seed); a+=rng.normal(0,12,a.shape)
    out=np.stack([a*1.08+18,a*0.9+6,a*0.66-4],2); return Image.fromarray(out.clip(0,255).astype(np.uint8))
def fade(w,h,x0,x1,left=True):
    m=np.zeros((h,w),np.float32); xs=np.arange(w)
    r=np.clip((xs-x0)/(x1-x0),0,1); m[:]=(r if left else 1-r)[None,:]
    return Image.fromarray((m*255).astype(np.uint8))
def T(d,xy,s,f,fill,a='mm',sw=10,sf=BK): d.text(xy,s,font=f,fill=fill,anchor=a,stroke_width=sw,stroke_fill=sf)
def shadowtext(im,xy,s,f,fill,a='mm',sw=10):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.text((xy[0]+8,xy[1]+10),s,font=f,fill=(0,0,0,200),anchor=a,stroke_width=sw,stroke_fill=(0,0,0,200))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(8))); d=ImageDraw.Draw(im); T(d,xy,s,f,fill,a,sw)
def logo(d):
    d.text((28,36),'SLIDER',font=AN(38),fill=WHT,anchor='lm',stroke_width=3,stroke_fill=BK); d.text((30,68),'ACADEMY',font=RU(15),fill=OR,anchor='lm',stroke_width=2,stroke_fill=BK)
def speedlines(d,x0,x1,y0,y1,n,col,seed=3):
    rng=np.random.default_rng(seed)
    for _ in range(n):
        y=rng.uniform(y0,y1); L=rng.uniform(80,260); x=rng.uniform(x0,x1)
        d.line([(x,y),(x+L,y)],fill=col+(int(rng.uniform(90,200)),),width=int(rng.uniform(3,7)))
# side-view sprinter crop (s2): body roughly x 250-950, y 150-1000 at 1080 scale -> 2160: double
RUN=lambda n,h: load(n,(300,180,1960,2000),(int(h*1660/1820),h))
# ---------------- A: 1896 (sepia ghost) vs NOW (full colour) ----------------
im=Image.new('RGBA',(W,H),BK+(255,))
body=lambda: load('s2',(380,260,1820,2060),(576,720))
old=ImageEnhance.Brightness(sepia(body())).enhance(0.85)
bg_old=Image.new('RGB',(W,H),(70,52,34)); bg_old.paste(old,(30,0))
im.paste(bg_old.convert('RGBA'),(0,0),fade(W,H,580,690,False))
nw=Image.new('RGB',(W,H),BK); nw.paste(body(),(690,0))
im.paste(nw.convert('RGBA'),(0,0),fade(W,H,600,720,True))
d=ImageDraw.Draw(im,'RGBA'); speedlines(d,600,820,230,560,24,OR)
pts=[(650,0),(620,180),(670,300),(610,460),(660,580),(630,720)]
d.line(pts,fill=OR,width=14,joint='curve')
d=ImageDraw.Draw(im); d.rounded_rectangle((60,440,240,510),14,fill=(240,220,185)); T(d,(150,475),'1896',AN(56),BK,sw=0)
d.rounded_rectangle((1060,440,1220,510),14,fill=OR); T(d,(1140,475),'NOW',AN(56),BK,sw=0)
shadowtext(im,(230,610),'12.0',AN(170),(240,220,185),sw=12)
shadowtext(im,(1040,610),'9.58',AN(190),GOLD,sw=12)
d=ImageDraw.Draw(im); logo(d); im.convert('RGB').save('evolution-thumb-A.jpg',quality=93)
# ---------------- B: WHY ARE WE SO FAST? record line crashing down ----------------
im=Image.new('RGBA',(W,H),BK+(255,))
r=load('s4',(260,140,1980,1960),(680,720)); base=Image.new('RGB',(W,H),BK); base.paste(r,(600,0))
im.paste(base.convert('RGBA'),(0,0),fade(W,H,600,760,True))
d=ImageDraw.Draw(im,'RGBA')
pts=[(40,340),(150,350),(230,362),(300,378),(380,400),(450,420),(520,455),(570,500),(610,590),(640,700)]
for w,c in ((30,(0,0,0,180)),(18,OR+(255,))): d.line(pts,fill=c,width=w,joint='curve')
for p in pts[::3]: d.ellipse((p[0]-11,p[1]-11,p[0]+11,p[1]+11),fill=WHT)
shadowtext(im,(60,300),'10.6',AN(64),WHT,a='lm',sw=6); shadowtext(im,(470,640),'9.58',AN(90),GOLD,a='mm',sw=8)
shadowtext(im,(330,100),'WHY ARE WE',AN(92),WHT)
d=ImageDraw.Draw(im); d.rotate=None
shadowtext(im,(330,215),'SO FAST?',AN(130),OR,sw=12)
d=ImageDraw.Draw(im); T(d,(60,395),'1912',RU(30),(170,170,175),a='lm',sw=3); logo(d)
im.convert('RGB').save('evolution-thumb-B.jpg',quality=93)
# ---------------- C: FASTEST GEN EVER? front sprinter + phone ----------------
im=Image.new('RGBA',(W,H),BK+(255,))
r=load('s3',(380,80,1780,1980),(531,720)); base=Image.new('RGB',(W,H),BK); base.paste(r,(375,0))
m=fade(W,H,375,470,True); m2=fade(W,H,810,906,False); m=Image.fromarray(np.minimum(np.array(m),np.array(m2)))
im.paste(base.convert('RGBA'),(0,0),m)
d=ImageDraw.Draw(im,'RGBA')
# phone with glow on the right
g=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(g); dg.rounded_rectangle((960,170,1210,640),40,fill=OR+(150,)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
d=ImageDraw.Draw(im); d.rounded_rectangle((975,185,1195,625),34,fill=(18,18,22),outline=WHT,width=7)
d.polygon([(1055,350),(1055,460),(1145,405)],fill=OR); T(d,(1085,560),'240 FPS',RU(26),WHT,sw=3)
shadowtext(im,(200,250),'FASTEST',AN(120),WHT); shadowtext(im,(200,400),'GEN',AN(170),GOLD,sw=12); shadowtext(im,(200,545),'EVER?',AN(120),OR)
d=ImageDraw.Draw(im); logo(d); im.convert('RGB').save('evolution-thumb-C.jpg',quality=93)
