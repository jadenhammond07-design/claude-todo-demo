exec(open('/tmp/claude-0/hx2/thumbbase.py').read())
def ethan(im,cx,cy,R,look=(0,0),sh=True,hood=(47,111,214)):
    d=ImageDraw.Draw(im); o=int(R*0.075); K=(12,12,16)
    def body(d,col=None):
        d.polygon([(cx-R*1.05,cy+R*0.75),(cx+R*1.05,cy+R*0.75),(cx+R*1.5,cy+R*3.2),(cx-R*1.5,cy+R*3.2)],fill=col or hood,outline=K,width=o)
        d.ellipse([cx-R*1.15,cy+R*0.45,cx+R*1.15,cy+R*1.25],fill=col or tuple(int(v*0.8) for v in hood),outline=K,width=o)
    body(d)
    for sx in (-0.2,0.2): d.line([(cx+R*sx,cy+R*1.05),(cx+R*sx,cy+R*1.75)],fill=(240,240,240),width=int(R*0.08))
    for sgn in (-1,1):
        s_=(cx+sgn*R*1.05,cy+R*1.0); el=(cx+sgn*R*1.75,cy+R*0.9); hd=(cx+sgn*R*1.08,cy+R*0.25)
        d.line([s_,el,hd],fill=K,width=int(R*0.36),joint='curve'); d.line([s_,el,hd],fill=hood,width=int(R*0.26),joint='curve')
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(248,246,240),outline=K,width=o)
    # messy brown hair
    HC=(92,58,36); pts=[]
    for i in range(13):
        a=math.pi+i*math.pi/12; r=R*(1.12 if i%2 else 0.98); pts.append((cx+r*math.cos(a),cy-R*0.05+r*math.sin(a)*1.02))
    pts+= [(cx+R*1.0,cy-R*0.2),(cx+R*0.5,cy-R*0.45),(cx+R*0.1,cy-R*0.28),(cx-R*0.35,cy-R*0.5),(cx-R*1.0,cy-R*0.2)]
    d.polygon(pts,fill=HC,outline=K); d.line(pts+[pts[0]],fill=K,width=o,joint='curve')
    # brows raised in fear
    for ex,sg in ((-0.36,1),(0.34,-1)):
        x=cx+R*ex; d.line([(x-R*0.2,cy-R*0.18+sg*R*0.04),(x+R*0.2,cy-R*0.18-sg*R*0.04)],fill=K,width=int(o*1.1))
    for ex in (-0.36,0.34):
        x=cx+R*ex; y=cy+R*0.12; rw,rh=R*0.26,R*0.31
        d.ellipse([x-rw,y-rh,x+rw,y+rh],fill='white',outline=K,width=int(o*0.8))
        px=x+look[0]*rw*0.45; py=y+look[1]*rh*0.4; pr=R*0.06
        d.ellipse([px-pr,py-pr,px+pr,py+pr],fill=K)
    d.ellipse([cx-R*0.16,cy+R*0.45,cx+R*0.16,cy+R*0.95],fill=(110,15,25),outline=K,width=o)
    for sgn in (-1,1):
        hx,hy=cx+sgn*R*1.0,cy+R*0.3; hr=R*0.2; d.ellipse([hx-hr,hy-hr,hx+hr,hy+hr],fill='white',outline=K,width=o)
    sx,sy=cx-R*0.72,cy+R*0.05; d.polygon([(sx,sy-R*0.22),(sx-R*0.1,sy),(sx+R*0.1,sy)],fill=(90,190,255)); d.ellipse([sx-R*0.1,sy-R*0.08,sx+R*0.1,sy+R*0.12],fill=(90,190,255))
def ecut(im,*a,glow=(255,255,255),ow=9,**k):
    import numpy as np
    t=Image.new('RGB',(W,H),(255,0,255)); ethan(t,*a,**k); A=np.array(t)
    m=Image.fromarray((~((A[:,:,0]==255)&(A[:,:,1]==0)&(A[:,:,2]==255))).astype('uint8')*255)
    big=m.filter(ImageFilter.GaussianBlur(ow*S)).point(lambda v:255 if v>8 else 0)
    gl=big.filter(ImageFilter.GaussianBlur(30*S)); im.paste(glow,(0,0),gl.point(lambda v:v*170//255))
    im.paste(glow,(0,0),big.filter(ImageFilter.GaussianBlur(1.5*S))); im.paste(t,(0,0),m)
def finger_monster(im,fx,fy,h):
    monster(im,fx,fy,h)
    d=ImageDraw.Draw(im); K=(5,5,8); w=h*0.02
    sx,sy=fx+h*0.07,fy-h*0.83; el=(fx+h*0.2,fy-h*1.0); wr=(fx+h*0.16,fy-h*1.2); tip=(fx+h*0.17,fy-h*1.38)
    d.line([(sx,sy),el,wr],fill=K,width=int(w),joint='curve'); d.line([wr,tip],fill=K,width=int(w*0.6))
    d.ellipse([wr[0]-w*0.9,wr[1]-w*0.9,wr[0]+w*0.9,wr[1]+w*0.9],fill=K)
def clock(im,x,y,s='11:59'):
    d=ImageDraw.Draw(im); d.rounded_rectangle(P(x,y,x+250,y+100),14*S,fill=(10,8,10),outline=(40,40,40),width=4*S)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).text(P(x+125,y+52),s,font=fnt(76),fill=(255,40,40,255),anchor='mm')
    g=l.filter(ImageFilter.GaussianBlur(10*S)); im.paste(g,(0,0),g); im.paste(l,(0,0),l)
def badge3(im): badge(im,'EP 3',(229,35,58),'white')
OUT='/home/user/claude-todo-demo/loop-ep3-thumb-'
def sv(im,n): im.resize((1280,720),Image.LANCZOS).save(OUT+n+'.png',optimize=True)
# A safe: big scared face, red glow, "ONE TRY LEFT"
im=radial((60,10,20),(4,4,10),0.33,0.5,0.75)
ecut(im,400*S,330*S,200*S,look=(0.6,-0.3),glow=(255,60,60))
text(im,'ONE TRY',960,250,150,(255,255,255),-3); text(im,'LEFT',960,410,170,(255,40,40),-3)
badge3(im); sv(im,'A')
# B creepy detail: monster behind him in the dark holding up ONE finger, 11:59 clock
im=radial((18,30,70),(2,3,10),0.7,0.45,0.8)
finger_monster(im,960*S,700*S,470*S)
ring(im,1040,95,48,48,(255,40,40),9)
clock(im,780,440)
ecut(im,370*S,340*S,195*S,look=(-0.2,-0.4),glow=(255,255,255))
text(im,"IT'S",700,120,110,(255,255,255),-3); text(im,'COUNTING',700,240,110,(255,214,58),-3)
badge3(im); sv(im,'B')
# C experimental: warm doorway, the other Ethan far away at the table in shadow
im=radial((60,40,20),(6,4,2),0.7,0.45,0.7); d=ImageDraw.Draw(im)
g=radial((255,214,140),(200,120,40),0.5,0.5,0.4).crop((0,0,int(340*S),int(500*S))); im.paste(g,(int(720*S),int(100*S)))
d.rectangle(P(712,92,1068,608),outline=(40,24,10),width=16*S)
DK=(14,18,34)
d.polygon(P(855,480,955,480,975,560,835,560),fill=DK)          # body, seated
d.ellipse(P(870,395,940,465),fill=DK)                           # head
for i,hh in enumerate((8,18,6,14,4,12)): x=868+i*12; d.polygon(P(x,414,x+6+hh*0.3,400-hh,x+16,414),fill=DK)  # messy hair
for ex in (893,917): d.ellipse(P(ex-4,426,ex+4,434),fill='white')
d.rectangle(P(760,540,1030,575),fill=(70,40,20)); d.rectangle(P(780,575,795,608),fill=(50,28,14)); d.rectangle(P(995,575,1010,608),fill=(50,28,14))
ecut(im,350*S,340*S,200*S,look=(1,-0.1),glow=(255,214,58))
text(im,'NOT ME?',560,120,130,(255,214,58),-3)
badge3(im); sv(im,'C')
