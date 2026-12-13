# ov.py (season prep) : editorial black / white / red look   usage: ov.py F0 F1 | ov.py --still f1,f2 outdir
import json, math, os, sys, re, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FPS=30; W,H=1920,1080
I='/usr/share/fonts/opentype/inter/'
_fc={}
def font(kind,s):
    k=(kind,s)
    if k not in _fc:
        p={'be':'/root/.fonts/BebasNeue.ttf','an':'/root/.fonts/Anton.ttf','bl':I+'Inter-Black.otf','eb':I+'Inter-ExtraBold.otf','sb':I+'Inter-SemiBold.otf','md':I+'Inter-Medium.otf','bi':I+'Inter-BlackItalic.otf'}[kind]
        _fc[k]=ImageFont.truetype(p,s)
    return _fc[k]
WH=(255,255,255); BK=(14,14,14); RED=(235,30,40); PAPER=(240,236,228); GREY=(120,120,120); INK=(22,22,22)
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); BRK=TL['breaks']; DUR=TL['dur']
def cl(x): return min(1,max(0,x))
eo=lambda x:1-(1-cl(x))**3
def back(x):
    x=cl(x); c1=1.7; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def st_t(s,k):
    if isinstance(k,int): return s['sent'][min(k,len(s['sent'])-1)]['t0']-s['bt0']
    return k
def wt(s,word,dflt=.5):
    for x in s['sent']:
        i=x['text'].lower().find(word.lower())
        if i>=0: return x['t0']-s['bt0']+(x['t1']-x['t0'])*i/max(1,len(x['text']))
    return dflt
def txt(d,xy,s,f,fill=WH,anchor='mm',sw=0,sf=(0,0,0)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sf)
def layer(w=W,h=H): return Image.new('RGBA',(w,h),(0,0,0,0))
def paste(base,lay,sc,cx,cy,alpha=1.0):
    if sc<=.01 or alpha<=.01: return
    L2=lay if abs(sc-1)<1e-3 else lay.resize((max(1,int(lay.width*sc)),max(1,int(lay.height*sc))),Image.BILINEAR)
    if alpha<1: L2=L2.copy(); L2.putalpha(L2.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(L2,(int(cx-L2.width/2),int(cy-L2.height/2)))
def fitf(kind,s,text,maxw):
    while font(kind,s).getlength(text)>maxw and s>20: s-=4
    return font(kind,s)
# ---------- paper background (gfx scenes) ----------
random.seed(3)
_n=(np.random.RandomState(1).rand(H//2,W//2)*14-7)
_np=np.dstack([_n]*3)
PBASE=np.clip(np.asarray(Image.new('RGB',(W,H),PAPER),dtype=np.float32)+np.kron(_np,np.ones((2,2,1)))[:H,:W],0,255).astype(np.uint8)
def paper(t):
    im=Image.fromarray(PBASE).convert('RGBA'); d=ImageDraw.Draw(im)
    # faint grid + drifting red rule
    for x in range(0,W,96): d.line([(x,0),(x,H)],fill=(226,221,212),width=1)
    for y in range(0,H,96): d.line([(0,y),(W,y)],fill=(226,221,212),width=1)
    return im
# ---------- 3D grade: contrast + cool shadows + vignette + grain ----------
yy,xx=np.mgrid[0:H,0:W]; VIG=(1-.55*(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.72))**2)).clip(.35,1)[...,None].astype(np.float32)
def grade(img,f):
    a=np.asarray(img.convert('RGB'),dtype=np.float32)/255
    a=np.clip((a-.5)*1.12+.5,0,1); lum=a.mean(2,keepdims=True)
    a=a*(1-.18*(1-lum))+np.array([.0,.01,.04])*(1-lum)*.6
    a=a*VIG; g=np.random.RandomState(f%97).randn(H//4,W//4,1).astype(np.float32)*.018
    a=a+np.kron(g,np.ones((4,4,1)))[:H,:W]
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).convert('RGBA')
# ---------- 3D overlays ----------
def stamp(img,text,tt,y=300):
    if tt<0: return
    f=fitf('be',150,text,1500); tw=f.getlength(text)
    k=eo(tt/.28); L=layer(int(tw+120),210); d=ImageDraw.Draw(L)
    wipe=int(L.width*k)
    d.rectangle([0,20,wipe,190],fill=WH)
    d.rectangle([0,20,min(wipe,16),190],fill=RED)
    if k>.5: txt(d,(L.width/2+6,108),text,f,fill=BK)
    paste(img,L,1,W/2,y,alpha=cl(tt/.06))
def card(img,text,tt,y=470):
    if tt<0: return
    f=fitf('eb',58,text,1500); tw=f.getlength(text); k=eo(tt/.3)
    L=layer(int(tw+90),110); d=ImageDraw.Draw(L)
    d.rectangle([0,0,L.width,L.height],fill=RED+(255,)); txt(d,(L.width/2,56),text,f,fill=WH)
    paste(img,L,1,W/2,y+(1-k)*40,alpha=cl(tt/.15))
def big(img,num,sub,tt):
    if tt<0: return
    k=back(tt/.3); L=layer(1600,520); d=ImageDraw.Draw(L)
    txt(d,(800,230),num,font('be',360),fill=WH,sw=0); d.rectangle([520,420,1080,428],fill=RED)
    txt(d,(800,475),sub,fitf('eb',52,sub,1500),fill=WH)
    paste(img,L,.8+.2*k,W/2,420,alpha=cl(tt/.12))
def tag(img,num,title,lines,tt,s,tb):
    if tt<0: return
    k=eo(tt/.4); x0=90-(1-k)*700; L=layer(); d=ImageDraw.Draw(L)
    fT=fitf('be',120,title,800); tw=max(fT.getlength(title),max(font('eb',46).getlength(x) for x in lines))+60
    d.rectangle([x0,200,x0+tw+40,200+150+len(lines)*80],fill=(10,10,10,215))
    d.rectangle([x0,200,x0+14,200+150+len(lines)*80],fill=RED)
    txt(d,(x0+50,235),num,font('be',70),fill=RED,anchor='lm'); txt(d,(x0+50,312),title,fT,fill=WH,anchor='lm')
    ts=[st_t(s,min(i+1,len(s['sent'])-1)) for i in range(len(lines))]
    for i,ln in enumerate(lines):
        ti=tt-(.5+i*.35) if len(s['sent'])<2 else tb-ts[i]+.1
        ki=eo(ti/.3)
        if ti<0: continue
        y=405+i*80; d.rectangle([x0+50,y-6,x0+62,y+6],fill=RED)
        txt(d,(x0+85+(1-ki)*40,y),ln,font('eb',46),fill=(255,255,255,int(255*cl(ti/.15))),anchor='lm')
    img.alpha_composite(L)
def chk(img,title,items,words,tt,s,tb):
    if tt<0: return
    k=eo(tt/.35); L=layer(); d=ImageDraw.Draw(L); x1=W-90+(1-k)*800
    ww=max(font('eb',46).getlength(x) for x in items)+170; x0=x1-ww
    d.rectangle([x0,200,x1,300+len(items)*86],fill=(245,242,236,235))
    txt(d,(x0+40,250),title,font('be',70),fill=RED,anchor='lm')
    for i,(it,w) in enumerate(zip(items,words)):
        ti=tb-wt(s,w,.5+i*.6)+.05; y=345+i*86
        d.rectangle([x0+40,y-24,x0+88,y+24],outline=BK,width=5)
        if ti>0:
            e=eo(ti/.2); d.line([(x0+48,y),(x0+60+e*0,y+14),(x0+48+e*36,y-18*e)],fill=RED,width=9)
        txt(d,(x0+112,y),it,font('eb',44),fill=BK if ti>0 else (150,150,150),anchor='lm')
    img.alpha_composite(L)
def menu(img,items,tt,s,tb):
    words=['gym','track','sleep','food','spikes','mindset']
    L=layer(); d=ImageDraw.Draw(L); y=860; tot=len(items)
    for i,it in enumerate(items):
        ti=tb-wt(s,words[i],.5+i*.5)+.05
        if ti<0: continue
        k=back(ti/.25); cx=W/2+(i-(tot-1)/2)*290
        P=layer(270,100); g=ImageDraw.Draw(P); g.rectangle([0,0,270,100],fill=WH); g.rectangle([0,0,270,10],fill=RED)
        txt(g,(135,58),it,fitf('be',72,it,240),fill=BK); paste(L,P,.6+.4*k,cx,y)
    img.alpha_composite(L)
def quote(img,a,b,tt):
    if tt<0: return
    L=layer(); d=ImageDraw.Draw(L); d.rectangle([0,0,W,H],fill=(0,0,0,int(120*cl(tt/.4))))
    k1=eo(tt/.35); k2=eo((tt-.9)/.35)
    txt(d,(W/2,330),'“',font('be',260),fill=RED)
    txt(d,(W/2,460+(1-k1)*30),a,font('be',130),fill=(255,255,255,int(255*k1)))
    if tt>.9: txt(d,(W/2,600+(1-k2)*30),b,font('be',130),fill=RED+(int(255*k2),))
    img.alpha_composite(L)
def ov3d(img,s,f,t):
    tb=t-s['bt0']; ov=s['ov']
    for j,e in enumerate(ov):
        tt=tb-st_t(s,e[1])
        nxt=[st_t(s,o[1]) for o in ov[j+1:] if o[0]==e[0]=='stamp']
        if nxt and tb>=nxt[0]: continue
        k=e[0]
        if k=='stamp': stamp(img,e[2],tt)
        elif k=='card': card(img,e[2],tt)
        elif k=='big': big(img,e[2],e[3],tt)
        elif k=='tag': tag(img,e[2],e[3],e[4],tt,s,tb)
        elif k=='chk': chk(img,e[2],e[3],e[4],tt,s,tb)
        elif k=='menu': menu(img,e[2],tt,s,tb)
        elif k=='quote': quote(img,e[2],e[3],tt)
# ---------- gfx scenes (paper) ----------
def head(d,text,tb,y=120,col=BK):
    k=eo(tb/.35); txt(d,(W/2,y),text,fitf('be',120,text,1700),fill=col)
    w=font('be',120).getlength(text)*k; d.rectangle([W/2-w/2,y+62,W/2+w/2,y+70],fill=RED)
def g_count(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'63 DAYS. THAT’S IT.',tb)
    used=int(cl((tb-1.0)/4.5)*63)
    for i in range(63):
        r,c=divmod(i,9); x=W/2-(9*96)/2+c*96+48; y=235+r*86
        ti=tb-.1-i*.012
        if ti<0: continue
        k=back(ti/.2); sz=34*k
        if i<used: d.rectangle([x-sz,y-sz,x+sz,y+sz],fill=RED)
        else: d.rectangle([x-sz,y-sz,x+sz,y+sz],outline=BK,width=4)
    txt(d,(W/2,900),f'{63-used} DAYS LEFT',font('be',90),fill=RED if used>30 else BK)
SHOE={}
def shoe(n,h):
    k=(n,h)
    if k not in SHOE:
        im=Image.open(f'/home/user/claude-todo-demo/track-channel/spikes-short/shoes/{n}.png').convert('RGBA'); bb=im.getbbox(); im=im.crop(bb)
        SHOE[k]=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    return SHOE[k]
def silh(im):
    a=im.getchannel('A'); s=Image.new('RGBA',im.size,BK+(255,)); s.putalpha(a); return s
def shadow(img,cx,cy,w):
    L=layer(); d=ImageDraw.Draw(L); d.ellipse([cx-w/2,cy-26,cx+w/2,cy+26],fill=(0,0,0,70)); img.alpha_composite(L.filter(ImageFilter.GaussianBlur(14)))
def g_tease(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'MY PERSONAL PICK',tb)
    for i,n in enumerate(['nike','adi','puma']):
        ti=tb-.3-i*.2
        if ti<0: continue
        sh=silh(shoe(n,300)); cx=W/2+(i-1)*560; bob=math.sin(tb*2+i)*8
        shadow(img,cx,770,420); paste(img,sh,.7+.3*back(ti/.3),cx,560+bob)
        txt(d,(cx,880),'?',font('be',140),fill=RED)
    if tb>wt(s,'fights',2.5): stamp(img,'FIGHTS INCOMING',tb-wt(s,'fights',2.5),y=895)
def g_cal(img,tb,s):
    tb=tb+(s['bt0']-TL['beats'][[b['id'] for b in TL['beats']].index('cal')]['t0'])
    d=ImageDraw.Draw(img); head(d,'THE 9-WEEK PLAN',tb)
    b2=[b for b in TL['beats'] if b['id']=='cal2'][0]; base=[b for b in TL['beats'] if b['id']=='cal'][0]['t0']
    T=[b2['sent'][i]['t0']-base for i in range(3)]
    names=[('GET STRONG','HEAVY LIFTS · VOLUME'),('POWER + SPEED','JUMPS · FLYS · BLOCKS'),('SHARPEN','LESS VOLUME · FEEL FAST')]
    for i in range(9):
        blk=i//3; x=W/2-(9*190)/2+i*190+95; ti=tb-.2-i*.06
        if ti<0: continue
        lit=tb>T[blk]; k=back(ti/.25); hh=240*k
        col=RED if lit and blk==[j for j in range(3) if tb>T[j]][-1] else (BK if lit else WH)
        d.rectangle([x-82,520-hh/2,x+82,520+hh/2],fill=col,outline=BK,width=5)
        if k>.6: txt(d,(x,470),'WEEK',font('be',40),fill=WH if lit else BK); txt(d,(x,545),str(i+1),font('be',130),fill=WH if lit else BK)
    for j in range(3):
        if tb>T[j]:
            k=eo((tb-T[j])/.35); cx=W/2-(9*190)/2+j*570+285
            txt(d,(cx,730+(1-k)*30),names[j][0],font('be',88),fill=RED if j==2 else BK); txt(d,(cx,800),names[j][1],font('eb',34),fill=GREY)
            d.line([(cx-260,680),(cx+260,680)],fill=BK,width=4)
    if tb>T[2]+2.2: card(img,'SHOW UP FAST — NOT TIRED',tb-T[2]-2.2,y=940)
def g_week(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'YOUR WEEK',tb)
    D=[('MON','ACCEL','6×30m','+ SQUAT'),('TUE','TEMPO','8×100m','EASY'),('WED','MAX SPEED','4× FLY 30','+ JUMPS'),('THU','TEMPO','8×100m','EASY'),('FRI','SPEED END.','3×150m','+ SQUAT/RDL'),('SAT','REST','','RECOVER'),('SUN','REST','','SLEEP IN')]
    for i,(dy,a,b,c) in enumerate(D):
        ti=tb-.2-i*.1
        if ti<0: continue
        k=back(ti/.25); x=W/2-(7*240)/2+i*240+120
        P=layer(220,420); g=ImageDraw.Draw(P); hard=a in('ACCEL','MAX SPEED','SPEED END.')
        g.rectangle([0,0,220,420],fill=BK if hard else WH,outline=BK,width=5); g.rectangle([0,0,220,70],fill=RED if hard else (210,205,196))
        txt(g,(110,37),dy,font('be',58),fill=WH if hard else BK)
        txt(g,(110,150),a,fitf('be',62,a,200),fill=WH if hard else BK); txt(g,(110,230),b,fitf('eb',38,b,200),fill=RED)
        txt(g,(110,300),c,fitf('eb',30,c,200),fill=(200,200,200) if hard else GREY)
        paste(img,P,.6+.4*k,x,500)
    th=wt(s,'Hurdlers',.3)
    if tb>th:
        k=eo((tb-th)/.35); L=layer(); g=ImageDraw.Draw(L)
        g.rectangle([W/2-700,800+(1-k)*60,W/2+700,950+(1-k)*60],fill=RED)
        txt(g,(W/2,875+(1-k)*60),'HURDLERS: + 5 MIN HURDLE DRILLS · EVERY DAY',fitf('be',80,'HURDLERS: + 5 MIN HURDLE DRILLS · EVERY DAY',1340),fill=WH)
        img.alpha_composite(L)
def clockface(d,cx,cy,r,hh,mm,col=BK):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=col,width=12)
    for i in range(12):
        a=i/12*6.283; d.line([(cx+math.sin(a)*r*.82,cy-math.cos(a)*r*.82),(cx+math.sin(a)*r*.93,cy-math.cos(a)*r*.93)],fill=col,width=6)
    ah=(hh%12+mm/60)/12*6.283; am=mm/60*6.283
    d.line([(cx,cy),(cx+math.sin(ah)*r*.5,cy-math.cos(ah)*r*.5)],fill=col,width=14); d.line([(cx,cy),(cx+math.sin(am)*r*.75,cy-math.cos(am)*r*.75)],fill=RED,width=8)
    d.ellipse([cx-14,cy-14,cx+14,cy+14],fill=RED)
def g_sleepmath(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'THE SLEEP MATH',tb)
    t1=wt(s,'eight to ten',.3); t2=wt(s,'six thirty',2); t3=wt(s,'by ten',3.3); t4=wt(s,'Asleep.',5.5)
    if tb>t1: k=back((tb-t1)/.3); txt(d,(W/2,265),'TEENS NEED 8–10 HOURS',font('be',int(80*(.7+.3*k))),fill=RED)
    if tb>t2:
        k=eo((tb-t2)/.4); clockface(d,W/2+420,540,170,6,30); txt(d,(W/2+420,770),'WAKE UP 6:30',font('be',80),fill=BK)
    if tb>t3:
        p=eo((tb-t3)/1.0); mins=int(22*60+(1-p)*(-(22*60)+(6*60+30)+24*60)); mins=(22*60) if p>=1 else int(30*60+30-p*(8.5*60))%(24*60)
        clockface(d,W/2-420,540,170,mins//60,mins%60,col=BK); txt(d,(W/2-420,770),'ASLEEP BY 10:00',font('be',80),fill=RED)
        d.line([(W/2-180,540),(W/2+180,540)],fill=BK,width=8); d.polygon([(W/2-180,540),(W/2-140,515),(W/2-140,565)],fill=BK)
        txt(d,(W/2,500),'8.5 HRS',font('be',64),fill=RED)
    if tb>t4: stamp(img,'NOT SCROLLING. ASLEEP.',tb-t4,y=900)
def g_plate(img,tb,s):
    base=[b for b in TL['beats'] if b['id']=='carb'][0]; tbase=s['bt0']-base['t0']+tb
    P=[b['t0']-base['t0'] for b in TL['beats'] if b['id'] in('carb','prot','water')]
    d=ImageDraw.Draw(img); head(d,'FUEL',tbase)
    cols=[('CARBS','HARD DAYS',['RICE','PASTA','POTATOES','OATMEAL']),('PROTEIN','EVERY MEAL',['CHICKEN','EGGS','FISH','GREEK YOGURT']),('WATER','ALL DAY',['NOT JUST PRACTICE','EAT ≤ 1 HR AFTER','TRAINING'])]
    for i,(a,b,items) in enumerate(cols):
        ti=tbase-P[i]+.1
        if ti<0: continue
        k=back(ti/.3); cx=W/2+(i-1)*580
        L=layer(520,700); g=ImageDraw.Draw(L)
        g.rectangle([0,0,520,700],fill=WH,outline=BK,width=6); g.rectangle([0,0,520,120],fill=BK if i!=1 else RED)
        txt(g,(260,62),a,font('be',100),fill=WH); txt(g,(260,170),b,font('eb',40),fill=RED if i!=1 else BK)
        for j,it in enumerate(items): txt(g,(260,260+j*78),it,fitf('eb',44,it,460),fill=INK)
        if i==1: g.rectangle([30,590,490,670],fill=(250,226,226)); txt(g,(260,630),'≈ 0.7 g × BODYWEIGHT (LB)',fitf('eb',34,'≈ 0.7 g × BODYWEIGHT (LB)',440),fill=RED)
        paste(img,L,.6+.4*k,cx,600)
def g_shoe(img,tb,s):
    who=s['ex']['who']; d=ImageDraw.Draw(img)
    if who=='nike':
        head(d,'ONLY 100 + 200?',tb); im=shoe('nike',380); nm='NIKE MAXFLY 2'; specs=[('LIGHT','light'),('STIFF','stiff'),('TOP SPEED','Top speed')]
    else:
        head(d,'MY PERSONAL FAVORITE',tb,col=RED); im=shoe('puma',380); nm='PUMA evoSPEED 400 NITRO ELITE 2'; specs=[]
    k=back((tb-.2)/.45); cx=W/2-(250 if specs else 0); bob=math.sin(tb*1.6)*10
    shadow(img,cx,800,560)
    if who=='puma' and tb<.9:
        paste(img,silh(im),.75+.25*k,cx,560+bob,alpha=1)
    else: paste(img,im.rotate(math.sin(tb*1.1)*2,resample=Image.BICUBIC,expand=True),.75+.25*k,cx,560+bob)
    txt(d,(cx,900),nm,fitf('be',90,nm,1300),fill=BK)
    for i,(sp,w) in enumerate(specs):
        ti=tb-wt(s,w,1+i*.7)
        if ti<0: continue
        e=eo(ti/.3); y=420+i*130; x=1350+(1-e)*200
        d.rectangle([x,y-50,x+440,y+50],fill=RED if i==2 else BK); txt(d,(x+220,y),sp,font('be',80),fill=WH)
    if who=='puma' and tb>.9:
        e=back((tb-.9)/.3); L=layer(400,400); g=ImageDraw.Draw(L); g.ellipse([20,20,380,380],fill=RED); txt(g,(200,175),'MY',font('be',110),fill=WH); txt(g,(200,265),'PICK',font('be',110),fill=WH)
        paste(img,L.rotate(12,resample=Image.BICUBIC),.5*e,W/2+520,420)
def g_events(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'WHY THE PUMAS?',tb)
    tn=wt(s,'number three',.6); tev=[wt(s,'the hundred, the',3),wt(s,'two hundred, and',3.6),wt(s,'three hundred hurdles',4.2)]; tm=wt(s,'perfect mix',6.5)
    im=shoe('puma',260); shadow(img,W/2,560,380); paste(img,im,1,W/2,430+math.sin(tb*1.5)*6)
    if tb>tn:
        e=eo((tb-tn)/.3); L=layer(); g=ImageDraw.Draw(L); x=180+(1-e)*-400
        g.rectangle([x,270,x+430,470],fill=WH,outline=BK,width=5); txt(g,(x+215,315),'MY LAST SHORT',font('be',50),fill=GREY)
        txt(g,(x+215,400),'#3 FOR 100m',font('be',80),fill=BK)
        if tb>tev[0]: g.line([(x+20,400),(x+410,400)],fill=RED,width=10)
        img.alpha_composite(L)
    for i,(ev,t) in enumerate(zip(['100m','200m','300m H'],tev)):
        ti=tb-t
        if ti<0: continue
        e=back(ti/.25); cx=W/2+(i-1)*440; L=layer(400,170); g=ImageDraw.Draw(L)
        g.rectangle([0,0,400,170],fill=BK); txt(g,(150,88),ev,font('be',110),fill=WH)
        g.line([(300,90),(330,120),(375,50)],fill=RED,width=14)
        paste(img,L,.6+.4*e,cx,750)
    if tb>tm: stamp(img,'THE PERFECT MIX',tb-tm,y=895)
def g_vs(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'MAXFLYS OR PUMAS?',tb)
    for i,n in enumerate(['nike','puma']):
        ti=tb-.2-i*.25
        if ti<0: continue
        cx=W/2+(i*2-1)*470; k=back(ti/.3); shadow(img,cx,720,520); paste(img,shoe(n,330),.6+.4*k,cx,520+math.sin(tb*2+i*2)*8)
        txt(d,(cx,830),['100 / 200 ONLY','MULTI-EVENT'][i],font('be',80),fill=[BK,RED][i])
    txt(d,(W/2,520),'VS',font('be',200),fill=RED)
    if tb>wt(s,'Comment',1): card(img,'COMMENT YOUR PICK ↓',tb-wt(s,'Comment',1),y=960)
def g_goal(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'WRITE IT DOWN',tb)
    # phone lock screen + sticky note
    k=back((tb-.2)/.4); L=layer(480,900); g=ImageDraw.Draw(L)
    g.rounded_rectangle([0,0,480,900],60,fill=BK); g.rounded_rectangle([18,18,462,882],46,fill=(28,20,24))
    txt(g,(240,140),'6:12',font('eb',110),fill=WH); txt(g,(240,230),'MONDAY',font('sb',30),fill=(200,200,200))
    g.rectangle([60,360,420,620],fill=RED); txt(g,(240,420),'OUTDOOR GOAL',font('be',54),fill=WH); txt(g,(240,530),'10.89',font('be',150),fill=WH)
    paste(img,L,.55*(.6+.4*k),W/2+430,600)
    tn=wt(s,'Put it on your wall',2.2)
    k2=back((tb-.5)/.4); N=layer(560,560); g=ImageDraw.Draw(N); g.rectangle([0,0,560,560],fill=(255,226,90)); g.rectangle([0,0,560,50],fill=(240,205,60))
    txt(g,(280,160),'GOAL TIME',font('be',90),fill=INK)
    p=cl((tb-1.0)/1.2); tx='10.89'[:int(p*5)+0]; txt(g,(280,350),tx,font('be',230),fill=RED)
    paste(img,N.rotate(-4,resample=Image.BICUBIC,expand=True),.7+.3*k2 if tb>.5 else .01,W/2-330,590)
def g_fat(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'TIMES THAT COUNT',tb)
    for i,(a,b,c,col) in enumerate([('HAND TIMED','10.9h','≈ 11.14 FAT (+0.24)',GREY),('FULLY AUTOMATIC','10.89','WHAT COACHES TRUST',RED)]):
        ti=tb-.3-i*wt(s,'real timing',2.5)*.7
        if ti<0: continue
        k=back(ti/.3); cx=W/2+(i*2-1)*440; L=layer(780,560); g=ImageDraw.Draw(L)
        g.rectangle([0,0,780,560],fill=WH,outline=BK,width=6); g.rectangle([0,0,780,110],fill=BK if i==0 else RED)
        txt(g,(390,58),a,font('be',84),fill=WH); txt(g,(390,280),b,font('be',230),fill=INK if i else GREY); txt(g,(390,470),c,fitf('eb',44,c,700),fill=col)
        if i==0 and tb>wt(s,'not hand',4): g.line([(80,280),(700,280)],fill=RED,width=14)
        paste(img,L,.6+.4*k,cx,590)
def g_email(img,tb,s):
    d=ImageDraw.Draw(img); head(d,'EMAIL COACHES NOW',tb)
    k=eo((tb-.2)/.4); L=layer(1300,700); g=ImageDraw.Draw(L)
    g.rounded_rectangle([0,0,1300,700],24,fill=WH,outline=BK,width=5); g.rectangle([0,0,1300,90],fill=BK)
    txt(g,(40,46),'New Message',font('eb',38),fill=WH,anchor='lm')
    rows=[('To:','coach@university.edu'),('Subject:','2027 Sprinter/Hurdler · 100m / 200m / 300mH')]
    for i,(a,b) in enumerate(rows): y=140+i*70; txt(g,(40,y),a,font('sb',36),fill=GREY,anchor='lm'); txt(g,(220,y),b,font('md',36),fill=INK,anchor='lm'); g.line([(40,y+32),(1260,y+32)],fill=(220,220,220),width=2)
    body=[('times','PRs: 100m 10.89 · 200m 22.10 · 300mH 39.8'),('events','Events: 100m, 200m, 300m hurdles'),('goals','Goals this spring: sub-10.8 · state final')]
    for i,(w,ln) in enumerate(body):
        ti=tb-wt(s,w,1+i)
        if ti<0: continue
        n=int(cl(ti/.6)*len(ln)); txt(g,(40,330+i*90),ln[:n],font('md',40),fill=INK,anchor='lm')
        if n<len(ln): pass
    paste(img,L,.72+.1*k,W/2,540,alpha=cl(tb/.2))
    tw=wt(s,"Don't wait",4.5)
    if tb>tw: stamp(img,"DON'T WAIT FOR THEM",tb-tw,y=895)
def g_cta(img,tb,s):
    img.paste((12,12,12),[0,0,W,H]); d=ImageDraw.Draw(img)
    k=back(tb/.4); L=layer(1600,500); g=ImageDraw.Draw(L)
    txt(g,(800,160),'SLIDER',font('be',240),fill=WH); txt(g,(800,360),'ACADEMY',font('be',240),fill=RED)
    paste(img,L,.7+.3*k,W/2,420)
    if tb>.8: card(img,'FOLLOW + OWN YOUR RACE',tb-.8,y=800)
GFX={'count':g_count,'tease':g_tease,'cal':g_cal,'week':g_week,'sleepmath':g_sleepmath,'plate':g_plate,'shoe':g_shoe,'events':g_events,'vs':g_vs,'goal':g_goal,'fat':g_fat,'email':g_email,'cta':g_cta}
# ---------- captions: white text on black strip, live word in red box ----------
NUMS=[('sixty three','63'),('eighty to eighty five percent','80–85%'),('eighty five','85'),('ninety percent','90%'),('seventy percent','70%'),('one fifty','150'),('point seven','0.7'),
 ('eight to ten','8–10'),('six thirty','6:30'),('thirty meters','30m'),('flying thirties','flying 30s'),('Eight hundreds','8 × 100s'),('Six times thirty','6 × 30'),('Three times','3 ×'),
 ('three to five','3–5'),('evoSPEED four hundred','evoSPEED 400'),('Maxfly two','Maxfly 2'),('Nitro Elite two','Nitro Elite 2'),('three hundred hurdles','300 hurdles'),('two hundred','200'),('hundred','100'),
 ('thirty minutes','30 minutes'),('nine weeks','9 weeks'),('nine week','9-week'),('Weeks one to three','Weeks 1–3'),('Weeks four to six','Weeks 4–6'),('Weeks seven to nine','Weeks 7–9'),
 ('three blocks of three','3 blocks of 3'),('Four sets','4 sets'),('Three sets of six','3 sets of 6'),('Three sets of five','3 sets of 5'),('three minutes','3 minutes'),('Four flying','4 flying'),
 ('for twenty','for 20'),('for thirty','for 30'),('Eight minutes','8 minutes'),('eight hours','8 hours'),('six hours','6 hours'),('Five minutes','5 minutes'),('Two times','2 times'),('number three','#3'),('P R','PR')]
def numify(s):
    for a,b in NUMS: s=re.sub(r'\b'+a+r'\b',b,s)
    return s
CH=[]
for b in TL['beats']:
    for s in b['sent']:
        ws=numify(s['text']).split(); n=len(ws); tot=sum(len(w)+1 for w in ws); acc=0; times=[]
        for w in ws: times.append(s['t0']+(s['t1']-s['t0'])*acc/tot); acc+=len(w)+1
        times.append(s['t1'])
        for i in range(0,n,5): CH.append({'w':ws[i:i+5],'ts':times[i:i+6],'t0':times[i]-.05,'t1':times[min(n,i+5)]})
for i,c in enumerate(CH):
    nx=CH[i+1]['t0'] if i+1<len(CH) else c['t1']+.6; c['hide']=min(nx,c['t1']+.5)
def caption(img,t,ongfx):
    for c in CH:
        if c['t0']<=t<c['hide']:
            d=ImageDraw.Draw(img); f=font('eb',54); ws=c['w']
            sp=f.getlength(' '); wl=[f.getlength(w) for w in ws]; tot=sum(wl)+sp*(len(ws)-1)
            x=W/2-tot/2; y=1018 if not ongfx else 1030
            L=layer(); g=ImageDraw.Draw(L); g.rectangle([x-30,y-44,x+tot+30,y+40],fill=(10,10,10,200)); img.alpha_composite(L)
            for j,(w,wd) in enumerate(zip(ws,wl)):
                cur=c['ts'][j]-.02<=t<c['ts'][j+1]+.04
                if cur: d.rectangle([x-8,y-38,x+wd+8,y+34],fill=RED)
                txt(d,(x,y),w,f,fill=WH,anchor='lm'); x+=wd+sp
            return
# ---------- chapter card: paper slides up, huge number + title ----------
def breakcard(img,t):
    for i,b in enumerate(BRK):
        a,z=b['lead0']-.05,b['t1']
        if a<=t<z:
            u=(t-a)/(z-a); dur=z-a; tt=t-a
            kin=eo(tt/.3); kout=eo((tt-(dur-.3))/.3)
            L=paper(t); d=ImageDraw.Draw(L)
            num=f'{i:02d}'
            if b['part']=='C8': num='★'
            txt(d,(W/2-430,560),num if num!='★' else '!',font('be',620),fill=RED)
            k=eo((tt-.15)/.35)
            txt(d,(W/2-80+(1-k)*80,470),'PART' if b['part'] not in('C1','C8') else ('FIRST' if b['part']=='C1' else 'IF IT’S YOUR'),font('be',90),fill=GREY,anchor='lm')
            txt(d,(W/2-80+(1-k)*120,610),b['label'],fitf('be',230,b['label'],1000),fill=BK,anchor='lm')
            # 9-week progress strip
            for j in range(len(BRK)):
                x=W/2-(len(BRK)*110)/2+j*110; d.rectangle([x,900,x+90,915],fill=RED if j<=i else (200,195,186))
            yo=int(H*(1-kin))-int(H*kout)
            img.alpha_composite(L.crop((0,0,W,H)),(0,0)) if yo==0 else img.alpha_composite(L.crop((0,max(0,-yo),W,min(H,H-yo))),(0,max(0,yo)))
            return True
    return False
PARTS=[(b['label'],b['t0']) for b in BRK]
def chrome(img,t,ongfx):
    d=ImageDraw.Draw(img); col=BK if ongfx else WH
    txt(d,(1880,52),'SLIDER',font('be',46),fill=col,anchor='rm');
    # chapter chip top-left
    cur=None
    for lab,tp in PARTS:
        if t>=tp: cur=lab
    if cur:
        f=font('be',40); w=f.getlength(cur)
        d.rectangle([40,28,40+w+70,78],fill=RED); txt(d,(60,54),'●',font('eb',22),fill=WH,anchor='lm'); txt(d,(90,54),cur,f,fill=WH,anchor='lm')
    d.rectangle([0,0,int(W*t/DUR),6],fill=RED)
FS=[None]*int(math.ceil(DUR*FPS)+2)
for s in SH:
    for f in range(s['f0'],min(len(FS),s['f1'])): FS[f]=s
def frame(f):
    t=f/FPS; s=FS[f] or SH[-1]; g=s['mode']=='gfx'
    if g:
        img=paper(t); GFX[s['gfx']](img,t-s['bt0'],s) if s['gfx']!='cta' else g_cta(img,t-s['t0'],s)
    else:
        try: img=grade(Image.open('fr/%04d.jpg'%f),f)
        except Exception: img=Image.new('RGBA',(W,H),(60,0,0,255))
        ov3d(img,s,f,t)
    if f-s['f0']<4 and s['f0']>0:   # hard-cut white flash bar
        k=1-(f-s['f0'])/4; img.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(70*k))))
    bc=breakcard(img,t)
    if not bc: caption(img,t,g)
    if not (g and s['gfx']=='cta') and not bc: chrome(img,t,g)
    return img.convert('RGB')
if __name__=='__main__':
    if sys.argv[1]=='--still':
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in map(int,sys.argv[2].split(',')): frame(f).save(f'{sys.argv[3]}/{f:05d}.jpg',quality=85)
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.stdout.buffer
        for f in range(a,b): out.write(frame(f).tobytes())
