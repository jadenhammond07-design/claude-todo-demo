import json, math, os, sys, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FPS=30; W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bi':lambda:ImageFont.truetype(I+'Inter-BlackItalic.otf',s),'eb':lambda:ImageFont.truetype(I+'Inter-ExtraBold.otf',s),'be':lambda:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',s)}[kind]()
    return _fc[k]
CY=(0,220,255); WH=(255,255,255); RED=(255,55,70); YL=(255,215,0); NV=(6,14,30)
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']
cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def paste(base,lay,sc,cx,cy,alpha=1.0):
    if sc<=.01 or alpha<=.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def fitf(k,s,t,mw):
    while font(k,s).getlength(t)>mw and s>20: s-=6
    return font(k,s)
NUMS=[('four hundred','400'),('two hundred','200'),('Forty three oh three','43.03'),('ten seconds','10 seconds'),('two seconds','2 seconds'),('lane eight','lane 8'),('hundred','100')]
def numify(s):
    for a,b in NUMS: s=re.sub(r'\b'+a+r'\b',b,s)
    return s
def st(s,k): return s['sent'][min(k,len(s['sent'])-1)]['t0']-s['bt0']
def wt(s,word,dflt=99):
    w=word.lower()
    for se in s['sent']:
        tx=se['text'].lower(); i=tx.find(w)
        if i>=0: return se['t0']-s['bt0']+(se['t1']-se['t0'])*i/max(1,len(tx))
    return dflt
G=np.zeros((H,W,4),np.uint8); y=np.arange(H)[:,None]
G[...,:3]=NV; G[...,3]=np.clip(np.maximum(225*(1-y/950),0)+np.maximum(150*(y-1300)/620,0),0,225).astype(np.uint8)
GRAD=Image.fromarray(G,'RGBA')
def slab(img,text,col,tt,y,tc=WH,size=150,rot=0):
    # bold color slab with text; slides in from left
    if tt<0: return
    k=eo(tt/.25); f=fitf('be',size,text,940); w=f.getlength(text)
    L=Image.new('RGBA',(int(w+80),size+40),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.polygon([(20,0),(L.width,0),(L.width-20,L.height),(0,L.height)],fill=col+(245,)); txt(d,(L.width/2,L.height/2+6),text,f,fill=tc)
    if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
    x=-L.width/2+(W/2+L.width/2)*k
    paste(img,L,1,x,y,alpha=cl(tt/.08))
def chip(img,text,tt,y,col=CY,tc=NV):
    if tt<0: return
    k=back(tt/.25); f=font('eb',48); w=f.getlength(text); L=Image.new('RGBA',(int(w+70),96),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rectangle([0,0,L.width,96],fill=col+(240,)); txt(d,(L.width/2,48),text,f,fill=tc)
    paste(img,L,.7+.3*k,W/2,y,alpha=cl(tt/.1))
# ---- track map ----
CX,CYY=W/2,330; RR=120; LS=330
def tpos(m):
    m=m%400; seg=int(m//100); u=(m%100)/100
    if seg==0: a=math.pi/2-math.pi*u; return (CX+LS/2+RR*math.cos(a),CYY+RR*math.sin(a))
    if seg==1: return (CX+LS/2-LS*u,CYY-RR)
    if seg==2: a=-math.pi/2-math.pi*u; return (CX-LS/2+RR*math.cos(a),CYY+RR*math.sin(a))
    return (CX-LS/2+LS*u,CYY+RR)
PH=[('0–100','ATTACK',RED),('100–200','FLOAT',CY),('200–300','PUSH THE CURVE',YL),('300–400','FORM WINS',WH)]
def trackmap(img,m,cur,tt):
    d=ImageDraw.Draw(img); k=eo(tt/.3)
    d.rounded_rectangle([CX-LS/2-RR-50,CYY-RR-50,CX+LS/2+RR+50,CYY+RR+50],40,fill=(6,14,30,int(210*k)))
    for i in range(4):
        pts=[tpos(i*100+j*2.5) for j in range(41)]
        col=PH[i][2] if (m>=i*100) else (70,80,100)
        d.line(pts,fill=col,width=18 if i==cur else 12,joint='curve')
    x,y=tpos(min(m,399.9)); r=22+4*math.sin(tt*10)
    d.ellipse([x-r,y-r,x+r,y+r],fill=WH,outline=NV,width=5)
    fx,fy=tpos(0); d.line([(fx,fy-28),(fx,fy+28)],fill=WH,width=6)
    if cur is not None:
        a,lab,col=PH[cur]; txt(d,(CX,CYY-20),a,font('be',70),fill=(200,210,230)); txt(d,(CX,CYY+45),'METERS',font('eb',30),fill=(150,160,180))
        f=fitf('be',150,lab,1000); txt(d,(W/2,640),lab,f,fill=col,sw=8,sf=NV)
def fuel(img,v,tt,y=720,lab='FAST FUEL'):
    d=ImageDraw.Draw(img); k=eo(tt/.3); x0,x1=190,890
    txt(d,(x0,y-55),lab,font('eb',40),anchor='lm',fill=WH)
    d.rounded_rectangle([x0,y-26,x1,y+26],26,fill=(20,26,40,int(230*k)),outline=WH,width=4)
    col=CY if v>.5 else (YL if v>.2 else RED)
    if v>0.01: d.rounded_rectangle([x0+6,y-20,x0+6+(x1-x0-12)*v,y+20],20,fill=col)
    txt(d,(x1,y-55),f'{int(v*100)}%',font('be',60),anchor='rm',fill=col)
def over(img,s,tb):
    b=s['beat']; d=ImageDraw.Draw(img)
    if b=='hook':
        slab(img,'DYING AT 300m?',RED,tb,330,size=170)
        fuel(img,max(0,1-tb/2.2),tb,620)
        if tb>st(s,1): slab(img,'NOT ANYMORE',CY,tb-st(s,1),900,tc=NV,size=130,rot=3)
    elif b=='why':
        slab(img,'NOT OUT OF SHAPE',(40,50,70),tb,300,size=120)
        if tb>st(s,1): slab(img,'YOU WENT OUT TOO FAST',RED,tb-st(s,1),460,size=110)
        t2=st(s,2)
        if tb>t2: fuel(img,max(0,1-(tb-t2)/2.5),tb-t2,700,'FAST FUEL ≈ 10 SEC')
    elif b in ('p1','p2','p3','p4'):
        i=int(b[1])-1; dur=s['sent'][-1]['t1']-s['bt0']; m=i*100+100*cl((tb-.3)/max(1,dur-.6))
        trackmap(img,m,i,tb)
        cues={'p1':[(2,'DRIVE OUT HARD')],'p2':[(1,'FACE · HANDS · SHOULDERS')],'p3':[(1,'EVERYONE SLOWS HERE'),(2,'YOU HUNT')],'p4':[(1,'KNEES · ARMS · TALL')]}[b]
        cur=None
        for k2,t in cues:
            if tb>=st(s,k2): cur=(t,tb-st(s,k2))
        if cur: chip(img,cur[0],cur[1],770)
    elif b=='mist':
        slab(img,'BIGGEST MISTAKE',RED,tb,400,size=170,rot=-3); 
        if tb>st(s,1): yy=620+20*math.sin(tb*8); d.polygon([(W/2-45,yy-90),(W/2+45,yy-90),(W/2+45,yy),(W/2+100,yy),(W/2,yy+100),(W/2-100,yy),(W/2-45,yy)],fill=WH)
    elif b=='rule':
        txt(d,(W/2,230),'SPLIT CHECK',font('be',130),fill=CY,sw=6,sf=NV)
        t1=wt(s,'second two',.5); x0,x1=150,930
        for j,(lab,frac,col,tt) in enumerate([('1ST 200',.88,CY,tb-t1+.3),('2ND 200',1.0,YL,tb-wt(s,'two seconds',1.5))]):
            if tt<0: continue
            yy=400+j*170; k=eo(tt/.5); txt(d,(x0,yy-60),lab,font('eb',44),anchor='lm')
            d.rounded_rectangle([x0,yy-30,x0+(x1-x0)*frac*k,yy+30],12,fill=col)
            if j==1 and k>.9: txt(d,(x1,yy-60),'+2 SEC',font('be',72),fill=YL,anchor='rm')
        if tb>st(s,2): slab(img,'WAY MORE = TOO FAST',RED,tb-st(s,2),820,size=110)
    elif b=='wayde':
        chip(img,'WAYDE VAN NIEKERK · RIO 2016',tb,230,col=(30,40,60),tc=WH)
        if tb>wt(s,'lane eight',1): slab(img,'FROM LANE 8',YL,tb-wt(s,'lane eight',1),390,tc=NV,size=140)
        tw=wt(s,'forty three',2)
        if tw<tb:
            k=back((tb-tw)/.25); L=Image.new('RGBA',(1000,330),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(500,165),'43.03',font('be',330),fill=WH,sw=10,sf=NV)
            paste(img,L,(1.6-.6*k) if tb-tw<.25 else 1,W/2,640)
        if tb>st(s,2): chip(img,'WORLD RECORD · PACE WINS',tb-st(s,2),860)
    elif b=='cta':
        slab(img,'SAVE THIS',CY,tb,330,tc=NV,size=180)
        if tb>st(s,1):
            tt=tb-st(s,1); kk=back(tt/.3); pul=1+.04*math.sin(tt*8)
            Bt=Image.new('RGBA',(700,170),(0,0,0,0)); g=ImageDraw.Draw(Bt); g.rectangle([0,0,700,170],fill=RED); txt(g,(350,90),'FOLLOW',font('be',130))
            paste(img,Bt,kk*pul,W/2,620); txt(d,(W/2,770),'AND OWN YOUR RACE',font('be',90),fill=WH,sw=6,sf=NV)
CH=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; times=[]
        for w in ws: times.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        times.append(s['t1'])
        for i in range(0,n,3): CH.append({'w':ws[i:i+3],'ts':times[i:i+4],'t0':times[i]-.05,'t1':times[min(n,i+3)]})
for i,c in enumerate(CH): nx=CH[i+1]['t0'] if i+1<len(CH) else c['t1']+.6; c['hide']=min(nx,c['t1']+.5)
def caption(img,t):
    for c in CH:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); ws=[w.upper() for w in c['w']]; f=font('be',120)
            while sum(f.getlength(w) for w in ws)+f.getlength(' ')*(len(ws)-1)>940: f=font('be',f.size-4)
            sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; tot=sum(wl)+sp*(len(ws)-1); x=W/2-tot/2; y=1400
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04
                if cur: d.rectangle([x-12,y-66,x+wd+12,y+62],fill=CY)
                txt(d,(x,y),w,f,fill=NV if cur else WH,anchor='lm',sw=0 if cur else 7,sf=NV); x+=wd+sp
            return
def chrome(img):
    d=ImageDraw.Draw(img); f=font('be',46); txt(d,(60,80),'SLIDER',f,anchor='lm'); txt(d,(60+f.getlength('SLIDER '),80),'ACADEMY',f,fill=CY,anchor='lm')
FS=[None]*(int(math.ceil(DUR*FPS))+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]
    try: img=Image.open('fr/%04d.jpg'%f).convert('RGBA')
    except Exception: img=Image.new('RGBA',(W,H),(0,20,40,255))
    img.alpha_composite(GRAD); over(img,s,t-s['bt0'])
    if f-s['f0']<4 and f>0:  # cyan wipe transition instead of white flash
        u=(f-s['f0'])/4; d=ImageDraw.Draw(img); x=W*u*1.3; d.polygon([(x-300,0),(x,0),(x-200,H),(x-500,H)],fill=CY+(160,))
    caption(img,t); chrome(img); return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=85)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); o=sys.stdout.buffer
        for f in range(a,b): o.write(frame(f).tobytes())
