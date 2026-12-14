# Slider Academy Short: Track is the one true sport ("player rating" game-HUD look) 1080x1920 @30
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
W,H,FPS=1080,1920,30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',max(1,int(s))); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',max(1,int(s)))
GOLD=(255,197,49); BG0=(12,12,16); WHT=(245,245,245); GRY=(120,120,135); RED=(255,60,60); OR=(255,122,26)
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eb(x):
    x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
def S(p,i=0): return [e for e in sent if e['part']==p][i]['t0']
PARTS=['SPEED','POWER','SPRING','ENDURE','SKILL']; AX=['SPEED','POWER','SPRING','ENDURANCE','TECHNIQUE']
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-0.8<=t: p=e['part']
    return p
def txt(d,xy,s,f,fill,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def make_bg():
    im=Image.new('RGB',(W,H),BG0); d=ImageDraw.Draw(im)
    # hex pattern
    r=46
    for row in range(-1,int(H/(r*1.5))+2):
        for col in range(-1,int(W/(r*1.732))+2):
            cx=col*r*1.732+(row%2)*r*0.866; cy=row*r*1.5
            pts=[(cx+r*math.cos(math.radians(60*k+30)),cy+r*math.sin(math.radians(60*k+30))) for k in range(6)]
            d.polygon(pts,outline=(22,22,30))
    # vignette glow top
    a=np.array(im).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-540)/600)**2+((yy-560)/420)**2))*26
    a[...,0]+=g; a[...,1]+=g*0.75; a[...,2]+=g*0.1
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
BG=make_bg()
RC=(540,600); RR=230
def ang(i): return -math.pi/2+i*2*math.pi/5
def stat_val(i,t):
    p=PARTS[i]; t0=S(p,1)
    return 0.12+0.87*eo((t-t0)/0.6) if t>=t0 else 0.12
def ovr(t): return int(round(sum(stat_val(i,t) for i in range(5))/5*100))
def radar(img,t,alpha=1.0,glow_i=None):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    cx,cy=RC
    for k in (0.25,0.5,0.75,1.0):
        pts=[(cx+RR*k*math.cos(ang(i)),cy+RR*k*math.sin(ang(i))) for i in range(5)]
        d.polygon(pts,outline=(70,70,85,255),width=2)
    for i in range(5): d.line([(cx,cy),(cx+RR*math.cos(ang(i)),cy+RR*math.sin(ang(i)))],fill=(70,70,85,255),width=2)
    pts=[(cx+RR*stat_val(i,t)*math.cos(ang(i)),cy+RR*stat_val(i,t)*math.sin(ang(i))) for i in range(5)]
    d.polygon(pts,fill=GOLD+(90,),outline=GOLD+(255,),width=5)
    for i,(x,y) in enumerate(pts): d.ellipse((x-9,y-9,x+9,y+9),fill=GOLD)
    for i in range(5):
        x=cx+(RR+62)*math.cos(ang(i)); y=cy+(RR+40)*math.sin(ang(i))
        on=t>=S(PARTS[i],1); col=GOLD if i==glow_i else (WHT if on else GRY)
        txt(d,(x,y-14),AX[i],RU(30),col+(255,))
        txt(d,(x,y+20),str(int(round(stat_val(i,t)*100))),AN(38),col+(255,))
    if alpha<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*alpha)))
    img.alpha_composite(L)
def header(img,t):
    d=ImageDraw.Draw(img)
    d.text((40,70),'SLIDER',font=AN(58),fill=WHT,anchor='lm'); d.text((42,118),'ACADEMY',font=RU(24),fill=OR,anchor='lm')
    # OVR badge
    d.rounded_rectangle((850,40,1040,190),18,fill=(20,20,26),outline=GOLD,width=4)
    txt(d,(945,95),str(ovr(t)),AN(84),GOLD); txt(d,(945,160),'OVR · TRACK',RU(22),WHT)
CH=[]
NUMW={'twenty eight':'28','sixteen':'16','seven':'7','hundred':'100','eight hundred':'800','Forty yard':'40-yard'}
for e in sent:
    s=e['text']
    for a,b in [('twenty eight','28'),('sixteen pound','16-pound'),('seven feet','7 feet'),('eight hundred','800'),('hundred meters','100 meters'),('Forty yard','40-yard')]: s=s.replace(a,b)
    w=s.split(); g=[w[i:i+3] for i in range(0,len(w),3)]
    tot=sum(len(' '.join(x)) for x in g); t=e['t0']
    for x in g:
        dt=(e['t1']-e['t0'])*len(' '.join(x))/tot; CH.append((t,t+dt,' '.join(x).upper())); t+=dt
KEY=('SPEED','POWER','SPRING','ENDURANCE','TECHNIQUE','TRACK','28','16-POUND','7','800','PAIN','TRAINING','CLOCK','GREATEST')
def caption(img,t):
    for a,b,s in CH:
        if a<=t<b:
            k=eo((t-a)/0.12); f=AN(100*(0.85+0.15*k)); d=ImageDraw.Draw(img)
            words=s.split(); tw=sum(d.textlength(x+' ',font=f) for x in words)-d.textlength(' ',font=f)
            x=W/2-tw/2; y=1690
            for wd in words:
                c=GOLD if any(k_ in wd.strip('.,!?') for k_ in KEY) else WHT
                d.text((x,y),wd,font=f,fill=c,anchor='lm',stroke_width=7,stroke_fill=(0,0,0)); x+=d.textlength(wd+' ',font=f)
            d.rectangle((W/2-tw/2*k,y+66,W/2+tw/2*k,y+76),fill=GOLD)
            return
def card(img,t):
    for c in cards:
        u=(t-c['t'])/0.75
        if 0<=u<1:
            a=eio(u/0.2) if u<0.8 else eio((1-u)/0.2)
            ov=Image.new('RGBA',(W,H),(0,0,0,int(200*a))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
            bx=-W+2*W*eo(u/0.35) if u<0.8 else W*eio((u-0.8)/0.2)
            d.polygon([(bx,780),(bx+W,740),(bx+W,1080),(bx,1120)],fill=GOLD)
            if ' · ' in c['card']: top,bot=c['card'].split(' · ')
            else: top,bot='UNLOCKED',c['card']
            k=eb((u-0.25)/0.3)
            if k>0:
                txt(d,(W/2+bx*0.3,840),top,RU(56*k),BG0)
                txt(d,(W/2+bx*0.3,960),bot,AN(170*k if len(bot)<10 else 140*k),BG0)
            if u>0.4 and ' · ' in c['card']: txt(d,(W/2,1200),'STAT UNLOCKED  +99',RU(46),GOLD)
# ---------- part graphics (center zone y≈1000-1500)
def g_hook(img,t):
    d=ImageDraw.Draw(img)
    k=eb((t-0.25)/0.35); txt(d,(W/2,1050),'THE ONE',AN(110*k),WHT,sw=5); txt(d,(W/2,1190),'TRUE SPORT',AN(150*k),GOLD,sw=5)
    if t>S('HOOK',1)-0.1:
        k2=eb((t-S('HOOK',1)+0.1)/0.35)
        d.rectangle((0,1000,W,1500),fill=BG0)
        balls=[('FOOTBALL',(150,80,40)),('HOOPS',(235,120,40)),('SOCCER',(240,240,240))]
        for i,(n,c) in enumerate(balls):
            kk=eb((t-S('HOOK',1)-i*0.22)/0.3)
            if kk<=0: continue
            x=200+i*340; y=1180; r=70*kk
            if n=='FOOTBALL': d.ellipse((x-r*1.35,y-r*0.85,x+r*1.35,y+r*0.85),fill=c); d.line([(x-r*0.5,y),(x+r*0.5,y)],fill=WHT,width=6)
            else:
                d.ellipse((x-r,y-r,x+r,y+r),fill=c)
                if n=='HOOPS': d.line([(x-r,y),(x+r,y)],fill=BG0,width=5); d.line([(x,y-r),(x,y+r)],fill=BG0,width=5)
                else: d.regular_polygon((x,y,r*0.38),5,fill=BG0)
            txt(d,(x,y+125),n,RU(34),WHT)
        k3=eb((t-S('HOOK',1)-0.9)/0.35)
        if k3>0: txt(d,(W/2,1380),'= TRACK + A BALL',AN(96*k3),GOLD,sw=4)
def g_speed(img,t):
    d=ImageDraw.Draw(img); cx,cy,r=540,1300,300
    t0=S('SPEED',3); v=27.8*eo((t-t0)/1.6) if t>t0 else 27.8*0.15*eo((t-S('SPEED',2))/1.0)
    d.arc((cx-r,cy-r,cx+r,cy+r),180,360,fill=(60,60,72),width=26)
    d.arc((cx-r,cy-r,cx+r,cy+r),180,180+180*v/30,fill=GOLD if v<27 else RED,width=26)
    for m in range(0,31,5):
        a=math.pi+math.pi*m/30; d.line([(cx+(r-40)*math.cos(a),cy+(r-40)*math.sin(a)),(cx+(r-70)*math.cos(a),cy+(r-70)*math.sin(a))],fill=WHT,width=4)
        txt(d,(cx+(r-105)*math.cos(a),cy+(r-105)*math.sin(a)),str(m),RU(30),GRY)
    a=math.pi+math.pi*v/30+math.sin(t*40)*0.01*(v>27)
    d.line([(cx,cy),(cx+(r-30)*math.cos(a),cy+(r-30)*math.sin(a))],fill=WHT,width=10); d.ellipse((cx-22,cy-22,cx+22,cy+22),fill=WHT)
    txt(d,(cx,cy-120),f'{v:4.1f}',AN(120),WHT); txt(d,(cx,cy-40),'MPH',RU(40),GOLD)
    if t>t0+1.6: txt(d,(cx,cy+70),'BOLT · TOP SPEED',RU(40),GOLD)
def g_power(img,t):
    d=ImageDraw.Draw(img)
    t0=S('POWER',2); u=cl((t-t0)/1.5)
    pts=[(160+760*s,1480-560*s+520*s*s) for s in np.linspace(0,u*0.95,40)]
    for j in range(1,len(pts)): d.line([pts[j-1],pts[j]],fill=GOLD+(255,) if True else GOLD,width=max(2,int(10*j/len(pts))))
    if t>t0:
        x,y=pts[-1]; d.ellipse((x-34,y-34,x+34,y+34),fill=(170,170,180),outline=WHT,width=4)
        txt(d,(x,y-70),'16 LB',AN(56),WHT,sw=4)
    d.line([(100,1500),(980,1500)],fill=GRY,width=4)
    t1=S('POWER',3)
    if t>t1:
        k=eo((t-t1)/0.35); c=(540,1180)
        for i in range(16):
            a=i*math.pi/8+0.2; r0=60*k; r1=(160+60*(i%2))*k
            d.line([(c[0]+r0*math.cos(a),c[1]+r0*math.sin(a)),(c[0]+r1*math.cos(a),c[1]+r1*math.sin(a))],fill=OR,width=10)
        txt(d,c,'BOOM',AN(130*eb((t-t1)/0.3)),WHT,sw=6)
def g_spring(img,t):
    d=ImageDraw.Draw(img)
    base=1520; ft=75  # px per foot
    t0=S('SPRING',2); h=7*eo((t-t0)/1.0) if t>t0 else 0
    # door (6'8")
    if t>S('SPRING',3)-0.2:
        k=eo((t-S('SPRING',3)+0.2)/0.4)
        dh=6.67*ft*k; d.rectangle((640,base-dh,820,base),outline=WHT,width=6); d.ellipse((790,base-dh*0.5-8,806,base-dh*0.5+8),fill=WHT)
        txt(d,(730,base+40),'DOOR 6\'8"',RU(34),WHT)
    # standards + bar
    for x in (180,560): d.line([(x,base),(x,base-7.4*ft)],fill=GRY,width=8)
    by=base-h*ft; d.line([(180,by),(560,by)],fill=GOLD,width=10)
    txt(d,(370,by-50),f"{h:3.1f} FT",AN(84),GOLD,sw=4)
    d.line([(100,base),(980,base)],fill=GRY,width=4)
    t2=S('SPRING',4)
    if t>t2:
        pass
def g_endure(img,t):
    d=ImageDraw.Draw(img)
    cx,cy=540,1130; rx,ry=300,170
    t0=S('ENDURE',2); u=cl((t-t0)/3.0)*2
    d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),outline=(60,60,72),width=22)
    for lap in range(2):
        f=cl(u-lap)
        if f>0: d.arc((cx-rx+lap*26,cy-ry+lap*26,cx+rx-lap*26,cy+ry-lap*26),-90,-90+360*f,fill=GOLD if lap==0 else RED,width=16)
    txt(d,(cx,cy-20),f'LAP {min(2,int(u)+1)}/2',AN(80),WHT); txt(d,(cx,cy+50),'800 M',RU(40),GOLD)
    bpm=int(120+75*cl((t-t0)/4.5)); y0=1440
    pts=[]
    for x in range(80,1000,6):
        ph=(x/6+t*60)%55
        yy=y0-(-30 if 10<ph<13 else 110 if 13<=ph<16 else -40 if 16<=ph<19 else 0)
        pts.append((x,yy))
    d.line(pts,fill=RED,width=5); txt(d,(940,1340),f'{bpm} BPM',RU(40),RED,anchor='rm')
    t2=S('ENDURE',4)
    if t>t2:
        k=eb((t-t2)/0.25); jx=math.sin(t*70)*8
        ov=Image.new('RGBA',(W,H),(255,0,0,int(60*cl(1-(t-t2)/0.6)))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
        txt(d,(W/2+jx,1000),'PAIN',AN(200*k),RED,sw=8)
def g_skill(img,t):
    d=ImageDraw.Draw(img)
    t0=S('SKILL',2)
    if t>t0:
        k=eb((t-t0)/0.3); txt(d,(W/2,1000),'TALENT',AN(110*k),GRY,sw=4)
        if t>t0+0.8: d.line([(300,1000),(780,1000)],fill=RED,width=14)
    t1=S('SKILL',3)
    if t>t1:
        yrs=int(1+9*eo((t-t1)/2.0)); txt(d,(W/2,1170),f'{yrs} YEARS',AN(140),GOLD,sw=5)
        bw=760*eo((t-t1)/2.0); d.rounded_rectangle((160,1270,920,1310),20,outline=WHT,width=3); d.rounded_rectangle((160,1270,160+bw,1310),20,fill=GOLD)
        txt(d,(W/2,1350),'OF TRAINING',RU(42),WHT)
    t2=S('SKILL',4)
    if t>t2:
        k=eb((t-t2)/0.3); d.rounded_rectangle((W/2-330*k,1420,W/2+330*k,1530),20,fill=RED); txt(d,(W/2,1476),'NOT EVERYBODY',AN(76*k),WHT)
def g_proof(img,t):
    d=ImageDraw.Draw(img)
    k=eb((t-S('PROOF',0)+0.2)/0.35); txt(d,(W/2,960),'NFL COMBINE',AN(100*k),WHT,sw=4)
    for i,n in enumerate(['40-YARD DASH','VERTICAL JUMP','BROAD JUMP']):
        ti=S('PROOF',1+i)
        if t>ti:
            kk=eo((t-ti)/0.25); y=1080+i*115; x=140-200*(1-kk)
            d.rounded_rectangle((x,y,x+800,y+95),16,fill=(26,26,34),outline=GRY,width=3)
            d.text((x+30,y+48),n,font=AN(60),fill=WHT,anchor='lm')
            if t>S('PROOF',4):
                ks=eb((t-S('PROOF',4)-i*0.12)/0.25)
                if ks>0:
                    d.rounded_rectangle((x+560,y+12,x+780,y+83),12,outline=GOLD,width=5); txt(d,(x+670,y+48),'TRACK ✓' if False else 'TRACK',AN(52*ks),GOLD)
    t5=S('PROOF',5)
    if t>t5:
        k=eb((t-t5)/0.35)
        ov=Image.new('RGBA',(W,H),(12,12,16,int(240*cl(k)))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
        cx,cy=540,880; s=90*k
        d.polygon([(cx-1.6*s,cy+s*0.6),(cx-1.6*s,cy-s*0.6),(cx-0.8*s,cy),(cx,cy-s),(cx+0.8*s,cy),(cx+1.6*s,cy-s*0.6),(cx+1.6*s,cy+s*0.6)],fill=GOLD)
        txt(d,(W/2,1080),'DECATHLON CHAMP',AN(90*k),WHT,sw=4); txt(d,(W/2,1200),"WORLD'S GREATEST ATHLETE",AN(70*k),GOLD,sw=4)
def g_outro(img,t):
    d=ImageDraw.Draw(img)
    for i,(n,y) in enumerate([('NO REFS',310),('NO JUDGES',460)]):
        ti=S('OUTRO',i)-(0.75 if i==0 else 0)
        if t>ti:
            k=eb((t-ti)/0.3); txt(d,(W/2,y),n,AN(110*k),WHT,sw=5)
            if t>ti+0.35: d.line([(W/2-260,y+8),(W/2+260,y-8)],fill=RED,width=14)
    t2=S('OUTRO',2)
    if t>t2:
        k=max(0.3,eb((t-t2)/0.35)); cx,cy,r=540,840,170*k
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=WHT,width=12); d.rectangle((cx-30*k,cy-r-50*k,cx+30*k,cy-r-10),fill=WHT)
        a=-math.pi/2+(t-t2)*2*math.pi/1.2; d.line([(cx,cy),(cx+r*0.8*math.cos(a),cy+r*0.8*math.sin(a))],fill=GOLD,width=10)
        el=t-t2; txt(d,(cx,cy+r*0.45),f'{el:05.2f}',AN(60*k),GOLD)
    t3=S('OUTRO',3)
    if t>t3:
        k=eb((t-t3)/0.3); txt(d,(W/2,1110),'NAME A SPORT THAT',AN(80*k),WHT,sw=4); txt(d,(W/2,1210),'TESTS MORE',AN(110*k),GOLD,sw=4)
    t4=S('OUTRO',4)
    if t>t4:
        k=eb((t-t4)/0.3); txt(d,(W/2,1330),"I'LL WAIT...",RU(50*k),GRY)
    t5=S('OUTRO',5)
    if t>t5:
        k=max(0.2,eb((t-t5)/0.35)); f=AN(78*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1480-55*k,W/2+tw/2+40,1480+55*k),55,fill=GOLD); txt(d,(W/2,1482),'FOLLOW SLIDER ACADEMY',f,BG0)
G={'HOOK':g_hook,'SPEED':g_speed,'POWER':g_power,'SPRING':g_spring,'ENDURE':g_endure,'SKILL':g_skill,'PROOF':g_proof}
def frame(fi):
    t=fi/FPS; img=BG.copy().convert('RGBA'); p=part_at(t)
    if p=='OUTRO':
        g_outro(img,t)
    else:
        if p=='HOOK':
            k=eo((t-0.1)/0.5); radar(img,t,alpha=k)
        else: radar(img,t,glow_i=PARTS.index(p) if p in PARTS else None)
        G[p](img,t)
    header(img,t); caption(img,t); card(img,t)
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.25: a*=t/0.25
    if t>DUR-0.4: a*=cl((DUR-t)/0.4)
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save('fr/%05d.jpg'%fi,quality=92)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only)
