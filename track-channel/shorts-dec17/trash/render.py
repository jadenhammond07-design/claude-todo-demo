# Debate Short 3: TRASH TALK & CELEBRATIONS - disrespect or hype?
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([]); KEY=('BOLT','CELEBRATED','OLYMPICS','WORLD','RECORD','DISRESPECTFUL?','LEGENDARY?','DISRESPECT','HYPE','CAUGHT','LINE','FANS','VIEWS','ENERGY','QUIET','RULE','AFTER','NEVER','LOSE','COMMENT','TRASH')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def team(img,d,t,t0,name,col,emo,y=330):
    k=pop(t,t0)
    if k<=0: return
    f=AN(92); pill(d,W/2-60,y,'TEAM '+name,f,col,WH,k,pad=46)
    pe(img,emo,W/2-60+(d.textlength('TEAM '+name,font=f)/2+115)*k,y-8,115,k,rot=10*math.sin(t*6))
def tape(d,x,t):  # finish line post + tape
    d.rectangle((x-6,520,x+6,1300),fill=WH)
    for i in range(14): d.rectangle((x-6,520+i*56,x+6,548+i*56),fill=(20,20,20))
def g_hook(img,t):
    t1,t2,t3,t4=[S('HOOK',i) for i in range(1,5)]
    put(img,clip('B',t*30),z=1+0.04*t); grad(img,0.75,0.9); d=ImageDraw.Draw(img)
    if t<t2:
        slam(img,'SLOWED DOWN',W/2,400,150,t,0.1,WH,12); slam(img,'BEFORE THE LINE',W/2,560,105,t,0.7,YL)
        pe(img,'🙌',W/2,760,170,pop(t,1.2),rot=12*math.sin(t*8))
        if t>t1: pill(d,W/2,1000,'🏅 AT THE OLYMPICS'.replace('🏅 ',''),AN(80),(200,150,0),BG0,pop(t,t1)); pe(img,'🏅',W/2-330,1000,100,pop(t,t1+0.1))
    elif t<t3:
        dim(img,0.45); slam(img,'9.69',W/2,620,330,t,t2,YL,14); stamp(img,'WORLD RECORD',900,RD,t-t2-0.35,110)
        txt(d,(W/2,1080),'BEIJING 2008',AN(60),GR)
    else:
        dim(img,0.35)
        slam(img,'DISRESPECTFUL?',W/2,520,140,t,t3,RD,12); pe(img,'😤',W/2,720,160,pop(t,t3+0.2))
        if t>t4: slam(img,'OR LEGENDARY?',W/2,960,140,t,t4,YL,12,stretch=True); pe(img,'🐐',W/2,1160,170,pop(t,t4+0.15),rot=8*math.sin(t*9))
def g_dis(img,t):
    t0,t1,t2=[S('DIS',i) for i in range(3)]
    put(img,clip('A',(t-t0)*30),sat=0.5,bri=0.45); dim(img,0.15,(60,0,0)); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'DISRESPECT',RD,'😤')
    if t0+0.6<t<t1: slam(img,'"YOU ALREADY WON"',W/2,760,92,t,t0+0.6,WH)
    if t1<=t<t2: slam(img,'WHY RUB IT IN?',W/2,720,135,t,t1,RD,12,stretch=True); pe(img,'🙄',W/2,950,190,pop(t,t1+0.2))
    if t>=t2:
        u=t-t2; d.rounded_rectangle((60,560,1020,1240),36,fill=(16,16,22),outline=GR,width=5)
        for y in (785,1015): d.line([(80,y),(1000,y)],fill=(70,70,80),width=4)
        tape(d,900,t); txt(d,(900,505),'FINISH',AN(50),WH)
        lx=160+680*eo(u/1.3) if u<1.3 else 840+30*cl((u-1.3)/1.2)
        cx=120+810*cl(u/2.5)**0.9
        pe(img,'🏃',lx,670,140,1,flip=True); pe(img,'🏃',cx,900,140,1,flip=True)
        if u>1.2: pe(img,'🙌',lx,555,80,pop(t,t2+1.2))
        txt(d,(lx,1140),'YOU',AN(52),YL) if u<1.3 else None
        if u>2.3: stamp(img,'CAUGHT AT THE LINE',1380,RD,u-2.3,100)
def g_hype(img,t):
    t0,t1,t2=[S('HYPE',i) for i in range(3)]
    put(img,clip('C',(t-t0)*30),sat=0.8,bri=0.55); rays(img,t,(255,110,0),a=34); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'HYPE',OR,'🔥')
    if t0+0.6<t<t1: slam(img,'TRACK NEEDS THIS',W/2,760,120,t,t0+0.6,YL)
    if t1<=t<t2:
        dim(img,0.3); d=ImageDraw.Draw(img)
        for i,(lab,emo,col) in enumerate([('FANS','👀',YL),('VIEWS','📈',GN),('ENERGY','⚡',OR)]):
            ti=t1+[0.6,1.2,2.0][i]
            if t<ti: continue
            k=pop(t,ti); y=640+i*200; card_box(d,W/2,y,900,165,k,out=col)
            if k>0.6: pe(img,emo,210,y,95,k); txt(d,(290,y-30),lab,AN(66),WH,anchor='lm'); bar(d,290,930,y+42,eo((t-ti-0.2)/0.8),col,h=20)
    if t>=t2:
        dim(img,0.55); slam(img,'NOBODY REMEMBERS',W/2,620,120,t,t2,WH); slam(img,'A QUIET WINNER',W/2,800,140,t,t2+0.45,OR,12,stretch=True)
        pe(img,'🤫',W/2,1060,200,pop(t,t2+0.8))
def g_rule(img,t):
    t0,t1,t2,t3=[S('RULE',i) for i in range(4)]
    put(img,clip('A',60+(t-t0)*20),sat=0.25,bri=0.4); dim(img,0.25); d=ImageDraw.Draw(img)
    slam(img,"HERE'S THE RULE",W/2,360,120,t,t0,YL,12)
    for i,(ti,emo,lab,col) in enumerate([(t1,'✅','AFTER THE LINE',GN),(t2,'❌','BEFORE THE LINE',RD),(t3,'❌','TRASH TALK + LOSE',RD)]):
        if t<ti: continue
        k=pop(t,ti); y=640+i*210; card_box(d,W/2,y,920,170,k,out=col)
        if k>0.6: pe(img,emo,190,y,100,k); txt(d,(270,y),lab,AN(84),WH,anchor='lm')
    if t>t3+0.9: pe(img,'🤡',920,1060,130,pop(t,t3+0.9),rot=10*math.sin(t*7))
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    split(img,t,(120,10,20),(150,70,0)); put(img,clip('B',(t-t0)*30+40),sat=0.3,bri=0.55); dim(img,0.2); d=ImageDraw.Draw(img)
    slam(img,'WHICH ONE?',W/2,360,140,t,t0,WH,12)
    if t>t1:
        s=1+0.06*math.sin(t*9)
        k=pop(t,t1); card_box(d,290,820,460,440,k*s,col=(70,10,15),out=RD)
        if k>0.6: pe(img,'😤',290,750,170,k); txt(d,(290,940),'DISRESPECT',AN(76),RD)
        k2=pop(t,t1+0.5); card_box(d,790,820,460,440,k2*s,col=(80,40,0),out=OR)
        if k2>0.6: pe(img,'🔥',790,750,170,k2); txt(d,(790,940),'HYPE',AN(110),OR)
        slam(img,'VS',W/2,820,110,t,t1+0.3,WH,12)
    if t>t2: slam(img,'COMMENT',W/2,1170,110,t,t2); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t2))
G={'HOOK':g_hook,'DIS':g_dis,'HYPE':g_hype,'RULE':g_rule,'OUTRO':g_outro}
BIG=[0.1,S('HOOK',2),S('HOOK',3),S('HOOK',4),S('DIS',1),S('DIS',2)+2.3,S('HYPE',2)+0.45,S('RULE',1),S('RULE',2),S('OUTRO',1)+0.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
