import json, sys, os, math, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageChops
NOCAM={'card','black','follow','board','pov','title','phone','note','countdown','times','phases','plan'}
import eng
from eng import W,H,FPS,F,OR
from scenes2 import SC
TL=json.load(open('tl.json')); EV=TL['tl']; DUR=TL['dur']
for i,e in enumerate(EV): e['end']=EV[i+1]['t0'] if i+1<len(EV) else DUR
WHO={'M':'M','MI':'M','MS':'M','D':'D','C':'C','T':'T','CO':'T'}
COL={'N':(255,255,255),'M':(255,170,90),'MI':(255,150,60),'MS':(255,90,40),'D':(255,120,130),'C':(255,230,120),'T':(255,230,120),'A':(150,210,255),'CO':(140,200,255),'K1':(255,255,140),'K2':(255,255,140)}
CAPS=[]
for e in EV:
    for s in e.get('sub',[]):
        w=s['text'].split(); ch=[]; cur=[]
        for x in w:
            cur.append(x)
            if len(cur)>=5 or x[-1] in '.!?,' and len(cur)>=2: ch.append(' '.join(cur)); cur=[]
        if cur: ch.append(' '.join(cur))
        tot=sum(len(c) for c in ch); t=s['t0']
        for c in ch:
            d=(s['t1']-s['t0'])*len(c)/tot; CAPS.append((t,t+d,c,e['v'],e['s'].get('k'))); t+=d
def find(t):
    for e in EV:
        if e['t0']<=t<e['end']: return e
    return EV[-1]
def frame(f):
    t=f/FPS; e=find(t); s=e['s']; u=t-e['t0']; dur=e['end']-e['t0']
    ctx={'t':t}
    for sb in e.get('sub',[]):
        if sb['t0']-.1<=t<=sb['t1']+.3:
            ctx['text']=sb['text']; ctx['spk']=WHO.get(e['v']); ctx['talk']=abs(math.sin(t*17))*.8+.2*abs(math.sin(t*5.3))
    if s.get('sp'): ctx['text']=ctx.get('text') if e['v'] in ('T','M') else None
    cv=SC[s['k']](s,u,dur,ctx)
    k=s['k']; i=EV.index(e)
    if k not in NOCAM:
        pp=min(1,u/max(dur,.1)); cv=eng.zoom(cv,1.035+.045*pp,W/2+math.sin(i*1.7)*120*(pp-.5),H/2+math.cos(i*2.3)*50*(pp-.5))
    if u<.22 and not e.get('card') and k not in('black','pov','face','impact','gun','title') and i%2==0:
        q=1-u/.22; q=q*q; dx=int(q*620*(1 if i%4==0 else -1)); sm=cv.resize((max(8,int(W/(1+q*40))),H),Image.BILINEAR).resize((W,H),Image.BILINEAR)
        cv=Image.blend(cv,sm,min(1,q*1.6)); cv=ImageChops.offset(cv,dx,0)
    elif u<.1 and not e.get('card') and k not in('black','pov','face'): cv=eng.flash(cv,.35*(1-u/.1))
    bub=s['k']=='talk' or (s['k']=='shadow' and s.get('m')=='talk')
    for a,b,c,v,k in CAPS:
        if a<=t<b and not bub:
            d=ImageDraw.Draw(cv); fz=60 if v=='MS' else 52
            d.text((W/2,1000),c.upper() if v in('MI','MS') else c,font=F('RussoOne',fz),fill=COL[v],anchor='mm',stroke_width=6,stroke_fill=(0,0,0))
            break
    return cv
def sheet(out='sheet.jpg',step=None):
    fr=[int((e['t0']+min(1.2,(e['end']-e['t0'])*.6))*FPS) for e in EV]
    with Pool(4) as p: ims=p.map(frame,fr)
    cols=8; rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(cols*320,rows*180))
    for i,im in enumerate(ims):
        S.paste(im.resize((320,180)),((i%cols)*320,(i//cols)*180)); ImageDraw.Draw(S).text(((i%cols)*320+6,(i//cols)*180+4),str(i),fill=(255,255,0))
    S.save(out,quality=85)
def seg(k):
    a=k*300; b=min(int(DUR*FPS),a+300); fn=f'seg/{k:03d}.mp4'
    if os.path.exists(fn): return
    pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',fn+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): pr.stdin.write(frame(f).tobytes())
    pr.stdin.close(); pr.wait(); os.rename(fn+'.tmp.mp4',fn)
if __name__=='__main__':
    if sys.argv[1]=='sheet': sheet(*sys.argv[2:3])
    elif sys.argv[1]=='frames':
        for f in sys.argv[3:]: frame(int(float(f)*FPS)).save(f'{sys.argv[2]}_{f}.jpg')
    elif sys.argv[1]=='video':
        os.makedirs('seg',exist_ok=True); n=int(DUR*FPS)//300+1
        ks=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(n)
        with Pool(4) as p: p.map(seg,ks)
