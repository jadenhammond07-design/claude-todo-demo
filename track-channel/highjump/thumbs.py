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


im=base(631,(60,0,1660,900)); shade(im,'L',700,225); d=ImageDraw.Draw(im)
T(d,(30,150),'HOW TO JUMP',AN(110)); T(d,(30,330),'6 FEET',AN(230),fill=OR)
badge(d,30,500,'STEP BY STEP',RED,BI(46)); badge(d,30,600,'SLIDER ACADEMY',(20,20,24),BI(34)); im.convert('RGB').save('../../highjump-thumb-A.jpg',quality=92)
im=base(3036,(160,0,1760,900)); shade(im,'R',700,225); d=ImageDraw.Draw(im)
T(d,(1250,170),'+6 INCHES',AN(150),fill=GRN,anchor='rm'); T(d,(1250,340),'1 TRICK',AN(150),anchor='rm')
badge(d,850,470,"(NOT YOUR LEGS)",OR,BI(40)); im.convert('RGB').save('../../highjump-thumb-B.jpg',quality=92)
im=base(176,(200,0,1800,900)); shade(im,'R',720,225); d=ImageDraw.Draw(im)
T(d,(1250,170),'STUCK AT',AN(130),anchor='rm'); T(d,(1250,330),'5 FEET?',AN(170),fill=RED,anchor='rm')
badge(d,880,480,'DO THIS',GRN,BI(52)); im.convert('RGB').save('../../highjump-thumb-C.jpg',quality=92)
