from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
T='/tmp/claude-0/hx2/th/'; F='/home/user/claude-todo-demo/.claude/skills/midnight-static-video/reference/fonts/anton-latin-400-normal.woff'
W,H=1280,720
def font(s): return ImageFont.truetype(F,s)
def bg(top=(14,18,48),bot=(4,5,16)):
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=tuple(int(top[i]*(1-k)+bot[i]*k) for i in range(3)))
    r=random.Random(3)
    for _ in range(90): x,y=r.randrange(W),r.randrange(H); d.point((x,y),fill=(200,210,255))
    return im
def feather(img,r=60):
    m=Image.new('L',img.size,0); ImageDraw.Draw(m).ellipse([r,r,img.size[0]-r,img.size[1]-r],fill=255)
    return m.filter(ImageFilter.GaussianBlur(r*0.7))
def face(src,box,size):
    c=Image.open(T+src).convert('RGB').crop(box).resize((size,size),Image.LANCZOS); return c
def text(im,s,xy,size,fill,anchor='la',rot=0,stroke=None):
    f=font(size); sw=stroke or max(6,size//11)
    l=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); d=ImageDraw.Draw(l)
    d.text((W,H),s,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=(0,0,0))
    l=l.rotate(rot,resample=Image.BICUBIC); bb=l.getbbox(); l=l.crop(bb)
    x,y=xy
    if anchor=='mm': x-=l.size[0]//2; y-=l.size[1]//2
    im.paste(l,(x,y),l); return l.size
def badge(im,s,col=(229,35,58)):
    d=ImageDraw.Draw(im); f=font(40); w=d.textlength(s,font=f)
    d.rounded_rectangle([24,22,24+w+40,22+64],14,fill=col); d.text((44,28),s,font=f,fill='white')
def glow(im,xy,r,col):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).ellipse([xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r],fill=col+(150,))
    im.paste(l.filter(ImageFilter.GaussianBlur(r/2)),(0,0),l.filter(ImageFilter.GaussianBlur(r/2)))
def growth(im,x0,y0,w,h,col=(47,191,106)):
    d=ImageDraw.Draw(im); pts=[]
    for i in range(41):
        k=i/40; pts.append((x0+k*w, y0+h-h*(k**3.2)))
    d.line(pts,fill=col,width=14,joint='curve'); ex,ey=pts[-1]
    d.polygon([(ex+6,ey-30),(ex-34,ey+10),(ex+20,ey+28)],fill=col)
# shocked host face, open mouth, eyes wide (f3624)
FA=(2330,40,3530,1240)
# A safe: face + 20 -> 1M? + growth line
im=bg(); glow(im,(360,380),300,(255,210,58)); f=face('f3624.png',FA,640); im.paste(f,(40,60),feather(f))
growth(im,690,330,420,250)
text(im,'20',(700,560),110,(200,205,225),'la',0)
text(im,'1M?',(1050,190),200,(255,224,102),'mm',-4)
badge(im,'FREE PROMPT'); im.save('/home/user/claude-todo-demo/howto-thumb-A.png',optimize=True)
# B creepy: same face, the monster standing behind him in the dark
im=bg((10,12,34),(2,2,8))
m=Image.open(T+'f7586.png').convert('RGB').crop((1350,300,2550,2000)).resize((470,666),Image.LANCZOS)
im.paste(m,(560,40),feather(m,70))
f=face('f9244.png',(2480,150,3780,1450),640); im.paste(f,(10,80),feather(f))
text(im,'IT MADE',(1060,170),130,(255,255,255),'mm',-3); text(im,'THIS',(1080,320),160,(229,35,58),'mm',-3)
badge(im,'FREE PROMPT'); im.save('/home/user/claude-todo-demo/howto-thumb-B.png',optimize=True)
# C experimental: split before/after, face in the middle
im=bg(); d=ImageDraw.Draw(im); d.rectangle([0,0,W//2,H],fill=(28,28,34)); d.polygon([(W//2-40,0),(W//2+40,0),(W//2+20,90),(W//2-60,90)],fill=(255,210,58)); d.polygon([(W//2-60,H-60),(W//2+20,H-60),(W//2-10,H),(W//2-90,H)],fill=(255,210,58))
text(im,'0',(250,260),260,(120,120,130),'mm'); text(im,'1M',(1050,230),240,(255,224,102),'mm',-4)
f=face('f3624.png',FA,600); im.paste(f,(W//2-310,90),feather(f,30))
text(im,'STEAL THIS',(1010,450),92,(255,255,255),'mm',-4)
badge(im,'FREE PROMPT'); im.save('/home/user/claude-todo-demo/howto-thumb-C.png',optimize=True)
