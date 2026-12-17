# Short 4: free film review for the first 10 commenters. Look: camera viewfinder, black + red REC + orange.
import sys; sys.path.insert(0,'..')
from gx import *
BG0=(8,8,10); RD=(255,45,60); OR=(255,120,20); WH=(245,245,250); GR=(130,130,140); GN=(70,230,110); CARD=(24,24,30); YL=(255,214,0)
def make_bg():
    a=np.zeros((H,W,3),np.float32); a[...]=BG0; yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-540)/650)**2+((yy-900)/800)**2)); a+=g[...,None]*np.array([40,22,14])
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
    for (x,y,sx,sy) in [(60,260,1,1),(1020,260,-1,1),(60,1560,1,-1),(1020,1560,-1,-1)]:
        d.line([(x,y),(x+90*sx,y)],fill=(200,200,210),width=8); d.line([(x,y),(x,y+90*sy)],fill=(200,200,210),width=8)
    return im
BG=make_bg()
REPL=[('the word film','"FILM"'),('Comment film','Comment "FILM"'),('ten','10'),('P R','PR'),('two to three weeks','2-3 weeks'),('Ten spots','10 spots')]
CH=build_caps(REPL); KEY=('FREE','10','FILM','"FILM"','EVENT','PR','SUBSCRIBE','FIRST','FIX','2-3','WEEKS','SHOT','GONE','NOW','UGLY','SPOTS','CLIP','FORM')
TH=dict(acc=OR,cap=WH,dim=(4,4,6),capy=1700,capsw=8)
def cardfx(img,d,u,top,bot):
    k=eb(u/0.25) if u<0.8 else 1-eio((u-0.8)/0.2)
    d.rounded_rectangle((W/2-450*k,770,W/2+450*k,1150),40,fill=CARD,outline=RD,width=7)
    if k>0.7: txt(d,(W/2,860),top,RU(46),RD); txt(d,(W/2,1010),bot,AN(130 if len(bot)<12 else 104),WH,sw=4)
TH['cardfx']=cardfx
def rec(d,t):
    if int(t*2)%2==0: d.ellipse((780,300,816,336),fill=RD)
    d.text((830,318),'REC',font=AN(44),fill=WH,anchor='lm')
def bubble(d,img,cx,cy,s,k,col=WH,fs=64):
    if k<=0: return
    f=AN(fs); w=d.textlength(s,font=f)
    d.rounded_rectangle((cx-(w/2+50)*k,cy-f.size*0.9*k,cx+(w/2+50)*k,cy+f.size*0.9*k),40,fill=col); d.polygon([(cx-60*k,cy+55*k),(cx-20*k,cy+55*k),(cx-70*k,cy+100*k)],fill=col)
    if k>0.8: txt(d,(cx,cy),s,f,BG0)
def g_hook(img,t):
    d=ImageDraw.Draw(img); rec(d,t)
    d.rounded_rectangle((140,380,940,900),24,fill=(20,20,24),outline=(80,80,90),width=4)
    d.rectangle((140,820,940,900),fill=(170,50,35)); runner(d,260+((t*230)%560),780,1.5,t*10,WH)
    k=pop(t,S('HOOK',1)); txt(d,(W/2,1040),'FREE',AN(170*k),GN,sw=7,sf=BG0); txt(d,(W/2,1180),'FILM REVIEW',AN(110*k),WH,sw=6,sf=BG0)
    stamp(img,'ONLY 10 OF YOU',1380,(220,30,45),t-S('HOOK',2),110)
def g_who(img,t):
    d=ImageDraw.Draw(img); rec(d,t)
    for i,(e,lab) in enumerate([('🏃','SPRINTS'),('🚧','HURDLES'),('🦘','JUMPS'),('⏱️','DISTANCE')]):
        k=pop(t,S('WHO',i)); x=300+(i%2)*480; y=500+(i//2)*340
        if k>0: d.rounded_rectangle((x-200*k,y-140*k,x+200*k,y+140*k),36,fill=CARD,outline=OR,width=6); pe(img,e,x,y-30,150,k); txt(d,(x,y+95),lab,AN(58*k),WH)
    if t>S('WHO',4): pill(d,W/2,1220,'ANY EVENT · ANY LEVEL',AN(70),OR,BG0,pop(t,S('WHO',4)))
    if t>S('WHO',5): stamp(img,'EVEN UGLY FORM',1420,(120,40,200),t-S('WHO',5),100); pe(img,'😬',900,1300,120,pop(t,S('WHO',5)+0.3))
def g_how(img,t):
    d=ImageDraw.Draw(img); rec(d,t)
    steps=[(S('HOW',0),'1','💬','COMMENT "FILM"'),(S('HOW',2),'2','🔔','SUBSCRIBE'),(S('HOW',4),'3','📩','TOP 10 SEND CLIPS')]
    for i,(ti,n,e,lab) in enumerate(steps):
        k=pop(t,ti)
        if k<=0: continue
        y=490+i*280; x0=80-(1-k)*900; active=(i==2 or t<steps[i+1][0])
        d.rounded_rectangle((x0,y-115,x0+920,y+115),36,fill=CARD,outline=OR if active else (70,70,80),width=7 if active else 4)
        d.ellipse((x0+30,y-60,x0+150,y+60),fill=OR if active else GR); txt(d,(x0+90,y),n,AN(80),BG0)
        pe(img,e,x0+250,y,110,k); txt(d,(x0+330,y),lab,AN(64 if len(lab)<15 else 54),WH,anchor='lm')
    if S('HOW',1)<t<S('HOW',2): bubble(d,img,W/2,1360,'FILM · 100m · 11.4',pop(t,S('HOW',1)+0.6))
    if S('HOW',3)<t<S('HOW',4):
        k=pop(t,S('HOW',3)); s=1+0.05*math.sin(t*9); d.rounded_rectangle((W/2-260*k*s,1300,W/2+260*k*s,1430),65,fill=RD); txt(d,(W/2,1365),'SUBSCRIBE',AN(84*k),WH); pe(img,'👆',W/2+240,1450,110,k)
    if t>S('HOW',4)+0.8: pill(d,W/2,1370,'FIRST 10 COMMENTS',AN(70),GN,BG0,pop(t,S('HOW',4)+0.8))
def g_get(img,t):
    d=ImageDraw.Draw(img); rec(d,t); t0,t1=S('GET',0),S('GET',1)
    d.rounded_rectangle((140,380,940,900),24,fill=(20,20,24),outline=(80,80,90),width=4); d.rectangle((140,820,940,900),fill=(170,50,35))
    ph=t*10 if t<t0+1.0 else (t0+1.0)*10; runner(d,520,780,1.5,ph,WH)
    if t>t0+1.0:
        k=eo((t-t0-1.0)/0.4); cx,cy=560,700; r=110*k; d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=RD,width=10)
        pill(d,760,470,'THIS ONE THING',AN(54),RD,WH,pop(t,t0+1.3)); txt(d,(W/2,960),'⏸ PAUSED',RU(40),GR)
    if t>t1:
        k=pop(t,t1); pe(img,'⏳',300,1220,200,k); txt(d,(410,1170),'YOUR FIX',AN(90*k),GN,anchor='lm',sw=5,sf=BG0); txt(d,(410,1290),'2-3 WEEKS',AN(110*k),WH,anchor='lm',sw=5,sf=BG0)
def g_why(img,t):
    d=ImageDraw.Draw(img); rec(d,t); t0,t1=S('WHY',0),S('WHY',1)
    k=pop(t,t0); txt(d,(W/2,520),'MOST ATHLETES',AN(100*k),WH,sw=5,sf=BG0); txt(d,(W/2,660),'NEVER',AN(200*k),RD,sw=8,sf=BG0); txt(d,(W/2,820),'GET THEIR FORM CHECKED',AN(66*k),WH,sw=5,sf=BG0)
    if t>t0+0.5:
        for i in range(5): pe(img,'👀',200+i*170,1010+14*math.sin(t*6+i),100,pop(t,t0+0.5+i*0.1))
    if t>t1: stamp(img,'THIS IS YOUR SHOT',1260,(255,110,20),t-t1,110)
def g_outro(img,t):
    d=ImageDraw.Draw(img); rec(d,t); t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    k=pop(t,t0); txt(d,(W/2,560),'10',AN(380*k),OR,sw=10,sf=BG0); txt(d,(W/2,800),'SPOTS',AN(120*k),WH,sw=6,sf=BG0)
    if t>t1: txt(d,(W/2,960),"WHEN THEY'RE GONE, THEY'RE GONE",AN(58),RD,sw=4,sf=BG0)
    if t>t2:
        s=1+0.06*math.sin(t*9); bubble(d,img,W/2,1170,'FILM',pop(t,t2)*s,fs=150); pe(img,'👇',W/2,1400,150,pop(t,t2+0.2))
G={'HOOK':g_hook,'WHO':g_who,'HOW':g_how,'GET':g_get,'WHY':g_why,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WH,OR)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
