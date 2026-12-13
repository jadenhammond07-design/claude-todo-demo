import numpy as np, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
W,H,FPS,DUR=1920,1080,30,10.0
N=int(FPS*DUR)
os.makedirs('f',exist_ok=True)
random.seed(3); np.random.seed(3)
UP='/root/.claude/uploads/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/a1cfbb82-image.jpg'

# ---- logo cutout (remove white background connected to the edges)
src=Image.open(UP).convert('RGB')
big=src.resize((src.width*4,src.height*4),Image.LANCZOS)
big=ImageEnhance.Sharpness(big).enhance(1.6)
a=np.array(big).astype(int)
white=(a.min(axis=2)>232)
from collections import deque
h,w=white.shape; bg=np.zeros_like(white); q=deque()
for x in range(w):
    for y in (0,h-1):
        if white[y,x]: bg[y,x]=1; q.append((y,x))
for y in range(h):
    for x in (0,w-1):
        if white[y,x] and not bg[y,x]: bg[y,x]=1; q.append((y,x))
while q:
    y,x=q.popleft()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny,nx=y+dy,x+dx
        if 0<=ny<h and 0<=nx<w and white[ny,nx] and not bg[ny,nx]: bg[ny,nx]=1; q.append((ny,nx))
alpha=Image.fromarray(((1-bg)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
LOGO=big.convert('RGBA'); LOGO.putalpha(alpha)
LOGO=LOGO.crop(LOGO.getbbox())
LH=680; LOGO=LOGO.resize((int(LOGO.width*LH/LOGO.height),LH),Image.LANCZOS)
LOGO.save('logo_cut.png')

AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s)
BB=lambda s:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',s)
RED=(230,30,40); BLUE=(40,90,230)

def ease_out(x): x=min(max(x,0),1); return 1-(1-x)**3
def ease_back(x):
    x=min(max(x,0),1); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2

# fog texture
fogs=np.random.rand(34,60); fog=Image.fromarray((fogs*255).astype(np.uint8)).resize((W*2,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
fog=np.array(fog).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W]
rad=np.sqrt(((xx-W/2)/(W*0.6))**2+((yy-H/2)/(H*0.6))**2)
VIG=np.clip(1-rad**2*0.75,0,1)[...,None]

# particles
P=[dict(a=random.uniform(0,2*math.pi),r=random.uniform(0,0.3),v=random.uniform(0.4,1.6),c=random.choice([RED,(255,190,90),(255,255,255),BLUE]),w=random.randint(2,5)) for _ in range(260)]
SLAM=5.6
WORDS=[(1.55,"NFL"),(2.3,"NBA"),(3.05,"LIVE REACTIONS"),(3.8,"REAL COMMUNITY")]
BEATS=[1.55,2.3,3.05,3.8,4.55]

def beams(t,img,strength):
    L=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(L)
    for i,(cx,col) in enumerate([(260,RED),(W-260,BLUE),(W/2,(255,255,255))]):
        ang=math.sin(t*1.3+i*2)*0.5+(-0.25 if i==0 else 0.25 if i==1 else 0)
        top=(cx+math.sin(ang)*1500, H-math.cos(ang)*1500)
        sp=0.09
        p1=(cx+math.sin(ang-sp)*1600,H-math.cos(ang-sp)*1600); p2=(cx+math.sin(ang+sp)*1600,H-math.cos(ang+sp)*1600)
        c=tuple(int(v*0.45*strength) for v in col)
        d.polygon([(cx,H+20),p1,p2],fill=c)
    L=L.filter(ImageFilter.GaussianBlur(28))
    return ImageChops.add(img,L)

def text_layer(s,font,fill,stroke=0):
    d=ImageDraw.Draw(Image.new('RGB',(1,1))); bb=d.textbbox((0,0),s,font=font,stroke_width=stroke)
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0))
    ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),s,font=font,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
    return im

def paste_c(base,layer,cx,cy,scale=1.0,alpha=1.0):
    if scale<=0.01 or alpha<=0: return
    l=layer.resize((max(1,int(layer.width*scale)),max(1,int(layer.height*scale))),Image.LANCZOS)
    if alpha<1:
        A=l.getchannel('A').point(lambda v:int(v*alpha)); l.putalpha(A)
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))

WL={s:text_layer(s,AN(230 if len(s)<5 else 150),(255,255,255),6) for _,s in WORDS}
TAG=[text_layer(s,BB(112),c,4) for s,c in (("PROCESS",(255,255,255)),("OVER",(255,45,45)),("PROCEEDS",(255,255,255)))]

import sys
FR=[int(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 else range(N)
for fi in FR:
    t=fi/FPS
    # camera shake
    sh=0
    for b in BEATS:
        if 0<=t-b<0.25: sh=max(sh,14*(1-(t-b)/0.25))
    if 0<=t-SLAM<0.6: sh=max(sh,34*(1-(t-SLAM)/0.6))
    ox,oy=random.uniform(-sh,sh),random.uniform(-sh,sh)
    # background
    build=min(1,t/SLAM)
    off=int((t*90)%W)
    fg=fog[:,off:off+W]
    base=np.zeros((H,W,3),np.float32)
    base+=np.array([8,10,22],np.float32)
    base+=fg[...,None]*np.array([40,30,70],np.float32)*(0.5+0.8*build)
    if t>SLAM: base+=fg[...,None]*np.array([70,15,20],np.float32)*0.8
    img=Image.fromarray(np.clip(base,0,255).astype(np.uint8))
    img=beams(t,img,0.4+0.9*build if t<SLAM else 1.0)
    # particles / speed streaks
    L=Image.new('RGB',(W,H)); d=ImageDraw.Draw(L)
    spd=1.0+3.0*build if t<SLAM else 1.2
    for p in P:
        r=((p['r']+t*p['v']*0.18*spd)%1.0)
        r2=r*1.25
        x1=W/2+math.cos(p['a'])*r2*W*0.75; y1=H/2+math.sin(p['a'])*r2*H*0.75
        ln=0.02+0.08*build*spd/4
        x0=W/2+math.cos(p['a'])*(r2-ln)*W*0.75; y0=H/2+math.sin(p['a'])*(r2-ln)*H*0.75
        d.line([(x0,y0),(x1,y1)],fill=p['c'],width=p['w'])
    if 0<=t-SLAM<0.9:  # shockwave
        k=(t-SLAM)/0.9; R=200+k*1500
        d.ellipse((W/2-R,H/2-R*0.62,W/2+R,H/2+R*0.62),outline=tuple(int(v*(1-k)) for v in (255,220,200)),width=int(30*(1-k))+2)
    L2=L.filter(ImageFilter.GaussianBlur(6))
    img=ImageChops.add(img,ImageChops.add(L,L2))
    img=img.convert('RGBA')
    # kinetic words
    for i,(st,s) in enumerate(WORDS):
        en=st+0.75
        if st<=t<en:
            k=(t-st)/0.12; sc=1.6-0.6*ease_out(k)
            fade=1.0 if t<en-0.1 else (en-t)/0.1
            lay=WL[s]
            # chroma split
            for dx,col in ((-10,(255,40,40)),(10,(40,120,255))):
                c=Image.new('RGBA',lay.size,col+(0,)); c.putalpha(lay.getchannel('A').point(lambda v:int(v*0.55)))
                paste_c(img,c,W/2+dx+ox,H/2+oy,sc,fade)
            paste_c(img,lay,W/2+ox,H/2+oy,sc,fade)
    # logo
    if t>=4.6:
        if t<SLAM: k=(t-4.6)/(SLAM-4.6); sc=0.04+0.96*k**3; al=min(1,k*3)
        else:
            k=(t-SLAM)/0.35; sc=1.12-0.12*ease_out(k)
            sc*=1+0.035*(t-SLAM)/(DUR-SLAM)  # slow push in
            al=1
        cy=H/2-60 if t>=6.6 else H/2-60*ease_out((t-SLAM)/1.0) if t>SLAM else H/2
        # glow
        gl=LOGO.resize((int(LOGO.width*sc*1.04),int(LOGO.height*sc*1.04)))
        pulse=0.55+0.25*math.sin(t*6) if t>SLAM else 0.4
        g=Image.new('RGBA',gl.size,(255,40,40,0)); g.putalpha(gl.getchannel('A').point(lambda v:int(v*pulse)))
        g=g.filter(ImageFilter.GaussianBlur(30))
        paste_c(img,g,W/2+ox,cy+oy,1.0,al)
        lg=LOGO
        # shine sweep
        if 6.7<=t<7.6:
            k=(t-6.7)/0.9; sx=int(-300+k*(LOGO.width+600))
            band=Image.new('L',LOGO.size,0); ImageDraw.Draw(band).polygon([(sx,0),(sx+110,0),(sx-90,LOGO.height),(sx-200,LOGO.height)],fill=170)
            band=band.filter(ImageFilter.GaussianBlur(18))
            band=ImageChops.multiply(band,LOGO.getchannel('A'))
            wl=Image.new('RGBA',LOGO.size,(255,255,255,0)); wl.putalpha(band)
            lg=LOGO.copy(); lg.alpha_composite(wl)
        paste_c(img,lg,W/2+ox,cy+oy,sc,al)
    # tagline
    if t>=7.2:
        xs=[]; tot=sum(l.width for l in TAG)+2*10
        x=W/2-tot/2
        for i,l in enumerate(TAG):
            k=ease_out((t-7.2-i*0.18)/0.35)
            if k>0: paste_c(img,l,x+l.width/2+ox,H/2+360+(1-k)*40+oy,1.0,k)
            x+=l.width+10
    img=img.convert('RGB')
    # flash
    fl=0
    for b in BEATS:
        if 0<=t-b<0.08: fl=max(fl,0.35)
    if 0<=t-SLAM<0.25: fl=max(fl,1-(t-SLAM)/0.25)
    if t<0.5: fl=0
    arr=np.array(img).astype(np.float32)
    arr=arr*VIG
    if fl>0: arr=arr*(1-fl)+255*fl
    arr+=np.random.normal(0,7,(H,W,1))
    # fade in/out
    if t<0.4: arr*=t/0.4
    if t>DUR-0.5: arr*=max(0,(DUR-t)/0.5)
    arr=np.clip(arr,0,255).astype(np.uint8)
    # letterbox
    arr[:96]=0; arr[-96:]=0
    Image.fromarray(arr).save('f/%04d.jpg'%fi,quality=92)
    if fi%50==0: print(fi,flush=True)
print('DONE')
