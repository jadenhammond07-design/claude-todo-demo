import sys; sys.argv=['x','--none']
exec(open('ov.py').read().split("if __name__=='__main__':")[0])
def base(f,crop):
    im=grade(Image.open(f),7).convert('RGB').crop(crop).resize((1280,720),Image.LANCZOS); return im.convert('RGBA')
# B: track sprint, 63 DAYS
T=Image.open('fr/3100.jpg').transpose(Image.FLIP_LEFT_RIGHT); T.save('fl3100.jpg'); T=base('fl3100.jpg',(480,60,1920,870)); d=ImageDraw.Draw(T)
L=layer(1280,720); g=ImageDraw.Draw(L); g.rectangle([0,0,1280,720],fill=(0,0,0,0))
for x in range(640): g.line([(x,0),(x,720)],fill=(0,0,0,int(200*(1-x/640))))
T.alpha_composite(L); d=ImageDraw.Draw(T)
txt(d,(40,250),'63',font('be',400),fill=RED,anchor='lm',sw=0)
txt(d,(50,440),'DAYS',font('be',150),fill=WH,anchor='lm')
d.rectangle([40,530,610,610],fill=WH); txt(d,(325,572),'UNTIL YOU RACE',font('be',72),fill=BK)
for i in range(9):
    x=48+i*62; d.rectangle([x,640,x+50,690],fill=RED if i<6 else None,outline=WH,width=4)
T.convert('RGB').save('thumbB.jpg',quality=92)
# C: bedroom, clock 10:00
T=base('fr/3860.jpg',(500,0,1900,788)); d=ImageDraw.Draw(T)
L=layer(1280,720); g=ImageDraw.Draw(L)
for x in range(760,1280): g.line([(x,0),(x,720)],fill=(0,0,0,int(225*min(1,(x-760)/250))))
T.alpha_composite(L); d=ImageDraw.Draw(T)
C=layer(440,200); g=ImageDraw.Draw(C); g.rounded_rectangle([0,0,440,200],30,fill=(12,12,12,255),outline=(60,60,60),width=6)
txt(g,(220,105),'10:00',font('be',190),fill=(255,50,50))
Cg=C.filter(ImageFilter.GaussianBlur(18)); T.alpha_composite(Cg,(820,70)); T.alpha_composite(C,(820,70))
d=ImageDraw.Draw(T)
txt(d,(1040,400),'SECRET',font('be',140),fill=WH)
d.rectangle([820,490,1260,570],fill=RED); txt(d,(1040,532),'TO A FAST SEASON',fitf('be',72,'TO A FAST SEASON',420),fill=WH)
T.convert('RGB').save('thumbC.jpg',quality=92)
