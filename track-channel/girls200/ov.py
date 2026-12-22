# ov.py : composite overlays/graphics/captions -> raw RGB frames on stdout   usage: ov.py F0 F1  (or ov.py --still f1,f2,... outdir)
import json, math, os, sys, re, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1920,1080
I='/usr/share/fonts/opentype/inter/'
FT=lambda n,s: ImageFont.truetype(I+n,s)
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc: _fc[k]={'bi':lambda:FT('Inter-BlackItalic.otf',s),'eb':lambda:FT('Inter-ExtraBold.otf',s),'bl':lambda:FT('Inter-Black.otf',s),
        'an':lambda:ImageFont.truetype('/root/.fonts/Anton.ttf',s),'be':lambda:ImageFont.truetype('/root/.fonts/BebasNeue.ttf',s)}[kind]()
    return _fc[k]
OR=(255,106,0); WH=(255,255,255); RED=(255,60,50); TEAL=(90,220,255); GRN=(80,230,120); DK=(10,10,14)
TL=json.load(open('tl.json')); SH=json.load(open('shots.json'))
BRK=TL['breaks']; DUR=TL['dur']
def cl(x): return min(1,max(0,x))
eo=lambda x:1-(1-cl(x))**3
def back(x):
    x=cl(x); c1=1.9; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def st_t(s,k):  # start time (beat-local seconds) of element start spec
    if isinstance(k,int): return s['sent'][min(k,len(s['sent'])-1)]['t0']-s['bt0']
    return k
# ---------------- background for graphics scenes ----------------
def make_bg(col):
    im=Image.new('RGB',(W,H),(5,4,7)); g=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(g)
    for r in range(900,0,-30):
        a=(1-r/900)**1.6; d.ellipse([W/2-r*1.3,H*.55-r,W/2+r*1.3,H*.55+r],fill=tuple(int(c*a*.55) for c in col))
    g=g.filter(ImageFilter.GaussianBlur(60)); im=Image.fromarray(__import__('numpy').minimum(255,__import__('numpy').asarray(im,dtype='int32')+__import__('numpy').asarray(g,dtype='int32')).astype('uint8'))
    return im
BGS={}
def bokeh_sprite(col,r):
    s=Image.new('RGBA',(r*4,r*4),(0,0,0,0)); d=ImageDraw.Draw(s); d.ellipse([r,r,3*r,3*r],fill=col+(70,)); return s.filter(ImageFilter.GaussianBlur(r*.45))
random.seed(5); BK=[(random.random()*W,random.random()*H*.85,random.choice([14,22,30,40]),random.random()*6.28,.2+random.random()*.6) for _ in range(22)]
_spr={}
def gbg(t,col=OR):
    if col not in BGS: BGS[col]=make_bg(col)
    im=BGS[col].copy().convert('RGBA')
    for x,y,r,ph,sp in BK:
        k=(col,r)
        if k not in _spr: _spr[k]=bokeh_sprite(tuple(min(255,int(c*.7+80)) for c in col),r)
        xx=(x+t*18*sp)%(W+200)-100; yy=y+math.sin(t*.6+ph)*14
        im.alpha_composite(_spr[k],(int(xx-2*r),int(yy-2*r)))
    return im
# ---------------- drawing helpers ----------------
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)):
    d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
def scaled_paste(base,lay,sc,cx,cy,alpha=1.0):
    if sc<=0.01 or alpha<=0.01: return
    L2=lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if alpha<1: L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def panel(d,box,edge=OR,fill=(10,10,14,225),r=22,w=5): d.rounded_rectangle(box,r,fill=fill,outline=edge,width=w)
def stamp(img,text,col,tt,dur=1e9,y=430):
    col=tuple(col)
    if tt<0: return
    k=back(tt/.22); f=font('bi',110 if len(text)<14 else (88 if len(text)<22 else 70))
    tw=f.getlength(text); L=Image.new('RGBA',(int(tw+120),200),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle([10,20,L.width-10,180],18,fill=col+(235,),outline=WH,width=6)
    txt(d,(L.width/2,100),text,f,fill=WH,sw=4,sf=(0,0,0))
    L=L.rotate(-5,expand=True,resample=Image.BICUBIC)
    sh=math.sin(tt*60)*10*max(0,1-tt/.35)
    scaled_paste(img,L,(1.6-.6*k) if tt<.22 else 1.0,W/2+sh,y,alpha=cl(tt/.08))
def card(img,title,sub,tt,y=150):
    if tt<0: return
    k=back(tt/.25); f=font('bi',72); tw=f.getlength(title)
    L=Image.new('RGBA',(int(tw+110),190 if sub else 130),(0,0,0,0)); d=ImageDraw.Draw(L)
    panel(d,[5,5,L.width-5,125]); txt(d,(L.width/2,65),title,f)
    if sub: txt(d,(L.width/2,160),sub,font('eb',40),fill=OR,sw=5)
    scaled_paste(img,L,.55+.45*k,W/2,y+L.height/2-65,alpha=cl(tt/.1))
def stat(img,name,lines,tt,side='R'):
    if tt<0: return
    ww=int(max(680,font('bi',56).getlength(name)+80,max(font('eb',46).getlength(x) for x in lines)+110)); k=eo(tt/.35); x0=W-ww-60 if side=='R' else 70
    L=layer(); d=ImageDraw.Draw(L)
    off=(1-k)*(760 if side=='R' else -760)
    hh=130+len(lines)*78
    panel(d,[x0+off,230,x0+ww+off,230+hh])
    d.rectangle([x0+off,230,x0+ww+off,330],fill=OR); txt(d,(x0+off+30,280),name,font('bi',56),anchor='lm')
    for i,s in enumerate(lines):
        ki=eo((tt-.3-i*.18)/.3)
        if ki<=0: continue
        y=380+i*78; d.rectangle([x0+off+30,y-22,x0+off+40,y+22],fill=OR)
        txt(d,(x0+off+62-(1-ki)*30,y),s,font('eb',46),fill=WH+(int(255*ki),),anchor='lm')
    img.alpha_composite(L)
def bigtext(img,text,sub,tt):
    if tt<0: return
    k=back(tt/.25); f=font('an',300); tw=max(f.getlength(text),font('bi',58).getlength(sub) if sub else 0)
    L=Image.new('RGBA',(int(tw+80),520),(0,0,0,0)); d=ImageDraw.Draw(L)
    txt(d,(L.width/2,220),text,f,fill=WH,sw=10)
    if sub: txt(d,(L.width/2,440),sub,font('bi',58),fill=OR,sw=7)
    scaled_paste(img,L,2.0-1.0*k if tt<.25 else 1,W/2,440,alpha=cl(tt/.1))
def tagj(d,pt,text,tt,dx,dy,col=OR):
    if tt<0 or pt is None: return
    k=eo(tt/.3); px,py=pt[0],pt[1]
    r=12+8*(1-k); d.ellipse([px-r,py-r,px+r,py+r],outline=col,width=5); d.ellipse([px-6,py-6,px+6,py+6],fill=col)
    ex,ey=px+dx*k,py+dy*k; d.line([(px,py),(ex,ey)],fill=col,width=5)
    f=font('eb',44); w=f.getlength(text); bx=ex-w-34 if dx<0 else ex; bx=min(max(bx,20),W-w-54)
    if k>.5:
        d.rounded_rectangle([bx,ey-36,bx+w+34,ey+36],14,fill=(10,10,14,230),outline=col,width=4); txt(d,(bx+17+w/2,ey),text,f)
def arcj(d,c,a,b,label,tt,r=95,col=OR):
    if tt<0: return
    k=eo(tt/.5)
    a1=math.degrees(math.atan2(a[1]-c[1],a[0]-c[0])); a2=math.degrees(math.atan2(b[1]-c[1],b[0]-c[0])); da=(a2-a1+540)%360-180
    d.line([tuple(c[:2]),tuple(a[:2])],fill=WH,width=5); d.line([tuple(c[:2]),tuple(b[:2])],fill=WH,width=5)
    pts=[(c[0]+r*math.cos(math.radians(a1+da*k*i/30)),c[1]+r*math.sin(math.radians(a1+da*k*i/30))) for i in range(31)]
    d.line(pts,fill=col,width=10,joint='curve')
    m=math.radians(a1+da*.5)
    if k>.4: txt(d,(c[0]-(r+95)*math.cos(m),c[1]-(r+95)*math.sin(m)),label,font('bi',64),sw=7)
def dashed(d,a,b,col,w=5,dash=20):
    a=a[:2]; b=b[:2]; Ld=math.dist(a,b); n=max(2,int(Ld/dash))
    for i in range(0,n,2):
        p=[a[j]+(b[j]-a[j])*i/n for j in (0,1)]; q=[a[j]+(b[j]-a[j])*min(n,i+1)/n for j in (0,1)]; d.line([tuple(p),tuple(q)],fill=col,width=w)
def xmark(d,cx,cy,s,col=RED,w=12):
    d.line([(cx-s,cy-s),(cx+s,cy+s)],fill=col,width=w); d.line([(cx-s,cy+s),(cx+s,cy-s)],fill=col,width=w)
def check(d,cx,cy,s,col=GRN,w=12): d.line([(cx-s,cy),(cx-s*.3,cy+s*.7),(cx+s,cy-s*.8)],fill=col,width=w,joint='curve')
def listbox(img,title,items,tt_items,tt,side='R',gap=84):
    if tt<0: return
    ww=int(max(700,font('bi',54).getlength(title)+80,max(font('eb',46).getlength(x) for x in items)+150)); k=eo(tt/.35); x0=W-ww-60; off=(1-k)*(ww+100)
    L=layer(); d=ImageDraw.Draw(L); hh=120+len(items)*gap
    panel(d,[x0+off,210,x0+ww+off,210+hh]); txt(d,(x0+off+34,268),title,font('bi',54),fill=OR,anchor='lm')
    for i,(s,ti) in enumerate(zip(items,tt_items)):
        ki=eo(ti/.3)
        if ki<=0: continue
        y=360+i*gap; check(d,x0+off+60,y,20) if ki>.3 else None
        txt(d,(x0+off+100+(1-ki)*40,y),s,font('eb',46),fill=WH+(int(255*ki),),anchor='lm')
    img.alpha_composite(L)
# ---------------- captions (chunked, highlighted word by proportional timing) ----------------
NUMS=[('twenty five five, twenty five eight', '25.5, 25.8'), ('twenty five five', '25.5'), ('twenty four nine', '24.9'), ('twenty four eight', '24.8'), ('twenty five oh', '25.0'), ('sub twenty five', 'sub 25'), ('Sub twenty five', 'Sub 25'), ('twenty five seconds', '25 seconds'), ('break twenty five', 'break 25'), ('under twenty five', 'under 25'), ('two hundred meter', '200 meter'), ('two hundred meters', '200 meters'), ('two hundred', '200'), ('fifty meters', '50 meters'), ('eight meters per second', '8 m/s'), ('eighteen miles', '18 miles'), ('six tenths', '0.6'), ('five meters', '5 meters'), ('twelve point three', '12.3'), ('twelve point six', '12.6'), ('ninety degrees', '90°'), ('one hundred twenty to one hundred thirty', '120-130'), ('twenty to thirty meters', '20-30 meters'), ('sixty to eighty meters', '60-80 meters'), ('One hundred to one fifty', '100 to 150'), ('Zero to fifty', '0 to 50'), ('Fifty to one hundred', '50 to 100'), ('One fifty to two hundred', '150 to 200'), ('one fifty', '150'), ('one twenty', '120'), ('seven to ten seconds', '7-10 seconds'), ('Thirty to sixty meters', '30-60 meters'), ('eight to ten minutes', '8-10 minutes'), ('Six to eight times one hundred', '6-8 x 100'), ('seventy percent', '70%'), ('ninety five percent', '95%'), ('ninety percent', '90%'), ('fifteen minutes', '15 minutes'), ('ten minutes', '10 minutes'), ('ten minute', '10 minute'), ('A C L', 'ACL'), ('half a second', '0.5 seconds'), ('one hundred meters', '100 meters'), ('hundred meter', '100m'), ('Part one', 'Part 1')]
def numify(s):
    for a,b in NUMS: s=re.sub(r'\b'+a+r'\b',b,s)
    return s
CH=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; times=[]
        for w in ws: times.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        times.append(s['t1'])
        for i in range(0,n,4):
            CH.append({'w':ws[i:i+4],'ts':times[i:i+5],'t0':times[i]-.05,'t1':times[min(n,i+4)]})
for i,c in enumerate(CH):
    nx=CH[i+1]['t0'] if i+1<len(CH) else c['t1']+.6; c['hide']=min(nx,c['t1']+.5)
def caption(img,t):
    for c in CH:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); f=font('bi',66); ws=[w.upper() for w in c['w']]
            sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; tot=sum(wl)+sp*(len(ws)-1)
            x=W/2-tot/2; y=985
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04
                txt(d,(x,y),w,f,fill=OR if cur else WH,anchor='lm',sw=8)
                x+=wd+sp
            return
# ---------------- break card + progress bar + logo ----------------
def breakcard(img,t):
    for b in BRK:
        a,z=b['t0']-.08,b['t1']
        if a<=t<z:
            u=(t-a)/(z-a); L=layer(); d=ImageDraw.Draw(L)
            wi=eo(u/.18); wo=eo((u-.82)/.18)
            x0=W*(wo); x1=W*wi
            d.polygon([(x0-120,0),(x1+120,0),(x1-120,H),(x0-240,H)],fill=OR+(255,))
            pn=b['part'].replace('P','PART ') if b['part']!='BONUS' else 'BONUS'
            k=back((u-.12)/.25)
            T=Image.new('RGBA',(1800,500),(0,0,0,0)); g=ImageDraw.Draw(T)
            txt(g,(900,120),pn,font('bi',80),fill=(20,10,5))
            txt(g,(900,300),b['label'],font('an',230),fill=WH,sw=8,sf=(20,10,5))
            if wi>.9 and wo<.2: scaled_paste(L,T,.7+.3*k,W/2,H/2,alpha=cl((u-.12)/.08)*(1-cl((u-.8)/.1)))
            img.alpha_composite(L); return True
    return False
PARTS=[(b['part'],b['t0']) for b in BRK]
def chrome(img,t):
    d=ImageDraw.Draw(img)
    d.rectangle([0,H-10,W,H],fill=(30,30,34)); d.rectangle([0,H-10,int(W*t/DUR),H],fill=OR)
    for p,tp in PARTS: x=int(W*tp/DUR); d.rectangle([x-2,H-16,x+2,H],fill=WH)
    txt(d,(40,48),'SLIDER',font('bi',34),fill=WH,anchor='lm',sw=3); txt(d,(40+font('bi',34).getlength('SLIDER ')+2,48),'ACADEMY',font('bi',34),fill=OR,anchor='lm',sw=3)
# ---------------- 3D overlays ----------------
PTS={}
def pts(f):
    if f%2 and not os.path.exists('fr/%04d.json'%f): f=f-1 if os.path.exists('fr/%04d.json'%(f-1)) else f+1
    if f not in PTS:
        try:
            P=json.load(open('fr/%04d.json'%f)); sc=1.0
            try:
                if Image.open('fr/%04d.jpg'%f).size[0]==1280: sc=1.5
            except Exception: pass
            def _s(v): return [x*sc for x in v] if isinstance(v,list) and all(isinstance(x,(int,float)) for x in v) else v
            PTS[f]={k:_s(v) for k,v in P.items()} if isinstance(P,dict) else P
        except Exception: PTS[f]={}
    return PTS[f]
def jp(P,n):
    if not P: return None
    ks=n.split('+'); v=[P.get(k) for k in ks]
    if any(x is None for x in v): return None
    return [sum(x[0] for x in v)/len(v),sum(x[1] for x in v)/len(v)]
GROUND={}
def ground(s):
    k=s['f0']
    if k not in GROUND:
        ys=[]
        for f in range(s['f0'],s['f1']):
            p=pts(f)
            for j in ('toe1','toe-1'):
                if j in p: ys.append(p[j][1])
        GROUND[k]=max(ys) if ys else None
    return GROUND[k]
TRAIL={}
def ov3d(img,s,f,t):
    tb=t-s['bt0']; P=pts(f); d=ImageDraw.Draw(img)
    for e in s['ov']:
        if isinstance(e[-1],dict):
            if tb>=st_t(s,e[-1]['end']): continue
            e=e[:-1]
        ty=e[0]; tt=tb-st_t(s,e[1])
        if ty=='pill' and tt>=0:
            k=back(cl(tt/.3)); pulse=1+.035*math.sin(tt*7); P2=Image.new('RGBA',(1120,190),(0,0,0,0)); g=ImageDraw.Draw(P2)
            g.rounded_rectangle([6,6,1114,184],92,fill=(10,10,14,235),outline=OR,width=7)
            txt(g,(560,62),'COMING UP AT THE END',font('eb',40),fill=OR); txt(g,(560,128),'THE #1 REASON',font('an',78))
            scaled_paste(img,P2,k*pulse,W/2,200); continue
        if ty=='stamp': stamp(img,e[2],e[3],tt)
        elif ty=='card': card(img,e[2],e[3],tt,y=(e[4] if len(e)>4 else 150))
        elif ty=='stat': stat(img,e[2],e[3],tt,e[4])
        elif ty=='big': bigtext(img,e[2],e[3],tt)
        elif ty=='tag': tagj(d,jp(P,e[2]),e[3],tt,e[4],e[5],col=(tuple(e[6]) if len(e)>6 else OR))
        elif ty=='arc' and tt>=0 and P:
            sg='-1' if e[2]=='F' else '1'
            if 'kn'+sg in P: arcj(d,P['kn'+sg],P['hip'+sg],P['an'+sg],e[3],tt)
        elif ty=='leaks' and P:
            J=[('an-1','THE FIRST 200',-280,-60),('wr1','THE THIRD 100',260,-120),('kn1','YOUR FORM',280,-40)]
            for i,(j,lab,dx,dy) in enumerate(J): tagj(d,P.get(j),lab,tt-.2-i*.7,dx,dy,col=RED)
            if tt>=0: txt(d,(W/2,150),'3 TIME LEAKS',font('an',110),fill=RED,sw=8)
        elif ty=='lean' and tt>=0 and P:
            a=P.get('an1') if P.get('an1',[0,0])[0]<P.get('an-1',[0,0])[0] else P.get('an-1'); h=P.get('head')
            if a and h:
                k=eo(tt/.5); e2=(a[0]+(h[0]-a[0])*1.15*k,a[1]+(h[1]-a[1])*1.15*k); d.line([tuple(a[:2]),e2],fill=OR,width=10)
                dashed(d,a,(a[0],a[1]-420),WH)
                if k>.5: txt(d,(h[0]+40,h[1]-120),e[2],font('bi',62),sw=7,anchor='lm')
        elif ty=='shin' and tt>=0 and P:
            for sg in ('-1','1'):
                if 'kn'+sg in P: d.line([tuple(P['an'+sg][:2]),tuple(P['kn'+sg][:2])],fill=TEAL,width=10)
            if 'hip1' in P and 'head' in P: d.line([tuple(P['hip1'][:2]),tuple(P['head'][:2])],fill=OR,width=10)
            txt(d,(W/2,250),e[2],font('bi',62),sw=7)
        elif ty=='ruler' and tt>=0 and P:
            g=ground(s) or 900; h=P.get('head',[900,200])[1]-30; x=P.get('head',[900])[0]+260; k=eo(tt/.4)
            d.line([(x,g),(x,g-(g-h)*k)],fill=OR,width=8); d.line([(x-30,g),(x+30,g)],fill=OR,width=8); d.line([(x-30,g-(g-h)*k),(x+30,g-(g-h)*k)],fill=OR,width=8)
            if k>.7: txt(d,(x+50,(g+h)/2),e[2],font('an',120),anchor='lm',sw=8)
        elif ty=='list' and tt>=0:
            listbox(img,e[2],[x[1] for x in e[3]],[tb-st_t(s,x[0])-i*.25 for i,x in enumerate(e[3])],tt)
        elif ty=='xlist' and tt>=0:
            L=layer(); g=ImageDraw.Draw(L)
            for i,(k0,lab) in enumerate(e[2]):
                ti=tb-st_t(s,k0)
                if ti<0: continue
                ki=back(ti/.25); y=300+i*130; f=font('bi',60); w=f.getlength(lab)
                panel(g,[W/2-w/2-110,y-55,W/2+w/2+40,y+55],edge=RED); txt(g,(W/2-w/2-10+w/2+20,y),lab,f)
                xmark(g,W/2-w/2-60,y,26*min(1,ki))
            img.alpha_composite(L)
        elif ty=='phone' and tt>=0:
            k=eo(tt/.3); m=int(60+(1-k)*200)
            d.rounded_rectangle([m+300,m-20,W-m-300,H-m+20-60],40,outline=WH,width=10)
            if int(t*2)%2==0: d.ellipse([m+350,m+30,m+380,m+60],fill=RED)
            txt(d,(m+395,m+45),'REC',font('eb',40),anchor='lm',sw=3)
        elif ty=='contact' and tt>=0 and P:
            g=ground(s)
            for j in ('toe1','toe-1'):
                if g and j in P and P[j][1]>g-14:
                    x,y=P[j][:2]; d.ellipse([x-70,y-22,x+70,y+22],outline=OR,width=7)
                    for a in range(0,360,45): d.line([(x+80*math.cos(math.radians(a)),y+30*math.sin(math.radians(a))),(x+120*math.cos(math.radians(a)),y+45*math.sin(math.radians(a)))],fill=OR,width=5)
            card(img,e[2],None,tt,y=110)
        elif ty=='vline' and tt>=0 and P and 'hip1' in P:
            g=ground(s) or 900; hx=(P['hip1'][0]+P['hip-1'][0])/2; hy=P['hip1'][1]; dashed(d,(hx,hy),(hx,g),TEAL,w=7)
            tagj(d,(hx,g),e[2],tt,240,-120,col=TEAL)
        elif ty=='hline' and tt>=0 and e[2] in P:
            y=P[e[2]][1]; k=eo(tt/.4); dashed(d,(W/2-700*k,y),(W/2+700*k,y),TEAL,w=6); txt(d,(W/2+720*k,y-40),e[3],font('bi',54),fill=TEAL,anchor='rm',sw=6)
        elif ty=='trail' and tt>=0 and e[2] in P:
            key=(s['f0'],e[2]); TR=TRAIL.setdefault(key,{})
            for ff in range(max(s['f0'],f-10),f+1):
                q=pts(ff).get(e[2])
                if q: TR[ff]=q
            seq=[TR[ff][:2] for ff in range(max(s['f0'],f-10),f+1) if ff in TR]
            for i in range(1,len(seq)): d.line([tuple(seq[i-1]),tuple(seq[i])],fill=OR+(int(255*i/len(seq)),),width=4+i)
            txt(d,(W/2,250),e[3],font('bi',64),sw=7)
        elif ty=='xbody' and tt>=0 and P and 'head' in P:
            x=P['head'][0]; dashed(d,(x,P['head'][1]+60),(x,(ground(s) or 900)),RED,w=7)
        elif ty=='next' and tt>=0:
            k=eo(tt/.35); L=layer(); g=ImageDraw.Draw(L); x=-500+k*560
            panel(g,[x,140,x+500,260],edge=WH); txt(g,(x+30,175),'NEXT UP',font('eb',30),fill=OR,anchor='lm'); txt(g,(x+30,222),e[2],font('bi',48),anchor='lm')
            img.alpha_composite(L)
        elif ty=='num' and tt>=0:
            k=back(tt/.25); L=Image.new('RGBA',(1600,420),(0,0,0,0)); g=ImageDraw.Draw(L)
            txt(g,(260,210),str(e[2]),font('an',380),fill=OR,sw=10); txt(g,(470,150),'MISTAKE',font('eb',44),fill=WH,anchor='lm',sw=4)
            txt(g,(470,240),e[3],font('bi',84),anchor='lm',sw=8); xmark(g,1520,210,0)
            scaled_paste(img,L,.6+.4*k,W/2,330,alpha=cl(tt/.1))
            if tt>1.0: xmark(d,W/2-800+470+font('bi',84).getlength(e[3])+70,330+30,36*eo((tt-1)/.2),w=16)
        elif ty=='recap' and tt>=0:
            items=['EXPOSURE','BETTER COMPETITION','NEW TECHNIQUES','NEW COACHES','GETTING OUT THERE','GETTING BEAT ON PURPOSE']
            k=eo(tt/.35); L=layer(); g=ImageDraw.Draw(L); off=(1-k)*300
            panel(g,[120,120+off,1800,860+off]); txt(g,(W/2,180+off),'WHY RUN INVITATIONALS',font('bi',58),fill=OR)
            for i,it in enumerate(items):
                ti=tb-st_t(s,i+1); ki=eo(ti/.3)
                if ki<=0: continue
                col=0; row=i; x=560; y=290+row*100+off
                check(g,x+20,y,20) if ki>.3 else None
                txt(g,(x+60+(1-ki)*40,y),it,font('eb',46),fill=(OR if i==5 else WH)+(int(255*ki),),anchor='lm')
            img.alpha_composite(L)
        elif ty=='fly' and tt>=0:
            k=eo(tt/.4); y=230; x0,x1=260,1660; d.rounded_rectangle([x0-20,y-60,x1+20,y+70],20,fill=(10,10,14,220))
            xm=x0+(x1-x0)*.4; d.rectangle([x0,y-8,x0+(xm-x0)*min(1,k*2),y+8],fill=(120,120,130)); d.rectangle([xm,y-8,xm+(x1-xm)*cl(k*2-1),y+8],fill=OR)
            txt(d,((x0+xm)/2,y+40),'20 m BUILD-UP',font('eb',36)); txt(d,((xm+x1)/2,y+40),'30 m ALL OUT',font('eb',36),fill=OR)
            txt(d,((x0+xm)/2,y-34),'',font('eb',30))
# ---------------- graphics scenes ----------------
def bar100(d,y,x0,x1,marks):
    d.rectangle([x0,y-6,x1,y+6],fill=(80,80,90))
    for m,lab in marks:
        x=x0+(x1-x0)*m/100; d.line([(x,y-26),(x,y+26)],fill=WH,width=4); txt(d,(x,y+55),lab,font('eb',36),fill=(200,200,210))
def runner_dot(d,x,y,col,r=22): d.ellipse([x-r,y-r,x+r,y+r],fill=col,outline=WH,width=4)
def g_title(img,tb,s):
    k=back(tb/.3); L=Image.new('RGBA',(1600,600),(0,0,0,0)); g=ImageDraw.Draw(L)
    v=max(21.98,22.37-(tb-.2)*.45) if tb<1.2 else 21.98
    txt(g,(800,250),'SUB 22',font('an',330),fill=WH,sw=12)
    scaled_paste(img,L,2.2-1.2*k if tb<.3 else 1,W/2,400,alpha=cl(tb/.1))
    d=ImageDraw.Draw(img)
    if tb>.2: txt(d,(W/2,660),f'{v:.2f}',font('an',150),fill=OR if v<22 else WH,sw=8)
    if tb>1.6: card(img,'THE COMPLETE 200m GUIDE',None,tb-1.6,y=820)
def g_speedo(img,tb,s):
    d=ImageDraw.Draw(img); cx,cy,R=W/2,640,330; k=eo(tb/1.6)
    d.arc([cx-R,cy-R,cx+R,cy+R],180,360,fill=(70,70,80),width=34)
    v=9.1*k; ang=180+180*v/13
    d.arc([cx-R,cy-R,cx+R,cy+R],180,ang,fill=OR,width=34)
    for i in range(0,14): a=math.radians(180+180*i/13); d.line([(cx+(R-60)*math.cos(a),cy+(R-60)*math.sin(a)),(cx+(R-30)*math.cos(a),cy+(R-30)*math.sin(a))],fill=WH,width=4)
    a=math.radians(ang); d.line([(cx,cy),(cx+(R-70)*math.cos(a),cy+(R-70)*math.sin(a))],fill=WH,width=12); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=OR)
    txt(d,(cx,cy-120),f'{v:.1f}',font('an',160),sw=8); txt(d,(cx,cy+60),'METERS / SECOND · FOR 200 m',font('eb',40),fill=(210,210,220))
    if tb>st_t(s,1): card(img,'AROUND A CURVE',None,tb-st_t(s,1),y=150)
def g_closer(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1=200,1720; y1,y2=420,620
    for y in (y1,y2): d.rectangle([x0,y-55,x1,y+55],fill=(140,40,25)); d.line([(x0,y+55),(x1,y+55)],fill=WH,width=3)
    d.line([(x1,y1-80),(x1,y2+80)],fill=WH,width=8)
    tt=tb-st_t(s,1); u=cl(tt/2.2)
    xa=x0+(x1-x0)*eo(u); xb=x0+(x1-x0)*eo(u)*(1-2.7/100)
    runner_dot(d,xa,y1,OR); runner_dot(d,xb,y2,(160,160,170))
    txt(d,(x0-20,y1),'10.9',font('an',70),fill=OR,anchor='rm'); txt(d,(x0-20,y2),'11.2',font('an',70),anchor='rm')
    if tb>st_t(s,2):
        k=eo((tb-st_t(s,2))/.4); d.line([(xb,y2+90),(xb+(xa-xb)*k,y2+90)],fill=OR,width=8); txt(d,(xb-30,y2+150),'< 3 METERS',font('bi',60),fill=OR,sw=6)
    if tb>st_t(s,3): card(img,'≈ 1.5 BODY LENGTHS',None,tb-st_t(s,3),y=150)
    if tb>st_t(s,4): stamp(img,'CLOSER THAN YOU THINK',GRN,tb-st_t(s,4))
def phone(d,cx,cy,val,lab,col=WH):
    d.rounded_rectangle([cx-230,cy-400,cx+230,cy+400],50,fill=(20,20,26),outline=(200,200,210),width=8)
    txt(d,(cx,cy-90),val,font('an',170),fill=col,sw=4); txt(d,(cx,cy+60),lab,font('eb',40),fill=(180,180,190))
    d.ellipse([cx-70,cy+170,cx+70,cy+310],fill=OR); txt(d,(cx,cy+240),'STOP',font('eb',34))
def g_watch(img,tb,s):
    d=ImageDraw.Draw(img); v=min(10.80,tb*3.2) if tb<st_t(s,1)+.6 else 10.80
    phone(d,620,560,f'{v:.2f}','STOPWATCH')
    if tb>st_t(s,2): stat(img,'HAND TIME',['THUMB ON A PHONE','HUMAN DELAY','READS ≈ 0.24 s FAST'],tb-st_t(s,2),'R')
def g_watch2(img,tb,s):
    d=ImageDraw.Draw(img); k=eo(tb/.5)
    txt(d,(W/2,480),'21.80',font('an',200),sw=6)
    if tb>.5: txt(d,(W/2,630),'+ 0.24',font('an',150),fill=OR,sw=6)
    if tb>st_t(s,1): txt(d,(W/2,800),'= 22.04',font('an',200),fill=RED,sw=8)
    if tb>st_t(s,1)+.6: stamp(img,'HAND TIMES LIE',RED,tb-st_t(s,1)-.6,y=300)
def g_splits(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1,y=180,1740,560
    d.rectangle([x0,y-6,x1,y+6],fill=(80,80,90))
    for m,lab in [(0,'0'),(100,'100 m'),(200,'200 m')]:
        x=x0+(x1-x0)*m/200; d.line([(x,y-26),(x,y+26)],fill=WH,width=4); txt(d,(x,y+55),lab,font('eb',36),fill=(200,200,210))
    xb=x0+(x1-x0)*.5; d.rectangle([x0,y+90,xb,y+110],fill=(60,120,255)); txt(d,((x0+xb)/2,y+150),'START + CURVE',font('eb',36),fill=(140,190,255))
    d.rectangle([xb,y+90,x1,y+110],fill=OR); txt(d,((xb+x1)/2,y+150),'STRAIGHT',font('eb',36),fill=OR)
    sp=[(0,0),(.3,0),(2.0,100),(3.4,100),(5.0,200)]; m=200 if tb>=5.0 else 0
    for (ta,ma),(t2,mb) in zip(sp,sp[1:]):
        if ta<=tb<t2: m=ma+(mb-ma)*eo((tb-ta)/(t2-ta)); break
    d.rectangle([x0,y-6,x0+(x1-x0)*m/200,y+6],fill=OR); runner_dot(d,x0+(x1-x0)*m/200,y,OR,28)
    for ms,lab,t0,col in [(100,'11.1',st_t(s,1),WH),(200,'21.9',st_t(s,2)+.8,OR)]:
        if tb>t0:
            k=back((tb-t0)/.25); x=x0+(x1-x0)*ms/200
            L=Image.new('RGBA',(360,190),(0,0,0,0)); g=ImageDraw.Draw(L); panel(g,[10,10,350,180]); txt(g,(180,95),lab,font('an',120),fill=col)
            scaled_paste(img,L,k,min(x,1620),y-200)
    if tb>st_t(s,2): card(img,'10.8 COMING HOME',None,tb-st_t(s,2),y=760)
    txt(d,(W/2,170),'SUB-22 SPLITS',font('an',110),sw=6)
def g_wind(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1,y=260,1660,640
    d.rectangle([x0,y-24,x1,y+24],fill=(60,60,70))
    xl=x0+(x1-x0)*2.0/3.0; d.rectangle([xl,y-24,x1,y+24],fill=(120,30,25))
    for v in range(0,4): x=x0+(x1-x0)*v/3; txt(d,(x,y+70),f'+{v}.0',font('eb',38),fill=(200,200,210))
    if tb>st_t(s,1): d.line([(xl,y-70),(xl,y+40)],fill=WH,width=6); txt(d,(xl,y-110),'LEGAL LIMIT +2.0 m/s',font('bi',48),sw=5)
    w=0
    if tb>st_t(s,3): w=2.1*eo((tb-st_t(s,3))/.8)
    elif tb>.2: w=1.2+.3*math.sin(tb*3)
    xw=x0+(x1-x0)*w/3; d.polygon([(xw,y-40),(xw-22,y-80),(xw+22,y-80)],fill=RED if w>2 else WH)
    if tb>st_t(s,3): txt(d,(xw,y-150),f'+{w:.1f}',font('an',110),fill=RED if w>2 else WH,sw=6)
    if tb>st_t(s,2): stat(img,'JORDAN ANTHONY',['RAN 9.75 IN COLLEGE','WIND: +2.1 m/s','DOESN\'T COUNT FOR RECORDS'],tb-st_t(s,2),'R') if tb<st_t(s,3) else None
    if tb>st_t(s,4): stamp(img,'WIND-AIDED',RED,tb-st_t(s,4),y=330)
    txt(d,(W/2,170),'THE WIND RULE',font('an',110),sw=6)
def g_react(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1,y=220,1700,600
    d.rectangle([x0,y-40,x1,y+40],fill=(60,60,70)); xr=x0+(x1-x0)*.1/.3; d.rectangle([x0,y-40,xr,y+40],fill=(170,30,25))
    txt(d,((x0+xr)/2,y),'FALSE START',font('eb',36))
    for v in (0,.1,.2,.3): x=x0+(x1-x0)*v/.3; txt(d,(x,y+80),f'{v:.3f} s',font('eb',36),fill=(200,200,210))
    if tb>st_t(s,1):
        k=eo((tb-st_t(s,1))/.5); d.line([(xr,y-90),(xr,y+50)],fill=WH,width=6); txt(d,(xr,y-130),'0.100 s',font('an',80),sw=5)
    t0=.3; m=.05+.12*cl((tb-t0)/1.2); x=x0+(x1-x0)*m/.3; runner_dot(d,x,y,OR,30)
    txt(d,(W/2,170),'REACTION TIME',font('an',110),sw=6)
    if tb>st_t(s,2): card(img,'NO HUMAN REACTS THAT FAST',None,tb-st_t(s,2),y=760)
    if tb>st_t(s,3): stamp(img,'STOP GUESSING',OR,tb-st_t(s,3))
def g_harvard(img,tb,s):
    d=ImageDraw.Draw(img); stat(img,'HARVARD STUDY · 2000',['WEYAND ET AL.','FAST vs SLOW RUNNERS'],tb-st_t(s,1),'L')
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); y=420
        txt(d,(1450,330),'LEG SWING TIME',font('bi',54),fill=OR,sw=5)
        for i,(lab,col) in enumerate([('FAST',OR),('SLOW',(160,160,170))]):
            k=eo((tt-i*.3)/.6); yy=y+i*150; d.rectangle([1100,yy,1100+600*k,yy+80],fill=col); txt(d,(1080,yy+40),lab,font('eb',44),anchor='rm')
        if tt>1.2: txt(d,(1450,780),'= SAME',font('an',120),sw=6)
def g_steps(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1=180,1740
    for i,(lab,n,col,y) in enumerate([('BOLT',41,OR,430),('YOU',50,(170,170,180),680)]):
        k=cl(tb/2.4); shown=int(n*k)
        txt(d,(x0,y-120),lab,font('an',90),anchor='lm',sw=5); txt(d,(x1,y-120),f'{shown}',font('an',110),fill=col,anchor='rm',sw=5)
        for j in range(shown):
            x=x0+(x1-x0)*(j+.5)/n; yy=y+(-18 if j%2 else 18); d.ellipse([x-9,yy-14,x+9,yy+14],fill=col)
    txt(d,(W/2,150),'STEPS FOR 100 m',font('an',100),sw=6)
    if tb>st_t(s,2): stamp(img,'27+ MPH TOP SPEED',OR,tb-st_t(s,2),y=850)
def g_decel(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1,y0,y1=240,1680,860,300
    d.line([(x0,y0),(x1,y0)],fill=WH,width=4); d.line([(x0,y0),(x0,y1-40)],fill=WH,width=4)
    txt(d,((x0+x1)/2,y0+50),'DISTANCE (m)',font('eb',36),fill=(200,200,210)); txt(d,(x0-30,y1+40),'SPEED',font('eb',36),fill=(200,200,210),anchor='rm')
    for m in (0,20,40,60,80,100): x=x0+(x1-x0)*m/100; txt(d,(x,y0+20),str(m),font('eb',28),fill=(170,170,180))
    k=cl((tb-.2)/2.0)
    for drop,col,w in [(.16,(150,150,160),5),(.11,(150,150,160),5),(.05,OR,10)]:
        P=[]
        for i in range(0,int(100*k)+1):
            m=i; v=(1-math.exp(-m/18))*(1-drop*cl((m-60)/40)**1.3); P.append((x0+(x1-x0)*m/100,y0-(y0-y1)*v))
        if len(P)>1: d.line(P,fill=col,width=w,joint='curve')
    txt(d,(W/2,170),'EVERYBODY SLOWS DOWN',font('an',100),sw=6)
    if tb>st_t(s,3): stamp(img,'WINNER SLOWS DOWN LEAST',OR,tb-st_t(s,3),y=640)
def g_race(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1=200,1720; n=8; ytop=300; lh=70
    for i in range(n):
        y=ytop+i*lh; d.rectangle([x0,y,x1,y+lh-6],fill=(150,42,26)); txt(d,(x0-30,y+lh/2),str(i+1),font('eb',34),anchor='rm')
    d.line([(x1,ytop-20),(x1,ytop+n*lh+10)],fill=WH,width=8)
    ph=s['ex'].get('phase',0); random.seed(9)
    rts=[.142,.151,.139,.178,.146,.155,.149,.160]; LY=3
    if ph==0: prog=lambda i:cl((tb-1.0-rts[i]*4)/6)*.25
    else: prog=lambda i:.25+.75*eo(cl((tb-.2)/3.0))*( (1.0 if i==LY else .9965-.0012*((i*37)%5)) )
    for i in range(n):
        x=x0+(x1-x0)*prog(i); y=ytop+i*lh+lh/2-3; runner_dot(d,x,y,OR if i==LY else (190,190,200),24 if i==LY else 18)
    if ph==0:
        txt(d,(W/2,170),'PARIS 2024 · 100m FINAL',font('an',96),sw=6)
        if tb>st_t(s,1): tagj(d,(x0+(x1-x0)*prog(LY),ytop+LY*lh+lh/2),'LYLES · 0.178 s · SLOWEST',tb-st_t(s,1),330,-150)
    else:
        txt(d,(W/2,170),'PARIS 2024 · 100m FINAL',font('an',96),sw=6)
        if tb>2.6: stat(img,'NOAH LYLES',['GOLD · 9.79','WON BY 0.005 s','KEPT HIS FORM'],tb-2.6,'R') if tb<st_t(s,1)+1.5 else card(img,'HE KEPT HIS FORM',None,tb-st_t(s,1)-1.5,y=880)
def g_kerley(img,tb,s):
    d=ImageDraw.Draw(img); txt(d,(W/2,170),'FRED KERLEY',font('an',110),sw=6)
    steps=[(1,'400m RUNNER',WH),(2,'WORLDS 400m BRONZE (2019)',(205,127,50)),(3,'OLYMPIC 100m SILVER (2021)',(200,200,210)),(3,'100m WORLD CHAMPION (2022)',OR)]
    x0,x1,y=220,1700,560; d.line([(x0,y),(x1,y)],fill=(90,90,100),width=8)
    for i,(k0,lab,col) in enumerate(steps):
        tt=tb-st_t(s,k0)-(1.4 if i==3 else 0)
        if tt<0: continue
        k=back(tt/.3); x=x0+(x1-x0)*i/3; d.line([(x0,y),(x,y)],fill=OR,width=8); r=30*k; d.ellipse([x-r,y-r,x+r,y+r],fill=col,outline=WH,width=4)
        yy=y-110 if i%2==0 else y+110
        L=Image.new('RGBA',(560,120),(0,0,0,0)); g=ImageDraw.Draw(L); panel(g,[5,5,555,115],edge=col); txt(g,(280,60),lab,font('eb',34))
        scaled_paste(img,L,k,x if 0<i<3 else (x+150 if i==0 else x-220),yy)
def g_powell(img,tb,s):
    d=ImageDraw.Draw(img); n=int(97*eo(cl((tb-.2)/2.4)))
    txt(d,(W/2,470),str(n),font('an',420),fill=OR,sw=10); txt(d,(W/2,770),'SUB-10 RACES · ASAFA POWELL',font('bi',60),sw=6)
    if tb>st_t(s,1): card(img,'MORE THAN ANYBODY, EVER',None,tb-st_t(s,1),y=110)
    if tb>st_t(s,3): stamp(img,'SHOW UP. AGAIN.',GRN,tb-st_t(s,3),y=860)
def g_sleep(img,tb,s):
    d=ImageDraw.Draw(img); k=back(tb/.4); cx,cy=W/2-420,520; r=170*k
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(240,220,160)); d.ellipse([cx-r+70*k,cy-r-20*k,cx+r+70*k,cy+r-20*k],fill=(12,10,20))
    txt(d,(W/2+250,450),'8+ HOURS',font('an',190),sw=8)
    if tb>st_t(s,1): txt(d,(W/2+250,640),'FASTER WHILE YOU SLEEP',font('bi',54),fill=OR,sw=6)
    if tb>st_t(s,1)+.8: txt(d,(W/2+250,720),'NOT WHILE YOU SCROLL',font('bi',54),fill=WH,sw=6)
def g_nuggets(img,tb,s):
    d=ImageDraw.Draw(img); tt=tb-st_t(s,1); n=int(1000*eo(cl(tt/2.2))) if tt>0 else 0
    random.seed(3)
    for i in range(min(60,n//16)):
        x=200+random.random()*1520; y=330+random.random()*500; d.rounded_rectangle([x-36,y-26,x+36,y+26],20,fill=(214,150,60),outline=(150,90,30),width=4)
    txt(d,(W/2,180),'BEIJING 2008',font('an',90),sw=6)
    if tt>0: txt(d,(W/2,620),f'~{n:,}',font('an',260),fill=WH,sw=10); txt(d,(W/2,800),'CHICKEN NUGGETS',font('bi',70),fill=OR,sw=7)
    if tb>st_t(s,2): stamp(img,'YOU\'RE NOT USAIN BOLT',RED,tb-st_t(s,2),y=330)
    if tb>st_t(s,4): card(img,'EAT A REAL MEAL',None,tb-st_t(s,4),y=820)
def g_cta(img,tb,s):
    d=ImageDraw.Draw(img); k=back(tb/.35)
    L=Image.new('RGBA',(1400,260),(0,0,0,0)); g=ImageDraw.Draw(L)
    fa=font('an',200); w1=fa.getlength('SLIDER '); w2=fa.getlength('ACADEMY'); x=700-(w1+w2)/2
    txt(g,(x,130),'SLIDER',fa,fill=WH,sw=8,anchor='lm'); txt(g,(x+w1,130),'ACADEMY',fa,fill=OR,sw=8,anchor='lm')
    scaled_paste(img,L,.6+.4*k,W/2,330)
    if tb>.4: card(img,'COMMENT YOUR 200m PR ↓',None,tb-.4,y=520)
    if tb>st_t(s,1):
        tt=tb-st_t(s,1); kk=back(tt/.3); pulse=1+.04*math.sin(tt*8)
        B=Image.new('RGBA',(820,170),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([5,5,815,165],80,fill=RED); txt(g,(410,85),'FOLLOW',font('bi',90))
        scaled_paste(img,B,kk*pulse,W/2,740)
        txt(d,(W/2,880),'OR GET CAUGHT ON THE STRAIGHT',font('bi',56),fill=WH,sw=6)
GFX={'title':g_title,'speedo':g_speedo,'closer':g_closer,'watch':g_watch,'watch2':g_watch2,'splits':g_splits,'wind':g_wind,'react':g_react,'harvard':g_harvard,
     'steps':g_steps,'decel':g_decel,'race':g_race,'kerley':g_kerley,'powell':g_powell,'sleep':g_sleep,'nuggets':g_nuggets,'cta':g_cta}
import gfxsha; gfxsha.__dict__.update({k:v for k,v in globals().items() if not k.startswith('__')}); GFX.update(gfxsha.GFXSU)
LOOKC={'P2':(170,60,255),'P4':(40,120,255),'P6':(40,230,160)}
SST=[x['t0'] for b in TL['beats'] for x in b['sent']]
FS=[None]*int(math.ceil(DUR*FPS)+2)
for s in SH:
    for f in range(s['f0'],s['f1']): FS[f]=s

import numpy as _np, racekit as RK
def comp2(f):
    if not os.path.exists('fr/%04d.jpg'%(f+200000)) and f%2:
        f=f-1 if os.path.exists('fr/%04d.jpg'%(f+199999)) else f+1
    A=_np.asarray(Image.open('fr/%04d.jpg'%(f+200000)).convert('RGB')).astype(_np.float32)
    B=_np.asarray(Image.open('fr/%04d.jpg'%(f+100000)).convert('RGB')).astype(_np.float32)
    R_,G_,B_=B[...,0],B[...,1],B[...,2]
    bg=(_np.minimum(R_,B_)-G_)/_np.maximum(1,_np.maximum(R_,B_)); al=_np.clip((.5-bg)/.15,0,1)
    D=B.copy(); m=_np.minimum(_np.minimum(R_,B_),G_+20)
    D[...,0]=_np.minimum(R_,_np.maximum(m,R_*al)); D[...,2]=_np.minimum(B_,_np.maximum(m,B_*al))
    C=A*(1-al[...,None])+D*al[...,None]
    return Image.fromarray(C.astype('uint8')).resize((W,H),Image.BICUBIC).convert('RGBA')
def _hx(c): return ((c>>16)&255,(c>>8)&255,c&255)
def namechip(d,x,y,P,anchor='lm',extra=''):
    K=RK.K[P[0]]; b=_hx(K['b']); a=_hx(K['a']); fnt=font('eb',40); w=fnt.getlength(P[1]+extra)+90
    x0=x if anchor=='lm' else x-w
    d.rounded_rectangle([x0,y-34,x0+w,y+34],18,fill=(10,10,14,225),outline=a,width=4); d.ellipse([x0+18,y-16,x0+50,y+16],fill=b,outline=a,width=3)
    txt(d,(x0+66,y),P[1]+extra,fnt,anchor='lm')
def hud(img,s,f,t):
    h=s['ex']['heat']; ev,D,A,B=RK.H[h]; d=ImageDraw.Draw(img); mode=s['ex']['hud']
    if mode=='names':
        namechip(d,40,120,A,extra=f"  {A[2]:.2f}"); namechip(d,40,200,B,extra=f"  {B[2]:.2f}"+(' (EST)' if 'EST' in B[3] else '')); return
    if mode in('lj1','lj2'):
        if mode=='lj1':
            P=A if s['ex']['who']=='A' else B; namechip(d,40,120,P)
            if t-s['t0']>1.6+1.9/.7: txt(d,(W/2,300),f"{P[2]:.2f} m",font('an',150),fill=OR,sw=10)
        else:
            namechip(d,40,120,A,extra=f"  {A[2]:.2f} m"); namechip(d,40,200,B,extra=f"  {B[2]:.2f} m")
        return
    if mode=='race':
        tg=t-s['ex']['gun']
        d.rounded_rectangle([W/2-170,40,W/2+170,130],20,fill=(10,10,14,230),outline=OR,width=4)
        tc=max(0,min(tg,max(A[2],B[2])))
        txt(d,(W/2,86),f"{tc:05.2f}",font('an',76),fill=WH)
        y0=170
        for i,P in enumerate([A,B]):
            y=y0+i*80; done=tg>=P[2]; namechip(d,40,y,P,extra=(f"  {P[2]:.2f}" if done else ''))
        x0,x1=W/2-500,W/2+500; yb=y0+200
        d.rounded_rectangle([x0,yb-8,x1,yb+8],8,fill=(40,40,50,220))
        for P in (A,B):
            zz=min(D,RK.z(P[2],D,ev,tg)); runner_dot(d,x0+(x1-x0)*zz/D,yb,_hx(RK.K[P[0]]['b']),16)
        if -0.9<tg<0: txt(d,(W/2,540),'SET',font('an',160),sw=10)
        return
    if mode=='replay':
        d.rounded_rectangle([40,60,420,140],20,fill=(220,30,40,235)); txt(d,(230,100),'REPLAY • FINISH',font('an',56))
        namechip(d,40,200,A,extra=f"  {A[2]:.2f}"); namechip(d,40,280,B,extra=f"  {B[2]:.2f}")
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]
    if s['mode']=='gfx':
        img=gbg(t,LOOKC.get(s['part'],OR)); GFX[s['gfx']](img,t-s['bt0'],s)
    else:
        if s['ex'].get('two'):
            try: img=comp2(f)
            except Exception: img=Image.new('RGBA',(W,H),(40,0,0,255))
        else:
          ff=f if os.path.exists('fr/%04d.jpg'%f) or f%2==0 else (f-1 if os.path.exists('fr/%04d.jpg'%(f-1)) else f+1)
          try: img=Image.open('fr/%04d.jpg'%ff).convert('RGBA').resize((W,H),Image.BICUBIC)
          except Exception: img=Image.new('RGBA',(W,H),(40,0,0,255))
        r=s['ex'].get('rot')
        if r:
            u=(f-s['f0'])/max(1,s['f1']-s['f0']); ang=r*(.75+.25*math.sin(u*math.pi))
            img=img.rotate(ang,Image.BICUBIC,center=(W/2,H*.75)).resize((int(W*1.2),int(H*1.2)),Image.BILINEAR).crop((int(W*.1),int(H*.1),int(W*.1)+W,int(H*.1)+H))
            ov3d(img,dict(s,ov=[e for e in s['ov'] if e[0] not in('tag','arc','lean','shin','hline','vline','trail','xbody','contact')]),f,t)
        else: ov3d(img,s,f,t)
        if s['ex'].get('hud'): hud(img,s,f,t)
    z=1.0
    for ts in SST:
        dt=t-ts
        if 0<=dt<.4: z+=.035*math.exp(-dt*8)
    if z>1.002:
        im2=img.resize((int(W*z),int(H*z)),Image.BILINEAR); x0=int((W*z-W)/2); y0=int((H*z-H)/2); img=im2.crop((x0,y0,x0+W,y0+H))
    if f-s['f0']<3 and s['f0']>0:
        a=int(90*(1-(f-s['f0'])/3)); img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,a)))
    if not breakcard(img,t):
        caption(img,t)
    chrome(img,t)
    return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=88)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.stdout.buffer
        for f in range(a,b): out.write(frame(f).tobytes())
