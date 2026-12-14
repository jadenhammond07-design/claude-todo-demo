# Slider Academy Short: The Slingshot Method (overhead telestrator look) 1080x1920 @30
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
W,H,FPS=1080,1920,30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
BB=lambda s:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
LIME=(198,255,58); NAVY=(10,18,34); WHT=(240,244,250); RED=(255,70,70); OR=(255,122,26)
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eback(x): x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
def S(p,i=0): return [e for e in sent if e['part']==p][i]['t0']
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-0.8<=t: p=e['part']
    return p
# ---- track geometry
CX,CY=540,900; R0=200; LW=46; NL=6; RR=R0+3*LW+12   # runner hugs inside of lane 4
def pos(s,r=RR):
    if s<=1: a=math.pi+math.pi*s; return CX+r*math.cos(a),CY+r*math.sin(a),a+math.pi/2
    return CX+r, CY+(s-1)*1000, math.pi/2
def runner_s(t):
    if t<4.8: return (t/4.5)%1.0*0.98
    if t<S('L1',2)-0.2: return 0.0
    if t<S('L2',0): return 0.55*eio((t-S('L1',2)+0.2)/(S('L2',0)-S('L1',2)))
    if t<S('L2',2): return 0.55
    if t<S('L3',0): return 0.55+0.3*eio((t-S('L2',2))/(S('L3',0)-S('L2',2)))
    if t<S('L3',2): return 0.85
    u=(t-S('L3',2))/2.6
    return 0.85+0.15*eio(u*2) if u<0.5 else 1.0+1.0*eo((u-0.5)/0.5)
def make_bg():
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(18,30,52),width=1)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(18,30,52),width=1)
    # track (curve + two straights)
    Ro=R0+NL*LW
    d.rectangle((CX-Ro,CY,CX+Ro,H),fill=(178,70,56))
    d.pieslice((CX-Ro,CY-Ro,CX+Ro,CY+Ro),180,360,fill=(178,70,56))
    d.pieslice((CX-R0,CY-R0,CX+R0,CY+R0),180,360,fill=(46,110,64)); d.rectangle((CX-R0,CY,CX+R0,H),fill=(46,110,64))
    for i in range(NL+1):
        r=R0+i*LW; d.arc((CX-r,CY-r,CX+r,CY+r),180,360,fill=(250,250,250),width=4)
        d.line([(CX-r,CY),(CX-r,H)],fill=(250,250,250),width=4); d.line([(CX+r,CY),(CX+r,H)],fill=(250,250,250),width=4)
    d.line([(CX+R0,CY),(CX+Ro,CY)],fill=(250,250,250),width=3); d.line([(CX-R0,CY),(CX-Ro,CY)],fill=(250,250,250),width=3)
    d.text((CX+Ro-20,CY+40),'100M',font=BB(40),fill=(255,255,255),anchor='rm')
    return im
BG=make_bg()
def txt(d,xy,s,f,fill,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def dashed_arc(d,r,a0,a1,col,w=6,dash=14):
    a=a0
    while a<a1:
        b=min(a1,a+dash/r); pts=[(CX+r*math.cos(x),CY+r*math.sin(x)) for x in np.linspace(a,b,6)]
        d.line(pts,fill=col,width=w); a+=2*dash/r
def path_arc(d,r,a0,a1,col,w=8):
    pts=[(CX+r*math.cos(x),CY+r*math.sin(x)) for x in np.linspace(a0,a1,80)]
    if len(pts)>1: d.line(pts,fill=col,width=w,joint='curve')
def fig(d,cx,cy,sc,larm,rarm,tilt=0,col=LIME,w=7):
    # back-view stick runner: tilt in degrees (lean), arms angles from vertical (deg)
    def R(x,y):
        a=math.radians(tilt); return cx+(x*math.cos(a)-y*math.sin(a))*sc, cy+(x*math.sin(a)+y*math.cos(a))*sc
    d.ellipse([R(0,-92)[0]-20*sc,R(0,-92)[1]-20*sc,R(0,-92)[0]+20*sc,R(0,-92)[1]+20*sc],outline=col,width=w)
    d.line([R(0,-70),R(0,10)],fill=col,width=w)
    d.line([R(-24,-60),R(24,-60)],fill=col,width=w)
    for side,ang,ln in ((-1,larm,1),(1,rarm,1)):
        a=math.radians(ang); sx,sy=-24*-side*-1 if False else 24*side,-60
        ex,ey=sx+side*math.sin(a)*34, sy+math.cos(a)*34
        hx,hy=ex+side*math.sin(a*1.6)*30, ey+math.cos(a*1.6)*26
        d.line([R(sx,sy),R(ex,ey),R(hx,hy)],fill=col,width=w,joint='curve')
    d.line([R(-12,10),R(-18,60),R(-16,108)],fill=col,width=w); d.line([R(12,10),R(18,60),R(16,108)],fill=col,width=w)
def inset(img,cx,cy,r,label,drawfn,a=1.0):
    r=int(max(10,r))
    L=Image.new('RGBA',(2*r+20,2*r+80),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.ellipse((10,10,2*r+10,2*r+10),fill=(8,14,28,int(235*a)),outline=LIME+(int(255*a),),width=5)
    drawfn(d,r+10,r+10)
    txt(d,(r+10,2*r+48),label,BB(48),LIME+(int(255*a),))
    img.alpha_composite(L,(int(cx-r-10),int(cy-r-10)))
def slingshot_hud(img,t,tension,fired):
    d=ImageDraw.Draw(img); x0,y0=880,250
    d.line([(x0,y0+120),(x0,y0+40)],fill=(200,150,90),width=14)
    d.line([(x0,y0+40),(x0-45,y0-40)],fill=(200,150,90),width=12); d.line([(x0,y0+40),(x0+45,y0-40)],fill=(200,150,90),width=12)
    pull=tension*120 if not fired else max(0,120*tension)
    px,py=x0,y0-40+pull
    d.line([(x0-45,y0-40),(px,py),(x0+45,y0-40)],fill=LIME,width=6)
    d.ellipse((px-14,py-10,px+14,py+10),fill=LIME)
    txt(d,(x0,y0+170),'TENSION',BB(36),WHT); d.rectangle((x0-70,y0+195,x0+70,y0+211),outline=WHT,width=2)
    d.rectangle((x0-68,y0+197,x0-68+136*tension,y0+209),fill=LIME if tension<0.95 else OR)
CH=[]
for e in sent:
    w=e['text'].replace('two hundred','200').split(); g=[w[i:i+3] for i in range(0,len(w),3)]
    tot=sum(len(' '.join(x)) for x in g); t=e['t0']
    for x in g:
        dt=(e['t1']-e['t0'])*len(' '.join(x))/tot; CH.append((t,t+dt,' '.join(x).upper())); t+=dt
KEY=('LOAD','AIM','RELEASE','SLINGSHOT','INSIDE','LEFT','HIPS','HEADLIGHTS','TALL','DRIVE','CURVE','SPLIT')
def caption(img,t):
    for a,b,s in CH:
        if a<=t<b:
            k=eo((t-a)/0.1); f=BB(104); d=ImageDraw.Draw(img)
            words=s.split(); tw=sum(d.textlength(x+' ',font=f) for x in words)
            L=Image.new('RGBA',(int(tw+70),150),(0,0,0,0)); dl=ImageDraw.Draw(L)
            dl.rounded_rectangle((0,0,L.width-1,149),28,fill=(6,10,20,215))
            x=35
            for wd in words:
                c=LIME if any(k_ in wd for k_ in KEY) else WHT
                dl.text((x,78),wd,font=f,fill=c,anchor='lm'); x+=dl.textlength(wd+' ',font=f)
            L=L.resize((max(1,int(L.width*(0.9+0.1*k))),max(1,int(150*(0.9+0.1*k)))))
            img.alpha_composite(L,(int(W/2-L.width/2),int(1690-L.height/2)))
            return
def card(img,t):
    for c in cards:
        u=(t-c['t'])/0.75
        if 0<=u<1:
            d=ImageDraw.Draw(img)
            a=eio(u/0.25) if u<0.75 else eio((1-u)/0.25)
            ov=Image.new('RGBA',(W,H),(6,10,20,int(230*a))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
            stretch=eo(u/0.45); snap=u>0.45
            y=900
            if not snap: d.line([(120,y),(W/2,y+160*stretch),(W-120,y)],fill=LIME,width=8)
            else: d.line([(120,y),(W-120,y)],fill=LIME,width=8)
            top,bot=c['card'].split(' · ')
            k=eback((u-0.42)/0.3)
            if k>0:
                txt(d,(W/2,y-110),top,BB(int(90*k)+1),WHT)
                txt(d,(W/2,y+120),bot,BB(int(200*k)+1),LIME)
def frame(fi):
    t=fi/FPS; img=BG.copy().convert('RGBA'); d=ImageDraw.Draw(img)
    p=part_at(t); s=runner_s(t)
    # slingshot tension
    if t<S('L1',0): ten=0
    elif t<S('L3',2): ten=cl(0.15+0.85*(s/0.85))
    else: ten=cl(1-(t-S('L3',2))/0.25)
    # telestrator layers
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    if p=='L1':
        k=eo((t-S('L1',2))/0.8)
        path_arc(od,RR,math.pi,math.pi+math.pi*k,LIME+(255,),8)
        if t>S('L1',2)+0.4:
            dashed_arc(od,R0+4*LW-10,math.pi,math.pi+math.pi*k,RED+(255,),6)
            od.rounded_rectangle((CX-190,CY+70,CX+190,CY+190),20,fill=(6,10,20,200)); txt(od,(CX,CY+105),'WIDE =',BB(48),RED+(255,)); txt(od,(CX,CY+155),'EXTRA METERS',BB(48),RED+(255,))
            txt(od,(CX,CY-60),'SHORTEST',BB(56),LIME+(255,)); txt(od,(CX,CY),'PATH',BB(56),LIME+(255,))
    if p=='L2':
        x,y,a=pos(s)
        for side in (-1,1):
            b=a+side*0.28; od.polygon([(x,y),(x+330*math.cos(a-0.0)+side*60*math.cos(a+math.pi/2)*0, y+330*math.sin(a)),(x+330*math.cos(b),y+330*math.sin(b))],fill=(255,250,180,70))
        txt(od,(CX,CY-30),'HIPS =',BB(64),LIME+(255,)); txt(od,(CX,CY+40),'HEADLIGHTS',BB(64),LIME+(255,))
    if p=='L3':
        a0=math.pi*1.85; path_arc(od,RR,a0,2*math.pi,OR+(255,),26)
        txt(od,(CX+RR-120,CY-150),'1-2',BB(72),OR+(255,)); txt(od,(CX+RR-120,CY-90),'STRIDES',BB(48),OR+(255,))
        if s>1.0:
            x,y,_=pos(s)
            for i in range(6): od.line([(x-30+i*12,y-60-i*40),(x-30+i*12,y-180-i*40)],fill=LIME+(170,),width=4)
            txt(od,(CX,CY+180),'STAND TALL',BB(80),WHT+(255,)); txt(od,(CX,CY+260),'DRIVE OUT',BB(80),LIME+(255,))
    img.alpha_composite(ov); d=ImageDraw.Draw(img)
    # runner + trail
    if p!='OUTRO':
        for j in range(14):
            sj=max(0,runner_s(t-j*0.05)); x,y,_=pos(sj); r=16-j
            if r>2: d.ellipse((x-r,y-r,x+r,y+r),fill=(198,255,58,int(220-j*14)))
        x,y,a=pos(s); d.ellipse((x-22,y-22,x+22,y+22),fill=LIME,outline=(10,18,34),width=5)
        d.polygon([(x+30*math.cos(a),y+30*math.sin(a)),(x+14*math.cos(a+2.3),y+14*math.sin(a+2.3)),(x+14*math.cos(a-2.3),y+14*math.sin(a-2.3))],fill=WHT)
    # insets
    if p=='L1' and t>S('L1',4)-0.2:
        k=eback((t-S('L1',4)+0.2)/0.35); sw=math.sin(t*9)
        inset(img,230,1280,175*k if k>0.05 else 10,'LEFT ARM LOW',lambda dd,cx,cy: fig(dd,cx,cy+10,1.25,8+6*sw,40-35*sw))
    if p=='L2' and t>S('L2',2)-0.2:
        k=eback((t-S('L2',2)+0.2)/0.35)
        def two(dd,cx,cy):
            fig(dd,cx-60,cy+5,0.85,10,30,tilt=-24,col=RED,w=6); dd.line([(cx-110,cy-80),(cx-10,cy+80)],fill=RED,width=8); dd.line([(cx-10,cy-80),(cx-110,cy+80)],fill=RED,width=8)
            fig(dd,cx+65,cy+5,0.85,10,30,tilt=-8,col=LIME,w=6)
        inset(img,250,1280,190*max(0.05,k),"DON'T TIP · ROTATE",two)
    if p=='L3' and t>S('L3',2)-0.2:
        k=eback((t-S('L3',2)+0.2)/0.35); sw=math.sin(t*11)
        inset(img,230,1280,175*max(0.05,k),'STAND TALL',lambda dd,cx,cy: fig(dd,cx,cy+10,1.25,20-25*sw,20+25*sw))
    if p in ('L1','L2','L3'): slingshot_hud(img,t,ten,t>=S('L3',2))
    d=ImageDraw.Draw(img)
    # hook titles
    if p=='HOOK':
        k=eo((t-0.3)/0.4); txt(d,(W/2,250),'COMING OFF',BB(int(120*k)+1),WHT,sw=4,sf=NAVY); txt(d,(W/2,360),'THE CURVE?',BB(int(120*k)+1),RED,sw=4,sf=NAVY)
        k2=eback((t-S('HOOK',1))/0.4)
        if k2>0:
            ov=Image.new('RGBA',(W,H),(6,10,20,int(170*min(1,k2)))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
            txt(d,(W/2,780),'THE',BB(int(110*k2)+1),WHT); txt(d,(W/2,930),'SLINGSHOT',BB(int(230*k2)+1),LIME,sw=6,sf=NAVY); txt(d,(W/2,1080),'METHOD',BB(int(110*k2)+1),WHT)
            for i,wd in enumerate(['LOAD','AIM','RELEASE']):
                kk=eback((t-S('HOOK',2)-i*0.35)/0.3)
                if kk>0: txt(d,(W/2+(i-1)*310,1260),wd,BB(int(90*kk)+1),OR if i==2 else WHT)
    if p=='OUTRO':
        k=eback((t-S('OUTRO',0)+0.6)/0.4)
        ov=Image.new('RGBA',(W,H),(6,10,20,int(200*cl(k)))); img.alpha_composite(ov); d=ImageDraw.Draw(img)
        txt(d,(W/2,520),'DROP YOUR',BB(int(120*k)+1),WHT); txt(d,(W/2,680),'200 SPLIT',BB(int(210*k)+1),LIME); txt(d,(W/2,820),'IN THE COMMENTS',BB(int(90*k)+1),WHT)
        kf=eback((t-S('OUTRO',1))/0.4)
        if kf>0:
            f=BB(int(86*kf*(1+0.04*math.sin(t*8)))+1); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
            d.rounded_rectangle((W/2-tw/2-40,1100-60*kf,W/2+tw/2+40,1100+60*kf),60,fill=OR); txt(d,(W/2,1104),'FOLLOW SLIDER ACADEMY',f,NAVY)
    # brand
    d.text((40,70),'SLIDER',font=BB(64),fill=WHT,anchor='lm'); d.text((42,122),'ACADEMY',font=RU(26),fill=OR,anchor='lm')
    caption(img,t); card(img,t)
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.3: a*=t/0.3
    if t>DUR-0.5: a*=cl((DUR-t)/0.5)
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save('fr/%05d.jpg'%fi,quality=92)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only)
