# Debate Short 4: RELAY BATON BLAME - giver or receiver?
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([]); KEY=('2008','OLYMPICS','AMERICAN','DROPPED','BATON.','BATON?','SAME','FAULT','RECEIVER','GIVER','JOB.','HAND.','EARLY,','HAND','TRUTH.','INCOMING','CHARGE.','STICK,','STILL,','THIRTY','ZONE.','BLAME?','COMMENT')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def baton(d,cx,cy,ang,L=260,w=46,col=OR):
    c,s=math.cos(ang),math.sin(ang); pts=[(cx+dx*c-dy*s,cy+dx*s+dy*c) for dx,dy in [(-L/2,-w/2),(L/2,-w/2),(L/2,w/2),(-L/2,w/2)]]
    d.polygon(pts,fill=col,outline=WH,width=6)
def drop(d,t,t0,x=W/2,y0=560,y1=1250):  # falling + bouncing baton
    u=t-t0
    if u<0: baton(d,x,y0,0.2); return
    if u<0.55: y=y0+(y1-y0)*(u/0.55)**2; a=0.2+u*9
    else:
        v=u-0.55; b=abs(math.sin(v*9))*120*math.exp(-v*4); y=y1-b; a=0.2+0.55*9+v*3*math.exp(-v*2)
        a=a if v<1 else round(a/math.pi)*math.pi
    baton(d,x,y,a)
def team(img,d,t,t0,name,col,emo,y=330):
    k=pop(t,t0)
    if k<=0: return
    f=AN(84); pill(d,W/2-55,y,name,f,col,WH,k,pad=44)
    pe(img,emo,W/2-55+(d.textlength(name,font=f)/2+105)*k,y-6,105,k,rot=8*math.sin(t*6))
def g_hook(img,t):
    t1,t2=S('HOOK',1),S('HOOK',2)
    put(img,clip('B',t*30),z=1+0.04*t); grad(img,0.75,0.9); d=ImageDraw.Draw(img)
    if t<t1:
        slam(img,'2008 OLYMPICS',W/2,380,130,t,0.1,WH,12); pe(img,'🇺🇸',W/2,540,120,pop(t,0.5))
        drop(d,t,1.9,y0=760,y1=1280)
        if t>2.5: stamp(img,'DROPPED',1050,RD,t-2.5,120)
    elif t<t2:
        dim(img,0.4); d=ImageDraw.Draw(img); slam(img,'BOTH TEAMS',W/2,480,140,t,t1,WH,12)
        slam(img,'SAME NIGHT',W/2,660,150,t,t1+0.35,RD,12,stretch=True)
        baton(d,W/2-160,1150,0.4); baton(d,W/2+170,1190,-0.3); pe(img,'😱',W/2,950,170,pop(t,t1+0.5))
    else:
        dim(img,0.5); d=ImageDraw.Draw(img); slam(img,'WHOSE FAULT?',W/2,560,160,t,t2,YL,12)
        baton(d,W/2,1180,math.pi); pe(img,'🤔',W/2,880,200,pop(t,t2+0.25),rot=10*math.sin(t*5))
def g_giv(img,t):
    t0,t1,t2=[S('GIV',i) for i in range(3)]
    put(img,clip('A',(t-t0)*30),sat=0.5,bri=0.45); dim(img,0.15,(60,0,0)); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'BLAME THE GIVER',RD,'👉')
    if t0+0.5<t<t1: pe(img,'🏃',W/2,820,260,pop(t,t0+0.5),flip=True); baton(d,W/2+150,850,0.5,180,36)
    if t1<=t<t2: slam(img,'ONE JOB',W/2,760,200,t,t1,WH,12,stretch=True)
    if t>=t2:
        u=t-t2; slam(img,'PUT IT IN THE HAND',W/2,560,110,t,t2,YL)
        pe(img,'✋',760,950,240,pop(t,t2+0.1)); baton(d,250+400*eo(u/0.6),960,0.0,240,44)
        if u>0.6: pe(img,'✅',760,1200,120,pop(t,t2+0.6))
def g_rec(img,t):
    t0,t1=S('REC',0),S('REC',1)
    put(img,clip('C',(t-t0)*30),sat=0.5,bri=0.45); dim(img,0.15,(0,20,70)); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'BLAME THE RECEIVER',BL,'👉')
    if t0+0.5<t<t1: pe(img,'✋',W/2,820,240,pop(t,t0+0.5),rot=25*math.sin(t*14))
    if t>=t1:
        dim(img,0.25); d=ImageDraw.Draw(img)
        for i,(ti,emo,lab) in enumerate([(t1,'⏱️','LEFT TOO EARLY'),(t1+1.25,'👋','HAND ALL OVER')]):
            if t<ti: continue
            k=pop(t,ti); y=700+i*230; card_box(d,W/2,y,940,180,k,out=RD)
            if k>0.6: pe(img,emo,190,y,105,k,rot=(20*math.sin(t*16) if i else 0)); txt(d,(275,y),lab,AN(88),WH,anchor='lm'); txt(d,(940,y),'✗',RU(90),RD)
def g_truth(img,t):
    t0,t1,t2,t3=[S('TRUTH',i) for i in range(4)]
    put(img,clip('A',80+(t-t0)*20),sat=0.25,bri=0.4); dim(img,0.3); d=ImageDraw.Draw(img)
    slam(img,"HERE'S THE TRUTH",W/2,360,120,t,t0,YL,12)
    if t1<=t<t3:
        k=pop(t,t1); card_box(d,W/2,620,940,180,k,out=YL)
        if k>0.6: pe(img,'👑',190,620,105,k); txt(d,(275,600),'INCOMING RUNNER',AN(70),WH,anchor='lm'); txt(d,(275,668),'IS IN CHARGE',AN(54),YL,anchor='lm')
        if t>=t2: stamp(img,'"STICK!"',900,RD,t-t2,140); pe(img,'📣',220,1110,130,pop(t,t2+0.2))
    if t>=t3:
        u=t-t3; d.rounded_rectangle((80,760,1000,1060),30,fill=(30,30,40),outline=GR,width=5)
        zk=eo(u/0.6); d.rectangle((250,770,250+580*zk,1050),fill=(255,214,0,60) if False else (70,60,10))
        d.line([(250,770),(250,1050)],fill=YL,width=8); d.line([(250+580*zk,770),(250+580*zk,1050)],fill=YL,width=8)
        if u>0.5: txt(d,(540,820),'30 m ZONE',AN(76),YL)
        if u>0.9: pe(img,'✋',540,960,130,pop(t,t3+0.9)); txt(d,(540,1110),'HAND STILL',AN(70),WH)
        if u>1.6: pe(img,'🔒',720,950,90,pop(t,t3+1.6))
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    split(img,t,(120,10,20),(15,50,130)); put(img,clip('B',(t-t0)*30+40),sat=0.3,bri=0.55); dim(img,0.2); d=ImageDraw.Draw(img)
    slam(img,'WHO GETS BLAMED?',W/2,360,120,t,t0,WH,12)
    if t>t1:
        s=1+0.06*math.sin(t*9)
        k=pop(t,t1); card_box(d,290,820,460,440,k*s,col=(70,10,15),out=RD)
        if k>0.6: pe(img,'🏃',290,750,170,k,flip=True); txt(d,(290,940),'GIVER',AN(110),RD)
        k2=pop(t,t1+0.5); card_box(d,790,820,460,440,k2*s,col=(10,30,80),out=BL)
        if k2>0.6: pe(img,'✋',790,750,170,k2); txt(d,(790,940),'RECEIVER',AN(84),BL)
        slam(img,'VS',W/2,820,110,t,t1+0.3,WH,12)
    if t>t2: slam(img,'COMMENT',W/2,1170,110,t,t2); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t2))
G={'HOOK':g_hook,'GIV':g_giv,'REC':g_rec,'TRUTH':g_truth,'OUTRO':g_outro}
BIG=[0.1,2.45,S('HOOK',1)+0.35,S('HOOK',2),S('GIV',1),S('REC',1),S('REC',1)+1.25,S('TRUTH',2),S('TRUTH',3),S('OUTRO',1)+0.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
