# Short: YOUR BLOCKS ARE SET UP WRONG (3-step block setup)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('one and a half to two foot lengths','1.5 to 2 foot lengths'),('one more foot length','1 more foot length'),('ninety degrees','90°'),('one twenty','120°'),('half a foot','half a foot')])
KEY=('WRONG.','TALLER','STEP','ONE.','TWO.','THREE.','FEET.','1.5','2','FOOT','LENGTHS','90°.','120°.','HIPS','HIGHER','TEST','STUMBLE','POP','SAVE','COMMENT')
TH=dict(acc=OR,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def blocks(d,t,t1,t2,y=1080):
    # top-down track lane with start line and two blocks measured in feet
    d.rectangle((140,y-420,940,y+260),fill=(150,44,28)); d.line((140,y-380,940,y-380),fill=WH,width=10); txt(d,(540,y-430),'START LINE',AN(44),WH,sw=3)
    f=100
    if t>=t1:
        u=eo((t-t1)/1.2); n=1.75*u
        for i in range(int(n*2)): d.rounded_rectangle((470,y-380+i*f/2+6,610,y-380+(i+1)*f/2-6),20,outline=YL,width=4)
        fy=y-380+1.75*f
        if u>.95: d.rectangle((420,fy-24,660,fy+24),fill=OR); txt(d,(760,fy),'FRONT',AN(48),OR,anchor='lm',sw=3); txt(d,(300,y-380+.875*f),'1.5–2',AN(56),YL,sw=3)
    if t>=t2:
        u=eo((t-t2)/.8); by=y-380+1.75*f+f*u
        d.rectangle((420,by-24,660,by+24),fill=(255,200,60)); txt(d,(760,by),'BACK',AN(48),(255,200,60),anchor='lm',sw=3)
        if u>.95: txt(d,(300,by-50),'+1',AN(56),YL,sw=3)
def g_hook(img,t):
    t1=S('HOOK',1); put(img,clip('D',t*30,loop=False),z=1.1,sat=.6,bri=.5); grad(img,.6,.9); d=ImageDraw.Draw(img)
    slam(img,'YOUR BLOCKS',W/2,420,140,t,.05,WH,12); slam(img,'ARE WRONG',W/2,580,150,t,.6,RD,12)
    if t>=t1: pe(img,'🧍',W/2-160,1100,260,pop(t,t1)); pe(img,'🧍‍♂️',W/2+170,1060,360,pop(t,t1+.2)); stamp(img,'COPIED A TALLER GUY',1400,(40,40,55),t-t1-.4,76)
def g_s1(img,t):
    t0,t1,t2,t3=[S('STEP1',i) for i in range(4)]
    dim(img,1,(10,10,14)); d=ImageDraw.Draw(img)
    slam(img,'STEP 1',W/2,300,120,t,t0,OR,10); txt(d,(W/2,420),'MEASURE WITH YOUR FEET',AN(60),WH,sw=3) if t>t1 else None
    blocks(d,t,t2,t3,y=1100)
def g_s2(img,t):
    t0,t1,t2,t3,t4=[S('STEP2',i) for i in range(5)]
    put(img,clip('D',8),sat=.6,bri=.45); dim(img,.2); d=ImageDraw.Draw(img)
    slam(img,'STEP 2',W/2,300,120,t,t0,OR,10); txt(d,(W/2,420),'CHECK YOUR SET POSITION',AN(60),WH,sw=3) if t>t1 else None
    for i,(s,tt,col) in enumerate([('FRONT KNEE ~90°',t2,OR),('BACK KNEE ~120°',t3,YL),('HIPS > SHOULDERS',t4,GN)]):
        k=pop(t,tt)
        if k>0: pill(d,W/2,1150+i*140,s,AN(70),(14,14,20),col,k,outline=col)
def g_s3(img,t):
    t0,t1,t2=[S('STEP3',i) for i in range(3)]
    put(img,clip('D',(t-t0)*30,loop=False),sat=.6,bri=.45); dim(img,.25); d=ImageDraw.Draw(img)
    slam(img,'STEP 3',W/2,300,120,t,t0,OR,10); slam(img,'TEST IT',W/2,440,110,t,t1,WH,10)
    if t>=t2: pill(d,W/2,1100,'STUMBLE / POP UP?',AN(70),RD,WH,pop(t,t2)); pe(img,'↕️',W/2,1260,120,pop(t,t2+1.2)); stamp(img,'MOVE A BLOCK HALF A FOOT',1420,(20,120,60),t-t2-1.5,76)
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    dim(img,1,(10,10,14)); rays(img,t,OR,a=22); d=ImageDraw.Draw(img)
    slam(img,'SAVE FOR PRACTICE',W/2,380,100,t,t0,YL,10); pe(img,'📌',W/2,560,130,pop(t,t0+.3))
    if t>=t1:
        L=['FRONT: 1.5–2 FEET','BACK: +1 FOOT','KNEES 90° / 120°','HIPS UP']
        for i,s in enumerate(L):
            k=pop(t,t1+.12*i)
            if k>0: d.rounded_rectangle((150,760+i*130-50,930,760+i*130+50),26,fill=(20,20,28),outline=OR,width=5); txt(d,(W/2,760+i*130),s,AN(60),WH,sw=3)
    if t>=t2: slam(img,'COMMENT YOURS',W/2,1360,100,t,t2,OR,10)
G={'HOOK':g_hook,'STEP1':g_s1,'STEP2':g_s2,'STEP3':g_s3,'OUTRO':g_outro}
BIG=[.05,.6,S('HOOK',1),S('STEP1',0),S('STEP2',0),S('STEP3',0),S('OUTRO',0)]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
