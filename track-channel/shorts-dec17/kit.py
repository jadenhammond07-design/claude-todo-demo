# shared kit for the 3D-sprinter Shorts (built from film2): clips, slams, impacts, flashes, grain, final frame pass
import sys, random, json, math
from gx import *
from PIL import ImageEnhance
BG0=(8,8,10); RD=(255,45,60); OR=(255,120,20); WH=(245,245,250); GR=(130,130,140); GN=(70,230,110); CARD=(22,22,28); YL=(255,214,0); BL=(60,150,255)
D3='/tmp/claude-0/-home-user-claude-todo-demo/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/scratchpad/sa3d/'
OFF={'A':(0,150),'B':(150,150),'C':(300,150),'D':(450,90)}; _c={}
def clip(k,i,loop=True):
    o,n=OFF[k]; i=int(i); i=i%n if loop else max(0,min(n-1,i)); f=o+i
    if f not in _c:
        if len(_c)>40: _c.clear()
        _c[f]=Image.open(D3+'%04d.jpg'%f).convert('RGBA')
    return _c[f].copy()
def joints(k,i,loop=True):
    o,n=OFF[k]; i=int(i); i=i%n if loop else max(0,min(n-1,i)); return json.load(open(D3+'%04d.json'%(o+i)))
def put(img,im,z=1.0,cx=None,cy=None,sat=1.0,bri=1.0,flip=False):
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if z!=1.0:
        cx=W/2 if cx is None else cx; cy=H/2 if cy is None else cy
        im=im.resize((int(W*z),int(H*z)),Image.BILINEAR); x0=int(min(max(0,cx*z-W/2),W*z-W)); y0=int(min(max(0,cy*z-H/2),H*z-H))
        im=im.crop((x0,y0,x0+W,y0+H))
    if sat!=1.0 or bri!=1.0:
        r=im.convert('RGB')
        if sat!=1.0: r=ImageEnhance.Color(r).enhance(sat)
        if bri!=1.0: r=ImageEnhance.Brightness(r).enhance(bri)
        im=r.convert('RGBA')
    img.alpha_composite(im)
_G={}
def grad(img,top=0.0,bot=0.85):
    if (top,bot) not in _G:
        g=Image.new('L',(1,H))
        for y in range(H): g.putpixel((0,y),int(255*max(top*(1-y/700) if y<700 else 0, bot*cl((y-1250)/500))))
        _G[(top,bot)]=Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[g.resize((W,H))])
    img.alpha_composite(_G[(top,bot)])
def dim(img,a,col=(0,0,0)): img.alpha_composite(Image.new('RGBA',(W,H),col+(int(255*a),)))
def rays(img,t,col,cy=820,a=38):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); cx=W/2
    for i in range(18):
        p=i*math.tau/18+t*0.35; q=p+math.tau/36
        d.polygon([(cx,cy),(cx+2400*math.cos(p),cy+2400*math.sin(p)),(cx+2400*math.cos(q),cy+2400*math.sin(q))],fill=col+(a,))
    img.alpha_composite(L)
def split(img,t,c1,c2):  # diagonal versus split background
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); o=40*math.sin(t*2)
    d.polygon([(0,0),(W*0.62+o,0),(W*0.38+o,H),(0,H)],fill=c1+(255,)); d.polygon([(W*0.62+o,0),(W,0),(W,H),(W*0.38+o,H)],fill=c2+(255,))
    img.alpha_composite(L)
def rec(d,t,lab='REC'):
    for (x,y,sx,sy) in [(50,250,1,1),(1030,250,-1,1),(50,1540,1,-1),(1030,1540,-1,-1)]:
        d.line([(x,y),(x+80*sx,y)],fill=WH,width=7); d.line([(x,y),(x,y+80*sy)],fill=WH,width=7)
    if int(t*2)%2==0: d.ellipse((800,290,836,326),fill=RD)
    d.text((850,308),lab,font=AN(44),fill=WH,anchor='lm')
    s=int(t); d.text((90,308),f'00:{s:02d}:{int((t%1)*30):02d}',font=RU(32),fill=WH,anchor='lm')
def slam(img,s,cx,cy,size,t,t0,col=WH,sw=10,rot=0,stretch=False,t1=None):
    if t<t0 or (t1 is not None and t>=t1): return
    u=(t-t0)/0.18; k=1 if u>=1 else (2.6-1.6*eo(u)); f=AN(size); w=ImageDraw.Draw(img).textlength(s,font=f)
    L=Image.new('RGBA',(int(w+60),int(size*1.5)),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(L.width/2,L.height/2),s,f,col,sw=sw,sf=(0,0,0))
    if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    sx=k*(1.35 if stretch and u<1 else 1); sy=k*(0.8 if stretch and u<1 else 1)
    L2=L.resize((max(1,int(L.width*sx)),max(1,int(L.height*sy))),Image.BILINEAR)
    if L2.width>W-30 and u>=1: r=(W-30)/L2.width; L2=L2.resize((int(L2.width*r),int(L2.height*r)),Image.BILINEAR)
    if u<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*cl(u*2))))
    img.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def bar(d,x0,x1,y,p,col,h=24,bg=(40,40,50)):
    d.rounded_rectangle((x0,y-h,x1,y+h),h,fill=bg)
    if p>0.01: d.rounded_rectangle((x0,y-h,x0+max(2*h,(x1-x0)*p),y+h),h,fill=col)
def card_box(d,cx,cy,w,h,k,col=CARD,out=OR,r=40):
    if k<=0.02: return
    d.rounded_rectangle((cx-w/2*k,cy-h/2*k,cx+w/2*k,cy+h/2*k),r,fill=col,outline=out,width=7)
IMP=[]
def imp(t0,s=1.0): IMP.append((t0,s))
random.seed(4); GRAIN=[Image.effect_noise((W//2,H//2),40).resize((W,H)).convert('L') for _ in range(4)]
def post(img,t,fi,CH,KEY,TH,FLASH):
    logo(ImageDraw.Draw(img),60,150,WH,OR)
    z=1; sx=sy=0
    for tp,s in IMP:
        dt=t-tp
        if 0<=dt<0.5: z+=0.05*s*math.exp(-dt*9); a=18*s*math.exp(-dt*12); sx+=a*math.sin(dt*70); sy+=a*math.cos(dt*55)
    if z>1.001 or abs(sx)>0.5:
        im2=img.resize((int(W*z),int(H*z)),Image.BILINEAR); x0=int((W*z-W)/2-sx); y0=int((H*z-H)/2-sy)
        img=im2.crop((x0,y0,x0+W,y0+H))
    caption(img,t,CH,KEY,TH)
    for tp in FLASH:
        dt=t-tp
        if 0<=dt<0.14: img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(150*(1-dt/0.14)))))
    g=GRAIN[fi%4]; img=Image.blend(img.convert('RGB'),Image.merge('RGB',[g]*3),0.06).convert('RGBA')
    finish(img,t,fi)
def parts():
    P0={}
    for e in sent: P0.setdefault(e['part'],e['t0'])
    return P0
