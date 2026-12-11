from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, os, sys, math
from multiprocessing import Pool
I='/usr/share/fonts/opentype/inter/'
F=lambda n,s: ImageFont.truetype(I+n,s)
BI=lambda s: F('Inter-BlackItalic.otf',s); EB=lambda s: F('Inter-ExtraBold.otf',s); BL=lambda s: F('Inter-Black.otf',s)
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50)
SRC=os.environ.get('SRC','../frb'); OUT=os.environ.get('OUT','ovb'); os.makedirs(OUT,exist_ok=True)
words=json.load(open('words.json'))
def cl(x): return min(1,max(0,x))
eo=lambda x:1-(1-cl(x))**3
def back(x):
    x=cl(x); c1=1.7; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
# ---- caption chunks: <=3 words, break after punctuation in the script ----
script=open('words.txt').read()
import re
toks=re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.-]*[,.!?]?",script)
assert len(toks)==len(words),(len(toks),len(words))
chunks=[];cur=[]
for w,tk in zip(words,toks):
    cur.append(dict(w,end_p=tk[-1] in ',.!?'))
    if len(cur)>=3 or tk[-1] in ',.!?': chunks.append(cur);cur=[]
if cur: chunks.append(cur)
for i,c in enumerate(chunks):
    nxt=chunks[i+1][0]['start'] if i+1<len(chunks) else c[-1]['end']+.6
    c[0]['show']=c[0]['start']-.05; c[0]['hide']=min(nxt-.02,c[-1]['end']+.45)
NUM={'one':'1','two':'2','three':'3','ninety':'90','twenty':'20','hundred':'100'}
def disp(w):
    s=w['word'].upper()
    return s
CAP=BI(84)
def draw_caption(L,d,t):
    for c in chunks:
        if c[0]['show']<=t<c[0]['hide']:
            ws=[disp(w) for w in c]; CF=CAP
            while True:
                sp=CF.getlength(' '); wl=[CF.getlength(s) for s in ws]; tot=sum(wl)+sp*(len(ws)-1)
                if tot<=960 or CF.size<50: break
                CF=BI(CF.size-4)
            k=back((t-c[0]['show'])/.16); sc=.82+.18*k
            x=540-tot/2; y=1500
            for s,wd,w in zip(ws,wl,c):
                on=w['start']-.02<=t
                col=OR if (w['start']-.02<=t<w['end']+.05) else WH
                d.text((x,y),s,font=CF,fill=col if on else (235,235,235),stroke_width=8,stroke_fill=(0,0,0),anchor='lm')
                x+=wd+sp
            return
# ---- helpers ----
def card(L,text,y,t0,t1,t,font=BI(76),fill=WH,bg=(10,10,14,225),edge=OR,sub=None,x=540):
    if not (t0<=t<t1): return
    k=back((t-t0)/.22); a=cl((t1-t)/.15)
    T=Image.new('RGBA',(1080,260),(0,0,0,0)); g=ImageDraw.Draw(T)
    w=font.getlength(text); h=font.size
    g.rounded_rectangle([540-w/2-34,130-h*.75,540+w/2+34,130+h*.75],18,fill=bg,outline=edge,width=5)
    g.text((540,130),text,font=font,fill=fill,anchor='mm')
    if sub: g.text((540,130+h*.75+34),sub,font=EB(40),fill=OR,anchor='mm',stroke_width=5,stroke_fill=(0,0,0))
    s=.6+.4*k; T=T.resize((int(1080*s),int(260*s)),Image.LANCZOS)
    if a<1: T.putalpha(T.getchannel('A').point(lambda v:int(v*a)))
    L.alpha_composite(T,(int(x-T.width/2),int(y-T.height/2)))
def tag(d,pt,text,t0,t,dx=-220,dy=-140,col=OR,t1=1e9):
    if not (t0<=t<t1) or pt is None: return
    k=eo((t-t0)/.25); px,py=pt[0],pt[1]
    r=10+6*(1-k); d.ellipse([px-r,py-r,px+r,py+r],outline=col,width=5); d.ellipse([px-5,py-5,px+5,py+5],fill=col)
    ex,ey=px+dx*k,py+dy*k; d.line([(px,py),(ex,ey)],fill=col,width=5)
    f=EB(42); w=f.getlength(text)
    bx=ex-w-30 if dx<0 else ex; bx=min(max(bx,20),1060-w-30); d.rounded_rectangle([bx,ey-34,bx+w+30,ey+34],12,fill=(10,10,14,230),outline=col,width=4)
    d.text((bx+15+w/2,ey),text,font=f,fill=WH,anchor='mm')
def arc(d,c,a,b,label,t0,t,col=OR,r=90,lab_off=(0,0)):
    if t<t0: return
    k=eo((t-t0)/.5)
    a1=math.degrees(math.atan2(a[1]-c[1],a[0]-c[0])); a2=math.degrees(math.atan2(b[1]-c[1],b[0]-c[0]))
    da=(a2-a1+540)%360-180
    d.line([(c[0],c[1]),(c[0]+(a[0]-c[0])*1.0,c[1]+(a[1]-c[1])*1.0)],fill=(255,255,255),width=4)
    d.line([(c[0],c[1]),(b[0],b[1])],fill=(255,255,255),width=4)
    n=24;pts=[(c[0]+r*math.cos(math.radians(a1+da*k*i/n)),c[1]+r*math.sin(math.radians(a1+da*k*i/n))) for i in range(n+1)]
    d.line(pts,fill=col,width=9,joint='curve')
    m=math.radians(a1+da*.5); lx=c[0]+(r+80)*math.cos(m)+lab_off[0]; ly=c[1]+(r+80)*math.sin(m)+lab_off[1]
    if k>.4:
        f=BI(64); d.text((lx,ly),label,font=f,fill=WH,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
def dashed(d,a,b,col,w=5,dash=22):
    L=math.dist(a,b); n=int(L/dash)
    for i in range(0,n,2):
        p=[a[j]+(b[j]-a[j])*i/n for j in (0,1)]; q=[a[j]+(b[j]-a[j])*min(n,i+1)/n for j in (0,1)]; d.line([tuple(p),tuple(q)],fill=col,width=w)
def bracket(d,a,b,label,t0,t,col=OR,off=(-60,0)):
    if t<t0: return
    k=eo((t-t0)/.4); a2=(a[0]+off[0],a[1]+off[1]); b2=(b[0]+off[0],b[1]+off[1]); bb=(a2[0]+(b2[0]-a2[0])*k,a2[1]+(b2[1]-a2[1])*k)
    d.line([a2,bb],fill=col,width=7)
    for p in (a2,bb):
        nx,ny=(b2[1]-a2[1]),-(b2[0]-a2[0]); l=math.hypot(nx,ny) or 1; nx,ny=nx/l*22,ny/l*22
        d.line([(p[0]-nx,p[1]-ny),(p[0]+nx,p[1]+ny)],fill=col,width=7)
    if k>.5:
        m=((a2[0]+b2[0])/2,(a2[1]+b2[1])/2); f=BI(50)
        d.text((m[0]-30,m[1]),label,font=f,fill=WH,anchor='rm',stroke_width=7,stroke_fill=(0,0,0))
STEPS=[(4.45,16.08,'1','SET YOUR BLOCKS'),(16.08,27.15,'2','ON YOUR MARKS'),(27.15,37.42,'3','SET'),(37.42,45.07,'4','GO'),(45.07,54.12,'★','THE MINDSET')]
def title(L,d,t):
    for a,b,n,txt in STEPS:
        if a<=t<b:
            u=t-a
            if u<2.6:
                k=back(u/.25); x=int(-700+740*k) if u<2.3 else int(40-1200*eo((u-2.3)/.3))
                f=BI(96)
                while f.getlength(txt)>820: f=BI(f.size-4)
                d.rounded_rectangle([x,250,x+150,400],22,fill=OR); d.text((x+75,325),n,font=BI(110),fill=(10,10,14),anchor='mm')
                d.text((x+180,325),txt,font=f,fill=WH,anchor='lm',stroke_width=9,stroke_fill=(0,0,0))
                if n!='★': d.text((x+184,232),'STEP '+n,font=EB(40),fill=OR,anchor='lm',stroke_width=5,stroke_fill=(0,0,0))
            else:
                k=eo((u-2.6)/.3); f=EB(40); w=f.getlength(txt)
                d.rounded_rectangle([40,140,40+70+w+30,206],14,fill=(10,10,14,int(220*k)),outline=OR,width=3)
                d.rounded_rectangle([40,140,106,206],14,fill=OR); d.text((73,173),n,font=BI(44),fill=(10,10,14),anchor='mm')
                d.text((122,173),txt,font=f,fill=(255,255,255,int(255*k)),anchor='lm')
def logo(L,t,t0,y=330):
    if t<t0: return
    k=back((t-t0)/.22); s=1+(1-k)*.6; a=int(255*cl((t-t0)/.08))
    T=Image.new('RGBA',(1000,330),(0,0,0,0)); g=ImageDraw.Draw(T); B=BI(150)
    dx=-int((1-eo((t-t0)/.25))*200)
    def P(pts,ox,oy,sc): return [(ox+x*sc,oy+y*sc) for x,y in pts]
    g.polygon(P([(-64,52),(-6,-58),(26,-58),(70,52),(40,52),(12,-14),(-32,52)],150,135,1.05),fill=OR)
    g.polygon(P([(-150,10),(58,10),(50,26),(-158,26)],150+dx,135,1.05),fill=WH)
    g.rectangle([150+dx-157,127,150+dx-94,135],fill=OR); g.rectangle([150+dx-145,173,150+dx-97,180],fill=OR)
    g.text((585,140),'SLIDER',font=B,fill=WH,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
    g.text((935,140),'A',font=B,fill=OR,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
    g.rectangle([300,232,960,244],fill=OR); g.text((630,290),'TRACK & FIELD',font=EB(40),fill=WH,anchor='mm')
    T=T.resize((int(1000*s),int(330*s))); T.putalpha(T.getchannel('A').point(lambda v:v*a//255))
    L.alpha_composite(T,(540-T.width//2,y-T.height//2))
def one(n):
    t=n/30; f=f'{SRC}/{n:04d}.jpg'; P=json.load(open(f'{SRC}/{n:04d}.json'))
    g=lambda k: P.get(k)
    im=Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2)).convert('RGBA')
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    # ---- hook ----
    if 2.6<=t<4.45:
        k=back((t-2.6)/.22); a=cl((4.45-t)/.12)
        d.text((540,300),'HOW TO NAIL YOUR',font=EB(54),fill=(255,255,255,int(255*a)),anchor='mm',stroke_width=6,stroke_fill=(0,0,0))
        f=BI(int(150*(.7+.3*k))); d.text((540,420),'BLOCK START',font=f,fill=OR+(int(255*a),),anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
    if .9<=t<1.25:
        a=1-(t-.9)/.35; L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(170*a))))
        d.text((540,420),'BANG!',font=BI(170),fill=WH,anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
    title(L,d,t)
    # ---- blocks ----
    if 6.86<=t<9.2: tag(d,g('pedTop0'),'STRONG LEG',6.86,t,dx=-200,dy=-260)
    if 9.2<=t<13.7:
        bracket(d,g('pr0a'),g('pr0b'),'1.5 FOOT',9.4,t,off=(-50,0))
        if t>=9.9: d.text(((g('pr0a')[0]+g('pr0b')[0])/2-80,(g('pr0a')[1]+g('pr0b')[1])/2+56),'LENGTHS',font=BI(50),fill=WH,anchor='rm',stroke_width=7,stroke_fill=(0,0,0))
        bracket(d,g('pr1a'),g('pr1b'),'',12.25,t,off=(50,0))
        if t>=12.5: d.text(((g('pr1a')[0]+g('pr1b')[0])/2+80,(g('pr1a')[1]+g('pr1b')[1])/2),'+1 FOOT',font=BI(50),fill=WH,anchor='lm',stroke_width=7,stroke_fill=(0,0,0))
        tag(d,g('line'),'START LINE',10.4,t,dx=180,dy=150,col=WH,t1=11.6)
    if 14.2<=t<16.08:
        tag(d,g('pedTop0'),'FLATTER ~45°',14.2,t,dx=120,dy=-300)
        tag(d,g('pedTop1'),'STEEPER ~60°',14.75,t,dx=-60,dy=-480)
    # ---- marks ----
    tag(d,g('heel-1'),'FEET FLAT ON PEDALS',18.29,t,dx=150,dy=330,t1=20.55)
    tag(d,g('kn1'),'BACK KNEE DOWN',19.51,t,dx=120,dy=470,t1=20.55)
    if 20.55<=t<24.65:
        tag(d,g('tip-1'),'BEHIND THE LINE',20.61,t,dx=-40,dy=-560,t1=21.75)
        if t>=21.75:
            a,b=g('tip-1'),g('tip1'); bracket(d,(a[0],a[1]+60),(b[0],b[1]+60),'',21.75,t,off=(0,0))
            d.text(((a[0]+b[0])/2,a[1]+130),'SHOULDER-WIDTH',font=BI(56),fill=WH,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        tag(d,g('wr1'),'HIGH BRIDGE',22.98,t,dx=60,dy=-420)
    if 24.75<=t<27.15:
        if t>=24.75:
            k=eo((t-24.75)/.4); a,b=g('sh-1'),g('tip-1'); d.line([tuple(a[:2]),(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)],fill=(80,255,140),width=8)
            tag(d,g('el-1'),'ARMS STRAIGHT',24.75,t,dx=200,dy=260)
        if t>=25.96:
            k=eo((t-25.96)/.4); a,b=g('eye'),g('gaze'); e=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
            dashed(d,a[:2],e,OR,6); d.text((e[0]+20,e[1]+30),'EYES DOWN',font=BI(52),fill=WH,anchor='lm',stroke_width=7,stroke_fill=(0,0,0))
    # ---- set ----
    if 29.04<=t<31.0:
        k=eo((t-29.04)/.4)
        for key,lab,col in (('hip1','HIPS',OR),('sh1','SHOULDERS',WH)):
            p=g(key); dashed(d,(p[0]-260*k,p[1]),(p[0]+260*k,p[1]),col,5)
            d.text((p[0]-280*k,p[1]),lab,font=EB(40),fill=col,anchor='rm',stroke_width=5,stroke_fill=(0,0,0))
        card(L,'HIPS ABOVE SHOULDERS',500,29.04,31.0,t,font=BI(62))
    if 31.11<=t<37.42:
        arc(d,g('kn-1'),g('hip-1'),g('an-1'),'90°',31.11,t,lab_off=(0,-30))
        arc(d,g('kn1'),g('hip1'),g('an1'),'120–135°',33.0,t,lab_off=(-40,40))
    if 34.62<=t<36.3:
        p=g('sh1'); k=eo((t-34.62)/.4); x0,y0=p[0]-60,p[1]-120; d.line([(x0,y0),(x0+200*k,y0)],fill=OR,width=12)
        d.polygon([(x0+200*k+30,y0),(x0+200*k-6,y0-24),(x0+200*k-6,y0+24)],fill=OR)
        card(L,'WEIGHT ON HANDS',500,34.62,36.3,t,font=BI(64))
    if 36.37<=t<37.42:
        k=back((t-36.37)/.18); f=BI(int(190*(.6+.4*k))); d.text((540,560),'FREEZE.',font=f,fill=WH,anchor='mm',stroke_width=12,stroke_fill=(0,0,0))
    # ---- go ----
    if 37.45<=t<37.9:
        a=1-(t-37.45)/.45; L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(200*a))))
    if 37.45<=t<38.3:
        k=back((t-37.45)/.15); d.text((540,560),'BANG!',font=BI(int(200*(.6+.4*k))),fill=OR,anchor='mm',stroke_width=12,stroke_fill=(0,0,0))
    for a,b,txt in ((38.32,39.8,'PUSH BOTH LEGS'),(39.85,40.7,'DRIVE THE KNEE'),(40.74,41.75,'PUNCH THE ARMS'),(41.81,42.55,'STAY LOW'),(42.58,45.0,'RISE SLOWLY · 20M')):
        card(L,txt,500,a,b,t,font=BI(70))
    if 39.85<=t<40.7: tag(d,g('kn1'),'',39.85,t,dx=0,dy=0)
    # ---- mindset ----
    for a,b,txt,col in ((46.3,48.4,'STAY RELAXED',WH),(48.45,50.15,"REACT. DON'T GUESS.",WH),(50.21,51.9,'1 FALSE START = OUT',RED),(51.94,54.1,'RUN YOUR LANE',WH)):
        card(L,txt,500,a,b,t,font=BI(72),edge=col if col==RED else OR,fill=col)
    # ---- outro ----
    if t>=56.1:
        logo(L,t,56.1,300)
        if t>=56.55:
            k=back((t-56.55)/.2); d.text((540,660),"WHAT'S YOUR 100M TIME?",font=BI(int(78*(.7+.3*k))),fill=WH,anchor='mm',stroke_width=9,stroke_fill=(0,0,0))
        if t>=58.9:
            k=back((t-58.9)/.2); w=int(300*k)
            d.rounded_rectangle([540-w,1700,540+w,1810],26,fill=OR);
            if k>.6: d.text((540,1755),'FOLLOW SLIDER A',font=BI(60),fill=(10,10,14),anchor='mm')
    if t<56.1 or t<58.9: draw_caption(L,d,t)
    im.alpha_composite(L); im.convert('RGB').save(f'{OUT}/{n:04d}.jpg',quality=94)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    ns=[n for n in range(a,b,step) if os.path.exists(f'{SRC}/{n:04d}.json')]
    with Pool(4) as p: p.map(one,ns)
