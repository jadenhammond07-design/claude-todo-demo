# Short 2: how to prepare the day before a meet (look: notebook page, ink + highlighter checklist)
import sys; sys.path.insert(0,'..')
from common import *
PAP=(244,239,226); LINE=(170,196,228); INK=(28,40,92); RED=(214,48,48); HL=(255,232,60); GRN=(40,160,80); GRY=(150,150,160); WHT=(255,255,255)
MK=lambda s:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',max(1,int(s)))
def make_bg():
    im=Image.new('RGB',(W,H),PAP); d=ImageDraw.Draw(im)
    for y in range(160,H,64): d.line([(0,y),(W,y)],fill=LINE,width=3)
    d.line([(118,0),(118,H)],fill=(236,140,140),width=4)
    for y in range(240,H,380): d.ellipse((34,y-26,86,y+26),fill=(214,208,195))
    a=np.array(im).astype(np.float32); rng=np.random.default_rng(5); a+=rng.normal(0,4,(H,W,1)); return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=make_bg()
REPL=[('two or three','2 or 3'),('eight to nine','8 to 9'),('warm up','warm-up')]
CH=build_caps(REPL); KEY=('PRACTICE','LIGHT','STRETCH','EAT','SLEEP','CARBS','WATER','8','9','HOURS','TIRED','LOOSE','SORE','PROTEIN','READY','SAVE','NEW','GREASY','TANK','LEGS')
def cardfx(img,d,u,top,bot):
    k=eb(u/0.3) if u<0.8 else 1-eio((u-0.8)/0.2)
    L=Image.new('RGBA',(800,520),(0,0,0,0)); dl=ImageDraw.Draw(L)
    dl.rectangle((20,30,780,500),fill=(0,0,0,60)); dl.rectangle((0,0,760,470),fill=HL+(255,))
    dl.rectangle((300,-10,460,40),fill=(255,255,255,150))
    txt(dl,(380,120),top,RU(60),INK); txt(dl,(380,290),bot,MK(220),INK)
    L=L.rotate(-4+4*k,expand=True,resample=Image.BICUBIC); s=max(0.05,k*1.0)
    L=L.resize((int(L.width*s),int(L.height*s))); img.alpha_composite(L,(int(W/2-L.width/2),int(900-L.height/2)))
TH=dict(acc=RED,cap=INK,capsf=WHT,capsw=8,dim=(40,36,30),cardfx=cardfx,capy=1700)
def check(d,x,y,s,c=GRN,w=10): d.line([(x-s*0.5,y),(x-s*0.15,y+s*0.38),(x+s*0.6,y-s*0.5)],fill=c,width=w,joint='curve')
def cross(d,x,y,s,c=RED,w=12): d.line([(x-s/2,y-s/2),(x+s/2,y+s/2)],fill=c,width=w); d.line([(x-s/2,y+s/2),(x+s/2,y-s/2)],fill=c,width=w)
def hl(d,x0,y,x1,k,c=HL): d.rectangle((x0,y-32,x0+(x1-x0)*eo(k),y+32),fill=c)
STEPS=[('PRACTICE','PRACTICE LIGHT'),('STRETCH','STRETCH'),('EAT','EAT RIGHT'),('SLEEP','SLEEP 8-9 HRS')]
def checklist(img,t):
    d=ImageDraw.Draw(img); a=eo((t-S('HOOK',1))/0.4)
    if a<=0: return
    txt(d,(160,250),'NIGHT BEFORE THE MEET',MK(78*1),INK,anchor='lm')
    d.line([(160,292),(160+560*a,292)],fill=RED,width=6)
    for i,(p,lab) in enumerate(STEPS):
        y=370+i*76; x=170
        d.rectangle((x,y-26,x+52,y+26),outline=INK,width=5)
        cur=part_at(t)==p; done=t>S(p,0)+1.0
        if cur: hl(d,x+76,y,x+76+d.textlength(lab,font=MK(64)),(t-S(p,0)+0.8)/0.5)
        d.text((x+76,y),lab,font=MK(64),fill=INK if (cur or done) else GRY,anchor='lm')
        if done: check(d,x+26,y-4,60,GRN,9)
def g_hook(img,t):
    d=ImageDraw.Draw(img); k=eb((t-0.1)/0.4)
    if t<S('HOOK',1)+0.3:
        cx,cy=540,640; w,h=440*k,420*k
        d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),fill=WHT,outline=INK,width=6); d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy-h/2+90*k),fill=RED)
        txt(d,(cx,cy-h/2+45*k),'MEET DAY',MK(70*k),WHT); txt(d,(cx,cy+40*k),'SAT',MK(170*k),INK)
    t1=S('HOOK',0)+0.6
    if t>t1:
        kk=eb((t-t1)/0.3); y=1120; txt(d,(540,y),'YOUR RACE STARTS',MK(110*kk),INK); txt(d,(540,y+120),'THE DAY BEFORE',MK(140*kk),RED)
        if t>t1+0.6: kk2=eo((t-t1-0.6)/0.4); d.line([(260,y+200),(260+560*kk2,y+190)],fill=RED,width=10)
def g_practice(img,t):
    d=ImageDraw.Draw(img); t0=S('PRACTICE',1)
    if t>t0:
        k=eo((t-t0)/0.6); cx,cy,r=300,900,150
        d.arc((cx-r,cy-r,cx+r,cy+r),180,360,fill=GRY,width=30); d.arc((cx-r,cy-r,cx+r,cy+r),180,180+60*k,fill=GRN,width=30)
        a=math.pi+math.pi*(60*k)/180; d.line([(cx,cy),(cx+(r-20)*math.cos(a),cy+(r-20)*math.sin(a))],fill=INK,width=10)
        txt(d,(cx,cy+50),'EFFORT: LIGHT',MK(52),INK)
    t2=S('PRACTICE',2); its=['WARM-UP','DRILLS','STRIDES','2-3 STARTS']
    for i,s in enumerate(its):
        ti=t2+i*0.85
        if t>ti:
            y=790+i*80; d.text((560,y),s,font=MK(66),fill=INK,anchor='lm'); check(d,940,y-6,56,GRN,9)
    t3=S('PRACTICE',3)
    if t>t3:
        k=eb((t-t3)/0.3); y=1180; txt(d,(540,y),'HARD WORKOUT',MK(110*k),INK);
        if t>t3+0.3: d.line([(220,y+6),(860,y-6)],fill=RED,width=16)
    t4=S('PRACTICE',4)
    if t>t4:
        k=eb((t-t4)/0.3); d.text((200,1330),'FASTER?',font=MK(90*k),fill=INK,anchor='lm'); cross(d,560,1322,60)
    t5=S('PRACTICE',5)
    if t>t5:
        k=eb((t-t5)/0.3); d.text((200,1440),'TIRED?',font=MK(90*k),fill=INK,anchor='lm'); check(d,560,1432,70,RED,12)
def g_stretch(img,t):
    d=ImageDraw.Draw(img); t1=S('STRETCH',1)
    for i,s in enumerate(['CALVES','HAMSTRINGS','HIPS']):
        ti=t1+1.6+i*0.55
        if t>ti:
            k=eo((t-ti)/0.4); y=820+i*170; x0=200
            d.rounded_rectangle((x0,y-50,x0+680*k,y+50),50,fill=(70,110,200));
            for j in range(int(8*k)): d.line([(x0+60+j*80,y-50),(x0+60+j*80,y+50)],fill=(50,85,170),width=6)
            rx=x0+680*k*(0.5+0.5*math.sin(t*3+i)); d.ellipse((rx-12,y-12,rx+12,y+12),fill=WHT)
            txt(d,(540,y),s,MK(80),WHT,sw=4,sf=INK)
    t2=S('STRETCH',2)
    if t>t2:
        k=eb((t-t2)/0.3); d.text((230,1400),'LOOSE',font=MK(110*k),fill=INK,anchor='lm'); check(d,520,1390,70,GRN,12)
        d.text((620,1400),'SORE',font=MK(110*k),fill=GRY,anchor='lm'); cross(d,890,1395,70)
def g_eat(img,t):
    d=ImageDraw.Draw(img); t1=S('EAT',1)
    if t>t1:
        k=eo((t-t1)/0.6); cx,cy,r=380,960,210*k
        d.ellipse((cx-r-20,cy-r-20,cx+r+20,cy+r+20),fill=WHT,outline=INK,width=5)
        d.pieslice((cx-r,cy-r,cx+r,cy+r),-90,90,fill=(245,200,90)); d.pieslice((cx-r,cy-r,cx+r,cy+r),90,180,fill=(205,80,70)); d.pieslice((cx-r,cy-r,cx+r,cy+r),180,270,fill=(90,170,90))
        if k>0.9:
            txt(d,(cx+r*0.45,cy),'CARBS',MK(56),INK); txt(d,(cx-r*0.45,cy+r*0.4),'PROTEIN',MK(40),WHT); txt(d,(cx-r*0.45,cy-r*0.4),'VEG',MK(48),WHT)
            d.text((640,880),'PASTA',font=MK(70),fill=INK,anchor='lm'); d.text((640,960),'RICE',font=MK(70),fill=INK,anchor='lm'); d.text((640,1040),'+ PROTEIN',font=MK(70),fill=RED,anchor='lm')
    for i,(s,ti) in enumerate([('NEW FOOD',S('EAT',2)),('GREASY',S('EAT',3))]):
        if t>ti:
            k=eb((t-ti)/0.3); y=1270+i*100; d.text((200,y),s,font=MK(90*k),fill=INK,anchor='lm'); cross(d,560,y-4,60)
    t4=S('EAT',4)
    if t>t4:
        f=eo((t-t4)/1.4); x0,y0,w,h=760,1220,150,280
        d.rounded_rectangle((x0,y0,x0+w,y0+h),26,outline=INK,width=6); d.rectangle((x0+45,y0-40,x0+105,y0),fill=INK)
        d.rounded_rectangle((x0+8,y0+h-8-(h-16)*f,x0+w-8,y0+h-8),20,fill=(80,170,240)); txt(d,(x0+w/2,y0+h+40),'WATER',MK(56),INK)
def g_sleep(img,t):
    d=ImageDraw.Draw(img); t0=S('SLEEP',0)
    k=eb((t-t0)/0.4); cx,cy=860,840; r=90*k
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(250,210,90)); d.ellipse((cx-r+50*k,cy-r-20*k,cx+r+50*k,cy+r-20*k),fill=PAP)
    t1=S('SLEEP',1)
    if t>t1:
        h=9*eo((t-t1)/1.6)
        for i in range(9):
            x=170+i*70; on=i<h; c=(70,110,200) if i<8 else (120,90,200)
            d.rectangle((x,1000-30-i*14,x+54,1000),fill=c if on else (225,222,214))
        txt(d,(470,1060),f'{h:3.1f} HOURS',MK(84),INK); d.text((200,840),'Z Z Z',font=MK(90),fill=INK,anchor='lm')
    t2=S('SLEEP',2)
    for i,s in enumerate(['BAG','SPIKES','UNIFORM']):
        ti=t2+0.3+i*0.55
        if t>ti:
            y=1190+i*95; d.rectangle((200,y-30,256,y+30),outline=INK,width=5); check(d,228,y-4,54,GRN,9); d.text((290,y),s,font=MK(80),fill=INK,anchor='lm')
    if t>t2+2.2:
        k=eb((t-t2-2.2)/0.3); d.rounded_rectangle((600,1240,960,1400),20,fill=HL); txt(d,(780,1290),'PACKED',MK(70*k),INK); txt(d,(780,1360),'TONIGHT',MK(70*k),RED)
def g_outro(img,t):
    d=ImageDraw.Draw(img)
    for i,s in enumerate(['LIGHT LEGS','FULL TANK','GOOD SLEEP']):
        ti=S('OUTRO',i)-0.1
        if t>ti:
            k=eb((t-ti)/0.3); y=420+i*150; hl(d,200,y,860,(t-ti)/0.4); txt(d,(530,y),s,MK(130*k),INK); check(d,160,y-6,70,GRN,12)
    t3=S('OUTRO',3)
    if t>t3: k=eb((t-t3)/0.3); txt(d,(540,900),'= READY',MK(160*k),RED)
    t4=S('OUTRO',4)
    if t>t4:
        k=eb((t-t4)/0.3); bx,by=540,1110
        d.polygon([(bx-60*k,by-80*k),(bx+60*k,by-80*k),(bx+60*k,by+80*k),(bx,by+40*k),(bx-60*k,by+80*k)],fill=RED)
        txt(d,(bx,by+140),'SAVE THIS',MK(90*k),INK)
    t5=S('OUTRO',5)
    if t>t5:
        k=max(0.2,eb((t-t5)/0.35)); f=AN(78*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1420-55*k,W/2+tw/2+40,1420+55*k),55,fill=INK); txt(d,(W/2,1422),'FOLLOW SLIDER ACADEMY',f,HL)
G={'HOOK':g_hook,'PRACTICE':g_practice,'STRETCH':g_stretch,'EAT':g_eat,'SLEEP':g_sleep,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); p=part_at(t)
    if p not in ('HOOK','OUTRO'): checklist(img,t)
    G[p](img,t); d=ImageDraw.Draw(img); d.text((160,110),'SLIDER',font=AN(54),fill=INK,anchor='lm'); d.text((162,156),'ACADEMY',font=RU(22),fill=RED,anchor='lm')
    caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
