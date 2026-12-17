# Short 1: Harvard 2000 (Weyand) - fast runners hit the ground harder, not faster legs. Lab look: navy grid, cyan + lime.
import sys; sys.path.insert(0,'..')
from gx import *
BG0=(8,12,26); CY=(60,220,255); LM=(170,255,60); OR=(255,120,20); WH=(245,245,250); GR=(120,130,150); RD=(255,60,60); CARD=(18,26,48)
def make_bg():
    im=Image.new('RGBA',(W,H),BG0+(255,)); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(16,26,48),width=2)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(16,26,48),width=2)
    return im
BG=make_bg()
REPL=[('two thousand','2000'),('thirty three','33'),('a third of a second','1/3 of a second'),('four to five times','4-5x'),('hundred time','100m time')]
CH=build_caps(REPL); KEY=('BOLT','FASTER','SCIENTISTS','2000','33','DIFFERENT','LEGS','SAME','1/3','HARDER','FORCE','4-5X','WEIGHT','STRONG','SQUATS','BOUNDS','HOPS','ATTACK','FAST','BUSY','100M')
TH=dict(acc=LM,cap=WH,dim=(2,4,10),capy=1700,capsw=8)
def cardfx(img,d,u,top,bot):
    k=eb(u/0.25) if u<0.8 else 1-eio((u-0.8)/0.2)
    d.rounded_rectangle((W/2-440*k,760,W/2+440*k,1160),36,fill=CARD,outline=CY,width=6)
    if k>0.7: txt(d,(W/2,850),top,RU(44),CY); f=AN(120 if len(bot)<14 else 92); txt(d,(W/2,1010),bot,f,WH,sw=4)
TH['cardfx']=cardfx
def tread(d,cx,cy,t,lab,col,ph_rate=9):
    d.rounded_rectangle((cx-200,cy+150,cx+200,cy+190),20,fill=(40,46,70))
    for i in range(8):
        x=cx-200+((i*55-t*400)%400); d.line([(x,cy+155),(x,cy+185)],fill=(80,90,120),width=4)
    d.line([(cx+170,cy+150),(cx+200,cy-90)],fill=(80,90,120),width=10)
    runner(d,cx-20,cy+30,1.0,t*ph_rate,col)
    if lab: pill(d,cx,cy+250,lab,AN(52),col,BG0)
def g_hook(img,t):
    d=ImageDraw.Draw(img); ph=t*9
    for i,(cx,lab,col) in enumerate([(300,'BOLT',OR),(780,'YOU',GR)]):
        k=pop(t,0.1+i*0.25)
        if k>0: runner(d,cx,720,1.5*k,ph,col); pill(d,cx,960,lab,AN(64),col,BG0,k)
    t1=S('HOOK',0)+1.6
    if t>t1-0.6:
        k=pop(t,t1-0.6); txt(d,(W/2,1120),'SAME LEG SPEED?!',AN(110*k),LM,sw=6,sf=BG0)
    stamp(img,'SCIENCE PROVED IT',1330,(30,90,200),t-S('HOOK',1),92)
    pe(img,'🔬',W/2,380,150,pop(t,S('HOOK',1)))
def g_exp(img,t):
    d=ImageDraw.Draw(img); t0=S('EXP',0); k=pop(t,t0)
    pill(d,W/2,330,'HARVARD · 2000',AN(64),CY,BG0,k)
    n=int(33*cl((t-t0-0.8)/2.2))
    if t<S('EXP',1):
        tread(d,W/2,700,t,None,WH)
        if t>t0+0.6: txt(d,(W/2,1080),f'{n} RUNNERS',AN(120),LM,sw=5,sf=BG0)
        txt(d,(W/2,1230),'MEASURED EVERY STEP',RU(46*k),WH)
    else:
        tread(d,300,700,t,'FAST',OR,12); tread(d,780,700,t,'SLOW',GR,7)
        if t>S('EXP',2):
            kk=pop(t,S('EXP',2)); s=1+0.06*math.sin(t*9)
            txt(d,(W/2,1200),'?',AN(260*kk*s),LM,sw=8,sf=BG0); txt(d,(W/2,1400),'WHAT WAS DIFFERENT?',AN(80*kk),WH,sw=5,sf=BG0)
def clock(d,cx,cy,v,col,lab):
    r=150; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=CARD,outline=col,width=10)
    d.pieslice((cx-r+20,cy-r+20,cx+r-20,cy+r-20),-90,-90+360*v,fill=col)
    d.ellipse((cx-r+70,cy-r+70,cx+r-70,cy+r-70),fill=CARD); txt(d,(cx,cy+225),lab,AN(60),col)
def g_same(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('SAME',i) for i in range(4)]
    if t<t1:
        k=pop(t,t0); txt(d,(W/2,700),'NOT THE',AN(130*k),WH,sw=5,sf=BG0); txt(d,(W/2,880),'LEGS',AN(220*k),RD,sw=8,sf=BG0)
        if k>0.9: pe(img,'🦵',W/2,1180,220,pop(t,t0+0.3)); d.line([(W/2-150,1030),(W/2+150,1330)],fill=RD,width=22); d.line([(W/2+150,1030),(W/2-150,1330)],fill=RD,width=22)
        return
    txt(d,(W/2,340),'LEG SWING TIME',AN(80),CY)
    v=cl((t-t1-0.3)/1.4)/3
    clock(d,300,660,v,OR,'FAST'); clock(d,780,660,v,GR,'SLOW')
    if t>t2-0.2:
        k=pop(t,t2-0.2); txt(d,(W/2,1080),'≈ 1/3 SEC',RU(110*k),LM,sw=5,sf=BG0); pill(d,W/2,1220,'BOTH OF THEM',AN(60),LM,BG0,k)
    if t>t3: stamp(img,'SO HOW?!',1420,(200,40,40),t-t3,120)
def g_force(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('FORCE',i) for i in range(4)]
    if t<t2:
        k=pop(t,t0); txt(d,(W/2,600),'THEY HIT THE',AN(100*k),WH,sw=5,sf=BG0); txt(d,(W/2,760),'GROUND',AN(220*k),LM,sw=8,sf=BG0)
        if t>t1:
            kk=pop(t,t1); txt(d,(W/2,980),'HARDER',AN(200*kk),OR,sw=8,sf=BG0)
            for i in range(10):
                a=i*0.628+t; r=260+30*math.sin(t*20); d.line([(W/2+r*math.cos(a),1250+r*0.35*math.sin(a)),(W/2+(r+80)*math.cos(a),1250+(r+80)*0.35*math.sin(a))],fill=LM,width=8)
            pe(img,'💥',W/2,1250,240,kk)
        return
    x0,x1,y0=170,930,1080; d.line([(x0,y0),(x1,y0)],fill=WH,width=5); d.line([(x0,y0),(x0,420)],fill=WH,width=5)
    txt(d,(x0+20,390),'FORCE',RU(40),WH,anchor='lm'); txt(d,(x1,y0+40),'TIME',RU(40),WH,anchor='rm')
    p=cl((t-t2)/1.4)
    for amp,wid,col,lab in [(220,330,GR,'SLOW'),(560,200,OR,'FAST')]:
        pts=[]
        for i in range(int(60*p)+1):
            u=i/60; x=x0+40+wid*u; pts.append((x,y0-amp*math.sin(math.pi*u)**1.5))
        if len(pts)>1: d.line(pts,fill=col,width=12,joint='curve')
        if p>0.95: txt(d,(x0+40+wid/2,y0-amp-50),lab,AN(56),col)
    if p>0.95: pill(d,780,700,'MORE FORCE',AN(54),OR,BG0,pop(t,t2+1.4)); pill(d,780,800,'LESS TIME',AN(54),CY,BG0,pop(t,t2+1.8))
    if t>t3:
        k=pop(t,t3); txt(d,(W/2,1240),'4-5×',AN(200*k),LM,sw=8,sf=BG0); txt(d,(W/2,1420),'BODY WEIGHT · EVERY STEP',AN(64*k),WH,sw=5,sf=BG0)
def g_use(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('USE',i) for i in range(4)]
    if t<t1:
        k=pop(t,t0); txt(d,(W/2,560),'PITTER PATTER',AN(120*k),WH,sw=6,sf=BG0)
        for i in range(6):
            x=200+i*136; y=860-abs(math.sin(t*22+i))*60; pe(img,'👟',x,y,110,k)
        stamp(img,'STOP IT',1150,(200,40,40),t-t0-1.0,130)
        return
    k=pop(t,t1); txt(d,(W/2,420),'GET STRONG',AN(140*k),LM,sw=6,sf=BG0); pe(img,'💪',W/2,620,170,k)
    for i,(e,lab) in enumerate([('🏋️','SQUATS'),('🦘','BOUNDS'),('🐇','HOPS')]):
        ti=t2+i*0.45; kk=pop(t,ti)
        if kk>0:
            x=200+i*340; d.rounded_rectangle((x-150,820,x+150,1150),30,fill=CARD,outline=CY,width=5); pe(img,e,x,940,150,kk); txt(d,(x,1090),lab,AN(60),WH)
    if t>t3: stamp(img,'ATTACK THE GROUND',1360,(255,110,20),t-t3,100)
def g_outro(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('OUTRO',i) for i in range(4)]
    k=pop(t,t0); txt(d,(W/2,420),'BE HONEST...',AN(110*k),WH,sw=5,sf=BG0)
    if t>t1:
        for i,(e,lab,col) in enumerate([('⚡','FAST',LM),('🌀','JUST BUSY',RD)]):
            kk=pop(t,t1+i*0.5); x=290+i*500; s=1+0.05*math.sin(t*7+i*3)
            if kk>0: d.rounded_rectangle((x-210*kk*s,620,x+210*kk*s,1000),40,fill=CARD,outline=col,width=8); pe(img,e,x,760,150,kk); txt(d,(x,920),lab,AN(64*kk),col)
        txt(d,(W/2,810),'OR',AN(70),WH,sw=4,sf=BG0)
    if t>t2: k2=pop(t,t2); txt(d,(W/2,1120),'COMMENT YOUR 100m TIME',AN(76*k2),LM,sw=5,sf=BG0); pe(img,'👇',W/2,1240,110,k2)
    if t>t3:
        k3=pop(t,t3); s=1+0.04*math.sin(t*8); f=AN(72*k3*s); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1420-55*k3,W/2+tw/2+40,1420+55*k3),55,fill=(255,40,60)); txt(d,(W/2,1422),'FOLLOW SLIDER ACADEMY',f,WH)
G={'HOOK':g_hook,'EXP':g_exp,'SAME':g_same,'FORCE':g_force,'USE':g_use,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WH,CY)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
