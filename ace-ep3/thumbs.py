from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
A=ImageFont.truetype('/root/.fonts/Anton.ttf',190); A2=ImageFont.truetype('/root/.fonts/Anton.ttf',150); B=ImageFont.truetype('/root/.fonts/BebasNeue.ttf',64)
def base(f,crop):
    im=Image.open('thf/'+f+'.jpg').crop(crop).resize((1280,720),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Brightness(im).enhance(1.15)
    v=Image.new('L',(1280,720),0); d=ImageDraw.Draw(v); d.ellipse((-300,-250,1580,970),fill=255); v=v.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im,Image.new('RGB',im.size,'black'),v)
def badge(im):
    d=ImageDraw.Draw(im); d.rectangle((34,30,190,100),fill=(200,16,16)); d.text((112,66),"EP 3",font=B,fill='white',anchor='mm')
def txt(im,s,xy,font,fill,anchor='lm'):
    d=ImageDraw.Draw(im); d.text(xy,s,font=font,fill=fill,anchor=anchor,stroke_width=8,stroke_fill='black')
im=base('09690',(440,20,1360,537)); txt(im,"COME",(50,330),A2,(245,245,245)); txt(im,"IN",(50,500),A2,(235,30,30)); badge(im); im.save('thumbA.jpg',quality=90)
im=base('00330',(360,180,1560,855)); txt(im,"OPEN",(40,250),A2,(245,245,245)); txt(im,"HIM",(40,420),A2,(235,30,30)); badge(im); im.save('thumbB.jpg',quality=90)
im=base('03750',(420,100,1500,708)); txt(im,"SHE",(50,330),A2,(245,245,245)); txt(im,"KNEW",(50,500),A2,(235,30,30)); badge(im); im.save('thumbC.jpg',quality=90)
S=Image.new('RGB',(1920,360))
for i,f in enumerate('ABC'): S.paste(Image.open('thumb%s.jpg'%f).resize((640,360)),(i*640,0))
S.save('thumbs-sheet.jpg')
