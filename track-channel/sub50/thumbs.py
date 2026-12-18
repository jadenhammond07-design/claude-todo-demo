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

im=base(3188,(320,40,1920,940)); shade(im,'R',760,190); d=ImageDraw.Draw(im)
T(d,(1240,200),'SUB 50',AN(220),anchor='rm'); d.rounded_rectangle([830,340,1234,480],18,fill=OR,outline=WH,width=5); T(d,(1032,412),'49.99',AN(118),anchor='mm',sw=6)
badge(d,935,540,'400M PLAN',RED,BI(48)); im.convert('RGB').save('../../sub50-thumb-A.jpg',quality=92)
im=base(4525,(0,0,1920,1080)); shade(im,'R',700,200); d=ImageDraw.Draw(im)
T(d,(1240,180),'DYING',AN(190),fill=RED,anchor='rm'); T(d,(1240,360),'AT 300?',AN(170),anchor='rm')
badge(d,890,520,'THE WALL',(20,20,24),BI(52)); im.convert('RGB').save('../../sub50-thumb-B.jpg',quality=92)
im=base(6371,(160,60,1760,960)); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(1280,720),(0,0,0,0)); gd=ImageDraw.Draw(g)
for y in range(360): gd.line([(0,y),(1280,y)],fill=(0,0,0,int(190*(1-y/360))))
im.alpha_composite(g); d=ImageDraw.Draw(im)
T(d,(40,95),'STOP SPRINTING',AN(120)); T(d,(40,225),'THE FIRST 200',AN(120),fill=OR)
d.line([(40,300),(560,300)],fill=RED,width=10)
badge(d,880,620,'SLIDER ACADEMY',(20,20,24),BI(36)); im.convert('RGB').save('../../sub50-thumb-C.jpg',quality=92)
