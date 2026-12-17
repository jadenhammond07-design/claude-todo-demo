# Short 3: Usain Bolt vs 6 animals - game-show look: green field, scoreboard, race lanes
import sys; sys.path.insert(0,'..')
from gx import *
BG0=(10,30,22); GN=(70,230,110); YL=(255,214,0); WH=(245,245,250); RD=(255,60,60); CARD=(16,44,32); TR=(190,60,40)
def make_bg():
    a=np.zeros((H,W,3),np.float32); a[...]=BG0; yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-540)/650)**2+((yy-900)/800)**2)); a+=g[...,None]*np.array([20,60,30])
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=make_bg()
REPL=[('twenty seven point eight miles per hour','27.8 mph'),('nine miles per hour','9 mph'),('nineteen','19'),('twenty five','25'),('thirty miles per hour','30 mph'),('thirty five','35'),('sixty five','65'),('six animals','6 animals')]
CH=build_caps(REPL); KEY=('BOLT','6','ANIMALS','BEAT','GUESS','27.8','MPH','9','COOKS','19','WINS','25','TRUNK','30','LOSES','CAT','35','YOU','65','RACE','THREE','COMMENT')
TH=dict(acc=YL,cap=WH,dim=(2,8,4),capy=1700,capsw=8)
def cardfx(img,d,u,top,bot):
    k=eb(u/0.25) if u<0.8 else 1-eio((u-0.8)/0.2)
    d.rounded_rectangle((W/2-450*k,770,W/2+450*k,1150),40,fill=CARD,outline=YL,width=7)
    if k>0.7: txt(d,(W/2,860),top,RU(46),YL); txt(d,(W/2,1010),bot,AN(130 if len(bot)<12 else 100),WH,sw=4)
TH['cardfx']=cardfx
ROUNDS=[('CHICKEN','🐔',9,True,1),('HIPPO','🦛',19,True,2),('ELEPHANT','🐘',25,True,2),('CAT','🐈',30,False,2),('BEAR','🐻',35,False,1),('CHEETAH','🐆',65,False,1)]
BOLT=27.8
def score(t):
    b=a=0
    for nm,e,v,win,ri in ROUNDS:
        if nm in [x['part'] for x in sent] and t>S(nm,ri)+0.1:
            if win: b+=1
            else: a+=1
    return b,a
def board(d,t):
    b,a=score(t); d.rounded_rectangle((140,250,940,380),30,fill=(8,16,12),outline=YL,width=5)
    txt(d,(300,315),'BOLT',AN(64),YL); txt(d,(540,315),f'{b} - {a}',AN(90),WH); txt(d,(780,315),'ANIMALS',AN(56),GN)
def race(img,d,t,t0,e,v,lab):
    x0,x1=150,930; u=cl((t-t0)/2.2); top=max(v,BOLT)
    for i,(ch,sp,nm,fl) in enumerate([('🏃',BOLT,'BOLT',True),(e,v,lab,e not in ('🦛','🐻'))]):
        y=560+i*240; d.rounded_rectangle((x0-40,y-95,x1+60,y+95),24,fill=TR)
        for k in range(1,6): x=x0+(x1-x0)*k/6; d.line([(x,y-95),(x,y+95)],fill=(225,120,100),width=3)
        x=x0+(x1-x0)*eio(u)*sp/top; pe(img,ch,x,y-5,150,1,flip=fl)
        txt(d,(x0-10,y+70),f'{nm} · {sp:g} MPH',RU(34),WH,anchor='lm')
    d.line([(x1+20,460),(x1+20,860)],fill=WH,width=8)
def g_hook(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2=[S('HOOK',i) for i in range(3)]
    k=pop(t,0.05); txt(d,(W/2,330),'USAIN BOLT',AN(110*k),YL,sw=5,sf=BG0); txt(d,(W/2,440),'VS',AN(80*k),WH)
    for i,(nm,e,*_) in enumerate(ROUNDS):
        kk=pop(t,0.4+i*0.22); x=230+(i%3)*310; y=640+(i//3)*290
        if kk>0: d.rounded_rectangle((x-130,y-120,x+130,y+120),30,fill=CARD,outline=GN,width=5); pe(img,e,x,y,170,kk)
    if t>t1: kk=pop(t,t1); txt(d,(W/2,1270),'HOW MANY DOES',AN(80*kk),WH,sw=4,sf=BG0); txt(d,(W/2,1390),'HE BEAT?',AN(130*kk),YL,sw=6,sf=BG0)
    if t>t2: stamp(img,'GUESS NOW',1540,(200,40,40),t-t2,90)
def g_bolt(img,t):
    d=ImageDraw.Draw(img); t0=S('BOLT',0); cx,cy,R=W/2,900,330; k=eo((t-t0)/1.6)
    pe(img,'⚡',W/2,370,150,pop(t,t0)); d.arc((cx-R,cy-R,cx+R,cy+R),180,360,fill=(40,70,55),width=40)
    v=BOLT*k; d.arc((cx-R,cy-R,cx+R,cy+R),180,180+180*v/70,fill=YL,width=40)
    a=math.radians(180+180*v/70); d.line([(cx,cy),(cx+(R-60)*math.cos(a),cy+(R-60)*math.sin(a))],fill=WH,width=12)
    txt(d,(cx,cy-120),f'{v:.1f}',AN(170),WH,sw=6,sf=BG0); txt(d,(cx,cy+70),'MPH · TOP SPEED',RU(44),YL)
    pe(img,'🏃',cx,1250,220,pop(t,t0+0.4),flip=True)
def mk(nm,e,v,win,ri,extra=None):
    def g(img,t):
        d=ImageDraw.Draw(img); board(d,t); t0=S(nm,0)
        race(img,d,t,t0+0.3,e,v,nm if nm!='CAT' else 'HOUSE CAT')
        tr=S(nm,ri)
        if t>tr: stamp(img,'BOLT WINS' if win else 'BOLT LOSES',1100,(40,160,70) if win else (200,40,40),t-tr,120)
        if extra: extra(img,d,t)
    return g
def x_chicken(img,d,t):
    if t>S('CHICKEN',1)+0.4: pe(img,'🍗',W/2,1360,170,pop(t,S('CHICKEN',1)+0.4))
def x_hippo(img,d,t):
    if t>S('HIPPO',3): pill(d,W/2,1340,"DON'T TRY THIS",AN(64),RD,WH,pop(t,S('HIPPO',3)))
def x_ele(img,d,t):
    if t>S('ELEPHANT',1) and t<S('ELEPHANT',2): stamp(img,'CLOSE...',1100,(200,150,20),t-S('ELEPHANT',1),110)
def x_cat(img,d,t):
    if t>S('CAT',3): pe(img,'😹',W/2,1380,200,pop(t,S('CAT',3)))
def x_bear(img,d,t):
    if t>S('BEAR',2): pill(d,W/2,1340,'SO DO YOU',AN(70),RD,WH,pop(t,S('BEAR',2))); pe(img,'💀',W/2,1470,110,pop(t,S('BEAR',2)+0.2))
def x_chee(img,d,t):
    if t>S('CHEETAH',2): stamp(img,'NOT EVEN A RACE',1340,(120,40,200),t-S('CHEETAH',2),90)
EX={'CHICKEN':x_chicken,'HIPPO':x_hippo,'ELEPHANT':x_ele,'CAT':x_cat,'BEAR':x_bear,'CHEETAH':x_chee}
def g_outro(img,t):
    d=ImageDraw.Draw(img); board(d,t); t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    k=pop(t,t0); txt(d,(W/2,520),'3 WINS · 3 LOSSES',AN(100*k),WH,sw=5,sf=BG0)
    if t>t1:
        txt(d,(W/2,680),'WHICH ONE COULD',AN(80),WH,sw=4,sf=BG0); txt(d,(W/2,790),'YOU BEAT?',AN(130),YL,sw=6,sf=BG0)
        for i,(nm,e,*_) in enumerate(ROUNDS):
            kk=pop(t,t1+0.2+i*0.12); x=140+i*160; y=990+12*math.sin(t*6+i); pe(img,e,x,y,120,kk)
    if t>t2: k2=pop(t,t2); txt(d,(W/2,1170),'COMMENT IT',AN(90*k2),GN,sw=5,sf=BG0); pe(img,'👇',W/2,1280,100,k2)
    if t>t3:
        k3=pop(t,t3); s=1+0.04*math.sin(t*8); f=AN(72*k3*s); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1440-55*k3,W/2+tw/2+40,1440+55*k3),55,fill=(255,40,60)); txt(d,(W/2,1442),'FOLLOW SLIDER ACADEMY',f,WH)
G={'HOOK':g_hook,'BOLT':g_bolt,'OUTRO':g_outro}
for r in ROUNDS: G[r[0]]=mk(*r,extra=EX[r[0]])
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WH,YL)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
