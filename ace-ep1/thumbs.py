from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
A=ImageFont.truetype('/root/.fonts/Anton.ttf',190); A2=ImageFont.truetype('/root/.fonts/Anton.ttf',150); B=ImageFont.truetype('/root/.fonts/BebasNeue.ttf',64)
def base(f,crop):
    im=Image.open('thf/'+f+'.jpg').crop(crop).resize((1280,720),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Brightness(im).enhance(1.15)
    v=Image.new('L',(1280,720),0); d=ImageDraw.Draw(v); d.ellipse((-300,-250,1580,970),fill=255); v=v.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im,Image.new('RGB',im.size,'black'),v)
def badge(im):
    d=ImageDraw.Draw(im); d.rectangle((34,30,190,100),fill=(200,16,16)); d.text((112,66),"EP 1",font=B,fill='white',anchor='mm')
def txt(im,s,xy,font,fill,anchor='lm'):
    d=ImageDraw.Draw(im); d.text(xy,s,font=font,fill=fill,anchor=anchor,stroke_width=8,stroke_fill='black')
im=base('00170',(160,180,1440,900)); txt(im,"3:17 AM",(60,560),A,(235,30,30)); badge(im); im.save('thumbA.jpg',quality=90)
im=base('11240',(500,250,1100,588)); txt(im,"NOT ME",(70,560),A,(245,245,245)); badge(im); im.save('thumbB.jpg',quality=90)
im=base('00120',(260,380,1560,1112)); txt(im,"WHOSE",(60,250),A2,(245,245,245)); txt(im,"BLOOD?",(60,420),A2,(230,25,25)); badge(im); im.save('thumbC.jpg',quality=90)
