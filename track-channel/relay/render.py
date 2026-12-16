# "The Perfect 4x100" — Slider Academy long video, 1920x1080 @30, PIL motion graphics (relay look)
import json, math, os, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
W,H,FPS=1920,1080,30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
SC=json.load(open('scenes.json'))
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
assert len(sent)==len(SC),(len(sent),len(SC))
@functools.lru_cache(None)
def AN(s): return ImageFont.truetype('/root/.fonts/Anton.ttf',max(1,int(s)))
@functools.lru_cache(None)
def RU(s): return ImageFont.truetype('/root/.fonts/RussoOne.ttf',max(1,int(s)))
OR=(255,122,26); WHT=(245,245,245); BK=(9,11,20); GRY=(120,124,140); RED=(255,58,58); GRN=(60,220,120); GOLD=(255,197,49)
LC=[(64,160,255),(60,220,120),(255,197,49),(255,90,60)]
TRK=(150,58,44); TRK2=(118,44,34); NAVY=(20,24,40); PANEL=(28,32,52)
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eb(x):
    x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,k): return a+(b-a)*k
def mix(c1,c2,k): return tuple(int(lerp(a,b,k)) for a,b in zip(c1,c2))
def txt(d,xy,s,f,fill,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def fit(d,s,font_fn,size,maxw):
    while size>20 and d.textlength(s,font=font_fn(size))>maxw: size-=4
    return font_fn(size)
def check(d,x,y,s,col=GRN,w=10): d.line([(x-s*.5,y),(x-s*.15,y+s*.38),(x+s*.55,y-s*.45)],fill=col,width=w,joint='curve')
def cross(d,x,y,s,col=RED,w=12):
    d.line([(x-s/2,y-s/2),(x+s/2,y+s/2)],fill=col,width=w); d.line([(x-s/2,y+s/2),(x+s/2,y-s/2)],fill=col,width=w)
# ---- scene table
SCN=[]
for e,s in zip(sent,SC):
    if s['scene'] is not None: SCN.append([e['t0']-0.15,s['scene']])
for i in range(len(SCN)): SCN[i].append(SCN[i+1][0] if i+1<len(SCN) else DUR)
PN={'LEG1':'LEG 1 · THE STARTER','LEG2':'LEG 2 · THE STRAIGHT','LEG3':'LEG 3 · THE CURVE','LEG4':'LEG 4 · THE ANCHOR','ZONE':'THE HANDOFF',
    'ARM':'ARM BACK','RELEASE':'THE RELEASE','MISTAKES':'WHY YOU LOSE','CHEM':'CHEMISTRY'}
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-0.8<=t: p=e['part']
    return p
# ---- background
def make_bg():
    a=np.zeros((H,W,3),np.float32); yy,xx=np.mgrid[0:H,0:W]
    base=np.array(BK,np.float32); a[:]=base
    g=np.exp(-(((xx-960)/1000)**2+((yy-420)/560)**2)); a+=g[...,None]*np.array([14,18,34],np.float32)
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for k in range(-9,10):
        d.line([(960+k*30,640),(960+k*330,H)],fill=(24,28,46),width=3)
    for j,y in enumerate((700,790,920)): d.line([(0,y),(W,y)],fill=(18,22,36),width=2)
    return im
BG=make_bg()
# ---- stick runner (side view, runs right). angles from straight down; returns hand points
def fig(d,x,yg,h,ph,col,armback=0.0,reach=0.0,look=0,wave=0.0,w=None):
    w=w or max(4,int(h*0.05)); hip=(x,yg-h*0.5); sh=(x+h*0.07,yg-h*0.82)
    def P(o,a,l): return (o[0]+math.sin(a)*l,o[1]+math.cos(a)*l)
    for s in (0,math.pi):
        th=0.75*math.sin(ph+s); kn=P(hip,th,h*0.26); sa=th-0.25-0.9*max(0,math.sin(ph+s+1.2)); ft=P(kn,sa,h*0.26)
        d.line([hip,kn,ft],fill=col,width=w,joint='curve')
    d.line([hip,sh],fill=col,width=int(w*1.2))
    ua1=0.8*math.sin(ph+math.pi); ua1=lerp(ua1,1.25,reach); e1=P(sh,ua1,h*0.17); f1=P(e1,lerp(ua1+1.3,ua1,reach),h*0.16)
    ua2=0.8*math.sin(ph); ab=-1.25+wave; ua2=lerp(ua2,ab,armback); e2=P(sh,ua2,h*0.17); f2=P(e2,lerp(ua2+1.3,ab,armback),h*0.16)
    d.line([sh,e2,f2],fill=col,width=w,joint='curve'); d.line([sh,e1,f1],fill=col,width=w,joint='curve')
    r=h*0.085; hc=(sh[0]+h*0.03,sh[1]-r*1.25); d.ellipse((hc[0]-r,hc[1]-r,hc[0]+r,hc[1]+r),fill=col)
    ex=hc[0]+(-r*0.5 if look else r*0.5); d.ellipse((ex-r*0.18,hc[1]-r*0.3,ex+r*0.18,hc[1]+r*0.06),fill=BK)
    return {'front':f1,'back':f2,'head':hc}
def baton(d,p,s=1.0,col=OR):
    x,y=p; d.line([(x-14*s,y-30*s),(x+14*s,y+30*s)],fill=col,width=int(13*s))
# ---- generic scenes
def s_title(img,d,sc,u,dur,t):
    k=eb(u/0.35); a=sc['a']; b=sc.get('b','')
    ya=470 if b else 520
    f=fit(d,a,AN,150*k if not b else 130*k,1700); txt(d,(960+(1-eo(u/0.3))*-80,ya),a,f,WHT,sw=4,sf=BK)
    if sc.get('strike') and u>0.6:
        kk=eo((u-0.6)/0.3); tw=d.textlength(a,font=f); d.line([(960-tw/2-20,ya+5),(960-tw/2-20+(tw+40)*kk,ya-5)],fill=RED,width=16)
    if b:
        k2=eb((u-0.25)/0.35)
        if k2>0: txt(d,(960+(1-eo((u-0.25)/0.3))*80,640),b,fit(d,b,AN,100*k2,1700),OR,sw=4,sf=BK)
def s_word(img,d,sc,u,dur,t):
    k=eb(u/0.25); sh=(1-cl(u/0.5))*14*math.sin(u*90)
    txt(d,(960+sh,540),sc['w'],fit(d,sc['w'],AN,280*k,1750),OR,sw=8,sf=BK)
def s_roast(img,d,sc,u,dur,t):
    # tape strips
    for y,ang,dirn in ((300,-4,1),(780,3,-1)):
        L=Image.new('RGBA',(2600,110),(0,0,0,0)); dl=ImageDraw.Draw(L); dl.rectangle((0,0,2600,110),fill=RED+(255,))
        off=int((u*160*dirn)%300)
        for i in range(-2,12): dl.text((i*300+off,55),'ROAST ·',font=AN(64),fill=BK,anchor='lm')
        L=L.rotate(ang,expand=True,resample=Image.BICUBIC); k=eo(u/0.3)
        img.alpha_composite(L,(int(-340+(1-k)*-900*dirn),int(y-L.size[1]/2)))
    d=ImageDraw.Draw(img)
    if sc['a']:
        k=eb((u-0.1)/0.3)
        if k>0: txt(d,(960,470),sc['a'],fit(d,sc['a'],AN,90*k,1650),WHT,sw=4,sf=BK)
    k2=eb((u-0.35)/0.3); sh=(1-cl((u-0.35)/0.5))*16*math.sin(u*80)
    if k2>0: txt(d,(960+sh,600 if sc['a'] else 540),sc['b'],fit(d,sc['b'],AN,(130 if sc['a'] else 180)*k2,1700),OR,sw=6,sf=BK)
def s_stat(img,d,sc,u,dur,t):
    v=sc['v']; num=''.join(c for c in v if c.isdigit() or c=='.'); suf=v[len(num):]
    k=eo(u/1.0); val=float(num)*k; dec=len(num.split('.')[1]) if '.' in num else 0
    s=f'{val:.{dec}f}'+suf; txt(d,(960,430),s,AN(300),WHT,sw=6,sf=BK)
    if u>0.9:
        k2=eb((u-0.9)/0.3); txt(d,(960,640),sc['l'],fit(d,sc['l'],AN,90*k2,1700),OR,sw=4,sf=BK)
    if sc.get('s') and u>1.2: txt(d,(960,745),sc['s'],RU(40),GRY)
def s_dq(img,d,sc,u,dur,t):
    txt(d,(960,330),sc['a'],AN(110),WHT,sw=4,sf=BK)
    if u>0.3:
        k=eb((u-0.3)/0.25); L=Image.new('RGBA',(1500,300),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle((10,10,1490,290),30,outline=RED,width=18); dl.text((750,150),'DISQUALIFIED',font=AN(190),fill=RED,anchor='mm')
        L=L.resize((max(1,int(1500*(2-k))),max(1,int(300*(2-k))))).rotate(-6,expand=True,resample=Image.BICUBIC)
        sh=(1-cl((u-0.3)/0.4))*20*math.sin(u*70); img.alpha_composite(L,(int(960-L.size[0]/2+sh),int(560-L.size[1]/2)))
    d=ImageDraw.Draw(img)
    if u>0.8: txt(d,(960,800),sc['b'],RU(46),OR)
def s_num(img,d,sc,u,dur,t):
    k=eb(u/0.3); txt(d,(960,420),f"#{sc['n']}",AN(330*k),OR,sw=6,sf=BK)
    k2=eb((u-0.25)/0.3)
    if k2>0: txt(d,(960,700),sc['a'],fit(d,sc['a'],AN,120*k2,1700),WHT,sw=5,sf=BK)
def s_list(img,d,sc,u,dur,t):
    items=sc['items']; n=sc['n']; prev=n-1 if not sc.get('auto') else 0
    if sc.get('head'): txt(d,(960,200),sc['head'],RU(44),OR)
    y0=540-len(items)*58+40
    for i,it in enumerate(items):
        if i>=n: break
        if sc.get('auto'): k=eb((u-0.2-i*dur*0.8/len(items))/0.3)
        else: k=1 if i<prev else eb((u-0.05)/0.3)
        if k<=0: continue
        y=y0+i*116; cur=(i==n-1 and not sc.get('auto'))
        f=fit(d,it,AN,70,1100); tw=d.textlength(it,font=f)
        x0=960-tw/2-80; d.rounded_rectangle((x0,y-46,x0+(tw+160)*min(1,k),y+46),46,fill=OR if cur else PANEL)
        if k>0.6: d.text((960+40,y),it,font=f,fill=BK if cur else WHT,anchor='mm'); d.ellipse((x0+22,y-18,x0+58,y+18),fill=BK if cur else OR)
def s_check(img,d,sc,u,dur,t):
    txt(d,(960,190),'THE PERFECT 4x100',AN(80),WHT,sw=4,sf=BK)
    for i,it in enumerate(sc['items']):
        col=i//5; row=i%5; x=260+col*760; y=330+row*120
        done=i<sc['n']; new=(i==sc['n']-1)
        d.rounded_rectangle((x,y-48,x+700,y+48),20,fill=PANEL if not done else (40,46,74))
        d.rounded_rectangle((x+20,y-30,x+80,y+30),10,outline=OR,width=5)
        if done:
            k=eo(u/0.25) if new else 1
            if k>0.1: check(d,x+50,y,50*k,GRN,9)
        d.text((x+110,y),it,font=fit(d,it,AN,52,560),fill=WHT if done else GRY,anchor='lm')
def s_follow(img,d,sc,u,dur,t):
    k=eb(u/0.4); txt(d,(960,300),'DROP YOUR 4x1 TIME',AN(120*k),WHT,sw=5)
    k2=eb((u-0.6)/0.4)
    if k2>0: txt(d,(960,440),'AND WHICH LEG YOU RUN',RU(48*k2),OR)
    k3=eb((u-1.0)/0.4)
    if k3>0:
        f=AN(100*k3*(1+0.03*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((960-tw/2-60,640-80*k3,960+tw/2+60,640+80*k3),80,fill=OR); txt(d,(960,644),'FOLLOW SLIDER ACADEMY',f,BK)
# ---- relay specific
CX,CY,LS,R0,LW=960,560,720,170,17
def tp(s,lane=1):
    r=R0+LW*(lane-0.5); s%=400; xr=CX+LS/2; xl=CX-LS/2
    if s<100: a=math.pi/2-math.pi*s/100; return (xr+r*math.cos(a),CY+r*math.sin(a))
    if s<200: return (xr-LS*(s-100)/100,CY-r)
    if s<300: a=-math.pi/2-math.pi*(s-200)/100; return (xl+r*math.cos(a),CY+r*math.sin(a))
    return (xl+LS*(s-300)/100,CY+r)
def draw_oval(d,hl,u):
    ro=R0+LW*8
    d.rounded_rectangle((CX-LS/2-ro,CY-ro,CX+LS/2+ro,CY+ro),ro,fill=TRK)
    d.rounded_rectangle((CX-LS/2-R0,CY-R0,CX+LS/2+R0,CY+R0),R0,fill=(22,52,36))
    for i in range(0,9):
        r=R0+LW*i; d.rounded_rectangle((CX-LS/2-r,CY-r,CX+LS/2+r,CY+r),r,outline=(210,170,160),width=2)
    # exchange zones (-20..+10 around 100/200/300)
    for z in (100,200,300):
        for m in (z-20,z+10):
            a=tp(m,0.1); b=tp(m,8)
            d.line([a,b],fill=GOLD,width=4)
    for i in range(4):
        on=(hl==0 or hl==i+1); pts=[tp(i*100+k,1) for k in range(0,101,2)]
        d.line(pts,fill=LC[i] if on else mix(LC[i],TRK,0.6),width=14 if on else 6,joint='curve')
        mid=tp(i*100+50,9.3); lab=f'LEG {i+1}'
        d.text(mid,lab,font=AN(52 if on else 36),fill=LC[i] if on else GRY,anchor='mm',stroke_width=4,stroke_fill=BK)
    if hl==0: s=400*((u/7.0)%1)
    else: s=(hl-1)*100+100*eio(((u-0.3)/2.6)%1.15)
    p=tp(min(s,399.9),1); leg=int(min(s,399.9)//100)
    d.ellipse((p[0]-20,p[1]-20,p[0]+20,p[1]+20),fill=WHT,outline=LC[leg],width=6)
    txt(d,(1700,980-100),'',RU(10),WHT)
def s_oval(img,d,sc,u,dur,t):
    draw_oval(d,sc['hl'],u)
    if sc['hl']==0: txt(d,(CX,CY),'4 x 100',AN(110),WHT,sw=4,sf=BK)
    else: txt(d,(CX,CY),f"LEG {sc['hl']}",AN(120*eb(u/0.4)),LC[sc['hl']-1],sw=5,sf=BK)
def s_profile(img,d,sc,u,dur,t):
    i=sc['leg']-1; c=LC[i]; k=eb(u/0.35)
    d.rounded_rectangle((140,220,760,860),40,fill=PANEL)
    d.ellipse((450-190*k,300,450+190*k,300+380*k),fill=c)
    txt(d,(450,300+190*k),str(sc['leg']),AN(260*k),BK)
    txt(d,(450,760),'LEG '+str(sc['leg']),AN(70),WHT); txt(d,(450,820),sc['name'],RU(34),c)
    for j,(nm,v) in enumerate(sc['tr']):
        y=300+j*140; kk=eo((u-0.3-j*0.2)/0.6)
        d.text((880,y),nm,font=AN(48),fill=WHT,anchor='lm')
        d.rounded_rectangle((880,y+40,1780,y+80),20,fill=(40,44,66))
        if kk>0: d.rounded_rectangle((880,y+40,880+max(40,900*v/100*kk),y+80),20,fill=RED if nm=='EGO' else c)
        if kk>0.9: d.text((1780,y),str(v) if nm!='EGO' else 'LOW',font=AN(48),fill=c if nm!='EGO' else RED,anchor='rm')
def s_hands(img,d,sc,u,dur,t):
    H_=['RIGHT','LEFT','RIGHT','LEFT']
    txt(d,(960,200),'WHICH HAND HOLDS THE BATON',AN(70),WHT,sw=4,sf=BK)
    for i in range(4):
        x=300+i*440; k=eb((u-i*0.12)/0.35)
        if k<=0: continue
        on=(sc['hl']<0 or i in (sc['hl'],sc['hl']+1)); c=LC[i] if on else mix(LC[i],BK,0.6)
        wr=sc.get('wrong') and i==1
        d.rounded_rectangle((x-170,330,x+170,330+400*k),30,fill=PANEL,outline=c,width=6)
        if k>0.8:
            txt(d,(x,390),f'LEG {i+1}',AN(56),c)
            letter=H_[i][0] if not (wr and u>1.2) else 'R?'
            txt(d,(x,540),letter,AN(200),RED if wr and u>1.2 else c,sw=4,sf=BK)
            txt(d,(x,680),H_[i]+' HAND',RU(30),WHT if on else GRY)
        if i<3 and k>0.9:
            on2=(sc['hl']<0 or sc['hl']==i); ax=x+190
            d.line([(ax,530),(ax+58,530)],fill=OR if on2 else GRY,width=10); d.polygon([(ax+58,510),(ax+82,530),(ax+58,550)],fill=OR if on2 else GRY)
    if sc.get('wrong') and u>1.2:
        k=eo((u-1.2)/1.0); x=520+k*400; y=330-math.sin(k*math.pi)*200+k*500
        L=Image.new('RGBA',(120,120),(0,0,0,0)); dl=ImageDraw.Draw(L); dl.line([(30,20),(90,100)],fill=OR,width=16)
        L=L.rotate(k*720,resample=Image.BICUBIC); img.alpha_composite(L,(int(x-60),int(y-60))); d=ImageDraw.Draw(img)
        txt(d,(960,830),'SWITCHING HANDS = STICK ON THE GROUND',AN(60),RED,sw=4,sf=BK)
    elif sc['hl']>=0 and u>1.0:
        i=sc['hl']; txt(d,(960,830),f'LEG {i+1}: {H_[i]} HAND  >  LEG {i+2}: {H_[i+1]} HAND',AN(56),OR,sw=4,sf=BK)
def s_carry(img,d,sc,u,dur,t):
    txt(d,(960,200),'MAX DISTANCE WITH THE BATON',AN(72),WHT,sw=4,sf=BK)
    V=[110,130,130,120]
    for i,v in enumerate(V):
        y=330+i*130; k=eo((u-0.2-i*0.15)/0.7); on=(sc['hl']==i+1 or (sc['hl']==2 and i==2))
        c=LC[i] if on else mix(LC[i],BK,0.55)
        d.text((330,y),f'LEG {i+1}',font=AN(60),fill=c,anchor='rm')
        x1=380+1300*v/130*k; d.rounded_rectangle((380,y-40,max(420,x1),y+40),20,fill=c)
        if k>0.9: d.text((x1-20,y),f'{v}M',font=AN(56),fill=BK,anchor='rm')
    if u>1.4: txt(d,(960,880),'30M ZONES = LEGS 2 + 3 CAN CARRY UP TO ~130M',RU(36),OR)
# zone (side view)
ZX=lambda m:520+m*34
def po_rel(q): q=max(0,q); return 10*(q-1.1*(1-math.exp(-q/1.1)))
def runner_sim(mode,tau):
    early=mode in ('early','dq'); vi=9.5 if early else 10.6
    if early: tgo=0.0; D=None; pi0=-16
    else:
        tgt={'good':22,'line':29,'late':0.6}.get(mode,22)
        q=0.0
        while po_rel(q)<tgt: q+=0.005
        D=vi*q-tgt+1.6; pi0=-D-vi*0.5; tgo=0.5
    po_at=lambda tt: po_rel(tt-tgo)
    tex=None; tt=tgo
    if not early:
        while tt<10:
            if pi0+vi*tt+1.6>=po_at(tt): tex=tt; break
            tt+=0.005
    st='run'; frz=None
    if mode=='late': frz=tex; st='crash'
    if early:
        q=0.0
        while po_rel(q)<31: q+=0.005
        frz=q; st='out'
    tau=max(0,tau)
    if frz is not None and tau>frz: tau=frz; fin=st
    else: fin='done' if tex is not None and tau>tex else 'run'
    pi=pi0+vi*tau
    if tex is not None and tau>tex and st=='run':
        dt=tau-tex; pi=pi0+vi*tex+vi*(dt-0.35*min(dt,2.5)**2/2.5*1.2)
    po=po_at(tau); held='out' if (tex is not None and tau>tex and st=='run') else 'in'
    return dict(pi=pi,po=po,go=tau>tgo,tex=tex,held=held,fin=fin,gap=po-pi,xpt=po_at(tex) if tex else None,D=D if D else 99,pi0=pi0)
def draw_lane(d,mark=None,endcol=WHT,lab=True):
    d.rectangle((0,640,W,800),fill=TRK); d.line([(0,640),(W,640)],fill=WHT,width=5); d.line([(0,800),(W,800)],fill=WHT,width=5)
    d.rectangle((ZX(0),642,ZX(30),798),fill=(176,86,52))
    d.line([(ZX(0),600),(ZX(0),800)],fill=WHT,width=8); d.line([(ZX(30),600),(ZX(30),800)],fill=endcol,width=8)
    if lab:
        d.line([(ZX(0),830),(ZX(30),830)],fill=GOLD,width=4)
        for x in (ZX(0),ZX(30)): d.line([(x,815),(x,845)],fill=GOLD,width=4)
        txt(d,((ZX(0)+ZX(30))/2,880),'30M EXCHANGE ZONE',AN(44),GOLD,sw=3,sf=BK)
    if mark is not None:
        x=ZX(-mark); d.rectangle((x-12,760,x+12,800),fill=GOLD); txt(d,(x,600),'GO MARK',AN(44),GOLD,sw=3,sf=BK); d.line([(x,625),(x,760)],fill=GOLD,width=3)
def s_zone(img,d,sc,u,dur,t):
    m=sc['m']
    if m in ('setup','mark'):
        draw_lane(d,mark=10.4 if m=='mark' else None)
        fig(d,ZX(1),780,200,0.3,LC[1])
        if m=='mark':
            fig(d,ZX(-12),780,200,u*14,LC[0]); txt(d,(ZX(-12),500),'INCOMING',RU(30),LC[0]); txt(d,(ZX(1),500-40),'OUTGOING',RU(30),LC[1])
            k=eo((u-0.6)/0.6); d.line([(ZX(-10.4),910),(ZX(-10.4)+(ZX(1)-ZX(-10.4))*k,910)],fill=WHT,width=4)
            if k>0.9: txt(d,((ZX(-10.4)+ZX(1))/2,940),'A SET DISTANCE YOU PRACTICE',RU(28),WHT)
        else:
            k=eo((u-0.3)/0.8); txt(d,(960,250),'THE BATON MUST BE PASSED',AN(64),WHT,sw=4,sf=BK);
            if k>0: txt(d,(960,340),'INSIDE THESE 30 METERS',AN(80*eb((u-0.3)/0.4)),OR,sw=4,sf=BK)
        return
    mk=10.4
    if m=='move':
        k=eio((u-0.5)/1.0); mk=10.4+1.6*k
        draw_lane(d,mark=mk); fig(d,ZX(1),780,200,0.3,LC[1])
        txt(d,(960,260),sc.get('lab',''),AN(90),WHT,sw=4,sf=BK)
        if u>0.8: txt(d,(960,380),'MOVE THE MARK',AN(80),OR,sw=4,sf=BK)
        x=ZX(-mk); d.line([(ZX(-10.4),730),(x,730)],fill=OR,width=6); d.polygon([(x,715),(x-20,730),(x,745)],fill=OR)
        return
    S=runner_sim(m,(u-0.3)*{'late':0.7,'dq':1.3,'early':1.0}.get(m,0.85))
    out=S['fin']=='out'; draw_lane(d,mark=S['D'] if S['D']<50 else None,endcol=RED if out or m in ('line','dq') else WHT)
    ph_i=u*15; ph_o=u*15 if S['go'] else 0.3
    gap=S['po']-S['pi']; call=S['held']=='in' and S['go'] and gap<3.2 and S['fin']=='run'
    a=fig(d,ZX(S['po']),780,200,ph_o,LC[1],armback=1.0 if (call or (S['held']=='in' and gap<2.2 and S['fin']=='run')) else 0.0)
    b=fig(d,ZX(S['pi']),780,200,ph_i if S['fin']=='run' else 1.0,LC[0],reach=1.0 if (S['held']=='in' and gap<2.6) else 0.0)
    baton(d,a['back'] if S['held']=='out' else b['front'],1.0)
    if call: d.rounded_rectangle((b['head'][0]+20,b['head'][1]-130,b['head'][0]+230,b['head'][1]-50),30,fill=WHT); txt(d,(b['head'][0]+125,b['head'][1]-90),'STICK!',AN(48),BK)
    if S['go'] and S['fin']=='run' and S['held']=='in' and gap>3.2 and m!='late': txt(d,(a['head'][0],a['head'][1]-80),'GO!',AN(50),GRN,sw=3,sf=BK)
    if sc.get('lab'): txt(d,(960,250),sc['lab'],AN(64),WHT,sw=4,sf=BK)
    if S['fin']=='done' and S['xpt'] is not None:
        x=ZX(S['xpt']); d.line([(x,600),(x,820)],fill=GRN if S['xpt']<=30 else RED,width=5)
        txt(d,(x,430),'HANDOFF AT %dM'%round(S['xpt']),AN(54),GRN,sw=3,sf=BK)
        if m=='line': txt(d,(960,330),'BATON INSIDE THE LINE = LEGAL   ·   1 INCH PAST = DQ',RU(34),WHT)
        elif m=='good': check(d,x+190,430,60)
    if out:
        cross(d,ZX(31)+60,470,90); txt(d,(ZX(30)-10,420),'OUT OF THE ZONE',AN(70),RED,sw=4,sf=BK)
        if m=='early': txt(d,(960,330),'LEFT TOO EARLY: THEY NEVER CATCH YOU',RU(36),WHT)
        if m=='dq': txt(d,(960,330),'NO PASS INSIDE THE ZONE = DISQUALIFIED',RU(36),RED)
    if S['fin']=='crash':
        x=(ZX(S['po'])+ZX(S['pi']))/2; pts=[(x+math.cos(k*math.pi/8)*(120 if k%2 else 60),560+math.sin(k*math.pi/8)*(120 if k%2 else 60)) for k in range(16)]
        d.polygon(pts,fill=RED); txt(d,(x,560),'CRASH',AN(56),WHT)
        txt(d,(960,330),'LEFT TOO LATE: THEY RUN INTO YOUR BACK',RU(36),WHT)
# arm back (close side view)
def s_arm(img,d,sc,u,dur,t):
    m=sc['m']; slow=m=='early'; spd=6 if slow else 16
    for k in range(-2,20):
        x=(k*140-(u*spd*60)%140); d.line([(x,860),(x+60,860)],fill=(60,64,90),width=8)
    d.line([(0,870),(W,870)],fill=(50,54,80),width=4)
    rx=1150; h=440; ab=0.0; wave=0.0; look=0
    if m in ('early','target','place','taxi'): ab=1.0
    if m=='taxi': wave=0.7*math.sin(u*14)
    if m=='call': ab=eio((u-1.4)/0.25)
    if m=='far': ab=eio((u-0.6)/0.25)
    if m=='near': ab=eio((u-0.9)/0.2)
    if m=='look': look=1
    r=fig(d,rx,860,h,u*(spd*0.9),LC[1],armback=ab,wave=wave,look=look,w=20)
    hb=r['back']
    if m=='early':
        txt(d,(960,220),'ARM BACK THE WHOLE TIME',AN(84),WHT,sw=4,sf=BK); txt(d,(960,320),'= SLOW + LOOKS SILLY',AN(70),RED,sw=4,sf=BK)
        d.rounded_rectangle((200,420,620,470),20,fill=(40,44,66)); d.rounded_rectangle((200,420,200+420*0.35,470),20,fill=RED); txt(d,(410,510),'SPEED',RU(30),GRY)
    elif m=='call' or m in ('far','near'):
        gap={'call':560,'far':900,'near':330}[m]; ix=rx-gap
        if ix>60: b=fig(d,ix,860,h*0.9,u*14,LC[0],reach=1.0 if m!='far' or u>2 else 0.0,w=18); baton(d,b['front'],1.4)
        tc={'call':1.2,'far':0.3,'near':0.7}[m]
        if u>tc and ix>60:
            kk=eb((u-tc)/0.25); hx,hy=b['head']; d.rounded_rectangle((hx+10,min(hy-200*kk,hy-71),hx+10+max(1,300*kk),hy-70),40,fill=WHT);
            if kk>0.7: txt(d,(hx+160,hy-135),'STICK!',AN(70),BK)
        if m=='call': txt(d,(960,200),'HEAR THE CALL = ARM BACK',AN(84),OR,sw=4,sf=BK)
        if m=='far':
            txt(d,(960,200),"CALLING FROM 15M AWAY",AN(84),WHT,sw=4,sf=BK)
            if u>0.8:
                secs=min(3.0,(u-0.8)*1.2); txt(d,(960,310),f'ARM BACK FOR {secs:.1f} SEC',AN(70),RED,sw=4,sf=BK)
            if u>2.2: cross(d,1640,300,110)
        if m=='near':
            txt(d,(960,200),'CALL 2 STEPS AWAY',AN(90),GRN,sw=4,sf=BK)
            if u>1.0: check(d,1600,230,110,GRN,16)
    elif m=='target':
        txt(d,(960,190),'HOLD A TARGET',AN(90),OR,sw=4,sf=BK)
        labs=['ARM STRAIGHT BACK','HAND STEADY','PALM OPEN','HIP HEIGHT']
        for i,lb in enumerate(labs):
            kk=eb((u-0.3-i*0.45)/0.3)
            if kk<=0: continue
            y=330+i*95; d.text((380,y),lb,font=AN(56*kk),fill=WHT,anchor='lm',stroke_width=3,stroke_fill=BK)
            d.line([(740,y),(hb[0]-30,hb[1])],fill=OR,width=3)
        d.ellipse((hb[0]-30,hb[1]-30,hb[0]+30,hb[1]+30),outline=GOLD,width=6)
    elif m=='place':
        k=eo((u-0.4)/0.8); p=(lerp(200,hb[0],k),lerp(hb[1]+40,hb[1],k)); baton(d,p,1.4)
        txt(d,(960,200),'STICK GOES RIGHT INTO THE HAND',AN(80),WHT,sw=4,sf=BK)
        if k>=1: check(d,hb[0]-140,hb[1]-160,100,GRN,14)
    elif m=='taxi':
        txt(d,(960,200),"NOT HAILING A TAXI",AN(100),RED,sw=4,sf=BK);
        if u>0.6: cross(d,hb[0]-100,hb[1]-150,120)
    elif m=='look':
        txt(d,(960,200),"DON'T LOOK BACK",AN(110),RED,sw=4,sf=BK)
        hx,hy=r['head']
        for j in range(3): d.arc((hx-120-j*30,hy-60-j*20,hx-20+j*0,hy+60+j*20),120,240,fill=WHT,width=5)
        if u>0.5: cross(d,hx-260,hy,110)
def s_sweep(img,d,sc,u,dur,t):
    for j,(nm,up) in enumerate((('UPSWEEP',1),('DOWNSWEEP',0))):
        x=560+j*800; k=eb((u-j*0.4)/0.35)
        if k<=0: continue
        d.rounded_rectangle((x-330,240,x+330,820),40,fill=PANEL)
        txt(d,(x,300),nm,AN(76*k),OR)
        # hand V
        hy=560
        if up: d.line([(x-90,hy-60),(x,hy+20),(x+90,hy-60)],fill=WHT,width=22,joint='curve')
        else: d.line([(x-90,hy+60),(x,hy-20),(x+90,hy+60)],fill=WHT,width=22,joint='curve')
        kk=eio(((u-0.6-j*0.4)%2.2)/1.2); by=lerp(760,hy-40,kk) if up else lerp(380,hy+40,kk)
        d.line([(x,by-70),(x,by+70)],fill=OR,width=24)
        txt(d,(x,780),'STICK COMES UP INTO THE HAND' if up else 'STICK PRESSED DOWN INTO THE PALM',RU(26),WHT)
    if u>1.4: txt(d,(960,910),"PICK ONE. PRACTICE IT UNTIL IT'S BORING.",AN(60),WHT,sw=4,sf=BK)
def s_release(img,d,sc,u,dur,t):
    if sc['m']=='grip':
        st=[0.4,2.6,5.4]; labs=['PUSH IT IN','FEEL THE SQUEEZE','THEN LET GO']
        for i,lb in enumerate(labs):
            on=u>st[i]; y=360+i*140
            d.rounded_rectangle((140,y-55,720,y+55),30,fill=OR if on else PANEL); d.text((190,y),f'{i+1}  {lb}',font=AN(60),fill=BK if on else GRY,anchor='lm')
        bx,by=1300,560; push=eo((u-st[0])/1.2)
        bx2=bx-200+200*push
        d.rounded_rectangle((bx2-28,by-180,bx2+28,by+180),20,fill=OR)
        # giver hand (from left, bottom) moves away after let go
        gone=eo((u-st[2])/1.0); gx=bx2-30-gone*420
        d.rounded_rectangle((gx-180,by+40,gx+40,by+150),50,fill=(200,160,130)); d.rounded_rectangle((gx-10,by+40,gx+40,by+150),20,fill=(220,180,150))
        # receiver hand (from right, top) closes
        grip=eo((u-st[1])/0.6); rx=bx2+30
        d.rounded_rectangle((rx,by-150,rx+260,by-30),50,fill=(170,120,90))
        fl=lerp(110,0,grip); d.rounded_rectangle((rx-70,by-150-fl,rx+20,by-30-fl),24,fill=(190,140,105))
        if grip>0.5 and u<st[2]+0.6:
            for k in range(3): d.arc((bx2-120-k*24,by-200-k*24,bx2+120+k*24,by+20+k*24),300,60,fill=GOLD,width=4)
        if u>st[2]+0.8: check(d,1650,330,110,GRN,16)
        txt(d,(960,210),"DON'T LET GO UNTIL YOU FEEL THE GRIP",AN(70),WHT,sw=4,sf=BK)
    else:
        bad=u<6.0; uu=u if bad else u-6.0
        txt(d,(960,200),'AFTER THE HANDOFF' if bad else 'STAY IN YOUR LANE',AN(80),RED if bad else GRN,sw=4,sf=BK)
        ys=[440,560,680]
        d.rectangle((0,380,W,740),fill=TRK)
        for y in (380,500,620,740): d.line([(0,y),(W,y)],fill=WHT,width=4)
        # our runner slows down in middle lane
        x=lerp(300,1050,eo(uu/2.5)); yy=560
        if bad: yy=560+min(1,max(0,(uu-1.0)/1.2))*120
        others=[(lerp(-200,2100,cl((uu-0.6)/3.5)),680)]
        for ox,oy in others: d.ellipse((ox-28,oy-28,ox+28,oy+28),fill=LC[3])
        d.ellipse((x-28,yy-28,x+28,yy+28),fill=LC[0])
        hit=bad and abs(others[0][0]-x)<70 and yy>640
        if bad and uu>2.0 and yy>640:
            pts=[(x+math.cos(k*math.pi/8)*(110 if k%2 else 55),620+math.sin(k*math.pi/8)*(110 if k%2 else 55)) for k in range(16)]
            if uu>2.2: d.polygon(pts,fill=RED); txt(d,(x,620),'WIPEOUT',AN(40),WHT)
            if uu>2.8: txt(d,(960,860),'DRIFTING INTO ANOTHER LANE CAN GET YOU DQ\'D',AN(54),RED,sw=4,sf=BK)
        if not bad and uu>1.0:
            txt(d,(960,860),'SLOW DOWN · STAY IN YOUR LANE · LET THE RACE GO BY',AN(54),GRN,sw=4,sf=BK)
def s_race(img,d,sc,u,dur,t):
    m=sc['m']; x0,x1=220,1700
    d.rectangle((0,330,W,830),fill=TRK)
    if m=='cooked': lanes=[('YOUR ANCHOR',OR),('LANE 3',LC[0]),('LANE 5',LC[1]),('LANE 6',LC[2])]
    elif m=='wake': lanes=[('FAST BUT SLEEPY',LC[3]),('REAL STARTER',LC[1])]
    else: lanes=[('PURE 100 GUY',LC[3]),('LEG 2 TYPE',LC[1])]
    n=len(lanes); lh=500/n
    for i in range(n+1): d.line([(0,330+i*lh),(W,330+i*lh)],fill=WHT,width=4)
    d.line([(x1,330),(x1,830)],fill=WHT,width=10)
    tot=100 if m!='die' else 130
    for mm in range(0,tot+1,20 if m!='die' else 30): xm=x0+(x1-x0)*mm/tot; txt(d,(xm,300),f'{mm}M',RU(26),GRY)
    T=max(0,u-0.2)*{'cooked':0.75,'wake':1.9,'die':3.5}[m]
    for i,(nm,c) in enumerate(lanes):
        y=330+lh*(i+0.5)
        if m=='wake':
            if i==0: v=lambda tt:(4*tt if tt<2.5 else 10+ (tt-2.5)*11.5) ; pos=(2*T*T if T<2.5 else 12.5+10*(T-2.5)+0.75*(T-2.5)**2)
            else: pos=10*(T-1.1*(1-math.exp(-T/1.1)))*1.05
            if i==0 and pos<40: txt(d,(x0+(x1-x0)*min(pos,tot)/tot,y-60),'Z z z',AN(40),WHT)
        elif m=='die':
            if i==0: pos=12*T if T<80/12 else 80+2.0*(T-80/12)
            else: pos=10.5*T
        else:
            if i==0: pos=4+8.6*T
            else: pos=7.8*T+(T>3.5)*(T-3.5)**2*1.6+[0,0.4,0.8][i-1]
        pos=min(pos,tot); x=x0+(x1-x0)*pos/tot
        d.ellipse((x-26,y-26,x+26,y+26),fill=c); d.text((40,y),nm,font=AN(34),fill=c,anchor='lm',stroke_width=3,stroke_fill=BK)
        if i==0 and m=='cooked' and 4+8.6*T<90 and T>0.5: baton(d,(x+30,y),0.8)
    if m=='wake' and T>3.2: txt(d,(960,900),'"WAKES UP AT 40 METERS"',AN(60),RED,sw=4,sf=BK)
    if m=='die' and T>7: txt(d,(960,900),'DIES AT 80M = NOT A LEG 2',AN(60),RED,sw=4,sf=BK)
    if m=='cooked':
        if T<6.3: txt(d,(960,230),'YOUR TEAM IS LEADING...',AN(70),WHT,sw=4,sf=BK)
        else: txt(d,(960,230),'COOKED.',AN(110*eb((T-6.3)/0.3)),RED,sw=5,sf=BK)
def s_versus(img,d,sc,u,dur,t):
    rows=[('4 FAST · NEVER PRACTICE',LC[3],1),('4 SLOWER · PRACTICE DAILY',LC[1],0)]
    x0,x1=200,1720; d.line([(x1,300),(x1,760)],fill=WHT,width=8)
    for i,(nm,c,bad) in enumerate(rows):
        y=380+i*260; d.text((x0,y-70),nm,font=AN(56),fill=c,anchor='lm',stroke_width=3,stroke_fill=BK)
        d.rounded_rectangle((x0,y-30,x1,y+30),30,fill=(40,44,66))
        T=max(0,u-0.4)
        if bad:
            pos=0; tt=T; sp=118
            for z in (100,200,300):
                need=(z/400*1)  # stall around exchanges
            prog=T*sp; stalls=[(100,0.7),(200,0.9),(300,0.8)]
            pos=prog;
            for z,st in stalls:
                if pos>z: pos=max(z,pos-st*sp)
        else: pos=T*104
        pos=min(400,pos); x=x0+(x1-x0)*pos/400
        d.rounded_rectangle((x0,y-30,max(x0+60,x),y+30),30,fill=c)
        if bad:
            for z,st in ((100,0),(200,0),(300,0)):
                if prog>z and prog-z<sp*0.8: txt(d,(x0+(x1-x0)*z/400,y-110),'FUMBLE',AN(44),RED,sw=3,sf=BK)
        if pos>=400 and not bad: txt(d,(x1-120,y+80),'WINS',AN(60),GRN,sw=3,sf=BK)
def s_none(img,d,sc,u,dur,t): pass
F={'title':s_title,'word':s_word,'roast':s_roast,'stat':s_stat,'dq':s_dq,'num':s_num,'list':s_list,'check':s_check,'follow':s_follow,
   'oval':s_oval,'profile':s_profile,'hands':s_hands,'carry':s_carry,'zone':s_zone,'arm':s_arm,'sweep':s_sweep,'release':s_release,'race':s_race,'versus':s_versus}
# ---- captions
CH=[]
for e,s in zip(sent,SC):
    w=s['cap'].split(); n=len(w); g=[]; i=0
    while i<n:
        k=4 if n-i!=5 else 5
        g.append(w[i:i+k]); i+=k
    tot=sum(len(' '.join(x)) for x in g); t=e['t0']
    for x in g:
        dt=(e['t1']-e['t0'])*len(' '.join(x))/tot; CH.append((t,t+dt,' '.join(x).upper()))
        t+=dt
KEYW={'TRASH','ANCHOR','HANDOFF','ZONE','BATON','STICK','CHEMISTRY','DISQUALIFIED','GOLD','CURVE','STARTER','DOG','CALL','SLIDER','ACADEMY','GRIP','PRACTICE','STRAIGHT','TEAMMATES','RECORD'}
def caption(img,t):
    for a,b,s in CH:
        if a<=t<b:
            d=ImageDraw.Draw(img); k=eo((t-a)/0.1); f=AN(64*(0.9+0.1*k)); words=s.split()
            tw=sum(d.textlength(x+' ',font=f) for x in words)-d.textlength(' ',font=f); x=960-tw/2
            d.rounded_rectangle((x-30,985-48,x+tw+30,985+48),20,fill=(0,0,0,170))
            for wd in words:
                c=OR if (any(ch.isdigit() for ch in wd) or wd.strip('.,!?"\':') in KEYW) else WHT
                d.text((x,985),wd,font=f,fill=c,anchor='lm',stroke_width=4,stroke_fill=(0,0,0)); x+=d.textlength(wd+' ',font=f)
            return
def topbar(img,t):
    d=ImageDraw.Draw(img)
    d.text((40,50),'SLIDER',font=AN(46),fill=WHT,anchor='lm'); d.text((42,88),'ACADEMY',font=RU(19),fill=OR,anchor='lm')
    p=PN.get(part_at(t),'')
    if p: d.text((W-40,60),p,font=RU(24),fill=WHT,anchor='rm')
    # relay progress bar: 4 legs, baton = how far through the video
    x0,x1,y=560,1360,62; seg=(x1-x0)/4; fr=t/DUR
    for i in range(4):
        a=x0+i*seg+4; b=x0+(i+1)*seg-4
        d.rounded_rectangle((a,y-9,b,y+9),9,fill=mix(LC[i],BK,0.7))
        fa=cl((fr*4-i));
        if fa>0: d.rounded_rectangle((a,y-9,a+max(18,(b-a)*fa),y+9),9,fill=LC[i])
    bx=x0+(x1-x0)*fr; d.line([(bx-10,y-22),(bx+10,y+22)],fill=WHT,width=10)
def card(img,t):
    for c in cards:
        u=(t-c['t'])/1.1
        if 0<=u<1:
            L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
            for i in range(4):
                if u<0.75: k=eio((u-i*0.05)/0.22); x0=0; x1=W*k
                else: k=eio((u-0.75-i*0.03)/0.2); x0=W*k; x1=W
                if x1>x0: dl.rectangle((x0,i*H/4,x1,(i+1)*H/4),fill=LC[i]+(255,))
            img.alpha_composite(L); d=ImageDraw.Draw(img)
            if 0.22<u<0.82:
                k=eb((u-0.22)/0.25); a,b=c['card'].split(' · ')
                txt(d,(960,420),a,AN(110*k),WHT,sw=6,sf=BK); txt(d,(960,600),b,AN((180 if len(b)<14 else 130)*k),WHT,sw=8,sf=BK)
def frame(fi,save=True):
    t=fi/FPS; img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    cur=None
    for st,sc,en in SCN:
        if st<=t: cur=(st,sc,en)
    if cur:
        st,sc,en=cur; F[sc['t']](img,d,sc,t-st,en-st,t)
    topbar(img,t); caption(img,t); card(img,t)
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.3: a*=t/0.3
    if t>DUR-0.6: a*=cl((DUR-t)/0.6)
    out=a.clip(0,255).astype(np.uint8)
    if not save: return out
    Image.fromarray(out).save('fr/%05d.jpg'%fi,quality=90)
SEG=300
def seg(k):
    import subprocess
    fn='seg/s%03d.mp4'%k
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
    for fi in range(k*SEG,min(N,(k+1)*SEG)): p.stdin.write(frame(fi,False).tobytes())
    p.stdin.close(); p.wait(); return fn
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='video':
        os.makedirs('seg',exist_ok=True); ks=list(range((N+SEG-1)//SEG))
        with Pool(8) as P: fs=P.map(seg,ks,chunksize=1)
        open('seg/list.txt','w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in fs)); sys.exit()
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only,chunksize=16)
