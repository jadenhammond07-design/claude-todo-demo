from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
S=2; W,H=1280*S,720*S
F='/home/user/claude-todo-demo/.claude/skills/midnight-static-video/reference/fonts/anton-latin-400-normal.woff'
def fnt(s): return ImageFont.truetype(F,int(s*S))
def P(*a): return [v*S for v in a]
def radial(c_in,c_out,cx=0.5,cy=0.5,r=0.8):
    im=Image.new('RGB',(W,H),c_out); m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
    R=int(r*W)
    for i in range(60,0,-1):
        k=i/60; d.ellipse([cx*W-R*k,cy*H-R*k,cx*W+R*k,cy*H+R*k],fill=int(255*(1-k)**0.7))
    im.paste(Image.new('RGB',(W,H),c_in),(0,0),m.filter(ImageFilter.GaussianBlur(40))); return im
def rays(im,cx,cy,col,n=18,alpha=60):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l)
    for i in range(n):
        a=i*2*math.pi/n; b=a+math.pi/n*0.55
        d.polygon([(cx*S,cy*S),(cx*S+3000*math.cos(a),cy*S+3000*math.sin(a)),(cx*S+3000*math.cos(b),cy*S+3000*math.sin(b))],fill=col+(alpha,))
    im.paste(l,(0,0),l)
def shadow(im,draw_fn,off=(10,14),blur=18,a=140):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(l),(0,0,0,255))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste(l,(off[0]*S,off[1]*S),l)
    a_=sh.split()[3].filter(ImageFilter.GaussianBlur(blur*S)).point(lambda v:v*a//255); im.paste((0,0,0),(0,0),a_)
def host(im,cx,cy,R,look=(0,0),mood='shock',sh=True):
    """cartoon host: white round head, red cap, black hoodie, hands on cheeks, big eyes with whites"""
    d=ImageDraw.Draw(im); o=int(R*0.075); K=(12,12,16)
    def body(d,col=None):
        d.polygon([(cx-R*1.05,cy+R*0.75),(cx+R*1.05,cy+R*0.75),(cx+R*1.5,cy+R*3.2),(cx-R*1.5,cy+R*3.2)],fill=col or (38,38,48),outline=K,width=o)
        d.ellipse([cx-R*1.15,cy+R*0.45,cx+R*1.15,cy+R*1.25],fill=col or (30,30,40),outline=K,width=o)
    if sh: shadow(im,lambda dd,c:(dd.ellipse([cx-R*1.1,cy-R*1.25,cx+R*1.25,cy+R*1.05],fill=c),body(dd,c)))
    body(d)
    for sx in (-0.2,0.2): d.line([(cx+R*sx,cy+R*1.05),(cx+R*sx,cy+R*1.75)],fill=(240,240,240),width=int(R*0.08))
    # arms up to cheeks
    for sgn in (-1,1):
        sh=(cx+sgn*R*1.05,cy+R*1.0); el=(cx+sgn*R*1.75,cy+R*0.9); hd=(cx+sgn*R*1.08,cy+R*0.25)
        d.line([sh,el,hd],fill=K,width=int(R*0.36),joint='curve'); d.line([sh,el,hd],fill=(38,38,48),width=int(R*0.26),joint='curve')
    # head
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(248,246,240),outline=K,width=o)
    # cap
    d.chord([cx-R*1.02,cy-R*1.08,cx+R*1.02,cy+R*0.62],180,360,fill=(229,35,58),outline=K,width=o)
    d.rectangle([cx-R*0.98,cy-R*0.25,cx+R*0.98,cy-R*0.2],fill=(229,35,58))
    d.line([(cx-R*0.98,cy-R*0.22),(cx+R*0.98,cy-R*0.22)],fill=K,width=o)
    d.polygon([(cx+R*0.3,cy-R*0.32),(cx+R*1.55,cy-R*0.2),(cx+R*1.5,cy-R*0.06),(cx+R*0.3,cy-R*0.1)],fill=(190,20,40),outline=K)
    d.line([(cx+R*0.3,cy-R*0.32),(cx+R*1.55,cy-R*0.2),(cx+R*1.5,cy-R*0.06),(cx+R*0.3,cy-R*0.1)],fill=K,width=o,joint='curve')
    # eyes with whites, tiny pupils (shock)
    for ex in (-0.36,0.34):
        x=cx+R*ex; y=cy+R*0.12; rw,rh=R*0.25,R*0.3
        d.ellipse([x-rw,y-rh,x+rw,y+rh],fill='white',outline=K,width=int(o*0.8))
        px=x+look[0]*rw*0.45; py=y+look[1]*rh*0.4; pr=R*0.075
        d.ellipse([px-pr,py-pr,px+pr,py+pr],fill=K)
        d.ellipse([px-pr*0.35+pr*0.3,py-pr*0.35-pr*0.3,px+pr*0.35+pr*0.3,py+pr*0.35-pr*0.3],fill='white')
    # mouth: big open O
    d.ellipse([cx-R*0.2,cy+R*0.47,cx+R*0.2,cy+R*0.9],fill=(110,15,25),outline=K,width=o)
    d.chord([cx-R*0.14,cy+R*0.66,cx+R*0.14,cy+R*0.9],0,180,fill=(230,80,90))
    # hands on cheeks
    for sgn in (-1,1):
        hx,hy=cx+sgn*R*1.0,cy+R*0.3; hr=R*0.2; d.ellipse([hx-hr,hy-hr,hx+hr,hy+hr],fill='white',outline=K,width=o)
    # shock lines
    for a in (-2.4,-2.0,-1.1,-0.7):
        r1,r2=R*1.35,R*1.7; d.line([(cx+r1*math.cos(a),cy-R*0.1+r1*math.sin(a)),(cx+r2*math.cos(a),cy-R*0.1+r2*math.sin(a))],fill=K,width=int(o*1.3))
    # sweat drop
    sx,sy=cx-R*0.72,cy+R*0.05; d.polygon([(sx,sy-R*0.22),(sx-R*0.1,sy),(sx+R*0.1,sy)],fill=(90,190,255)); d.ellipse([sx-R*0.1,sy-R*0.08,sx+R*0.1,sy+R*0.12],fill=(90,190,255))
def monster(im,fx,fy,h,glow=None,eyes=(255,255,255)):
    """feet baseline (fx,fy), height h: all black, small lumpy head, tiny white eyes, very long legs, wrong-way knees, uneven shoulders"""
    d=ImageDraw.Draw(im); K=(5,5,8); w=h*0.026
    if glow:
        l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).ellipse([fx-h*0.35,fy-h*1.05,fx+h*0.35,fy+h*0.05],fill=glow+(150,))
        im.paste(l.filter(ImageFilter.GaussianBlur(h*0.12)),(0,0),l.filter(ImageFilter.GaussianBlur(h*0.12)))
    hip=(fx,fy-h*0.55)
    for s in (-1,1):  # knees bend backward (point back = to the right when facing left)
        foot=(fx+s*h*0.08,fy); knee=(fx+s*h*0.05+h*0.11,fy-h*0.3)
        d.line([ (hip[0]+s*h*0.03,hip[1]),knee,foot],fill=K,width=int(w),joint='curve')
        d.line([foot,(foot[0]-h*0.05,fy)],fill=K,width=int(w*0.8))
    sl=(fx-h*0.075,fy-h*0.865); sr=(fx+h*0.07,fy-h*0.83)  # uneven shoulders
    d.polygon([sl,sr,(fx+h*0.035,fy-h*0.7),(fx+h*0.022,hip[1]),(fx-h*0.022,hip[1]),(fx-h*0.04,fy-h*0.7)],fill=K)
    d.line([sl,sr],fill=K,width=int(w*1.2))
    d.line([sl,(fx-h*0.2,fy-h*0.55),(fx-h*0.16,fy-h*0.3)],fill=K,width=int(w*0.7),joint='curve')
    d.line([sr,(fx+h*0.2,fy-h*0.6),(fx+h*0.24,fy-h*0.35)],fill=K,width=int(w*0.7),joint='curve')
    hx,hy=fx-h*0.01,fy-h*0.93; r=h*0.05
    for (ox,oy,rr) in ((0,0,1),(-0.6,-0.5,0.6),(0.55,-0.4,0.7),(0.2,0.5,0.6)): d.ellipse([hx+ox*r-rr*r,hy+oy*r-rr*r,hx+ox*r+rr*r,hy+oy*r+rr*r],fill=K)
    for ex in (-0.35,0.3): d.ellipse([hx+ex*r-r*0.13,hy-r*0.13,hx+ex*r+r*0.13,hy+r*0.13],fill=eyes)
def cutout(im,*a,ow=10,**k):
    t=Image.new('RGB',(W,H),(255,0,255)); host(t,*a,sh=False,**k)
    m=Image.eval(t.convert('RGB').split()[1],lambda v:255 if v>0 else 0)
    r,g,b=t.split(); key=Image.eval(Image.merge('RGB',(r,g,b)).convert('L'),lambda v:0)
    import numpy as np
    A=np.array(t); m=Image.fromarray((~((A[:,:,0]==255)&(A[:,:,1]==0)&(A[:,:,2]==255))).astype('uint8')*255)
    big=m.filter(ImageFilter.GaussianBlur(ow*S)).point(lambda v:255 if v>8 else 0)
    shd=big.filter(ImageFilter.GaussianBlur(22*S)).point(lambda v:v*150//255)
    im.paste((0,0,0),(14*S,18*S),shd); im.paste((255,255,255),(0,0),big.filter(ImageFilter.GaussianBlur(1.5*S))); im.paste(t,(0,0),m)
def claw(im,pts,w=16,fingers=True):
    d=ImageDraw.Draw(im); K=(5,5,8); p=[(x*S,y*S) for x,y in pts]
    d.line(p,fill=K,width=w*S,joint='curve')
    if fingers:
        (x1,y1),(x2,y2)=p[-2],p[-1]; a=math.atan2(y2-y1,x2-x1)
        for da in (-0.6,-0.15,0.35,0.8):
            L=95*S; mx,my=x2+math.cos(a+da*0.8)*L*0.6,y2+math.sin(a+da*0.8)*L*0.6; ex,ey=mx+math.cos(a+da*0.8+1.1)*L*0.6,my+math.sin(a+da*0.8+1.1)*L*0.6
            d.line([(x2,y2),(mx,my),(ex,ey)],fill=K,width=int(w*0.42*S),joint='curve'); d.ellipse([ex-w*0.3*S,ey-w*0.3*S,ex+w*0.3*S,ey+w*0.3*S],fill=K)
        d.ellipse([x2-w*0.9*S,y2-w*0.9*S,x2+w*0.9*S,y2+w*0.9*S],fill=K)
def text(im,s,cx,cy,size,fill,rot=0,stroke=None,sc=(0,0,0)):
    f=fnt(size); sw=int((stroke or size*0.09)*S)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(l)
    dd.text((W//2,H//2),s,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=sc)
    l=l.rotate(rot,resample=Image.BICUBIC,center=(W//2,H//2)); bb=l.getbbox(); l=l.crop(bb)
    sh=Image.new('RGBA',l.size,(0,0,0,0)); sh.paste((0,0,0,200),(0,0),l); sh=sh.filter(ImageFilter.GaussianBlur(6*S))
    x,y=int(cx*S-l.size[0]/2),int(cy*S-l.size[1]/2); im.paste(sh,(x+8*S,y+10*S),sh); im.paste(l,(x,y),l)
def badge(im,s,bg,fg):
    d=ImageDraw.Draw(im); f=fnt(40); w=d.textlength(s,font=f)
    d.rounded_rectangle(P(22,20)+[22*S+w+40*S,20*S+66*S],14*S,fill=bg,outline=(0,0,0),width=4*S); d.text(P(42,25),s,font=f,fill=fg)
def arrow(im,pts,col,w=22):
    d=ImageDraw.Draw(im); p=[(x*S,y*S) for x,y in pts]
    d.line(p,fill=(0,0,0),width=(w+12)*S,joint='curve'); d.line(p,fill=col,width=w*S,joint='curve')
    (x1,y1),(x2,y2)=p[-2],p[-1]; a=math.atan2(y2-y1,x2-x1); L=60*S
    tri=[(x2+math.cos(a)*L*0.5,y2+math.sin(a)*L*0.5),(x2+math.cos(a+2.4)*L,y2+math.sin(a+2.4)*L),(x2+math.cos(a-2.4)*L,y2+math.sin(a-2.4)*L)]
    d.polygon(tri,fill=col,outline=(0,0,0),width=6*S)
def ring(im,cx,cy,rx,ry,col,w=12):
    d=ImageDraw.Draw(im); d.ellipse(P(cx-rx,cy-ry,cx+rx,cy+ry),outline=(0,0,0),width=(w+8)*S); d.ellipse(P(cx-rx,cy-ry,cx+rx,cy+ry),outline=col,width=w*S)
def save(im,n):
    im=im.resize((1280,720),Image.LANCZOS); im.save(f'/home/user/claude-todo-demo/howto-thumb-{n}.png',optimize=True)

# ---------- A: YELLOW + ELECTRIC BLUE  ("20" -> "20M?")  monster peeking behind ----------
im=radial((255,226,60),(255,170,0),0.32,0.5,0.9); rays(im,380,380,(255,255,255),20,55)
d=ImageDraw.Draw(im)
dd=ImageDraw.Draw(im); dd.rectangle(P(520,60,720,720),fill=(25,20,30)); dd.rectangle(P(505,45,735,720),outline=(120,70,0),width=14*S)
monster(im,615*S,720*S,560*S,eyes=(255,255,255))
cutout(im,370*S,330*S,175*S,look=(0.9,-0.1))
claw(im,[(655,290),(640,400),(570,470)],22)
# view counter card
d.rounded_rectangle(P(780,90,1240,230),24*S,fill='white',outline=(0,0,0),width=6*S)
d.rounded_rectangle(P(812,125,882,195),14*S,fill=(229,35,58)); d.polygon(P(836,140,836,180,868,160),fill='white'); d.text(P(905,105),'20 views',font=fnt(80),fill=(90,90,100))
d.line(P(895,165,1215,165),fill=(229,35,58),width=12*S)
arrow(im,[(1000,250),(1040,330),(1010,400)],(229,35,58),24)
text(im,'20M?',1010,500,190,(20,60,255),-5,stroke=16,sc=(255,255,255))
badge(im,'FREE PROMPT',(20,60,255),'white'); save(im,'A')

# ---------- B: TEAL NIGHT + ORANGE GLOW  monster circled behind him ----------
im=radial((10,70,85),(2,10,16),0.7,0.45,0.8)
monster(im,930*S,690*S,620*S,glow=(255,120,30))
ring(im,925,113,80,80,(255,140,0),12)
arrow(im,[(760,140),(800,130),(830,124)],(255,140,0),20)
cutout(im,360*S,350*S,185*S,look=(1,-0.2))
text(im,'IT MADE',780,330,110,(255,255,255),-4)
text(im,'THIS',800,450,140,(255,140,0),-4)
badge(im,'FREE PROMPT',(255,140,0),(0,0,0)); save(im,'B')

# ---------- C: HOT PINK + LIME  giant phone with 20M views, monster on screen ----------
im=radial((255,70,160),(170,0,90),0.35,0.45,0.9); rays(im,300,360,(255,255,255),16,40)
d=ImageDraw.Draw(im)
px0,py0,px1,py1=P(720,60,1060,690)
shadow(im,lambda dd,c:dd.rounded_rectangle([px0,py0,px1,py1],40*S,fill=c))
d.rounded_rectangle([px0,py0,px1,py1],40*S,fill=(10,10,14),outline=(0,0,0),width=6*S)
sc=radial((40,60,120),(5,8,20),0.5,0.4,0.6).crop((0,0,int(px1-px0-40*S),int(py1-py0-170*S)))
im.paste(sc,(int(px0+20*S),int(py0+60*S)))
monster(im,890*S,560*S,420*S)
d.rounded_rectangle(P(745,565,1035,670),18*S,fill=(198,255,0),outline=(0,0,0),width=5*S)
d.text(P(890,617),'20,000,000 views',font=fnt(40),fill=(0,0,0),anchor='mm')
gl=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(gl).ellipse(P(520,150,900,650),fill=(198,255,0,120)); gl=gl.filter(ImageFilter.GaussianBlur(70*S)); im.paste(gl,(0,0),gl)
cutout(im,330*S,350*S,180*S,look=(1,0))
claw(im,[(800,360),(700,430),(600,500),(545,510)],24)
text(im,'ONE',590,110,110,(198,255,0),-6); text(im,'PROMPT?',590,215,100,(198,255,0),-6)
badge(im,'FREE PROMPT',(198,255,0),(0,0,0)); save(im,'C')
