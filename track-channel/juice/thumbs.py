import ov
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
AN=lambda s: ImageFont.truetype('/root/.fonts/Anton.ttf',s); BI=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',s)
OR=(255,106,0); RED=(255,50,40); GRN=(70,230,110); WH=(255,255,255)
def base(i,crop=None,rot=0):
    im=ov.comp2(i).convert('RGB')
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
im=base(mid('h1c'),(0,60,1500,904)); d=ImageDraw.Draw(im)
T(d,(1250,150),'BOLT',AN(150),anchor='rm'); T(d,(1250,310),'ON JUICE?',AN(150),fill=(57,255,20),anchor='rm')
badge(d,840,430,'REAL SCIENCE',OR,BI(48)); badge(d,30,630,'SLIDER ACADEMY',(20,20,24),BI(34)); im.convert('RGB').save('../../juice-thumb-A.jpg',quality=92)
im=base(mid('rem1'),(0,60,1500,904)); d=ImageDraw.Draw(im)
T(d,(1250,150),'9.58',AN(160),anchor='rm'); T(d,(1250,320),'= 9.18?',AN(160),fill=(57,255,20),anchor='rm')
badge(d,780,450,'IF HE WAS JUICING',RED,BI(44)); im.convert('RGB').save('../../juice-thumb-B.jpg',quality=92)
im=base(mid('hook'),(0,60,1500,904)); d=ImageDraw.Draw(im)
T(d,(1250,150),'WHAT IF THEY',AN(120),anchor='rm'); T(d,(1250,300),'WERE JUICING?',AN(120),fill=RED,anchor='rm')
badge(d,920,420,'8% FASTER',GRN,BI(52)); im.convert('RGB').save('../../juice-thumb-C.jpg',quality=92)
