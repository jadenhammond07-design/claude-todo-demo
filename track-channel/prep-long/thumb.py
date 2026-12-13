import sys; sys.argv=['x','--none']
exec(open('ov.py').read().split("if __name__=='__main__':")[0])
im=grade(Image.open('thr/0002.jpg'),5).convert('RGB').crop((180,0,1500,1080)).resize((1320*720//1080,720),Image.LANCZOS)  # 880x720
T=Image.new('RGBA',(1280,720),PAPER+(255,)); T.paste(im,(-40,0))
d=ImageDraw.Draw(T)
# slanted paper panel on right
d.polygon([(720,0),(1280,0),(1280,720),(640,720)],fill=PAPER)
d.polygon([(706,0),(722,0),(642,720),(626,720)],fill=RED)
txt(d,(985,250),'9',font('be',360),fill=RED)
txt(d,(985,450),'WEEKS',font('be',150),fill=BK)
d.rectangle([700,520,1260,600],fill=BK); txt(d,(980,562),'TO OUTDOOR SEASON',fitf('be',70,'TO OUTDOOR SEASON',530),fill=WH)
txt(d,(980,650),'DO THIS ↓',font('be',64),fill=RED) if False else txt(d,(980,655),'DO THIS.',font('be',70),fill=RED)
sh=shoe('puma',150); T.alpha_composite(sh.rotate(10,expand=True,resample=Image.BICUBIC),(40,540))
T.convert('RGB').save('thumb.jpg',quality=92)
