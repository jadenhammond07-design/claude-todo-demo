# Short 1: Why the 300m hurdles is my favorite event (look: red track lanes, top-down race map)
import sys; sys.path.insert(0,'..')
from common import *
TRK=(158,58,42); TRKD=(110,36,26); WHT=(248,246,240); CRM=(255,226,170); YEL=(255,214,0); BLK=(20,14,12); BLU=(70,170,255)
def make_bg():
    im=Image.new('RGB',(W,H),TRK); a=np.array(im).astype(np.float32)
    rng=np.random.default_rng(3); a+=rng.normal(0,7,(H,W,1))  # rubber grain
    yy,xx=np.mgrid[0:H,0:W]; a*=(1-0.45*(((xx-540)/760)**2+((yy-960)/1200)**2))[...,None]
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for x in range(-40,W+80,150): d.line([(x,0),(x,H)],fill=(232,222,210),width=6)
    for i,x in enumerate(range(35,W,150)): d.text((x+40,1860),str(i+1),font=AN(60),fill=(232,222,210),anchor='mm')
    ov=Image.new('RGBA',(W,H),(0,0,0,70)); im=im.convert('RGBA'); im.alpha_composite(ov); return im
BG=make_bg()
REPL=[('three hundred','300'),('Thirty six inches','36 inches'),('eight hurdles','8 hurdles'),('hurdle six','hurdle 6'),('PR','PR')]
CH=build_caps(REPL); KEY=('300','HURDLES','8','36','SIX','6','BRICKS','FORM','SPECIAL','SPEED','PAIN','PR','SPRINT','DISTANCE','CURVE','FAVORITE')
def cardfx(img,d,u,top,bot):
    bx=-W+W*eo(u/0.3) if u<0.8 else W*eio((u-0.8)/0.2)
    for i in range(3): d.polygon([(bx+i*40-200,700),(bx+W+i*40,660),(bx+W+i*40,1180),(bx+i*40-200,1220)],fill=(WHT if i==2 else (230,200,190)))
    k=eb((u-0.2)/0.3)
    if k>0:
        txt(d,(W/2+bx*0.3,800),top,RU(58*k),TRK); f=AN(190*k if len(bot)<9 else 150*k); txt(d,(W/2+bx*0.3,960),bot,f,BLK)
        d.rectangle((W/2-300*k+bx*0.3,1080,W/2+300*k+bx*0.3,1092),fill=TRK)
TH=dict(acc=YEL,cap=WHT,dim=(30,8,4),cardfx=cardfx,capy=1690)
# --- race map (top-down oval), race progress through the parts
OX,OY,RX,RY=540,520,330,200
def oval_pt(s):
    # s in [0,1] around a 400m oval starting at finish line (bottom right), counter-clockwise
    L=400.0; st=84.39; cr=115.61; R=RY; sx=RX-R
    m=(s%1)*L
    if m<st: return (OX+sx-m*(2*sx/st),OY+R)  # home straight going left? (we draw finish on right)
    m-=st
    if m<cr: a=math.pi/2+m/cr*math.pi; return (OX-sx+R*math.cos(a),OY+R*math.sin(a))
    m-=cr
    if m<st: return (OX-sx+m*(2*sx/st),OY-R)
    m-=st; a=-math.pi/2+m/cr*math.pi; return (OX+sx+R*math.cos(a),OY+R*math.sin(a))
# 300m race: start = 300m before finish going the race direction. Race runs opposite of our param, so use s=1-x
def race_pt(x):  # x 0..1 of 300m
    m=300*(1-x); return oval_pt(m/400)
def progress(t):
    keys=[(0,0),(S('SPRINT',0),0),(S('HURDLES',0),0.28),(S('WALL',0),0.62),(S('RARE',0),0.93),(S('RARE',0)+2.5,1.0)]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if t<b: return va+(vb-va)*eio((t-a)/max(0.01,b-a))
    return 1.0
def racemap(img,t,alpha=1):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((OX-RX-60,OY-RY-70,OX+RX+60,OY+RY+70),40,fill=(20,10,8,190))
    for k in (0,22):
        pts=[oval_pt(s/200) for s in range(201)]; pts=[(x+(k if x>OX else -k)*0,y) for x,y in pts]
    for w,c in ((34,(200,80,60,255)),(2,(255,255,255,120))): d.line([oval_pt(s/200) for s in range(201)],fill=c,width=w,joint='curve')
    d.ellipse((OX-RX+RY*0.9,OY-RY*0.55,OX+RX-RY*0.9,OY+RY*0.55),fill=(40,110,50,255))
    # 300m course highlight + hurdles (first at 45m, then every 35m)
    pts=[race_pt(i/120) for i in range(121)]; d.line(pts,fill=(255,255,255,90),width=8)
    p=progress(t)
    for h in range(8):
        hx=(45+35*h)/300; x,y=race_pt(hx); c=YEL if p>hx else WHT
        d.rectangle((x-7,y-7,x+7,y+7),fill=c+(255,))
    done=[race_pt(i/120*p) for i in range(int(120*p)+1)]
    if len(done)>1: d.line(done,fill=YEL+(255,),width=10)
    x,y=race_pt(p); d.ellipse((x-18,y-18,x+18,y+18),fill=BLU+(255,),outline=WHT+(255,),width=4)
    sx,sy=race_pt(0); txt(d,(sx,sy-40),'START',RU(26),WHT+(255,)); fx,fy=race_pt(1); txt(d,(fx+5,fy+48),'FINISH',RU(26),WHT+(255,))
    txt(d,(OX,OY-14),f'{int(300*p):3d} M',AN(66),WHT+(255,)); txt(d,(OX,OY+40),f'HURDLES {sum(1 for h in range(8) if p>(45+35*h)/300)}/8',RU(26),CRM+(255,))
    if alpha<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*alpha)))
    img.alpha_composite(L)
def g_hook(img,t):
    d=ImageDraw.Draw(img); k=eb((t-0.15)/0.4)
    txt(d,(W/2,1080),'300H',AN(300*k),WHT,sw=8,sf=BLK)
    if t>0.6: kk=eo((t-0.6)/0.3); d.rounded_rectangle((W/2-330*kk,1250,W/2+330*kk,1350),20,fill=YEL); txt(d,(W/2,1300),'MY FAVORITE EVENT',AN(72*kk),BLK)
    t1=S('HOOK',1)
    if t>t1:
        k2=eb((t-t1)/0.3); cx,cy=880,900; r=110*k2; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=YEL,outline=BLK,width=6); txt(d,(cx,cy),'#1',AN(120*k2),BLK)
def g_sprint(img,t):
    d=ImageDraw.Draw(img); t0=S('SPRINT',0); k=eb((t-t0)/0.3)
    txt(d,(W/2,960),'SPRINT',AN(150*k),WHT,sw=6,sf=BLK)
    t1=S('SPRINT',1); v=0.95*eo((t-t1)/1.5) if t>t1 else 0
    d.rounded_rectangle((140,1120,940,1190),35,fill=(40,16,10),outline=WHT,width=4); d.rounded_rectangle((140,1120,140+800*v+1,1190),35,fill=YEL)
    txt(d,(540,1240),f'SPEED  {int(v*100)}%',RU(46),WHT)
    for i,s in enumerate(['300 M','1 CURVE','FULL SPEED']):
        ti=t1+0.4+i*0.6
        if t>ti: kk=eb((t-ti)/0.3); x=200+i*340; d.rounded_rectangle((x-150*kk,1320,x+150*kk,1410),20,fill=WHT); txt(d,(x,1365),s,AN(50*kk),TRK)
def hurdle(d,x,base,hpx,c=WHT):
    d.line([(x-90,base),(x-90,base-hpx)],fill=c,width=10); d.line([(x+90,base),(x+90,base-hpx)],fill=c,width=10)
    d.rectangle((x-100,base-hpx-14,x+100,base-hpx+10),fill=c); d.rectangle((x-100,base-hpx-14,x-40,base-hpx+10),fill=BLK); d.rectangle((x+40,base-hpx-14,x+100,base-hpx+10),fill=BLK)
    d.line([(x-130,base),(x-50,base)],fill=c,width=10); d.line([(x+50,base),(x+130,base)],fill=c,width=10)
def g_hurdles(img,t):
    d=ImageDraw.Draw(img); t0=S('HURDLES',0); base=1470
    n=8 if t>t0+0.5 else 0
    for i in range(8):
        ti=t0+0.2+i*0.12
        if t>ti: kk=eb((t-ti)/0.25); x=110+i*123; hp=70*kk; d.rectangle((x-40,base-hp,x+40,base-hp+10),fill=YEL); d.line([(x-34,base),(x-34,base-hp)],fill=WHT,width=5); d.line([(x+34,base),(x+34,base-hp)],fill=WHT,width=5)
    d.line([(40,base),(1040,base)],fill=WHT,width=4)
    if t>t0: txt(d,(W/2,900),'8 HURDLES',AN(150*eb((t-t0)/0.3)),WHT,sw=6,sf=BLK)
    t1=S('HURDLES',1)
    if t>t1:
        k=eo((t-t1)/0.6); hp=36*7*k; x=420; hb=1340
        hurdle(d,x,hb,hp)
        d.line([(640,hb),(640,hb-hp)],fill=YEL,width=6); d.line([(620,hb-hp),(660,hb-hp)],fill=YEL,width=6)
        txt(d,(800,hb-hp/2),'36"',AN(110),YEL,sw=5,sf=BLK); txt(d,(800,hb-hp/2+80),'BOYS',RU(34),WHT)
    t2=S('HURDLES',2)
    if t>t2:
        k=eb((t-t2)/0.3); d.rounded_rectangle((W/2-340*k,1020,W/2+340*k,1100),20,fill=WHT); txt(d,(W/2,1060),'KEEP YOUR RHYTHM',AN(60*k),TRK)
def g_wall(img,t):
    d=ImageDraw.Draw(img); t0=S('WALL',0)
    form=100-60*eio((t-t0-0.8)/3.5) if t>t0+0.8 else 100
    txt(d,(W/2,900),'HURDLE 6',AN(130*eb((t-t0)/0.3)),WHT,sw=6,sf=BLK)
    # bricks build
    for i in range(12):
        ti=t0+0.6+i*0.09
        if t>ti:
            kk=eo((t-ti)/0.2); r,c=divmod(i,4); x=270+c*140+(70 if r%2 else 0); y=1240-r*70
            d.rectangle((x-64,y-30*kk,x+64,y+30*kk),fill=(150,60,40),outline=(60,20,10),width=5)
    txt(d,(W/2,1060),'LEGS = BRICKS',RU(46),CRM)
    d.rounded_rectangle((140,1330,940,1390),30,fill=(40,16,10),outline=WHT,width=4)
    c=YEL if form>70 else (255,120,40) if form>50 else (255,60,60); d.rounded_rectangle((140,1330,140+800*form/100,1390),30,fill=c)
    txt(d,(540,1440),f'FORM {int(form)}%',RU(46),WHT)
    t2=S('WALL',2)
    if t>t2+1.4:
        k=eb((t-t2-1.4)/0.3); d.rounded_rectangle((W/2-330*k,1500,W/2+330*k,1590),20,fill=YEL); txt(d,(W/2,1545),'HOLD YOUR FORM',AN(66*k),BLK)
def g_rare(img,t):
    d=ImageDraw.Draw(img); L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
    t0=S('RARE',0); k=eb((t-t0)/0.3)
    txt(d,(W/2,880),'NOT MANY DO IT',AN(100*k),WHT,sw=6,sf=BLK)
    t1,t2,t3=S('RARE',1),S('RARE',2),S('RARE',3)
    if t>t1: kk=eo((t-t1)/0.4); cx=380; dl.ellipse((cx-230*kk,1220-230*kk,cx+230*kk,1220+230*kk),fill=(70,170,255,110),outline=(70,170,255,255),width=6)
    if t>t2: kk=eo((t-t2)/0.4); cx=700; dl.ellipse((cx-230*kk,1220-230*kk,cx+230*kk,1220+230*kk),fill=(255,214,0,100),outline=(255,214,0,255),width=6)
    img.alpha_composite(L); d=ImageDraw.Draw(img)
    if t>t1+0.3: txt(d,(290,1180),'SPRINTERS',AN(50),WHT,sw=4,sf=BLK); txt(d,(290,1250),'"TOO LONG"',RU(32),WHT,sw=3,sf=BLK)
    if t>t2+0.3: txt(d,(800,1180),'DISTANCE',AN(50),WHT,sw=4,sf=BLK); txt(d,(800,1250),'"TOO FAST"',RU(32),WHT,sw=3,sf=BLK)
    if t>t3:
        kk=eb((t-t3)/0.3); txt(d,(540,1220),'300H',AN(70*kk),YEL,sw=5,sf=BLK)
        t4=S('RARE',4)
        if t>t4: k4=eb((t-t4)/0.3); d.rounded_rectangle((W/2-250*k4,1490,W/2+250*k4,1580),20,fill=YEL); txt(d,(W/2,1535),'SPECIAL',AN(76*k4),BLK)
def g_outro(img,t):
    d=ImageDraw.Draw(img); t0=S('OUTRO',0)-0.1
    if t>t0:
        k=eb((t-t0)/0.3); txt(d,(300,470),'SPEED',AN(120*k),WHT,sw=6,sf=BLK); txt(d,(540,470),'+',AN(110*k),YEL,sw=6,sf=BLK); txt(d,(780,470),'PAIN',AN(120*k),(255,90,70),sw=6,sf=BLK)
        txt(d,(W/2,610),'= 300H',AN(130*k),YEL,sw=6,sf=BLK)
    t2=S('OUTRO',2)
    if t>t2:
        k=eb((t-t2)/0.3); d.rounded_rectangle((W/2-380*k,820,W/2+380*k,1020),30,fill=(20,10,8),outline=YEL,width=6)
        cur='|' if int(t*3)%2 else ' '; txt(d,(W/2,880),'DROP YOUR PR',RU(46*k),CRM); txt(d,(W/2,960),'__ . __'+cur,AN(80*k),WHT)
    t3=S('OUTRO',3)
    if t>t3:
        k=max(0.2,eb((t-t3)/0.35)); f=AN(78*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1250-55*k,W/2+tw/2+40,1250+55*k),55,fill=YEL); txt(d,(W/2,1252),'FOLLOW SLIDER ACADEMY',f,BLK)
G={'HOOK':g_hook,'SPRINT':g_sprint,'HURDLES':g_hurdles,'WALL':g_wall,'RARE':g_rare,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t); d=ImageDraw.Draw(img)
    if p!='OUTRO': racemap(img,t,alpha=eo((t-0.1)/0.5) if p=='HOOK' else 1)
    G[p](img,t); logo(ImageDraw.Draw(img),40,1790,WHT,YEL)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
