# Short: best workouts for a 100m runner (look: coach's chalkboard with chalk diagrams)
import sys; sys.path.insert(0,'..')
from common import *
SLATE=(36,46,42); CHK=(236,236,226); YEL=(255,226,100); PNK=(255,128,150); BLU=(130,205,255); WOOD=(120,78,44)
def make_bg():
    a=np.zeros((H,W,3),np.float32); a[:]=SLATE; rng=np.random.default_rng(2)
    n=rng.normal(0,1,(H//8,W//8)); n=np.kron(n,np.ones((8,8)))[:H,:W]; a+=n[...,None]*5
    for _ in range(14):
        x,y=rng.uniform(0,W),rng.uniform(0,H); r=rng.uniform(120,320); yy,xx=np.ogrid[0:H,0:W]
        a+=(np.exp(-(((xx-x)**2+(yy-y)**2)/(2*r*r)))*14)[...,None]
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,26),fill=WOOD); d.rectangle((0,H-26,W,H),fill=WOOD); d.rectangle((0,0,26,H),fill=WOOD); d.rectangle((W-26,0,W,H),fill=WOOD)
    d.rectangle((80,H-60,260,H-36),fill=(220,220,210)); d.rectangle((300,H-58,380,H-38),fill=(250,200,210))
    return im.convert('RGBA')
BG=make_bg()
def chalk(img,xy,s,size,col=CHK,anchor='mm',font=BB):
    L=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.text(xy,s,font=font(size),fill=col+(255,),anchor=anchor)
    a=np.array(L); rng=np.random.default_rng(int(size)+len(s)); m=rng.uniform(0,1,a.shape[:2])<0.18; a[...,3][m]=(a[...,3][m]*0.35).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a))
def cline(d,pts,col=CHK,w=8): d.line(pts,fill=col,width=w,joint='curve')
REPL=[('Six to eight','6 to 8'),('ten to thirty','10 to 30'),('first thirty','first 30'),('Flying thirties','Flying 30s'),('twenty meters','20 meters'),('thirty meters','30 meters'),
('eighty to one fifty','80 to 150'),('ninety five percent','95%'),('last twenty','last 20'),('three to five','3 to 5'),('five workouts','5 workouts'),('hundred','100')]
CH=build_caps(REPL); KEY=('START','FLYING','SPEED','ENDURANCE','SLED','HILL','BOUNDS','SQUATS','DEADLIFTS','CLEANS','FORCE','REST','TIRED','100','30','20','95%','80','150','10','6','8','3','5','SKIP')
def cardfx(img,d,u,top,bot):
    k=eb(u/0.3) if u<0.8 else 1-eio((u-0.8)/0.2)
    if k<=0.02: return
    num,lab=top,bot
    if num[0].isdigit():
        d.ellipse((540-150*k,760-150*k,540+150*k,760+150*k),outline=YEL,width=10); chalk(img,(540,770),num,int(190*k),YEL)
    else: chalk(img,(540,800),num,int(150*k),YEL)
    chalk(img,(540,1010),lab,int(130*k),CHK)
TH=dict(acc=YEL,cap=CHK,capsf=(20,26,24),capsw=8,dim=(20,26,24),cardfx=cardfx,capy=1700)
def head(img,t):
    d=ImageDraw.Draw(img); logo(d,70,110,CHK,YEL)
    chalk(img,(1010,110),"TODAY'S WORKOUT",54,PNK,anchor='rm')
def stick_crouch(d,x,y,s,col=CHK):
    d.ellipse((x+60*s,y-80*s,x+100*s,y-40*s),outline=col,width=6); cline(d,[(x+75*s,y-45*s),(x-20*s,y-60*s)],col)
    cline(d,[(x-20*s,y-60*s),(x+20*s,y),(x-10*s,y+40*s)],col); cline(d,[(x-20*s,y-60*s),(x-70*s,y-20*s),(x-110*s,y+40*s)],col); cline(d,[(x+60*s,y-45*s),(x+70*s,y+40*s)],col)
def g_hook(img,t):
    d=ImageDraw.Draw(img); k=eb((t-0.1)/0.4)
    if k>0:
        cx,cy,r=540,760,220*k; d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=CHK,width=10); d.rectangle((cx-30*k,cy-r-60*k,cx+30*k,cy-r),outline=CHK,width=8)
        a=-math.pi/2+t*4; cline(d,[(cx,cy),(cx+r*0.8*math.cos(a),cy+r*0.8*math.sin(a))],PNK,10)
        chalk(img,(cx,cy+40),'100M',int(120*k),YEL)
    if t>S('HOOK',1): kk=eb((t-S('HOOK',1))/0.3); chalk(img,(540,1150),'5 WORKOUTS',int(150*kk),CHK); chalk(img,(540,1300),'THAT MAKE YOU FASTER',int(80*kk),PNK)
def g_starts(img,t):
    d=ImageDraw.Draw(img); t0=S('STARTS',0)
    d.line([(100,900),(980,900)],fill=CHK,width=6); stick_crouch(d,220,860,1.4)
    d.polygon([(150,900),(210,900),(150,860)],outline=CHK)
    k=eo((t-t0-0.3)/1.0); x1=260+600*k
    if k>0: cline(d,[(260,960),(x1,960)],YEL,8); d.polygon([(x1,945),(x1+26,960),(x1,975)],fill=YEL); chalk(img,(560,1020),'10 - 30M',80,YEL)
    if t>S('STARTS',1):
        n=min(8,int((t-S('STARTS',1))*5)+1)
        for i in range(n):
            g=i//5; j=i%5; x=300+g*260+j*36
            if j<4: d.line([(x,1150),(x+4,1260)],fill=CHK,width=8)
            else: d.line([(x-150,1230),(x+10,1170)],fill=CHK,width=8)
        chalk(img,(760,1205),'6-8 REPS',80,CHK)
    if t>S('STARTS',2): kk=eb((t-S('STARTS',2))/0.3); chalk(img,(540,1420),'RACE WON IN THE FIRST 30',int(76*kk),PNK)
def g_fly(img,t):
    d=ImageDraw.Draw(img)
    x0,x1,xm,y=100,980,450,820
    for x in range(x0,xm,40): d.line([(x,y),(x+22,y)],fill=CHK,width=6)
    d.line([(xm,y),(x1,y)],fill=YEL,width=14); d.line([(xm,y-40),(xm,y+40)],fill=CHK,width=6)
    chalk(img,((x0+xm)/2,y-60),'20M BUILD',64); chalk(img,((xm+x1)/2,y-60),'30M ALL OUT',64,YEL)
    k=eo((t-S('FLY',1))/2.0)
    if t>S('FLY',1):
        gx0,gy0,gw,gh=140,1300,800,300; d.line([(gx0,gy0),(gx0+gw,gy0)],fill=CHK,width=5); d.line([(gx0,gy0),(gx0,gy0-gh)],fill=CHK,width=5)
        pts=[(gx0+gw*x/40*k,gy0-gh*min(1,(1-math.exp(-x/9)))*0.95) for x in range(0,41)]
        cline(d,pts,PNK,8); chalk(img,(gx0+20,gy0-gh-30),'SPEED',46,CHK,anchor='lm')
    if t>S('FLY',2): kk=eb((t-S('FLY',2))/0.3); chalk(img,(540,1440),'= TOP SPEED',int(110*kk),YEL)
def g_se(img,t):
    d=ImageDraw.Draw(img)
    k=eo((t-S('SE',1))/0.8)
    if k>0:
        d.line([(140,800),(940,800)],fill=CHK,width=6)
        for m,x in ((80,140+800*80/150*k),(150,140+800*k)):
            d.line([(x,770),(x,830)],fill=YEL,width=8); chalk(img,(x,870),f'{m}M',64,YEL)
        chalk(img,(540,700),'REPS',80)
        cx,cy,r=540,1090,170; d.arc((cx-r,cy-r,cx+r,cy+r),180,360,fill=CHK,width=14); d.arc((cx-r,cy-r,cx+r,cy+r),180,180+171*k,fill=PNK,width=14)
        chalk(img,(cx,cy-40),'95%',110,PNK)
    if t>S('SE',2):
        gx0,gy0=160,1460; d.line([(gx0,gy0),(gx0+760,gy0)],fill=CHK,width=5)
        pts1=[(gx0+i*7.6,gy0-200+(max(0,i-60)**2)*0.05) for i in range(101)]; pts2=[(gx0+i*7.6,gy0-200+(max(0,i-60)**2)*0.012) for i in range(101)]
        cline(d,pts1,CHK,5); cline(d,pts2,YEL,7); chalk(img,(gx0+770,gy0-205),'TRAINED',40,YEL,anchor='lm') if False else None
        chalk(img,(540,gy0+60),'HOLD SPEED IN THE LAST 20M',58,YEL)
def g_sled(img,t):
    d=ImageDraw.Draw(img); t0=S('SLED',0)
    k=eb((t-t0)/0.3)
    if k>0:
        d.line([(120,880),(560,880)],fill=CHK,width=6); d.rectangle((150,800,300,860),outline=CHK,width=8); cline(d,[(300,810),(390,720)],CHK); stick_crouch(d,440,860,1.0)
        chalk(img,(260,940),'SLED',64,YEL)
        d.line([(600,900),(960,700)],fill=CHK,width=8); d.line([(600,900),(960,900)],fill=CHK,width=6); chalk(img,(830,950),'HILLS',64,YEL)
    if t>t0+1.0:
        kk=eo((t-t0-1.0)/1.2)
        for i in range(4):
            if kk*4>i: x=160+i*200; d.arc((x,1080,x+200,1260),180,360,fill=PNK,width=8); d.ellipse((x+190,1160,x+210,1180),fill=CHK)
        chalk(img,(540,1320),'BOUNDS',80,PNK)
    if t>S('SLED',1): kk=eb((t-S('SLED',1))/0.3); chalk(img,(540,1460),'HIT THE GROUND HARDER',int(80*kk),YEL)
def g_lift(img,t):
    d=ImageDraw.Draw(img); t0=S('LIFT',0)
    k=eo((t-t0)/0.8); cy=820
    d.line([(160,cy),(920,cy)],fill=CHK,width=14)
    for side in (-1,1):
        for j in range(3):
            if k*3>j: x=540+side*(250+j*44); h=150-j*20; d.rectangle((x-18,cy-h,x+18,cy+h),outline=YEL,width=8)
    for i,(s,c) in enumerate([('SQUATS',CHK),('DEADLIFTS',CHK),('POWER CLEANS',CHK)]):
        if t>t0+0.3+i*0.45: chalk(img,(540,1040+i*90),s,72,c)
    if t>S('LIFT',1):
        kk=eb((t-S('LIFT',1))/0.3); chalk(img,(540,1400),'STRENGTH > FORCE > SPEED',int(84*kk),PNK)
def g_rest(img,t):
    d=ImageDraw.Draw(img); cx,cy,r=540,850,220
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=CHK,width=10)
    for i in range(12): a=i*math.pi/6; d.line([(cx+(r-30)*math.cos(a),cy+(r-30)*math.sin(a)),(cx+(r-10)*math.cos(a),cy+(r-10)*math.sin(a))],fill=CHK,width=6)
    if t>S('REST',1):
        k=eo((t-S('REST',1))/1.4); d.pieslice((cx-r+20,cy-r+20,cx+r-20,cy+r-20),-90,-90+150*k,fill=(70,110,90)); chalk(img,(cx,cy),'3-5 MIN',110,YEL)
    if t>S('REST',2):
        kk=eb((t-S('REST',2))/0.3); chalk(img,(540,1200),'TIRED',int(130*kk),PNK)
        if t>S('REST',3): chalk(img,(540,1350),'= TRAINING TIRED',int(90*eb((t-S('REST',3))/0.3)),CHK)
def g_outro(img,t):
    d=ImageDraw.Draw(img)
    items=['BLOCK STARTS','FLYING 30s','SPEED ENDURANCE','SLEDS + PLYOS','LIFT HEAVY','REST']
    for i,s in enumerate(items):
        ti=S('OUTRO',0)+i*0.15
        if t>ti: chalk(img,(200,520+i*100),f'{i+1}. {s}',70,CHK,anchor='lm')
    if t>S('OUTRO',0)+1.0:
        j=int((t-S('OUTRO',0)-1.0)*3)%6; y=520+j*100; d.ellipse((160,y-50,900,y+50),outline=PNK,width=7)
    if t>S('OUTRO',0): chalk(img,(540,1180),'WHICH ONE DO YOU SKIP?',90,YEL)
    if t>S('OUTRO',2):
        k=max(0.2,eb((t-S('OUTRO',2))/0.35)); f=AN(74*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1400-52*k,W/2+tw/2+40,1400+52*k),52,fill=YEL); txt(d,(W/2,1402),'FOLLOW SLIDER ACADEMY',f,SLATE)
G={'HOOK':g_hook,'STARTS':g_starts,'FLY':g_fly,'SE':g_se,'SLED':g_sled,'LIFT':g_lift,'REST':g_rest,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); head(img,t)
    G[part_at(t)](img,t); caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
