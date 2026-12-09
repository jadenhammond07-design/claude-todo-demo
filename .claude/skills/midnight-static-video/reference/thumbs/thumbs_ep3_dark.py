exec(open('/tmp/claude-0/hx2/thumbbase.py').read())
from PIL import ImageEnhance
F3='/tmp/claude-0/ep3t/'
def shot(f,box,dark=0.0,sat=0.9):
    im=Image.open(F3+f).convert('RGB').crop(box).resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(sat)
    v=Image.new('L',(W,H),0); dv=ImageDraw.Draw(v)
    for i in range(40):
        k=i/40; dv.ellipse([W*(0.5-0.75+k*0.4),H*(0.5-0.85+k*0.45),W*(0.5+0.75-k*0.4),H*(0.5+0.85-k*0.45)],fill=int(255*k))
    v=v.filter(ImageFilter.GaussianBlur(80)); black=Image.new('RGB',(W,H),(0,0,0))
    im=Image.composite(im,black,v.point(lambda x:int(255*(0.35+0.65*x/255)*(1-dark))))
    return im
def badge3(im): badge(im,'EP 3',(200,30,45),'white')
OUT='/home/user/claude-todo-demo/loop-ep3-thumb-'
def sv(im,n): im.resize((1280,720),Image.LANCZOS).save(OUT+n+'.png',optimize=True)
# A safe: Ethan's real scared face under the streetlight
im=shot('f375.0.png',(330,60,1650,803))
text(im,'ONE TRY',960,170,120,(235,235,235),-2); text(im,'LEFT',970,310,150,(225,30,40),-2)
badge3(im); sv(im,'A')
# B creepy detail: the thing holding up ONE finger, 11:59 glowing on the clock
im=shot('f16.5.png',(300,90,1500,765))
pass
text(im,"IT'S",880,220,110,(235,235,235),-2); text(im,'COUNTING',900,350,115,(225,30,40),-2)
badge3(im); sv(im,'B')
# C experimental: the other Ethan at the kitchen table, Mom beside him
im=shot('f475.png',(440,130,1880,940),sat=0.85)
text(im,'NOT ME?',330,190,140,(240,210,90),-2)
badge3(im); sv(im,'C')
