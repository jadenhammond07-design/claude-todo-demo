# v2 scenes: walk-ups, shot/reverse-shot dialogue, mock crowd, speed voids, low tracking, phone, sticky note...
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from functools import lru_cache
from eng import *
import eng, race as RC
from face import face
import scenes as S1
from scenes import P, label, bubble, bg, stripes, cap, rain, LineCam, rd, M_, D_, wo_panel
SC=dict(S1.SC)
FACE={'M':'M','D':'D','CO':'T','C':'C'}
def wname(view,ph): return f'walk_{view}_{int(ph*16)%16:02d}'
def dust(cv,pts,t,amt=1.,col=(214,170,130)):
    """puffs kicked up behind feet: pts=[(x,y,scale)]"""
    d=ImageDraw.Draw(cv,'RGBA')
    for j,(x,y,sc) in enumerate(pts):
        for i in range(int(7*amt)):
            age=(t*2.6+i/7+j*.31)%1; r=(10+age*60)*sc; xx=x-age*140*sc-hsh(i+j)*30*sc; yy=y-age*30*sc-hsh(i*3)*12*sc
            d.ellipse([xx-r,yy-r*.6,xx+r,yy+r*.6],fill=col+(int(120*(1-age)),))
def hstreak(cv,t,n=26,col=(255,255,255),alpha=150,seed=0):
    d=ImageDraw.Draw(cv,'RGBA'); f=int(t*FPS)
    for i in range(n):
        y=hsh(i*7.3+seed)*H; ln=300+hsh(i)*900; x=W-((f*(90+hsh(i*3)*120)+hsh(i*11)*W*3)%(W*2+ln))
        d.line([(x,y),(x+ln,y)],fill=col+(int(alpha*(.3+.7*hsh(i*5))),),width=2+int(hsh(i*13)*5))
@lru_cache(8)
def locbg(loc):
    kind={'day':'day','dusk':'dusk','night':'night'}[loc]
    C=SideCam(K=2300,hor=420,camh=1.4,kind=kind); cv=C.draw(30).filter(ImageFilter.GaussianBlur(9))
    d=ImageDraw.Draw(cv,'RGBA')
    for i in range(26):  # bokeh
        x=hsh(i*3.1)*W; y=hsh(i*1.7)*H*.55; r=18+hsh(i*9)*46
        c=(255,220,160) if loc!='day' else (255,255,255)
        d.ellipse([x-r,y-r,x+r,y+r],fill=c+(int(30+hsh(i)*50),))
    if loc=='night': cv=Image.blend(cv,Image.new('RGB',(W,H),(4,6,20)),.3)
    return cv
def ots(cv,who,side,t):
    """over-the-shoulder foreground: back of head + shoulder of the listener, big, dark, blurred"""
    cw={'M':'M','CO':'CO','D':'D'}[who]; L=Image.new('RGBA',(W,H),(0,0,0,0))
    x=W*.12 if side=='L' else W*.88
    h=put(L,cw,'stand_back',x,H*2.35+math.sin(t*1.1)*6,3.2)
    if who=='CO': cap(L,h[0],h[1],3.2,col=(30,38,70),face_right=side=='R')
    L=L.filter(ImageFilter.GaussianBlur(7)); a=L.getchannel('A'); dk=Image.blend(L.convert('RGB'),Image.new('RGB',(W,H),(0,0,0)),.55)
    cv.paste(dk,(0,0),a)
def s_dlg(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); who=s['who']; ex=s['ex']; o=s.get('ots'); loc=s.get('loc','dusk')
    cv=locbg(loc).copy()
    # speaker face: position opposite the shoulder
    fx=W*.64 if o in ('M',None) and who!='M' else W*.36
    if o is None: fx=W*.5
    if who=='M' and o: fx=W*.36
    talk=ctx.get('talk',0) if ctx.get('text') else 0
    f=face(FACE[who],ex,T,talk=talk,tilt=math.sin(T*1.3)*1.5,look=(.4 if fx<W/2 else -.4) if o else 0)
    sc=1.0+.05*eo(p)+(.18*eob(u/.25) if s.get('punch') else 0)
    if s.get('low'): sc+=.1
    f=f.resize((int(1050*sc),int(1050*sc)),Image.BILINEAR)
    if who=='CO' and False: pass
    cv.paste(f,(int(fx-f.width/2+math.sin(T*.7)*10),int(H-f.height*.9+math.sin(T*2.1)*5)),f)
    if s.get('punch') and u<.6: focus(cv,T,(255,255,255),r0=500,alpha=.55*(1-u/.6))
    if o: ots(cv,o,'L' if fx>W/2 else 'R',T)
    # name tag
    nm={'M':'MICAH','CO':'COACH REYES','D':'DAMON PRICE'}[who]; k=eo(u/.3)
    label(cv,nm,int(lerp(-300,60,k)) if fx<W/2 else int(lerp(W+300,W-60,k)),60,col={'M':OR,'CO':(40,60,120),'D':CR}[who],size=54,anchor='lt' if fx<W/2 else 'rt')
    if loc=='night': cv=vignette(cv,1.4)
    return cv
SC['dlg']=s_dlg
def s_walkup(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); night=s.get('night'); kind='night' if night else 'dusk'
    C=SideCam(K=4000,hor=240,camh=1.5,kind=kind); camx=lerp(4.6,6.6,eio(p)); cv=C.draw(camx); z=C.z(1)
    if not night:   # Micah walks right toward the coach
        xm=lerp(3.2,6.9,cl(p/.85)); stop=p>.85
        nm='stand_side' if stop else wname('side',T*1.05)
        put(cv,'M',nm,C.sx(xm,z,camx),C.y(z),C.K/z/NAT)
        h=put(cv,'CO','clip_side',C.sx(7.9,z,camx),C.y(z),C.K/z/NAT,flip=True); cap(cv,h[0],h[1],C.K/z/NAT,col=(30,38,70),face_right=False)
        d=ImageDraw.Draw(cv); x2=C.sx(7.9,z,camx); sc=C.K/z/NAT
        d.rectangle([x2-70*sc,C.y(z)-1.2*NAT*sc,x2-20*sc,C.y(z)-.85*NAT*sc],fill=(170,130,80),outline=(20,14,10),width=3)
        # empty bleachers + scattered gear
        tracked(cv,(W*.5,120),'AFTER THE MEET',F('Anton',70),(255,255,255),stroke=5)
    else:           # coach walks in from right toward Micah sitting
        cv=Image.blend(cv,Image.new('RGB',(W,H),(4,6,18)),.3)
        put(cv,'M','sitdown_side',C.sx(5.2,z,camx),C.y(z),C.K/z/NAT)
        xc=lerp(9.5,6.9,cl(p/.9)); nm='stand_side' if p>.9 else wname('side',T*1.0)
        h=put(cv,'CO',nm,C.sx(xc,z,camx),C.y(z),C.K/z/NAT,flip=True); cap(cv,h[0],h[1],C.K/z/NAT,col=(30,38,70),face_right=False)
        L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(W*.35,0),(W*.15,H),(W*.75,H)],fill=50); cv.paste(Image.new('RGB',(W,H),(255,245,210)),(0,0),L)
        cv=vignette(cv,1.4)
    return cv
SC['walkup']=s_walkup
def s_void(s,u,dur,ctx):
    T=ctx['t']; col=s.get('col','orange'); view=s.get('view','f3q'); cv=bg(col).copy()
    focus(cv,T,(255,255,255),r0=360,alpha=.5,rate=20); hstreak(cv,T,30)
    sc=1.9 if view=='side' else 2.2; x=W*.5+math.sin(T*3)*30; y=H*1.18 if view=='f3q' else H*1.08
    if s.get('two'):
        put(cv,'D',runname(view,T*2.4+.5),x+330,y-60,sc*.85,ghost=3,gdx=40)
    put(cv,'M',runname(view,T*2.4),x-(120 if s.get('two') else 0),y,sc,ghost=3,gdx=46)
    hstreak(cv,T+.5,14,alpha=220,seed=9)
    cv=zoom(cv,1+.08*eo(u/max(dur,.1)))
    return shake(cv,T,7)
SC['void']=s_void
def s_race_low(s,u,dur,ctx):
    r=s['race']; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d); fol=RC.get(r,s.get('cam','M'))
    C=SideCam(K=4800,hor=560,camh=.55,kind='day' if r=='A' else 'night')
    cv,heads,_=race_side(r,t,fol.pos(t)+.3,cam=C,ghost=2)
    z=C.z(fol.lane); dust(cv,[(C.sx(fol.pos(t)+.3-.2,z,fol.pos(t)+.3),C.y(z),C.K/z/NAT)],ctx['t'],1.2)
    speedlines(cv,ctx['t'],1.1,y0=H*.55,y1=H)
    label(cv,f'{int(d)} M',70,60); return shake(cv,ctx['t'],5)
SC['race_low']=s_race_low
_rs=S1.s_race_side
def s_race_side2(s,u,dur,ctx):
    cv=_rs(s,u,dur,ctx)
    if s.get('tag'): label(cv,s['tag'],W-70,60,col=CR,anchor='rt')
    return cv
SC['race_side']=s_race_side2
_rb=S1.s_race_back
def s_race_back2(s,u,dur,ctx):
    cv=_rb(s,u,dur,ctx)
    if s.get('tag') and u>dur*.45:
        k=eob((u-dur*.45)/.4); tracked(cv,(W/2,H*.45),s['tag'],F('Anton',int(230*k)+1),CR,stroke=12,rot=-5)
    return cv
SC['race_back']=s_race_back2
_bd=S1.s_board
def s_board2(s,u,dur,ctx):
    cv=_bd(s,u,dur,ctx)
    if s.get('glitch'): cv=chroma(cv,8*abs(math.sin(ctx['t']*9))); cv=shake(cv,ctx['t'],4)
    return cv
SC['board']=s_board2
def s_flash(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=S1.field('dusk').copy()
    put(cv,'M','standdown_f3q',W*.3,1080,1.35,tint=(10,10,30,30))
    f=face('C','stern',T,talk=ctx.get('talk',0)*0).resize((900,900)); cv.paste(f,(int(W*.62-450),180),f)
    cv=ImageOps.grayscale(cv).convert('RGB'); cv=Image.blend(cv,Image.new('RGB',(W,H),(60,40,20)),.25)
    tracked(cv,(W*.5,90),'FOOTBALL TRYOUTS',F('Anton',70),(255,255,255),stroke=5)
    k=cl((u-1.2)/.3)
    if k>0:
        tracked(cv,(W*.62,560),'TOO SMALL.',F('Anton',int(lerp(400,200,eo(k)))),(220,30,40),stroke=10,rot=-10)
        if k<1: cv=shake(cv,T,26*(1-k))
    return grain(vignette(cv,1.5),T,.05)
SC['flash']=s_flash
def s_versus1(s,u,dur,ctx):
    T=ctx['t']; a=bg('blue').copy(); b=bg('red').copy()
    fa=face('M','nervous',T).resize((900,900)); fb=face('D','cool',T).resize((900,900)).transpose(Image.FLIP_LEFT_RIGHT)
    a.paste(fa,(int(lerp(-500,40,eo(u/.4))),180),fa); b.paste(fb,(int(lerp(1500,980,eo(u/.4))),180),fb)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(0,0),(1100,0),(820,H),(0,H)],fill=255); cv=Image.composite(a,b,m)
    d=ImageDraw.Draw(cv); d.line([(1100,0),(820,H)],fill=(255,255,255),width=14)
    label(cv,'LANE 7 · FRESHMAN · 5\'4"',60,60,col=(20,20,26),size=56)
    if u>1.6: label(cv,'LANE 4 · SENIOR · 10.50',W-60,60,col=CR,size=56,anchor='rt')
    if u>2.6: label(cv,'UNDEFEATED',W-60,170,col=(20,20,26),size=56,anchor='rt')
    tracked(cv,(W/2,H/2),'VS',F('Anton',int(300*eob((u-.3)/.4))+1),(255,230,60),stroke=12)
    return shake(cv,T,2)
SC['versus1']=s_versus1
KIDS=['H1','H2','H3']
def s_mock(s,u,dur,ctx):
    T=ctx['t']; n=s['n']; cv=SideCam(K=2000,hor=380,kind='day').draw(20+n*13).filter(ImageFilter.GaussianBlur(4))
    put(cv,'M','handsknees_side',W*(.78 if n%2==0 else .22),930,.75,flip=n%2==0,tint=(0,0,0,30))
    xs=[W*.18,W*.42,W*.62] if n%2==0 else [W*.45,W*.66,W*.88]
    for i,x in enumerate(xs):
        if n==1 and i==2: continue
        nm=['laugh_f3q','point_f3q','laugh_front'][(i+n)%3]; bob=abs(math.sin(T*9+i*1.3))*22
        put(cv,KIDS[(i+n)%3],nm,x,1150-bob,1.55,flip=(n%2==1))
    focus(cv,T,(255,255,255),r0=520,alpha=.35)
    tx=ctx.get('text')
    if tx:
        k=eob(u/.25); bubble(cv,tx.upper(),W*.5,330,w=int(1000*k)+10,col=(255,255,255))
    for i in range(4):  # floating HA HA
        a=(T*1.2+i*.25)%1; tracked(cv,(W*(.1+.27*i),H*.75-a*500),'HA',F('Anton',70+i*10),(255,230,60),stroke=5,rot=(-1)**i*12)
    return shake(cv,T,4)
SC['mock']=s_mock
def phone_ui(cv,T,u,m,cm,ctx):
    px,py,pw,ph=W//2-330,60,660,1300; d=ImageDraw.Draw(cv)
    d.rounded_rectangle([px-14,py-14,px+pw+14,py+ph+14],70,fill=(16,16,20)); d.rounded_rectangle([px,py,px+pw,py+ph],58,fill=(8,8,10))
    t=rd('A',lerp(40,90,(u*.25)%1)); M=M_('A'); vid,_,_=race_side('A',t,M.pos(t)+1,cam=SideCam(K=2600,hor=300))
    vid=vid.resize((pw,int(pw*9/16))); cv.paste(vid,(px,py+170))
    d.text((px+30,py+120),'@trackclips_county',font=F('RussoOne',34),fill=(255,255,255),anchor='lm')
    d.text((px+30,py+600),'lane 7 moving in slow mo no edit',font=F('RussoOne',36),fill=(255,255,255),anchor='lm')
    v=int(lerp(312,4000,eio(u/2.5))) if m=='views' else 312
    d.text((px+30,py+660),f'{v:,} views',font=F('Anton',54),fill=(255,80,80) if m=='views' else (200,200,210),anchor='lm')
    C=['LMAOOO lane 7','bro thought it was a 60','he was winning for 3 seconds','ankle weights fr','who let him run','lane 7 still running']
    for i,c in enumerate(C):
        y=py+760+i*90-int(u*40)%90
        if py+720<y<py+ph-40:
            hi=cm and i==5; d.ellipse([px+30,y-26,px+82,y+26],fill=[(200,60,60),(60,120,200),(240,180,40),(120,200,120)][i%4])
            d.text((px+100,y),c,font=F('RussoOne',34),fill=(255,230,60) if hi else (235,235,240),anchor='lm')
def s_phone(s,u,dur,ctx):
    T=ctx['t']; cv=bg('room').copy()
    put(cv,'M','sit_f3q',W*.82,1180,1.5,tint=(10,20,60,50))
    phone_ui(cv,T,u,s['m'],s.get('cm'),ctx)
    L=Image.new('L',(W,H),0); ImageDraw.Draw(L).ellipse([W*.25,0,W*.75,H],fill=60); L=L.filter(ImageFilter.GaussianBlur(60))
    cv.paste(Image.new('RGB',(W,H),(140,190,255)),(0,0),L)
    cv=zoom(cv,1.0+.06*P(u,dur),W/2,H*.4)
    return vignette(cv,1.3)
SC['phone']=s_phone
def s_dq(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=LineCam(K=2100,hor=360,camh=.7,lc=4.5,kind='day'); cv=C.draw(9,blur=0)
    C.runners(cv,'A',0,9,setpose=True,only=[q.name for q in RC.RACES['A'] if q.name!='M'])
    x,y=C.pr(9-(.0 if p<.25 else min(1.5,(p-.25)*8)),7); sc=C.K/9/NAT
    put(cv,'M','set_f3q' if p<.25 else 'drive_front_02',x,y,sc*(1 if p<.25 else 1+(p-.25)*.6))
    if p>.3:
        k=eob((p-.3)/.2); cv=Image.blend(cv,Image.new('RGB',(W,H),(140,0,0)),.25)
        tracked(cv,(W/2,300),'FALSE START',F('Anton',int(220*k)+1),(255,255,255),stroke=12,rot=-4)
        if p>.5: label(cv,'DISQUALIFIED',W//2,620,col=CR,size=110,anchor='mm')
        if p<.36: return impact(cv)
    return shake(cv,T,3 if p>.3 else 0)
SC['dq']=s_dq
def s_note(s,u,dur,ctx):
    T=ctx['t']; m=s['m']; p=P(u,dur)
    if m=='spike':
        cv=bg('night').copy(); d=ImageDraw.Draw(cv)
        d.polygon([(300,820),(520,560),(980,520),(1500,640),(1640,820),(1500,900),(420,900)],fill=(20,20,26),outline=(255,106,0),width=10)
        for i in range(7): d.polygon([(500+i*150,900),(520+i*150,960),(540+i*150,900)],fill=(200,200,210))
        d.polygon([(900,540),(1060,300),(1240,330),(1160,600)],fill=(30,30,36),outline=(255,106,0),width=6)
        nt=Image.new('RGBA',(300,300),(255,230,80,255)); dn=ImageDraw.Draw(nt); dn.text((150,150),'12.4',font=F('Anton',120),fill=(20,20,60),anchor='mm')
        dn.line([(30,170),(270,130)],fill=(220,20,30),width=14); nt=nt.rotate(-12,expand=True)
        cv.paste(nt,(960,280),nt); cv=zoom(cv,1+.15*eio(p),1080,420); return vignette(cv,1.3)
    cv=Image.new('RGB',(W,H),(64,74,110)); d=ImageDraw.Draw(cv)
    for i in range(0,W,160): d.line([(i,0),(i,H)],fill=(58,68,102),width=4)
    for i,(x,y,c) in enumerate([(300,260,(255,140,200)),(1550,220,(140,220,255)),(1600,760,(180,255,160))]):
        d.rectangle([x-110,y-110,x+110,y+110],fill=c)
    nt=Image.new('RGBA',(520,520),(255,230,80,255)); dn=ImageDraw.Draw(nt)
    k=cl(u/1.2) if m=='write' else 1
    txt='12.4'[:max(1,int(k*4+.5))]
    dn.text((260,250),txt,font=F('Anton',260),fill=(20,20,60),anchor='mm')
    if m=='cross':
        c=eo(cl((u-.8)/.6)); dn.line([(40,300),(40+440*c,190)],fill=(220,20,30),width=34)
        if c>=1: dn.text((260,450),'NEXT: 11',font=F('Anton',70),fill=(220,20,30),anchor='mm')
    nt=nt.rotate(-5,expand=True); sh=Image.new('RGBA',nt.size,(0,0,0,90)); cv.paste(sh,(W//2-nt.width//2+18,H//2-nt.height//2+24),nt.getchannel('A'))
    cv.paste(nt,(W//2-nt.width//2,H//2-nt.height//2),nt)
    cv=zoom(cv,1.15-.12*eio(p)); return vignette(cv,1.2)
SC['note']=s_note
def s_ignore(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=SideCam(K=2400,hor=320,kind='day'); cv=C.draw(10)
    put(cv,'M','standdown_f3q',W*.5,C.y(C.z(7)),C.K/C.z(7)/NAT*1.0)
    z=C.z(2); x=lerp(-1,24,p)
    for i,cw in enumerate(['D','R3','R4']):
        put(cv,cw,wname('side',T*1.05+i*.3),C.sx(x-i*1.3,z+i*.4,10),C.y(z+i*.4),C.K/(z+i*.4)/NAT)
    L=Image.new('RGBA',(W,H),(0,0,0,0)); cv=Image.alpha_composite(cv.convert('RGBA'),L).convert('RGB')
    tracked(cv,(W/2,120),'NOT EVEN A LOOK.',F('Anton',80),(255,255,255),stroke=6)
    return vignette(cv,1.2)
SC['ignore']=s_ignore
def s_lights(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=SideCam(K=1300,hor=200,camh=3.5,kind='night'); cv=C.draw(10)
    z=C.z(4); put(cv,'M','set_side',C.sx(10,z,10),C.y(z),C.K/z/NAT)
    off=int(p*5)
    d=ImageDraw.Draw(cv)
    for i,x in enumerate((150,560,1360,1770)):
        on=i>=off-1 and not (i<off)
        on=(i>=off)
        d.rectangle([x-8,0,x+8,180],fill=(20,20,26))
        for j in range(4): d.ellipse([x-60+j*30,20,x-36+j*30,44],fill=(255,250,220) if on else (40,40,46))
    dark=.12*off; cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,0)),min(.6,dark))
    L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(W*.55,0),(W*.4,H),(W*.75,H)],fill=60); cv.paste(Image.new('RGB',(W,H),(255,245,210)),(0,0),L)
    return cv
SC['lights']=s_lights
def s_watcher(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=stadium_img_dark()
    put(cv,'M',runname('side',T*2.3),((T*260)%(W+400))-200,700,.45,ghost=1,gdx=8)
    h=put(cv,'CO','sit_f3q',W*.7,1150,1.5,tint=(0,0,10,60)); cap(cv,h[0],h[1],1.5,col=(20,26,50),face_right=False)
    d=ImageDraw.Draw(cv); d.ellipse([h[0]-160,h[1]+300,h[0]-100,h[1]+360],fill=(200,255,200))
    tracked(cv,(W*.3,200),'COACH REYES',F('Anton',80),(255,255,255),stroke=6)
    cv=zoom(cv,1+.12*eio(p),W*.65,H*.55); return vignette(cv,1.5)
@lru_cache(1)
def stadium_img_dark():
    cv=S1.stadium_img('final',''); cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,8)),.55); return cv
SC['watcher']=s_watcher
def s_cramp(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=SideCam(K=4200,hor=250,kind='night'); z=C.z(2)
    if p<.45:
        x=T*9; cv=C.draw(x,vpx=6); put(cv,'M',runname('side',T*2.3),W*.5,C.y(z),C.K/z/NAT,ghost=1,gdx=12)
    else:
        cv=C.draw(20); h=put(cv,'M','handsknees_side',W*.5,C.y(z),C.K/z/NAT)
        d=ImageDraw.Draw(cv,'RGBA'); pul=abs(math.sin(T*8))
        sc=C.K/z/NAT; d.ellipse([h[0]-.55*NAT*sc,h[1]+.55*NAT*sc,h[0]-.2*NAT*sc,h[1]+.85*NAT*sc],fill=(255,0,0,int(90+120*pul)))
        k=eob((p-.45)/.15); tracked(cv,(W*.3,300),'PULL!',F('Anton',int(220*k)+1),(255,60,60),stroke=10,rot=-8)
        if p<.5: return impact(cv)
    cv=Image.blend(cv,Image.new('RGB',(W,H),(5,8,20)),.3); return shake(cv,T,8 if .45<p<.6 else 2)
SC['cramp']=s_cramp
def s_sitalone(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=SideCam(K=1500,hor=200,camh=3.2,kind='night'); cv=C.draw(10)
    cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,6)),.5); z=C.z(4); put(cv,'M','sitdown_side',W*.5,C.y(z),C.K/z/NAT)
    fl=.8 if hsh(int(T*6))>.15 else .3
    L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(W*.5-40,0),(W*.5+40,0),(W*.5+360,H),(W*.5-360,H)],fill=int(70*fl)); L=L.filter(ImageFilter.GaussianBlur(20))
    cv.paste(Image.new('RGB',(W,H),(255,245,220)),(0,0),L)
    return zoom(cv,1+.2*eio(p),W/2,C.y(z)-120)
SC['sitalone']=s_sitalone
def s_countdown(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=bg('red').copy(); stripes(cv,(0,0,0),40,t=T*3)
    n=max(1,7-int(p*7.5)); k=(p*7.5)%1
    d=ImageDraw.Draw(cv); d.rectangle([W/2-330,180,W/2+330,880],fill=(250,248,240),outline=(20,20,26),width=10); d.rectangle([W/2-330,180,W/2+330,330],fill=(200,30,40))
    d.text((W/2,255),'DAYS LEFT',font=F('Anton',90),fill=(255,255,255),anchor='mm')
    tracked(cv,(W/2,600),str(n),F('Anton',int(420*(1+.15*(1-eo(k))))),(20,20,26),stroke=0,shadow=False)
    tracked(cv,(W/2,970),'COUNTY FINAL',F('Anton',90),(255,255,255),stroke=6)
    return shake(cv,T,3*(1-eo(k)))
SC['countdown']=s_countdown
def s_intro2(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=bg('orange').copy(); stripes(cv,(255,255,255),26,t=T)
    sc=lerp(1.2,1.65,eio(p)); put(cv,'M',wname('front',T*1.05),W*.33,H*1.0+20+lerp(-60,0,eio(p)),sc)
    tracked(cv,(W*.66,240),'MICAH CARTER',F('Anton',150),(255,255,255),stroke=8)
    for i,(a,b) in enumerate([('GRADE','FRESHMAN'),('HEIGHT','5\'4"'),('EXPERIENCE','NONE')]):
        k=eob((u-.4-i*.7)/.4)
        if k>0: label(cv,f'{a}: {b}',int(lerp(W+300,W*.53,k)),420+i*130,col=(20,20,26) if i<2 else CR,size=70)
    return cv
SC['intro']=s_intro2
def s_pass2(s,u,dur,ctx):
    p=P(u,dur); T=ctx['t']; C=SideCam(K=3600,hor=260,kind='day'); cv=C.draw(10)
    put(cv,'M','handsknees_side',W*.55,C.y(11),C.K/11/NAT,flip=True)
    x=lerp(W*.05,W*.95,p); put(cv,'D',wname('side',T*1.0),x,C.y(8.5),C.K/8.5/NAT)
    return Image.blend(cv,bg('dusk'),.15)
SC['pass']=s_pass2
def s_gossip2(s,u,dur,ctx):
    T=ctx['t']; n=s['n']
    if n==0:
        cv=bg('dark').copy(); d=ImageDraw.Draw(cv); px,py,pw=W//2-380,40,760
        d.rounded_rectangle([px,py,px+pw,H+60],60,fill=(240,240,244)); d.rectangle([px,py+40,px+pw,py+150],fill=(30,34,44))
        d.text((px+pw/2,py+95),'FRESHMAN TRACK (24)',font=F('Anton',50),fill=(255,255,255),anchor='mm')
        msgs=[('Jay','did yall see lane 7 lol'),('Tre','he was winning for like 2 seconds'),('Kev','bro should go back to football'),('Jay','oh wait they cut him lmaooo'),('Tre','12.4 is crazy')]
        for i,(a,b) in enumerate(msgs):
            if u<.3+i*.55: break
            y=py+210+i*150; k=eob((u-.3-i*.55)/.25); w=int(620*k)
            d.rounded_rectangle([px+30,y,px+30+w,y+110],30,fill=(210,214,224))
            if k>.8: d.text((px+60,y+30),a,font=F('Anton',34),fill=(200,60,60),anchor='lm'); d.text((px+60,y+75),b,font=F('RussoOne',34),fill=(20,20,26),anchor='lm')
        return vignette(cv,1.2)
    cv=SideCam(K=2000,hor=380,kind='day').draw(40).filter(ImageFilter.GaussianBlur(4))
    for i,(cw,x) in enumerate([('R3',W*.2),('D',W*.5),('R4',W*.8)]):
        put(cv,cw,'stand_f3q' if cw!='D' else 'cross_f3q',x,1150,1.5,flip=i==2)
    Q=['BRO THAT FRESHMAN RAN 10.7','DAMON YOU GOOD?','HE\'S COMING FOR YOU']
    for i,q in enumerate(Q):
        if u>.2+i*.8: bubble(cv,q,[W*.22,W*.78,W*.3][i],[300,260,620][i],w=600)
    return cv
SC['gossip']=s_gossip2
def s_times2(s,u,dur,ctx):
    p=P(u,dur); cv=bg('dark').copy(); d=ImageDraw.Draw(cv)
    T=[('1',12.4),('2',12.1),('3',11.9),('5',11.5),('6',11.1),('7',10.7)]+([('FINAL',10.31)] if s.get('final') else [])
    X=lambda i:260+i*(1400/(len(T)-1)); Y=lambda v:220+(v-10.2)/(12.6-10.2)*700
    d.line([(200,Y(10.5)),(1750,Y(10.5))],fill=CR,width=6); d.text((1760,Y(10.5)-10),'DAMON 10.50',font=F('Anton',44),fill=CR,anchor='rb')
    n=int(cl(p*1.6)*len(T))+1; pts=[(X(i),Y(v)) for i,(m,v) in enumerate(T[:n])]
    if len(pts)>1: d.line(pts,fill=OR,width=10)
    for i,(x,y) in enumerate(pts):
        last=s.get('final') and i==len(T)-1; r=30 if last else 18
        d.ellipse([x-r,y-r,x+r,y+r],fill=(255,230,60) if last else OR); d.text((x,y-60),f'{T[i][1]}',font=F('Anton',80 if last else 56),fill=(255,230,60) if last else (255,255,255),anchor='mm')
        d.text((x,960),('MEET '+T[i][0]) if T[i][0]!='FINAL' else 'FINAL',font=F('Anton',40),fill=(200,200,210),anchor='mm')
    tracked(cv,(W/2,110),'12.4  TO  10.31' if s.get('final') else 'GETTING FASTER EVERY MEET',F('Anton',90),(255,255,255),stroke=6)
    return cv
SC['times']=s_times2
_meet=S1.s_meet
def s_meet2(s,u,dur,ctx):
    cv=_meet(s,u,dur,ctx); C=SideCam(K=2300,hor=300); speedlines(cv,ctx['t'],.5)
    return shake(cv,ctx['t'],3*(1-cl(u/.5)))
SC['meet']=s_meet2
_shadow=S1.s_shadow
def s_shadow2(s,u,dur,ctx):
    if s.get('m')=='talk': return _shadow(s,u,dur,ctx)
    T=ctx['t']; p=P(u,dur); cv=S1.stadium_img('final','').filter(ImageFilter.GaussianBlur(7)); d=ImageDraw.Draw(cv)
    d.rectangle([0,760,W,H],fill=(120,40,30)); put(cv,'M','kneel_side',W*.4,1010,1.25)
    xd=lerp(W*1.15,W*.72,eo(p*1.3)); walking=p<.75
    L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(xd-60,1000),(xd+60,1000),(xd-700,1060),(xd-760,980)],fill=150); L=L.filter(ImageFilter.GaussianBlur(10))
    cv.paste(Image.new('RGB',(W,H),(30,10,10)),(0,0),L)
    put(cv,'D',wname('side',T*1.0) if walking else 'stand_side',xd,1005,1.45,flip=True)
    return vignette(cv,1.2)
SC['shadow']=s_shadow2
_gun=S1.s_gun
def s_gun2(s,u,dur,ctx):
    return zoom(_gun(s,u,dur,ctx),1+.1*eo(u/max(dur,.1)))
SC['gun']=s_gun2
