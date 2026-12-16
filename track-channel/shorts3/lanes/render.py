# Short: which lane is the best lane (look: blue track from above, big curve with 8 lanes)
import sys; sys.path.insert(0,'..')
from common import *
NAVY=(10,22,48); TRK=(36,92,170); TRK2=(28,74,140); WHT=(245,248,255); YEL=(255,214,60); RED=(255,72,72); GRN=(70,230,130); GRY=(140,150,170); GRASS=(26,70,46)
CX,CY,R0,LW=540,1240,180,44
def make_bg():
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    ro=R0+LW*8
    d.pieslice((CX-ro,CY-ro,CX+ro,CY+ro),180,360,fill=TRK)
    d.rectangle((CX-ro,CY,CX+ro,CY+60),fill=TRK)
    d.pieslice((CX-R0,CY-R0,CX+R0,CY+R0),180,360,fill=GRASS); d.rectangle((CX-R0,CY,CX+R0,CY+60),fill=GRASS)
    for i in range(9):
        r=R0+LW*i; d.arc((CX-r,CY-r,CX+r,CY+r),180,360,fill=WHT,width=3)
        for sx in (-1,1): d.line([(CX+sx*r,CY),(CX+sx*r,CY+60)],fill=WHT,width=3)
    d.rectangle((0,CY+60,W,CY+64),fill=WHT)
    for i in range(8):
        r=R0+LW*(i+0.5); d.text((CX-r,CY+34),str(i+1),font=AN(34),fill=WHT,anchor='mm')
    return im.convert('RGBA')
BG=make_bg()
def lane_arc(d,i,col,w=None,a0=180,a1=360):
    r=R0+LW*(i-0.5); d.arc((CX-r,CY-r,CX+r,CY+r),a0,a1,fill=col,width=w or LW-8)
def lpt(i,ang): r=R0+LW*(i-0.5); a=math.radians(ang); return (CX+r*math.cos(a),CY+r*math.sin(a))
REPL=[('Lane one','Lane 1'),('lane one','lane 1'),('lane eight','lane 8'),('Lane eight','Lane 8'),('lane five','lane 5'),('two hundred','200'),('four hundred','400'),
('two percent','2%'),('four, five and six','4, 5 and 6')]
CH=build_caps(REPL); KEY=('LANE','1','8','5','4,','6','CURVE','CHASE','ADRENALINE','SCIENCE','2%','200','400','SLOWER','WORST','BLIND','TIGHTEST')
def cardfx(img,d,u,top,bot):
    k=eb(u/0.3) if u<0.8 else 1-eio((u-0.8)/0.2)
    if k<=0.02: return
    w,h=860*k,360*k; cx,cy=540,860
    d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),40,fill=WHT); d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy-h/2+90*k),40,fill=YEL)
    txt(d,(cx,cy-h/2+46*k),top,AN(56*k),NAVY); txt(d,(cx,cy+50*k),bot,AN((140 if len(bot)<13 else 100)*k),TRK2)
TH=dict(acc=YEL,cap=WHT,capsf=(0,0,0),capsw=8,dim=(4,10,24),cardfx=cardfx,capy=1720)
def head(d,t):
    logo(d,60,120,WHT,YEL); d.text((1020,120),'LANE DEBATE',font=RU(30),fill=YEL,anchor='rm')
def runners(d,t,t0,hl1=True):
    u=max(0,t-t0)
    for i in range(1,9):
        stag=(i-1)*7.5; ang=180+min(180,stag+u*28)
        p=lpt(i,ang); c=YEL if (i==1 and hl1) else WHT
        d.ellipse((p[0]-17,p[1]-17,p[0]+17,p[1]+17),fill=c,outline=NAVY,width=3)
def big(d,y,s,size,col,sw=6): txt(d,(540,y),s,AN(size),col,sw=sw,sf=NAVY)
def g_hook(img,t):
    d=ImageDraw.Draw(img); pulse=0.6+0.4*math.sin(t*8)
    lane_arc(d,1,tuple(int(c*pulse+TRK[j]*(1-pulse)) for j,c in enumerate(YEL)))
    k=eb((t-0.1)/0.4); big(d,500,'LANE 1',220*k,YEL,8)
    if t>S('HOOK',1): kk=eb((t-S('HOOK',1))/0.3); big(d,700,'THE BEST LANE.',100*kk,WHT)
def g_mine(img,t):
    d=ImageDraw.Draw(img); lane_arc(d,1,YEL)
    runners(d,t,S('MINE',2))
    if t>S('MINE',2):
        k=eb((t-S('MINE',2))/0.3); big(d,470,'YOU GET TO CHASE',90*k,YEL)
    if t>S('MINE',3): k=eb((t-S('MINE',3))/0.3); big(d,590,'ADRENALINE',110*k,RED)
    if t>S('MINE',4):
        u=max(0,t-S('MINE',2)); p=lpt(1,180+min(180,u*28))
        L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.polygon([p,(80,700),(1000,700)],fill=YEL+(60,)); img.alpha_composite(L); d=ImageDraw.Draw(img)
        big(d,1420,'YOU SEE EVERYONE',90,WHT)
def g_sci(img,t):
    d=ImageDraw.Draw(img)
    if t>S('SCI',1):
        lane_arc(d,1,RED); lane_arc(d,8,GRN)
        k=eb((t-S('SCI',1))/0.3); big(d,470,'TIGHTEST CURVE',100*k,RED)
        p=lpt(1,270); txt(d,(p[0],p[1]+60),'LANE 1',AN(44),RED,sw=4,sf=NAVY)
        p=lpt(8,300); txt(d,(p[0]+20,p[1]-46),'LANE 8',AN(44),GRN,sw=4,sf=NAVY)
    if t>S('SCI',2):
        for i,s in enumerate(['TIGHTER CURVE','SHORTER STEPS','SLOWER']):
            ti=S('SCI',2)+i*0.55
            if t>ti: k=eb((t-ti)/0.3); txt(d,(540,1340+i*0),'',AN(10),WHT); txt(d,(540,[1330,1330,1330][i]) if False else (540,1330),'',AN(10),WHT)
        n=sum(1 for i in range(3) if t>S('SCI',2)+i*0.55)
        big(d,1360,' > '.join(['TIGHTER CURVE','SHORTER STEPS','SLOWER'][:n]),56,WHT,4)
    if t>S('SCI',3):
        k=eo((t-S('SCI',3))/1.0)
        for i,(lab,v,c) in enumerate([('LANE 8',1.0,GRN),('LANE 5',0.98,YEL),('INSIDE',0.965,RED)]):
            y=1480+i*70; x0=260; w=640*(0.75+(v-0.95)*5)*k
            d.text((x0-20,y),lab,font=AN(44),fill=c,anchor='rm'); d.rounded_rectangle((x0,y-24,x0+max(30,w),y+24),20,fill=c)
        if k>0.9: txt(d,(940,1550),'-2%',AN(70),YEL,sw=4,sf=NAVY)
def g_best(img,t):
    d=ImageDraw.Draw(img)
    for i in (4,5,6): lane_arc(d,i,GRN)
    k=eb((t-S('BEST',0))/0.3); big(d,470,'LANES 4 - 6',140*k,GRN)
    if t>S('BEST',1): kk=eb((t-S('BEST',1))/0.3); big(d,620,'EASIER CURVE + CHASE',70*kk,WHT)
    if t>S('BEST',2): kk=eb((t-S('BEST',2))/0.3); big(d,1400,'FASTEST QUALIFIERS GO HERE',64*kk,YEL)
    if t>S('BEST',3):
        lane_arc(d,8,GRY); p=lpt(8,320); kk=eb((t-S('BEST',3))/0.3)
        d.ellipse((p[0]-50,p[1]-30,p[0]+50,p[1]+30),outline=WHT,width=6); d.ellipse((p[0]-14,p[1]-14,p[0]+14,p[1]+14),fill=WHT); d.line([(p[0]-60,p[1]+40),(p[0]+60,p[1]-40)],fill=RED,width=10)
        big(d,1500,'LANE 8 = RUNNING BLIND',70*kk,GRY)
def g_outro(img,t):
    d=ImageDraw.Draw(img); lane_arc(d,1,YEL); lane_arc(d,8,RED)
    if t>S('OUTRO',1):
        k=eb((t-S('OUTRO',1))/0.3); big(d,400,'LANE 1',150*k,YEL); big(d,515,'VS',80*k,WHT); big(d,630,'LANE 8',150*k,RED)
    if t>S('OUTRO',2): k=eb((t-S('OUTRO',2))/0.3); big(d,1380,'WHICH IS THE WORST?',90*k,WHT)
    if t>S('OUTRO',4):
        k=max(0.2,eb((t-S('OUTRO',4))/0.35)); f=AN(74*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1530-52*k,W/2+tw/2+40,1530+52*k),52,fill=YEL); txt(d,(W/2,1532),'FOLLOW SLIDER ACADEMY',f,NAVY)
G={'HOOK':g_hook,'MINE':g_mine,'SCI':g_sci,'BEST':g_best,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); d=ImageDraw.Draw(img); head(d,t)
    G[part_at(t)](img,t); caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
