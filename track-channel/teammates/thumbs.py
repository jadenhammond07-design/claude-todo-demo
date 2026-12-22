from PIL import Image, ImageDraw, ImageFont, ImageEnhance
AN=lambda s: ImageFont.truetype('/root/.fonts/Anton.ttf',s); BI=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',s)
OR=(255,106,0); RED=(255,50,40); GRN=(70,230,110); WH=(255,255,255)
def base(i,crop=None,rot=0):
    im=Image.open(f'fr/{i:04d}.jpg').convert('RGB').resize((1920,1080))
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


import json; SH=json.load(open('shots.json'))
def mid(beat,fr=.5): c=[x for x in SH if x['beat']==beat and x['mode']!='gfx'][0]; f=int(c['f0']+(c['f1']-c['f0'])*fr); return f-f%2
im=base(5300,(560,80,1920,845)); d=ImageDraw.Draw(im)
T(d,(1250,150),'EVERY TYPE OF',AN(130),anchor='rm'); T(d,(1250,310),'TEAMMATE',AN(170),fill=OR,anchor='rm')
badge(d,760,450,'WHICH ONE ARE YOU?',GRN,BI(44)); badge(d,30,630,'SLIDER ACADEMY',(20,20,24),BI(34)); im.convert('RGB').save('../../teammates-thumb-A.jpg',quality=92)
im=base(1464,(560,80,1920,845)); d=ImageDraw.Draw(im)
T(d,(1250,150),'"THE WIND',AN(150),anchor='rm'); T(d,(1250,310),'WAS BLOWING"',AN(150),fill=RED,anchor='rm')
badge(d,800,450,'EVERY TEAM HAS ONE',OR,BI(40)); im.convert('RGB').save('../../teammates-thumb-B.jpg',quality=92)
im=base(8640,(560,80,1920,845)); d=ImageDraw.Draw(im)
T(d,(1250,150),'THE MOST',AN(150),anchor='rm'); T(d,(1250,310),'IMPORTANT ONE',AN(150),fill=GRN,anchor='rm')
badge(d,820,450,'MIGHT BE YOU',RED,BI(44)); im.convert('RGB').save('../../teammates-thumb-C.jpg',quality=92)
