# Short: EVERY TYPE OF SPRINTER AT A TRACK MEET (with a fix for each)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('Number one','#1'),('Number two','#2'),('Number three','#3'),('Number four','#4'),('number three','#3'),('forty minutes','40 minutes'),('fifty meters','50 meters')])
KEY=('#1','#2','#3','#4','STRETCHER.','FALSE','STARTER.','WIND','BLAMER.','EARLY','LEANER.','FIX','IT.','MOVING,','STILL,','SPLITS,','TALL,','LINE.','COMMENT','TAG','NUMBER.')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
T=[('T1','THE STRETCHER','🧘','40 MIN STRETCH, 1 RACE','WARM UP MOVING',(40,110,200)),
   ('T2','THE FALSE STARTER','🫨','ROCKS IN THE BLOCKS','GET STILL, THEN WAIT',RD),
   ('T3','THE WIND BLAMER','🌬️','"IT WAS THE WIND"','CHECK SPLITS, NOT WEATHER',(120,120,140)),
   ('T4','THE EARLY LEANER','🦒','LEANS FROM 50m OUT','RUN TALL, LEAN AT LINE',(150,60,200))]
def g_hook(img,t):
    t1=S('HOOK',1); put(img,clip('C',t*30),z=1+.04*t,sat=.6,bri=.45); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'EVERY TYPE',W/2,420,160,t,.05,YL,12); slam(img,'OF SPRINTER',W/2,580,120,t,.4,WH,10)
    for i,(_,_,e,_,_,_) in enumerate(T): pe(img,e,180+i*240,900,170,pop(t,.7+i*.15),rot=8*math.sin(t*5+i))
    if t>=t1: stamp(img,'WHICH ONE ARE YOU?',1250,(30,90,180),t-t1,84)
def slot(img,t,i):
    p,nm,e,lab,fix,col=T[i]; t0,t1,t2,t3,t4=[S(p,k) for k in range(5)]
    dim(img,1,tuple(c//6 for c in col)); rays(img,t,col,a=34); d=ImageDraw.Draw(img)
    slam(img,f'#{i+1}',150,330,200,t,t0,YL,12,rot=6)
    if t>=t1: slam(img,nm,W/2+60,470,96 if len(nm)<15 else 80,t,t1,WH,10)
    pe(img,e,W/2,800,330 if t<t3 else 240,pop(t,t1),rot=10*math.sin(t*(8 if i==1 else 3)))
    if t>=t2 and t<t3: pill(d,W/2,1120,lab,AN(64),(20,20,28),WH,pop(t,t2),outline=col)
    if t>=t3:
        stamp(img,'FIX IT',1060,(20,120,60),t-t3,90)
        if t>=t4: pill(d,W/2,1280,fix,AN(66),(14,40,22),GN,pop(t,t4),outline=GN); pe(img,'✅',W/2,1430,100,pop(t,t4+.2))
def g_outro(img,t):
    t0,t1=S('OUTRO',0),S('OUTRO',1); dim(img,1,(10,10,14)); rays(img,t,YL,a=20); d=ImageDraw.Draw(img)
    slam(img,'WHICH NUMBER?',W/2,350,130,t,t0,WH,12)
    for i,(_,nm,e,_,_,col) in enumerate(T):
        k=pop(t,t0+.1*i)
        if k>0: y=560+i*170; d.rounded_rectangle((110,y-70,970,y+70),34,fill=(20,20,28),outline=col,width=6); txt(d,(190,y),f'#{i+1}',AN(80),YL,sw=3); pe(img,e,320,y,100,k); txt(d,(400,y),nm,AN(60),WH,anchor='lm',sw=3)
    if t>=t1: slam(img,'TAG YOUR #3',W/2,1330,110,t,t1,YL,10); pe(img,'🌬️',W/2+330,1330,110,pop(t,t1+.3))
G={'HOOK':g_hook,'OUTRO':g_outro}
for i in range(4): G[T[i][0]]=(lambda ii:(lambda img,t:slot(img,t,ii)))(i)
BIG=[.05,S('HOOK',1)]+[S(T[i][0],0) for i in range(4)]+[S(T[i][0],3) for i in range(4)]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.5)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
