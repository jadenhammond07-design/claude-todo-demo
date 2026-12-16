# Short 3: track deserves more love (look: dark social feed / phone screen, neon pink + cyan, likes and views)
import sys; sys.path.insert(0,'..')
from common import *
BG0=(10,8,20); PNK=(255,60,140); CYN=(60,230,255); WHT=(245,245,250); GRY=(120,118,140); CARD=(26,22,44); YEL=(255,214,0); GRN=(70,220,120)
def make_bg():
    a=np.zeros((H,W,3),np.float32); a[...]=BG0; yy,xx=np.mgrid[0:H,0:W]
    g1=np.exp(-(((xx-120)/520)**2+((yy-300)/520)**2)); g2=np.exp(-(((xx-980)/520)**2+((yy-1500)/560)**2))
    a+=g1[...,None]*np.array([90,20,60])+g2[...,None]*np.array([10,60,90])
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((150,250,930,1560),70,outline=(70,66,100),width=10,fill=(14,12,26))
    d.rounded_rectangle((440,272,640,300),14,fill=(40,38,60))
    return im
BG=make_bg()
REPL=[('four years','4 years'),('hundred meters','100 meters'),('ten flat','10 flat'),('two minute eight hundred','2-minute 800'),('one hundredth','0.01'),('Seven foot','7-foot')]
CH=build_caps(REPL); KEY=('TRACK','WATCH','4','100','KNOWLEDGE','TIMES','10','800','0.01','7-FOOT','EDITS','CLIPS','LOVE','BORING','MAP','EVERY','WEEK','HURTS','COMEBACKS','EXCITING')
TH=dict(acc=CYN,cap=WHT,dim=(4,2,10),capy=1700,capsw=7)
def cardfx(img,d,u,top,bot):
    y=-260+460*eo(u/0.3) if u<0.8 else 200-460*eio((u-0.8)/0.2)
    d.rounded_rectangle((90,y,990,y+230),40,fill=(34,30,56),outline=PNK,width=5)
    d.rounded_rectangle((130,y+40,250,y+160),28,fill=PNK); txt(d,(190,y+100),'SA',AN(64),WHT)
    d.text((290,y+62),'SLIDER ACADEMY · now',font=RU(30),fill=GRY,anchor='lm'); d.text((290,y+112),top,font=RU(36),fill=CYN,anchor='lm')
    f=AN(82 if len(bot)<16 else 64); d.text((290,y+178),bot,font=f,fill=WHT,anchor='lm')
TH['cardfx']=cardfx
def heart(d,x,y,s,c=PNK):
    d.ellipse((x-s,y-s*0.75,x,y+s*0.25),fill=c); d.ellipse((x,y-s*0.75,x+s,y+s*0.25),fill=c); d.polygon([(x-s*0.98,y-0.1*s),(x+s*0.98,y-0.1*s),(x,y+s*1.05)],fill=c)
def fmt(n): return f'{n/1e6:.1f}M' if n>=1e6 else f'{n/1e3:.0f}K' if n>=1e3 else str(int(n))
def post(d,x,y,w,h,title,col,likes,views=None):
    d.rounded_rectangle((x,y,x+w,y+h),28,fill=CARD); d.rounded_rectangle((x+20,y+20,x+w-20,y+h-90),20,fill=col)
    txt(d,(x+w/2,y+(h-70)/2),title,AN(min(90,w/len(title)*1.6)),WHT,sw=4,sf=(0,0,0))
    heart(d,x+55,y+h-48,22); d.text((x+95,y+h-48),fmt(likes),font=RU(34),fill=WHT,anchor='lm')
    if views is not None: d.text((x+w-30,y+h-48),fmt(views)+' views',font=RU(28),fill=GRY,anchor='rm')
def g_hook(img,t):
    d=ImageDraw.Draw(img); k=eb((t-0.1)/0.4)
    if k>0: post(d,200,360,680,560,'TRACK & FIELD',(150,40,40),12 if t<S('HOOK',1) else 12,40)
    t0=S('HOOK',0)+1.2
    if t>t0: kk=eb((t-t0)/0.3); d.rounded_rectangle((W/2-300*kk,980,W/2+300*kk,1070),20,fill=GRN); txt(d,(W/2,1025),'MOST EXCITING SPORT',AN(56*kk),BG0)
    t1=S('HOOK',1)
    if t>t1: kk=eb((t-t1)/0.3); txt(d,(W/2,1250),'SO WHY DOES',AN(80*kk),WHT); txt(d,(W/2,1380),'NOBODY WATCH?',AN(110*kk),PNK,sw=5,sf=BG0)
def g_once(img,t):
    d=ImageDraw.Draw(img); t0=S('ONCE',0)
    txt(d,(W/2,370),'ON TV  (4 YEARS)',RU(40),GRY)
    rows=[('FOOTBALL',(90,170,255)),('HOOPS',(255,140,60)),('TRACK',PNK)]
    t2=S('ONCE',2); n=48
    for r,(name,c) in enumerate(rows):
        y=520+r*260; d.text((200,y-70),name,font=AN(60),fill=c,anchor='lm')
        for i in range(n):
            col,row=i%24,i//24; x=210+col*27; yy=y+row*40
            if name=='TRACK': on=(i==47 and t>t0+0.6)
            else: on=t>t2+i*0.02
            d.rectangle((x,yy,x+20,yy+30),fill=c if on else (40,38,60))
        if name=='TRACK' and t>t0+0.6:
            kk=eb((t-t0-0.6)/0.3); d.text((620,y-70),'OLYMPICS ONLY',font=RU(34*kk),fill=YEL,anchor='lm')
    t1=S('ONCE',1)
    if t>t1: kk=eb((t-t1)/0.3); txt(d,(W/2,1360),'THEN... GONE',AN(90*kk),PNK,sw=4,sf=BG0)
    if t>t2+1.0: kk=eb((t-t2-1.0)/0.3); d.rounded_rectangle((W/2-300*kk,1430,W/2+300*kk,1510),20,fill=YEL); txt(d,(W/2,1470),'EVERY SINGLE WEEK',AN(54*kk),BG0)
def g_know(img,t):
    d=ImageDraw.Draw(img); t0=S('KNOW',0); k=eb((t-t0)/0.3)
    txt(d,(W/2,420),'THE REAL PROBLEM',RU(40*k),GRY); txt(d,(W/2,520),'KNOWLEDGE',AN(130*k),CYN,sw=4,sf=BG0)
    t2=S('KNOW',2)
    qs=[('100M IN 10.00 = ?','ELITE SPEED',t2+0.3),('800M IN 2:00 = ?','PURE PAIN',t2+2.2)]
    for i,(q,a,ti) in enumerate(qs):
        if t>ti:
            kk=eo((t-ti)/0.3); y=700+i*300; x=200-300*(1-kk)
            d.rounded_rectangle((x,y,x+680,y+240),28,fill=CARD,outline=(70,66,100),width=4)
            d.text((x+40,y+70),q,font=AN(70),fill=WHT,anchor='lm')
            if t>ti+1.0: kk2=eb((t-ti-1.0)/0.3); d.rounded_rectangle((x+40,y+130,x+640,y+205),16,fill=GRN); txt(d,(x+340,y+168),a,AN(48*kk2),BG0)
    t1=S('KNOW',1)
    if t>t1 and t<t2+0.3:
        for i in range(6): x=250+i*120; y=950+40*math.sin(t*4+i); txt(d,(x,y),'?',AN(120),PNK if i%2 else CYN)
def g_show(img,t):
    d=ImageDraw.Draw(img); t1,t2,t3=S('SHOW',1),S('SHOW',2),S('SHOW',3)
    k=eb((t-S('SHOW',0))/0.3); txt(d,(W/2,400),"IF YOU KNEW...",AN(80*k),WHT)
    if t>t1:  # photo finish
        y=480; d.rounded_rectangle((200,y,880,y+330),24,fill=CARD); fx=760; d.line([(fx,y+20),(fx,y+310)],fill=WHT,width=6)
        p=eo((t-t1)/1.2)
        for i,(c,off) in enumerate([(CYN,0),(PNK,4)]):
            x=240+(fx-240)*p-off*(p>0.98); d.rectangle((240,y+70+i*110,x,y+150+i*110),fill=c)
        if p>0.98: txt(d,(480,y+40),'WON BY 0.01 SEC',AN(52),YEL)
    if t>t2:  # high jump
        y=850; h=7*eo((t-t2)/0.8); d.rounded_rectangle((200,y,880,y+300),24,fill=CARD)
        for x in (300,620): d.line([(x,y+280),(x,y+40)],fill=GRY,width=8)
        by=y+280-h*32; d.line([(300,by),(620,by)],fill=YEL,width=10); txt(d,(760,y+150),f'{h:.1f} FT',AN(70),YEL)
    if t>t3:  # comeback
        y=1190; p=cl((t-t3)/1.6); d.rounded_rectangle((200,y,880,y+280),24,fill=CARD); txt(d,(540,y+40),'LAST STRAIGHT',RU(32),GRY)
        a=260+520*(0.3+0.65*p); b=260+520*(0.15+0.85*eio(p)); d.ellipse((a-22,y+110,a+22,y+154),fill=GRY); d.ellipse((b-22,y+190,b+22,y+234),fill=PNK)
        d.line([(800,y+80),(800,y+260)],fill=WHT,width=4)
        if p>0.9: txt(d,(540,y+240-110),'COMEBACK',AN(54),PNK)
def g_edits(img,t):
    d=ImageDraw.Draw(img); t0=S('EDITS',0)
    if t>t0: k=eb((t-t0)/0.3); post(d,200,360,680,420,'HOOPS EDIT',(200,100,30),2.4e6*k,9.1e6*k)
    t1=S('EDITS',1)
    if t>t1:
        boost=sum(1 for i in (2,3,4) if t>S('EDITS',i)); lk=[3e3,90e3,600e3,2.6e6][boost]
        k=eb((t-t1)/0.3); post(d,200,820,680,420,'TRACK EDIT',(150,40,40),lk*k,lk*3.4*k)
        for i in range(boost*4):
            ph=(t*1.3+i*0.37)%1; x=860-60*math.sin(i*2.1+t); y=1220-ph*500; heart(d,x,y,18+8*(i%3),PNK if i%2 else CYN)
    for i,s in enumerate(['MORE EDITS','MORE CLIPS','MORE LOVE']):
        ti=S('EDITS',2+i)
        if t>ti: kk=eb((t-ti)/0.25); x=[300,540,780][i]; d.rounded_rectangle((x-120*kk,1300,x+120*kk,1380),18,fill=[CYN,YEL,PNK][i]); txt(d,(x,1340),s,AN(40*kk),BG0)
def g_outro(img,t):
    d=ImageDraw.Draw(img); t0=S('OUTRO',0)-0.1
    if t>t0:
        k=eb((t-t0)/0.3); cx,cy=540,560; r=140*k; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=CYN)
        d.polygon([(cx-70*k,cy+10*k),(cx+70*k,cy-60*k),(cx+20*k,cy+70*k),(cx+5*k,cy+20*k)],fill=BG0)
        txt(d,(W/2,780),'SEND TO SOMEONE WHO',RU(42*k),WHT); txt(d,(W/2,860),'THINKS TRACK IS BORING',AN(70*k),PNK)
    t1=S('OUTRO',1)
    if t>t1: k=eb((t-t1)/0.3); txt(d,(W/2,1010),'SHOW THEM.',AN(120*k),WHT,sw=5,sf=BG0)
    t2=S('OUTRO',2)
    if t>t2:
        k=max(0.2,eb((t-t2)/0.35)); cx,cy=540,1200; d.ellipse((cx-40*k,cy-60*k,cx+40*k,cy+20*k),fill=PNK); d.polygon([(cx-36*k,cy-10*k),(cx+36*k,cy-10*k),(cx,cy+60*k)],fill=PNK); d.ellipse((cx-15*k,cy-35*k,cx+15*k,cy-5*k),fill=BG0)
        f=AN(72*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1380-55*k,W/2+tw/2+40,1380+55*k),55,fill=PNK); txt(d,(W/2,1382),'FOLLOW SLIDER ACADEMY',f,WHT)
G={'HOOK':g_hook,'ONCE':g_once,'KNOW':g_know,'SHOW':g_show,'EDITS':g_edits,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WHT,PNK)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
