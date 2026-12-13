import json, math, os, sys, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FPS=30; W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bi':lambda:ImageFont.truetype(I+'Inter-BlackItalic.otf',s),'eb':lambda:ImageFont.truetype(I+'Inter-ExtraBold.otf',s),'an':lambda:ImageFont.truetype('/root/.fonts/Anton.ttf',s)}[kind]()
    return _fc[k]
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50); GRN=(80,230,120)
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']
cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def paste(base,lay,sc,cx,cy,alpha=1.0):
    if sc<=.01 or alpha<=.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def fitf(k,s,t,mw):
    while font(k,s).getlength(t)>mw and s>20: s-=6
    return font(k,s)
exec(open('nums.py').read())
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
# gradient for readability
G=np.zeros((H,W,4),np.uint8); y=np.arange(H)[:,None]
G[...,3]=np.clip(np.maximum(200*(1-y/900),0)+np.maximum(170*(y-1250)/670,0),0,215).astype(np.uint8)
GRAD=Image.fromarray(G,'RGBA')
def stamp(img,text,col,tt,y=1120):
    if tt<0: return
    k=back(tt/.22); f=fitf('bi',96,text,900); tw=f.getlength(text); L=Image.new('RGBA',(int(tw+110),190),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([10,15,L.width-10,175],18,fill=col+(235,),outline=WH,width=6); txt(d,(L.width/2,95),text,f,sw=4)
    L=L.rotate(-4,expand=True,resample=Image.BICUBIC); sh=math.sin(tt*60)*10*max(0,1-tt/.35)
    paste(img,L,(1.6-.6*k) if tt<.22 else 1,W/2+sh,y,alpha=cl(tt/.08))
def pill(img,text,col,tt,y):
    if tt<0: return
    k=back(tt/.25); f=fitf('bi',58,text,900); w=f.getlength(text); L=Image.new('RGBA',(int(w+90),120),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([5,5,L.width-5,115],55,fill=col+(240,)); txt(d,(L.width/2,60),text,f,sw=3)
    paste(img,L,.6+.4*k,W/2,y,alpha=cl(tt/.1))
R={'r5':(5,'KISHANE THOMPSON',[(1,'9.75 · OLYMPIC SILVER',OR)],'ASAFA POWELL',GRN),
   'r4':(4,'LETSILE TEBOGO',[(1,'OLYMPIC 200m CHAMP',OR)],'BOLT OF THE 200',(40,120,255)),
   'r3':(3,'JORDAN ANTHONY',[(1,'FOOTBALL → 6.41 WORLD GOLD',OR)],'CHRISTIAN COLEMAN',(170,60,255)),
   'r2':(2,'TATE TAYLOR',[(1,'9.92 · HS RECORD',OR),(3,'BOLT 21 · TATE 17',RED)],'TYSON GAY',OR),
   'r1':(1,'GOUT GOUT',[(1,'19.67 AT AGE 18',OR),(2,'BOLT AT 17: 19.93',RED)],'USAIN BOLT',GRN)}
def rank(img,s,tb):
    r,nm,stats,nx,col=R[s['beat']]; d=ImageDraw.Draw(img)
    k=back(tb/.25); L=Image.new('RGBA',(1040,300),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle([10,10,1030,290],28,fill=(12,12,16,235),outline=col,width=7)
    txt(g,(150,150),f'#{r}',font('an',230),fill=col,sw=6)
    txt(g,(640,150),nm.replace(' ','\n',1) if len(nm)>12 else nm,fitf('an',120,max(nm.split(),key=len) if len(nm)>12 else nm,640),sw=5,anchor='mm') if False else None
    parts=nm.split(' ',1) if len(nm)>12 else [nm]
    if len(parts)==2:
        f=fitf('an',118,max(parts,key=len),650); txt(g,(620,92),parts[0],f,sw=4); txt(g,(620,212),parts[1],f,sw=4)
    else: txt(g,(620,150),nm,fitf('an',150,nm,650),sw=4)
    paste(img,L,.6+.4*k,W/2,330,alpha=cl(tb/.1))
    cur=None
    for i,tx,c in stats:
        if tb>=st(s,i)-.05: cur=(tx,c,tb-st(s,i)+.05)
    ts=wt(s,'next '+nx.split()[0])+.15
    if cur and tb<ts: pill(img,cur[0],cur[1],cur[2],560)
    if tb>=ts:
        tt=tb-ts; kk=back(tt/.22)
        txt(d,(W/2,560),'THE NEXT',font('an',96),sw=6)
        P=Image.new('RGBA',(1060,240),(0,0,0,0)); g=ImageDraw.Draw(P); txt(g,(530,120),nx,fitf('an',190,nx,1000),fill=col if col!=(170,60,255) else OR,sw=10)
        sh=math.sin(tt*60)*12*max(0,1-tt/.35); paste(img,P,(1.7-.7*kk) if tt<.22 else 1,W/2+sh,720,alpha=cl(tt/.06))
        if tt<.12: img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(120*(1-tt/.12)))))
def over(img,s,tb):
    b=s['beat']; d=ImageDraw.Draw(img)
    if b in R: rank(img,s,tb)
    elif b=='hook':
        k=back(tb/.25); L=Image.new('RGBA',(1060,420),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(530,90),"WHO'S THE NEXT",font('an',120),sw=6); txt(g,(530,280),'USAIN BOLT?',font('an',210),fill=OR,sw=9)
        paste(img,L,(1.8-.8*k) if tb<.25 else 1,W/2,400,alpha=cl(tb/.08))
        if tb>st(s,1): pill(img,'TOP 5 · RANKED',OR,tb-st(s,1),680)
        if tb>st(s,2): stamp(img,"YOU'LL HATE MY #1",RED,tb-st(s,2))
    elif b=='hm':
        k=back(tb/.25); txt(d,(W/2,300),'THE SOPHOMORE',font('an',130),sw=6)
        pill(img,'9.88 IN 100m',OR,tb-.2,470)
        if tb>st(s,1): pill(img,'WIND-AIDED',RED,tb-st(s,1),610)
        if tb>st(s,2): stamp(img,'WATCH HIM',OR,tb-st(s,2))
    elif b=='cta':
        k=back(tb/.25); L=Image.new('RGBA',(1060,300),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(530,150),"WHO'S YOUR #1?",font('an',150),fill=OR,sw=8)
        paste(img,L,(1.6-.6*k) if tb<.25 else 1,W/2,360)
        if tb>st(s,1): pill(img,'COMMENT IT ↓',(30,30,36),tb-st(s,1),560)
        if tb>st(s,2):
            tt=tb-st(s,2); kk=back(tt/.3); pul=1+.04*math.sin(tt*8)
            Bt=Image.new('RGBA',(700,170),(0,0,0,0)); g=ImageDraw.Draw(Bt); g.rounded_rectangle([5,5,695,165],80,fill=RED); txt(g,(350,85),'FOLLOW',font('bi',90))
            paste(img,Bt,kk*pul,W/2,1100); txt(d,(W/2,1240),'OR NEVER PR AGAIN!',font('bi',60),sw=6)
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
            d=ImageDraw.Draw(img); ws=[w.upper() for w in c['w']]; f=font('bi',88)
            while sum(f.getlength(w) for w in ws)+f.getlength(' ')*(len(ws)-1)>980: f=font('bi',f.size-4)
            k=back((t-c['t0'])/.15); sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; x=W/2-(sum(wl)+sp*(len(ws)-1))/2; y=1450-(1-k)*20
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04; txt(d,(x,y),w,f,fill=OR if cur else WH,anchor='lm',sw=10); x+=wd+sp
            return
def chrome(img):
    d=ImageDraw.Draw(img); f=font('bi',40); txt(d,(W/2-f.getlength(' ACADEMY')/2,105),'SLIDER',f,sw=4); txt(d,(W/2+f.getlength('SLIDER ')/2,105),'ACADEMY',f,fill=OR,sw=4)
FS=[None]*(int(math.ceil(DUR*FPS))+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]
    try: img=Image.open('fr/%04d.jpg'%f).convert('RGBA')
    except Exception: img=Image.new('RGBA',(W,H),(40,0,0,255))
    img.alpha_composite(GRAD); over(img,s,t-s['bt0'])
    if f-s['f0']<3 and f>0: img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(90*(1-(f-s['f0'])/3)))))
    caption(img,t); chrome(img); return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=85)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); o=sys.stdout.buffer
        for f in range(a,b): o.write(frame(f).tobytes())
