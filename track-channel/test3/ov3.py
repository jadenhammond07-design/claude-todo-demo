from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob, os, math
I='/usr/share/fonts/opentype/inter/'
BI=ImageFont.truetype(I+'Inter-BlackItalic.otf',150); B2=ImageFont.truetype(I+'Inter-BlackItalic.otf',64); SM=ImageFont.truetype(I+'Inter-ExtraBold.otf',40); Q=ImageFont.truetype(I+'Inter-BlackItalic.otf',74)
OR=(255,106,0); os.makedirs('ov3',exist_ok=True)
eo=lambda x:1-(1-min(1,max(0,x)))**3
def back(x):
    x=min(1,max(0,x)); c1=1.7; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def stroke_text(d,xy,txt,font,fill,sw=6,anchor='mm'): d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
for f in sorted(glob.glob('fr3/*.jpg')):
    n=int(os.path.basename(f)[:4]); t=n/30
    im=Image.open(f).convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4,percent=70,threshold=2)).convert('RGBA'); L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    # top: SLIDER A logo slams in at 3.0 s (scale pop + slashes slide in)
    k=back((t-3.0)/.22)
    if t>=3.0:
        s=1+(1-k)*.6; a=int(255*min(1,(t-3.0)/.08))
        T=Image.new('RGBA',(1000,330),(0,0,0,0)); g=ImageDraw.Draw(T)
        dx=-int((1-eo((t-3.0)/.25))*200)
        def P(pts,ox,oy,sc): return [(ox+x*sc,oy+y*sc) for x,y in pts]
        g.polygon(P([(-64,52),(-6,-58),(26,-58),(70,52),(40,52),(12,-14),(-32,52)],150,135,1.05),fill=OR)
        g.polygon(P([(-150,10),(58,10),(50,26),(-158,26)],150+dx,135,1.05),fill=(255,255,255))
        g.rectangle([150+dx-157,135-8,150+dx-94,135],fill=OR); g.rectangle([150+dx-145,135+38,150+dx-97,135+45],fill=OR)
        g.text((585,140),'SLIDER',font=BI,fill=(255,255,255),anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        g.text((935,140),'A',font=BI,fill=OR,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        g.rectangle([300,232,960,244],fill=OR)
        g.text((630,290),'TRACK & FIELD',font=SM,fill=(255,255,255),anchor='mm')
        T=T.resize((int(1000*s),int(330*s))); T.putalpha(T.getchannel('A').point(lambda v:v*a//255))
        L.alpha_composite(T,(540-T.width//2,150-T.height//2))
    # side label like a spec card: SPRINTER (appears 0.35 s)
    if t>=3.4:
        k2=eo((t-3.4)/.3); x=int(-300+k2*340)
        d.rounded_rectangle([x,1180,x+330,1262],12,fill=(10,10,14,220),outline=OR,width=4)
        d.text((x+165,1222),'SPRINTER',font=B2.font_variant(size=52),fill=(255,255,255),anchor='mm')
        ex=x+330+int(70*k2); d.line([(x+330,1221),(ex,1221)],fill=OR,width=4); d.ellipse([ex-8,1213,ex+8,1229],fill=OR)
    # bottom question
    if t>=3.9:
        k3=eo((t-3.9)/.2); stroke_text(d,(540,1560+int((1-k3)*40)),"WHAT'S YOUR EVENT?",Q,(255,255,255),7)
    im.alpha_composite(L); im.convert('RGB').save('ov3/'+os.path.basename(f),quality=95)
