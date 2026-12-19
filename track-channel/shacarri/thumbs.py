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


im=base(60,(380,40,1880,884)); shade(im,'R',760,215); d=ImageDraw.Draw(im)
T(d,(1250,150),"SHA'CARRI'S",AN(130),anchor='rm'); T(d,(1250,300),'SPEED SECRET',AN(120),fill=OR,anchor='rm')
d.rounded_rectangle([870,400,1250,540],18,fill=OR,outline=WH,width=5); T(d,(1060,470),'10.65',AN(118),anchor='mm',sw=6)
badge(d,820,600,'WORLD CHAMPION',(20,20,24),BI(44)); im.convert('RGB').save('../../shacarri-thumb-A.jpg',quality=92)
im=base(8240,(0,0,1600,900)); shade(im,'L',760,215); d=ImageDraw.Draw(im)
T(d,(30,170),'THE 10',AN(190)); T(d,(30,350),'MINUTES',AN(190),fill=RED)
badge(d,30,470,'THAT MADE HER CHAMPION',OR,BI(40)); im.convert('RGB').save('../../shacarri-thumb-B.jpg',quality=92)
im=base(3300,(160,0,1760,900)); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
for x in range(460): gd.line([(x,0),(x,720)],fill=(0,0,0,int(200*(1-x/460)))); gd.line([(1279-x,0),(1279-x,720)],fill=(0,0,0,int(200*(1-x/460))))
im.alpha_composite(g); d=ImageDraw.Draw(im)
T(d,(30,170),'"SHE\'S',AN(150),fill=WH); T(d,(30,320),'DONE"',AN(150),fill=RED)
T(d,(1250,170),'WORLD',AN(130),fill=OR,anchor='rm'); T(d,(1250,310),'CHAMP',AN(130),fill=OR,anchor='rm')
badge(d,30,610,'2022 TO 2023',(20,20,24),BI(44)); badge(d,880,610,'SLIDER ACADEMY',(20,20,24),BI(34)); im.convert('RGB').save('../../shacarri-thumb-C.jpg',quality=92)
