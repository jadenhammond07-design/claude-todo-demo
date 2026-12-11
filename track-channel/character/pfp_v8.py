from PIL import Image, ImageDraw, ImageFilter
import numpy as np
A=np.asarray(Image.open('pfpr/0000.jpg').convert('RGB')).astype(np.float32)
B=np.asarray(Image.open('pfpr/0001.jpg').convert('RGB')).astype(np.float32)
m=np.clip(1-(np.abs(A-B).sum(2)-60)/200,0,1)
mask=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
fg=Image.fromarray(np.minimum(A,B).clip(0,255).astype(np.uint8))
bb=mask.point(lambda v:255 if v>128 else 0).getbbox()
S=2160
fgc=fg.crop(bb); mc=mask.crop(bb); w,h=fgc.size; sc=min(1300/w,1300/h); fgc=fgc.resize((int(w*sc),int(h*sc)),Image.LANCZOS); mc=mc.resize(fgc.size,Image.LANCZOS)
ox=(S-fgc.width)//2+30; oy=(S-fgc.height)//2+10
M=Image.new('L',(S,S),0); M.paste(mc,(ox,oy)); FG=Image.new('RGB',(S,S)); FG.paste(fgc,(ox,oy))
y,x=np.mgrid[0:S,0:S]; cx,cy=S*.52,S*.5; r=np.hypot(x-cx,y-cy)/S
glow=np.exp(-(r/.33)**2)
bg=np.stack([255*glow*.95,90*glow*.95,10*glow],2)+np.stack([18*(1-glow)]*3,2)*np.array([1,.7,.8])
BGI=Image.fromarray(bg.clip(0,255).astype(np.uint8)).convert('RGBA')
def P(pts,ox,oy,sc): return [(ox+px*sc,oy+py*sc) for px,py in pts]
Apoly=P([(-64,52),(-6,-58),(26,-58),(70,52),(40,52),(12,-14),(-32,52)],S*.54,S*.5,10)
L1=Image.new('RGBA',(S,S),(0,0,0,0)); dl=ImageDraw.Draw(L1); dl.polygon(Apoly,fill=(255,140,40,60)); dl.line(Apoly+[Apoly[0]],fill=(255,180,90,190),width=16)
BGI.alpha_composite(L1)
rng=np.random.default_rng(7); L2=Image.new('RGBA',(S,S),(0,0,0,0)); d2=ImageDraw.Draw(L2)
for i in range(46):
    yy=rng.uniform(.2,.84)*S; x1=rng.uniform(.04,.5)*S; ln=rng.uniform(.12,.38)*S; th=int(rng.uniform(4,16))
    col=(255,int(rng.uniform(110,210)),40,int(rng.uniform(70,190))) if i%3 else (255,255,255,int(rng.uniform(60,150)))
    d2.line([(x1,yy),(x1+ln,yy-ln*.12)],fill=col,width=th)
BGI.alpha_composite(L2.filter(ImageFilter.GaussianBlur(2)))
for k,(dx,al) in enumerate(((-230,55),(-150,90),(-80,135))):
    g=Image.new('RGBA',(S,S),(255,110,20,0)); gm=M.point(lambda v:v*al//255).filter(ImageFilter.GaussianBlur(10+k*3))
    sh=Image.new('L',(S,S),0); sh.paste(gm,(dx,int(-dx*.12))); g.putalpha(sh); BGI.alpha_composite(g)
rim=M.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(26))
G=Image.new('RGBA',(S,S),(255,150,50,0)); G.putalpha(rim.point(lambda v:int(v*.85))); BGI.alpha_composite(G)
FGA=FG.convert('RGBA'); FGA.putalpha(M); BGI.alpha_composite(FGA)
out=BGI.convert('RGB'); a=np.asarray(out).astype(np.float32)
vig=1-np.clip((r-.38)/.4,0,1)**1.6*.75; a*=vig[...,None]; a+=rng.normal(0,4,a.shape)
out=Image.fromarray(a.clip(0,255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.5,60,2))
out.save('/home/user/claude-todo-demo/sliderA-profile-v8.jpg',quality=94)
c=out.resize((540,540),Image.LANCZOS); cm=Image.new('L',(540,540),0); ImageDraw.Draw(cm).ellipse([0,0,539,539],fill=255)
pv=Image.new('RGB',(760,560),(30,30,30)); pv.paste(c,(10,10),cm); pv.paste(c.resize((120,120)),(600,40),cm.resize((120,120))); pv.paste(c.resize((48,48)),(630,220),cm.resize((48,48))); pv.save('pfpr/prev2.jpg')
