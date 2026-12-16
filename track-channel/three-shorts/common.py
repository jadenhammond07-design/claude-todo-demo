# shared engine for the three Slider Academy Shorts (1080x1920 @30). Each short sets a THEME and part graphics.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',max(1,int(s)))
RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',max(1,int(s)))
BB=lambda s:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',max(1,int(s)))
def cl(x,a=0,b=1): return max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def eb(x):
    x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
TL=json.load(open('tl.json')); DUR=TL['dur']; N=int(DUR*FPS)
sent=[e for e in TL['tl'] if 'text' in e]; cards=[e for e in TL['tl'] if 'card' in e]
def S(p,i=0): return [e for e in sent if e['part']==p][i]['t0']
CARDED={n for n,c,_ in json.load(open('script.json')) if c}
def part_at(t):
    p='HOOK'
    for e in sent:
        if e['t0']-(0.8 if e['part'] in CARDED else 0.1)<=t: p=e['part']
    return p
def build_caps(repl):
    CH=[]
    for e in sent:
        s=e['text']
        for a,b in repl: s=s.replace(a,b)
        w=s.split(); g=[w[i:i+3] for i in range(0,len(w),3)]
        tot=sum(len(' '.join(x)) for x in g); t=e['t0']
        for x in g:
            dt=(e['t1']-e['t0'])*len(' '.join(x))/tot; CH.append((t,t+dt,' '.join(x).upper())); t+=dt
    return CH
def caption(img,t,CH,KEY,th):
    for a,b,s in CH:
        if a<=t<b:
            k=eo((t-a)/0.12); f=AN(96*(0.85+0.15*k)); d=ImageDraw.Draw(img)
            words=s.split(); tw=sum(d.textlength(x+' ',font=f) for x in words)-d.textlength(' ',font=f)
            x=W/2-tw/2; y=th.get('capy',1700)
            if th.get('capbox'): d.rounded_rectangle((W/2-tw/2-30,y-62,W/2+tw/2+30,y+62),24,fill=th['capbox'])
            for wd in words:
                c=th['acc'] if any(k_ in wd.strip('.,!?') for k_ in KEY) else th['cap']
                d.text((x,y),wd,font=f,fill=c,anchor='lm',stroke_width=th.get('capsw',7),stroke_fill=th.get('capsf',(0,0,0))); x+=d.textlength(wd+' ',font=f)
            return
def card(img,t,th):
    for c in cards:
        u=(t-c['t'])/0.75
        if 0<=u<1:
            a=eio(u/0.2) if u<0.8 else eio((1-u)/0.2)
            ov=Image.new('RGBA',(W,H),th['dim']+(int(215*a),)); img.alpha_composite(ov); d=ImageDraw.Draw(img)
            top,bot=c['card'].split(' · ')
            th['cardfx'](img,d,u,top,bot)
def run(frame):
    from multiprocessing import Pool
    os.makedirs('fr',exist_ok=True)
    only=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
    with Pool(8) as P: P.map(frame,only)
def finish(img,t,fi):
    a=np.array(img.convert('RGB')).astype(np.float32)
    if t<0.2: a*=0.4+0.6*t/0.2
    if t>DUR-0.4: a*=cl((DUR-t)/0.4)
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save('fr/%05d.jpg'%fi,quality=92)
def logo(d,x,y,c1,c2):
    d.text((x,y),'SLIDER',font=AN(54),fill=c1,anchor='lm'); d.text((x+2,y+46),'ACADEMY',font=RU(22),fill=c2,anchor='lm')
