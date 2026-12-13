import json, math, os, sys, re, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FPS=30; W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bl':lambda:ImageFont.truetype(I+'Inter-Black.otf',s),'eb':lambda:ImageFont.truetype(I+'Inter-ExtraBold.otf',s),'an':lambda:ImageFont.truetype('/root/.fonts/Anton.ttf',s)}[kind]()
    return _fc[k]
PAPER=(244,238,226); INK=(18,18,20); PK=(255,40,120); WH=(255,255,255)
TC={'HARDEST':(235,50,50),'MID':(250,190,20),'EASY':(40,190,90),'EASIEST':PK}
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']
cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def back(x): x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def txt(d,xy,s,f,fill=INK,anchor='mm',sw=0,sf=INK): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def paste(base,lay,sc,cx,cy,alpha=1.0,rot=0):
    if sc<=.01 or alpha<=.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if rot: L2=L2.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def fitf(k,s,t,mw):
    while font(k,s).getlength(t)>mw and s>16: s-=3
    return font(k,s)
NUMS=[('eight hundred','800'),('four hundred','400'),('two hundred','200'),('the hundred','the 100'),('Ten seconds','10 seconds'),('ten hurdles','10 hurdles'),('P R','PR'),('Four hundred','400')]
def numify(s):
    for a,b in NUMS: s=re.sub(r'\b'+a+r'\b',b,s)
    return s
B={b['id']:b for b in TL['beats']}
def gw(bid,word,dflt=None):
    for se in B[bid]['sent']:
        tx=se['text'].lower(); i=tx.find(word)
        if i>=0: return se['t0']+(se['t1']-se['t0'])*i/max(1,len(tx))
    return dflt if dflt is not None else B[bid]['t0']
ROWS=['HARDEST','MID','EASY','EASIEST']
TILES=[('HARDEST','POLE VAULT',gw('hard','pole vault')),('HARDEST','400 HURDLES',gw('h2','four hundred hurdles')),('HARDEST','800',gw('h3','eight hundred')),('HARDEST','400',gw('h3','the four hundred')),
 ('MID','TRIPLE JUMP',gw('mid','triple')),('MID','HIGH JUMP',gw('mid','high jump')),('MID','HURDLES',gw('mid','the hurdles')),('MID','JAVELIN',gw('mid','javelin')),('MID','DISCUS',gw('mid','discus')),
 ('EASY','SHOT PUT',gw('easy','shot put')),('EASY','LONG JUMP',gw('easy','long jump')),('EASY','200',gw('easy','two hundred')),('EASIEST','100',gw('one','the hundred'))]
# paper texture
random.seed(2); a=np.zeros((H,W,3),np.float32); a[:]=PAPER; a+=np.random.normal(0,4,(H,W,1)); PAPERIMG=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
Y0=380; RH=245; LX=30; LW=175
def board(img,t):
    d=ImageDraw.Draw(img)
    txt(d,(W/2,215),'EASIEST EVENT',font('an',150)); txt(d,(W/2,315),'IN TRACK & FIELD (≤ 800m)',font('eb',40),fill=(110,105,95))
    for r,row in enumerate(ROWS):
        y=Y0+r*RH; c=TC[row]
        d.rounded_rectangle([LX,y,LX+LW,y+RH-20],18,fill=c)
        txt(d,(LX+LW/2,y+(RH-20)/2),row,fitf('an',70,row,LW-30),fill=WH)
        d.rounded_rectangle([LX+LW+14,y,W-40,y+RH-20],18,fill=(232,225,210),outline=(210,200,182),width=3)
        items=[x for x in TILES if x[0]==row]; n=len(items); aw=W-40-(LX+LW+14)-20; tw=min(260,(aw-(n-1)*12)/max(1,n))
        for i,(rw,lab,tt0) in enumerate(items):
            tt=t-tt0+.08
            if tt<0: continue
            k=back(tt/.3); x=LX+LW+24+i*(tw+12)+tw/2; yc=y+(RH-20)/2
            L=Image.new('RGBA',(int(tw),RH-50),(0,0,0,0)); g=ImageDraw.Draw(L)
            g.rounded_rectangle([0,0,L.width-1,L.height-1],16,fill=WH,outline=INK,width=5)
            words=lab.split(); 
            if len(words)==2 and len(lab)>6:
                f=fitf('an',72,max(words,key=len),tw-24); g.text((tw/2,L.height/2-38),words[0],font=f,fill=INK,anchor='mm'); g.text((tw/2,L.height/2+38),words[1],font=f,fill=INK,anchor='mm')
            else: g.text((tw/2,L.height/2),lab,font=fitf('an',120,lab,tw-24),fill=PK if row=='EASIEST' else INK,anchor='mm')
            sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([0,0,L.width-1,L.height-1],16,fill=(0,0,0,70))
            yy=yc-(1-eo(tt/.3))*120
            paste(img,sh,k,x+8,yy+10,alpha=cl(tt/.1)); paste(img,L,k,x,yy,alpha=cl(tt/.1),rot=(1-eo(tt/.3))*8)
def stamp(img,text,col,tt,y,rot=-4,size=96,tc=WH):
    if tt<0: return
    k=back(tt/.22); f=fitf('bl',size,text,920); w=f.getlength(text); L=Image.new('RGBA',(int(w+80),size+60),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle([0,0,L.width,L.height],16,fill=col+(250,),outline=INK,width=6); g.text((L.width/2,L.height/2),text,font=f,fill=tc,anchor='mm')
    sh=math.sin(tt*60)*10*max(0,1-tt/.35); paste(img,L,(1.6-.6*k) if tt<.22 else 1,W/2+sh,y,alpha=cl(tt/.07),rot=rot)
def st(s,k): return s['sent'][min(k,len(s['sent'])-1)]['t0']-s['bt0']
def gfx(img,s,tb,t):
    board(img,t); b=s['beat']
    if b=='hard' and tb>st(s,2): stamp(img,'NOT EVEN CLOSE',TC['HARDEST'],tb-st(s,2),1425)
    if b=='h2' and tb>st(s,0)+1.2: stamp(img,'COUNT STEPS WHILE DYING',INK,tb-st(s,0)-1.2,1425,rot=3,size=70)
    if b=='h3' and tb>st(s,1): stamp(img,'HOLD IT WAY TOO LONG',TC['HARDEST'],tb-st(s,1),1425,size=80)
    if b=='mid' and tb>st(s,2): stamp(img,'OVER FAST',TC['MID'],tb-st(s,2),1425,tc=INK)
    if b=='one':
        tr=gw('one','the hundred')-s['bt0']
        if tb>tr+.4:
            tt=tb-tr-.4; k=back(tt/.3); L=Image.new('RGBA',(900,560),(0,0,0,0)); g=ImageDraw.Draw(L)
            g.rounded_rectangle([0,0,899,559],30,fill=PK,outline=INK,width=10); g.text((450,240),'100m',font=font('an',300),fill=WH,anchor='mm'); g.text((450,460),'THE EASIEST?',font=font('bl',70),fill=WH,anchor='mm')
            if tb<st(s,2)+.3: paste(img,L,(.3+.7*k)*.95,W/2,880,rot=-3)
        if st(s,3)>tb>st(s,2): stamp(img,'NO PACING · NO HURDLES · NO POLE',INK,tb-st(s,2),1425,size=52,rot=2)
        if tb>st(s,3): stamp(img,'JUST RUN',PK,tb-st(s,3),1425,size=110,rot=-3)
def over3d(img,s,tb,t):
    b=s['beat']; d=ImageDraw.Draw(img)
    if b=='hook':
        k=back(tb/.25); L=Image.new('RGBA',(1040,420),(0,0,0,0)); g=ImageDraw.Draw(L)
        g.rounded_rectangle([0,0,1039,419],30,fill=PAPER+(250,),outline=INK,width=8)
        g.text((520,140),'EASIEST EVENT',font=font('an',140),fill=INK,anchor='mm'); g.text((520,300),'IN TRACK?',font=font('an',140),fill=PK,anchor='mm')
        paste(img,L,(1.5-.5*k) if tb<.25 else 1,W/2,390,alpha=cl(tb/.08),rot=-2)
        if tb>st(s,1): stamp(img,'EVERY EVENT ≤ 800m',WH,tb-st(s,1),690,rot=2,size=60,tc=INK)
        if tb>st(s,2): stamp(img,'SPRINTERS WILL BE MAD',PK,tb-st(s,2),1150)
    elif b=='twist':
        stamp(img,'EASY TO DO',TC['EASY'],tb,380,rot=-3)
        if tb>st(s,1): stamp(img,'HARDEST TO WIN',TC['HARDEST'],tb-st(s,1),560,rot=3)
    elif b=='bait':
        stamp(img,"WHAT'S YOUR EASIEST?",PAPER,tb,370,tc=INK,size=80)
        if tb>st(s,1): stamp(img,'COMMENT IT ↓',INK,tb-st(s,1),540,rot=2,size=70)
        if tb>st(s,2):
            tt=tb-st(s,2); kk=back(tt/.3); pul=1+.04*math.sin(tt*8)
            Bt=Image.new('RGBA',(700,170),(0,0,0,0)); g=ImageDraw.Draw(Bt); g.rounded_rectangle([0,0,699,169],85,fill=PK,outline=INK,width=6); g.text((350,85),'FOLLOW',font=font('bl',96),fill=WH,anchor='mm')
            paste(img,Bt,kk*pul,W/2,1100); txt(d,(W/2,1240),'OR NEVER PR AGAIN!',font('bl',56),fill=WH,sw=6,sf=INK)
CHN=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; times=[]
        for w in ws: times.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        times.append(s['t1'])
        for i in range(0,n,3): CHN.append({'w':ws[i:i+3],'ts':times[i:i+4],'t0':times[i]-.05,'t1':times[min(n,i+3)]})
for i,c in enumerate(CHN): nx=CHN[i+1]['t0'] if i+1<len(CHN) else c['t1']+.6; c['hide']=min(nx,c['t1']+.5)
def caption(img,t,paper):
    for c in CHN:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); ws=[w.upper() for w in c['w']]; f=font('an',110)
            while sum(f.getlength(w) for w in ws)+f.getlength(' ')*(len(ws)-1)>960: f=font('an',f.size-4)
            sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; x=W/2-(sum(wl)+sp*(len(ws)-1))/2; y=1640
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04
                if paper: txt(d,(x,y),w,f,fill=PK if cur else INK,anchor='lm')
                else: txt(d,(x,y),w,f,fill=PK if cur else WH,anchor='lm',sw=7,sf=INK)
                x+=wd+sp
            return
def chrome(img,paper):
    d=ImageDraw.Draw(img); f=font('bl',36); c=INK if paper else WH
    txt(d,(54,80),'SLIDER',f,fill=c,anchor='lm'); txt(d,(54+f.getlength('SLIDER '),80),'ACADEMY',f,fill=PK,anchor='lm')
G=np.zeros((H,W,4),np.uint8); y=np.arange(H)[:,None]; G[...,3]=np.clip(np.maximum(150*(1-y/800),0)+np.maximum(170*(y-1350)/570,0),0,200).astype(np.uint8); GRAD=Image.fromarray(G,'RGBA')
FS=[None]*(int(math.ceil(DUR*FPS))+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]; tb=t-s['bt0']; paper=bool(s.get('gfx'))
    if paper: img=PAPERIMG.copy(); gfx(img,s,tb,t)
    else:
        try: img=Image.open('fr/%04d.jpg'%f).convert('RGBA')
        except Exception: img=Image.new('RGBA',(W,H),(40,20,40,255))
        img.alpha_composite(GRAD); over3d(img,s,tb,t)
    k=f-s['f0']
    if 0<=k<4 and f>0 and not (paper and FS[s['f0']-1] and FS[s['f0']-1].get('gfx')):  # page-flip slide only when switching worlds
        u=eo(k/4); prev=Image.new('RGBA',(W,H),PK+(255,)); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([0,int(H*u),W,H],fill=255); img=Image.composite(prev,img,m)
    caption(img,t,paper); chrome(img,paper); return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=85)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); o=sys.stdout.buffer
        for f in range(a,b): o.write(frame(f).tobytes())
