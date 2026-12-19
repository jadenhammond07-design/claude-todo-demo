# gfxsu.py : Su Bingtian graphics. Helpers (txt, font, panel, card, stamp, ...) are injected from ov.py at import time.
import math
from PIL import Image, ImageDraw
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50); TEAL=(90,220,255); GRN=(80,230,120); PUR=(170,60,255); YEL=(255,210,60); GRY=(120,120,130)
def title(d,t,y=110,size=96): txt(d,(W/2,y),t,font('an',size),sw=6)
def popbox(img,text,col,tt,cx,cy,size=70,fill=(10,10,14,235)):
    if tt<0: return
    f=font('an',size); w=f.getlength(text); L=Image.new('RGBA',(int(w+80),int(size*1.7)),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle([5,5,L.width-5,L.height-5],18,fill=fill,outline=col,width=6); txt(g,(L.width/2,L.height/2),text,f,fill=WH)
    scaled_paste(img,L,back(cl(tt/.28)),cx,cy)
def runner(d,x,y,col,s=1.0,ph=0.0):
    # simple stick sprinter (side view, facing right) for 2D graphics
    lw=int(10*s); hr=22*s; a=math.sin(ph)*.9
    hip=(x,y-95*s); sh=(x+18*s,y-175*s); hd=(x+30*s,y-205*s)
    d.line([hip,sh],fill=col,width=lw); d.ellipse([hd[0]-hr,hd[1]-hr,hd[0]+hr,hd[1]+hr],fill=col)
    for sg in (1,-1):
        th=a*sg; kn=(hip[0]+50*s*math.sin(th+.3),hip[1]+50*s*math.cos(th+.3)); ft=(kn[0]-40*s*math.cos(th*1.2)+10*s,kn[1]+45*s)
        d.line([hip,kn,ft],fill=col,width=lw,joint='curve')
        el=(sh[0]-35*s*math.sin(th),sh[1]+40*s); wr=(el[0]+30*s*math.cos(th),el[1]-10*s*sg)
        d.line([sh,el,wr],fill=col,width=lw,joint='curve')
def arrow(d,a,b,col,w=14,hd=34):
    d.line([a,b],fill=col,width=w); ang=math.atan2(b[1]-a[1],b[0]-a[0])
    p1=(b[0]-hd*math.cos(ang-.45),b[1]-hd*math.sin(ang-.45)); p2=(b[0]-hd*math.cos(ang+.45),b[1]-hd*math.sin(ang+.45)); d.polygon([b,p1,p2],fill=col)
# ---------- title ----------
def g_titlesu(img,tb,s):
    k=back(tb/.3); L=Image.new('RGBA',(1800,620),(0,0,0,0)); g=ImageDraw.Draw(L)
    txt(g,(900,180),'SU BINGTIAN',font('an',250),fill=WH,sw=12)
    scaled_paste(img,L,2.2-1.2*k if tb<.3 else 1,W/2,360,alpha=cl(tb/.1))
    d=ImageDraw.Draw(img)
    if tb>.4:
        v=min(6.29,4.0+(tb-.4)*3.2) if tb<1.2 else 6.29
        txt(d,(W/2,610),f'{v:.2f}',font('an',170),fill=OR,sw=8); txt(d,(W/2,720),'FIRST 60 METERS',font('bi',48),sw=5)
    if tb>1.6: card(img,'THE FASTEST START EVER RECORDED',None,tb-1.6,y=800)
# ---------- polls ----------
POLL={'goat':('BEST STARTER EVER?',('YES',GRN),('NO',RED)),
      'pop':('DO YOU POP UP TOO EARLY?',('YES',RED),('NO',GRN)),
      'legend':('ALL-TIME GREAT SPRINTER?',('YES',GRN),('NO',RED)),
      'hot':('NO LONG REPS FOR 100m RUNNERS?',('AGREE',GRN),('DISAGREE',RED))}
def poll_draw(img,tb,s,m,t_q=0,t_a=None,t_b=None,t_c=None):
    q,(a,ca),(b,cb)=POLL[m]; d=ImageDraw.Draw(img)
    if tb>=t_q:
        k=back(cl((tb-t_q)/.3)); f=font('an',110); w=f.getlength(q); L=Image.new('RGBA',(int(w+80),180),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(L.width/2,90),q,f,sw=8); scaled_paste(img,L,min(1,(W-80)/L.width)*(2-k if tb-t_q<.3 else 1),W/2,190)
    for i,(lb,col,ta) in enumerate([(a,ca,t_a),(b,cb,t_b)]):
        if ta is None or tb<ta: continue
        tt=tb-ta; k=back(cl(tt/.28)); pulse=1+.03*math.sin(tb*7+i*2)
        B=Image.new('RGBA',(700,300),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([8,8,692,292],40,fill=col+(235,),outline=WH,width=8)
        ff=font('an',120 if len(lb)<9 else 84); txt(g,(350,150),lb,ff,sw=6)
        scaled_paste(img,B,k*pulse,W/2+(-420 if i==0 else 420),540)
    if t_a is not None and t_b is not None and tb>t_b+.2: txt(d,(W/2,540),'VS',font('an',130),fill=WH,sw=10)
    if t_c is not None and tb>t_c:
        tt=tb-t_c; k=back(cl(tt/.3)); pulse=1+.05*math.sin(tt*8)
        B=Image.new('RGBA',(820,150),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([5,5,815,145],75,fill=RED); txt(g,(410,75),'COMMENT ↓',font('bi',80))
        scaled_paste(img,B,k*pulse,W/2,800)
def g_poll(img,tb,s):
    m=s['ex']['m']
    if m=='goat': poll_draw(img,tb,s,m,st_t(s,1),st_t(s,2),st_t(s,2)+.4,st_t(s,3))
    elif m=='pop': poll_draw(img,tb,s,m,st_t(s,1),st_t(s,2),st_t(s,2)+.5,st_t(s,2)+1.0)
    elif m=='legend': poll_draw(img,tb,s,m,st_t(s,1),st_t(s,2),st_t(s,2)+.5,st_t(s,2)+1.0)
# ---------- 60 m split race ----------
def g_split60(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'60 m SPLIT',130,110)
    x0,x1=260,1660; T1=st_t(s,1); T2=st_t(s,2)
    for i,(nm,tm,col,t0) in enumerate([('SU · TOKYO 2021',6.29,OR,T1),('BOLT · 9.58 WR',6.31,TEAL,T2)]):
        y=380+i*230; panel(d,[x0-30,y-90,x1+30,y+90],edge=col)
        txt(d,(x0,y-50),nm,font('bi',46),fill=col,anchor='lm',sw=4)
        if tb<t0: continue
        u=eo((tb-t0)/1.3); tl=6.31; xx=x0+(x1-200-x0)*u*(tl/tm if i==0 else 1)*.98
        d.rectangle([x0,y+5,xx,y+35],fill=col); runner(d,xx+30,y+60,WH,.55,(tb-t0)*14)
        if u>.95: txt(d,(x1,y+10),f'{tm:.2f}',font('an',110),fill=col,anchor='rm',sw=6)
    if tb>st_t(s,3): stamp(img,'SU WAS AHEAD',GRN,tb-st_t(s,3),y=790)
# ---------- physics: push down vs push back ----------
def g_physics(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,2):
        k=back(cl(tb/.3)); L=Image.new('RGBA',(1300,300),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(650,110),'SCIENCE TIME',font('an',200),sw=8); txt(g,(650,250),'(30 SECONDS, I PROMISE)',font('bi',56),fill=OR,sw=5)
        scaled_paste(img,L,(2-k) if tb<.3 else 1,W/2,450); return
    title(d,'PUSH BACK, NOT DOWN',120,100)
    for i,(cx,lab,col,ang,good) in enumerate([(560,'TALL',RED,80,False),(1360,'LOW',GRN,40,True)]):
        g0=700; tt=tb-st_t(s,2)-i*.6
        if tt<0: continue
        k=eo(tt/.4); d.line([(cx-280,g0),(cx+280,g0)],fill=GRY,width=6)
        # body line
        a=math.radians(ang); hx,hy=cx+60*math.cos(a)*0+0,g0
        top=(cx+330*math.cos(a),g0-330*math.sin(a)); d.line([(cx,g0),top],fill=WH,width=16); d.ellipse([top[0]-30,top[1]-30,top[0]+30,top[1]+30],fill=WH)
        # force arrow from foot into ground (opposite = propulsion)
        fl=260*k; pa=(cx,g0); pb=(cx-fl*math.cos(a),g0+fl*math.sin(a)*.35)
        prop=(cx+fl*math.cos(a)*1.0,g0-fl*math.sin(a)*1.0)
        arrow(d,(cx,g0-10),(prop[0],prop[1]-10),col,w=14)
        txt(d,(cx,g0+70),lab,font('an',90),fill=col,sw=6)
        if k>.9: txt(d,(cx,g0+160),'GOES UP' if not good else 'GOES FORWARD',font('bi',56),sw=5)
    if tb>st_t(s,4): stamp(img,'YOU PASSED',GRN,tb-st_t(s,5),y=470) if tb>st_t(s,5) else None
# ---------- career timeline ----------
CAR=[('2015','9.99','1st ASIAN-BORN SUB-10'),('2018','6.42','WORLD INDOOR SILVER · 60 m'),('2021','9.83','TOKYO SEMIFINAL · AGE 31')]
def g_career(img,tb,s):
    m=s['ex']['m']; d=ImageDraw.Draw(img); title(d,'THE SU TIMELINE',120,100)
    x0,x1,y=440,1480,470; d.line([(x0-80,y),(x1+80,y)],fill=GRY,width=8)
    for i,(yr,tm,lab) in enumerate(CAR):
        x=x0+(x1-x0)*i/2; on=i<=m; cur=i==m
        tt=tb if cur else 9
        if i>m: d.ellipse([x-16,y-16,x+16,y+16],fill=(60,60,70)); txt(d,(x,y-60),yr,font('an',60),fill=(90,90,100)); continue
        k=back(cl(tt/.3)); r=22+8*(cur)
        d.ellipse([x-r,y-r,x+r,y+r],fill=OR if cur else WH)
        txt(d,(x,y-70),yr,font('an',64),fill=OR if cur else WH,sw=4)
        L=Image.new('RGBA',(620,300),(0,0,0,0)); g=ImageDraw.Draw(L)
        panel(g,[8,8,612,292],edge=OR if cur else GRY); txt(g,(310,120),tm,font('an',150),fill=OR if cur else WH,sw=5); txt(g,(310,240),lab,font('eb',34))
        scaled_paste(img,L,(.6+.4*k)*(1 if cur else .72),x,y+220,alpha=1 if cur else .75)
    if m==2 and tb>st_t(s,3): stamp(img,'WON HIS HEAT',GRN,tb-st_t(s,3),y=300)
# ---------- age ----------
def g_age(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'PEAK AGE',120,100)
    if st_t(s,1)<tb<st_t(s,3):
        tt=tb-st_t(s,1); popbox(img,'MOST SPRINTERS: MID 20s',GRY,tt,W/2,330,80)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); k=back(cl(tt/.3)); L=Image.new('RGBA',(1400,420),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(700,180),'SU: 31',font('an',300),fill=OR,sw=10); txt(g,(700,370),'FASTEST RACE OF HIS LIFE',font('bi',60),sw=6)
        scaled_paste(img,L,(2-k) if tt<.3 else 1,W/2,640)
    if tb>st_t(s,3): stamp(img,'ALMOST NEVER HAPPENS',RED,tb-st_t(s,3),y=320)
# ---------- training cycle ----------
def g_cycle(img,tb,s):
    d=ImageDraw.Draw(img); title(d,"HUNTINGTON'S SHORT CYCLES",120,96)
    days=[('1','ACCELERATION',OR,1),('2','POWER LIFTING',(120,120,255),2),('3','SHORT SPEED\nENDURANCE',PUR,3),('4','UPPER BODY\n+ RECOVERY',GRN,4)]
    for i,(n,w,col,k0) in enumerate(days):
        t0=st_t(s,k0)
        if tb<t0: continue
        tt=tb-t0; k=back(cl(tt/.3)); x=330+i*420
        L=Image.new('RGBA',(380,420),(0,0,0,0)); g=ImageDraw.Draw(L); panel(g,[6,6,374,414],edge=col,w=8)
        txt(g,(190,110),'DAY '+n,font('an',90),fill=col,sw=4); g.multiline_text((190,280),w,font=font('eb',42),fill=WH,anchor='mm',align='center')
        scaled_paste(img,L,k,x,560)
    if len(days)>3 and tb>st_t(s,4)+1.2: txt(d,(W/2,880),'REPEAT THE CYCLE',font('an',80),fill=OR,sw=6)
# ---------- quote ----------
def g_quote(img,tb,s):
    d=ImageDraw.Draw(img)
    k=eo(tb/.4); d.rounded_rectangle([160,180,1760,860],40,fill=(10,10,14,220),outline=OR,width=6)
    txt(d,(260,250),'“',font('an',260),fill=OR,anchor='lm')
    lines=[('TRAINING SMART MEANS',1),('DOING THE TECHNIQUE RIGHT,',1),('NOT DOING A LOT.',1),('SAVE YOUR STRENGTH.',2),('RECOVER FASTER.',2)]
    for i,(l,k0) in enumerate(lines):
        tt=tb-st_t(s,k0)-(i%3)*.35 if k0==1 else tb-st_t(s,k0)-(i-3)*.6
        if tt<0: continue
        txt(d,(W/2,330+i*95),l,font('bi',64),fill=WH if i!=2 else OR,sw=4)
    txt(d,(W/2,800),'— SU BINGTIAN',font('eb',44),fill=(200,200,210))
# ---------- professor ----------
def g_paper(img,tb,s):
    d=ImageDraw.Draw(img)
    k=back(cl(tb/.35)); L=Image.new('RGBA',(700,860),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle([10,10,690,850],20,fill=(240,240,235)); txt(g,(350,90),'SPRINT SCIENCE',font('an',64),fill=(20,20,25))
    txt(g,(350,160),'by Prof. Su Bingtian',font('eb',34),fill=(90,90,100))
    for i in range(11): g.rectangle([70,240+i*48,630-(i%3)*90,256+i*48],fill=(190,190,195))
    scaled_paste(img,L,.55*(.6+.4*k),620,540)
    if tb>st_t(s,0)+.2: popbox(img,'UNIVERSITY PROFESSOR',OR,tb-st_t(s,0)-.2,1300,330,70)
    if tb>st_t(s,1): popbox(img,'WROTE A PAPER ON HIS OWN SPRINTING',TEAL,tb-st_t(s,1),1260,520,46)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); kk=back(cl(tt/.25)); G=Image.new('RGBA',(300,300),(0,0,0,0)); g=ImageDraw.Draw(G)
        g.ellipse([10,10,290,290],outline=RED,width=14); txt(g,(150,150),'F',font('an',200),fill=RED)
        scaled_paste(img,G.rotate(-12,resample=Image.BICUBIC),(2-kk) if tt<.25 else 1,820,700)
        txt(d,(1300,760),'YOUR GRADE',font('an',90),fill=RED,sw=6)
# ---------- week ----------
def g_weeksu(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'YOUR SU WEEK',150,100)
    days=[('DAY 1','STARTS +\nACCEL',OR,1),('DAY 2','LIFT +\nPOGOS',(120,120,255),2),('DAY 3','REST',(90,90,100),3),('DAY 4','SLEDS +\nSHORT\nSPRINTS',PUR,4),('DAY 5','LIGHT',GRN,5)]
    for i,(dn,w,col,k0) in enumerate(days):
        t0=st_t(s,k0)
        if tb<t0-.1: continue
        tt=tb-t0; k=back(cl(tt/.3)); x=W/2+(i-2)*330; hot=tb<(st_t(s,k0+1) if k0<5 else 99)
        L=Image.new('RGBA',(300,400),(0,0,0,0)); g=ImageDraw.Draw(L)
        panel(g,[5,5,295,395],edge=col if hot else (100,100,110),w=9 if hot else 4)
        txt(g,(150,70),dn,font('an',72),fill=col if hot else WH)
        g.multiline_text((150,250),w,font=font('eb',42),fill=WH,anchor='mm',align='center')
        scaled_paste(img,L,k*(1.08 if hot else 1),x,560)
# ---------- three cues ----------
def g_cues(img,tb,s):
    d=ImageDraw.Draw(img); title(d,"SU'S 3 CUES",140,100)
    for i,(w,col) in enumerate([('HEAD DOWN',OR),('HANDS LOW',TEAL),('PUSH BACK',GRN)]):
        t0=st_t(s,i+1)
        if tb<t0: continue
        tt=tb-t0; k=back(cl(tt/.25)); L=Image.new('RGBA',(1400,200),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(700,100),f'{i+1}. {w}',font('an',150),fill=col,sw=8)
        scaled_paste(img,L,(1.8-.8*k) if tt<.25 else 1,W/2,350+i*190)
# ---------- hot take ----------
def g_hottake(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,1):
        k=back(cl(tb/.3)); L=Image.new('RGBA',(1300,330),(0,0,0,0)); g=ImageDraw.Draw(L); g.rounded_rectangle([10,10,1290,320],40,fill=RED+(240,),outline=WH,width=8)
        txt(g,(650,165),'HOT TAKE',font('an',230),sw=8); scaled_paste(img,L.rotate(-4,expand=True,resample=Image.BICUBIC),(2-k) if tb<.3 else 1+.02*math.sin(tb*12),W/2,470); return
    poll_draw(img,tb,s,'hot',st_t(s,1),st_t(s,2),st_t(s,2)+.6,st_t(s,3))
# ---------- the secret: foot switch ----------
def foot(d,x,y,col,lab,s=1.0):
    d.rounded_rectangle([x-50*s,y-110*s,x+50*s,y+110*s],50*s,fill=col)
    for j in range(5): d.ellipse([x-45*s+j*20*s,y-150*s,x-25*s+j*20*s,y-125*s],fill=col)
    txt(d,(x,y+170*s),lab,font('an',60),sw=4)
def g_feet(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,2):
        k=back(cl(tb/.3)); L=Image.new('RGBA',(1500,330),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(750,165),'THE BIGGEST SECRET',font('an',190),fill=OR,sw=10)
        scaled_paste(img,L,(2-k) if tb<.3 else 1+.015*math.sin(tb*10),W/2,480); return
    title(d,'HE SWITCHED HIS FRONT FOOT',130,100)
    t0=st_t(s,2); sw=st_t(s,4); u=eo((tb-sw)/.7) if tb>sw else 0
    # block rails
    d.rectangle([W/2-30,300,W/2+30,880],fill=(70,70,80))
    yF,yB=440,720; xa,xb=W/2-170,W/2+170
    ya=yF+(yB-yF)*u; yb=yB+(yF-yB)*u
    foot(d,xa,ya,(230,230,235),'LEFT'); foot(d,xb,yb,OR,'RIGHT')
    txt(d,(330,yF),'FRONT',font('bi',60),fill=GRN,sw=5); txt(d,(330,yB),'BACK',font('bi',60),fill=(180,180,190),sw=5)
    if tb>st_t(s,3) and u<.05: popbox(img,'HIS WHOLE CAREER',GRY,tb-st_t(s,3),1520,500,60)
    if u>.95: stamp(img,'SWITCHED',RED,tb-sw-.7,y=590)
# ---------- worse then better curve ----------
def g_curve(img,tb,s):
    m=s['ex']['m']; d=ImageDraw.Draw(img); title(d,'GET WORSE TO GET BETTER' if m else 'AFTER THE SWITCH',120,96)
    x0,x1,y0,y1=260,1660,300,820
    d.line([(x0,y0-20),(x0,y1)],fill=GRY,width=6); d.line([(x0,y1),(x1,y1)],fill=GRY,width=6)
    txt(d,(x0-30,y0),'FAST',font('eb',38),fill=GRN,anchor='rm'); txt(d,(x0-30,y1-30),'SLOW',font('eb',38),fill=RED,anchor='rm')
    def yv(u): # performance curve: start mid, dip, then climb past start
        base=.45; return base+.32*math.sin(min(u,.35)/.35*math.pi/2)*(1 if u<.35 else 1)-(.0 if u<.35 else (.32+.45)*eo((u-.35)/.65)*1.0)
    end=(.4 if m==0 else 1.0); prog=end if m==1 else min(end,.05+tb/2.6*end)
    if m==1: prog=min(1.0,.4+(tb)/5.0*.6)
    P=[]
    for i in range(121):
        u=i/120*prog; P.append((x0+(x1-x0)*u,y0+(y1-y0)*yv(u)))
    d.line([(x0,y0+(y1-y0)*.45),(x1,y0+(y1-y0)*.45)],fill=(80,80,90),width=3)
    if len(P)>1: d.line(P,fill=OR,width=14,joint='curve')
    px,py=P[-1]; d.ellipse([px-18,py-18,px+18,py+18],fill=WH)
    xs=x0+(x1-x0)*.02; txt(d,(xs+60,y0+(y1-y0)*.45-40),'SWITCH',font('eb',36),fill=WH,anchor='lm')
    if m==0:
        if tb>st_t(s,1): popbox(img,'SLOWER',RED,tb-st_t(s,1),px+40,py+110,60)
        if tb>st_t(s,2): stamp(img,'HUGE MISTAKE?',RED,tb-st_t(s,2),y=420)
    else:
        if prog>.98: popbox(img,'9.83 · 6.29',GRN,tb-5.0,px-200,py-60,70)
        if tb>st_t(s,2): card(img,'MOST PEOPLE QUIT HERE',None,tb-st_t(s,2),y=870) if tb<st_t(s,3) else card(img,'SU KEPT GOING',None,tb-st_t(s,3),y=870)
# ---------- CTA ----------
def g_ctasu(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,1): poll_draw(img,tb,s,'goat',0,.6,1.0,1.5); return
    k=back(cl((tb-st_t(s,1))/.35)); L=Image.new('RGBA',(1400,260),(0,0,0,0)); g=ImageDraw.Draw(L)
    fa=font('an',200); w1=fa.getlength('SLIDER '); w2=fa.getlength('ACADEMY'); x=700-(w1+w2)/2
    txt(g,(x,130),'SLIDER',fa,fill=WH,sw=8,anchor='lm'); txt(g,(x+w1,130),'ACADEMY',fa,fill=OR,sw=8,anchor='lm')
    scaled_paste(img,L,.6+.4*k,W/2,330)
    card(img,'COMMENT YOUR 60m / 100m PR ↓',None,tb-st_t(s,1),y=520)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); kk=back(tt/.3); pulse=1+.04*math.sin(tt*8)
        B=Image.new('RGBA',(820,170),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([5,5,815,165],80,fill=RED); txt(g,(410,85),'FOLLOW',font('bi',90))
        scaled_paste(img,B,kk*pulse,W/2,740); txt(d,(W/2,880),'HEAD DOWN. HANDS LOW. PUSH BACK.',font('bi',50),fill=WH,sw=6)
GFXSU={'title':g_titlesu,'poll':g_poll,'split60':g_split60,'physics':g_physics,'career':g_career,'age':g_age,'cycle':g_cycle,'quote':g_quote,
       'paper':g_paper,'week':g_weeksu,'cues':g_cues,'hottake':g_hottake,'feet':g_feet,'curve':g_curve,'cta':g_ctasu}
