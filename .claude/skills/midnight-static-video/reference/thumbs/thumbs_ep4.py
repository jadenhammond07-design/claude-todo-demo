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
# A: the thing right in front of Ethan (face scare frame)
im=shot('f1084.png',(120,40,1800,985),br=1.5)
text(im,"IT'S",330,190,130,(235,235,235),-2); text(im,'CLOSER',330,340,150,(225,30,40),-2)
b4(im); sv(im,'A')
# B: the thing folded like a spider on the car roof
im=shot('f10869.png',(100,200,1700,1100),br=1.05)
text(im,'LOOK',300,170,130,(235,235,235),-2); text(im,'UP',300,320,170,(225,30,40),-2)
b4(im); sv(im,'B')
# C: the notebook page "Try 1."
im=shot('f15934.png',(250,130,988,545),sat=0.75,br=0.62)
text(im,'WHO WROTE',700,130,105,(240,240,240),-2); text(im,'THIS?',700,255,130,(225,30,40),-2)
b4(im); sv(im,'C')
