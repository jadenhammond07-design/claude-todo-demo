import sys, os
os.environ['SRC3']='../frb4'; os.environ['OUT']='ovb4'
sys.path.insert(0,'../v3')
import ov3
from ov3 import *
O.STEPS[:]=[(2.9,7.96,'1','THE START'),(7.96,14.07,'2','TOP SPEED'),(14.07,20.17,'3','THE RACE')]
RED2=(255,70,60)
def vcurve(x):  # speed (0..1) vs distance (m)
    v=1-math.exp(-x/15.5)
    if x>62: v-=.075*((x-62)/38)**1.6
    return v/(1-math.exp(-62/15.5))
def graph(L,d,t):
    if not(14.07<=t<20.17): return
    k=eo((t-14.07)/.3); a=int(235*k)
    x0,y0,x1,y1=90,420,990,900
    d.rounded_rectangle([50,330,1030,990],28,fill=(8,8,12,int(215*k)),outline=OR+(a,),width=4)
    d.text((80,375),'SPEED',font=EB(40),fill=(255,255,255,a),anchor='lm')
    d.line([(x0,y1),(x1,y1)],fill=(200,200,200,a),width=4); d.line([(x0,y0),(x0,y1)],fill=(200,200,200,a),width=4)
    for m in (0,30,60,100):
        X=x0+(x1-x0)*m/100; d.text((X,y1+40),f'{m}M',font=EB(34),fill=(230,230,230,a),anchor='mm')
    P=lambda m:(x0+(x1-x0)*m/100,y1-(y1-y0-40)*vcurve(m))
    prog=min(100,max(0,(t-14.13)/(19.4-14.13)*100))
    if t>=14.13:
        d.rectangle([x0,y0,x0+(x1-x0)*.3,y1],fill=OR+(40,)); d.text((x0+(x1-x0)*.15,y0+30),'START',font=BI(42),fill=OR,anchor='mm')
    if t>=15.37:
        d.rectangle([x0+(x1-x0)*.5,y0,x0+(x1-x0)*.75,y1],fill=(90,220,255,40)); d.text((x0+(x1-x0)*.625,y0+30),'TOP SPEED',font=BI(40),fill=(90,220,255),anchor='mm')
    pts=[P(m) for m in [i*.5 for i in range(int(prog*2)+1)]]
    if len(pts)>1:
        seg_a=[p for p,m in zip(pts,[i*.5 for i in range(len(pts))]) if m<=78]; seg_b=[p for p,m in zip(pts,[i*.5 for i in range(len(pts))]) if m>=78]
        if len(seg_a)>1: d.line(seg_a,fill=WH,width=10,joint='curve')
        if len(seg_b)>1: d.line(seg_b,fill=RED2 if t>=17.97 else WH,width=10,joint='curve')
        p=pts[-1]; d.ellipse([p[0]-16,p[1]-16,p[0]+16,p[1]+16],fill=OR,outline=WH,width=4)
    if t>=16.13: card(L,'HOLD IT = WIN',1090,16.13,17.27,t,font=BI(70),edge=(90,220,255))
    if t>=17.97:
        d.rectangle([x0+(x1-x0)*.78,y0,x1,y1],fill=RED2+(45,)); d.text((x0+(x1-x0)*.89,y0+30),'SLOW DOWN',font=BI(36),fill=RED2,anchor='mm')
        card(L,'MOST RACES ARE LOST HERE',1090,17.97,20.17,t,font=BI(58),edge=RED2,fill=WH)
def one(n):
    t=n/30; im,split,P,Q=ov3.frame(n)
    im=im.filter(ImageFilter.UnsharpMask(radius=1.4,percent=60,threshold=2)).convert('RGBA')
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); g=lambda k:P.get(k)
    if split:
        d.rectangle([0,954,1080,966],fill=OR)
        lab(d,'START',90,OR,t,0 if t<3 else 20.17); lab(d,'TOP SPEED',1050,TEAL,t,.7 if t<3 else 20.17)
        if t<2.9 and t>=.59:
            k=back((t-.59)/.2); r=int(80*k); d.ellipse([540-r,960-r,540+r,960+r],fill=(10,10,14),outline=OR,width=7)
            if k>.5: d.text((540,962),'VS',font=BI(76),fill=WH,anchor='mm')
        if 1.48<=t<2.9: card(L,'WHICH ONE WINS THE 100?',780,1.48,2.9,t,font=BI(56))
        if t>=20.17:
            k=back((t-20.17)/.2); w=int(430*k); d.rounded_rectangle([540-w,880,540+w,1040],28,fill=OR,outline=WH,width=6)
            if k>.6: d.text((540,960),'TRAIN BOTH',font=BI(100),fill=(10,10,14),anchor='mm')
        if 20.94<=t<23.45: card(L,'START OR TOP END?',700,20.94,23.45,t,font=BI(70))
        if 22.72<=t<23.45: card(L,'COMMENT BELOW',1230,22.72,23.45,t,font=BI(64),edge=WH)
    else:
        O.title(L,d,t)
        if 2.9<=t<3.3:
            a=1-(t-3.1)/.3 if t>=3.1 else 0
            if t>=3.1: L.alpha_composite(Image.new('RGBA',im.size,(255,240,220,int(170*max(0,a)))))
        card(L,'FIRST 0–30 M',520,3.5,4.74,t,font=BI(84))
        if 4.74<=t<5.52 and g('sh1') and g('an-1'):
            a,b=g('an-1'),g('head'); k=eo((t-4.74)/.3); e=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
            dashed(d,a[:2],e,OR,7); card(L,'LOW ANGLES ~45°',520,4.74,5.52,t,font=BI(72))
        big(d,'HUGE PUSH',560,t,5.52,OR,t1=6.29)
        card(L,'AHEAD EARLY',520,6.29,7.96,t,font=BI(84))
        card(L,'AROUND 60 M',520,8.47,9.82,t,font=BI(84),edge=TEAL)
        if 9.82<=t<10.4 and g('hip1'):
            p=g('hip1'); k=eo((t-9.82)/.3); dashed(d,(p[0]-300*k,p[1]),(p[0]+300*k,p[1]),TEAL,6)
            card(L,'TALL HIPS',520,9.82,10.4,t,font=BI(84),edge=TEAL)
        if 10.4<=t<12.6:
            card(L,'QUICK FEET',480,10.54,11.26,t,font=BI(76),edge=TEAL)
            ring(d,P,t,11.26,12.6,TEAL,per=.35)
            if t>=11.26: card(L,'GROUND CONTACT',480,11.26,12.6,t,font=BI(70),edge=TEAL)
            if t>=11.89: big(d,'~0.09 SEC',700,t,11.89,TEAL,140)
        big(d,'RACES ARE WON HERE',560,t,12.61,WH,110,t1=14.07)
        graph(L,d,t)
        if t>=23.45:
            O.logo(L,t,23.45,300)
            O.follow_btn(d,t,23.50)
    O.draw_caption(L,d,t)
    im.alpha_composite(L); im.convert('RGB').save(f'{OUT3}/{n:04d}.jpg',quality=94)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    ns=[n for n in range(a,b,step) if os.path.exists(f'../frb4/{n:04d}.jpg')]
    with Pool(int(os.environ.get('NP','4'))) as p: p.map(one,ns)
