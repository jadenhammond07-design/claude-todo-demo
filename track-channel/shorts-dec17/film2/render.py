# Short 4 v2: FREE FILM REVIEW with the 3D Slider Academy sprinter. Punch zooms, shake, flashes, freeze-frame breakdown.
import sys, random; sys.path.insert(0,'..')
from gx import *
from PIL import ImageEnhance, ImageFilter
BG0=(8,8,10); RD=(255,45,60); OR=(255,120,20); WH=(245,245,250); GR=(130,130,140); GN=(70,230,110); CARD=(22,22,28); YL=(255,214,0)
REPL=[('Ten of you','10 of you'),('the word film','"FILM"'),('Comment film','Comment "FILM"'),('first ten','first 10'),('P R','PR'),('two to three weeks','2-3 weeks'),('Ten spots','10 spots')]
CH=build_caps(REPL); KEY=('10','FASTER','FREE','FILM','"FILM"','ONE','THING','UGLY','EVENT','PR','SUBSCRIBE','FIRST','PICKED','FIX','2-3','WEEKS','NEVER','SHOT','GONE','NOW','SPOTS')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
ALL=[e['t0'] for e in sent]
P0={p:[e for e in sent if e['part']==p][0]['t0'] for p in ('HOOK','WHAT','WHO','HOW','GET','WHY','OUTRO')}
OFF={'A':0,'B':150,'C':300}; _c={}
def clip(k,i):
    i=int(i)%150; n=OFF[k]+i
    if n not in _c:
        if len(_c)>40: _c.clear()
        _c[n]=Image.open('fr3/%04d.jpg'%n).convert('RGBA')
    return _c[n].copy()
def joints(k,i): return json.load(open('fr3/%04d.json'%(OFF[k]+int(i)%150)))
_G={}
def grad(img,top=0.0,bot=0.85):
    if (top,bot) in _G: img.alpha_composite(_G[(top,bot)]); return
    g=Image.new('L',(1,H));
    for y in range(H): g.putpixel((0,y),int(255*max(top*(1-y/700) if y<700 else 0, bot*cl((y-1250)/500))))
    _G[(top,bot)]=Image.merge('RGBA',[Image.new('L',(W,H),0)]*3+[g.resize((W,H))]); img.alpha_composite(_G[(top,bot)])
def dim(img,a): img.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*a))))
RAYS={}
def rays(img,t,col):
    k=(col,)
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); cx,cy=W/2,820
    for i in range(18):
        a=i*math.tau/18+t*0.35; b=a+math.tau/36
        d.polygon([(cx,cy),(cx+2400*math.cos(a),cy+2400*math.sin(a)),(cx+2400*math.cos(b),cy+2400*math.sin(b))],fill=col+(38,))
    img.alpha_composite(L)
def rec(d,t):
    for (x,y,sx,sy) in [(50,250,1,1),(1030,250,-1,1),(50,1540,1,-1),(1030,1540,-1,-1)]:
        d.line([(x,y),(x+80*sx,y)],fill=WH,width=7); d.line([(x,y),(x,y+80*sy)],fill=WH,width=7)
    if int(t*2)%2==0: d.ellipse((800,290,836,326),fill=RD)
    d.text((850,308),'REC',font=AN(44),fill=WH,anchor='lm')
    s=int(t); d.text((90,308),f'00:{s:02d}:{int((t%1)*30):02d}',font=RU(32),fill=WH,anchor='lm')
def slam(img,s,cx,cy,size,t,t0,col=WH,sw=10,rot=0,stretch=False):
    if t<t0: return
    u=(t-t0)/0.18; k=1 if u>=1 else (2.6-1.6*eo(u)); f=AN(size); w=ImageDraw.Draw(img).textlength(s,font=f)
    L=Image.new('RGBA',(int(w+60),int(size*1.5)),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(L.width/2,L.height/2),s,f,col,sw=sw,sf=(0,0,0))
    if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    sx=k*(1.35 if stretch and u<1 else 1); sy=k*(0.8 if stretch and u<1 else 1)
    L2=L.resize((max(1,int(L.width*sx)),max(1,int(L.height*sy))),Image.BILINEAR)
    if u<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*cl(u*2))))
    img.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
IMP=[]  # (time, strength) impacts -> zoom punch + shake
def imp(t0,s=1.0): IMP.append((t0,s))
# ---------------- sections ----------------
def g_hook(img,t):
    img.alpha_composite(clip('A',40+t*30)); grad(img,0.7,0.9); d=ImageDraw.Draw(img); rec(d,t)
    slam(img,'10',W/2,470,330,t,0.05,YL,12)
    if t>0.45: slam(img,'OF YOU',W/2,700,120,t,0.45)
    if t>0.9: slam(img,'ARE ABOUT TO GET',W/2,860,70,t,0.9)
    if t>1.15: slam(img,'FASTER',W/2,990,170,t,1.15,OR,10,stretch=True)
    stamp(img,'FREE',1250,(30,170,70),t-P0['HOOK']-1.62,170)
def g_what(img,t):
    t0,t1=S('WHAT',0),S('WHAT',1); fz=t1+0.05
    fi=(t-t0)*30+10 if t<fz else (fz-t0)*30+10
    im=clip('B',fi)
    if t>=fz:
        u=eo((t-fz)/0.6); J=joints('B',fi); kx,ky=J.get('kn1',[540,1100])[:2]
        z=1+0.35*u; cx=W/2+(kx-W/2)*u*0.6; cy=H/2+(ky-H/2)*u*0.5
        im=im.resize((int(W*z),int(H*z)),Image.BILINEAR).crop((int(cx*z-W/2),int(cy*z-H/2),int(cx*z-W/2)+W,int(cy*z-H/2)+H))
        im=ImageEnhance.Color(im.convert('RGB')).enhance(1-0.6*u).convert('RGBA')
        img.alpha_composite(im); grad(img,0.6,0.9); d=ImageDraw.Draw(img)
        sx=W/2+(kx-cx)*z; sy=H/2+(ky-cy)*z; r=150; p=eo((t-fz-0.25)/0.5)
        if p>0: d.arc((sx-r,sy-r,sx+r,sy+r),-90,-90+360*p,fill=RD,width=14)
        if p>0.9:
            arrow_y=sy-r-60; d.line([(sx+260,arrow_y-170),(sx+r*0.75,sy-r*0.75)],fill=RD,width=12)
            pill(d,min(W-250,sx+250),arrow_y-200,'THE ONE THING',AN(62),RD,WH,pop(t,fz+0.75))
        for x in (470,560): d.rectangle((x,360,x+50,500),fill=WH+(200,)) if int(t*3)%2==0 else None
        d.rectangle((90,1560,990,1572),fill=(90,90,100)); d.rectangle((90,1560,90+900*0.62,1572),fill=RD); d.ellipse((90+900*0.62-16,1550,90+900*0.62+16,1582),fill=RD)
        txt(d,(W/2,1525),'⏸ PAUSED · FRAME 214',RU(32),WH)
    else:
        img.alpha_composite(im); grad(img,0.6,0.9)
    d=ImageDraw.Draw(img); rec(d,t)
    slam(img,'SEND ME YOUR',W/2,450,90,t,t0); slam(img,'RACE FILM',W/2,580,150,t,t0+0.3,YL)
def g_who(img,t):
    img.alpha_composite(ImageEnhance.Brightness(clip('C',(t-P0['WHO'])*30+20).convert('RGB')).enhance(0.35).convert('RGBA'))
    rays(img,t,OR); grad(img,0.3,0.9); d=ImageDraw.Draw(img)
    for i,(e,lab) in enumerate([('🏃','SPRINTS'),('🚧','HURDLES'),('🦘','JUMPS'),('⏱️','DISTANCE')]):
        ti=S('WHO',i)
        if t<ti: continue
        k=eb((t-ti)/0.22); x=290+(i%2)*500; y=520+(i//2)*370; s=k*(1+0.03*math.sin(t*6+i))
        d.rounded_rectangle((x-215*s,y-160*s,x+215*s,y+160*s),40,fill=CARD,outline=OR,width=7)
        pe(img,e,x,y-35*s,170,s,rot=6*math.sin(t*5+i));
        if k>0.7: txt(d,(x,y+110*s),lab,AN(66),WH)
    if t>S('WHO',4): slam(img,'ANY LEVEL',W/2,1260,130,t,S('WHO',4),YL)
    stamp(img,'EVEN UGLY FORM 😬'.replace(' 😬',''),1420,(150,50,220),t-S('WHO',5),110)
    if t>S('WHO',5)+0.2: pe(img,'😬',930,1330,150,pop(t,S('WHO',5)+0.2),rot=-10)
def g_how(img,t):
    rays(img,t,(200,30,50)); d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('HOW',i) for i in range(4)]
    slam(img,'HOW TO GET IN',W/2,330,110,t,t0,YL)
    steps=[(t1,'1'),(t2,'2'),(t3,'3')]
    for i,(ti,n) in enumerate(steps):
        if t<ti: continue
        k=eb((t-ti)/0.2); x=150; y=520+i*330; act=i==2 or t<steps[i+1][0]
        r=62*k; d.ellipse((x-r,y-r,x+r,y+r),fill=OR if act else GR); txt(d,(x,y),n,AN(90*k),BG0)
    if t>t1:  # comment box w/ typing
        k=eo((t-t1)/0.25); y=520; x0=240+(1-k)*800
        d.rounded_rectangle((x0,y-110,x0+790,y+110),30,fill=(255,255,255)); d.ellipse((x0+25,y-75,x0+105,y+5),fill=OR); txt(d,(x0+65,y-35),'@',AN(46),WH)
        d.text((x0+130,y-62),'@you · just now',font=RU(30),fill=(110,110,120),anchor='lm')
        msg='FILM · 100m · 11.4'; n=int(cl((t-t1-0.3)/1.1)*len(msg)); cur='|' if int(t*4)%2 and n<len(msg) else ''
        d.text((x0+130,y+20),msg[:n]+cur,font=AN(70),fill=(15,15,20),anchor='lm')
        if n==len(msg): pe(img,'👍',x0+730,y+60,70,pop(t,t1+1.5))
    if t>t2:  # subscribe tap with anticipation squash
        y=850; u=t-t2; tap=0.55
        s=1.0 if u<tap-0.12 else (0.86 if u<tap else (1+0.18*math.exp(-(u-tap)*7)*math.cos((u-tap)*20)))
        k=eb(u/0.22); subd=u>tap; col=(60,60,70) if subd else RD; lab='SUBSCRIBED' if subd else 'SUBSCRIBE'
        w=330*k*s; d.rounded_rectangle((570-w,y-80*k*s,570+w,y+80*k*s),80,fill=col); txt(d,(570,y),lab,AN(90*k*s),WH)
        hx=570+260-200*eo(cl(u/tap)); pe(img,'👆',hx,y+90+(20 if tap-0.12<u<tap+0.1 else 0),130,k)
        if subd: pe(img,'🔔',930,y-90,110,1,rot=25*math.sin((u-tap)*25)*math.exp(-(u-tap)*3))
    if t>t3:  # first 10 slots fill
        y=1180; d.text((240,y-30),'FIRST 10',font=AN(80),fill=YL,anchor='lm')
        for j in range(10):
            on=t>t3+0.35+j*0.09; x=260+j*80; yy=y+70
            d.ellipse((x-30,yy-30,x+30,yy+30),fill=GN if on else (50,50,60),outline=WH,width=3)
            if on: check(d,x,yy,14,col=(10,40,20),w=6) if False else txt(d,(x,yy),'✓',RU(36),BG0)
def g_get(img,t):
    t0=S('GET',0); img.alpha_composite(clip('B',60+(t-t0)*30)); grad(img,0.7,0.9); d=ImageDraw.Draw(img); rec(d,t)
    slam(img,'A REAL FIX',W/2,430,150,t,t0,GN)
    x0,x1,y=140,940,640; d.rounded_rectangle((x0,y-24,x1,y+24),24,fill=(40,40,50))
    p=eo(cl((t-t0-0.6)/2.0)); d.rounded_rectangle((x0,y-24,x0+(x1-x0)*p,y+24),24,fill=GN)
    for i in range(3):
        x=x0+(x1-x0)*(i+1)/3; on=p>=(i+1)/3-0.01
        d.ellipse((x-34,y-34,x+34,y+34),fill=GN if on else (60,60,70),outline=WH,width=4); txt(d,(x,y+75),f'WEEK {i+1}',AN(48),WH if on else GR)
    if p>0.99: stamp(img,'2-3 WEEKS',1250,(30,170,70),t-t0-2.6,120)
def g_why(img,t):
    t0,t1=S('WHY',0),S('WHY',1); u=t-t0
    im=clip('A',100+u*12); z=1+0.12*u/3.5; im=im.resize((int(W*z),int(H*z)),Image.BILINEAR).crop((int((W*z-W)/2),int((H*z-H)/2),int((W*z-W)/2)+W,int((H*z-H)/2)+H))
    img.alpha_composite(ImageEnhance.Color(im.convert('RGB')).enhance(0.25).convert('RGBA')); dim(img,0.45); grad(img,0.6,0.9); d=ImageDraw.Draw(img)
    slam(img,'MOST ATHLETES',W/2,440,100,t,t0); slam(img,'NEVER',W/2,610,240,t,t0+0.55,RD,12)
    slam(img,'GET THEIR FORM WATCHED',W/2,790,70,t,t0+1.3)
    if t>t1: stamp(img,'THIS IS YOUR SHOT',1150,(255,110,20),t-t1,120)
def g_outro(img,t):
    t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    img.alpha_composite(clip('C',(t-t0)*30+40)); grad(img,0.75,0.9); d=ImageDraw.Draw(img); rec(d,t)
    slam(img,'10',W/2,470,360,t,t0,YL,12); slam(img,'SPOTS',W/2,700,130,t,t0+0.2)
    if t>t1: slam(img,"WHEN THEY'RE GONE,",W/2,860,76,t,t1,RD); slam(img,"THEY'RE GONE",W/2,950,76,t,t1+0.45,RD)
    if t>t2:
        k=eb((t-t2)/0.25); s=k*(1+0.07*math.sin(t*10)); f=AN(160); w=d.textlength('FILM',font=f)
        cx,cy=W/2,1180; d.rounded_rectangle((cx-(w/2+60)*s,cy-110*s,cx+(w/2+60)*s,cy+110*s),50,fill=WH); d.polygon([(cx-70*s,cy+100*s),(cx-20*s,cy+100*s),(cx-90*s,cy+170*s)],fill=WH)
        if k>0.7: txt(d,(cx,cy),'FILM',AN(160*s),BG0)
        pe(img,'👇',W/2,1420+20*abs(math.sin(t*7)),150,k)
G={'HOOK':g_hook,'WHAT':g_what,'WHO':g_who,'HOW':g_how,'GET':g_get,'WHY':g_why,'OUTRO':g_outro}
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in [S('HOOK',1),S('WHO',5),S('GET',0)+2.6,S('WHY',1),S('OUTRO',2),S('HOW',2)+0.55]: imp(tp,1.6)
PB=Image.new('RGBA',(W,H),(0,0,0,255))
random.seed(4); GRAIN=[Image.effect_noise((W//2,H//2),40).resize((W,H)).convert('L') for _ in range(4)]
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WH,OR)
    z=1; sx=sy=0
    for tp,s in IMP:
        dt=t-tp
        if 0<=dt<0.5: z+=0.05*s*math.exp(-dt*9); a=18*s*math.exp(-dt*12); sx+=a*math.sin(dt*70); sy+=a*math.cos(dt*55)
    if z>1.001 or abs(sx)>0.5:
        im2=img.resize((int(W*z),int(H*z)),Image.BILINEAR); x0=int((W*z-W)/2-sx); y0=int((H*z-H)/2-sy)
        img=im2.crop((x0,y0,x0+W,y0+H))
    caption(img,t,CH,KEY,TH)
    for tp in P0.values():
        dt=t-tp
        if 0<=dt<0.14: img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(150*(1-dt/0.14)))))
    g=GRAIN[fi%4]; img=Image.composite(img,Image.blend(img.convert('RGB'),Image.merge('RGB',[g]*3),0.06).convert('RGBA'),Image.new('L',(W,H),0))
    finish(img,t,fi)
if __name__=='__main__': run(frame)
