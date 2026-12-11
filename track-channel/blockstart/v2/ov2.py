import sys, os
sys.path.insert(0,'../bs')
os.environ.setdefault('OUT','ovb2')
import ov_bs as O
from ov_bs import *
import ov_bs
O.STEPS[:]=[(3.1,9.4,'1','SET YOUR BLOCKS'),(9.4,15.0,'2','ON YOUR MARKS'),(15.0,19.75,'3','SET'),(19.75,27.95,'4','GO'),(27.95,31.95,'★','MINDSET')]
SRC2='../frb2'; JS2='../frj2'; OUT2='ovb2'; os.makedirs(OUT2,exist_ok=True)
GREEN=(80,255,140)
def dot(d,p,lab,t0,t,col=OR,side=1):
    if t<t0 or p is None: return
    k=back((t-t0)/.18); r=int(18+10*(1-k))
    d.ellipse([p[0]-r-8,p[1]-r-8,p[0]+r+8,p[1]+r+8],outline=(0,0,0),width=4)
    d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=col,outline=WH,width=4)
    f=BI(54); x=max(30,p[0]+side*50)
    d.text((x,p[1]),lab,font=f,fill=WH,anchor='lm' if side>0 else 'rm',stroke_width=8,stroke_fill=(0,0,0))
def one(n):
    t=n/30; P=json.load(open(f'{JS2}/{n:04d}.json')); g=lambda k:P.get(k)
    im=Image.open(f'{SRC2}/{n:04d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2)).convert('RGBA')
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    # hook: gun flash at 0.35, title on "perfect block start"
    if .35<=t<.62:
        a=1-(t-.35)/.27; L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(180*a))))
    if .35<=t<1.4:
        k=back((t-.35)/.14); d.text((540,430),'BANG!',font=BI(int(180*(.6+.4*k))),fill=WH,anchor='mm',stroke_width=11,stroke_fill=(0,0,0))
    if 1.5<=t<3.1:
        k=back((t-1.5)/.18); a=cl((3.1-t)/.1)
        d.text((540,300),'THE PERFECT',font=EB(58),fill=(255,255,255,int(255*a)),anchor='mm',stroke_width=6,stroke_fill=(0,0,0))
        d.text((540,420),'BLOCK START',font=BI(int(150*(.7+.3*k))),fill=OR+(int(255*a),),anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
    O.title(L,d,t)
    # blocks
    if 3.75<=t<4.75: tag(d,g('pedTop0'),'STRONG LEG',3.75,t,dx=-200,dy=-260)
    if 4.79<=t<7.8:
        bracket(d,g('pr0a'),g('pr0b'),'',4.85,t,off=(-50,0))
        card(L,'FRONT: 1.5 FOOT-LENGTHS',500,4.79,7.8,t,font=BI(58))
        if t>=6.76:
            bracket(d,g('pr1a'),g('pr1b'),'',6.76,t,off=(50,0)); card(L,'BACK: +1 FOOT-LENGTH',640,6.76,7.8,t,font=BI(58),edge=WH)
    if 7.85<=t<9.4:
        tag(d,g('pedTop0'),'FLAT ~45°',7.85,t,dx=120,dy=-300)
        tag(d,g('pedTop1'),'STEEP ~60°',8.55,t,dx=-60,dy=-480)
    # marks
    tag(d,g('heel-1'),'FEET FLAT',10.22,t,dx=-40,dy=-520,t1=11.6)
    tag(d,g('kn1'),'BACK KNEE DOWN',10.92,t,dx=60,dy=-430,t1=11.6)
    if 11.6<=t<14.1:
        tag(d,g('tip-1'),'BEHIND THE LINE',11.75,t,dx=-40,dy=-560,t1=12.7)
        if t>=12.7:
            a,b=g('tip-1'),g('tip1'); bracket(d,(a[0],a[1]-330),(b[0],b[1]-330),'',12.7,t,off=(0,0))
            d.text(((a[0]+b[0])/2,a[1]-400),'SHOULDER-WIDTH',font=BI(56),fill=WH,anchor='mm',stroke_width=7,stroke_fill=(0,0,0))
        tag(d,g('wr1'),'HIGH BRIDGE',13.39,t,dx=60,dy=-420)
    if 14.1<=t<15.0 and t>=14.25:
        k=eo((t-14.25)/.3); a,b=g('eye'),g('gaze'); e=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
        dashed(d,a[:2],e,OR,6); d.text((e[0]+20,e[1]+30),'EYES DOWN',font=BI(56),fill=WH,anchor='lm',stroke_width=7,stroke_fill=(0,0,0))
    # set
    if 15.59<=t<17.15:
        k=eo((t-15.59)/.3)
        for key,lab,col in (('hip1','HIPS',OR),('sh1','SHOULDERS',WH)):
            p=g(key); dashed(d,(p[0]-260*k,p[1]),(p[0]+260*k,p[1]),col,5)
            d.text((p[0]-280*k,p[1]),lab,font=EB(40),fill=col,anchor='rm',stroke_width=5,stroke_fill=(0,0,0))
        card(L,'HIPS ABOVE SHOULDERS',500,15.59,17.15,t,font=BI(62))
    if 17.22<=t<19.75:
        arc(d,g('kn-1'),g('hip-1'),g('an-1'),'90°',17.22,t,lab_off=(0,-30))
        arc(d,g('kn1'),g('hip1'),g('an1'),'120–135°',18.1,t,lab_off=(-40,40))
    if 19.06<=t<19.75:
        k=back((t-19.06)/.15); d.text((540,560),'FREEZE.',font=BI(int(190*(.6+.4*k))),fill=WH,anchor='mm',stroke_width=12,stroke_fill=(0,0,0))
    # go
    if 19.77<=t<20.15:
        a=1-(t-19.77)/.38; L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(200*a))))
    if 19.77<=t<20.4:
        k=back((t-19.77)/.12); d.text((540,560),'BANG!',font=BI(int(200*(.6+.4*k))),fill=OR,anchor='mm',stroke_width=12,stroke_fill=(0,0,0))
    card(L,'DRIVE BOTH LEGS',500,20.4,21.9,t,font=BI(70))
    # triple extension freeze (21.9 - 25.3)
    if 21.9<=t<25.6:
        a=cl((25.6-t)/.2)
        if t<22.15: L.alpha_composite(Image.new('RGBA',im.size,(255,255,255,int(120*(1-(t-21.9)/.25)))))
        k=back((t-21.93)/.2); d.text((540,330),'TRIPLE',font=BI(int(120*(.7+.3*k))),fill=WH+(int(255*a),),anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
        d.text((540,450),'EXTENSION',font=BI(int(120*(.7+.3*k))),fill=OR+(int(255*a),),anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
        if t>=24.79:
            k2=eo((t-24.79)/.35); p0,p1=g('toe-1'),g('sh-1'); e=(p0[0]+(p1[0]-p0[0])*k2,p0[1]+(p1[1]-p0[1])*k2)
            d.line([tuple(p0[:2]),e],fill=GREEN,width=12)
        for key,lab,t0 in (('an-1','ANKLE',23.09),('kn-1','KNEE',23.35),('hip-1','HIP',23.49)):
            if t>=t0: dot(d,g(key),lab.replace(' ✓',''),t0,t,side=1)
        if 23.89<=t<24.79: card(L,'FULLY EXTENDED',640,23.89,24.79,t,font=BI(64),edge=GREEN)
        if t>=24.79: card(L,'ONE STRAIGHT LINE',640,24.79,25.6,t,font=BI(64),edge=GREEN)
    for a,b,txt in ((25.71,26.5,'PUNCH THE ARMS'),(26.56,27.2,'STAY LOW'),(27.26,27.95,'RISE SLOW')):
        card(L,txt,500,a,b,t,font=BI(72))
    # mindset
    for a,b,txt,col in ((28.76,29.45,'STAY LOOSE',WH),(29.48,30.4,"REACT. DON'T GUESS.",WH),(30.44,31.95,'1 FALSE START = OUT',RED)):
        card(L,txt,500,a,b,t,font=BI(72),edge=col if col==RED else OR,fill=col)
    # outro
    if t>=31.95:
        O.logo(L,t,31.95,300)
        if t>=32.04:
            k=back((t-32.04)/.18); d.text((540,660),"WHAT'S YOUR 100M TIME?",font=BI(int(78*(.7+.3*k))),fill=WH,anchor='mm',stroke_width=9,stroke_fill=(0,0,0))
        if t>=33.85:
            k=back((t-33.85)/.18); w=int(300*k); d.rounded_rectangle([540-w,1700,540+w,1810],26,fill=OR)
            if k>.6: d.text((540,1755),'FOLLOW SLIDER A',font=BI(60),fill=(10,10,14),anchor='mm')
    if t<33.85: O.draw_caption(L,d,t)
    im.alpha_composite(L); im.convert('RGB').save(f'{OUT2}/{n:04d}.jpg',quality=94)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    ns=[n for n in range(a,b,step) if os.path.exists(f'{SRC2}/{n:04d}.jpg') and os.path.exists(f'{JS2}/{n:04d}.json')]
    with Pool(4) as p: p.map(one,ns)
