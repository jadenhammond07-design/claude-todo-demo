# Debate Short 5: WIND-AIDED TIMES - should they count?
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('nine point six eight','9.68'),('plus four point one','+4.1'),('two meters per second','2.0 m/s'),('two tenths','0.2 s')])
KEY=('9.68','FASTER','WORLD','RECORD','COUNT.','COUNT,','COUNTS','WIND.','WIND','+4.1','2.0','M/S','TAILWIND','ASTERISK','0.2','SPEED.','WEATHER.','YES,','NO?','COMMENT','AIDED')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def streaks(img,t,a=110,n=26):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(n):
        y=420+(i*97)%1150; sp=900+(i*53)%600; x=((t*sp+i*331)%(W+500))-250; ln=120+(i*37)%160
        d.line([(x,y),(x+ln,y)],fill=(220,235,255,a),width=4+(i%3)*2)
    img.alpha_composite(L)
def team(img,d,t,t0,name,col,emo,y=330):
    k=pop(t,t0)
    if k<=0: return
    f=AN(88); pill(d,W/2-55,y,name,f,col,WH,k,pad=44)
    pe(img,emo,W/2-55+(d.textlength(name,font=f)/2+105)*k,y-6,105,k,rot=8*math.sin(t*6))
def gauge(img,d,t,t0,val=4.1):
    cx,cy,R=W/2,1080,330; k=eo((t-t0)/1.0)
    d.arc((cx-R,cy-R,cx+R,cy+R),180,360,fill=(60,60,70),width=46)
    lim=180+180*2.0/5; d.arc((cx-R,cy-R,cx+R,cy+R),180,lim,fill=GN,width=46); d.arc((cx-R,cy-R,cx+R,cy+R),lim,360,fill=RD,width=46)
    for v in range(6):
        a=math.radians(180+36*v); txt(d,(cx+(R+70)*math.cos(a),cy+(R+70)*math.sin(a)),str(v),AN(56),WH)
    a=math.radians(180+36*val*k+3*math.sin(t*30)*(k>0.95)); d.line([(cx,cy),(cx+(R-30)*math.cos(a),cy+(R-30)*math.sin(a))],fill=WH,width=16)
    d.ellipse((cx-30,cy-30,cx+30,cy+30),fill=WH)
    txt(d,(cx,cy+110),f'+{val*k:.1f} m/s',AN(110),RD if val*k>2 else GN,sw=6)
def g_hook(img,t):
    t1,t2=S('HOOK',1),S('HOOK',2)
    put(img,clip('B',t*30),z=1+0.04*t); grad(img,0.75,0.9); d=ImageDraw.Draw(img)
    slam(img,'9.68',W/2,520,340,t,0.1,YL,14)
    if t<t1: slam(img,'TYSON GAY · 2008',W/2,780,80,t,0.8,WH)
    elif t<t2:
        pill(d,W/2,800,'WORLD RECORD THEN: 9.72',AN(70),(40,40,50),WH,pop(t,t1)); pe(img,'😳',W/2,1000,150,pop(t,t1+0.4))
    else:
        dim(img,0.35); d=ImageDraw.Draw(img); slam(img,'9.68',W/2,520,340,t,0,(150,150,150),14)
        d.line([(230,560),(850,470)],fill=RD,width=26); stamp(img,"DIDN'T COUNT",860,RD,t-t2,120)
def g_why(img,t):
    t0,t1,t2=[S('WHY',i) for i in range(3)]
    put(img,clip('C',(t-t0)*30),sat=0.5,bri=0.45); streaks(img,t); d=ImageDraw.Draw(img)
    slam(img,'THE WIND',W/2,380,150,t,t0,WH,12); pe(img,'💨',W/2+300*math.sin(t*2),560,150,pop(t,t0+0.2))
    if t>=t1: gauge(img,d,t,t1)
    if t>=t2: stamp(img,'MAX ALLOWED: +2.0',1400,(20,140,60),t-t2,90)
def g_yes(img,t):
    t0,t1=S('YES',0),S('YES',1)
    put(img,clip('A',(t-t0)*30),sat=0.5,bri=0.45); dim(img,0.15,(0,50,20)); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'TEAM IT COUNTS',(20,150,70),'✅')
    if t0+0.6<t<t1: slam(img,'HE STILL RAN IT',W/2,760,120,t,t0+0.6,WH)
    if t>=t1:
        streaks(img,t,90,18); d=ImageDraw.Draw(img); u=t-t1
        for i in range(3):
            y=640+i*200; x=200+(560 if i==0 else 470-40*i)*eo(u/2.4)
            d.line([(90,y+70),(990,y+70)],fill=(90,90,100),width=4); pe(img,'🏃',x,y,140,1,flip=True); pe(img,'💨',x-130,y+10,90,1)
        if u>0.6: slam(img,'SAME WIND',W/2,1290,120,t,t1+0.6,YL)
        if u>2.0: pe(img,'🥇',760+200,560,100,pop(t,t1+2.0))
def g_no(img,t):
    t0,t1,t2=[S('NO',i) for i in range(3)]
    put(img,clip('C',60+(t-t0)*30),sat=0.4,bri=0.4); dim(img,0.15,(60,0,0)); d=ImageDraw.Draw(img)
    team(img,d,t,t0,'TEAM ASTERISK',RD,'*️⃣')
    if t0+0.9<t<t1:
        slam(img,'≈ 0.2 s'.replace('≈ ',''),W/2,780,260,t,t0+0.9,YL,14); txt(d,(W/2,960),'FREE TIME FROM THE WIND',AN(64),WH,sw=4); streaks(img,t,80,14)
    if t>=t1: slam(img,'NOT SPEED',W/2,700,170,t,t1,WH,12)
    if t>=t2: slam(img,'WEATHER',W/2,900,190,t,t2,RD,12,stretch=True); pe(img,'🌬️',W/2,1150,200,pop(t,t2+0.15),rot=10*math.sin(t*6))
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    split(img,t,(10,80,35),(120,10,20)); put(img,clip('B',(t-t0)*30+40),sat=0.3,bri=0.55); dim(img,0.2); streaks(img,t,70,12); d=ImageDraw.Draw(img)
    slam(img,'SHOULD THEY COUNT?',W/2,360,110,t,t0,WH,12)
    if t>t1:
        s=1+0.06*math.sin(t*9)
        k=pop(t,t1); card_box(d,290,820,440,440,k*s,col=(10,60,25),out=GN)
        if k>0.6: pe(img,'✅',290,750,160,k); txt(d,(290,940),'YES',AN(120),GN)
        k2=pop(t,t1+0.4); card_box(d,790,820,440,440,k2*s,col=(70,10,15),out=RD)
        if k2>0.6: pe(img,'❌',790,750,160,k2); txt(d,(790,940),'NO',AN(120),RD)
        slam(img,'VS',W/2,820,110,t,t1+0.3,WH,12)
    if t>t2: slam(img,'COMMENT',W/2,1170,110,t,t2); pe(img,'👇',W/2,1320+20*abs(math.sin(t*7)),150,pop(t,t2))
G={'HOOK':g_hook,'WHY':g_why,'YES':g_yes,'NO':g_no,'OUTRO':g_outro}
BIG=[0.1,S('HOOK',2),S('WHY',0),S('WHY',2),S('YES',1)+0.6,S('NO',0)+0.9,S('NO',2),S('OUTRO',1)+0.3]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
