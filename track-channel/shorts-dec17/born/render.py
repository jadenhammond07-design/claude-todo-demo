# Debate Short 2: BORN FAST or MADE FAST?
import sys; sys.path.insert(0,'..')
from kit import *
REPL=[]
CH=build_caps(REPL); KEY=('BORN','MADE','FAST','FAST?','GENES','GENES.','TWITCH','SPEED','GENE','EXCUSE','WORK','START','STRENGTH','FORM','TRUTH','CEILING','CLOSE','NEVER','TEAM','COMMENT')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def team(img,d,t,t0,name,col,emo,y=330):
    k=pop(t,t0)
    if k<=0: return
    pill(d,W/2,y,'TEAM '+name,AN(96),col,BG0 if col==YL else WH,k,pad=50)
    pe(img,emo,W/2+(d.textlength('TEAM '+name,font=AN(96))/2+120)*k,y-10,120,k,rot=10*math.sin(t*6))
def g_hook(img,t):
    t1=S('HOOK',1)
    put(img,clip('D',t*24,loop=False),sat=1.0); grad(img,0.7,0.9); d=ImageDraw.Draw(img)
    slam(img,'BORN',W/2,430,240,t,0.05,YL,12)
    if t>t1-0.2: slam(img,'OR',W/2,600,90,t,t1-0.2)
    slam(img,'MADE',W/2,770,240,t,t1+0.15,BL,12,stretch=True)
    if t>t1+0.5: slam(img,'FAST?',W/2,960,130,t,t1+0.5,WH)
def g_born(img,t):
    t0,t1,t2,t3=[S('BORN',i) for i in range(4)]
    put(img,clip('C',(t-t0)*30),sat=0.6,bri=0.4); rays(img,t,(200,150,0),a=30); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'BORN',YL,'🧬')
    if t<t1:
        slam(img,"IT'S IN",W/2,700,120,t,t0+0.5); slam(img,'YOUR GENES',W/2,860,150,t,t0+0.8,YL,stretch=True); return
    # muscle fiber bars
    k=pop(t,t1)
    for i,(lab,col,v) in enumerate([('FAST TWITCH ⚡'.replace(' ⚡',''),RD,0.72),('SLOW TWITCH',BL,0.28)]):
        y=620+i*190; card_box(d,W/2,y,920,160,k,out=col)
        if k>0.6:
            txt(d,(150,y-35),lab,AN(64),WH,anchor='lm'); bar(d,150,930,y+40,v*eo((t-t1-0.3-0.3*i)/0.9),col,h=22)
    pe(img,'⚡',880,585,90,pop(t,t1+0.4)); pe(img,'🐢',880,775,90,pop(t,t1+0.7))
    if t>t2:
        pe(img,'🔒',W/2,1060,170,pop(t,t2),rot=8*math.sin((t-t2)*20)*math.exp(-(t-t2)*3))
        if t<t3: stamp(img,"CAN'T FULLY CHANGE",1250,RD,t-t2-0.3,96)
    if t>t3:
        dim(img,0.55); d=ImageDraw.Draw(img); pe(img,'🧬',W/2,850,300,pop(t,t3,0.4),rot=15*math.sin(t*3))
        stamp(img,'THE SPEED GENE',1150,(200,140,0),t-t3-0.35,120)
        if t>t3+0.9: slam(img,'(ACTN3)',W/2,1340,70,t,t3+0.9,GR,6)
def g_made(img,t):
    t0,t1,t2=[S('MADE',i) for i in range(3)]
    put(img,clip('B',(t-t0)*30+30)); grad(img,0.75,0.9); d=ImageDraw.Draw(img); rec(d,t)
    team(img,d,t,t0,'MADE',BL,'💪',y=440)
    if t0+0.9<t<t1: stamp(img,'"THAT\'S AN EXCUSE"',700,(40,40,50),t-t0-0.9,90)
    if t1<=t<t2:
        slam(img,'NO WORK',W/2,640,150,t,t1,WH); slam(img,'NO SPEED',W/2,800,150,t,t1+0.4,RD,stretch=True)
    if t>=t2:
        dim(img,0.35); d=ImageDraw.Draw(img); u=t-t2
        for i,(lab,emo) in enumerate([('START','🚀'),('STRENGTH','🏋️'),('FORM','📐')]):
            ti=t2+[0,0.75,1.65][i]
            if t<ti: continue
            k=pop(t,ti); y=640+i*190; card_box(d,W/2,y,800,150,k,out=BL)
            if k>0.6: pe(img,emo,250,y,100,k); txt(d,(340,y),lab,AN(90),WH,anchor='lm'); txt(d,(840,y),'✓',RU(90),GN)
        if u>2.4: stamp(img,'TIME ⬇'.replace(' ⬇','')+' DROPS',1260,(30,120,220),u-2.4,120)
def g_truth(img,t):
    t0,t1,t2,t3=[S('TRUTH',i) for i in range(4)]; u=t-t0
    put(img,clip('A',100+u*12),z=1+0.03*u,sat=0.25,bri=0.45); dim(img,0.3); d=ImageDraw.Draw(img)
    slam(img,"HERE'S THE TRUTH",W/2,330,110,t,t0,YL)
    if t<t1: return
    x0,x1=380,700; yt,yb=560,1500
    ck=pop(t,t1)
    if ck>0:
        d.line([(160,yt),(160+(W-320)*ck,yt)],fill=YL,width=14)
        if ck>0.6: txt(d,(W/2,yt-55),'YOUR CEILING (GENES) 🧬'.replace(' 🧬',''),AN(64),YL)
        pe(img,'🧬',W-150,yt-55,80,ck)
    d.rounded_rectangle((x0,yt+20,x1,yb),40,fill=(30,30,40),outline=WH,width=5)
    if t>t2:
        v=0.62*eo((t-t2)/1.4) if t<t3 else 0.62; hh=(yb-yt-30)*v
        d.rounded_rectangle((x0+10,yb-10-hh,x1-10,yb-10),32,fill=BL); txt(d,((x0+x1)/2,yb-60),'TRAINING',AN(60),WH)
        if t>t3:
            ytop=yb-10-hh; k=pop(t,t3)
            d.line([(x1+20,ytop),(x1+90,ytop)],fill=WH,width=8); txt(d,(x1+100,ytop),'MOST',AN(56),WH,anchor='lm'); txt(d,(x1+100,ytop+55),'ATHLETES',AN(56),WH,anchor='lm')
            gy0,gy1=yt+30,ytop-10; a=int(120+80*math.sin(t*8))
            d.rectangle((x0+10,gy0,x1-10,gy1),fill=RD+(a,));
            if k>0.6: txt(d,((x0+x1)/2,(gy0+gy1)/2),'UNTAPPED',AN(70*k),WH,sw=4)
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    split(img,t,(120,90,0),(15,60,140)); put(img,clip('C',(t-t0)*30+40),sat=0.3,bri=0.6); dim(img,0.2); d=ImageDraw.Draw(img)
    slam(img,'WHICH TEAM?',W/2,360,140,t,t0,WH,12)
    if t>t1:
        s=1+0.06*math.sin(t*9)
        k=pop(t,t1); card_box(d,290,820,440,440,k*s,col=(60,45,0),out=YL)
        if k>0.6: pe(img,'🧬',290,760,170,k); txt(d,(290,940),'BORN',AN(110),YL)
        k2=pop(t,t1+0.55); card_box(d,790,820,440,440,k2*s,col=(10,35,80),out=BL)
        if k2>0.6: pe(img,'💪',790,760,170,k2); txt(d,(790,940),'MADE',AN(110),BL)
        slam(img,'VS',W/2,820,110,t,t1+0.3,WH,12)
    if t>t2:
        slam(img,'COMMENT',W/2,1170,110,t,t2); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t2))
G={'HOOK':g_hook,'BORN':g_born,'MADE':g_made,'TRUTH':g_truth,'OUTRO':g_outro}
BIG=[S('HOOK',1)+0.15,S('BORN',2),S('BORN',3)+0.35,S('MADE',0)+0.9,S('MADE',1)+0.4,S('MADE',2)+2.4,S('TRUTH',3),S('OUTRO',1)+0.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
