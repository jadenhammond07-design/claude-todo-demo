# Short: SPIKES CAN MAKE YOU SLOWER (4-step spike readiness test)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('thirty meters','30 meters'),('out of four','out of 4'),('Ten pogo','10 pogo'),('all four','all 4')])
KEY=('SLOWER.','SPIKES','FLATS','FIRST.','FORM.','TOES','HEELS','CALVES','SHINS','TEST.','ONE.','TWO.','THREE.','FOUR.','PASS','FAIL','SPIKE','SAVE','COMMENT','4.')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def row(img,d,y,n,s,k,ok=None):
    if k<=0: return
    d.rounded_rectangle((90,y-62,990,y+62),30,fill=(18,18,26),outline=YL,width=5)
    txt(d,(160,y),str(n),AN(80),YL,sw=3); txt(d,(230,y),s,AN(54),WH,anchor='lm',sw=3)
    if ok: pe(img,'✅',930,y,70,k)
def g_hook(img,t):
    t1,t2=S('HOOK',1),S('HOOK',2)
    put(img,clip('A',t*30),z=1+.05*t,sat=.6,bri=.5); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'HOT TAKE',W/2,380,120,t,.05,RD,10)
    if t>=t1: slam(img,'SPIKES CAN MAKE',W/2,600,110,t,t1,WH,10); slam(img,'YOU SLOWER',W/2,740,140,t,t1+.4,YL,12)
    if t>=t2: pe(img,'👟',W/2-150,1050,190,pop(t,t2)); txt(d,(W/2,1050),'>',AN(160),WH,sw=6) if t>t2+.3 else None; pe(img,'⚡',W/2+150,1050,170,pop(t,t2+.3)); stamp(img,'FLATS FIRST',1300,(20,120,60),t-t2-.5,90)
def g_why(img,t):
    t0,t1,t2,t3=[S('WHY',i) for i in range(4)]
    put(img,clip('C',(t-t0)*30),sat=.5,bri=.4); dim(img,.2); d=ImageDraw.Draw(img)
    slam(img,"SPIKES DON'T",W/2,380,120,t,t0,WH,10); slam(img,'FIX YOUR FORM',W/2,520,120,t,t0+.4,YL,10)
    if t1<=t<t2: pill(d,W/2,780,'ON YOUR TOES + GRIP',AN(64),(40,40,55),WH,pop(t,t1)); pe(img,'🦶',W/2,950,150,pop(t,t1+.3))
    if t>=t2: stamp(img,'HEEL STRIKER = NO SAVE',820,RD,t-t2,80)
    if t>=t3: pe(img,'🦵',W/2-120,1150,170,pop(t,t3)); pe(img,'🔥',W/2+120,1150,150,pop(t,t3+.2)); txt(d,(W/2,1330),'CALVES + SHINS PAY',AN(70),WH,sw=4)
def g_test(img,t):
    t0=S('TEST',0); ts=[S('TEST',i) for i in (1,3,5,7)]
    dim(img,1,(10,10,16)); rays(img,t,YL,a=18); d=ImageDraw.Draw(img)
    slam(img,'SPIKE TEST',W/2,360,140,t,t0,YL,12); txt(d,(W/2,480),'SCREENSHOT THIS',AN(50),WH,sw=3) if t>t0+.4 else None
    L=['30m IN FLATS, NO HEEL SLAP','CLEAN A-SKIPS','10 POGOS, HEELS UP','NO CALF PAIN NEXT DAY']
    for i,(s,tt) in enumerate(zip(L,ts)): row(img,d,640+i*170,i+1,s,pop(t,tt),ok=t>tt+.8)
def g_outro(img,t):
    t0,t1,t2,t3,t4=[S('OUTRO',i) for i in range(5)]
    split(img,t,(10,80,35),(120,10,20)); dim(img,.2); d=ImageDraw.Draw(img)
    if t>=t0: k=pop(t,t0); card_box(d,290,700,440,420,k,col=(10,60,25),out=GN)
    if t>=t0 and pop(t,t0)>.6: txt(d,(290,610),'4/4',AN(130),GN); pe(img,'⚡',290,760,120,1); txt(d,(290,860),'SPIKE UP',AN(60),WH)
    if t>=t2: k=pop(t,t2); card_box(d,790,700,440,420,k,col=(70,10,15),out=RD)
    if t>=t2 and pop(t,t2)>.6: txt(d,(790,610),'< 4',AN(130),RD); pe(img,'👟',790,760,120,1); txt(d,(790,860),'FLATS',AN(60),WH)
    if t>=t4: slam(img,'SAVE + COMMENT',W/2,1150,100,t,t4,YL,10); slam(img,'YOUR SCORE /4',W/2,1290,90,t,t4+.4,WH,9)
G={'HOOK':g_hook,'WHY':g_why,'TEST':g_test,'OUTRO':g_outro}
BIG=[.05,S('HOOK',1),S('WHY',2),S('TEST',0),S('OUTRO',0),S('OUTRO',4)]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
