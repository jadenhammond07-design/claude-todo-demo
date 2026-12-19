# Short: TRACK IS HARDER THAN FOOTBALL (+ 4-week football-to-track plan)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('five seconds','5 seconds'),('four hundred','400'),('flying thirties','flying 30s'),('one fifties','150s'),('Week one','Week 1'),('Week two','Week 2'),('Week three','Week 3'),('Week four','Week 4')])
KEY=('HARDER','FOOTBALL.','FIGHT','ME.','HUDDLE','5','400?','MINUTE.','TIMEOUTS.','TEAMMATES.','BLAME.','FAST.','PLAN.','WEEK','1,','2,','3,','4,','TRIAL.','SAVE','YES','NO?')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def g_hook(img,t):
    t1=S('HOOK',1); split(img,t,(20,70,30),(120,30,10)); dim(img,.25); d=ImageDraw.Draw(img)
    pe(img,'🏈',290,600,260,pop(t,.05),rot=10*math.sin(t*4)); pe(img,'🏃',790,600,260,pop(t,.3),flip=True)
    slam(img,'TRACK',W/2,900,180,t,.05,YL,12); slam(img,'> FOOTBALL',W/2,1080,150,t,.6,WH,12)
    if t>=t1: stamp(img,'FIGHT ME',1360,RD,t-t1,110); pe(img,'🥊',W/2+360,1360,140,pop(t,t1+.2))
def g_why(img,t):
    ts=[S('WHY',i) for i in range(6)]
    dim(img,1,(10,10,14)); d=ImageDraw.Draw(img)
    k=pop(t,ts[0]); card_box(d,290,560,440,520,k,col=(16,40,22),out=GN)
    if k>.6: pe(img,'🏈',290,430,120,1); txt(d,(290,560),'~5 s',AN(130),WH,sw=5); txt(d,(290,690),'THEN HUDDLE',AN(50),GN)
    if t>=ts[1]:
        k=pop(t,ts[1]); card_box(d,790,560,440,520,k,col=(50,16,10),out=OR)
        if k>.6: pe(img,'🏃',790,430,120,1); txt(d,(790,560),'400m',AN(120),WH,sw=5)
    if t>=ts[2]: txt(d,(790,690),'~1 MINUTE',AN(54),OR) 
    for i,(s,tt) in enumerate([('NO TIMEOUTS',ts[3]),('NO TEAMMATES',ts[4]),('NOBODY TO BLAME',ts[5])]):
        if t>=tt: pill(d,W/2,1000+i*130,s,AN(70),RD,WH,pop(t,tt))
def g_flip(img,t):
    t0,t1=S('FLIP',0),S('FLIP',1)
    put(img,clip('B',(t-t0)*30),sat=.6,bri=.45); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'BUT FOOTBALL',W/2,420,120,t,t0,WH,10); slam(img,'PLAYERS ARE FAST',W/2,560,110,t,t0+.4,YL,10)
    if t>=t1: stamp(img,'SWITCHING? HERE\'S YOUR PLAN',1300,(20,120,60),t-t1,70); pe(img,'📋',W/2,1050,180,pop(t,t1+.2))
def g_plan(img,t):
    ts=[S('PLAN',i) for i in range(4)]
    dim(img,1,(10,10,16)); rays(img,t,YL,a=16); d=ImageDraw.Draw(img)
    slam(img,'FOOTBALL TO TRACK',W/2,330,110,t,ts[0]-.3,YL,10); txt(d,(W/2,440),'4-WEEK PLAN · SCREENSHOT THIS',AN(50),WH,sw=3)
    L=[('WEEK 1','STARTS + ACCELS','🚀'),('WEEK 2','+ FLYING 30s','⚡'),('WEEK 3','+ 150s','🔥'),('WEEK 4','TIME TRIAL','⏱️')]
    for i,((w,s,e),tt) in enumerate(zip(L,ts)):
        k=pop(t,tt)
        if k<=0: continue
        y=620+i*190; d.rounded_rectangle((80,y-75,1000,y+75),34,fill=(18,18,26),outline=YL,width=5)
        txt(d,(140,y),w,AN(66),YL,anchor='lm',sw=3); txt(d,(410,y),s,AN(66),WH,anchor='lm',sw=3); pe(img,e,930,y,90,k)
def g_outro(img,t):
    t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    split(img,t,(20,70,30),(120,30,10)); dim(img,.2); d=ImageDraw.Draw(img)
    slam(img,'SAVE FOR OFF-SEASON',W/2,360,96,t,t0,YL,10,t1=t2); pe(img,'📌',W/2,520,130,pop(t,t0)) if t<t2 else None
    if t>=t2: slam(img,'TRACK HARDER?',W/2,360,130,t,t2,WH,12)
    if t>t3-.2:
        s=1+.06*math.sin(t*9); k=pop(t,t3-.2); card_box(d,290,820,440,440,k*s,col=(10,60,25),out=GN)
        if k>.6: pe(img,'✅',290,750,160,k); txt(d,(290,940),'YES',AN(120),GN)
        k2=pop(t,t3+.15); card_box(d,790,820,440,440,k2*s,col=(70,10,15),out=RD)
        if k2>.6: pe(img,'❌',790,750,160,k2); txt(d,(790,940),'NO',AN(120),RD)
        slam(img,'VS',W/2,820,110,t,t3+.1,WH,12); slam(img,'COMMENT',W/2,1170,110,t,t3+.4); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t3+.4))
G={'HOOK':g_hook,'WHY':g_why,'FLIP':g_flip,'PLAN':g_plan,'OUTRO':g_outro}
BIG=[.05,S('HOOK',1),S('WHY',1),S('WHY',5),S('FLIP',1),S('PLAN',0),S('OUTRO',3)]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
