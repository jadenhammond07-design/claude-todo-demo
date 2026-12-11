from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob, os, math
I='/usr/share/fonts/opentype/inter/'
BI=ImageFont.truetype(I+'Inter-BlackItalic.otf',150); B2=ImageFont.truetype(I+'Inter-BlackItalic.otf',64); SM=ImageFont.truetype(I+'Inter-ExtraBold.otf',40); Q=ImageFont.truetype(I+'Inter-BlackItalic.otf',74)
OR=(255,106,0); os.makedirs('ov',exist_ok=True)
eo=lambda x:1-(1-min(1,max(0,x)))**3
def back(x):
    x=min(1,max(0,x)); c1=1.7; return 1+(c1+1)*(x-1)**3+c1*(x-1)**2
def stroke_text(d,xy,txt,font,fill,sw=6,anchor='mm'): d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
for f in sorted(glob.glob('fr/*.jpg')):
    n=int(f[3:7]); t=n/30
    im=Image.open(f).convert('RGBA'); L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    # top: SLIDER A logo slams in at 1.05 s (scale pop + slashes slide in)
    k=back((t-1.05)/.22)
    if t>=1.05:
        s=1+(1-k)*.6; a=int(255*min(1,(t-1.05)/.08))
        T=Image.new('RGBA',(1000,330),(0,0,0,0)); g=ImageDraw.Draw(T)
        for i in range(3):
            x0=60+i*46-int((1-eo((t-1.05)/.25))*200); g.polygon([(x0,210),(x0+40,210),(x0+110,60),(x0+70,60)],fill=OR+(int(140+i*55),))
        g.text((560,140),'SLIDER',font=BI,fill=(255,255,255),anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        g.text((915,140),'A',font=BI,fill=OR,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        g.rectangle([300,232,960,244],fill=OR)
        g.text((630,290),'TRACK & FIELD',font=SM,fill=(255,255,255),anchor='mm')
        T=T.resize((int(1000*s),int(330*s))); T.putalpha(T.getchannel('A').point(lambda v:v*a//255))
        L.alpha_composite(T,(540-T.width//2,150-T.height//2))
    # side label like a spec card: SPRINTER (appears 0.35 s)
    if t>=.35:
        k2=eo((t-.35)/.3); x=int(-300+k2*340)
        d.rounded_rectangle([x,1180,x+330,1262],12,fill=(10,10,14,220),outline=OR,width=4)
        d.text((x+165,1222),'SPRINTER',font=B2.font_variant(size=52),fill=(255,255,255),anchor='mm')
        ex=x+330+int(70*k2); d.line([(x+330,1221),(ex,1221)],fill=OR,width=4); d.ellipse([ex-8,1213,ex+8,1229],fill=OR)
    # bottom question
    if t>=1.25:
        k3=eo((t-1.25)/.2); stroke_text(d,(540,1560+int((1-k3)*40)),"WHAT'S YOUR EVENT?",Q,(255,255,255),7)
    im.alpha_composite(L); im.convert('RGB').save('ov/'+os.path.basename(f),quality=95)
