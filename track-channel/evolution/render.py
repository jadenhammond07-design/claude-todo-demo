# "The Evolution of Speed" — Slider Academy long video, 1920x1080 @30, PIL motion graphics
import json, math, os, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
W,H,FPS=1920,1080,30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
SC=json.load(open('scenes.json'))
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
assert len(sent)==len(SC),(len(sent),len(SC))
@functools.lru_cache(None)
def AN(s): return ImageFont.truetype('/root/.fonts/Anton.ttf',max(1,int(s)))
@functools.lru_cache(None)
def RU(s): return ImageFont.truetype('/root/.fonts/RussoOne.ttf',max(1,int(s)))
OR=(255,122,26); WHT=(245,245,245); BK=(11,11,13); GRY=(120,120,130); RED=(255,60,60); GOLD=(255,197,49)
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eb(x):
    x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
# ---- scene table
SCN=[]
for i,(e,s) in enumerate(zip(sent,SC)):
    if s['scene'] is not None: SCN.append([e['t0']-0.15,s['scene']])
for i in range(len(SCN)): SCN[i].append(SCN[i+1][0] if i+1<len(SCN) else DUR)
YRS=[]; last=1896
for st,sc,en in SCN:
    if 'yr' in sc: YRS.append((st,sc['yr']))
def year_at(t):
    y0=1896; prev=1896; ts=0
    for st,y in YRS:
        if st<=t: prev,y0,ts=y0,y,st
    return prev+(y0-prev)*eio((t-ts)/1.2)
PN={'HOOK':'','OLD':'PART 1 · THE OLD DAYS','OWENS':'PART 2 · JESSE OWENS','GEAR':'PART 3 · THE GEAR','SCIENCE':'PART 4 · THE SCIENCE','BOLT':'PART 5 · THE BOLT ERA','WOMEN':'PART 6 · THE WOMEN','SOCIAL':'PART 7 · SOCIAL MEDIA','GEN':'PART 8 · THE FASTEST GENERATION','OUTRO':''}
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-0.8<=t: p=e['part']
    return p
# ---- background
def make_bg():
    im=Image.new('RGB',(W,H),BK); d=ImageDraw.Draw(im)
    for k in range(-20,40):
        x=k*90; d.line([(x,H),(x+H*0.6,0)],fill=(17,17,20),width=2)
    a=np.array(im).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-960)/900)**2+((yy-500)/520)**2))
    a[...,0]+=g*30; a[...,1]+=g*14; a[...,2]+=g*4
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
BG=make_bg()
yy,xx=np.mgrid[0:H,0:W]; VIG=(1-0.55*(((xx-960)/1100)**2+((yy-540)/700)**2)).clip(0.25,1).astype(np.float32)
def oldfilm(img,t):
    a=np.array(img.convert('RGB')).astype(np.float32)
    g=a.mean(2)*(0.92+0.06*math.sin(t*37)+0.03*math.sin(t*91))
    rng=np.random.default_rng(int(t*12))
    g=g+rng.normal(0,14,(H//2,W//2)).repeat(2,0).repeat(2,1)
    out=np.stack([g*1.07+12,g*0.93+4,g*0.72-6],2)*VIG[...,None]
    for k in range(2):
        x=int(rng.uniform(0,W));
        if rng.uniform()<0.6: out[:,x:x+2]*=0.6
    return Image.fromarray(out.clip(0,255).astype(np.uint8)).convert('RGBA')
# ---- icons (centered at cx,cy, size s)
def icon(d,name,cx,cy,s,col=OR,u=1.0):
    w=max(4,int(s*0.045))
    if name=='phone':
        d.rounded_rectangle((cx-s*0.32,cy-s*0.55,cx+s*0.32,cy+s*0.55),int(s*0.08),outline=col,width=w)
        d.line([(cx-s*0.08,cy-s*0.48),(cx+s*0.08,cy-s*0.48)],fill=col,width=w)
        d.polygon([(cx-s*0.1,cy-s*0.14),(cx-s*0.1,cy+s*0.14),(cx+s*0.14,cy)],fill=col)
    elif name=='cinder':
        rng=np.random.default_rng(1)
        d.rectangle((cx-s*0.7,cy-s*0.2,cx+s*0.7,cy+s*0.45),fill=(70,60,52))
        for _ in range(500):
            x=cx+rng.uniform(-0.7,0.7)*s; y=cy+rng.uniform(-0.2,0.45)*s; r=rng.uniform(1,5)
            c=int(rng.uniform(40,140)); d.ellipse((x-r,y-r,x+r,y+r),fill=(c,c-10,c-20))
        # footprint sinking
        k=eo(u); d.ellipse((cx-s*0.16,cy-s*0.05+k*8,cx+s*0.16,cy+s*0.12+k*8),fill=(30,26,22))
    elif name=='shovel':
        d.line([(cx-s*0.35,cy-s*0.45),(cx+s*0.05,cy+s*0.05)],fill=(200,170,120),width=w*2)
        d.polygon([(cx,cy),(cx+s*0.25,cy+s*0.05),(cx+s*0.32,cy+s*0.35),(cx+s*0.05,cy+s*0.28)],fill=(170,170,175))
        d.rectangle((cx-s*0.7,cy+s*0.4,cx+s*0.7,cy+s*0.5),fill=(70,60,52))
        for hx in (-0.45,-0.15): d.ellipse((cx+hx*s,cy+s*0.37,cx+(hx+0.18)*s,cy+s*0.47),fill=(25,22,20))
    elif name=='shoe_old' or name=='spike':
        old=name=='shoe_old'; c=(120,80,50) if old else (240,240,240)
        pts=[(-0.6,0.15),(-0.55,-0.15),(-0.2,-0.25),(0.1,-0.1),(0.55,0.0),(0.65,0.15)]
        d.polygon([(cx+x*s,cy+y*s) for x,y in pts],fill=c,outline=col,width=w)
        d.rectangle((cx-0.6*s,cy+0.15*s,cx+0.65*s,cy+0.22*s),fill=(60,40,25) if old else OR)
        n=6 if old else 4
        for i in range(n):
            x=cx+(0.0+i*0.11)*s; L=(0.14 if old else 0.06)*s
            d.polygon([(x-6,cy+0.22*s),(x+6,cy+0.22*s),(x,cy+0.22*s+L)],fill=(200,200,205))
        if not old: d.line([(cx-0.55*s,cy+0.12*s),(cx+0.6*s,cy+0.12*s)],fill=(40,40,40),width=w)
    elif name=='watch' or name=='clock':
        r=s*0.42; d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=col,width=w*2); d.rectangle((cx-s*0.06,cy-r-s*0.14,cx+s*0.06,cy-r),fill=col)
        a=-math.pi/2+u*2*math.pi*1.3; d.line([(cx,cy),(cx+r*0.8*math.cos(a),cy+r*0.8*math.sin(a))],fill=WHT,width=w)
        if name=='clock':
            txt(d,(cx,cy+r*0.45),f'{(u*3.7)%10:5.3f}',AN(s*0.16),WHT)
        else:
            d.ellipse((cx+r*0.55,cy-r*1.15,cx+r*0.85,cy-r*0.85),fill=(220,190,160))
    elif name=='blocks':
        d.rectangle((cx-s*0.7,cy+s*0.25,cx+s*0.7,cy+s*0.3),fill=GRY)
        d.line([(cx-s*0.6,cy+s*0.22),(cx+s*0.5,cy+s*0.22)],fill=(150,150,160),width=w*2)
        for bx,hh in ((-0.25,0.22),(0.12,0.3)):
            d.polygon([(cx+bx*s,cy+s*0.22),(cx+(bx+0.12)*s,cy+(0.22-hh)*s),(cx+(bx+0.22)*s,cy+s*0.22)],fill=OR)
    elif name=='track':
        for i in range(5):
            r=s*(0.25+i*0.08); d.arc((cx-r*1.6,cy-r,cx+r*1.6,cy+r),0,360,fill=(200,80,60) if i<4 else WHT,width=w)
        d.ellipse((cx-s*0.36,cy-s*0.22,cx+s*0.36,cy+s*0.22),fill=(46,110,64))
    elif name=='plate':
        d.polygon([(cx-s*0.6,cy+s*0.2),(cx-s*0.3,cy-s*0.05),(cx+s*0.6,cy-s*0.05),(cx+s*0.3,cy+s*0.2)],fill=(60,60,70),outline=col,width=w)
        for i in range(12):
            x=cx-s*0.6+i*s*0.1; h=abs(math.sin(i*0.6+u*6))*s*0.4
            d.line([(x,cy-s*0.3),(x,cy-s*0.3-h)],fill=OR,width=w)
    elif name=='camera':
        d.rounded_rectangle((cx-s*0.5,cy-s*0.3,cx+s*0.35,cy+s*0.3),int(s*0.06),outline=col,width=w*2)
        d.polygon([(cx+s*0.35,cy-s*0.05),(cx+s*0.6,cy-s*0.22),(cx+s*0.6,cy+s*0.22),(cx+s*0.35,cy+s*0.05)],fill=col)
        if int(u*4)%2==0: d.ellipse((cx-s*0.42,cy-s*0.22,cx-s*0.32,cy-s*0.12),fill=RED)
        txt(d,(cx-s*0.08,cy),'1000 FPS',AN(s*0.14),WHT)
    elif name=='weights':
        d.line([(cx-s*0.7,cy),(cx+s*0.7,cy)],fill=(200,200,205),width=w*2)
        for sx in (-1,1):
            for j in range(3): x=cx+sx*(0.4+j*0.08)*s; d.rectangle((x-s*0.035,cy-s*(0.32-j*0.06),x+s*0.035,cy+s*(0.32-j*0.06)),fill=OR if j==0 else (60,60,70))
# ---- stick figure
def stick(d,cx,cy,s,pose,col=WHT,w=8):
    def P(x,y): return (cx+x*s,cy+y*s)
    if pose=='stand':
        d.ellipse([P(-0.1,-1.0)[0],P(-0.1,-1.0)[1],P(0.1,-0.8)[0],P(0.1,-0.8)[1]],outline=col,width=w)
        d.line([P(0.02,-0.8),P(0.1,-0.25)],fill=col,width=w); d.line([P(0.1,-0.25),P(0.0,0.2),P(0.05,0.6)],fill=col,width=w); d.line([P(0.1,-0.25),P(0.25,0.15),P(0.3,0.6)],fill=col,width=w)
        d.line([P(0.04,-0.65),P(-0.15,-0.4),P(-0.05,-0.2)],fill=col,width=w); d.line([P(0.04,-0.65),P(0.25,-0.45),P(0.35,-0.6)],fill=col,width=w)
    else:
        d.ellipse([P(0.42,-0.42)[0],P(0.42,-0.42)[1],P(0.6,-0.24)[0],P(0.6,-0.24)[1]],outline=col,width=w)
        d.line([P(0.42,-0.3),P(-0.1,-0.25)],fill=col,width=w)
        d.line([P(-0.1,-0.25),P(0.1,0.0),P(0.0,0.6)],fill=col,width=w); d.line([P(-0.1,-0.25),P(-0.35,0.1),P(-0.5,0.6)],fill=col,width=w)
        d.line([P(0.35,-0.28),P(0.38,0.2),P(0.38,0.6)],fill=col,width=w)
    d.line([P(-0.7,0.62),P(0.7,0.62)],fill=GRY,width=4)
# ---- race model
def dist(t,T,tau=1.05):
    v=100/(T-tau*(1-math.exp(-T/tau)))
    return min(100,v*(t-tau*(1-math.exp(-t/tau)))) if t>0 else 0
# ---- scene drawers: (img,d,sc,u,dur,t) -> optionally returns img
def s_year(img,d,sc,u,dur,t):
    k=eb(u/0.45); z=1+0.03*u/max(dur,1)
    txt(d,(960,430),sc['y'],AN(330*k*z),WHT,sw=6)
    k2=eo((u-0.35)/0.4)
    if k2>0: d.rectangle((960-420*k2,600,960+420*k2,606),fill=OR); txt(d,(960,660),sc['sub'],RU(46),OR)
def s_title(img,d,sc,u,dur,t):
    big=sc.get('big'); k=eb(u/0.35); k2=eb((u-0.2)/0.35)
    txt(d,(960,380),sc['a'],AN((130 if big else 110)*k),WHT,sw=5)
    txt(d,(960,560),sc['b'],AN((190 if big else 150)*max(0,k2)),RED if sc.get('red') else OR,sw=6)
def s_list(img,d,sc,u,dur,t):
    it=sc['items']; n=len(it); span=min(dur*0.85,max(1.2,n*0.9))
    txt(d,(960,190),sc['title'],RU(52*eb(u/0.3)),OR)
    two=n>4
    for i,s in enumerate(it):
        ki=eb((u-0.2-i*span/n)/0.3)
        if ki<=0: continue
        if two: x=560 if i%2==0 else 1360; y=300+(i//2)*150
        else: x=960; y=300+i*(520/max(n,4))+ (0 if n>2 else 80)
        f=AN(78 if two or n>2 else 70); tw=d.textlength(s,font=f)+90
        bw=tw*ki
        d.rounded_rectangle((x-bw/2,y-52,x+bw/2,y+52),18,fill=(26,26,30),outline=OR,width=4)
        if ki>0.6: txt(d,(x,y),s,f,WHT)
def s_icon(img,d,sc,u,dur,t):
    k=eb(u/0.4); icon(d,sc['i'],560,500,420*max(0.05,k),u=u)
    k2=eo((u-0.2)/0.35); x=1000+60*(1-k2)
    if k2>0:
        d.text((x,430),sc['a'],font=AN(96 if len(sc['a'])<16 else 76),fill=WHT,anchor='lm',stroke_width=4,stroke_fill=BK)
        d.rectangle((x,500,x+300*k2,507),fill=OR)
        d.text((x,560),sc['b'],font=RU(42),fill=OR,anchor='lm')
def s_stat(img,d,sc,u,dur,t):
    b=sc['big']; col=GOLD if sc.get('gold') else WHT
    try:
        v=float(b); dec=len(b.split('.')[1]) if '.' in b else 0
        vv=v*eo(u/0.9) if v>=1 else v; s=f'{vv:.{dec}f}'
    except: s=b
    k=eb(u/0.35); txt(d,(960,440),s,AN(320*k),col,sw=6)
    k2=eo((u-0.3)/0.4)
    if k2>0: txt(d,(960,690),sc['label'],RU(50),RED if sc.get('strike') else OR)
    if sc.get('strike') and u>1.0:
        ks=eo((u-1.0)/0.3); d.line([(560,470),(560+800*ks,410)],fill=RED,width=22)
def s_stat2(img,d,sc,u,dur,t):
    txt(d,(960,190),sc['title'],RU(48),OR)
    for i,(v,l) in enumerate(((sc['a'],sc['al']),(sc['b'],sc['bl']))):
        k=eb((u-0.15-i*0.9)/0.35)
        if k<=0: continue
        x=520 if i==0 else 1400
        txt(d,(x,480),v,AN(240*k),GOLD if i==1 and sc['title'].startswith('LEGAL') else WHT,sw=5); txt(d,(x,690),l,RU(44),OR)
    if u>1.0: txt(d,(960,480),'VS',AN(80),GRY)
def s_crouch(img,d,sc,u,dur,t):
    k=eo(u/0.4); stick(d,560,520,300*max(0.1,k),'stand',col=GRY); txt(d,(560,800),'EVERYONE ELSE',RU(42),GRY)
    k2=eb((u-1.6)/0.4)
    if k2>0: stick(d,1360,560,300*max(0.1,k2),'crouch',col=OR); txt(d,(1360,800),'BURKE · CROUCH START',RU(42),OR)
def s_versus(img,d,sc,u,dur,t):
    for i,(s,x) in enumerate(((sc['a'],420),(sc['b'],960),(sc['c'],1500))):
        k=eb((u-i*0.5)/0.35)
        if k>0:
            f=AN((90 if len(s)<12 else 64)*k); col=OR if i==1 else WHT
            if i!=1:
                tw=d.textlength(s,font=f)+80; d.rounded_rectangle((x-tw/2,410,x+tw/2,570),20,fill=(26,26,30),outline=OR,width=5)
            txt(d,(x,490),s,f,col)
def s_chart(img,d,sc,u,dur,t):
    D=[(1912,10.6),(1921,10.4),(1930,10.3),(1936,10.2),(1956,10.1),(1960,10.0),(1968,9.95),(1983,9.93),(1988,9.92),(1991,9.86),(1994,9.85),(1996,9.84),(1999,9.79),(2005,9.77),(2007,9.74),(2008,9.69),(2009,9.58)]
    x0,x1,y0,y1=260,1700,230,820
    X=lambda yr:x0+(yr-1905)/(2015-1905)*(x1-x0); Y=lambda s:y0+(10.7-s)/(10.7-9.5)*(y1-y0)
    Y=lambda s:y1-(10.7-s)/(10.7-9.5)*(y1-y0)
    txt(d,(960,175),'100M WORLD RECORD',RU(46),OR)
    for s in (10.6,10.4,10.2,10.0,9.8,9.6):
        d.line([(x0,Y(s)),(x1,Y(s))],fill=(40,40,46),width=2); d.text((x0-20,Y(s)),f'{s:.1f}',font=RU(30),fill=GRY,anchor='rm')
    for yr in range(1910,2011,20): d.text((X(yr),y1+30),str(yr),font=RU(30),fill=GRY,anchor='mm')
    pts=[(yr,s) for yr,s in D if yr<=sc['upto']]
    prev=[p for p in pts if p[0]<sc['upto']-3] or pts[:1]
    reveal=eio(u/1.8); n=len(pts); m=len(prev)+(n-len(prev))*reveal
    sp=[]
    for i,(yr,s) in enumerate(pts):
        if i<=m: sp.append((X(yr),Y(s)))
        if i>0 and i<=m: sp.insert(-1,(X(yr),Y(pts[i-1][1])))
    if len(sp)>1: d.line(sp,fill=OR,width=7)
    for (x,y) in sp[::2]: d.ellipse((x-7,y-7,x+7,y+7),fill=WHT)
    if reveal>0.95:
        yr,s=pts[-1]; x,y=X(yr),Y(s); d.ellipse((x-16,y-16,x+16,y+16),outline=GOLD,width=5)
        d.text((x-30,y-40),f'{s:.2f} · {yr}' if s<10 else f'{s} · {yr}',font=AN(60),fill=GOLD,anchor='rs',stroke_width=4,stroke_fill=BK)
def s_race(img,d,sc,u,dur,t):
    R=sc['r']; n=len(R); txt(d,(960,170),sc['title'],RU(48),OR)
    fl=RU(28 if n>4 else 34); x0=80+max(d.textlength(r[0],font=fl) for r in R)+30; x1=1720; lh=min(90,560/n); top=250
    rt=(u-0.7)*sc.get('spd',1); T0=min(r[1] for r in R)
    if rt>T0: rt=T0+max(0,rt-T0-2.5)
    for i,(name,T) in enumerate(R):
        y=top+i*lh
        d.rectangle((x0-10,y,x1+30,y+lh-6),fill=(150,58,46)); d.line([(x0-10,y+lh-6),(x1+30,y+lh-6)],fill=WHT,width=2)
        d.text((x0-24,y+lh/2-3),name,font=fl,fill=WHT,anchor='rm')
        dd=dist(rt,T); x=x0+(x1-x0)*dd/100
        col=GOLD if T==T0 else WHT
        for j in range(1,6):
            xx=x0+(x1-x0)*dist(rt-j*0.05,T)/100; r=(lh*0.3)*(1-j*0.15)
            d.ellipse((xx-r,y+lh/2-3-r,xx+r,y+lh/2-3+r),fill=col+(0,) if False else (col[0]//(j+1)+60,col[1]//(j+1)+30,col[2]//(j+1)))
        r=lh*0.32; d.ellipse((x-r,y+lh/2-3-r,x+r,y+lh/2-3+r),fill=col,outline=BK,width=3)
        if rt>=T: d.text((x1+50,y+lh/2-3),f'{T:.2f}',font=AN(40),fill=col,anchor='lm')
        elif rt>=T0 and T>T0:
            back=100-dist(T0,T); d.text((x+r+14,y+lh/2-3),f'-{back:.0f} M',font=AN(36),fill=RED,anchor='lm')
    d.line([(x1,top-10),(x1,top+n*lh)],fill=WHT,width=6)
    clock=cl(rt,0,max(r[1] for r in R)); txt(d,(960,top+n*lh+60),f'{clock:05.2f}',AN(70),WHT)
def s_speedo(img,d,sc,u,dur,t):
    cx,cy,r=960,640,380; v=sc['v']*eo((u-0.2)/2.0)
    d.arc((cx-r,cy-r,cx+r,cy+r),180,360,fill=(50,50,58),width=34); d.arc((cx-r,cy-r,cx+r,cy+r),180,180+180*v/30,fill=OR,width=34)
    for m in range(0,31,5):
        a=math.pi+math.pi*m/30; d.line([(cx+(r-50)*math.cos(a),cy+(r-50)*math.sin(a)),(cx+(r-85)*math.cos(a),cy+(r-85)*math.sin(a))],fill=WHT,width=5)
        txt(d,(cx+(r-130)*math.cos(a),cy+(r-130)*math.sin(a)),str(m),RU(34),GRY)
    a=math.pi+math.pi*v/30; d.line([(cx,cy),(cx+(r-40)*math.cos(a),cy+(r-40)*math.sin(a))],fill=WHT,width=12); d.ellipse((cx-26,cy-26,cx+26,cy+26),fill=WHT)
    d.rounded_rectangle((cx-200,cy-285,cx+200,cy-35),30,fill=(20,20,24)); txt(d,(cx,cy-185),f'{v:4.1f}',AN(150),WHT); txt(d,(cx,cy-70),'MPH · ABOUT 44.7 KM/H',RU(36),OR)
def phone_frame(d,cx,cy):
    d.rounded_rectangle((cx-230,cy-400,cx+230,cy+400),46,fill=(18,18,22),outline=WHT,width=8)
    d.rounded_rectangle((cx-50,cy-385,cx+50,cy-365),10,fill=(40,40,46))
def s_phone(img,d,sc,u,dur,t):
    cx,cy=960,560; m=sc['mode']; phone_frame(d,cx,cy)
    side=lambda a,b:(d.text((cx-300,cy-40),a,font=AN(70),fill=WHT,anchor='rm',stroke_width=4,stroke_fill=BK),d.text((cx+300,cy-40),b,font=AN(70),fill=OR,anchor='lm',stroke_width=4,stroke_fill=BK))
    if m=='feed':
        items=[('OLYMPIAN BLOCK START','SLOW-MO'),('3 DRILLS FOR TOP SPEED','FREE'),('FULL SPRINT WORKOUT','COACH'),('HOW TO RUN THE CURVE','DRILL'),('PRO WARMUP ROUTINE','FREE'),('SQUAT FOR SPEED','LIFT')]
        off=(u*60)%170
        for i in range(-1,7):
            y=cy-330+i*170-off+170
            if y<cy-370 or y>cy+300: continue
            a,b=items[i%len(items)]
            d.rounded_rectangle((cx-200,y,cx+200,y+150),18,fill=(36,36,42))
            d.polygon([(cx-170,y+40),(cx-170,y+110),(cx-120,y+75)],fill=OR)
            d.text((cx-100,y+55),a,font=RU(24),fill=WHT,anchor='lm'); d.text((cx-100,y+100),b,font=RU(22),fill=OR,anchor='lm')
        side('WATCH','LEARN')
    elif m=='slowmo':
        ph=(u*1.2)%1.0; s=170
        # simple running stick figure cycling slowly
        a=math.sin(ph*2*math.pi)
        px,py=cx,cy+40
        d.ellipse((px-22,py-230,px+22,py-186),outline=WHT,width=7); d.line([(px,py-186),(px+10,py-60)],fill=WHT,width=8)
        d.line([(px+10,py-60),(px+10+70*a,py+20),(px+10+90*a-20,py+110)],fill=WHT,width=8)
        d.line([(px+10,py-60),(px+10-70*a,py+20),(px+10-90*a-20,py+110)],fill=WHT,width=8)
        d.line([(px+4,py-160),(px+4-60*a,py-100),(px+4-40*a+30,py-60)],fill=WHT,width=7); d.line([(px+4,py-160),(px+4+60*a,py-100),(px+4+40*a+30,py-60)],fill=WHT,width=7)
        d.rounded_rectangle((cx-190,cy-350,cx-40,cy-300),12,fill=RED); txt(d,(cx-115,cy-325),'240 FPS',RU(26),WHT)
        txt(d,(cx,cy+300),f'FRAME {int(u*240)%2000:04d}',RU(28),OR)
        side('FILM IT','FIX IT')
    elif m=='results':
        txt(d,(cx,cy-320),'STATE RANKINGS · 100M',RU(26),OR)
        names=['RUNNER A','RUNNER B','RUNNER C','YOU','RUNNER D','RUNNER E','RUNNER F']
        for i,nm in enumerate(names):
            k=eo((u-i*0.25)/0.3)
            if k<=0: continue
            y=cy-250+i*80; you=nm=='YOU'
            d.rounded_rectangle((cx-200+(1-k)*200,y,cx+200,y+66),12,fill=OR if you else (36,36,42))
            d.text((cx-180,y+33),f'{i+1}. {nm}',font=RU(26),fill=BK if you else WHT,anchor='lm'); d.text((cx+180,y+33),f'{10.58+i*0.07:.2f}',font=AN(36),fill=BK if you else WHT,anchor='rm')
        side('SEE IT','CHASE IT')
    elif m=='viral':
        v=int(2_400_000*eo(u/3.0))
        txt(d,(cx,cy-60),f'{v:,}',AN(80),WHT); txt(d,(cx,cy+20),'VIEWS',RU(30),OR)
        for i in range(4):
            k=eb((u-0.4-i*0.6)/0.3)
            if k>0:
                y=cy-330+i*0+i*0; y=cy+90+i*70
                d.rounded_rectangle((cx-200,y,cx-200+400*k,y+56),14,fill=(36,36,42))
                if k>0.7: d.text((cx-180,y+28),['🔥 HS KID RUNS 10.1','NEW STATE RECORD','EVERYONE SHARING','"I CAN DO THAT"'][i].replace('🔥 ',''),font=RU(24),fill=WHT,anchor='lm')
        side('ONE NIGHT','WHOLE COUNTRY')
def s_bars(img,d,sc,u,dur,t):
    txt(d,(960,170),sc['title'],RU(48),OR)
    x0,x1=520,1600; Xs=lambda s:x0+(s-9.6)/(10.05-9.6)*(x1-x0)
    xl=Xs(10.0); d.line([(xl,230),(xl,860)],fill=RED,width=6); txt(d,(xl,215),'10.00',AN(40),RED)
    for i,(n,s) in enumerate(sc['r']):
        k=eo((u-0.2-i*0.18)/0.6); y=250+i*75
        d.text((x0-20,y+28),n,font=AN(44),fill=WHT,anchor='rm')
        xe=x0+(Xs(s)-x0)*k; d.rectangle((x0,y+6,xe,y+52),fill=GOLD if i==0 else OR)
        if k>0.95: d.text((xe+14,y+28),f'{s:.2f}',font=AN(40),fill=WHT,anchor='lm')
    if u>2.4: txt(d,(960,920-40),'ALL 8 UNDER 10',AN(64),GOLD,sw=4)
def s_follow(img,d,sc,u,dur,t):
    k=eb(u/0.4); txt(d,(960,300),'DROP YOUR 100 TIME',AN(120*k),WHT,sw=5)
    k2=eb((u-0.8)/0.4)
    if k2>0: txt(d,(960,440),'HOW FAST IS THIS GENERATION?',RU(48*k2),OR)
    k3=eb((u-2.6)/0.4)
    if k3>0:
        f=AN(100*k3*(1+0.03*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((960-tw/2-60,640-80*k3,960+tw/2+60,640+80*k3),80,fill=OR); txt(d,(960,644),'FOLLOW SLIDER ACADEMY',f,BK)
F={'year':s_year,'title':s_title,'list':s_list,'icon':s_icon,'stat':s_stat,'stat2':s_stat2,'crouch':s_crouch,'versus':s_versus,'chart':s_chart,'race':s_race,'speedo':s_speedo,'phone':s_phone,'bars':s_bars,'follow':s_follow}
# ---- captions
CH=[]
for e,s in zip(sent,SC):
    w=s['cap'].split(); n=len(w); g=[]; i=0
    while i<n:
        k=4 if n-i!=5 else 5
        g.append(w[i:i+k]); i+=k
    tot=sum(len(' '.join(x)) for x in g); t=e['t0']
    for x in g:
        dt=(e['t1']-e['t0'])*len(' '.join(x))/tot; CH.append((t,t+dt,' '.join(x).upper())); t+=dt
KEYW={'SPEED','FASTEST','KNOWLEDGE','BOLT','OWENS','RECORD','CINDERS','BLOCKS','SPIKES','TRACK','SCIENCE','STRENGTH','DRUGS','PHONE','FREE','YOU','GENERATION','SLIDER','ACADEMY','GOLD'}
def caption(img,t):
    for a,b,s in CH:
        if a<=t<b:
            d=ImageDraw.Draw(img); k=eo((t-a)/0.1); f=AN(66*(0.9+0.1*k)); words=s.split()
            tw=sum(d.textlength(x+' ',font=f) for x in words)-d.textlength(' ',font=f); x=960-tw/2
            for wd in words:
                c=OR if (any(ch.isdigit() for ch in wd) or wd.strip('.,!?"\'') in KEYW) else WHT
                d.text((x,985),wd,font=f,fill=c,anchor='lm',stroke_width=6,stroke_fill=(0,0,0)); x+=d.textlength(wd+' ',font=f)
            return
def topbar(img,t):
    d=ImageDraw.Draw(img)
    d.text((40,50),'SLIDER',font=AN(46),fill=WHT,anchor='lm'); d.text((42,88),'ACADEMY',font=RU(19),fill=OR,anchor='lm')
    p=PN.get(part_at(t),'')
    if p: d.text((W-40,60),p,font=RU(24),fill=WHT,anchor='rm')
    # timeline
    x0,x1,y=470,1230,62; d.line([(x0,y),(x1,y)],fill=(90,90,100),width=4)
    for yr in (1900,1925,1950,1975,2000,2025):
        x=x0+(yr-1896)/(2026-1896)*(x1-x0); d.line([(x,y-8),(x,y+8)],fill=(90,90,100),width=3); d.text((x,y+26),str(yr),font=RU(18),fill=GRY,anchor='mm')
    yv=year_at(t); x=x0+(yv-1896)/(2026-1896)*(x1-x0)
    d.line([(x0,y),(x,y)],fill=OR,width=4); d.ellipse((x-11,y-11,x+11,y+11),fill=OR); d.text((x,y-26),str(int(round(yv))),font=AN(28),fill=WHT,anchor='mm')
def card(img,t):
    for c in cards:
        u=(t-c['t'])/1.1
        if 0<=u<1:
            d=ImageDraw.Draw(img)
            x=-W*0.3+(W*2.6)*eio(u)-W*0.65 if False else None
            cov=eio(u/0.3) if u<0.75 else 1-eio((u-0.75)/0.25)
            L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
            xa=-400+(W+800)*cov if u<0.75 else W+400-(W+800)*cov
            if u<0.75: dl.polygon([(-400,0),(xa+300,0),(xa,H),(-400,H)],fill=OR+(255,))
            else: dl.polygon([(W-(W+800)*cov+300+400*0,0),(W+400,0),(W+400,H),(W-(W+800)*cov,H)],fill=OR+(255,))
            img.alpha_composite(L); d=ImageDraw.Draw(img)
            if 0.18<u<0.85:
                k=eb((u-0.18)/0.25); a,b=c['card'].split(' · ')
                txt(d,(960,400),a,AN(110*k),BK); txt(d,(960,580),b,AN(190*k if len(b)<14 else 130*k),WHT,sw=6,sf=BK)
def frame(fi,save=True):
    t=fi/FPS; img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    cur=None
    for st,sc,en in SCN:
        if st<=t: cur=(st,sc,en)
    if cur:
        st,sc,en=cur; F[sc['t']](img,d,sc,t-st,en-st,t)
        if sc.get('old'): img=oldfilm(img,t)
        # crossfade in
        u=t-st
        if u<0.15:
            pass
    topbar(img,t); caption(img,t); card(img,t)
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.3: a*=t/0.3
    if t>DUR-0.6: a*=cl((DUR-t)/0.6)
    out=a.clip(0,255).astype(np.uint8)
    if not save: return out
    Image.fromarray(out).save('fr/%05d.jpg'%fi,quality=90)
SEG=300
def seg(k):
    import subprocess
    fn='seg/s%03d.mp4'%k
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for fi in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(fi,False).tobytes())
    p.stdin.close(); p.wait(); return fn
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='video':
        os.makedirs('seg',exist_ok=True); ks=list(range((N+SEG-1)//SEG))
        with Pool(8) as P: fs=P.map(seg,ks,chunksize=1)
        open('seg/list.txt','w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in fs)); sys.exit()
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only,chunksize=16)
