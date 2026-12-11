import sys, os
sys.path.insert(0,'../bs')
os.environ['OUT']=os.environ.get('OUT','ovb3')
import ov_bs as O
from ov_bs import *
SRC3=os.environ.get('SRC3','../frb3'); OUT3=os.environ['OUT']; os.makedirs(OUT3,exist_ok=True)
DUR=float(os.environ.get('DUR','23.3'))
O.STEPS[:]=[(3.35,9.51,'1','ELASTIC'),(9.51,14.79,'2','MUSCLE'),(14.79,19.16,'3','HOW TO TRAIN')]
TEAL=(90,220,255)
def loadimg(n):
    return Image.open(f'{SRC3}/{n:04d}.jpg').convert('RGB')
def frame(n):
    if os.path.exists(f'{SRC3}/{n+5000:04d}.jpg'):
        a=loadimg(n).resize((1080,960),Image.LANCZOS); b=loadimg(n+5000).resize((1080,960),Image.LANCZOS)
        im=Image.new('RGB',(1080,1920)); im.paste(a,(0,0)); im.paste(b,(0,960))
        P=json.load(open(f'{SRC3}/{n:04d}.json')); Q=json.load(open(f'{SRC3}/{n+5000:04d}.json'))
        sc=lambda D,oy:{k:([v[0]*1,v[1]*1+oy,v[2]] if isinstance(v,list) and len(v)==3 else v) for k,v in D.items()}
        return im,True,sc(P,0),sc(Q,960)
    im=loadimg(n).resize((1080,1920),Image.LANCZOS); P=json.load(open(f'{SRC3}/{n:04d}.json'))
    return im,False,P,None
def lab(d,text,y,col=OR,t=0,t0=0):
    k=back((t-t0)/.2); f=BI(int(92*(.6+.4*k)))
    d.text((48,y),text,font=f,fill=col,anchor='lm',stroke_width=9,stroke_fill=(0,0,0))
def big(d,text,y,t,t0,col=WH,size=150,t1=1e9):
    if not(t0<=t<t1): return
    k=back((t-t0)/.16); f=BI(int(size*(.6+.4*k)))
    while f.getlength(text)>1000: f=BI(f.size-6)
    d.text((540,y),text,font=f,fill=col,anchor='mm',stroke_width=11,stroke_fill=(0,0,0))
def ring(d,P,t,t0,t1,col=OR,txt=None,per=.45):
    if not(t0<=t<t1) or not P: return
    a,b=P.get('toe-1'),P.get('toe1'); p=a if a[1]>b[1] else b
    for j in range(2):
        u=((t-t0)/per+j*.5)%1; r=30+110*u; al=int(255*(1-u))
        d.ellipse([p[0]-r,p[1]-r*.35,p[0]+r,p[1]+r*.35],outline=col+(al,),width=7)
    d.ellipse([p[0]-12,p[1]-12,p[0]+12,p[1]+12],fill=col)
def one(n):
    t=n/30; im,split,P,Q=frame(n)
    im=im.filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2)).convert('RGBA')
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); g=lambda k:P.get(k)
    if split:
        d.rectangle([0,954,1080,966],fill=OR)
        lab(d,'ELASTIC',90,TEAL,t,0 if t<3.4 else 14.79); lab(d,'MUSCLE',1050,OR,t,.94 if t<3.4 else 14.79)
        if t<3.35 and t>=.94: 
            k=back((t-.94)/.2); r=int(80*k); d.ellipse([540-r,960-r,540+r,960+r],fill=(10,10,14),outline=OR,width=7)
            if k>.5: d.text((540,962),'VS',font=BI(76),fill=WH,anchor='mm')
        if 1.94<=t<3.35: card(L,'IT CHANGES HOW YOU TRAIN',780,1.94,3.35,t,font=BI(54))
        # training
        card(L,'LIFT HEAVY',640,15.47,19.16,t,font=BI(84),sub='= A BETTER START')
        card(L,'BOUNDS + PLYOS',1230,17.27,19.16,t,font=BI(78),sub='= MORE SPRING')
        if t>=20.01:
            k=back((t-20.01)/.2); w=int(430*k); d.rounded_rectangle([540-w,880,540+w,1040],28,fill=OR,outline=WH,width=6)
            if k>.6: d.text((540,960),'BEST = BOTH',font=BI(100),fill=(10,10,14),anchor='mm')
        if 20.47<=t<21.95: card(L,'WHICH ONE ARE YOU?',700,20.47,21.95,t,font=BI(68))
        if 21.25<=t<21.95: card(L,'COMMENT BELOW',1230,21.25,21.95,t,font=BI(64),edge=WH)
    else:
        O.title(L,d,t)
        # elastic
        big(d,'BOUNCE',560,t,3.98,TEAL,t1=4.35)
        tag(d,g('an-1') if (g('an-1') or [0,0])[1]>(g('an1') or [0,0])[1] else g('an1'),'STIFF ANKLES',4.35,t,dx=-60,dy=-330,col=TEAL,t1=5.2)
        tag(d,g('kn1'),'SPRINGY TENDONS',5.22,t,dx=80,dy=-300,col=TEAL,t1=6.0)
        if 6.0<=t<8.1:
            ring(d,P,t,6.16,8.1,TEAL)
            card(L,'GROUND CONTACT',480,6.16,8.1,t,font=BI(70),edge=TEAL)
            if t>=6.98: big(d,'< 0.10 SEC',700,t,6.98,TEAL,140)
        big(d,'THEY FLOAT',560,t,8.21,TEAL,t1=9.51)
        # muscle
        big(d,'PUSH',560,t,10.03,OR,t1=10.45)
        card(L,'BIG FORCE',520,10.45,11.15,t,font=BI(84))
        tag(d,g('hip1'),'POWERFUL HIPS',11.17,t,dx=-40,dy=-420,t1=12.0)
        if 12.0<=t<13.2:
            ring(d,P,t,12.07,13.2,OR,per=.7); card(L,'LONGER CONTACT',480,12.07,13.2,t,font=BI(70))
        if 13.35<=t<13.65:
            a=1-(t-13.35)/.3; L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(170*a))))
        big(d,'EXPLODE!',560,t,13.35,OR,170,t1=14.79)
        if t>=21.95:
            O.logo(L,t,21.95,300)
            O.follow_btn(d,t,21.98)
    O.draw_caption(L,d,t)
    im.alpha_composite(L); im.convert('RGB').save(f'{OUT3}/{n:04d}.jpg',quality=94)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    ns=[n for n in range(a,b,step) if os.path.exists(f'{SRC3}/{n:04d}.jpg') and os.path.exists(f'{SRC3}/{n:04d}.json')]
    with Pool(int(os.environ.get('NP','4'))) as p: p.map(one,ns)
