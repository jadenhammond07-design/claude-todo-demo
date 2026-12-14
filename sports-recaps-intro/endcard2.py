# TV end card: logo on black screen + subscribe/bell click, zoom in, fade. 6 s @60fps
import numpy as np, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS,DUR=1920,1080,60,6.0; N=int(FPS*DUR); os.makedirs('fe2',exist_ok=True)
RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return 3*x*x-2*x*x*x
def eback(x):
    x=clamp(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
src=open('render6.py').read(); exec(src[src.index('# ---------- subscribe'):src.index('def bez(')])
def paste_c(base,layer,cx,cy,scale=1.0,alpha=1.0,rot=0):
    if scale<=0.01 or alpha<=0: return
    l=layer if scale==1 else layer.resize((max(1,int(layer.width*scale)),max(1,int(layer.height*scale))),Image.LANCZOS)
    if rot: l=l.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
LOGO=Image.open('logo_cut.png').convert('RGBA')
def likebtn(on):
    S=3; w,h=300*S,110*S; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),h//2,fill=(60,60,66,255) if not on else (245,245,248,255))
    c=(255,255,255,255) if not on else (30,120,255,255)
    u=lambda x,y:(x*S,y*S)
    d.rounded_rectangle((*u(34,50),*u(48,90)),3*S,fill=c)
    d.rounded_rectangle((*u(52,48),*u(92,90)),8*S,fill=c)
    d.polygon([u(52,52),u(66,20),u(74,22),u(76,30),u(72,50)],fill=c)
    d.ellipse((*u(62,16),*u(78,32)),fill=c)
    f=RU(48*S); d.text((108*S,h/2),"LIKED" if on else "LIKE",font=f,fill=(30,30,36) if on else (255,255,255),anchor='lm')
    return im.resize((w//S,h//S),Image.LANCZOS)
LIKE=[likebtn(False),likebtn(True)]
LX,LY=W/2-235,880; BX,BY=W/2+175,880
C_LIKE=1.75; C_SUB=2.65
def bez(p0,p1,p2,k):
    k=eio(k); return ((1-k)**2*p0[0]+2*(1-k)*k*p1[0]+k*k*p2[0],(1-k)**2*p0[1]+2*(1-k)*k*p1[1]+k*k*p2[1])
def cpos(t):
    if t<1.0: return None
    if t<C_LIKE: return bez((W-100,H+40),(W-700,760),(LX-40,LY+12),(t-1.0)/(C_LIKE-0.08-1.0))
    if t<2.05: return (LX-40,LY+12)
    if t<C_SUB: return bez((LX-40,LY+12),(LX+200,LY+90),(BX+40,BY+16),(t-2.05)/(C_SUB-0.08-2.05))
    if t<3.2: return (BX+40,BY+16)
    if t<3.9: return bez((BX+40,BY+16),(BX+300,BY+40),(W+200,H+150),(t-3.2)/0.7)
    return None
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for fi in range(N):
    t=fi/FPS
    zoom=1+1.6*eio((t-3.7)/2.0)**1.6
    img=Image.new('RGBA',(W,H),(0,0,0,255))
    # soft round red glow behind logo
    g=0.32+0.06*math.sin(t*3)
    r=np.exp(-(((xx-W/2)/(520*zoom))**2+((yy-430)/(420*zoom))**2))*g
    bg=np.zeros((H,W,4),np.uint8); bg[...,0]=(r*200).astype(np.uint8); bg[...,1]=(r*20).astype(np.uint8); bg[...,2]=(r*28).astype(np.uint8); bg[...,3]=255
    img=Image.fromarray(bg,'RGBA')
    sc=0.78*zoom*(1+0.015*t); cy=430+(H/2-430)*eio((t-3.7)/1.2)
    paste_c(img,LOGO,W/2,cy,sc)
    ui=1-eio((t-3.6)/0.5)
    if ui>0:
        pl=eback((t-0.55)/0.35); pk=eback((t-0.7)/0.35)
        lon=t>=C_LIKE
        lpress=1-0.1*math.exp(-((t-C_LIKE)/0.06)**2)
        lrot=-14*math.sin((t-C_LIKE)*20)*math.exp(-(t-C_LIKE)*5) if lon and t-C_LIKE<0.8 else 0
        lpop=1+0.12*math.exp(-((t-C_LIKE-0.1)/0.09)**2) if lon else 1
        paste_c(img,LIKE[1 if lon else 0],LX,LY,pl*lpress*lpop,ui,rot=lrot)
        st=1 if t>=C_SUB else 0
        press=1-0.08*math.exp(-((t-C_SUB)/0.06)**2)
        paste_c(img,BTN[st],BX,BY,pk*press,ui)
        for (c,cx_,cy_) in ((C_LIKE,LX-40,LY+12),(C_SUB,BX+40,BY+16)):
            if 0<=t-c<0.45:
                k=(t-c)/0.45; L=Image.new('RGBA',(W,H),(0,0,0,0)); R=40+k*170
                ImageDraw.Draw(L).ellipse((cx_-R,cy_-R,cx_+R,cy_+R),outline=(255,255,255,int(160*(1-k))),width=4); img.alpha_composite(L)
    cp=cpos(t)
    if cp:
        csc=1.0
        for c in (C_LIKE,C_SUB): csc-=0.15*math.exp(-((t-c)/0.07)**2)
        l=CUR.resize((int(CUR.width*csc),int(CUR.height*csc)),Image.LANCZOS); img.alpha_composite(l,(int(cp[0]),int(cp[1])))
    arr=np.array(img.convert('RGB')).astype(np.float32)
    arr*=1-eio((t-5.0)/1.0)
    Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save('fe/%04d.jpg'%fi,quality=93)
print('DONE')
