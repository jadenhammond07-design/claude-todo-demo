# Short: STATIC STRETCHING BEFORE RACES (dynamic warm-up checklist)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('thirty seconds','30 seconds'),('Five minutes','5 minutes'),('three build ups','3 build-ups'),('two starts','2 starts')])
KEY=('SLOWER.','STRETCH','STATIC','MINUTE','POWER','30','FINE.','FASTER','MOVING','JOGGING.','SWINGS.','SKIPS.','KICKS.','BUILD-UPS,','STARTS.','SAVE','YES','NO?','COMMENT')
TH=dict(acc=GN,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def g_hook(img,t):
    t1=S('HOOK',1); put(img,clip('B',t*30),z=1+.04*t,sat=.5,bri=.45); grad(img,.6,.9); d=ImageDraw.Draw(img)
    pe(img,'🧘',W/2,560,300,pop(t,.05),rot=6*math.sin(t*3))
    slam(img,'THAT STRETCH',W/2,880,120,t,.3,WH,10)
    if t>=t1: stamp(img,'IS MAKING YOU SLOWER?',1150,RD,t-t1,80); pe(img,'🐌',W/2,1350,150,pop(t,t1+.4))
def g_why(img,t):
    t0,t1,t2=[S('WHY',i) for i in range(3)]
    dim(img,1,(10,12,18)); rays(img,t,BL,a=16); d=ImageDraw.Draw(img)
    slam(img,'THE STUDIES',W/2,360,120,t,t0,WH,10)
    if t>=t0+.8:
        k=pop(t,t0+.8); card_box(d,W/2,640,860,300,k,col=(60,14,20),out=RD)
        if k>.6: txt(d,(W/2,580),'HOLD 60s+',AN(110),RD,sw=4); txt(d,(W/2,700),'= A LITTLE LESS POWER',AN(60),WH,sw=3)
    if t>=t1:
        k=pop(t,t1); card_box(d,W/2,1000,860,260,k,col=(14,40,24),out=GN)
        if k>.6: txt(d,(W/2,960),'UNDER 30s',AN(100),GN,sw=4); txt(d,(W/2,1060),'MOSTLY FINE',AN(60),WH,sw=3)
    if t>=t2: stamp(img,'BUT IT WON\'T MAKE YOU FAST',1330,(40,40,55),t-t2,70)
def g_fix(img,t):
    t0=S('FIX',0); ts=[S('FIX',i) for i in range(1,6)]
    put(img,clip('A',(t-t0)*30),sat=.4,bri=.3); dim(img,.35); d=ImageDraw.Draw(img)
    slam(img,'WARM UP MOVING',W/2,360,120,t,t0,GN,10); txt(d,(W/2,480),'RACE-DAY CHECKLIST',AN(54),WH,sw=3) if t>t0+.4 else None
    L=['5 MIN JOG','LEG SWINGS','A-SKIPS + B-SKIPS','HIGH KNEES + BUTT KICKS','3 BUILD-UPS + 2 STARTS']
    for i,(s,tt) in enumerate(zip(L,ts)):
        k=pop(t,tt)
        if k<=0: continue
        y=620+i*150; d.rounded_rectangle((100,y-58,980,y+58),30,fill=(14,22,18),outline=GN,width=5)
        pe(img,'✅',170,y,76,k); txt(d,(240,y),s,AN(62),WH,anchor='lm',sw=3)
def g_outro(img,t):
    t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    split(img,t,(10,80,35),(120,10,20)); dim(img,.2); d=ImageDraw.Draw(img)
    slam(img,'SAVE THIS 📌'.replace(' 📌',''),W/2,380,130,t,t0,YL,12,t1=t1); pe(img,'📌',W/2,560,150,pop(t,t0)) if t<t1 else None
    if t>=t1: slam(img,'STILL STRETCH',W/2,330,110,t,t1,WH,10); slam(img,'BEFORE RACES?',W/2,460,110,t,t1+.3,WH,10)
    if t>t2:
        s=1+.06*math.sin(t*9); k=pop(t,t2); card_box(d,290,820,440,440,k*s,col=(10,60,25),out=GN)
        if k>.6: pe(img,'✅',290,750,160,k); txt(d,(290,940),'YES',AN(120),GN)
        k2=pop(t,t2+.35); card_box(d,790,820,440,440,k2*s,col=(70,10,15),out=RD)
        if k2>.6: pe(img,'❌',790,750,160,k2); txt(d,(790,940),'NO',AN(120),RD)
        slam(img,'VS',W/2,820,110,t,t2+.3,WH,12)
    if t>t3: slam(img,'COMMENT',W/2,1170,110,t,t3); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t3))
G={'HOOK':g_hook,'WHY':g_why,'FIX':g_fix,'OUTRO':g_outro}
BIG=[.05,S('HOOK',1),S('WHY',0)+.8,S('WHY',2),S('FIX',0),S('OUTRO',2)+.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
