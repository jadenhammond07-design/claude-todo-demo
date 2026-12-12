from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
AN=lambda s: ImageFont.truetype('/root/.fonts/Anton.ttf',s); BI=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',s)
OR=(255,106,0); RED=(255,50,40); GRN=(70,230,110); WH=(255,255,255)
def base(i,crop=None):
    im=Image.open(f'th/{i:04d}.jpg').convert('RGB')
    if crop: im=im.crop(crop)
    im=im.resize((1280,720),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.15); return im.convert('RGBA')
def T(d,xy,s,f,fill=WH,sw=10,anchor='lm'): d.text(xy,s,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
def badge(d,x,y,s,col=OR,f=None):
    f=f or BI(40); w=f.getlength(s); d.rounded_rectangle([x,y,x+w+40,y+64],12,fill=col); d.text((x+20,y+32),s,font=f,fill=WH,anchor='lm')
# A: side runner right, text left
im=base(3,(240,0,1920,945)); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
for x in range(700): gd.line([(x,0),(x,720)],fill=(0,0,0,int(170*(1-x/700))))
im.alpha_composite(g); d=ImageDraw.Draw(im)
T(d,(50,230),'SUB 11',AN(230)); d.rounded_rectangle([56,380,470,520],18,fill=OR,outline=WH,width=5); T(d,(263,452),'10.99',AN(120),anchor='mm',sw=6)
badge(d,56,560,'DO THIS',RED,BI(48))
im.convert('RGB').save('thumb-A.jpg',quality=92)
# B: head-on blue, 11.2 -> 10.9
im=base(2,(200,60,1720,915)); d=ImageDraw.Draw(im)
T(d,(40,150),'11.2',AN(170),fill=(230,230,235)); d.line([(36,160),(330,150)],fill=RED,width=16)
T(d,(905,150),'10.9',AN(190),fill=GRN)
T(d,(420,150),'→',BI(120),anchor='mm',sw=8)
badge(d,40,600,'8 FIXES',OR,BI(52))
im.convert('RGB').save('thumb-B.jpg',quality=92)
# C: drive out of blocks
im=base(1,(0,0,1620,911)); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
for y in range(300): gd.line([(0,y),(1280,y)],fill=(0,0,0,int(150*(1-y/300))))
im.alpha_composite(g); d=ImageDraw.Draw(im)
T(d,(40,100),'WHY YOU\'RE',BI(64)); T(d,(40,190),'NOT SUB 11',AN(124),fill=OR)
badge(d,880,610,'SLIDER ACADEMY',(20,20,24),BI(36))
im.convert('RGB').save('thumb-C.jpg',quality=92)
