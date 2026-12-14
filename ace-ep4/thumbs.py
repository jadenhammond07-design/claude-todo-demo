from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
A=ImageFont.truetype('/root/.fonts/Anton.ttf',190); A2=ImageFont.truetype('/root/.fonts/Anton.ttf',150); B=ImageFont.truetype('/root/.fonts/BebasNeue.ttf',64)
def base(f,crop):
    im=Image.open('thf/'+f+'.jpg').crop(crop).resize((1280,720),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.25); im=ImageEnhance.Brightness(im).enhance(1.15)
    v=Image.new('L',(1280,720),0); d=ImageDraw.Draw(v); d.ellipse((-300,-250,1580,970),fill=255); v=v.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im,Image.new('RGB',im.size,'black'),v)
def badge(im):
    d=ImageDraw.Draw(im); d.rectangle((34,30,190,100),fill=(200,16,16)); d.text((112,66),"EP 4",font=B,fill='white',anchor='mm')
def txt(im,s,xy,font,fill,anchor='lm'):
    d=ImageDraw.Draw(im); d.text(xy,s,font=font,fill=fill,anchor=anchor,stroke_width=8,stroke_fill='black')
im=base('04560',(30,219,1030,782)).filter(ImageFilter.MedianFilter(5)); im=ImageEnhance.Brightness(im).enhance(1.5); txt(im,"STILL",(50,300),A2,(245,245,245)); txt(im,"IN HERE",(50,470),A2,(235,30,30)); badge(im); im.save('thumbA.jpg',quality=90)
im=base('08799',(150,100,1230,708)); txt(im,"LET",(50,300),A2,(245,245,245)); txt(im,"ME IN",(50,470),A2,(235,30,30)); badge(im); im.save('thumbB.jpg',quality=90)
im=base('07575',(330,120,1230,626)); txt(im,"SHE",(50,300),A2,(245,245,245)); txt(im,"TOOK IT",(50,470),A2,(235,30,30)); badge(im); im.save('thumbC.jpg',quality=90)
S=Image.new('RGB',(1920,360))
for i,f in enumerate('ABC'): S.paste(Image.open('thumb%s.jpg'%f).resize((640,360)),(i*640,0))
S.save('thumbs-sheet.jpg')
