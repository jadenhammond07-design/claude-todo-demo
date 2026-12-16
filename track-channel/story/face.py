# procedural anime face close-ups (Micah, Damon, coaches) with expressions
import math
from PIL import Image, ImageDraw, ImageFilter
from functools import lru_cache
from eng import hsh, cl, lerp, W, H, OR
SS=2
CH={'M':dict(skin=(150,98,64),sh=(104,64,42),hair=(16,12,12),band=OR,kit=(22,22,30),acc=OR,iris=(70,42,24)),
    'D':dict(skin=(96,60,42),sh=(64,38,26),hair=(10,8,8),band=(245,245,245),kit=(176,20,42),acc=(245,245,245),iris=(40,24,16)),
    'C':dict(skin=(214,170,140),sh=(170,120,96),hair=(110,100,96),band=None,kit=(28,40,80),acc=(240,240,240),iris=(60,80,110)),
    'T':dict(skin=(120,80,56),sh=(88,56,38),hair=(200,200,200),band=None,kit=(40,40,46),acc=OR,iris=(50,30,20))}
EX={ # open, brow(inner y offset +down), pupil, mouth, extras
 'neutral':(1,0,1,'line',''),'wonder':(1.15,-12,1.1,'o',''),'smirk':(.85,4,1,'smirk',''),'nervous':(1.05,-14,.6,'wobble','sweat'),
 'cool':(.62,6,1,'smirk',''),'look':(.8,10,1,'line','side'),'shock':(1.25,-18,.45,'O','shade'),'sad':(.7,-20,1,'down',''),
 'focus':(.58,16,1,'flat','shadow'),'pain':(0,22,1,'grit','sweat vein'),'scream':(0,26,1,'scream','sweat vein'),'cry':(0,-16,1,'cry','tears'),
 'closed':(0,4,1,'flat',''),'stern':(.55,18,1,'down','shadow'),'stunned':(1.0,-8,.6,'line','')}
def _ell(d,c,rx,ry,**k): d.ellipse([c[0]-rx,c[1]-ry,c[0]+rx,c[1]+ry],**k)
def face(who,ex,t,talk=0.,tilt=0.,blink=True,look=0.):
    """returns RGBA 1100x1100 face bust"""
    c=CH[who]; op,brow,pup,mouth,xt=EX[ex]
    S=SS; N=1100*S; im=Image.new('RGBA',(N,N),(0,0,0,0)); d=ImageDraw.Draw(im)
    P=lambda x,y:(x*S+50*S,y*S+60*S)
    def poly(pts,**k): d.polygon([P(*p) for p in pts],**k)
    def E(cx,cy,rx,ry,**k): d.ellipse([P(cx-rx,cy-ry),P(cx+rx,cy+ry)],**k)
    def L(pts,w,**k): d.line([P(*p) for p in pts],width=int(w*S),**k)
    ol=(18,10,12)
    # shoulders + kit
    poly([(80,1040),(200,900),(380,850),(620,850),(800,900),(920,1040)],fill=c['kit'],outline=ol,width=6*S)
    if who in 'MD': poly([(380,850),(500,960),(620,850),(590,850),(500,930),(410,850)],fill=c['acc'])
    else: poly([(380,850),(500,940),(620,850)],fill=(240,240,240) if who=='C' else (60,60,66),outline=ol,width=4*S)
    # neck
    poly([(415,700),(585,700),(600,880),(500,930),(400,880)],fill=c['sh'],outline=ol,width=5*S)
    # ears
    for sx in (-1,1): E(500+sx*228,520,32,58,fill=c['skin'],outline=ol,width=5*S)
    # head outline
    top=[(500+235*math.cos(a),440-265*math.sin(a)) for a in [math.pi*i/20 for i in range(21)]]
    jaw=[(735,440),(728,540),(700,630),(645,712),(570,775),(500,795),(430,775),(355,712),(300,630),(272,540),(265,440)]
    poly(top+jaw[::-1][1:-1],fill=c['skin'],outline=ol,width=6*S)
    # cel shadow right side + under jaw
    poly([(590,300),(735,440),(728,540),(700,630),(645,712),(570,775),(540,700),(600,560),(610,420)],fill=c['sh'])
    # hair
    if who=='M':
        hl=[(262,470),(250,330),(300,210),(400,150),(520,140),(640,170),(720,250),(752,350),(740,470),(712,380),(690,330),(660,360),(630,300),(590,350),(560,300),(520,345),(480,292),(440,345),(400,300),(370,352),(330,310),(300,370),(285,420)]
        poly(hl,fill=c['hair'],outline=ol,width=6*S)
        for i in range(5): L([(330+i*80,200+hsh(i)*20),(370+i*80,260)],6,fill=(60,60,80))
    elif who=='D':
        poly([(262,450),(262,250),(300,130),(500,95),(700,130),(738,250),(738,450),(712,330),(288,330)],fill=c['hair'],outline=ol,width=6*S)
        for i in range(7): L([(300+i*65,120),(300+i*65,320)],3,fill=(40,40,48))
    elif who=='C':
        poly([(255,420),(250,300),(740,300),(745,420),(700,330),(300,330)],fill=c['hair'])
        poly([(250,330),(270,180),(400,110),(600,110),(730,180),(750,330)],fill=(26,36,72),outline=ol,width=6*S)
        poly([(240,330),(760,330),(820,380),(180,380)],fill=(20,28,58),outline=ol,width=6*S)
        E(500,215,48,48,fill=(200,40,50))
    else:
        poly([(255,380),(260,250),(360,140),(640,140),(740,250),(745,380),(700,300),(300,300)],fill=(50,50,56),outline=ol,width=6*S)
        poly([(250,300),(750,300),(800,345),(200,345)],fill=(40,40,46),outline=ol,width=6*S)
        d.text(P(500,230),'C',font=__import__('eng').F('Anton',90*S),fill=OR,anchor='mm')
    if c['band']:
        poly([(258,340),(500,318),(742,340),(745,392),(500,372),(255,392)],fill=c['band'],outline=ol,width=5*S)
        if who=='D': poly([(258,362),(742,362),(743,372),(257,372)],fill=(176,20,42))
    # beard/mustache
    if who=='C': poly([(400,670),(500,640),(600,670),(590,700),(500,680),(410,700)],fill=c['hair'],outline=ol,width=3*S)
    if who=='T': poly([(420,700),(500,690),(580,700),(560,790),(500,805),(440,790)],fill=c['hair'],outline=ol,width=3*S)
    # brows
    for sx in (-1,1):
        bx=500+sx*105; inner=(500+sx*40,445+brow); outer=(500+sx*175,430-brow*.4)
        poly([inner,outer,(outer[0]+sx*5,outer[1]-22),(inner[0],inner[1]-26)],fill=c['hair'] if who!='T' else (90,90,90),outline=ol,width=3*S)
    # eyes
    bl=blink and (t%3.7)<.12; o=0 if bl else op
    shadow='shadow' in xt or 'shade' in xt
    for sx in (-1,1):
        cx,cy=500+sx*105,530
        if o<=0.01:
            if ex in('pain','scream'): L([(cx-sx*60,cy-28),(cx+sx*15,cy),(cx-sx*60,cy+24)],11,fill=ol,joint='curve')
            elif ex=='cry': L([(cx-62,cy),(cx-30,cy+16),(cx,cy+20),(cx+30,cy+16),(cx+62,cy)],10,fill=ol,joint='curve')
            else: L([(cx-62,cy+4),(cx,cy+16),(cx+62,cy+4)],9,fill=ol,joint='curve')
            continue
        ry=40*o; E(cx,cy,64,ry,fill=(250,248,245))
        lx=look*30+(18 if 'side' in xt else 0); r=30*pup+6
        E(cx+lx,cy+4,r,min(r,ry+4),fill=c['iris']); E(cx+lx,cy+4,r*.5,min(r*.5,ry),fill=(10,6,6))
        E(cx+lx-r*.35,cy-r*.3,r*.32,r*.32,fill=(255,255,255)); E(cx+lx+r*.3,cy+r*.35,r*.14,r*.14,fill=(255,255,255))
        if ex=='wonder':
            for k in range(3): E(cx+lx+(k-1)*12,cy+12,5,5,fill=(255,255,255))
        # upper lid + lash flick, lower lid
        L([(cx-68,cy-ry*.2),(cx-30,cy-ry-4),(cx+30,cy-ry-4),(cx+68,cy-ry*.3)],12,fill=ol,joint='curve')
        poly([(cx+sx*62,cy-ry*.4),(cx+sx*86,cy-ry*.9-8),(cx+sx*70,cy-ry*.1)],fill=ol)
        L([(cx-50,cy+ry+2),(cx+50,cy+ry+2)],4,fill=ol)
        if o<.8: poly([(cx-70,cy-ry-30),(cx+70,cy-ry-30),(cx+70,cy-ry*(1.6-o)),(cx-70,cy-ry*(1.6-o))],fill=c['skin'])
    # nose
    poly([(510,560),(528,640),(498,648)],fill=c['sh']); L([(528,640),(498,648)],4,fill=ol)
    # mouth
    mx,my=500,705; tk=talk
    if mouth=='line' or (mouth=='flat'):
        if tk>.1: E(mx,my,40,10+28*tk,fill=(60,16,20),outline=ol,width=4*S)
        else: L([(mx-45,my),(mx+45,my)],7,fill=ol)
    elif mouth=='smirk':
        if tk>.1: E(mx,my,40,10+24*tk,fill=(60,16,20),outline=ol,width=4*S)
        else: L([(mx-45,my+6),(mx+20,my+2),(mx+52,my-12)],7,fill=ol,joint='curve')
    elif mouth=='o': E(mx,my,20,22+10*tk,fill=(60,16,20),outline=ol,width=4*S)
    elif mouth=='O': E(mx,my+6,38,52,fill=(50,12,16),outline=ol,width=6*S)
    elif mouth=='down': L([(mx-45,my+10),(mx,my-2),(mx+45,my+10)],7,fill=ol,joint='curve')
    elif mouth=='wobble': L([(mx-45,my),(mx-22,my-8),(mx,my+2),(mx+22,my-8),(mx+45,my)],6,fill=ol,joint='curve')
    elif mouth=='grit':
        poly([(mx-80,my-24),(mx+80,my-24),(mx+70,my+30),(mx-70,my+30)],fill=(250,248,240),outline=ol,width=6*S)
        L([(mx-75,my+3),(mx+75,my+3)],4,fill=ol)
        for k in range(-3,4): L([(mx+k*20,my-24),(mx+k*20,my+30)],3,fill=ol)
    elif mouth=='scream':
        j=20*math.sin(t*40)
        poly([(mx-95,my-40),(mx+95,my-40),(mx+70,my+90+j),(mx-70,my+90+j)],fill=(70,10,16),outline=ol,width=7*S)
        poly([(mx-90,my-40),(mx+90,my-40),(mx+84,my-18),(mx-84,my-18)],fill=(250,248,240))
        poly([(mx-70,my+70+j),(mx+70,my+70+j),(mx+66,my+90+j),(mx-66,my+90+j)],fill=(250,248,240))
        E(mx,my+60+j,45,18,fill=(190,60,70))
    elif mouth=='cry':
        q=6*math.sin(t*9)
        poly([(mx-70,my-10),(mx-30,my-20+q),(mx+30,my-20-q),(mx+70,my-10),(mx+40,my+40),(mx-40,my+40)],fill=(80,20,26),outline=ol,width=6*S)
        poly([(mx-62,my-12),(mx+62,my-12),(mx+52,my+2),(mx-52,my+2)],fill=(250,248,240))
    # extras
    if 'shade' in xt or 'shadow' in xt:
        sh=Image.new('RGBA',(N,N),(0,0,0,0)); sd=ImageDraw.Draw(sh)
        if 'shade' in xt:
            for k in range(9): sd.line([P(330+k*42,300),P(330+k*42,420)],fill=(20,20,60,160),width=5*S)
        else: sd.polygon([P(250,360),P(750,360),P(750,500),P(250,500)],fill=(0,0,0,70))
        im.alpha_composite(sh)
    if 'sweat' in xt:
        for k,(sx,sy) in enumerate([(730,380),(280,430),(700,600)]):
            yy=sy+((t*60+k*40)%120)
            poly([(sx,yy-34),(sx+16,yy),(sx,yy+16),(sx-16,yy)],fill=(150,210,255),outline=ol,width=3*S); E(sx-4,yy-2,4,6,fill=(255,255,255))
    if 'vein' in xt:
        vx,vy=650,270
        for a in range(4):
            r=math.pi/2*a+math.pi/4; L([(vx+math.cos(r)*12,vy+math.sin(r)*12),(vx+math.cos(r)*42,vy+math.sin(r)*42)],9,fill=(210,30,40))
    if 'tears' in xt:
        tl=Image.new('RGBA',(N,N),(0,0,0,0)); td=ImageDraw.Draw(tl)
        for sx in (-1,1):
            cx=500+sx*105
            for k in range(3):
                x=cx+sx*(30+k*14); td.line([P(x,560),P(x+sx*8,700),P(x+sx*4,820)],fill=(170,220,255,150),width=(14-k*3)*S)
            for k in range(4):
                ph=(t*1.3+k*.25+(.5 if sx>0 else 0))%1; yy=560+ph*420
                td.polygon([P(cx+sx*40,yy-22),P(cx+sx*40+11,yy),P(cx+sx*40,yy+12),P(cx+sx*40-11,yy)],fill=(190,235,255,230))
        im.alpha_composite(tl)
    if ex in('pain','scream','focus'):
        for k in range(5): L([(275+k*8,640+k*22),(300+k*8,630+k*22)],4,fill=(c['sh']))
    out=im.resize((1100,1100),Image.LANCZOS)
    if tilt: out=out.rotate(tilt,Image.BICUBIC)
    return out
