# Short: DON'T GO ALL OUT IN INDOOR SEASON (peak too early, cold = pulls, outdoor matters more)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([])
KEY=('STOP','ALL','OUT','INDOOR','INDOORS?','WINTER.','OUTDOOR','SPRING,','STATE','FEBRUARY,','FLAT','MAY.','COLD.','TIGHT','HAMSTRINGS','PULL.','JANUARY','WIPE','WHOLE','MATTERS','MOST.','SHARP.','START.','LONGER.','BEST','YES','NO?','COMMENT')
TH=dict(acc=(120,200,255),cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
ICE=(120,200,255); MON=['DEC','JAN','FEB','MAR','APR','MAY','JUN']
def snow(img,t,n=34,a=1.0):
    for i in range(n):
        x=(i*263+60*math.sin(t*.8+i))%W; y=((t*(120+(i*37)%140)+i*311)%(H+200))-100
        pe(img,'❄️',x,y,30+(i%4)*14,a)
def cal(d,t,t0,y=720,cross=None):
    x0,x1=90,990; cw=(x1-x0)/7; k=eo((t-t0)/.6)
    for i,m in enumerate(MON):
        x=x0+cw*i+cw/2
        if k*7>i: txt(d,(x,y+150),m,AN(54),WH,sw=3)
    if k>.3:
        d.rounded_rectangle((x0+4,y-60,x0+cw*3.5,y+60),26,fill=(40,110,200)); txt(d,(x0+cw*1.75,y),'INDOOR',AN(70),WH,sw=3)
    if k>.7:
        d.rounded_rectangle((x0+cw*3.5+8,y-60,x1-4,y+60),26,fill=(230,110,20)); txt(d,(x0+cw*5.25,y),'OUTDOOR',AN(70),WH,sw=3)
    if cross is not None and t>cross:
        u=eo((t-cross)/.3); a=(x0+cw*3.5+8,y-70); b=(x1,y+70)
        d.line([a,(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)],fill=RD,width=22)
        d.line([(a[0],b[1]),(a[0]+(b[0]-a[0])*u,b[1]-(b[1]-a[1])*u)],fill=RD,width=22)
    return x0,cw
def g_hook(img,t):
    t1,t2=S('HOOK',1),S('HOOK',2)
    put(img,clip('A',t*30),z=1+.04*t,sat=.4,bri=.5); dim(img,.3,(0,30,70)); snow(img,t); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'STOP',W/2,520,330,t,.05,RD,14)
    slam(img,'GOING ALL OUT',W/2,780,120,t,.5,WH,10); slam(img,'INDOORS',W/2,920,150,t,.9,ICE,10)
    if t>=t1: pe(img,'🥶',W/2,1200,220,pop(t,t1),rot=8*math.sin(t*8))
    if t>=t2: stamp(img,"HERE'S WHY",1430,(30,90,180),t-t2,90)
def g_peak(img,t):
    t0,t1,t2=[S('PEAK',i) for i in range(3)]
    dim(img,1,(8,14,26)); rays(img,t,(40,110,200),a=20); d=ImageDraw.Draw(img)
    slam(img,'WHEN DO YOU PEAK?',W/2,340,100,t,t0,WH,10)
    x0,cw=cal(d,t,t0,y=760)
    if t>=t1+1.2:
        x=x0+cw*5.5; k=pop(t,t1+1.2); pe(img,'🏆',x,600,120,k); pill(d,x-60,500,'STATE + BIG MEETS',AN(44),(230,110,20),WH,k)
    if t>=t2:
        u=cl((t-t2)/1.6); P=[]
        for i in range(61):
            v=i/60*u; x=x0+cw*(.5+v*6); m=v*6
            y=1300-260*math.exp(-((m-2)**2)/1.1)
            P.append((x,y))
        d.line([(x0,1300),(x0+cw*7,1300)],fill=(70,80,100),width=4)
        if len(P)>1: d.line(P,fill=YL,width=12,joint='curve')
        if u>.35: pill(d,x0+cw*2.5,1000,'PEAK IN FEB',AN(50),(40,110,200),WH,pop(t,t2+.6))
        if u>.95: pill(d,x0+cw*5.5,1220,'FLAT BY MAY',AN(50),RD,WH,pop(t,t2+1.55)); pe(img,'😴',x0+cw*5.5,1120,110,pop(t,t2+1.7))
def g_cold(img,t):
    t0,t1=S('COLD',0),S('COLD',1)
    put(img,clip('C',(t-t0)*30),sat=.2,bri=.45); dim(img,.35,(0,40,90)); snow(img,t,26); d=ImageDraw.Draw(img)
    slam(img,"IT'S COLD",W/2,400,150,t,t0,ICE,12)
    meter(d,150,560,620,.12+.04*math.sin(t*3),ICE,'TEMP',AN(44)); pe(img,'🥶',190,500,0) if False else None
    if t>=t1:
        slam(img,'TIGHT MUSCLES',W/2+90,700,96,t,t1,WH,9)
        u=t-t1; runner(d,W/2+90,1130,2.0,t*9,WH,16)
        if u>1.4:
            fl=int(t*10)%2==0; d.line([(W/2+90,1130),(W/2+90+70,1240)],fill=RD if fl else (255,150,150),width=40)
            pe(img,'⚡',W/2+230,1180,140,pop(t,t1+1.4)); stamp(img,'HAMSTRING PULL',1440,RD,u-1.4,84)
def g_hurt(img,t):
    t0,t1=S('HURT',0),S('HURT',1)
    dim(img,1,(20,6,10)); rays(img,t,RD,a=22); d=ImageDraw.Draw(img)
    slam(img,'1 BAD PULL IN JANUARY',W/2,400,90,t,t0,WH,9)
    pe(img,'🤕',W/2,560,150,pop(t,t0+.4))
    cal(d,t,t0-1,y=860,cross=t0+1.3)
    if t>=t1: stamp(img,'OUTDOOR = WHAT MATTERS',1300,(230,110,20),t-t1,84)
def g_rule(img,t):
    t0,t1,t2,t3=[S('RULE',i) for i in range(4)]
    put(img,clip('B',(t-t0)*30),sat=.5,bri=.4); dim(img,.3); d=ImageDraw.Draw(img)
    slam(img,'USE INDOOR TO GET SHARP',W/2,380,88,t,t0,ICE,9)
    items=[('RACE',t1),('LEARN',t1+.45),('FIX YOUR START',t1+.9),('WARM UP LONGER',t2)]
    for i,(s,ts) in enumerate(items):
        k=pop(t,ts)
        if k<=0: continue
        y=560+i*150; d.rounded_rectangle((150,y-58,930,y+58),30,fill=(16,22,34),outline=ICE,width=5)
        pe(img,'✅',225,y,80,k); txt(d,(300,y),s,AN(70),WH,anchor='lm',sw=3)
    if t>=t3: stamp(img,'SAVE YOUR BEST FOR OUTDOOR',1300,(230,110,20),t-t3,72)
def g_outro(img,t):
    t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    split(img,t,(20,60,120),(150,60,10)); dim(img,.25); snow(img,t,14,.8); d=ImageDraw.Draw(img)
    slam(img,'BE HONEST',W/2,700,150,t,t0,WH,12,t1=t1)
    slam(img,'ALL OUT INDOORS?',W/2,380,120,t,t1,WH,12)
    if t>t2:
        s=1+.06*math.sin(t*9)
        k=pop(t,t2); card_box(d,290,820,440,440,k*s,col=(10,60,25),out=GN)
        if k>.6: pe(img,'✅',290,750,160,k); txt(d,(290,940),'YES',AN(120),GN)
        k2=pop(t,t2+.35); card_box(d,790,820,440,440,k2*s,col=(70,10,15),out=RD)
        if k2>.6: pe(img,'❌',790,750,160,k2); txt(d,(790,940),'NO',AN(120),RD)
        slam(img,'VS',W/2,820,110,t,t2+.3,WH,12)
    if t>t3: slam(img,'COMMENT',W/2,1170,110,t,t3); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t3))
G={'HOOK':g_hook,'PEAK':g_peak,'COLD':g_cold,'HURT':g_hurt,'RULE':g_rule,'OUTRO':g_outro}
BIG=[.05,S('HOOK',2),S('PEAK',2),S('COLD',1)+1.4,S('HURT',0)+1.3,S('RULE',3),S('OUTRO',2)+.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
