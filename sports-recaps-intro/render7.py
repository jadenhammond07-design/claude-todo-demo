# Sports Recaps intro v5: scrolling sports names, zoom-slam logo, subscribe + bell click.
# usage: python3 render5.py red|storm START END
import numpy as np, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
MODE=sys.argv[1]; A0=int(sys.argv[2]); A1=int(sys.argv[3])
W,H,FPS,DUR=1920,1080,60,12.0
N=int(FPS*DUR); OUT='f8_'+MODE; os.makedirs(OUT,exist_ok=True)
LOGO=Image.open('logo_cut.png').convert('RGBA')
RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
SLAM=5.6; LOGO_IN=4.4
LIGHTNING=[1.15,3.05,5.6,8.25,10.6]
def clamp(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return 3*x*x-2*x*x*x
def eback(x):
    x=clamp(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2

# ---------- low-res noise fields for smoke / clouds (tileable by wrapping)
rs=np.random.RandomState(11)
def noise_layer(cells,res=(540,960)):
    g=rs.rand(cells[0],cells[1]).astype(np.float32)
    im=Image.fromarray((g*255).astype(np.uint8)).resize((res[1]*2,res[0]),Image.BICUBIC)
    im=im.filter(ImageFilter.GaussianBlur(max(2,res[1]*2/cells[1]*0.45)))
    a=np.array(im).astype(np.float32); a=(a-a.min())/(a.max()-a.min()+1e-6)*255; im=Image.fromarray(a.astype(np.uint8))
    return np.array(im).astype(np.float32)/255
L1=noise_layer((5,16)); L2=noise_layer((10,32)); L3=noise_layer((20,64))
def field(t,speeds):
    h,w=540,960; out=np.zeros((h,w),np.float32)
    for L,(sp,amp) in zip((L1,L2,L3),speeds):
        o=int((t*sp)%w); out+=L[:,o:o+w]*amp
    return out
yy,xx=np.mgrid[0:540,0:960].astype(np.float32)
rad=np.sqrt(((xx-480)/(960*0.58))**2+((yy-270)/(540*0.58))**2)
VIG=np.clip(1-rad**2*0.85,0,1)

# lightning bolts (precomputed per strike)
def bolt(x0,y0,x1,y1,disp,depth,segs,rng):
    pts=[(x0,y0),(x1,y1)]
    for _ in range(depth):
        np_=[]
        for (a,b),(c,d) in zip(pts[:-1],pts[1:]):
            mx,my=(a+c)/2+rng.uniform(-disp,disp),(b+d)/2+rng.uniform(-disp*0.3,disp*0.3)
            np_+=[(a,b),(mx,my)]
        np_.append(pts[-1]); pts=np_; disp*=0.55
    segs.append(pts)
    return pts
BOLTS=[]
for i,t0 in enumerate(LIGHTNING):
    rng=random.Random(100+i); segs=[]
    x=rng.choice([rng.uniform(150,600),rng.uniform(1320,1770)]) if t0!=SLAM else rng.uniform(300,500)
    main=bolt(x,40,x+rng.uniform(-260,260),rng.uniform(700,1000),220,7,segs,rng)
    for _ in range(4):
        p=main[rng.randint(len(main)//5,len(main)*3//5)]
        bolt(p[0],p[1],p[0]+rng.uniform(-300,300),p[1]+rng.uniform(150,350),120,6,segs,rng)
    if t0==SLAM:  # double strike at slam, other side
        x=rng.uniform(1420,1620); m2=bolt(x,40,x+rng.uniform(-200,200),rng.uniform(750,1000),220,7,segs,rng)
    BOLTS.append((t0,segs))
def bolt_layer(segs,inten):
    L=Image.new('RGB',(W,H)); d=ImageDraw.Draw(L)
    for k,s in enumerate(segs):
        wd=6 if k==0 else 3
        d.line(s,fill=(int(200*inten),int(210*inten),int(255*inten)),width=wd+6)
    glow=L.filter(ImageFilter.GaussianBlur(18))
    C=Image.new('RGB',(W,H)); dc=ImageDraw.Draw(C)
    for k,s in enumerate(segs): dc.line(s,fill=(int(255*inten),)*3,width=4 if k==0 else 2)
    return ImageChops.add(ImageChops.add(glow,glow),C)
def strike(t):
    for t0,segs in BOLTS:
        dt=t-t0
        if 0<=dt<0.42:
            # flicker: on 0-0.07, off, on 0.12-0.2, fade
            if dt<0.07: f=1
            elif dt<0.11: f=0.25
            elif dt<0.2: f=0.9
            else: f=0.9*(1-(dt-0.2)/0.22)
            return segs,f
    return None,0

def background(t):
    if MODE=='red':
        f=field(t,[(14,0.55),(-26,0.3),(40,0.15)])
        smoke=np.clip((f-0.45)*1.6,0,1)**1.4
        base=np.zeros((540,960,3),np.float32)+np.array([6,4,6],np.float32)
        base+=smoke[...,None]*np.array([95,10,14],np.float32)*0.55
        # slow red light sweeps from the bottom corners
        for cx,ph in ((0,0),(960,2.1)):
            ang=math.sin(t*0.7+ph)*0.35
            dx=(xx-cx); dy=(540-yy)
            a=np.arctan2(dx,dy)-(0.45 if cx==0 else -0.45)-ang
            beam=np.exp(-(a/0.12)**2)*np.clip(dy/540,0,1)*0.9
            base+=beam[...,None]*np.array([120,12,16],np.float32)*0.35
        base*=VIG[...,None]*0.85+0.15
        img=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
        return img
    # storm
    f=field(t,[(10,0.55),(-18,0.3),(32,0.18)])
    f2=field(t+0.6,[(10,0.55),(-18,0.3),(32,0.18)])
    dens=np.clip((f-0.38)*2.4,0,1)**1.2
    light=np.clip((f-f2)*4+0.5,0,1)  # fake top lighting
    segs,fl=strike(t)
    base=np.zeros((540,960,3),np.float32)+np.array([3,4,8],np.float32)
    cl=np.array([34,38,52],np.float32)*(0.55+0.7*light[...,None])
    base+=dens[...,None]*cl
    base+=dens[...,None]*np.clip((yy/540-0.55)*2,0,1)[...,None]*np.array([40,4,6],np.float32)  # red underglow
    if fl>0 and segs is not None:
        bx=np.mean([p[0] for p in segs[0]])/2
        loc=np.exp(-((xx-bx)/420)**2-((yy-150)/360)**2)
        base+=(dens*(0.5+light))[...,None]*np.array([150,160,200],np.float32)*fl*(0.35+loc[...,None])
    base*=VIG[...,None]*0.8+0.2
    img=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
    if fl>0 and segs is not None: img=ImageChops.add(img,bolt_layer(segs,fl))
    return img

# ---------- scrolling sports names (italic, depth rows)
SP=["NFL","NBA","WNBA","MLB","NHL","TENNIS","COLLEGE FOOTBALL","COLLEGE BASKETBALL"]
def strip(size,color,sep_color,shift):
    f=RU(size); items=SP[shift:]+SP[:shift]
    parts=[]; d=ImageDraw.Draw(Image.new('L',(1,1)))
    txt="   ".join(items)
    # build: word  /  word ...
    pieces=[]
    for it in items: pieces+= [(it,color),("  //  ",sep_color)]
    cyc=sum(d.textlength(p,font=f) for p,_ in pieces)
    hh=int(size*1.35); im=Image.new('RGBA',(int(cyc*3)+80,hh),(0,0,0,0)); dd=ImageDraw.Draw(im)
    x=20
    for rep in range(3):
        for p,c in pieces:
            dd.text((x,int(size*0.12)),p,font=f,fill=c); x+=d.textlength(p,font=f)
    sk=0.22; im=im.transform((im.width,hh),Image.AFFINE,(1,sk,-hh*sk,0,1,0),Image.BICUBIC)
    return im,int(round(cyc))
ROWS=[]  # (y, strip, period, speed px/s, alpha, blur)
cfg=[(330,78,(220,220,228,255),1,-140,0.22,2),(540,118,(245,245,250,255),3,190,0.38,0),(750,78,(220,220,228,255),5,-160,0.22,2)]
for y,sz,col,sh,spd,al,bl in cfg:
    sepc=(230,30,40,255) if col[1]>100 else (120,120,130,255)
    s,per=strip(sz,col,sepc,sh)
    if bl: s=s.filter(ImageFilter.GaussianBlur(bl))
    ROWS.append((y,s,per,spd,al))
def silver(im):  # gradient tint on the big middle row
    a=np.array(im).astype(np.float32); h=a.shape[0]
    g=np.linspace(1.0,0.72,h)[:,None,None]; a[...,:3]*=g; return Image.fromarray(a.clip(0,255).astype(np.uint8))
y,s,per,spd,al=ROWS[1]; ROWS[1]=(y,silver(s),per,spd,al)

def rows_layer(img,t):
    if t<0.2 or t>4.7: return
    for i,(y,s,per,spd,al) in enumerate(ROWS):
        x=-((spd*t)%per)
        fade=eio((t-0.2-i*0.15)/0.9)*(1-eio((t-3.9)/0.7))
        if fade<=0: continue
        l=s.copy(); l.putalpha(s.getchannel('A').point(lambda v,a=al*fade:int(v*a)))
        img.alpha_composite(l,(int(x),int(y-s.height/2+6*math.sin(t*1.1+i))))

# ---------- subscribe button, bell, cursor (supersampled)
def rrect(d,box,r,fill): d.rounded_rectangle(box,r,fill=fill)
def button(state):  # 0=subscribe, 1=subscribed
    S=3; w,h=470*S,110*S; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    if state==0: rrect(d,(0,0,w-1,h-1),h//2,(220,20,30,255)); txt="SUBSCRIBE"; c=(255,255,255)
    else: rrect(d,(0,0,w-1,h-1),h//2,(60,60,66,255)); txt="SUBSCRIBED"; c=(200,200,205)
    f=RU(50*S); tw=d.textlength(txt,font=f); d.text(((w-tw)/2,h/2),txt,font=f,fill=c,anchor='lm')
    return im.resize((w//S,h//S),Image.LANCZOS)
def bell(on):
    S=3; s=110*S; im=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,s-1,s-1),fill=(60,60,66,255) if not on else (235,235,240,255))
    c=(255,255,255,255) if not on else (25,25,30,255)
    cx=s/2; top=s*0.22; bot=s*0.66
    d.chord((cx-s*0.2,top,cx+s*0.2,top+s*0.4),180,360,fill=c)
    d.polygon([(cx-s*0.2,top+s*0.2),(cx+s*0.2,top+s*0.2),(cx+s*0.27,bot),(cx-s*0.27,bot)],fill=c)
    d.rounded_rectangle((cx-s*0.3,bot-s*0.03,cx+s*0.3,bot+s*0.05),s*0.03,fill=c)
    d.ellipse((cx-s*0.07,bot+s*0.04,cx+s*0.07,bot+s*0.16),fill=c)
    d.ellipse((cx-s*0.04,top-s*0.06,cx+s*0.04,top+s*0.02),fill=c)
    return im.resize((s//S,s//S),Image.LANCZOS)
def cursor():
    S=4; im=Image.new('RGBA',(40*S,56*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    p=[(2,2),(2,44),(12,34),(20,52),(27,49),(19,32),(33,32)]
    p=[(x*S,y*S) for x,y in p]
    d.polygon(p,fill=(0,0,0,255));
    q=[(5,9),(5,37),(13,29),(21,46),(23,45),(15,28),(26,28)]
    d.polygon([(x*S,y*S) for x,y in q],fill=(255,255,255,255))
    return im.resize((40*1,56*1),Image.LANCZOS).resize((60,84),Image.LANCZOS)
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
BTN=[button(0),button(1)]; BELL=[bell(False),bell(True)]; CUR=cursor()
LX,LY=W/2-330,860
BX,BY=W/2+90,860   # button center
BLX,BLY=W/2+410,860  # bell center
C_LIKE=8.2; C_SUB=8.9; C_BELL=9.6
def bez(p0,p1,p2,k):
    k=eio(k); return ((1-k)**2*p0[0]+2*(1-k)*k*p1[0]+k*k*p2[0],(1-k)**2*p0[1]+2*(1-k)*k*p1[1]+k*k*p2[1])
def cursor_pos(t):
    if t<7.6: return None
    if t<C_LIKE: return bez((W-120,H+40),(W-700,760),(LX-40,LY+12),(t-7.6)/(C_LIKE-0.08-7.6))
    if t<8.45: return (LX-40,LY+12)
    if t<C_SUB: return bez((LX-40,LY+12),(LX+200,LY+90),(BX+40,BY+16),(t-8.45)/(C_SUB-0.08-8.45))
    if t<9.15: return (BX+40,BY+16)
    if t<C_BELL: return bez((BX+40,BY+16),(BX+240,BY+90),(BLX+8,BLY+14),(t-9.15)/(C_BELL-0.08-9.15))
    if t<10.3: return (BLX+8,BLY+14)
    return bez((BLX+8,BLY+14),(BLX+300,BLY+40),(W+200,H+150),(t-10.3)/0.8)

def paste_c(base,layer,cx,cy,scale=1.0,alpha=1.0,rot=0):
    if scale<=0.01 or alpha<=0: return
    l=layer if scale==1 else layer.resize((max(1,int(layer.width*scale)),max(1,int(layer.height*scale))),Image.LANCZOS)
    if rot: l=l.rotate(rot,resample=Image.BICUBIC,expand=True)
    if alpha<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))

GRAIN=[np.random.RandomState(i).normal(0,4,(H,W,1)).astype(np.float32) for i in range(6)]
for fi in range(A0,min(A1,N)):
    t=fi/FPS
    # camera shake (smooth)
    sh=0
    if 0<=t-SLAM<0.55: sh=24*(1-(t-SLAM)/0.55)**2
    ox=sh*math.sin(t*93); oy=sh*math.cos(t*77)
    img=background(t).convert('RGBA')
    rows_layer(img,t)
    # logo
    if t>=LOGO_IN:
        if t<SLAM: k=(t-LOGO_IN)/(SLAM-LOGO_IN); sc=0.02+0.98*k**3; al=min(1,k*4)
        else: sc=(1.12-0.12*eo((t-SLAM)/0.3))*(1+0.025*min(1,(t-SLAM)/1.6)); al=1
        up=eio((t-7.15)/0.6); sc*=1-0.24*up; cy=H/2-120*up
        # red glow
        if t>SLAM:
            g=LOGO.resize((int(LOGO.width*sc*1.05),int(LOGO.height*sc*1.05)))
            PD=140; ga=Image.new('L',(g.width+2*PD,g.height+2*PD),0); ga.paste(g.getchannel('A').point(lambda v,p=0.45+0.12*math.sin(t*3.5):int(v*p)),(PD,PD))
            gg=Image.new('RGBA',ga.size,(255,30,40,0)); gg.putalpha(ga)
            paste_c(img,gg.filter(ImageFilter.GaussianBlur(34)),W/2+ox,cy+oy)
        lg=LOGO
        if 6.25<=t<7.05:
            k=(t-6.25)/0.8; sx=int(-300+eio(k)*(LOGO.width+600))
            band=Image.new('L',LOGO.size,0); ImageDraw.Draw(band).polygon([(sx,0),(sx+120,0),(sx-100,LOGO.height),(sx-220,LOGO.height)],fill=150)
            band=ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(20)),LOGO.getchannel('A'))
            wl=Image.new('RGBA',LOGO.size,(255,255,255,0)); wl.putalpha(band); lg=LOGO.copy(); lg.alpha_composite(wl)
        paste_c(img,lg,W/2+ox,cy+oy,sc,al)
    # shockwave
    if 0<=t-SLAM<0.7:
        k=(t-SLAM)/0.7; R=380+eo(k)*1100; L=Image.new('RGBA',(W,H),(0,0,0,0))
        ImageDraw.Draw(L).ellipse((W/2-R,H/2-R,W/2+R,H/2+R),outline=(255,235,235,int(130*(1-k))),width=6)
        img.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    # subscribe + bell
    if t>=7.3:
        pl=eback((t-7.3)/0.35); pk=eback((t-7.45)/0.35); pb=eback((t-7.6)/0.35)
        lon=t>=C_LIKE
        lpress=1-0.1*math.exp(-((t-C_LIKE)/0.06)**2)
        lrot=-14*math.sin((t-C_LIKE)*20)*math.exp(-(t-C_LIKE)*5) if lon and t-C_LIKE<0.8 else 0
        lpop=1+0.12*math.exp(-((t-C_LIKE-0.1)/0.09)**2) if lon else 1
        paste_c(img,LIKE[1 if lon else 0],LX,LY,pl*lpress*lpop,rot=lrot)
        if 0<=t-C_LIKE<0.45:
            k=(t-C_LIKE)/0.45; L=Image.new('RGBA',(W,H),(0,0,0,0)); R=40+k*170
            ImageDraw.Draw(L).ellipse((LX-40-R,LY+12-R,LX-40+R,LY+12+R),outline=(255,255,255,int(160*(1-k))),width=4); img.alpha_composite(L)
        st=1 if t>=C_SUB else 0
        press=1-0.08*math.exp(-((t-C_SUB)/0.06)**2)
        paste_c(img,BTN[st],BX,BY,pk*press)
        if 0<=t-C_SUB<0.45:  # click ripple
            k=(t-C_SUB)/0.45; L=Image.new('RGBA',(W,H),(0,0,0,0)); R=40+k*170
            ImageDraw.Draw(L).ellipse((BX+40-R,BY+16-R,BX+40+R,BY+16+R),outline=(255,255,255,int(160*(1-k))),width=4)
            img.alpha_composite(L)
        on=t>=C_BELL
        rot=0
        if on and t-C_BELL<0.9: rot=22*math.sin((t-C_BELL)*28)*math.exp(-(t-C_BELL)*4)
        bpress=1-0.1*math.exp(-((t-C_BELL)/0.06)**2)
        paste_c(img,BELL[1 if on else 0],BLX,BLY,pb*bpress,rot=rot)
        if on and t-C_BELL<0.6:  # little ring rays
            k=(t-C_BELL)/0.6; L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
            for a in (-0.9,-0.5,0.5,0.9):
                r0,r1=70+k*25,95+k*40; ang=a-math.pi/2
                d.line([(BLX+math.cos(ang)*r0,BLY+math.sin(ang)*r0),(BLX+math.cos(ang)*r1,BLY+math.sin(ang)*r1)],fill=(255,255,255,int(255*(1-k))),width=5)
            img.alpha_composite(L)
    cp=cursor_pos(t)
    if cp:
        csc=1.0
        for c in (C_LIKE,C_SUB,C_BELL): csc-=0.15*math.exp(-((t-c)/0.07)**2)
        l=CUR.resize((int(CUR.width*csc),int(CUR.height*csc)),Image.LANCZOS)
        img.alpha_composite(l,(int(cp[0]),int(cp[1])))
    arr=np.array(img.convert('RGB')).astype(np.float32)
    fl=0
    if 0<=t-SLAM<0.2: fl=0.85*(1-(t-SLAM)/0.2)**1.5
    if fl: arr=arr*(1-fl)+255*fl
    arr+=GRAIN[fi%6]
    if t<0.5: arr*=eio(t/0.5)
    if t>DUR-0.6: arr*=eio((DUR-t)/0.6)
    arr=np.clip(arr,0,255).astype(np.uint8)
    arr[:90]=0; arr[-90:]=0
    Image.fromarray(arr).save(f'{OUT}/%04d.jpg'%fi,quality=93)
print('DONE',A0,A1)
