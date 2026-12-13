import json, math, os, sys, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FPS=30; W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bl':lambda:ImageFont.truetype(I+'Inter-Black.otf',s),'eb':lambda:ImageFont.truetype(I+'Inter-ExtraBold.otf',s),'an':lambda:ImageFont.truetype('/root/.fonts/Anton.ttf',s)}[kind]()
    return _fc[k]
LM=(200,255,0); WH=(255,255,255); RED=(255,60,60); CH=(16,17,20)
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']
cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def paste(base,lay,sc,cx,cy,alpha=1.0,rot=0):
    if sc<=.01 or alpha<=.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if rot: L2=L2.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def fitf(k,s,t,mw):
    while font(k,s).getlength(t)>mw and s>20: s-=4
    return font(k,s)
SHOE={n:Image.open(f'shoes/{n}.png') for n in ('nike','adi','puma')}
SHADOW={}
for n,im in SHOE.items():
    a=im.getchannel('A'); s=Image.new('RGBA',im.size,(0,0,0,0)); s.putalpha(a.point(lambda v:int(v*.6))); SHADOW[n]=s.filter(ImageFilter.GaussianBlur(18))
NUMS=[('two hundred fifty dollars','$250'),('two hundred dollars','$200'),('one eighty five','$185'),('four hundred','400'),('the hundred','the 100'),('six ounces','6 oz'),('seven ounces','7 oz'),('Maxfly 2','Maxfly 2'),('P R','PR'),('Number three','#3'),('Number two','#2'),('number one','#1')]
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
def bgimg(col):
    a=np.zeros((H,W,3),np.float32); a[:]=CH
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt((xx-W/2)**2+((yy-900)*.8)**2); g=np.clip(1-r/850,0,1)**2
    for i in range(3): a[...,i]+=g*col[i]*.55
    # subtle grid
    a[(yy%90)<2]+=10; a[(xx%90)<2]+=10
    return Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
BG={'nike':bgimg((255,70,90)),'adi':bgimg((200,255,0)),'puma':bgimg((255,120,0)),'verdict':bgimg((200,255,0))}
G=np.zeros((H,W,4),np.uint8); y=np.arange(H)[:,None]; G[...,:3]=CH
G[...,3]=np.clip(np.maximum(215*(1-y/900),0)+np.maximum(160*(y-1300)/620,0),0,220).astype(np.uint8); GRAD=Image.fromarray(G,'RGBA')
def tag(img,text,col,tt,y,tc=CH,size=64,rot=0):
    if tt<0: return
    k=back(tt/.22); f=fitf('bl',size,text,900); w=f.getlength(text); L=Image.new('RGBA',(int(w+70),size+46),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([0,0,L.width,L.height],14,fill=col+(245,)); txt(d,(L.width/2,L.height/2),text,f,fill=tc)
    paste(img,L,(1.5-.5*k) if tt<.22 else 1,W/2,y,alpha=cl(tt/.07),rot=rot)
def shoe(img,n,tt,cx,cy,sc=1.0,bob=True,t=0):
    if tt<0: return
    k=eo(tt/.45); x=cx+(1-k)*900; r=-8*(1-k)+ (math.sin(t*1.6)*1.5 if bob else 0); yb=cy+(math.sin(t*2.2)*10 if bob else 0)
    paste(img,SHADOW[n],sc*.95,x+10,cy+150*sc,alpha=.7*k)
    paste(img,SHOE[n],sc,x,yb,rot=r)
SPEC={'nike':('NIKE','MAXFLY 2',[('plate','PLATE','CARBON'),('air zoom','CUSHION','AIR ZOOM PODS'),('six ounces','WEIGHT','≈ 6 OZ'),('two hundred','PRICE','≈ $200')],('problem','FALLS APART FAST?',RED)),
      'adi':('ADIDAS','ADIZERO PRIME SP 4',[('plate','PLATE','CARBON'),('lightstrike','FOAM','LIGHTSTRIKE PRO'),('seven','WEIGHT','≈ 7 OZ  (HEAVIEST)'),('one eighty','PRICE','≈ $185  (CHEAPEST)')],None),
      'puma':('PUMA','EVOSPEED 400 NITRO ELITE 2',[('nitro foam','FOAM','NITRO ELITE'),('eight','PINS','8 PERMANENT'),('six ounces','WEIGHT','≈ 6 OZ'),('two hundred fifty','PRICE','$250  (MOST $$$)')],None)}
def g_shoe(img,s,tb,t):
    n=s['beat']; br,model,rows,con=SPEC[n]; d=ImageDraw.Draw(img)
    k=eo(tb/.3); txt(d,(W/2,215),br,font('an',150),fill=WH+(int(255*k),))
    txt(d,(W/2,320),model,fitf('bl',62,model,980),fill=LM+(int(255*k),))
    shoe(img,n,tb-.1,W/2,610,sc=1.08,t=t)
    for i,(w,lab,val) in enumerate(rows):
        tt=tb-wt(s,w,1+i)+.1
        if tt<0: continue
        kk=eo(tt/.3); yy=930+i*118; off=(1-kk)*-300
        d.rounded_rectangle([90+off,yy-48,990+off,yy+48],16,fill=(30,32,38,int(235*kk)),outline=(60,62,70),width=3)
        txt(d,(125+off,yy),lab,font('eb',38),fill=(160,165,175),anchor='lm')
        col=RED if ('MOST' in val or 'HEAVIEST' in val) else (LM if 'CHEAPEST' in val else WH)
        txt(d,(960+off,yy),val,fitf('bl',50,val,560),fill=col,anchor='rm')
    if con and tb>wt(s,con[0])-.05: tag(img,con[1],con[2],tb-wt(s,con[0])+.05,1430,tc=WH,rot=3)
def g_verdict(img,s,tb,t):
    d=ImageDraw.Draw(img); txt(d,(W/2,200),'MY RANKING',font('an',150))
    R=[('puma','#3','number three',1170,.62),('adi','#2','number two',870,.62),('nike','#1','number one',520,.95)]
    for n,lab,w,yy,sc in R:
        tt=tb-wt(s,w,2)+.05
        if tt<0: continue
        if n=='nike':
            g=Image.new('RGBA',(900,500),(0,0,0,0)); gd=ImageDraw.Draw(g); gd.ellipse([100,80,800,420],fill=LM+(int(90*eo(tt/.4)),)); g=g.filter(ImageFilter.GaussianBlur(60)); img.alpha_composite(g,(90,yy-250))
        shoe(img,n,tt,W/2+60,yy,sc=sc,t=t)
        kk=back(tt/.25); P=Image.new('RGBA',(260,220),(0,0,0,0)); g2=ImageDraw.Draw(P); txt(g2,(130,110),lab,font('an',190 if n=='nike' else 140),fill=LM if n=='nike' else WH,sw=8,sf=CH)
        paste(img,P,.6+.4*kk,150,yy-70)
    tw=wt(s,'lightest',9)
    if tb>tw: tag(img,'BUILT FOR THE 100',LM,tb-tw,1430)
def over3d(img,s,tb,t):
    b=s['beat']; d=ImageDraw.Draw(img)
    if b=='hook':
        for i,n in enumerate(['nike','adi','puma']):
            tt=tb-.15-i*.18
            if tt<0: continue
            kk=back(tt/.3); paste(img,SHOE[n],.36*(.5+.5*kk),W/2+(i-1)*335,330,alpha=cl(tt/.1),rot=-6)
        tag(img,'ONLY 1 BELONGS IN THE 100',LM,tb-st(s,1),560,size=58)
        if tb>st(s,2): tag(img,'SORRY PUMA FANS',RED,tb-st(s,2),1150,tc=WH,size=80,rot=-4)
    elif b=='twist':
        k=eo(tb/.3); paste(img,SHOE['puma'],.62,W/2,380,alpha=k)
        if tb>st(s,1):
            tt=tb-st(s,1); kk=eo(tt/.35)
            txt(d,(W/2,640),'"400"',font('an',200),fill=RED,sw=8,sf=CH)
            d.ellipse([W/2-260,520,W/2+260,760],outline=RED,width=10)
        if tb>st(s,2): tag(img,'WRONG RACE?',RED,tb-st(s,2),1150,tc=WH,size=96,rot=3)
    elif b=='bait':
        tag(img,'THINK I\'M WRONG?',LM,tb,330,size=86)
        if tb>st(s,1)-.05: tag(img,'COMMENT YOUR SPIKES + PR',(40,42,50),tb-st(s,1)+.05,480,tc=WH,size=54)
        if tb>st(s,2):
            tt=tb-st(s,2); kk=back(tt/.3); pul=1+.04*math.sin(tt*8)
            Bt=Image.new('RGBA',(700,170),(0,0,0,0)); g=ImageDraw.Draw(Bt); g.rounded_rectangle([0,0,700,170],30,fill=RED); txt(g,(350,85),'FOLLOW',font('bl',96))
            paste(img,Bt,kk*pul,W/2,1100); txt(d,(W/2,1240),'OR NEVER PR AGAIN!',font('bl',56),sw=6,sf=CH)
CHN=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; times=[]
        for w in ws: times.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        times.append(s['t1'])
        for i in range(0,n,3): CHN.append({'w':ws[i:i+3],'ts':times[i:i+4],'t0':times[i]-.05,'t1':times[min(n,i+3)]})
for i,c in enumerate(CHN): nx=CHN[i+1]['t0'] if i+1<len(CHN) else c['t1']+.6; c['hide']=min(nx,c['t1']+.5)
def caption(img,t):
    for c in CHN:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); ws=[w.upper() for w in c['w']]; f=font('bl',80)
            while sum(f.getlength(w) for w in ws)+f.getlength(' ')*(len(ws)-1)>960: f=font('bl',f.size-4)
            sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; x=W/2-(sum(wl)+sp*(len(ws)-1))/2; y=1580
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04
                if cur: d.rectangle([x-4,y+34,x+wd+4,y+48],fill=LM)
                txt(d,(x,y),w,f,fill=LM if cur else WH,anchor='lm',sw=8,sf=CH); x+=wd+sp
            return
def chrome(img):
    d=ImageDraw.Draw(img); f=font('bl',38); w=f.getlength('SLIDER ACADEMY'); txt(d,(W-60-w,80),'SLIDER',f,anchor='lm'); txt(d,(W-60-w+f.getlength('SLIDER '),80),'ACADEMY',f,fill=LM,anchor='lm')
FS=[None]*(int(math.ceil(DUR*FPS))+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]; tb=t-s['bt0']
    if s.get('gfx'):
        img=BG[s['beat'] if s['beat'] in BG else 'verdict'].copy()
        (g_verdict if s['beat']=='verdict' else g_shoe)(img,s,tb,t)
    else:
        try: img=Image.open('fr/%04d.jpg'%f).convert('RGBA')
        except Exception: img=Image.new('RGBA',(W,H),(20,30,20,255))
        img.alpha_composite(GRAD); over3d(img,s,tb,t)
    k=f-s['f0']
    if 0<=k<5 and f>0:  # zoom punch transition
        sc=1+.08*(1-k/5); im2=img.resize((int(W*sc),int(H*sc)),Image.BILINEAR); ox=(im2.width-W)//2; oy=(im2.height-H)//2; img=im2.crop((ox,oy,ox+W,oy+H))
    caption(img,t); chrome(img); return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=85)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); o=sys.stdout.buffer
        for f in range(a,b): o.write(frame(f).tobytes())
