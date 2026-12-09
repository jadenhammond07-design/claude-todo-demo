exec(open('/tmp/claude-0/hx2/thumbbase.py').read())
from PIL import ImageEnhance
F3='/tmp/claude-0/lp4/tf/'
def shot(f,box,dark=0.0,sat=0.9,br=1.0):
    im=Image.open(F3+f).convert('RGB').crop(box).resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.15); im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(br)
    v=Image.new('L',(W,H),0); dv=ImageDraw.Draw(v)
    for i in range(40):
        k=i/40; dv.ellipse([W*(0.5-0.75+k*0.4),H*(0.5-0.85+k*0.45),W*(0.5+0.75-k*0.4),H*(0.5+0.85-k*0.45)],fill=int(255*k))
    v=v.filter(ImageFilter.GaussianBlur(80)); black=Image.new('RGB',(W,H),(0,0,0))
    return Image.composite(im,black,v.point(lambda x:int(255*(0.35+0.65*x/255)*(1-dark))))
def b4(im): badge(im,'EP 4',(200,30,45),'white')
OUT='/home/user/claude-todo-demo/loop-ep4-thumb-'
def sv(im,n): im.resize((1280,720),Image.LANCZOS).save(OUT+n+'.png',optimize=True)
# A safe: Ethan in the dark hall, the thing reaching out of his bedroom
im=shot('f7130.png',(0,40,1240,738),br=1.25)
text(im,"IT'S MY",1010,170,120,(235,235,235),-2); text(im,'TURN',1010,310,160,(225,30,40),-2)
b4(im); sv(im,'A')
# B creepy detail: the thing at the foot of the bed, hand closed in a fist
im=shot('f170.png',(360,90,1560,765),br=1.35)
text(im,'NO FINGERS',980,170,110,(235,235,235),-2); text(im,'LEFT',980,310,160,(225,30,40),-2)
b4(im); sv(im,'B')
# C experimental: the notebook page "Try 1."
im=shot('f9300.png',(250,130,988,545),sat=0.75,br=0.62)
text(im,'WHO WROTE',700,130,105,(240,240,240),-2); text(im,'THIS?',700,255,130,(225,30,40),-2)
b4(im); sv(im,'C')
