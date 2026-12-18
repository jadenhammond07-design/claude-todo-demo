from PIL import Image, ImageDraw, ImageFont, ImageEnhance
AN=lambda s: ImageFont.truetype('/root/.fonts/Anton.ttf',s); BI=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',s)
OR=(255,106,0); RED=(255,50,40); GRN=(70,230,110); WH=(255,255,255)
def base(i,crop=None,rot=0):
    im=Image.open(f'fr/{i:04d}.jpg').convert('RGB')
    if rot: im=im.rotate(rot,Image.BICUBIC,center=(960,810)).resize((2304,1296)).crop((192,108,2112,1188))
    if crop: im=im.crop(crop)
    im=im.resize((1280,720),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.15); return im.convert('RGBA')
def T(d,xy,s,f,fill=WH,sw=10,anchor='lm'): d.text(xy,s,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
def badge(d,x,y,s,col=OR,f=None):
    f=f or BI(40); w=f.getlength(s); d.rounded_rectangle([x,y,x+w+40,y+64],12,fill=col); d.text((x+20,y+32),s,font=f,fill=WH,anchor='lm')
def shade(im,side='L',n=700,a=170):
    g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
    for x in range(n):
        xx=x if side=='L' else 1279-x; gd.line([(xx,0),(xx,720)],fill=(0,0,0,int(a*(1-x/n))))
    im.alpha_composite(g)
import sys
A,B,C,RA,RB=[int(x) for x in sys.argv[1:6]]
im=base(A,(0,40,1600,940),RA); shade(im,'R'); d=ImageDraw.Draw(im)
T(d,(1230,230),'SUB 22',AN(230),anchor='rm'); d.rounded_rectangle([810,380,1224,520],18,fill=OR,outline=WH,width=5); T(d,(1017,452),'21.99',AN(120),anchor='mm',sw=6)
badge(d,1000,560,'DO THIS',RED,BI(48)); im.convert('RGB').save('thumb-A.jpg',quality=92)
im=base(B,(200,60,1720,915),RB); d=ImageDraw.Draw(im)
T(d,(40,140),'22.5',AN(170),fill=(230,230,235)); d.line([(36,150),(330,140)],fill=RED,width=16)
T(d,(905,140),'21.9',AN(190),fill=GRN); T(d,(420,140),'→',BI(120),anchor='mm',sw=8)
badge(d,40,600,'THE CURVE',OR,BI(52)); im.convert('RGB').save('thumb-B.jpg',quality=92)
im=base(C,(0,0,1620,911)); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
for y in range(300): gd.line([(0,y),(1280,y)],fill=(0,0,0,int(150*(1-y/300))))
im.alpha_composite(g); d=ImageDraw.Draw(im)
T(d,(40,100),"WHY YOU'RE",BI(64)); T(d,(40,190),'NOT SUB 22',AN(124),fill=OR)
badge(d,880,610,'SLIDER ACADEMY',(20,20,24),BI(36)); im.convert('RGB').save('thumb-C.jpg',quality=92)
