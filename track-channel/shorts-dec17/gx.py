# shared drawing helpers for the Dec 17 Shorts (emoji, pills, stamps, stick runner, meters)
import math
from PIL import Image, ImageDraw, ImageFont
from common import *
_EF=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109); _EC={}
def emoji(ch,flip=False):
    k=(ch,flip)
    if k not in _EC:
        im=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(im).text((80,80),ch,font=_EF,embedded_color=True,anchor='mm')
        bb=im.getbbox(); im=im.crop(bb) if bb else im
        if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        _EC[k]=im
    return _EC[k]
def pe(img,ch,cx,cy,size,k=1.0,flip=False,rot=0):
    if k<=0.02: return
    e=emoji(ch,flip); s=size*k/max(e.size); e2=e.resize((max(1,int(e.width*s)),max(1,int(e.height*s))),Image.LANCZOS)
    if rot: e2=e2.rotate(rot,expand=True,resample=Image.BICUBIC)
    img.alpha_composite(e2,(int(cx-e2.width/2),int(cy-e2.height/2)))
def pill(d,cx,cy,s,f,bg,fg,k=1.0,pad=34,r=None,outline=None):
    if k<=0.02: return
    f2=f if k>=0.999 else type(f).__call__ if False else f
    w=d.textlength(s,font=f); h=f.size*1.25
    d.rounded_rectangle((cx-(w/2+pad)*k,cy-h/2*k,cx+(w/2+pad)*k,cy+h/2*k),r or h/2*k,fill=bg,outline=outline,width=5 if outline else 0)
    if k>0.6: txt(d,(cx,cy),s,f,fg)
def stamp(img,s,cy,col,tt,size=110,fg=(255,255,255),rot=-6):
    if tt<0: return
    k=eb(tt/0.22); f=AN(size); w=ImageDraw.Draw(img).textlength(s,font=f)
    L=Image.new('RGBA',(int(w+120),int(size*1.7)),(0,0,0,0)); g=ImageDraw.Draw(L)
    g.rounded_rectangle((8,8,L.width-8,L.height-8),24,fill=col+(240,),outline=(255,255,255),width=7); txt(g,(L.width/2,L.height/2),s,f,fg,sw=4)
    L=L.rotate(rot,expand=True,resample=Image.BICUBIC); sc=(1.7-0.7*k) if tt<0.22 else 1
    sh=math.sin(tt*55)*12*max(0,1-tt/0.35)
    L2=L.resize((max(1,int(L.width*sc)),max(1,int(L.height*sc))),Image.BILINEAR)
    if L2.width>W-40: r=(W-40)/L2.width; L2=L2.resize((int(L2.width*r),int(L2.height*r)))
    img.alpha_composite(L2,(int(W/2-L2.width/2+sh),int(cy-L2.height/2)))
def pop(t,t0,d=0.3): return eb((t-t0)/d) if t>t0 else 0
def runner(d,cx,cy,sc,ph,col,w=14):
    # side-view stick runner facing right; ph = gait phase (radians)
    hip=(cx,cy); sh=(cx+10*sc,cy-95*sc); head=(cx+18*sc,cy-130*sc)
    d.line([hip,sh],fill=col,width=int(w*sc*1.1)); d.ellipse((head[0]-22*sc,head[1]-22*sc,head[0]+22*sc,head[1]+22*sc),fill=col)
    for s in (0,math.pi):
        a=ph+s; th=0.75*math.sin(a); kn=(hip[0]+55*sc*math.sin(th),hip[1]+55*sc*math.cos(th))
        bend=0.2+0.9*max(0,math.sin(a+1.2)); sh_=th-bend; ft=(kn[0]+55*sc*math.sin(sh_),kn[1]+55*sc*math.cos(sh_))
        d.line([hip,kn,ft],fill=col,width=int(w*sc),joint='curve')
        ar=-0.9*math.sin(a); el=(sh[0]+40*sc*math.sin(ar),sh[1]+40*sc*math.cos(ar)); hd=(el[0]+38*sc*math.sin(ar+1.4),el[1]+38*sc*math.cos(ar+1.4)*-0.6)
        d.line([sh,el,hd],fill=col,width=int(w*sc*0.9),joint='curve')
def meter(d,x,y,h,v,col,lab=None,f=None):
    d.rounded_rectangle((x,y,x+70,y+h),30,fill=(30,26,40),outline=(200,200,210),width=4)
    hh=(h-16)*cl(v); d.rounded_rectangle((x+8,y+h-8-hh,x+62,y+h-8),24,fill=col)
    if lab: txt(d,(x+35,y+h+45),lab,f or AN(44),(240,240,240))
