# Slider Academy: Adidas vs Nike vs New Balance Nationals (1080x1920, 30fps)
import json, math, os, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
W,H,FPS=1080,1920,30
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
F=lambda n,s: ImageFont.truetype('/root/.fonts/'+n,s)
AN=lambda s:F('Anton.ttf',s); RU=lambda s:F('RussoOne.ttf',s); BB=lambda s:F('BebasNeue.ttf',s)
OR=(255,122,26); WH=(245,245,245)
COL={'NIKE':(235,235,235),'NB':(226,48,58),'ADI':(47,123,255)}
NAME={'NIKE':'NIKE','NB':'NEW BALANCE','ADI':'ADIDAS'}
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eback(x):
    x=cl(x); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-0.8<=t: p=e['part']
    return p
def part_start(p): return min(e['t0'] for e in sent if e['part']==p)
def sidx(p,i):  # start time of i-th sentence of part p
    L=[e for e in sent if e['part']==p]; return L[min(i,len(L)-1)]['t0']
PS={p:part_start(p) for p in ['HOOK','NIKE','NB','ADI','PICK','OUTRO']}
ROWS={
 'NIKE':[(2,'WHERE','HAYWARD FIELD · EUGENE, OR'),(4,'DIVISIONS','CHAMPIONSHIP + EMERGING ELITE'),(5,'HOW YOU GET IN','QUALIFYING MARK REQUIRED'),(6,'THE VIBE','BIGGEST STAGE IN THE COUNTRY')],
 'NB':[(2,'WHERE','FRANKLIN FIELD · PHILADELPHIA'),(3,'WHEN','SAME WEEKEND AS NIKE'),(4,'HOW YOU GET IN','A + B STANDARDS · FRESHMAN EVENTS'),(5,'2025','QUINCY WILSON · 6TH NATIONAL TITLE')],
 'ADI':[(2,'WHERE','NC A&T · GREENSBORO, NC (HBCU)'),(4,'HOW YOU GET IN','RAN AT STATE? YOU\'RE IN (NATIONAL ELITE)'),(5,'STANDARDS','REAL, REACHABLE STANDARDS'),(6,'WHO IT\'S FOR','NOT JUST THE TOP 1%')],
}
SCORE=[('STAGE',(10,9,7)),('COMPETITION',(10,10,8)),('ACCESS',(4,5,10)),('EXPOSURE',(7,7,9))]
# ---------- static background
def make_bg():
    a=np.zeros((H,W,3),np.float32)
    yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx-W/2)/900)**2+((yy-700)/1000)**2))
    a[...,0]=10+30*g; a[...,1]=10+14*g; a[...,2]=14+8*g
    return a
BG=make_bg()
def lanes(d,t):
    for i in range(-6,8):
        x0=W/2+i*170; x1=W/2+i*640
        d.line([(x0,1050),(x1,H)],fill=(255,122,26,28),width=4)
    off=(t*420)%140
    for k in range(12):
        y=1050+((k*140+off)**1.35)/6
        if y<H: d.line([(0,y),(W,y)],fill=(255,255,255,10),width=2)
def text_c(d,xy,txt,font,fill,stroke=0,sf=(0,0,0)):
    d.text(xy,txt,font=font,fill=fill,anchor='mm',stroke_width=stroke,stroke_fill=sf)
def chip(img,cx,cy,txt,font,bg,fg,a=1.0,pad=34,h=None):
    d0=ImageDraw.Draw(img); tw=d0.textlength(txt,font=font); h=h or font.size+30
    L=Image.new('RGBA',(int(tw+2*pad),h),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((0,0,L.width-1,h-1),h//2,fill=bg+(int(255*a),))
    d.text((L.width/2,h/2),txt,font=font,fill=fg+(int(255*a),),anchor='mm')
    img.alpha_composite(L,(int(cx-L.width/2),int(cy-h/2)))
def brandmark(img,a=1):
    d=ImageDraw.Draw(img)
    d.text((W/2,120),'SLIDER',font=AN(54),fill=WH+(int(230*a),),anchor='mm')
    d.text((W/2,168),'ACADEMY',font=RU(30),fill=OR+(int(255*a),),anchor='mm')
# ---------- captions (chunks of ~3 words, timed by characters)
CH=[]
for e in sent:
    words=e['text'].replace('twenty twenty five','2025').split()
    groups=[words[i:i+3] for i in range(0,len(words),3)]
    tot=sum(len(' '.join(g)) for g in groups); t=e['t0']
    for g in groups:
        dt=(e['t1']-e['t0'])*len(' '.join(g))/tot; CH.append((t,t+dt,' '.join(g).upper())); t+=dt
def caption(img,t):
    for a,b,txt in CH:
        if a<=t<b:
            k=eback((t-a)/0.12); f=AN(int(96*k)) if k>0.05 else AN(10)
            d=ImageDraw.Draw(img); words=txt.split()
            hi=words[-1] if words else ''
            text_c(d,(W/2,1560),txt,f,WH,stroke=9)
            return
# ---------- sections
def hook(img,t):
    d=ImageDraw.Draw(img)
    names=[('NIKE',COL['NIKE']),('NEW BALANCE',COL['NB']),('ADIDAS',COL['ADI'])]
    for i,(n,c) in enumerate(names):
        k=eback((t-0.35-i*0.45)/0.35)
        if k<=0: continue
        y=520+i*250; x=W/2+(1-k)*900*(1 if i%2 else -1)
        L=Image.new('RGBA',(900,190),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle((0,0,899,189),30,fill=(22,22,28,240),outline=c+(255,),width=6)
        dl.text((450,98),n,font=AN(120),fill=c+(255,),anchor='mm')
        img.alpha_composite(L,(int(x-450),int(y-95)))
        if i<2 and t>0.35+i*0.45+0.4:
            vk=eback((t-0.75-i*0.45)/0.3); text_c(d,(W/2,y+125),'VS',AN(int(70*vk)+1),OR,stroke=6)
    k=eo((t-2.2)/0.4)
    if k>0:
        L=Image.new('RGBA',(W,200),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.text((W/2,70),'WHICH NATIONALS',font=AN(92),fill=WH+(int(255*k),),anchor='mm',stroke_width=6,stroke_fill=(0,0,0))
        dl.text((W/2,160),'IS ACTUALLY THE BEST?',font=AN(80),fill=OR+(int(255*k),),anchor='mm',stroke_width=6,stroke_fill=(0,0,0))
        img.alpha_composite(L,(0,int(1180+(1-k)*60)))
def meet(img,t,p):
    t0=PS[p]; c=COL[p]; d=ImageDraw.Draw(img)
    k=eback((t-t0+0.3)/0.4)
    if k>0:
        title=NAME[p]; sub='OUTDOOR NATIONALS' if p!='ADI' else 'TRACK NATIONALS'
        f=AN(int(170*k)+1); text_c(d,(W/2,330),title,f,c,stroke=8)
        text_c(d,(W/2,450),sub,AN(int(64*k)+1),WH,stroke=5)
        d.rectangle((W/2-260*k,500,W/2+260*k,508),fill=OR)
    for j,(si,lab,val) in enumerate(ROWS[p]):
        ts=sidx(p,si)-0.1; kk=eo((t-ts)/0.35)
        if kk<=0: continue
        y=620+j*205; x=int((1-kk)*W)
        L=Image.new('RGBA',(980,175),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle((0,0,979,174),26,fill=(24,24,30,235))
        dl.rounded_rectangle((0,0,16,174),8,fill=c+(255,))
        dl.text((52,46),lab,font=RU(34),fill=OR+(255,),anchor='lm')
        fs=58
        while dl.textlength(val,font=AN(fs))>900: fs-=2
        dl.text((52,118),val,font=AN(fs),fill=WH+(255,),anchor='lm')
        img.alpha_composite(L,(50+x,y))
def pick(img,t):
    t0=PS['PICK']; d=ImageDraw.Draw(img)
    k=eback((t-t0+0.3)/0.4)
    text_c(d,(W/2,320),"SLIDER'S TAKE",AN(int(130*k)+1),OR,stroke=8)
    cols=[('NIKE',COL['NIKE']),('NB',COL['NB']),('ADIDAS',COL['ADI'])]
    xs=[400,640,880]
    hk=eo((t-t0)/0.4)
    for i,(n,c) in enumerate(cols):
        text_c(d,(xs[i],470),n,AN(64),c+(int(255*hk),),stroke=4)
    for r,(lab,vals) in enumerate(SCORE):
        ts=t0+0.4+r*0.45; kk=eo((t-ts)/0.4)
        if kk<=0: continue
        y=590+r*150
        d.text((60,y),lab,font=RU(36),fill=WH+(int(255*kk),),anchor='lm')
        for i,v in enumerate(vals):
            vv=v*eo((t-ts-0.1*i)/0.5)
            text_c(d,(xs[i],y),f'{vv:.0f}',AN(84),COL[['NIKE','NB','ADI'][i]]+(int(255*kk),),stroke=4)
    tot=[sum(v[i] for _,v in SCORE) for i in range(3)]
    kt=eo((t-t0-2.4)/0.4)
    if kt>0:
        d.line([(50,1170),(W-50,1170)],fill=OR+(int(255*kt),),width=4)
        d.text((60,1240),'TOTAL',font=RU(40),fill=OR+(int(255*kt),),anchor='lm')
        for i in range(3): text_c(d,(xs[i],1240),str(tot[i]),AN(96),COL[['NIKE','NB','ADI'][i]]+(int(255*kt),),stroke=5)
    kw=eback((t-PS['PICK']-2.9)/0.35)
    if kw>0:
        x=xs[2]; y=1240
        d.rounded_rectangle((x-110,y-80,x+110,y+80),24,outline=OR,width=int(6*min(1,kw)))
        text_c(d,(x,y-125),'WINNER',AN(int(50*kw)+1),OR,stroke=4)
def outro(img,t):
    t0=PS['OUTRO']; d=ImageDraw.Draw(img)
    k=eback((t-t0+0.2)/0.4)
    text_c(d,(W/2,330),'PICK ONE',AN(int(150*k)+1),WH,stroke=8)
    text_c(d,(W/2,460),'COMMENT BELOW',AN(int(80*k)+1),OR,stroke=6)
    for i,(n,p) in enumerate([('NIKE','NIKE'),('NEW BALANCE','NB'),('ADIDAS','ADI')]):
        kk=eback((t-t0-0.3-i*0.2)/0.35)
        if kk<=0: continue
        y=640+i*190; c=COL[p]
        L=Image.new('RGBA',(760,150),(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.rounded_rectangle((0,0,759,149),75,fill=(24,24,30,240),outline=c+(255,),width=6)
        dl.text((380,78),n,font=AN(84),fill=c+(255,),anchor='mm')
        L=L.resize((max(1,int(760*kk)),max(1,int(150*kk))))
        img.alpha_composite(L,(int(W/2-L.width/2),int(y-L.height/2)))
    kf=eback((t-sidx('OUTRO',2))/0.4)
    if kf>0:
        pul=1+0.04*math.sin(t*8)
        chip(img,W/2,1270,'FOLLOW SLIDER ACADEMY',AN(int(68*kf*pul)+1),OR,(10,10,14))
def wipe(img,t):
    for c in cards:
        u=(t-c['t'])/0.7
        if 0<=u<1:
            x=-W+eio(u*1.25)*2*W if u<0.8 else W*(1+(u-0.8)*5)
            x=(-1.2+2.4*eio(u))*W
            L=Image.new('RGBA',(W+400,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
            dl.polygon([(200,0),(W+400,0),(W+200,H),(0,H)],fill=OR+(255,))
            dl.text((L.width/2,H/2-40),c['card'].split(' · ')[0],font=AN(90),fill=(10,10,14),anchor='mm')
            dl.text((L.width/2,H/2+70),c['card'].split(' · ')[-1],font=AN(150),fill=(10,10,14),anchor='mm')
            img.alpha_composite(L,(int(x-200),0))
def frame(fi):
    t=fi/FPS
    img=Image.fromarray(BG.astype(np.uint8)).convert('RGBA')
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); lanes(ImageDraw.Draw(ov),t); img.alpha_composite(ov)
    brandmark(img)
    p=part_at(t)
    if p=='HOOK': hook(img,t)
    elif p in ROWS: meet(img,t,p)
    elif p=='PICK': pick(img,t)
    else: outro(img,t)
    caption(img,t)
    wipe(img,t)
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.3: a*=t/0.3
    if t>DUR-0.5: a*=cl((DUR-t)/0.5)
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save('fr/%05d.jpg'%fi,quality=92)
if __name__=='__main__':
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only)
    print(N)
