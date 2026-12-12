# ov_s.py NAME F0 F1 | --still NAME f,f,f outdir : vertical Shorts overlays -> raw RGB frames
import json, math, os, sys, re, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FPS=30; W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bi':lambda:ImageFont.truetype(I+'Inter-BlackItalic.otf',s),'eb':lambda:ImageFont.truetype(I+'Inter-ExtraBold.otf',s),
        'an':lambda:ImageFont.truetype('/root/.fonts/Anton.ttf',s)}[kind]()
    return _fc[k]
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50); TEAL=(90,220,255); GRN=(80,230,120)
NAME=sys.argv[2] if sys.argv[1]=='--still' else sys.argv[1]
SI=['core','lactic','plyo'].index(NAME)
TL=json.load(open(f'{NAME}/tl.json')); SH=json.load(open(f'{NAME}/shots.json')); BRK=TL['breaks']; DUR=TL['dur']
LOOKC={'core':OR,'lactic':(170,60,255),'plyo':(40,120,255)}[NAME]
def cl(x): return min(1,max(0,x))
eo=lambda x:1-(1-cl(x))**3
def back(x):
    x=cl(x); c1=1.9; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def st_t(s,k): return (s['sent'][min(k,len(s['sent'])-1)]['t0']-s['bt0']) if isinstance(k,int) else k
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
def paste(base,lay,sc,cx,cy,alpha=1.0):
    if sc<=.01 or alpha<=.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def panel(d,box,edge=OR,fill=(10,10,14,228),r=24,w=6): d.rounded_rectangle(box,r,fill=fill,outline=edge,width=w)
def fit(kind,s,maxw,start):
    z=start
    while font(kind,z).getlength(s)>maxw and z>30: z-=4
    return font(kind,z)
# ---------- background for gfx ----------
def make_bg(col):
    g=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(g)
    for r in range(1100,0,-40): a=(1-r/1100)**1.6; d.ellipse([W/2-r,H*.45-r*1.2,W/2+r,H*.45+r*1.2],fill=tuple(int(c*a*.55) for c in col))
    g=g.filter(ImageFilter.GaussianBlur(70)); return Image.fromarray(np.minimum(255,np.asarray(g,dtype='int32')+np.array([5,4,7])).astype('uint8'))
random.seed(5); BK=[(random.random()*W,random.random()*H,random.choice([16,26,36]),random.random()*6.28,.2+random.random()*.6) for _ in range(18)]
_bg=None; _spr={}
def gbg(t):
    global _bg
    if _bg is None: _bg=make_bg(LOOKC)
    im=_bg.copy().convert('RGBA')
    for x,y,r,ph,sp in BK:
        if r not in _spr:
            s=Image.new('RGBA',(r*4,r*4),(0,0,0,0)); ImageDraw.Draw(s).ellipse([r,r,3*r,3*r],fill=tuple(min(255,int(c*.7+80)) for c in LOOKC)+(70,)); _spr[r]=s.filter(ImageFilter.GaussianBlur(r*.45))
        im.alpha_composite(_spr[r],(int((x+t*18*sp)%(W+200)-100-2*r),int(y+math.sin(t*.6+ph)*14-2*r)))
    return im
# ---------- elements ----------
def stamp(img,text,col,tt,y=760):
    if tt<0: return
    col=tuple(col); k=back(tt/.22); f=fit('bi',text,860,96); tw=f.getlength(text)
    L=Image.new('RGBA',(int(tw+110),190),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([10,20,L.width-10,170],18,fill=col+(238,),outline=WH,width=6); txt(d,(L.width/2,95),text,f,sw=4)
    L=L.rotate(-5,expand=True,resample=Image.BICUBIC); sh=math.sin(tt*60)*10*max(0,1-tt/.35)
    paste(img,L,(1.6-.6*k) if tt<.22 else 1,W/2+sh,y,alpha=cl(tt/.08))
def card(img,text,tt,y=420):
    if tt<0: return
    k=back(tt/.25); f=fit('bi',text,880,70); tw=f.getlength(text)
    L=Image.new('RGBA',(int(tw+100),140),(0,0,0,0)); d=ImageDraw.Draw(L); panel(d,[5,5,L.width-5,135]); txt(d,(L.width/2,70),text,f)
    paste(img,L,.55+.45*k,W/2,y,alpha=cl(tt/.1))
def title(img,text,sub,tt,y=330):
    if tt<0: return
    k=back(tt/.25); f=fit('an',text,980,190); tw=f.getlength(text)
    L=Image.new('RGBA',(W,330),(0,0,0,0)); d=ImageDraw.Draw(L); txt(d,(W/2,120),text,f,sw=10)
    if sub: txt(d,(W/2,275),sub,fit('bi',sub,960,74),fill=OR,sw=8)
    paste(img,L,1.5-.5*k if tt<.25 else 1,W/2,y+60,alpha=cl(tt/.1))
def big(img,text,tt):
    if tt<0: return
    k=back(tt/.25); f=font('an',330); L=Image.new('RGBA',(W,460),(0,0,0,0)); d=ImageDraw.Draw(L); txt(d,(W/2,230),text,f,fill=OR,sw=12)
    paste(img,L,2-k if tt<.25 else 1,W/2,700,alpha=cl(tt/.1))
def listbox(img,ttl,items,tis,tt,y0=300):
    if tt<0: return
    k=eo(tt/.35); ww=900; x0=(W-ww)/2; off=(1-k)*(-1100)
    L=layer(); d=ImageDraw.Draw(L); gap=92; hh=130+len(items)*gap
    panel(d,[x0+off,y0,x0+ww+off,y0+hh]); txt(d,(x0+off+40,y0+64),ttl,fit('bi',ttl,820,62),fill=OR,anchor='lm')
    for i,(s,ti) in enumerate(zip(items,tis)):
        ki=eo(ti/.3)
        if ki<=0: continue
        y=y0+160+i*gap; d.line([(x0+off+44,y),(x0+off+60,y+16),(x0+off+90,y-18)],fill=GRN,width=10,joint='curve')
        txt(d,(x0+off+120+(1-ki)*40,y),s,fit('eb',s,740,54),fill=WH+(int(255*ki),),anchor='lm')
    img.alpha_composite(L)
def stat(img,name,lines,tt,y0=300):
    if tt<0: return
    k=eo(tt/.35); ww=900; x0=(W-ww)/2; off=(1-k)*1100; L=layer(); d=ImageDraw.Draw(L); hh=130+len(lines)*86
    panel(d,[x0+off,y0,x0+ww+off,y0+hh]); d.rounded_rectangle([x0+off,y0,x0+ww+off,y0+110],24,fill=OR); txt(d,(x0+off+40,y0+55),name,font('bi',64),anchor='lm')
    for i,s in enumerate(lines):
        ki=eo((tt-.3-i*.2)/.3)
        if ki>0: y=y0+165+i*86; d.rectangle([x0+off+40,y-24,x0+off+52,y+24],fill=OR); txt(d,(x0+off+76,y),s,fit('eb',s,780,54),fill=WH+(int(255*ki),),anchor='lm')
    img.alpha_composite(L)
def tagj(d,pt,text,tt,dx,dy,col=OR):
    if tt<0 or not pt: return
    k=eo(tt/.3); px,py=pt[0],pt[1]; r=14+8*(1-k)
    d.ellipse([px-r,py-r,px+r,py+r],outline=col,width=6); d.ellipse([px-7,py-7,px+7,py+7],fill=col)
    ex,ey=px+dx*k,py+dy*k; d.line([(px,py),(ex,ey)],fill=col,width=6)
    f=font('eb',50); w=f.getlength(text); bx=ex-w-36 if dx<0 else ex; bx=min(max(bx,20),W-w-56)
    if k>.5: d.rounded_rectangle([bx,ey-40,bx+w+36,ey+40],14,fill=(10,10,14,230),outline=col,width=5); txt(d,(bx+18+w/2,ey),text,f)
def arrow(d,a,b,col,w=12,hd=34):
    d.line([a,b],fill=col,width=w); ang=math.atan2(b[1]-a[1],b[0]-a[0])
    d.polygon([b,(b[0]-hd*math.cos(ang-.45),b[1]-hd*math.sin(ang-.45)),(b[0]-hd*math.cos(ang+.45),b[1]-hd*math.sin(ang+.45))],fill=col)
def dashed(d,a,b,col,w=6,dash=22):
    n=max(2,int(math.dist(a,b)/dash))
    for i in range(0,n,2): d.line([tuple(a[j]+(b[j]-a[j])*i/n for j in (0,1)),tuple(a[j]+(b[j]-a[j])*min(n,i+1)/n for j in (0,1))],fill=col,width=w)
# ---------- captions ----------
NUMS=[('three hundred','300'),('one fifties','150s'),('three hundreds','300s'),('two hundred','200'),('four hundred','400'),('eighty','80'),('a hundred','100'),('twenty','20'),('P R','PR')]
def numify(s):
    for a,b in NUMS: s=re.sub(r'\b'+a+r'\b',b,s)
    return s
CH=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; ts=[]
        for w in ws: ts.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        ts.append(s['t1'])
        for i in range(0,n,3): CH.append({'w':ws[i:i+3],'ts':ts[i:i+4],'t0':ts[i]-.05,'t1':ts[min(n,i+3)]})
for i,c in enumerate(CH): c['hide']=min(CH[i+1]['t0'] if i+1<len(CH) else c['t1']+.6,c['t1']+.5)
def caption(img,t):
    for c in CH:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); ws=[w.upper() for w in c['w']]; f=font('bi',84)
            while sum(f.getlength(w) for w in ws)+f.getlength(' ')*(len(ws)-1)>980: f=font('bi',f.size-4)
            k=back((t-c['t0'])/.15); sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; tot=sum(wl)+sp*(len(ws)-1); x=W/2-tot/2; y=1450-(1-k)*20
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04; txt(d,(x,y),w,f,fill=OR if cur else WH,anchor='lm',sw=10); x+=wd+sp
            return
def breakcard(img,t):
    for i,b in enumerate(BRK):
        a,z=b['t0']-.06,b['t1']
        if a<=t<z:
            u=(t-a)/(z-a); L=layer(); d=ImageDraw.Draw(L); wi=eo(u/.2); wo=eo((u-.8)/.2)
            d.polygon([(0,H*wo-200),(W,H*wo-200+300),(W,H*wi+300),(0,H*wi)],fill=OR+(255,))
            k=back((u-.12)/.25)
            T=Image.new('RGBA',(W,700),(0,0,0,0)); g=ImageDraw.Draw(T)
            txt(g,(W/2,170),f'#{i+1}',font('an',230),fill=(20,10,5)); txt(g,(W/2,450),b['label'],fit('an',b['label'],980,170),fill=WH,sw=8,sf=(20,10,5))
            if wi>.9 and wo<.2: paste(L,T,.7+.3*k,W/2,H/2-60,alpha=cl((u-.12)/.08)*(1-cl((u-.8)/.1)))
            img.alpha_composite(L); return True
    return False
def chrome(img,t):
    d=ImageDraw.Draw(img); f=font('bi',40); txt(d,(W/2-f.getlength(' ACADEMY')/2,105),'SLIDER',f,anchor='mm',sw=4); txt(d,(W/2+f.getlength('SLIDER ')/2,105),'ACADEMY',f,fill=OR,anchor='mm',sw=4)
# ---------- 3D overlays ----------
PTS={}
def pts(f):
    if f not in PTS:
        try: PTS[f]=json.load(open('fr/'+str(f).zfill(4)+'.json'))
        except Exception: PTS[f]={}
    return PTS[f]
GR={}
def ground(s):
    if s['f0'] not in GR:
        ys=[pts(SI*10000+f).get(j,[0,0])[1] for f in range(s['f0'],s['f1']) for j in ('toe1','toe-1')]; GR[s['f0']]=max(ys) if ys else None
    return GR[s['f0']]
def ov3d(img,s,f,t):
    tb=t-s['bt0']; P=pts(SI*10000+f); d=ImageDraw.Draw(img)
    mid=lambda a,b:[(P[a][0]+P[b][0])/2,(P[a][1]+P[b][1])/2]
    for e in s['ov']:
        ty=e[0]; tt=tb-st_t(s,e[1])
        if tt<0: continue
        if ty=='title': title(img,e[2],e[3],tt)
        elif ty=='card': card(img,e[2],tt,y=(e[3] if len(e)>3 and e[3] else 420))
        elif ty=='stamp': stamp(img,e[2],e[3],tt,y=(e[4] if len(e)>4 else 760))
        elif ty=='big': big(img,e[2],tt)
        elif ty=='list': listbox(img,e[2],[x[1] for x in e[3]],[tb-st_t(s,x[0])-i*.2 for i,x in enumerate(e[3])],tt)
        elif ty=='stat': stat(img,e[2],e[3],tt)
        elif ty=='tag': tagj(d,P.get(e[2]),e[3],tt,e[4],e[5])
        elif ty=='core' and 'sh1' in P:
            L=layer(); g=ImageDraw.Draw(L); a=.35+.2*math.sin(tt*6)
            q=[P['sh-1'][:2],P['sh1'][:2],P['hip1'][:2],P['hip-1'][:2]]
            cx=sum(p[0] for p in q)/4; cy=sum(p[1] for p in q)/4; q=[(cx+(p[0]-cx)*1.25,cy+(p[1]-cy)*1.05) for p in q]
            g.polygon(q,fill=OR+(int(255*a*eo(tt/.4)),)); img.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); d=ImageDraw.Draw(img)
            txt(d,(cx+170,cy),'CORE',font('an',90),fill=OR,sw=7,anchor='lm')
        elif ty=='chain' and 'toe1' in P:
            k=eo(tt/1.0); hip=mid('hip1','hip-1'); sh=mid('sh1','sh-1'); toe=P['toe1'][:2] if P['toe1'][1]>P['toe-1'][1] else P['toe-1'][:2]
            pts3=[toe,hip,sh]
            for i in range(2):
                ki=cl(k*2-i)
                if ki>0: arrow(d,tuple(pts3[i]),(pts3[i][0]+(pts3[i+1][0]-pts3[i][0])*ki,pts3[i][1]+(pts3[i+1][1]-pts3[i][1])*ki),GRN)
            txt(d,(W/2,560),'FORCE TRAVELS UP',font('bi',66),fill=GRN,sw=7)
        elif ty=='leak' and 'hip1' in P:
            hip=mid('hip1','hip-1')
            for i,a in enumerate((-150,-30,30,150,200,-200)):
                r0=60; r1=60+130*eo((tt-i*.08)/.4); ar=math.radians(a); arrow(d,(hip[0]+r0*math.cos(ar),hip[1]+r0*math.sin(ar)),(hip[0]+r1*math.cos(ar),hip[1]+r1*math.sin(ar)),RED,w=9,hd=26)
        elif ty=='cross' and 'wr1' in P:
            k=eo(tt/.5); c=mid('hip1','sh1')
            for a,b,col in (('wr1','an-1',OR),('wr-1','an1',TEAL)):
                A=P[a][:2]; B=P[b][:2]; d.line([tuple(A),(A[0]+(B[0]-A[0])*k,A[1]+(B[1]-A[1])*k)],fill=col,width=10)
                d.ellipse([A[0]-16,A[1]-16,A[0]+16,A[1]+16],fill=col); d.ellipse([B[0]-16,B[1]-16,B[0]+16,B[1]+16],fill=col)
        elif ty=='hline' and e[2] in P:
            y=P[e[2]][1]; k=eo(tt/.4); dashed(d,(W/2-520*k,y),(W/2+520*k,y),TEAL); txt(d,(W-40,y-50),e[3],font('bi',60),fill=TEAL,anchor='rm',sw=7)
        elif ty=='contact':
            g=ground(s)
            for j in ('toe1','toe-1'):
                if g and j in P and P[j][1]>g-16:
                    x,y=P[j][:2]; d.ellipse([x-90,y-28,x+90,y+28],outline=OR,width=8)
                    for a in range(0,360,45): ar=math.radians(a); d.line([(x+100*math.cos(ar),y+36*math.sin(ar)),(x+150*math.cos(ar),y+55*math.sin(ar))],fill=OR,width=6)
            card(img,e[2],tt,y=300)
# ---------- gfx ----------
def g_cta(img,tb,s):
    d=ImageDraw.Draw(img); k=back(tb/.35); fa=font('an',190)
    L=Image.new('RGBA',(W,520),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(W/2,140),'SLIDER',fa,sw=8); txt(g,(W/2,360),'ACADEMY',fa,fill=OR,sw=8)
    paste(img,L,.6+.4*k,W/2,620)
    tt=tb-.6
    if tt>0:
        kk=back(tt/.3); pulse=1+.04*math.sin(tt*8); B=Image.new('RGBA',(760,180),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([5,5,755,175],85,fill=RED); txt(g,(380,90),'FOLLOW',font('bi',96))
        paste(img,B,kk*pulse,W/2,1050); txt(d,(W/2,1200),'OR NEVER PR AGAIN!',font('bi',62),sw=7)
def g_fuel(img,tb,s):
    d=ImageDraw.Draw(img); title(img,'LACTIC ACID?',None,tb,y=300)
    if tb>st_t(s,1):
        tt=tb-st_t(s,1); k=eo(tt/.5); cx,cy,R=W/2,1000,300
        d.arc([cx-R,cy-R,cx+R,cy+R],-90,-90+340*k,fill=OR,width=22)
        if k>.95: arrow(d,(cx-60,cy-R),(cx-10,cy-R),OR,w=22,hd=50)
        txt(d,(cx,cy-80),'LACTATE',font('an',120),sw=6); txt(d,(cx,cy+40),'=',font('an',90),fill=OR); txt(d,(cx,cy+140),'FUEL',font('an',130),fill=GRN,sw=6)
    if tb>st_t(s,2): card(img,'YOUR BODY RECYCLES IT',tb-st_t(s,2),y=1330)
def g_acid(img,tb,s):
    d=ImageDraw.Draw(img); title(img,'THE REAL BURN',None,tb,y=300)
    x0,x1,y0,y1=420,660,660,1250; d.rounded_rectangle([x0,y0,x1,y1],40,fill=(30,30,36),outline=WH,width=6)
    sec=min(40,max(0,tb-.3)*7); lvl=sec/40; yy=y1-(y1-y0)*lvl
    col=(int(255),int(200*(1-lvl)+40),40); d.rounded_rectangle([x0+12,min(yy,y1-74),x1-12,y1-12],30,fill=col)
    y20=y1-(y1-y0)*.5; d.line([(x0-40,y20),(x1+40,y20)],fill=WH,width=5); txt(d,(x1+60,y20),'~20 s',font('an',80),anchor='lm',sw=5)
    txt(d,(x1+60,y20+100),'ALL OUT',font('eb',44),anchor='lm',fill=(210,210,220))
    txt(d,(W/2,y1+90),f'{sec:.0f} s',font('an',110),sw=6); txt(d,(x0-40,y0+60),'ACID',font('an',80),fill=RED,anchor='rm',sw=5)
    if tb>st_t(s,1): stamp(img,'200m + 400m = PAIN',RED,tb-st_t(s,1),y=545)
def g_clock(img,tb,s):
    d=ImageDraw.Draw(img); cx,cy,R=W/2,820,260; k=eo(tb/2.5)
    d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=WH,width=14)
    for i in range(12): a=math.radians(i*30); d.line([(cx+(R-40)*math.cos(a),cy+(R-40)*math.sin(a)),(cx+(R-14)*math.cos(a),cy+(R-14)*math.sin(a))],fill=WH,width=6)
    d.pieslice([cx-R+20,cy-R+20,cx+R-20,cy+R-20],-90,-90+360*k,fill=OR+(255,))
    a=math.radians(-90+360*k); d.line([(cx,cy),(cx+(R-50)*math.cos(a),cy+(R-50)*math.sin(a))],fill=WH,width=12)
    title(img,'SORE 2 DAYS LATER?',None,tb,y=300)
    if st_t(s,1)<tb<st_t(s,2): stamp(img,'NOT LACTIC ACID',RED,tb-st_t(s,1),y=1180)
    if tb>st_t(s,2): card(img,'LACTATE GONE IN ~1 HOUR',tb-st_t(s,2),y=1180)
def g_spring(img,tb,s):
    d=ImageDraw.Draw(img); title(img,'STIFF TENDONS',None,tb,y=300)
    cx=W/2; base=1150; ph=(tb*1.6)%1; comp=abs(math.sin(math.pi*ph)); top=base-460+220*(1-comp)
    n=9; pts=[]
    for i in range(n*2+1):
        y=top+(base-top)*i/(n*2); x=cx+(110 if i%2 else -110)*(1 if 0<i<n*2 else 0); pts.append((x,y))
    d.line(pts,fill=OR,width=16,joint='curve'); d.rounded_rectangle([cx-170,base,cx+170,base+40],12,fill=(200,200,210)); d.rounded_rectangle([cx-150,top-50,cx+150,top],12,fill=WH)
    bx=cx; by=top-50-140*abs(math.cos(math.pi*ph)); d.ellipse([bx-50,by-100,bx+50,by],fill=TEAL)
    if tb>st_t(s,1): card(img,'= LESS TIME ON THE GROUND',tb-st_t(s,1),y=1330-110)
GFX={'cta':g_cta,'fuel':g_fuel,'acid':g_acid,'clock':g_clock,'spring':g_spring}
FS=[None]*int(math.ceil(DUR*FPS)+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]
    if s['mode']=='gfx': img=gbg(t); GFX[s['gfx']](img,t-s['bt0'],s)
    else:
        try: img=Image.open('fr/'+str(SI*10000+f).zfill(4)+'.jpg').convert('RGBA')
        except Exception: img=Image.new('RGBA',(W,H),(40,0,0,255))
        ov3d(img,s,f,t)
    if 0<f-s['f0']<3 or (f-s['f0']==0 and f>0): img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(90*(1-(f-s['f0'])/3)))))
    if not breakcard(img,t): caption(img,t)
    chrome(img,t); return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[4],exist_ok=True)
        for f in map(int,sys.argv[3].split(',')): frame(f).save(f'{sys.argv[4]}/{NAME}_{f:05d}.jpg',quality=88)
    else:
        out=sys.stdout.buffer
        for f in range(int(sys.argv[2]),int(sys.argv[3])): out.write(frame(f).tobytes())
