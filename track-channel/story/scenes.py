# every scene of THE KID THEY CUT: fn(s,u,dur,ctx) -> RGB 1920x1080
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from functools import lru_cache
from eng import *
import eng, race as RC
from face import face
M_=lambda r:RC.get(r,'M'); D_=lambda r:RC.get(r,'D')
def rd(r,d):  # race time when Micah is at d
    M=M_(r); return M.time_at(min(d,99.99)) if d<100 else M.time_at(99.99)+(d-100)/9
def P(u,dur): return cl(u/max(dur,.01))
def label(cv,s,x=70,y=70,col=OR,size=64,anchor='lt'):
    tracked(cv,(x,y),s,F('Anton',size),(255,255,255),anchor=anchor,stroke=0,shadow=False) if False else None
    d=ImageDraw.Draw(cv); f=F('Anton',size); bb=d.textbbox((x,y),s,font=f,anchor=anchor)
    d.polygon([(bb[0]-26,bb[1]-12),(bb[2]+34,bb[1]-12),(bb[2]+14,bb[3]+12),(bb[0]-46,bb[3]+12)],fill=col)
    d.text((x,y),s,font=f,fill=(255,255,255),anchor=anchor)
def bubble(cv,s,x,y,w=620,col=(255,255,255),tc=(12,10,14),tail=(0,60)):
    d=ImageDraw.Draw(cv); f=F('RussoOne',40); lines=[]; cur=''
    for wd in s.split():
        if d.textlength(cur+' '+wd,font=f)>w-60 and cur: lines.append(cur); cur=wd
        else: cur=(cur+' '+wd).strip()
    lines.append(cur); h=len(lines)*52+40; x0,y0=x-w/2,y-h
    d.rounded_rectangle([x0,y0,x0+w,y0+h],28,fill=col,outline=(12,10,14),width=6)
    d.polygon([(x-30,y-4),(x+20,y-4),(x+tail[0],y+tail[1])],fill=col,outline=(12,10,14)); d.line([(x-26,y-4),(x+16,y-4)],fill=col,width=8)
    for i,l in enumerate(lines): d.text((x,y0+46+i*52),l,font=f,fill=tc,anchor='mm')
@lru_cache(16)
def bg(kind,seed=0):
    cv=grad(*{'dusk':((40,28,80),(255,130,70)),'night':((6,8,22),(36,40,80)),'day':((80,140,220),(240,210,170)),
              'red':((30,0,4),(200,20,30)),'orange':((60,20,0),(255,120,20)),'blue':((10,20,60),(60,110,200)),'dark':((8,8,12),(30,30,40)),
              'room':((8,12,30),(20,30,60)),'gold':((40,30,60),(255,190,90)),'gym':((20,20,24),(60,56,60)),'paper':((235,228,210),(215,205,185))}[kind]).copy()
    if kind in('red','orange','blue','gold','dusk'):
        d=ImageDraw.Draw(cv,'RGBA')
        for i in range(30):
            x=hsh(i+seed*50)*W; y=hsh(i*3+1+seed)*H; r=20+hsh(i*7+seed)*80
            d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,int(14+hsh(i*5)*22)))
        cv=cv.filter(ImageFilter.GaussianBlur(3))
    return cv
def stripes(cv,col=(255,255,255),a=30,sp=70,t=0):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); o=int(t*80)%sp
    for x in range(-H-sp,W+sp,sp): d.polygon([(x+o,0),(x+o+sp//2,0),(x+o+sp//2-H,H),(x+o-H,H)],fill=a)
    cv.paste(Image.new('RGB',(W,H),col),(0,0),L)
def helmet(cv,hx,hy,sc,col=(24,30,60),mask=(200,200,210)):
    d=ImageDraw.Draw(cv); r=.15*NAT*sc
    d.ellipse([hx-r,hy-r*.95,hx+r,hy+r*1.05],fill=col,outline=(8,8,12),width=max(2,int(r*.08)))
    d.line([(hx+r*.2,hy+r*.2),(hx+r*1.2,hy+r*.3)],fill=mask,width=max(2,int(r*.12))); d.line([(hx+r*.2,hy+r*.55),(hx+r*1.15,hy+r*.6)],fill=mask,width=max(2,int(r*.12)))
def cap(cv,hx,hy,sc,col=(40,40,46),face_right=True):
    d=ImageDraw.Draw(cv); r=.12*NAT*sc; s=1 if face_right else -1
    d.chord([hx-r,hy-r*1.1,hx+r,hy+r*.9],180,360,fill=col,outline=(8,8,10),width=3)
    d.polygon([(hx,hy-r*.1),(hx+s*r*1.7,hy-r*.05),(hx+s*r*1.6,hy+r*.18),(hx,hy+r*.12)],fill=col,outline=(8,8,10))
# ---------------- generic helpers ----------------
def face_scene(s,u,dur,ctx,who=None,ex=None,fx=None,x=None,scale=1.0):
    who=who or s['who']; ex=ex or s['ex']; fx=fx if fx is not None else s.get('fx','')
    t=ctx['t']; p=P(u,dur)
    if fx=='red': cv=bg('red').copy(); focus(cv,t,(0,0,0),r0=470,alpha=.9)
    elif fx=='lines': cv=Image.new('RGB',(W,H),(246,244,240)); focus(cv,t,(10,10,14),r0=430)
    elif fx=='rain': cv=bg('night').copy()
    else: cv=bg({'M':'orange','D':'red','C':'blue','T':'gold'}[who],seed=hash(ex)%5).copy(); stripes(cv,a=18,t=t)
    talk=ctx.get('talk',0) if ctx.get('spk')==who else 0
    f=face(who,ex,t,talk=talk,tilt=math.sin(t*1.3)*1.2)
    sc=(1.02+.06*eo(p))*scale; f=f.resize((int(1100*sc),int(1100*sc)),Image.BILINEAR)
    x=W//2 if x is None else x; bob=math.sin(t*2.2)*6
    cv.paste(f,(int(x-f.width/2),int(H-f.height*.93+bob)),f)
    if fx=='rain': rain(cv,t,1.)
    amp={'pain':9,'scream':16,'shock':4}.get(ex,0)
    if fx=='red': cv=chroma(cv,4)
    return shake(cv,t,amp)
def rain(cv,t,k=1.,n=240):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); f=int(t*FPS)
    for i in range(int(n*k)):
        x=hsh(i*1.3+f*.71)*W*1.2-100; y=hsh(i*2.1+f*.37)*H; d.line([(x,y),(x-18,y+70)],fill=110+int(hsh(i)*90),width=2)
    cv.paste(Image.new('RGB',(W,H),(200,215,240)),(0,0),L)
# ---------------- race camera shots ----------------
class LineCam:
    """head-on (front) or from-behind (back) telephoto down the lanes"""
    def __init__(s,back=False,K=2600,hor=330,camh=1.3,lc=4.5,kind='day'): s.back,s.K,s.hor,s.camh,s.lc,s.kind=back,K,hor,camh,lc,kind
    def pr(s,dist,lane):
        sg=1 if s.back else -1; return (W/2+sg*(lane-s.lc)*1.22*s.K/dist, s.hor+s.camh*s.K/dist)
    def draw(s,camd,blur=1):
        cv=grad(*SKY[s.kind]).copy(); st=crowd_strip(s.kind,blur=24 if blur else 4)
        band=st.crop((0,0,W,st.height)).resize((W,int(s.hor+40))); cv.paste(band,(0,-20)); cv=cv if not blur else cv
        d=ImageDraw.Draw(cv); d.rectangle([0,s.hor+10,W,H],fill=(52,90,48) if s.kind!='night' else (18,30,22))
        far,near=800,.9
        pts=[s.pr(far,.5),s.pr(far,8.5),s.pr(near,8.5),s.pr(near,.5)]; d.polygon(pts,fill=(168,56,34) if s.kind!='night' else (110,38,28))
        for b in range(0,9): d.line([s.pr(far,b+.5),s.pr(near,b+.5)],fill=(240,236,228),width=4)
        for k in range(0,41):
            m=k*2.5; dist=(camd-m) if not s.back else (m-camd)
            if .9<dist<150:
                a,b=s.pr(dist,.5),s.pr(dist,8.5); wd=max(1,int(s.K/dist*.02)) if k%4==0 else max(1,int(s.K/dist*.006))
                d.line([a,b],fill=(245,245,240) if m in(0,100) else (196,88,64),width=wd*(3 if m in (0,100) else 1))
        return cv
    def runners(s,cv,r,t,camd,setpose=False,only=None,cheat=0,stand=False):
        L=[]
        for q in RC.RACES[r]:
            if only and q.name not in only: continue
            p=0 if setpose or stand else q.pos(t); dist=(camd-p) if not s.back else (p-camd)+cheat
            if dist<.9: continue
            L.append((dist,q,p))
        heads={}
        for dist,q,p in sorted(L,key=lambda z:-z[0]):
            x,y=s.pr(dist,q.lane); sc=s.K/dist/NAT; ph=max(0,t-q.rt)*2.25+q.lane*.37
            view='back' if s.back else 'front'
            if setpose: nm='set_f3q' if not s.back else 'set_side'
            elif stand: nm='stand_front'
            else: nm=runname(view,ph,p<14 and not s.back and view=='front') if not (s.back and p<14) else runname('back',ph)
            if nm.startswith('drive_back'): nm=runname('back',ph)
            heads[q.name]=put(cv,q.cw,nm,x,y,sc,flip=setpose and not s.back and False)
        return heads
def s_race_side(s,u,dur,ctx):
    r=s['race']; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d); fol=RC.get(r,s.get('cam','M'))
    close=s.get('close'); C=SideCam(K=4300 if close else 3600,hor=300 if close else 320,kind='day' if r=='A' else 'night')
    gh=2 if s.get('fast') else 1
    cv,heads,_=race_side(r,t,fol.pos(t)+(.6 if close else 1.2),cam=C,ghost=gh)
    if s.get('fast'): speedlines(cv,ctx['t'],1.2,y0=0,y1=H)
    else: speedlines(cv,ctx['t'],.4)
    if 'M' in heads and not s.get('slow'):
        hx,hy=heads['M']; dd=ImageDraw.Draw(cv); dd.polygon([(hx-16,hy-90),(hx+16,hy-90),(hx,hy-62)],fill=OR)
    label(cv,f'{int(min(d,100))} M',70,60)
    if s.get('slow'): cv=Image.blend(cv,ImageOps.grayscale(cv).convert('RGB'),.25)
    return shake(cv,ctx['t'],3 if s.get('fast') else 1)
def s_race_front(s,u,dur,ctx):
    r=s['race']; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d); M=M_(r)
    C=LineCam(K=2500,hor=300,camh=1.25,lc=4.5,kind='day' if r=='A' else 'night'); camd=M.pos(t)+17
    cv=C.draw(camd); C.runners(cv,r,t,camd); cv=zoomblur(cv,.02,1)
    focus(cv,ctx['t'],(255,255,255),r0=520,alpha=.55,cy=320,n=70)
    label(cv,f'{int(d)} M',70,60)
    return shake(cv,ctx['t'],3)
def s_race_back(s,u,dur,ctx):
    r=s['race']; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d); M=M_(r)
    C=LineCam(back=True,K=2300,hor=320,camh=1.4,lc=M.lane-.6,kind='day' if r=='A' else 'night'); camd=M.pos(t)-4.2
    cv=C.draw(camd); C.runners(cv,r,t,camd); speedlines(cv,ctx['t'],.6)
    label(cv,f'{int(d)} M',70,60); return shake(cv,ctx['t'],2)
def s_race_top(s,u,dur,ctx):
    r=s['race']; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d)
    C=SideCam(K=1700,hor=170,camh=3.2,z0=10,kind='day' if r=='A' else 'night'); ld=max(q.pos(t) for q in RC.RACES[r])
    cv,heads,_=race_side(r,t,(ld+M_(r).pos(t))/2,cam=C,ghost=1)
    order=sorted(RC.RACES[r],key=lambda q:-q.pos(t)); dd=ImageDraw.Draw(cv)
    for i,q in enumerate(order):
        if q.name in heads:
            hx,hy=heads[q.name]; col=OR if q.name=='M' else CR if q.name=='D' else (230,230,230)
            dd.rounded_rectangle([hx-34,hy-96,hx+34,hy-44],10,fill=col); dd.text((hx,hy-70),str(i+1),font=F('Anton',40),fill=(12,10,14),anchor='mm')
    pm=[q.name for q in order].index('M')+1; label(cv,f'MICAH: {pm}{["ST","ND","RD"][pm-1] if pm<4 else "TH"}',W-70,60,col=OR,anchor='rt')
    label(cv,f'{int(d)} M',70,60,col=(40,40,50)); return cv
def s_pov(s,u,dur,ctx):
    r='F'; p=P(u,dur); d=lerp(s['d0'],s['d1'],p); t=rd(r,d); M=M_(r); T=ctx['t']
    ph=max(0,t-M.rt)*2.25; bob=math.sin(ph*2*math.pi*2)*14
    C=LineCam(back=True,K=1050,hor=470+bob,camh=1.65,lc=M.lane,kind='night'); camd=M.pos(t)-.05
    cv=C.draw(camd); dd=ImageDraw.Draw(cv)
    # finish gantry + clock
    fd=100-M.pos(t)
    if fd<40:
        x0,y0=C.pr(max(fd,1.),.2); x1,_=C.pr(max(fd,1.),8.8); hgt=3.2*C.K/max(fd,1.)
        dd.rectangle([x0-10,y0-hgt,x0+10,y0],fill=(30,30,36)); dd.rectangle([x1-10,y0-hgt,x1+10,y0],fill=(30,30,36)); dd.rectangle([x0,y0-hgt,x1,y0-hgt+max(6,hgt*.12)],fill=(20,20,26))
        dd.text(((x0+x1)/2,y0-hgt*.94),f'{max(0,t):05.2f}',font=F('Anton',max(10,int(hgt*.1))),fill=(255,190,40),anchor='mt')
    C.runners(cv,r,t,camd,only=[q.name for q in RC.RACES[r] if q.name!='M' and q.lane>=3],cheat=2.4)
    # arms
    for side in (-1,1):
        a=math.sin(ph*2*math.pi+(0 if side<0 else math.pi)); y=H+140-360*max(0,a); x=W/2+side*(470-90*max(0,a))
        if y<H+60:
            dd.polygon([(x-side*30,y+40),(x+side*260,H+220),(x+side*90,H+260),(x-side*120,y+80)],fill=(118,74,48),outline=(20,12,10))
            dd.ellipse([x-95,y-80,x+95,y+90],fill=(150,98,64),outline=(20,12,10),width=6)
            if side<0: dd.polygon([(x-40,y+70),(x+90,y+40),(x+120,y+110),(x-10,y+140)],fill=OR)
    cv=zoomblur(cv,.035 if not s.get('max') else .06,2)
    focus(cv,T,(255,255,255),r0=380,cy=int(470+bob),alpha=.7 if s.get('max') else .45,n=90)
    pulse=abs(math.sin(T*math.pi*2.4))**8
    cv=vignette(cv,1.6+.6*pulse,(90,0,0) if (s.get('max') or s.get('cold')) else (0,0,0))
    if s.get('max') or s.get('cold'): cv=Image.blend(cv,Image.new('RGB',(W,H),(160,0,0)),.12+.1*pulse)
    if s.get('flash')=='coach' and .2<p<.75:
        f=face('C','stern',T).resize((900,900)); f.putalpha(f.getchannel('A').point(lambda v:int(v*.35)))
        cv.paste(f,(W//2-450,80),f)
    if s.get('enter') and u<.5: cv=flash(cv,1-u/.5)
    cv=zoom(cv,1+.02*pulse); cv=chroma(cv,6 if s.get('max') else 2)
    return shake(cv,T,8 if s.get('max') else 4)
def s_blocks(s,u,dur,ctx):
    r=s['race']; T=ctx['t']; p=P(u,dur)
    C=LineCam(K=2100,hor=360,camh=.7,lc=lerp(2.5,6.5,p) if r=='A' else 4.5,kind='day' if r=='A' else 'night')
    cv=C.draw(9,blur=0); C.runners(cv,r,0,9,setpose=True)
    if s['ph']=='marks': cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,0)),.25)
    txt='ON YOUR MARKS' if s['ph']=='marks' else 'SET'
    tracked(cv,(W/2,160),txt,F('Anton',150 if s['ph']=='set' else 110),(255,255,255),stroke=8)
    cv=zoom(cv,1+.05*p); pulse=abs(math.sin(T*math.pi*1.6))**10
    return vignette(cv,1.2+pulse*.8)
def s_gun(s,u,dur,ctx):
    T=ctx['t']; cv=bg('day' if not s.get('big') else 'night').copy(); d=ImageDraw.Draw(cv)
    g=[(1180,520),(1500,520),(1500,470),(1560,470),(1560,560),(1440,560),(1420,700),(1330,700),(1340,580),(1180,580)]
    if u>.25: g=[(x+30,y-30) for x,y in g]
    d.polygon(g,fill=(20,20,24),outline=(0,0,0)); d.polygon([(1330,700),(1440,700),(1480,900),(1300,900)],fill=(120,80,56),outline=(10,8,8),width=5)
    if u>.25:
        k=(u-.25)/.75
        for i in range(8):
            r=60+k*260+i*24; x=1150-k*200-i*30; y=440-k*160+math.sin(i)*30
            d.ellipse([x-r/2,y-r/2,x+r/2,y+r/2],fill=(230,230,232))
        tracked(cv,(640,420),'BANG!',F('Anton',260),(255,210,40),stroke=12,rot=8)
        if u<.36: return impact(cv)
        if u<.45: cv=flash(cv,.6)
        cv=shake(cv,T,22*(1-k))
    return cv
def s_finish(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); r='F'
    d=lerp(96,100.05,eo(min(1,p/.55))) if p<.55 else 100.05
    t=rd(r,d); C=SideCam(K=5200,hor=250,kind='night')
    cv,heads,_=race_side(r,t,100.4,cam=C,ghost=1,only=['M','D','R4','R3'])
    if p>=.55:
        k=(p-.55)/.45
        if k<.06: return flash(cv,1)
        g=ImageOps.grayscale(cv).convert('RGB'); cv=Image.blend(cv,g,.7); dd=ImageDraw.Draw(cv)
        dd.line([(C.sx(100,C.z(1),100.4),0),(C.sx(100,C.z(1),100.4),H)],fill=(255,40,40),width=4)
        tracked(cv,(W/2,140),'TOO CLOSE TO CALL',F('Anton',110),(255,255,255),stroke=8)
    else: speedlines(cv,T,.8)
    return cv
def s_photo(s,u,dur,ctx):
    T=ctx['t']; r='F'; t=rd(r,100.05); C=SideCam(K=6400,hor=230,kind='night')
    cv,heads,_=race_side(r,t,100.0,cam=C,only=['M','D'])
    cv=ImageOps.grayscale(cv).convert('RGB'); dd=ImageDraw.Draw(cv); x=C.sx(100,C.z(4),100.0)
    dd.line([(x,0),(x,H)],fill=(255,40,40),width=5)
    for k in range(0,W,96): dd.line([(k,H-60),(k,H)],fill=(255,255,255),width=2)
    dd.rectangle([0,0,W,90],fill=(10,10,12)); dd.text((40,45),'PHOTO FINISH  ·  100M FINAL',font=F('Anton',54),fill=(255,190,40),anchor='lm')
    dd.text((W-40,45),'0'*0+('?' if int(T*2)%2 else ' '),font=F('Anton',70),fill=(255,255,255),anchor='rm')
    return zoom(cv,1+.25*eio(P(u,dur)),x,H*.55)
def s_board(s,u,dur,ctx):
    r=s['race']; cv=Image.new('RGB',(W,H),(6,6,8)); d=ImageDraw.Draw(cv); f=F('RussoOne',58)
    for y in range(0,H,8):
        for x in range(0,W,8): pass
    order=sorted(RC.RACES[r],key=lambda q:q.T)
    names={'M':'CARTER','D':'PRICE','R1':'WELLS','R2':'OKAFOR','R3':'BRYANT','R4':'NGUYEN','R5':'LOPEZ','R6':'HAYES'}
    d.rectangle([150,70,W-150,190],fill=(20,20,26)); d.text((W/2,130),'100M · FIRST MEET' if r=='A' else '100M · COUNTY FINAL',font=F('Anton',80),fill=(255,190,40),anchor='mm')
    n=int(P(u,dur)*30)+1
    for i,q in enumerate(order):
        if i>=n: break
        y=250+i*96; hi=q.name=='M'; col=OR if hi else (255,190,40)
        if hi and (r=='F' and int(ctx['t']*4)%2==0): d.rectangle([150,y-40,W-150,y+40],fill=(255,106,0)); col=(10,10,12)
        elif hi: d.rectangle([150,y-40,W-150,y+40],outline=OR,width=4)
        d.text((230,y),str(i+1),font=f,fill=col,anchor='mm'); d.text((330,y),names[q.name],font=f,fill=col,anchor='lm')
        d.text((W-250,y),f'{q.T:.2f}',font=f,fill=col,anchor='rm'); d.text((1000,y),f'LANE {q.lane}',font=f,fill=col,anchor='mm')
    m=np.array(cv); m[::4,:]=(m[::4,:]*.55).astype(np.uint8); m[:,::4]=(m[:,::4]*.55).astype(np.uint8)
    return Image.fromarray(m)
def s_gap(s,u,dur,ctx):
    r='A'; D=D_(r); t=D.time_at(99.99)+D.rt; M=M_(r); gm=100-M.pos(t)
    C=SideCam(K=1500,hor=200,camh=3,z0=10); cv,heads,_=race_side(r,t,93,cam=C)
    dd=ImageDraw.Draw(cv); x0=C.sx(M.pos(t),C.z(7),93); x1=C.sx(100,C.z(7),93); y=C.y(C.z(7))+30
    k=eo(P(u,dur)*2); xe=lerp(x0,x1,k)
    dd.line([(x0,y),(xe,y)],fill=(255,230,60),width=10); dd.polygon([(xe,y-24),(xe+34,y),(xe,y+24)],fill=(255,230,60))
    tracked(cv,((x0+x1)/2,y+80),f'{gm:.0f} METERS BEHIND',F('Anton',90),(255,230,60),stroke=7)
    return cv
def s_pass(s,u,dur,ctx):
    p=P(u,dur); C=SideCam(K=3600,hor=260,kind='day'); cv=C.draw(10)
    put(cv,'M','handsknees_side',W*.55,C.y(11),C.K/11/NAT,flip=True)
    x=lerp(W*.15,W*.95,eio(p)); put(cv,'D','stand_side',x,C.y(8.5)+math.sin(p*30)*4,C.K/8.5/NAT)
    return Image.blend(cv,bg('dusk'),.15)
# ---------------- story scenes ----------------
def s_card(s,u,dur,ctx):
    T=ctx['t']; cv=Image.new('RGB',(W,H),(8,6,10)); d=ImageDraw.Draw(cv); k=eo(u/.35)
    d.polygon([(-200+k*300,H),(W*.55*k,0),(W*.55*k+260,0),(60+k*300,H)],fill=OR)
    d.polygon([(W*.55*k+300,0),(W*.55*k+330,0),(110+k*300,H),(80+k*300,H)],fill=(255,255,255))
    tracked(cv,(W*.62,330),f'PART {s["n"]}',F('Anton',90),OR,stroke=0)
    x=lerp(W+400,W*.62,eo((u-.1)/.4)); tracked(cv,(x,520),s['top'],F('Anton',200),(255,255,255),stroke=8)
    x=lerp(-400,W*.62,eo((u-.25)/.4)); tracked(cv,(x,700),s['bot'],F('RussoOne',70),(255,200,150),stroke=4)
    if u<.1: cv=flash(cv,1-u/.1)
    return cv
def s_title(s,u,dur,ctx):
    T=ctx['t']; cv=bg('orange').copy(); focus(cv,T,(10,6,6),r0=520,rate=6)
    put(cv,'M','set_side',W*.5,H*.98,1.35)
    cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,0)),.35)
    k=eob(u/.6); s1=F('Anton',int(220*k)+1)
    tracked(cv,(W/2,330),'THE KID',s1,(255,255,255),stroke=10,rot=3)
    tracked(cv,(W/2,560),'THEY CUT',F('Anton',int(260*eob((u-.3)/.6))+1),OR,stroke=12,rot=-3)
    if u>1.2: tracked(cv,(W/2,800),'A SLIDER ACADEMY STORY',F('RussoOne',54),(255,255,255),stroke=4)
    if u<.12: return impact(cv)
    return shake(cv,T,6*(1-cl(u)))
def s_impact(s,u,dur,ctx):
    cv=Image.new('RGB',(W,H),(255,255,255)); focus(cv,ctx['t'],(0,0,0),r0=300,rate=30)
    put(cv,'M','run_f3q_03',W/2,H*1.05,1.6,tint=(0,0,0,100)); return cv if int(u*20)%2 else ImageOps.invert(cv)
def s_intro(s,u,dur,ctx):
    T=ctx['t']; cv=bg('orange').copy(); stripes(cv,(255,255,255),26,t=T)
    put(cv,'M','stand_f3q',W*.33,H*1.0+20,1.6)
    tracked(cv,(W*.66,240),'MICAH CARTER',F('Anton',150),(255,255,255),stroke=8)
    for i,(a,b) in enumerate([('AGE','15'),('HEIGHT','5\'4"'),('WEIGHT','120 LBS'),('STATUS','UNDERRATED')]):
        k=eob((u-.6-i*1.1)/.5)
        if k>0: label(cv,f'{a}: {b}',int(lerp(W+300,W*.53,k)),400+i*120,col=(20,20,26) if i<3 else CR,size=70)
    return cv
@lru_cache(4)
def field(kind):
    cv=bg(kind).copy(); d=ImageDraw.Draw(cv); hz=520
    d.rectangle([0,hz,W,H],fill=(40,96,46) if kind!='night' else (20,44,26))
    for i in range(12):
        z=1+i*.55; y=hz+(H-hz)*(1/z)**.0*0+hz*0; y=hz+340/z*1.6*(1 if i else 1); d.line([(0,y),(W,y)],fill=(230,230,220),width=max(2,int(8/z)))
    for x in (300,1620): d.line([(x,hz-260),(x,hz)],fill=(240,220,60),width=10)
    d.line([(300,hz-180),(1620,hz-180)],fill=(240,220,60),width=10)
    return cv
def s_football(s,u,dur,ctx):
    T=ctx['t']; m=s['m']; p=P(u,dur); cv=field('dusk').copy(); sil=(20,24,40,82)
    if m in('practice','run'):
        for i in range(6):
            x=((hsh(i)*W+T*(220+hsh(i+3)*200)*(1 if i%2 else -1))%(W+600))-300; y=600+hsh(i*7)*200; sc=.45+hsh(i*7)*.25
            h=put(cv,'R6',runname('side',T*2+i*.3),x,y,sc*1.2,flip=i%2==0,tint=sil); helmet(cv,h[0],h[1],sc*1.2)
        x=lerp(W*.1,W*.85,p); h=put(cv,'M',runname('side',T*2.4),x,930,.78,ghost=1,gdx=14); helmet(cv,h[0],h[1],.78,col=(255,106,0))
        if m=='run': ImageDraw.Draw(cv).ellipse([h[0]+10,h[1]+130,h[0]+70,h[1]+165],fill=(120,60,30),outline=(20,10,8),width=3)
    elif m=='forty':
        C=SideCam(K=2600,hor=380); x=lerp(W*.05,W*.9,eio(p)); h=put(cv,'M',runname('side',T*2.4),x,900,.95,ghost=2,gdx=18); helmet(cv,h[0],h[1],.95,col=(255,106,0))
        speedlines(cv,T,1.); label(cv,f'40 YD: {lerp(0,4.48,p):.2f}',W-70,70,anchor='rt',col=CR,size=80)
    elif m=='hit':
        k=cl(p/.45); x1=lerp(W*.1,W*.47,k); x2=lerp(W*.95,W*.6,k)
        h=put(cv,'R6',runname('side',T*2),x2,960,1.25,flip=True,tint=sil); helmet(cv,h[0],h[1],1.25)
        h2=put(cv,'M',runname('side',T*2.4),x1,960,.85,ghost=1,gdx=14); helmet(cv,h2[0],h2[1],.85,col=(255,106,0))
        if p>.45:
            e=(p-.45)/.55
            if e<.05: return impact(cv)
            tracked(cv,(W/2,250),'CRACK!',F('Anton',230),(255,230,60),stroke=12,rot=-6); focus(cv,T,(255,255,255),r0=420,alpha=.8)
            cv=shake(cv,T,20*(1-e))
    return cv
def s_coach(s,u,dur,ctx):
    T=ctx['t']
    if s['m']=='talk':
        cv=face_scene(s,u,dur,ctx,who='C',ex='stern',fx='')
        return cv
    cv=field('dusk').copy(); h=put(cv,'R6','stand_front',W*.68,1000,1.45,tint=(18,20,34,88)); cap(cv,h[0],h[1],1.45,col=(26,36,72))
    x=lerp(W*.15,W*.4,eio(P(u,dur))); h2=put(cv,'M','stand_side',x,1010+math.sin(T*8)*3,.95); helmet(cv,h2[0],h2[1],.95,col=(255,106,0))
    return vignette(cv,1.3)
NAMES=['J. MILLER','T. JACKSON','D. BROWN','K. WILSON','A. MOORE','R. TAYLOR','C. ANDERSON','M. THOMAS','B. WHITE','S. HARRIS','L. MARTIN','E. THOMPSON','N. GARCIA','P. CLARK','O. LEWIS','G. ROBINSON','H. WALKER','F. YOUNG','V. ALLEN','I. KING','W. WRIGHT','Q. SCOTT','Z. GREEN','X. BAKER','Y. ADAMS','U. NELSON']
def s_roster(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=Image.new('RGB',(W,H),(110,74,44)); d=ImageDraw.Draw(cv)
    for i in range(300): x=hsh(i)*W; y=hsh(i*3)*H; d.ellipse([x-3,y-3,x+3,y+3],fill=(90,60,36))
    pg=Image.new('RGB',(1100,1500),(246,244,238)); pd=ImageDraw.Draw(pg)
    pd.text((550,90),'VARSITY FOOTBALL ROSTER',font=F('Anton',70),fill=(20,20,30),anchor='mm'); pd.line([(80,150),(1020,150)],fill=(20,20,30),width=4)
    for i,n in enumerate(NAMES): pd.text((120+(i//13)*480,210+(i%13)*95),f'{i+1:02d}  {n}',font=F('RussoOne',42),fill=(30,30,40))
    pg=pg.rotate(-2,Image.BICUBIC,expand=True,fillcolor=(110,74,44)); sy=int(lerp(-60,-420,eio(p))) if not s.get('stamp') else -300
    cv.paste(pg,(W//2-pg.width//2,sy)); d.ellipse([W//2-30,sy+10,W//2+30,sy+70],fill=(200,30,40))
    if s.get('stamp'):
        k=cl((u-(.1 if s.get('fast') else .6))/.25)
        if k>0:
            sc=lerp(2.2,1,eo(k)); f=F('Anton',int(200*sc)); tracked(cv,(W/2,H/2),'NOT ON LIST',f,(210,30,40),stroke=0,rot=12,shadow=False)
            if k<1: cv=shake(cv,T,25*(1-k))
    return vignette(cv,1.2)
def street(T,kind='dusk',spd=60):
    cv=bg(kind).copy(); d=ImageDraw.Draw(cv); off=T*spd
    for i in range(14):
        w_=180+hsh(i)*160; h_=200+hsh(i*3)*380; x=((i*260-off*.4)%(W+400))-200
        d.rectangle([x,700-h_,x+w_,700],fill=(30,22,46))
        for k in range(int(h_/60)):
            if hsh(i*9+k)>.6: d.rectangle([x+20,700-h_+20+k*60,x+50,700-h_+44+k*60],fill=(255,200,120))
    d.rectangle([0,700,W,H],fill=(54,46,60)); d.rectangle([0,880,W,H],fill=(36,30,40))
    for i in range(10): x=((i*240-off)%(W+240))-120; d.rectangle([x,885,x+120,895],fill=(80,70,84))
    return cv
def s_walk(s,u,dur,ctx):
    T=ctx['t']; cv=street(T); put(cv,'M','standdown_side',W*.48,900+abs(math.sin(T*4.5))*-10,.95)
    return vignette(cv,1.4)
def s_lone(s,u,dur,ctx):
    T=ctx['t']; close=s.get('close'); C=SideCam(K=3400 if close else 1500,hor=360 if close else 300,kind='gold')
    cyc=(u%3.2)/3.2; dpos=0 if cyc<.25 else (eo((cyc-.25)/.75))*22
    cv=C.draw(dpos*.8+4); z=C.z(4); x=C.sx(dpos,z,dpos*.8+4)
    nm='set_side' if cyc<.25 else runname('side',T*2.3,dpos<14)
    put(cv,'D',nm,x,C.y(z),C.K/z/NAT,ghost=1 if cyc>.25 else 0,gdx=12)
    return vignette(cv,1.2,(40,10,30))
def s_hundred(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=bg('dark').copy(); d=ImageDraw.Draw(cv)
    d.rectangle([160,430,1760,650],fill=(168,56,34))
    for k in range(5): d.line([(160,430+k*55),(1760,430+k*55)],fill=(240,236,228),width=3)
    d.rectangle([160,430,172,650],fill=(255,255,255)); d.rectangle([1748,430,1760,650],fill=(255,255,255))
    x=lerp(170,1750,eio(p)); d.line([(170,540),(x,540)],fill=OR,width=14)
    tracked(cv,(W/2,250),'100 METERS',F('Anton',170),(255,255,255),stroke=8)
    if p>.45: tracked(cv,(W/2,830),'FASTEST ONE WINS.',F('Anton',120),OR,stroke=8)
    return cv
def s_talk(s,u,dur,ctx):
    T=ctx['t']; cv=SideCam(K=2600,hor=300,kind='gold').draw(0); cv=cv.filter(ImageFilter.GaussianBlur(5))
    h=put(cv,'R6','stand_f3q',W*.66,1020,1.55,flip=True,tint=(60,60,70,30)); cap(cv,h[0],h[1],1.55,face_right=False)
    put(cv,'M','stand_f3q',W*.32,1040,1.6)
    sp=s.get('sp')
    if sp and ctx.get('text'):
        bubble(cv,ctx['text'],W*.66 if sp=='T' else W*.32,240 if sp=='T' else 250,w=720,col=(255,255,255) if sp=='T' else (255,236,210))
    return vignette(cv,1.1)
def stadium_img(kind,banner):
    cv=grad(*SKY['night' if kind=='final' else 'day']).copy(); st=crowd_strip('night' if kind=='final' else 'day',blur=2)
    st=st.resize((st.width*700//st.height,700)); cv.paste(st,(-300,120)); d=ImageDraw.Draw(cv)
    if kind=='final':
        for x in (180,W-180):
            d.rectangle([x-8,0,x+8,400],fill=(20,20,26))
            for i in range(3):
                for j in range(4): d.ellipse([x-70+j*36,30+i*36,x-42+j*36,58+i*36],fill=(255,250,220))
    d.rectangle([0,820,W,H],fill=(168,56,34) if kind!='final' else (120,40,30))
    for k in range(5): d.line([(0,840+k*55),(W,820+k*80)],fill=(240,236,228),width=4)
    tracked(cv,(W/2,110),banner,F('Anton',110),(255,255,255),stroke=8)
    return cv
def s_stadium(s,u,dur,ctx):
    T=ctx['t']; cv=stadium_img(s['m'],'COUNTY CHAMPIONSHIP FINAL' if s['m']=='final' else 'FIRST MEET · 2 WEEKS LATER')
    cv=zoom(cv,1+.08*P(u,dur))
    if s['m']=='final':
        L=Image.new('L',(W,H),0); dd=ImageDraw.Draw(L)
        for x in (180,W-180): dd.polygon([(x,60),(x-500,H),(x+300,H)],fill=40)
        cv.paste(Image.new('RGB',(W,H),(255,240,200)),(0,0),L)
    return cv
def s_lineup(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); C=LineCam(K=2200,hor=330,camh=1.2,lc=lerp(1.5,7.5,eio(p)),kind='day'); cv=C.draw(9,blur=0)
    hs=C.runners(cv,'A',0,9,stand=True); d=ImageDraw.Draw(cv)
    for q in RC.RACES['A']:
        x,y=C.pr(9,q.lane); d.text((x,y+40),str(q.lane),font=F('Anton',70),fill=(255,255,255),anchor='mm')
        if q.name in('M','D') and q.name in hs: hx,hy=hs[q.name]; label(cv,'MICAH' if q.name=='M' else 'DAMON',int(hx),int(hy-110),col=OR if q.name=='M' else CR,size=48,anchor='mm')
    return cv
def s_warm(s,u,dur,ctx):
    T=ctx['t']; C=SideCam(K=1500,hor=260); cv=C.draw(T*2).filter(ImageFilter.GaussianBlur(2))
    for i,cw in enumerate(['R1','R3','R4']):
        x=((T*300+i*700)%(W+400))-200; put(cv,cw,runname('side',T*2+i),x,C.y(C.z(6+i)),C.K/C.z(6+i)/NAT)
    put(cv,'M','stand_f3q',W*.5,1060,1.55)
    tracked(cv,(W*.78,860),'BORROWED SHOES',F('Anton',70),(255,230,60),stroke=6); d=ImageDraw.Draw(cv); d.line([(W*.68,880),(W*.55,1010)],fill=(255,230,60),width=8)
    tracked(cv,(W*.2,300),'NO ROUTINE',F('Anton',70),(255,255,255),stroke=6)
    return cv
def s_strides(s,u,dur,ctx):
    T=ctx['t']; C=SideCam(K=4000,hor=280,kind='gold'); x=T*4; cv=C.draw(x)
    put(cv,'D',runname('side',T*1.1),W*.5,C.y(C.z(3)),C.K/C.z(3)/NAT,ghost=1,gdx=10)
    label(cv,'DAMON PRICE · 10.8',70,70,col=CR); return vignette(cv,1.2,(60,20,10))
def s_react(s,u,dur,ctx):
    p=P(u,dur); cv=bg('dark').copy(); d=ImageDraw.Draw(cv)
    d.rectangle([200,560,1720,640],fill=(40,40,50)); d.rectangle([200,560,200+1520*.1/.3,640],fill=(200,30,40))
    x=200+1520*min(.3,p*.4)/.3; d.line([(x,520),(x,680)],fill=(255,255,255),width=6)
    d.text((200+1520*.05/.3,600),'FALSE START',font=F('Anton',40),fill=(255,255,255),anchor='mm')
    for v in (0,.1,.2,.3): d.text((200+1520*v/.3,700),f'{v:.1f}s',font=F('Anton',44),fill=(200,200,210),anchor='mm')
    tracked(cv,(W/2,250),f'{min(.3,p*.4):.3f} s',F('Anton',190),(255,230,60),stroke=8)
    tracked(cv,(W/2,880),'NO HUMAN REACTS FASTER THAN 0.1s',F('Anton',70),(255,255,255),stroke=6)
    return cv
def s_room(s,u,dur,ctx):
    T=ctx['t']; m=s['m']
    if m=='screen':
        cv=bg('room').copy(); M=M_('A'); t=rd('A',lerp(20,70,P(u,dur)))
        sub,_,_=race_side('A',t,M.pos(t)+1,cam=SideCam(K=2400,hor=300)); sub=sub.resize((1300,731))
        d=ImageDraw.Draw(cv); d.rounded_rectangle([290,150,1630,930],60,fill=(10,10,12)); cv.paste(sub,(310,175))
        d.rectangle([310,860,1610,880],fill=(60,60,70)); d.rectangle([310,860,310+1300*P(u,dur),880],fill=OR)
        d.text((1580,215),'0.25x',font=F('Anton',50),fill=(255,255,255),anchor='rm'); return vignette(cv,1.4)
    kind='gold' if m=='lace' else 'room'; cv=bg(kind).copy(); d=ImageDraw.Draw(cv)
    d.rectangle([1300,150,1700,550],fill=(30,40,80) if kind=='room' else (255,200,120)); d.line([(1500,150),(1500,550)],fill=(10,10,20),width=12); d.line([(1300,350),(1700,350)],fill=(10,10,20),width=12)
    if kind=='room': d.ellipse([1380,190,1460,270],fill=(230,230,250))
    d.rectangle([200,760,1250,900],fill=(40,40,70) if kind=='room' else (120,80,60))
    h=put(cv,'M','sit_f3q' if m!='lace' else 'sitdown_f3q',W*.38,980,1.3,tint=(10,20,60,40) if kind=='room' else None)
    if m=='phone':
        L=Image.new('L',(W,H),0); dd=ImageDraw.Draw(L); dd.ellipse([h[0]-300,h[1]-100,h[0]+300,h[1]+500],fill=70)
        L=L.filter(ImageFilter.GaussianBlur(40)); cv.paste(Image.new('RGB',(W,H),(140,190,255)),(0,0),L)
        d=ImageDraw.Draw(cv); d.rectangle([h[0]-30,h[1]+260,h[0]+30,h[1]+320],fill=(200,230,255))
        d.text((W*.78,800),'2:14 AM',font=F('Anton',90),fill=(255,80,80),anchor='mm')
    if m=='lace': tracked(cv,(W*.78,800),'6:00 AM',F('Anton',90),(255,255,255),stroke=6)
    return vignette(cv,1.3)
def s_phases(s,u,dur,ctx):
    st=s['st']; p=P(u,dur); cv=bg('dark').copy(); d=ImageDraw.Draw(cv)
    X0,X1,Y0,Y1=200,1720,880,300; xs=lambda m:X0+(X1-X0)*m/100; ys=lambda v:Y0-(Y0-Y1)*v/11.5
    cols=[(60,160,255),(255,197,49),(255,90,60)]
    for i,(a,b,n) in enumerate([(0,30,'DRIVE'),(30,60,'TOP SPEED'),(60,100,'SPEED ENDURANCE')]):
        on=st==0 or st==i+1 or st==4; d.rectangle([xs(a),Y1-40,xs(b),Y0],fill=tuple(int(c*(.28 if on else .08)) for c in cols[i]))
        d.text(((xs(a)+xs(b))/2,Y1-80),n,font=F('Anton',56 if st==i+1 else 40),fill=cols[i] if on else (90,90,100),anchor='mm')
    d.line([(X0,Y0),(X1,Y0)],fill=(200,200,210),width=4)
    for m in range(0,101,10): d.text((xs(m),Y0+34),f'{m}',font=F('Anton',34),fill=(200,200,210),anchor='mm')
    for nm,col in (('D',CR),('M',OR)):
        q=RC.get('A',nm); pts=[]
        for m in range(1,100):
            tt=q.time_at(m); pts.append((xs(m),ys(q.vel(tt))))
        k=int(len(pts)*cl(p*1.6)) if st==0 else len(pts)
        if k>1: d.line(pts[:k],fill=col,width=9)
        if k>1: d.text((pts[k-1][0]+12,pts[k-1][1]),'MICAH' if nm=='M' else 'DAMON',font=F('Anton',40),fill=col,anchor='lm')
    if st==4:
        q1,q2=RC.get('A','M'),RC.get('A','D'); poly=[(xs(m),ys(q2.vel(q2.time_at(m)))) for m in range(45,99)]+[(xs(m),ys(q1.vel(q1.time_at(m)))) for m in range(98,44,-1)]
        L=Image.new('L',(W,H),0); ImageDraw.Draw(L).polygon(poly,fill=150); cv.paste(Image.new('RGB',(W,H),(255,230,60)),(0,0),L)
        tracked(cv,(xs(72),ys(5)),'WHERE HE LOST',F('Anton',80),(255,230,60),stroke=6)
    if s.get('mph'): tracked(cv,(W/2,560),'12 M/S  =  27 MPH',F('Anton',150),(255,255,255),stroke=10,rot=-4)
    tracked(cv,(W/2,110),'THE 100M IS 3 RACES',F('Anton',90),(255,255,255),stroke=6)
    return cv
def s_plan(s,u,dur,ctx):
    T=ctx['t']; cv=Image.new('RGB',(W,H),(50,46,60)); pg=Image.new('RGB',(900,1000),(250,248,240)); d=ImageDraw.Draw(pg)
    d.text((450,90),'THE PLAN',font=F('Anton',110),fill=(200,30,40),anchor='mm')
    for i,w_ in enumerate(['1. BLOCK STARTS','2. FLYING 30s','3. SPEED ENDURANCE','4. SLEDS / HILLS / BOUNDS','5. WEIGHT ROOM','6. REST + SLEEP']):
        if u>.5+i*.5: d.text((70,220+i*120),w_,font=F('BebasNeue',78),fill=(20,24,60))
    pg=pg.rotate(2,Image.BICUBIC,expand=True,fillcolor=(50,46,60)); cv.paste(pg,(W//2-pg.width//2,40))
    d=ImageDraw.Draw(cv); d.rectangle([W//2-80,30,W//2+80,80],fill=(220,220,200))
    return zoom(cv,1+.05*P(u,dur))
def wo_panel(m,u,T,dur=6):
    p=cl(u/dur)
    if m=='blocks':
        C=SideCam(K=2500,hor=330,kind='day'); cyc=(u%2.6)/2.6; dp=0 if cyc<.3 else eo((cyc-.3)/.7)*14
        cv=C.draw(dp*.6+3); z=C.z(4); C.line_at(cv,0,dp*.6+3); nm='set_side' if cyc<.3 else runname('side',(u%2.6)*2.3,True)
        put(cv,'M',nm,C.sx(dp,z,dp*.6+3),C.y(z),C.K/z/NAT,ghost=1 if cyc>.3 else 0,gdx=14); t1,t2='WORKOUT 1','BLOCK STARTS'; sub='20-30M BURSTS · FULL REST'
    elif m=='fly':
        C=SideCam(K=1700,hor=280,kind='day'); dp=lerp(-5,55,p); cv=C.draw(dp)
        for a,b,c in ((0,20,(255,230,60)),(20,50,OR)):
            for dd in (a,b): C.line_at(cv,dd,dp,col=c,wm=.3)
        z=C.z(4); put(cv,'M',runname('side',u*2.3),C.sx(dp,z,dp),C.y(z),C.K/z/NAT,ghost=1 if dp>20 else 0,gdx=14)
        if dp>20: speedlines(cv,T,1)
        t1,t2='WORKOUT 2','FLYING 30s'; sub='BUILD 20M, THEN FLY 30M'
    elif m=='se':
        cv=bg('dusk').copy(); d=ImageDraw.Draw(cv); cx,cy=520,560
        d.rounded_rectangle([cx-380,cy-230,cx+380,cy+230],230,outline=(168,56,34),width=60); d.rounded_rectangle([cx-380,cy-230,cx+380,cy+230],230,outline=(240,236,228),width=3)
        ang=p*math.pi*1.1; d.ellipse([cx+300*math.cos(ang+math.pi/2)-20,cy+200*math.sin(ang+math.pi/2)-20,cx+300*math.cos(ang+math.pi/2)+20,cy+200*math.sin(ang+math.pi/2)+20],fill=OR)
        h=put(cv,'M',runname('side',u*2.2),1400,1000,1.25,ghost=1,gdx=12)
        for k in range(3): yy=h[1]+60+((u*200+k*60)%160); d.ellipse([h[0]-40-k*20,yy,h[0]-26-k*20,yy+20],fill=(150,210,255))
        tracked(cv,(520,560),'150M',F('Anton',120),(255,255,255),stroke=6); t1,t2='WORKOUT 3','SPEED ENDURANCE'; sub='150M @ 95% · LONG REST'
    elif m=='sled':
        ph=int(p*3)%3; cv=bg('day').copy(); d=ImageDraw.Draw(cv)
        if ph==0:
            d.rectangle([0,860,W,H],fill=(168,56,34)); h=put(cv,'M',runname('side',u*1.4,True),W*.6,880,1.1)
            sx=W*.6-520; d.line([(h[0]-40,h[1]+260),(sx+120,820)],fill=(30,30,30),width=5); d.polygon([(sx,880),(sx+180,880),(sx+150,800),(sx+30,800)],fill=(40,40,46)); t2='SLEDS'
        elif ph==1:
            L=Image.new('RGBA',(W+400,H+400),(0,0,0,0)); dd=ImageDraw.Draw(L); dd.rectangle([0,880,W+400,H+400],fill=(60,120,50,255))
            put(L,'M',runname('side',u*2),W*.55,880,1.1,ghost=1,gdx=10); L=L.rotate(12,Image.BICUBIC,center=(W/2,880)); cv.paste(L,(-200,-60),L); t2='HILLS'
        else:
            d.rectangle([0,860,W,H],fill=(52,110,50)); k=(u*1.6)%1; x=W*.2+((u*1.6)%3)*420; y=880-math.sin(k*math.pi)*170
            put(cv,'M','run_side_05' if k<.5 else 'run_side_13',x,y,1.0,ghost=2,gdx=20); t2='BOUNDS'
        t1='WORKOUT 4'; sub='POWER IN EVERY STEP'
    elif m=='lift':
        cv=bg('gym').copy(); d=ImageDraw.Draw(cv); d.rectangle([0,900,W,H],fill=(30,30,34))
        for x in (600,1320): d.rectangle([x-14,200,x+14,900],fill=(70,70,80))
        k=abs(math.sin(u*1.6)); i=min(5,int(k*6)); h=put(cv,'M',f'squat_f3q_{i}',W*.5,900,1.35)
        by=h[1]+90; d.line([(W*.5-430,by),(W*.5+430,by)],fill=(200,200,210),width=16)
        for sx in (-1,1): d.rectangle([W*.5+sx*360-30,by-110,W*.5+sx*360+30,by+110],fill=(20,20,24),outline=(200,40,40),width=6)
        t1,t2='WORKOUT 5',['SQUATS','CLEANS','HIP THRUSTS'][int(p*3)%3]; sub='STRONGER LEGS = HARDER PUSH'
    else:
        cv=bg('room').copy(); d=ImageDraw.Draw(cv); d.rectangle([300,700,1600,880],fill=(40,50,90)); d.rectangle([300,620,520,720],fill=(200,200,220))
        sp=spr_img('M','stand_side'); im=sp.rotate(90,expand=True).resize((int(sp.height*.75),int(sp.width*.75))); cv.paste(im,(420,700-im.height+40),im)
        d.rectangle([520,640,1560,760],fill=(70,90,150))
        for k in range(3): z=(u*.6+k*.33)%1; d.text((700+k*60+z*80,560-z*300),'Z',font=F('Anton',60+k*20),fill=(220,230,255))
        d.rectangle([1200,240,1700,300],outline=(255,255,255),width=4); d.rectangle([1206,246,1206+488*p,294],fill=(60,220,120))
        d.text((1450,200),'RECOVERY',font=F('Anton',50),fill=(255,255,255),anchor='mm'); t1,t2='WORKOUT 6','REST + SLEEP'; sub='YOU GET FASTER WHILE YOU RECOVER'
    label(cv,t1,60,50,col=(20,20,26),size=50); label(cv,t2,60,130,col=OR,size=90);
    d=ImageDraw.Draw(cv); d.text((W-60,H-60),sub,font=F('Anton',54),fill=(255,255,255),anchor='rb',stroke_width=5,stroke_fill=(0,0,0)) if False else None
    tracked(cv,(W-60,170),sub,F('Anton',52),(255,255,255),anchor='rm',stroke=5)
    return cv
def s_wo(s,u,dur,ctx): return wo_panel(s['m'],u,ctx['t'],dur)
def s_weeks(s,u,dur,ctx):
    w=s['w']; T=ctx['t']; p=P(u,dur)
    if w==1: cv=bg('dusk').copy(); put(cv,'M','handsknees_f3q',W*.62,1050,1.35); txt='SORE'
    elif w==4: cv=bg('blue').copy(); tracked(cv,(W*.62,560),'3.6s > 3.4s',F('Anton',170),(255,255,255),stroke=8); txt='FLYING 30'
    else:
        C=SideCam(K=2400,hor=300,kind='dusk'); cv=C.draw(T*6); put(cv,'M',runname('side',T*2.3),W*.55,C.y(C.z(4)),C.K/C.z(4)/NAT,ghost=1,gdx=14); speedlines(cv,T,.8); txt='NO MORE DYING'
    d=ImageDraw.Draw(cv); k=eob(u/.4); d.rectangle([90,180,90+460*k,620],fill=(250,248,240),outline=(20,20,26),width=6); d.rectangle([90,180,90+460*k,280],fill=(200,30,40))
    if k>.9: d.text((320,230),'WEEK',font=F('Anton',70),fill=(255,255,255),anchor='mm'); d.text((320,450),str(w),font=F('Anton',260),fill=(20,20,26),anchor='mm')
    tracked(cv,(320,720),txt,F('Anton',70),(255,230,60),stroke=6)
    return cv
def s_montage(s,u,dur,ctx):
    T=ctx['t']; i=int(u/.55); ms=['blocks','fly','se','sled','lift','blocks','fly','se','sled','lift','fly','blocks','se']
    m=ms[(i+s['n']*3)%len(ms)]; cv=wo_panel(m,(u%.55)+i*1.7,T)
    if (i+s['n'])%2: cv=Image.blend(cv,Image.new('RGB',(W,H),(10,20,70)),.45); rain(cv,T,.6)
    if (u%.55)<.06: return impact(cv)
    return shake(cv,T,5)
def s_night(s,u,dur,ctx):
    T=ctx['t']; close=s.get('close'); alone=s.get('alone')
    C=SideCam(K=4200 if close else (1300 if alone else 2600),hor=280 if not alone else 160,camh=1.6 if not alone else 3.5,kind='night')
    x=T*9; cv=C.draw(x,vpx=6); cv=Image.blend(cv,Image.new('RGB',(W,H),(5,8,20)),.35)
    z=C.z(4); h=put(cv,'M',runname('side',T*2.3),W*.5,C.y(z),C.K/z/NAT,ghost=1,gdx=12)
    if s.get('rain'): rain(cv,T,1.2)
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); d.polygon([(W*.2,0),(W*.05,H),(W*.6,H)],fill=36); cv.paste(Image.new('RGB',(W,H),(255,245,210)),(0,0),L)
    if alone: tracked(cv,(W/2,H-160),'NOBODY CAME.',F('Anton',90),(255,255,255),stroke=6)
    return vignette(cv,1.3)
def s_meet(s,u,dur,ctx):
    T=ctx['t']; n,tm,pl=s['n'],s['t'],s['p']; p=P(u,dur)
    C=SideCam(K=2300,hor=300,kind='day'); cx=97+p*4; cv=C.draw(cx)
    C.line_at(cv,100,cx); cws=['D','R1','R3','R4','R2','R5','R6','R1']; k=0
    for lane in range(8,0,-1):
        rank=(lane*3)%8+1 if lane!=4 else pl; nm='M' if lane==4 else cws[lane-1]
        if lane!=4 and rank>=pl: rank+=0
        d=95+p*6-(rank-1)*.9; z=C.z(lane); put(cv,nm,runname('side',T*2.3+lane*.3),C.sx(d,z,cx),C.y(z),C.K/z/NAT,ghost=1,gdx=12)
    tracked(cv,(W*.5,170),f'MEET {n}',F('Anton',110),(255,255,255),stroke=8)
    k=eob((u-.4)/.4)
    if k>0:
        tracked(cv,(W*.3,600),f'{pl}{["ST","ND","RD"][pl-1] if pl<4 else "TH"}',F('Anton',int(300*k)+1),OR,stroke=12,rot=-6)
        tracked(cv,(W*.7,620),tm,F('Anton',int(240*k)+1),(255,255,255),stroke=12,rot=4)
    return cv
def s_gossip(s,u,dur,ctx):
    T=ctx['t']; cv=bg('dark').copy(); put(cv,'M','standdown_front',W/2,1080,1.45,tint=(0,0,0,25))
    Q=[['WHY IS HE EVEN TRYING?','HE\'S NEVER BEATING DAMON','LOL 3RD AGAIN'],['SHOULDA STAYED ON THE BENCH','LITTLE MAN 😂'.replace(' 😂',''),'TRACK?? HAHA']][s['n']]
    pos=[(430,250),(1500,330),(500,700)]
    for i,q in enumerate(Q):
        if u>.4+i*1.1: bubble(cv,q,*pos[i],w=640,col=(245,245,245) if s['n']==0 else (255,220,200))
    if s['n']==1:
        for i,x in enumerate((180,1740)):
            h=put(cv,'R6','stand_front',x,1080,1.25,tint=(18,20,34,88)); helmet(cv,h[0],h[1],1.25)
    return vignette(cv,1.2)
def s_times(s,u,dur,ctx):
    p=P(u,dur); cv=bg('dark').copy(); d=ImageDraw.Draw(cv); T=[12.4,12.1,11.8,11.5,11.2]
    X=lambda i:300+i*330; Y=lambda v:220+(v-10.6)/(12.6-10.6)*700
    d.line([(200,Y(10.8)),(1750,Y(10.8))],fill=CR,width=6); d.text((1760,Y(10.8)),'DAMON 10.8',font=F('Anton',44),fill=CR,anchor='rm' if False else 'lb')
    n=int(cl(p*1.8)*5)+1
    pts=[(X(i),Y(v)) for i,v in enumerate(T[:n])]
    if len(pts)>1: d.line(pts,fill=OR,width=10)
    for i,(x,y) in enumerate(pts): d.ellipse([x-18,y-18,x+18,y+18],fill=OR); d.text((x,y-50),f'{T[i]}',font=F('Anton',56),fill=(255,255,255),anchor='mm'); d.text((x,960),f'MEET {i+1}',font=F('Anton',40),fill=(200,200,210),anchor='mm')
    if s.get('gap'):
        d.line([(X(4)+60,Y(11.2)),(X(4)+60,Y(10.8))],fill=(255,230,60),width=8); tracked(cv,(X(4)+60,Y(11)-20),'0.4s',F('Anton',90),(255,230,60),anchor='lm',stroke=6)
    tracked(cv,(W/2,110),'GETTING FASTER EVERY MEET',F('Anton',90),(255,255,255),stroke=6)
    return cv
def s_callroom(s,u,dur,ctx):
    T=ctx['t']; cv=face_scene(s,u,dur,ctx,who='M',ex='closed',fx='')
    i=int(u/.8)%4; m=['blocks','fly','se','lift'][i]; fl=wo_panel(m,u,T).resize((640,360))
    k=(u%.8)/.8; a=math.sin(k*math.pi)*.55; cv.paste(Image.blend(Image.new('RGB',fl.size,(0,0,0)),fl,a),((80,1200)[i%2],120+(i//2)*360))
    return Image.blend(cv,Image.new('RGB',(W,H),(10,10,20)),.2)
def s_walkout(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=Image.new('RGB',(W,H),(6,6,8)); d=ImageDraw.Draw(cv)
    st=stadium_img('final','').resize((900,560)); cv.paste(st,(510,250)); L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L)
    dl.polygon([(510,250),(1410,250),(1900,H),(20,H)],fill=60); L=L.filter(ImageFilter.GaussianBlur(30)); cv.paste(Image.new('RGB',(W,H),(255,240,210)),(0,0),L)
    put(cv,'M','stand_back',W/2,lerp(1250,980,eio(p)),lerp(1.9,1.2,eio(p)),tint=(0,0,0,70))
    return zoom(cv,1+.08*p)
def s_versus(s,u,dur,ctx):
    T=ctx['t']; cv=Image.new('RGB',(W,H)); a=bg('orange').copy(); b=bg('red').copy()
    fa=face('M','focus',T).resize((950,950)); fb=face('D','cool',T).resize((950,950)).transpose(Image.FLIP_LEFT_RIGHT)
    a.paste(fa,(int(lerp(-500,0,eo(u/.4))),150),fa); b.paste(fb,(int(lerp(1500,970,eo(u/.4))),150),fb)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(0,0),(1100,0),(820,H),(0,H)],fill=255); cv=Image.composite(a,b,m)
    d=ImageDraw.Draw(cv); d.line([(1100,0),(820,H)],fill=(255,255,255),width=14)
    tracked(cv,(W/2,H/2),'VS',F('Anton',int(300*eob((u-.3)/.4))+1),(255,230,60),stroke=12)
    label(cv,'LANE 4 · MICAH',60,60,col=(20,20,26),size=64); label(cv,'LANE 5 · DAMON · UNDEFEATED',W-60,60,col=(20,20,26),size=64,anchor='rt')
    return shake(cv,T,3)
def s_crowd(s,u,dur,ctx):
    T=ctx['t']; cv=stadium_img('final','')
    d=ImageDraw.Draw(cv)
    for i in range(70):
        x=hsh(i)*W; base=520+hsh(i*3)*300; y=base-abs(math.sin(T*7+i))*40; col=[(255,106,0),(240,240,240),(60,90,200),(200,40,60)][i%4]
        d.ellipse([x-24,y-24,x+24,y+24],fill=(120,80,60)); d.rectangle([x-30,y+22,x+30,y+120],fill=col)
        d.line([(x-28,y+30),(x-50,y-50-abs(math.sin(T*7+i))*20)],fill=col,width=14); d.line([(x+28,y+30),(x+50,y-50)],fill=col,width=14)
    for i in range(140):
        x=(hsh(i*9)*W+T*40*math.sin(i))%W; y=(hsh(i*2)*H+T*180)%H; d.rectangle([x,y,x+12,y+20],fill=[(255,106,0),(255,255,255),(255,230,60)][i%3])
    if not s.get('roar'):
        h=put(cv,'R6','cheer_front',W*.2,1080,1.3); cap(cv,h[0],h[1],1.3)
    return shake(cv,T,4)
def s_kneel(s,u,dur,ctx):
    T=ctx['t']; m=s['m']; p=P(u,dur)
    cv=stadium_img('final','').filter(ImageFilter.GaussianBlur(6)); d=ImageDraw.Draw(cv)
    d.rectangle([0,760,W,H],fill=(120,40,30))
    for k in range(4): d.line([(0,800+k*80),(W,780+k*90)],fill=(240,236,228),width=5)
    if m=='memories':
        for i,(fn) in enumerate(['roster','rain','loss']):
            k=cl((u-i*1.6)/1.6); a=math.sin(k*math.pi)*.5
            if a>0:
                im=(s_roster({'stamp':1},2,3,ctx) if fn=='roster' else s_night({'rain':1},1,3,ctx) if fn=='rain' else s_board({'race':'A'},5,5,ctx)).resize((760,428))
                im=ImageOps.grayscale(im).convert('RGB'); cv.paste(Image.blend(cv.crop((120+i*560,60,880+i*560,488)),im,a),(120+i*560,60))
    view={'drop':'side','wide':'f3q','memories':'front'}[m]; sc={'drop':1.5,'wide':1.15,'memories':1.3}[m]
    h=put(cv,'M',f'kneel_{view}',W*.5,1000,sc*(1+.04*p))
    for k in range(5):
        ph=(T*1.4+k*.2)%1; y=h[1]+40+ph*300; d.ellipse([h[0]+(k-2)*10-6,y-9,h[0]+(k-2)*10+6,y+9],fill=(190,235,255))
    L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(W*.5-60,0),(W*.5+60,0),(W*.5+360,H),(W*.5-360,H)],fill=40); cv.paste(Image.new('RGB',(W,H),(255,245,220)),(0,0),L)
    if m=='drop' and u<.3: cv=flash(cv,1-u/.3)
    return cv
def s_hale(s,u,dur,ctx):
    cv=s_crowd({'roar':1},u,dur,ctx).filter(ImageFilter.GaussianBlur(4)); cv=Image.blend(cv,Image.new('RGB',(W,H),(0,0,0)),.4)
    f=face('C','stunned',ctx['t']).resize((1000,1000)); cv.paste(f,(W//2-500,120),f); return cv
def s_shadow(s,u,dur,ctx):
    T=ctx['t']; p=P(u,dur); cv=stadium_img('final','').filter(ImageFilter.GaussianBlur(7)); d=ImageDraw.Draw(cv)
    d.rectangle([0,760,W,H],fill=(120,40,30))
    put(cv,'M','kneel_side',W*.4,1010,1.25)
    xd=lerp(W*1.1,W*.72,eo(p*1.4)) if s.get('m')!='talk' else W*.72
    L=Image.new('L',(W,H),0); dl=ImageDraw.Draw(L); dl.polygon([(xd-60,1000),(xd+60,1000),(xd-700,1060),(xd-760,980)],fill=150); L=L.filter(ImageFilter.GaussianBlur(10))
    cv.paste(Image.new('RGB',(W,H),(30,10,10)),(0,0),L)
    h=put(cv,'D','stand_side',xd,1005,1.45,flip=True)
    if s.get('m')=='talk' and ctx.get('text'): bubble(cv,ctx['text'],h[0]-80,h[1]-60,w=520,col=(255,235,235))
    return vignette(cv,1.2)
def s_black(s,u,dur,ctx):
    cv=Image.new('RGB',(W,H),(0,0,0))
    if u>dur-1.5: tracked(cv,(W/2,H/2),'TO BE CONTINUED...',F('Anton',90),(int(255*cl((u-dur+1.5)/.6)),)*3,stroke=0,shadow=False)
    return cv
def s_follow(s,u,dur,ctx):
    T=ctx['t']; cv=bg('orange').copy(); stripes(cv,(0,0,0),40,t=T); d=ImageDraw.Draw(cv)
    d.polygon([(860,300),(940,150),(980,150),(1040,300),(1000,300),(960,210),(920,300)],fill=(255,255,255))
    tracked(cv,(W/2,470),'SLIDER ACADEMY',F('Anton',170),(255,255,255),stroke=10)
    tracked(cv,(W/2,680),'FOLLOW, OR GET CAUGHT ON THE STRAIGHT.',F('Anton',72),(20,20,26),stroke=0,shadow=False)
    tracked(cv,(W/2,860),'PART 2 IS COMING',F('RussoOne',60),(255,255,255),stroke=4)
    return cv
def s_face(s,u,dur,ctx): return face_scene(s,u,dur,ctx)
SC={k[2:]:v for k,v in globals().items() if k.startswith('s_')}
