# Short: THINGS TRACK ATHLETES SAY vs WHAT THEY MEAN (+ real race-day checklist)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('eight hours','8 hours'),('three hours','3 hours'),('thirty minutes','30 minutes')])
KEY=('SAY,','REALLY','MEAN.','TRANSLATION.','FUN.','PR','SLEEP.','WARM','SCARED.','DEAD.','FASTEST','TAPERED.','EXPECTATIONS.','CHECKLIST.','8','3','30','RUN.','COMMENT','SAVE')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
Q=[('S1',"I'M JUST RUNNING IT FOR FUN",'I WANT A PR SO BAD I CAN\'T SLEEP','😇','😤'),
   ('S2',"I DIDN'T EVEN WARM UP",'WARMED UP FOR AN HOUR. SCARED.','😎','😰'),
   ('S3','MY LEGS FEEL DEAD','ABOUT TO RUN A LIFETIME PR','😩','🚀'),
   ('S4',"I'M NOT EVEN TAPERED",'PLEASE LOWER YOUR EXPECTATIONS','🤷','🙏')]
def bubble(d,y,s,col,k,left=True):
    if k<=0: return
    sz=64
    while d.textlength(s,font=AN(sz))>720: sz-=2
    f=AN(sz); w=d.textlength(s,font=f)+80; x0=90 if left else W-90-w
    d.rounded_rectangle((x0,y-70,x0+w,y+70),40,fill=col); tx=(x0+40,y) ; txt(d,(x0+w/2,y),s,f,WH if col!=(235,235,240) else (20,20,25),sw=0)
    tip=[(x0+60,y+60),(x0+30,y+120),(x0+130,y+65)] if left else [(x0+w-60,y+60),(x0+w-30,y+120),(x0+w-130,y+65)]
    d.polygon(tip,fill=col)
def g_hook(img,t):
    put(img,clip('A',t*30),z=1+.04*t,sat=.5,bri=.4); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'WHAT TRACK',W/2,420,140,t,.05,WH,12); slam(img,'ATHLETES SAY',W/2,570,140,t,.35,WH,12)
    slam(img,'VS WHAT THEY MEAN',W/2,740,100,t,1.0,YL,10); pe(img,'🤥',W/2,1050,240,pop(t,1.2),rot=8*math.sin(t*5))
def slot(img,t,i):
    p,said,meant,e1,e2=Q[i]; t0,t1,t2=[S(p,k) for k in range(3)]
    dim(img,1,(12,12,18)); d=ImageDraw.Draw(img)
    txt(d,(W/2,300),f'{i+1}/4',AN(70),(150,150,160))
    if t>=t0: bubble(d,560,said,(235,235,240),pop(t,t0),left=True); pe(img,e1,W-130,420,130,pop(t,t0+.2))
    if t>=t1: slam(img,'TRANSLATION:',W/2,820,100,t,t1,YL,10)
    if t>=t2:
        bubble(d,1080,meant,(200,40,60),pop(t,t2),left=False); pe(img,e2,130,1220,130,pop(t,t2+.2),rot=8*math.sin(t*7))
def g_real(img,t):
    ts=[S('REAL',i) for i in range(5)]
    put(img,clip('B',(t-ts[0])*30),sat=.4,bri=.3); dim(img,.35); d=ImageDraw.Draw(img)
    slam(img,'THE REAL',W/2,330,110,t,ts[0],WH,10); slam(img,'RACE-DAY CHECKLIST',W/2,460,96,t,ts[0]+.3,YL,10)
    L=[('SLEEP 8 HOURS','😴'),('EAT 3 HOURS BEFORE','🍝'),('WARM UP 30 MIN','🔥'),('JUST RUN','🏃')]
    for i,((s,e),tt) in enumerate(zip(L,ts[1:])):
        k=pop(t,tt)
        if k<=0: continue
        y=640+i*170; d.rounded_rectangle((100,y-68,980,y+68),34,fill=(18,18,26),outline=GN,width=5)
        pe(img,'✅',175,y,80,k); txt(d,(250,y),s,AN(70),WH,anchor='lm',sw=3); pe(img,e,910,y,90,k)
def g_outro(img,t):
    t0,t1=S('OUTRO',0),S('OUTRO',1); dim(img,1,(10,10,14)); rays(img,t,YL,a=20); d=ImageDraw.Draw(img)
    slam(img,'WHICH ONE',W/2,340,130,t,t0,WH,12); slam(img,'DO YOU SAY?',W/2,480,130,t,t0+.3,YL,12)
    for i,(_,said,_,e1,_) in enumerate(Q):
        k=pop(t,t0+.4+.1*i)
        if k>0: y=680+i*150; d.rounded_rectangle((100,y-60,980,y+60),30,fill=(20,20,28),outline=WH,width=4); txt(d,(170,y),str(i+1),AN(70),YL,sw=3); txt(d,(230,y),said,AN(52),WH,anchor='lm',sw=2)
    if t>=t1: slam(img,'SAVE FOR MEET DAY',W/2,1350,100,t,t1,YL,10)
G={'HOOK':g_hook,'REAL':g_real,'OUTRO':g_outro}
for i in range(4): G[Q[i][0]]=(lambda ii:(lambda img,t:slot(img,t,ii)))(i)
BIG=[.05,1.0]+[S(Q[i][0],2) for i in range(4)]+[S('REAL',0)]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.5)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
