# Short 2: "Track has the worst drip in sports" - streetwear look: black, gold + purple, drip meters
import sys; sys.path.insert(0,'..')
from gx import *
BG0=(10,8,14); GD=(255,200,40); PU=(170,80,255); WH=(245,245,250); GR=(120,118,130); RD=(255,60,60); GN=(70,230,110); CARD=(26,22,34)
def make_bg():
    a=np.zeros((H,W,3),np.float32); a[...]=BG0; yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-540)/600)**2+((yy-800)/700)**2)); a+=g[...,None]*np.array([40,20,60])
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=make_bg()
REPL=[('Flo Jo','Flo-Jo'),('one legged','one-legged')]
CH=build_caps(REPL); KEY=('WORST','DRIP','PROVE','FOOTBALL','OUTFIT','BASKETBALL','SHOE','TRACK','SAFETY','PINS','PAPER','CRAZY','HOLD','FLO-JO','NAILS','GOLD','ORANGE','CLEANEST','FIRE','TRASH','COMMENT')
TH=dict(acc=GD,cap=WH,dim=(4,2,8),capy=1700,capsw=8)
def cardfx(img,d,u,top,bot):
    k=eb(u/0.25) if u<0.8 else 1-eio((u-0.8)/0.2)
    d.rounded_rectangle((W/2-450*k,770,W/2+450*k,1150),40,fill=CARD,outline=GD,width=7)
    if k>0.7: txt(d,(W/2,860),top,RU(46),GD); txt(d,(W/2,1010),bot,AN(130 if len(bot)<12 else 96),WH,sw=4)
TH['cardfx']=cardfx
def drops(img,t,x,y,n=4):
    for i in range(n):
        ph=(t*0.9+i/n)%1; pe(img,'💧',x+(i-n/2)*40,y+ph*160,46,1-ph)
def items(img,d,t,part,lst,y0=650):
    s=[e for e in sent if e['part']==part][0]; a,b=s['t0'],s['t1']
    for i,(e,lab) in enumerate(lst):
        ti=a+(b-a)*(i/len(lst))*0.95; k=pop(t,ti)
        if k<=0: continue
        col,row=i%2,i//2; x=290+col*500; y=y0+row*230
        d.rounded_rectangle((x-220*k,y-90*k,x+220*k,y+90*k),30,fill=CARD,outline=PU,width=5)
        pe(img,e,x-130,y,110,k)
        if k>0.8: txt(d,(x+50,y),lab,AN(52 if len(lab)<10 else 40),WH)
def sport(img,d,t,e,name,v,col):
    pe(img,e,250,400,190); txt(d,(420,400),name,AN(110),col,anchor='lm',sw=5,sf=BG0)
    meter(d,940,260,260,v,col); txt(d,(975,560),'DRIP',RU(30),WH)
DM={'FOOTBALL':(GD,'🏈'),'BASKETBALL':(RD,'🏀'),'TRACK':(PU,'🏃')}
def g_hook(img,t):
    d=ImageDraw.Draw(img)
    for i,(nm,(col,e)) in enumerate(DM.items()):
        k=pop(t,0.1+i*0.3); x=210+i*330
        if k<=0: continue
        pe(img,e,x,420,160,k); v=[0.9,0.95,0.9-0.82*cl((t-1.6)/1.2)][i]
        d.rounded_rectangle((x-35,560,x+35,1000),30,fill=(30,26,40),outline=(200,200,210),width=4); hh=420*v; d.rounded_rectangle((x-27,992-hh,x+27,992),24,fill=col)
        txt(d,(x,1060),nm,AN(52),col)
        if i==2 and t>1.6: drops(img,t,x,1000,3)
    if t>2.2: k=pop(t,2.2); txt(d,(W/2,1230),'WORST DRIP',AN(150*k),RD,sw=7,sf=BG0); txt(d,(W/2,1360),'IN SPORTS?',AN(90*k),WH,sw=5,sf=BG0)
    stamp(img,'I CAN PROVE IT',1490,(120,40,200),t-S('HOOK',1),90)
def g_foot(img,t):
    d=ImageDraw.Draw(img); v=0.2+0.7*cl((t-S('FOOT',0))/2.8); sport(img,d,t,'🏈','FOOTBALL',v,GD)
    items(img,d,t,'FOOT',[('🥽','VISOR'),('🧤','GLOVES'),('⚫','EYE BLACK'),('🧻','TOWEL'),('💪','ARM SLEEVES')])
    stamp(img,'WHOLE OUTFIT',1450,(200,150,20),t-S('FOOT',1),110)
def g_hoop(img,t):
    d=ImageDraw.Draw(img); v=0.2+0.8*cl((t-S('HOOP',0))/3.0); sport(img,d,t,'🏀','BASKETBALL',v,RD)
    items(img,d,t,'HOOP',[('🎀','HEADBAND'),('💪','SLEEVES'),('🦵','TIGHTS'),('👟','NEW SHOES')])
    if v>0.98: stamp(img,'MAX DRIP',1300,(200,40,40),t-S('HOOP',0)-3.0,120)
def g_track(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3,t4=[S('TRACK',i) for i in range(5)]
    v=0.5-0.42*cl((t-t0)/2.5); sport(img,d,t,'🏃','TRACK',v,PU); drops(img,t,975,520,3)
    if t>t1: k=pop(t,t1); pe(img,'🎽',290,700,170,k); txt(d,(290,830),'TANK TOP',AN(54*k),WH)
    if t>t2: k=pop(t,t2); pe(img,'🩳',790,700,170,k); txt(d,(790,830),'SHORTS',AN(54*k),WH)
    if t>t3:
        k=pop(t,t3,0.4); d.rounded_rectangle((W/2-260*k,930,W/2+260*k,1260),16,fill=(245,245,245));
        if k>0.8:
            txt(d,(W/2,1095),'1234',AN(170),(20,20,20))
            for x,y in [(W/2-220,970),(W/2+220,970),(W/2-220,1220),(W/2+220,1220)]: pe(img,'🧷',x,y,80)
    if t>t4: stamp(img,'ARM SLEEVE?? 🤯'.replace(' 🤯',''),1420,(120,40,200),t-t4,100); pe(img,'🤷',W/2,1560,1,0)
def g_twist(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3=[S('TWIST',i) for i in range(4)]
    if t<t1:
        k=pop(t,t0); g=int(18*math.sin(t*40))
        txt(d,(W/2+g,760),'HOLD ON',AN(200*k),RD,sw=8,sf=BG0); txt(d,(W/2-g,760),'HOLD ON',AN(200*k),WH,sw=0); pe(img,'✋',W/2,1050,240,k)
        return
    rows=[(t1,'💅','FLO-JO','ONE-LEGGED SUIT + NAILS',PU),(t2,'🥇','MICHAEL JOHNSON','GOLD SPIKES · 1996',GD),(t3,'🧡','SHA\'CARRI','ORANGE HAIR',(255,130,30))]
    for i,(ti,e,nm,sub,col) in enumerate(rows):
        k=pop(t,ti)
        if k<=0: continue
        y=420+i*300; x0=80+(1-k)*-900
        d.rounded_rectangle((x0,y-120,x0+920,y+120),36,fill=CARD,outline=col,width=6); pe(img,e,x0+130,y,150,k)
        txt(d,(x0+250,y-38),nm,AN(76),col,anchor='lm'); txt(d,(x0+250,y+50),sub,RU(38),WH,anchor='lm')
    if t>t3+1.2:
        k=pop(t,t3+1.2); stamp(img,'DRIP: OFF THE CHARTS?',1390,(120,40,200),t-t3-1.2,80)
def g_outro(img,t):
    d=ImageDraw.Draw(img); t0,t1,t2,t3,t4=[S('OUTRO',i) for i in range(5)]
    k=pop(t,t0); txt(d,(W/2,400),'SO WHICH IS IT?',AN(110*k),WH,sw=5,sf=BG0)
    if t>t1:
        kk=pop(t,t1); txt(d,(W/2,540),'WORST DRIP  vs  CLEANEST',AN(64*kk),GD,sw=4,sf=BG0)
    if t>t2:
        sp=0.5+0.12*math.sin(t*2.3)
        for i,(e,lab,col) in enumerate([('🔥','FIRE',(255,120,30)),('🗑️','TRASH',GR)]):
            kk=pop(t,t2+i*0.35); x=290+i*500; s=1+0.05*math.sin(t*8+i*3)
            if kk>0:
                d.rounded_rectangle((x-210*kk*s,650,x+210*kk*s,1050),40,fill=CARD,outline=col,width=8); pe(img,e,x,800,170,kk); txt(d,(x,970),lab,AN(70*kk),col)
        d.rounded_rectangle((120,1100,960,1150),25,fill=(40,36,50)); d.rounded_rectangle((120,1100,120+840*sp,1150),25,fill=(255,120,30))
        txt(d,(W/2,1125),f'{int(sp*100)}% FIRE',RU(34),WH)
    if t>t3: k2=pop(t,t3); txt(d,(W/2,1240),'COMMENT BELOW',AN(80*k2),GD,sw=5,sf=BG0); pe(img,'👇',W/2,1340,100,k2)
    if t>t4:
        k3=pop(t,t4); s=1+0.04*math.sin(t*8); f=AN(72*k3*s); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1470-55*k3,W/2+tw/2+40,1470+55*k3),55,fill=(255,40,60)); txt(d,(W/2,1472),'FOLLOW SLIDER ACADEMY',f,WH)
G={'HOOK':g_hook,'FOOT':g_foot,'HOOP':g_hoop,'TRACK':g_track,'TWIST':g_twist,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    G[p](img,t); logo(ImageDraw.Draw(img),60,150,WH,GD)
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
