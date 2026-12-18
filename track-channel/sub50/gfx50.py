# gfx50.py : 400m graphics. Helpers (txt, font, panel, card, stamp, stat, ...) are injected from ov.py at import time.
import math
from PIL import Image, ImageDraw
# ---------- full 400m oval (finish at end of home straight = bottom right, runners go counter-clockwise on screen) ----------
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50); TEAL=(90,220,255); GRN=(80,230,120)
TS=6.4; CX,CY=960,560; RIN=36.5; LW=1.22; HS=84.39/2; TRK=(150,44,28); INF=(28,70,40); PUR=(170,60,255)
LCX,RCX=CX-HS*TS,CX+HS*TS
def rrun(L): return 36.8+(L-1)*LW
def lapd(L): return 2*84.39+2*math.pi*rrun(L)
def opos(L,p):
    rr=rrun(L); p%=lapd(L); b=math.pi*rr
    if p<b: th=math.pi/2-p/rr; return (RCX+rr*TS*math.cos(th),CY+rr*TS*math.sin(th))
    p-=b
    if p<84.39: return (RCX-p*TS,CY-rr*TS)
    p-=84.39
    if p<b: th=-math.pi/2-p/rr; return (LCX+rr*TS*math.cos(th),CY+rr*TS*math.sin(th))
    p-=b; return (LCX+p*TS,CY+rr*TS)
def rpos(L,d): return opos(L,lapd(L)-400+d)   # race distance d (0..400) in lane L
def ring(r,n=90):
    P=[(RCX+r*math.cos(math.radians(a)),CY+r*math.sin(math.radians(a))) for a in [-90+180*i/n for i in range(n+1)]]
    P+=[(LCX+r*math.cos(math.radians(a)),CY+r*math.sin(math.radians(a))) for a in [90+180*i/n for i in range(n+1)]]
    return P
def draw_oval(img,hl=(),hcol=(255,200,60),dim=1.0):
    L=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(L); ri=RIN*TS; ro=(RIN+8*LW)*TS
    d.polygon(ring(ro),fill=TRK+(255,)); d.polygon(ring(ri),fill=INF+(235,))
    for L_ in hl:
        r0=(RIN+(L_-1)*LW)*TS; r1=r0+LW*TS; R=ring(r1); d.polygon(R,fill=hcol+(130,)); d.polygon(ring(r0),fill=(TRK if L_>1 else INF)+(255,))
    if hl: d.polygon(ring(ri),fill=INF+(235,))
    for k in range(9): d.line(ring((RIN+k*LW)*TS)+[ring((RIN+k*LW)*TS)[0]],fill=(235,235,235,255),width=2)
    d.line([(RCX,CY+ri),(RCX,CY+ro)],fill=WH,width=7)
    if dim<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*dim)))
    img.alpha_composite(L); return ImageDraw.Draw(img)
def inward(p,dist=140):
    x,y=p; tx=min(max(x,LCX),RCX); v=(tx-x,CY-y); n=math.hypot(*v) or 1; return (x+v[0]/n*dist,y+v[1]/n*dist)
def lab(d,xy,text,col=None,size=40,fill=(10,10,14,235)):
    col=col or OR; f=font('eb',size); w=f.getlength(text); x,y=xy
    d.rounded_rectangle([x-w/2-18,y-size*.75,x+w/2+18,y+size*.75],12,fill=fill,outline=col,width=4); txt(d,(x,y),text,f)
def title(d,t,y=110,size=96): txt(d,(W/2,y),t,font('an',size),sw=6)
def popbox(img,text,col,tt,cx,cy,size=70,fill=(10,10,14,235)):
    if tt<0: return
    f=font('an',size); w=f.getlength(text); L=Image.new('RGBA',(int(w+80),int(size*1.7)),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle([5,5,L.width-5,L.height-5],18,fill=fill,outline=col,width=6); txt(g,(L.width/2,L.height/2),text,f,fill=WH)
    scaled_paste(img,L,back(cl(tt/.28)),cx,cy)
SEG=[(0,100,RED,'ATTACK'),(100,200,TEAL,'FLOAT'),(200,300,OR,'PUSH'),(300,400,GRN,'FINISH')]
def seg_line(d,d0,d1,col,w=16,L=4):
    P=[rpos(L,d0+(d1-d0)*i/40) for i in range(41)]; d.line(P,fill=col,width=w,joint='curve')
def trail(d,dm,col=OR,L=4):
    for i in range(30):
        q=rpos(L,max(0,dm-i*2)); r=12*(1-i/30); d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=col)
    p=rpos(L,dm); runner_dot(d,p[0],p[1],col,18)
def lab_pos(dm):
    p=rpos(4,dm)
    if abs(p[1]-CY)>200 and LCX<p[0]<RCX: return (p[0],p[1]+(110 if p[1]<CY else -110)) if False else inward(p,150)
    return inward(p,170)
# ---------- graphics ----------
def g_title50(img,tb,s):
    k=back(tb/.3); L=Image.new('RGBA',(1600,600),(0,0,0,0)); g=ImageDraw.Draw(L)
    v=max(49.98,50.42-(tb-.2)*.5) if tb<1.2 else 49.98
    txt(g,(800,250),'SUB 50',font('an',330),fill=WH,sw=12); scaled_paste(img,L,2.2-1.2*k if tb<.3 else 1,W/2,400,alpha=cl(tb/.1))
    d=ImageDraw.Draw(img)
    if tb>.2: txt(d,(W/2,660),f'{v:.2f}',font('an',150),fill=OR if v<50 else WH,sw=8)
    if tb>1.4: card(img,'THE COMPLETE 400m GUIDE',None,tb-1.4,y=820)
POLL={'hardest':('IS THE 400 THE HARDEST RACE?',('YES',GRN),('NO',RED)),
      'sprint':('IS THE 400 A SPRINT?',('SPRINT',OR),('DISTANCE',TEAL)),
      'fast':('HOW DO YOU RUN IT?',('FAST + HOLD ON',RED),('SMOOTH + KICK',TEAL)),
      'lane':("WHAT'S THE WORST LANE?",('LANE 1',OR),('LANE 8',TEAL)),
      'hot':('MORE TEMPO > MORE SPEED?',('AGREE',GRN),('DISAGREE',RED))}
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
    m=s['ex']['m']; n=len(s['sent'])
    if m=='hardest': poll_draw(img,tb,s,m,0,st_t(s,1),st_t(s,1)+.5,st_t(s,1)+1.2)
    elif m=='sprint': poll_draw(img,tb,s,m,0,st_t(s,1)+.3,st_t(s,1)+1.3,st_t(s,2))
    elif m=='fast': poll_draw(img,tb,s,m,0,st_t(s,1),st_t(s,1)+1.6,st_t(s,2))
    elif m=='lane': poll_draw(img,tb,s,m,0,.9,1.6,st_t(s,1))
def g_speedo4(img,tb,s):
    d=ImageDraw.Draw(img); cx,cy,R=W/2,640,330; k=eo(tb/1.6)
    d.arc([cx-R,cy-R,cx+R,cy+R],180,360,fill=(70,70,80),width=34); v=8.0*k; ang=180+180*v/12
    d.arc([cx-R,cy-R,cx+R,cy+R],180,ang,fill=OR,width=34)
    for i in range(13): a=math.radians(180+180*i/12); d.line([(cx+(R-60)*math.cos(a),cy+(R-60)*math.sin(a)),(cx+(R-30)*math.cos(a),cy+(R-30)*math.sin(a))],fill=WH,width=4)
    a=math.radians(ang); d.line([(cx,cy),(cx+(R-70)*math.cos(a),cy+(R-70)*math.sin(a))],fill=WH,width=12); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=OR)
    txt(d,(cx,cy-120),f'{v:.1f}',font('an',160),sw=8); txt(d,(cx,cy+60),'METERS / SECOND · FOR 400 m',font('eb',40),fill=(210,210,220))
    if tb>st_t(s,1): card(img,'FOR A FULL LAP',None,tb-st_t(s,1),y=150)
def g_double4(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'THE DOUBLE TEST',170,110)
    if tb>st_t(s,1):
        k=back((tb-st_t(s,1))/.3); L=Image.new('RGBA',(1500,220),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(750,110),'200m × 2 + 4 s',font('an',170),sw=8); scaled_paste(img,L,k,W/2,430)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); f=font('an',150); y=760
        parts=[('23.0',WH),(' × 2',WH),(' + 4',OR),(' = 50.0',RED)]; tot=sum(f.getlength(p) for p,_ in parts); x=W/2-tot/2
        for i,(p,c) in enumerate(parts):
            if tt>i*.3: txt(d,(x,y),p,f,fill=c,anchor='lm',sw=7)
            x+=f.getlength(p)
def g_splits4(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1,y=180,1740,560; d.rectangle([x0,y-6,x1,y+6],fill=(80,80,90))
    for m in (0,100,200,300,400):
        x=x0+(x1-x0)*m/400; d.line([(x,y-26),(x,y+26)],fill=WH,width=4); txt(d,(x,y+55),f'{m} m' if m else '0',font('eb',36),fill=(200,200,210))
    xb=x0+(x1-x0)*.5; d.rectangle([x0,y+90,xb,y+110],fill=(60,120,255)); txt(d,((x0+xb)/2,y+150),'FIRST 200 · 23.8',font('eb',36),fill=(140,190,255))
    d.rectangle([xb,y+90,x1,y+110],fill=OR); txt(d,((xb+x1)/2,y+150),'SECOND 200 · 26.0',font('eb',36),fill=OR)
    t1,t2=st_t(s,1),st_t(s,2); sp=[(0,0),(.3,0),(t1+.8,200),(t2,200),(t2+2.0,400)]; m=400 if tb>=t2+2.0 else 0
    for (ta,ma),(tz,mb) in zip(sp,sp[1:]):
        if ta<=tb<tz: m=ma+(mb-ma)*eo((tb-ta)/(tz-ta)); break
    d.rectangle([x0,y-6,x0+(x1-x0)*m/400,y+6],fill=OR); runner_dot(d,x0+(x1-x0)*m/400,y,OR,28)
    for ms,lb,t0,col in [(200,'23.8',t1+.8,WH),(400,'49.8',t2+2.0,GRN)]:
        if tb>t0:
            k=back((tb-t0)/.25); x=x0+(x1-x0)*ms/400; L=Image.new('RGBA',(360,190),(0,0,0,0)); g=ImageDraw.Draw(L); panel(g,[10,10,350,180]); txt(g,(180,95),lb,font('an',120),fill=col)
            scaled_paste(img,L,k,min(x,1620),y-200)
    txt(d,(W/2,170),'SUB-50 SPLITS',font('an',110),sw=6)
def phone(d,cx,cy,val,lb,col=WH):
    d.rounded_rectangle([cx-230,cy-400,cx+230,cy+400],50,fill=(20,20,26),outline=(200,200,210),width=8)
    txt(d,(cx,cy-90),val,font('an',170),fill=col,sw=4); txt(d,(cx,cy+60),lb,font('eb',40),fill=(180,180,190))
def g_watch4(img,tb,s):
    d=ImageDraw.Draw(img); txt(d,(W/2,470),'49.80',font('an',200),sw=6)
    if tb>st_t(s,1): txt(d,(W/2,620),'+ 0.24',font('an',150),fill=OR,sw=6)
    if tb>st_t(s,1)+.7: txt(d,(W/2,790),'= 50.04',font('an',200),fill=RED,sw=8)
    if tb>st_t(s,2): stamp(img,'SORRY 😬'.replace(' 😬',''),RED,tb-st_t(s,2),y=300)
    elif tb>.3: card(img,'HAND TIMES LIE',None,tb-.3,y=150)
def g_energy4(img,tb,s):
    d=ImageDraw.Draw(img); stat(img,'SPENCER & GASTIN · 2001',['WHERE RUNNERS','GET THEIR ENERGY'],tb-st_t(s,1),'L')
    cx,cy,R=1400,560,260
    if tb>st_t(s,2):
        k=eo((tb-st_t(s,2))/.9); d.pieslice([cx-R,cy-R,cx+R,cy+R],-90,-90+360*.6*k,fill=OR)
        if k>.6: txt(d,(cx,cy+R+50),'ANAEROBIC · FAST TANK',font('eb',42),fill=OR,sw=5)
    if tb>st_t(s,3):
        k=eo((tb-st_t(s,3))/.7); d.pieslice([cx-R,cy-R,cx+R,cy+R],-90+360*.6,-90+360*(.6+.4*k),fill=TEAL)
        if k>.6: txt(d,(cx,cy+R+105),'AEROBIC · ENDURANCE',font('eb',42),fill=TEAL,sw=5)
    if tb>st_t(s,2):
        d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=WH,width=6)
        if eo((tb-st_t(s,2))/.9)>.6: txt(d,(cx+105,cy+30),'60%',font('an',110),sw=6)
    if tb>st_t(s,3) and eo((tb-st_t(s,3))/.7)>.6: txt(d,(cx-125,cy-70),'40%',font('an',100),sw=6)
def g_tank4(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'YOUR FASTEST ENERGY',150,100); sec=min(10,tb*10/max(1,st_t(s,1)))
    cx,cy=W/2-300,580; v=1-sec/10*.85
    d.rounded_rectangle([cx-110,cy-260,cx+110,cy+260],30,fill=(30,30,36),outline=WH,width=6); h=500*v
    d.rounded_rectangle([cx-95,cy+245-h,cx+95,cy+245],22,fill=OR if v>.3 else RED)
    txt(d,(W/2+250,520),f'{sec:.1f} s',font('an',200),fill=RED if sec>9.5 else WH,sw=8)
    if tb>st_t(s,1): stamp(img,'BORROWED TIME',RED,tb-st_t(s,1),y=820)
def g_hanon(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,1)+.2: card(img,'THE PART NOBODY TELLS YOU',None,tb,y=480); return
    stat(img,'HANON & GAJER · 2009',['WORLD-CLASS 400m','SPEED EVERY 100 m'],tb-st_t(s,1)-.2,'L')
    x0,x1,y0,y1=860,1800,860,330; d.line([(x0,y0),(x1,y0)],fill=WH,width=4); d.line([(x0,y0),(x0,y1-30)],fill=WH,width=4)
    for m in (0,100,200,300,400): x=x0+(x1-x0)*m/400; txt(d,(x,y0+28),str(m),font('eb',28),fill=(170,170,180))
    txt(d,(x0-20,y1+10),'SPEED',font('eb',32),fill=(200,200,210),anchor='rm')
    k=cl((tb-st_t(s,1)-.4)/2.2)
    for drop,col,w in [(.24,(150,150,160),5),(.19,(150,150,160),5),(.13,OR,10)]:
        P=[]
        for i in range(0,int(400*k)+1,4):
            m=i; v=(1-math.exp(-m/22))*(1-drop*cl((m-150)/250)**1.6); P.append((x0+(x1-x0)*m/400,y0-(y0-y1)*v))
        if len(P)>1: d.line(P,fill=col,width=w,joint='curve')
    if tb>st_t(s,2):
        xa=x0+(x1-x0)*.75; d.rectangle([xa,y1-30,x1,y0],fill=(255,60,50,50) if False else None,outline=RED,width=5); txt(d,((xa+x1)/2,y1-60),'LAST 100',font('bi',44),fill=RED,sw=5)
    if tb>st_t(s,3): stamp(img,'EVEN THE BEST',RED,tb-st_t(s,3),y=820)
def g_planmap(img,tb,s):
    m=s['ex'].get('m','plan')
    if m=='plan':
        d=draw_oval(img); title(d,'THE 4 × 100 PLAN',110)
        t1=st_t(s,1)
        for i,(a,b,col,name) in enumerate(SEG):
            ta=t1+i*.45
            if tb<ta: continue
            k=eo(cl((tb-ta)/.4)); seg_line(d,a,a+(b-a)*k,col)
            if k>.8: lab(d,lab_pos((a+b)/2),f'{i+1} · {name}',col,46)
        if tb<t1: runner_dot(d,*rpos(4,0),OR,18)
    elif m=='seg3':
        d=draw_oval(img,dim=.8); title(d,'THE THIRD 100',110)
        for i,(a,b,col,name) in enumerate(SEG):
            seg_line(d,a,b,col if i==2 else (90,90,100),w=22 if i==2 else 10)
        a,b=200,300; dm=a+(b-a)*cl(tb/max(1,st_t(s,3)+2)); trail(d,dm,OR)
        if tb>st_t(s,1) and tb<st_t(s,3): stamp(img,'RACES ARE LOST HERE',RED,tb-st_t(s,1),y=820)
        if tb>st_t(s,2): popbox(img,'Z Z Z',(150,150,170),tb-st_t(s,2),lab_pos(250)[0],lab_pos(250)[1],60)
        if tb>st_t(s,3): stamp(img,'START YOUR KICK EARLY',(40,170,80),tb-st_t(s,3),y=820)
    else:  # cues
        d=draw_oval(img); title(d,'YOUR RACE CUES',110)
        cues=[(2,0,'ATTACK'),(3,100,'FLOAT'),(4,200,'PUSH'),(5,300,'TALL + LOOSE'),(6,400,'RUN THROUGH')]
        times=[st_t(s,k) for k,_,_ in cues]; dm=0
        for i,(t0,(k,dd,_)) in enumerate(zip(times,cues)):
            if tb>=t0:
                nt=times[i+1] if i+1<len(times) else t0+1; nd=cues[i+1][1] if i+1<len(cues) else dd; dm=dd+(nd-dd)*cl((tb-t0)/max(.1,nt-t0))
        if tb>=times[0]: trail(d,min(400,dm))
        for i,(t0,(k,dd,text)) in enumerate(zip(times,cues)):
            if tb<t0: continue
            p=lab_pos(dd+(50 if dd<400 else -10)); popbox(img,text,SEG[min(i,3)][2],tb-t0,p[0],p[1],56)
def g_pace(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'GO OUT FAST OR SLOW?',150,100)
    x0,x1,y0,y1=260,1660,860,330; d.line([(x0,y0),(x1,y0)],fill=WH,width=4); d.line([(x0,y0),(x0,y1-30)],fill=WH,width=4)
    for m in (0,100,200,300,400): x=x0+(x1-x0)*m/400; txt(d,(x,y0+28),str(m),font('eb',28),fill=(170,170,180))
    txt(d,(x0-20,y1+10),'SPEED',font('eb',32),fill=(200,200,210),anchor='rm')
    L=[(1,(150,150,160),'TOO SLOW',lambda m:.82*(1-math.exp(-m/22))*(1-.04*cl((m-200)/200))),
       (2,RED,'TOO FAST',lambda m:(1-math.exp(-m/18))*(1-.38*cl((m-180)/220)**1.4)),
       (3,OR,'CONTROLLED FAST',lambda m:.93*(1-math.exp(-m/20))*(1-.12*cl((m-150)/250)**1.5))]
    for k0,col,name,fn in L:
        ta=st_t(s,k0)
        if tb<ta: continue
        k=cl((tb-ta)/1.4); P=[(x0+(x1-x0)*m/400,y0-(y0-y1)*fn(m)) for m in range(0,int(400*k)+1,4)]
        if len(P)>1: d.line(P,fill=col,width=10 if k0==3 else 6,joint='curve')
        if k>.95: lab(d,(P[-1][0]-130,P[-1][1]-50),name,col,36)
    if tb>st_t(s,3)+1.4: stamp(img,'CONTROLLED FAST',OR,tb-st_t(s,3)-1.4,y=300)
def g_records4(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'400m LEGENDS',130,100); m=s['ex'].get('m',0)
    rows=[('MICHAEL JOHNSON','43.18','SEVILLE 1999'),('WAYDE VAN NIEKERK','43.03','RIO 2016')]
    for i,(nm,tm,wh) in enumerate(rows):
        hot=(m==0 and i==0) or (m==1 and i==1)
        if m==0 and i==1: continue
        t0=0 if m==0 or i==0 else .4
        k=eo((tb-t0)/.4); y=380+i*200; x0=260+(1-k)*-500
        panel(d,[x0,y-75,x0+1400,y+75],edge=OR if hot else (90,90,100),fill=(10,10,14,235) if hot else (10,10,14,170))
        txt(d,(x0+50,y),nm,font('an',86),fill=WH if hot else (170,170,180),anchor='lm'); txt(d,(x0+960,y),tm,font('an',110),fill=OR if hot else (200,200,210))
        txt(d,(x0+1360,y),wh,font('eb',36),fill=(200,200,210),anchor='rm')
    if m==0 and tb>st_t(s,1): stamp(img,'LASTED 17 YEARS',GRN,tb-st_t(s,1),y=820)
    if m==1:
        if tb>1.4: stamp(img,'NEW WORLD RECORD',OR,tb-1.4,y=820) if tb<st_t(s,1) else stamp(img,'FROM LANE 8',(20,120,170),tb-st_t(s,1),y=820)
def g_lane8(img,tb,s):
    d=draw_oval(img,(8,),TEAL); title(d,'LANE 8',110)
    for L_ in range(1,9):
        p=rpos(L_,0); runner_dot(d,p[0],p[1],TEAL if L_==8 else (170,170,180),17 if L_==8 else 11)
    p8=rpos(8,0); q=rpos(8,4); a=math.atan2(q[1]-p8[1],q[0]-p8[0])
    if tb>st_t(s,1)*.5:
        k=eo((tb-st_t(s,1)*.5)/.5); C=Image.new('RGBA',img.size,(0,0,0,0)); g=ImageDraw.Draw(C); R=380*k
        g.polygon([p8,(p8[0]+R*math.cos(a-.35),p8[1]+R*math.sin(a-.35)),(p8[0]+R*math.cos(a+.35),p8[1]+R*math.sin(a+.35))],fill=(90,220,255,80))
        img.alpha_composite(C); d=ImageDraw.Draw(img); lab(d,(p8[0]+R*math.cos(a)*.6,p8[1]+R*math.sin(a)*.6-40),'NOBODY AHEAD',TEAL)
    if tb>st_t(s,2): stamp(img,'NO ONE TO CHASE',(20,120,170),tb-st_t(s,2),y=820) if tb<st_t(s,3) else stamp(img,'HE RAN HIS PLAN',(40,170,80),tb-st_t(s,3),y=820)
def g_week4(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'YOUR TRAINING WEEK',150,100)
    days=[('MON','SPEED',OR,1),('TUE','WEIGHTS',(120,120,255),4),('WED','RACE\nPACE',PUR,2),('THU','TEMPO',TEAL,3),('FRI','LIGHT',(150,150,160),9),('SAT','MEET',RED,9),('SUN','REST',(90,90,100),9)]
    for i,(dn,w,col,k0) in enumerate(days):
        tt=tb-.08*i
        if tt<0: continue
        k=back(cl(tt/.3)); x=210+i*250; hot=k0<9 and tb>st_t(s,k0)
        L=Image.new('RGBA',(230,330),(0,0,0,0)); g=ImageDraw.Draw(L)
        panel(g,[5,5,225,325],edge=col if hot else (100,100,110),w=9 if hot else 4)
        txt(g,(115,60),dn,font('an',70),fill=col if hot else WH)
        g.multiline_text((115,200),w,font=font('eb',34),fill=WH,anchor='mm',align='center')
        scaled_paste(img,L,k*(1.1 if hot else 1),x,500)
def g_hottake(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,1):
        k=back(cl(tb/.3)); L=Image.new('RGBA',(1300,330),(0,0,0,0)); g=ImageDraw.Draw(L); g.rounded_rectangle([10,10,1290,320],40,fill=RED+(240,),outline=WH,width=8)
        txt(g,(650,165),'HOT TAKE',font('an',230),sw=8); scaled_paste(img,L.rotate(-4,expand=True,resample=Image.BICUBIC),(2-k) if tb<.3 else 1+.02*math.sin(tb*12),W/2,470); return
    if tb<st_t(s,2):
        tt=tb-st_t(s,1); txt(d,(W/2,300),'MORE DISTANCE',font('an',190),fill=TEAL,sw=8)
        if tt>.9: txt(d,(W/2,520),'NOT LESS',font('an',190),fill=RED,sw=8)
        return
    poll_draw(img,tb,s,'hot',st_t(s,2),st_t(s,2)+.8,st_t(s,2)+1.5,st_t(s,2)+2.4)
def g_cta4(img,tb,s):
    d=ImageDraw.Draw(img)
    if tb<st_t(s,1): poll_draw(img,tb,s,'hardest',0,.5,1.0,None); return
    k=back(cl((tb-st_t(s,1))/.35)); L=Image.new('RGBA',(1400,260),(0,0,0,0)); g=ImageDraw.Draw(L)
    fa=font('an',200); w1=fa.getlength('SLIDER '); w2=fa.getlength('ACADEMY'); x=700-(w1+w2)/2
    txt(g,(x,130),'SLIDER',fa,fill=WH,sw=8,anchor='lm'); txt(g,(x+w1,130),'ACADEMY',fa,fill=OR,sw=8,anchor='lm')
    scaled_paste(img,L,.6+.4*k,W/2,330)
    card(img,'COMMENT YOUR 400m PR ↓',None,tb-st_t(s,1),y=520)
    if tb>st_t(s,3):
        tt=tb-st_t(s,3); kk=back(tt/.3); pulse=1+.04*math.sin(tt*8)
        B=Image.new('RGBA',(820,170),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([5,5,815,165],80,fill=RED); txt(g,(410,85),'FOLLOW',font('bi',90))
        scaled_paste(img,B,kk*pulse,W/2,740); txt(d,(W/2,880),'OR DIE AT 300',font('bi',56),fill=WH,sw=6)
GFX50={'title':g_title50,'poll':g_poll,'speedo4':g_speedo4,'double4':g_double4,'splits4':g_splits4,'watch4':g_watch4,'energy4':g_energy4,'tank4':g_tank4,
       'hanon':g_hanon,'planmap':g_planmap,'pace':g_pace,'records4':g_records4,'lane8':g_lane8,'week4':g_week4,'hottake':g_hottake,'cta4':g_cta4}
