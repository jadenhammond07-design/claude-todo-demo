# anime compositor core: sprites, effects, painted backgrounds, race camera shots
import numpy as np, json, math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageOps
from functools import lru_cache
import race as RC
W,H=1920,1080; FPS=30
SPR=os.environ.get('SPR','/tmp/claude-0/-home-user-claude-todo-demo/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/scratchpad/t3/sprA')
META=json.load(open(SPR+'/meta.json'))
AX,AY=400,684; NAT=316.6   # sprite anchor (ground under body) and native px per meter
OR=(255,106,0); CR=(232,40,60)
@lru_cache(None)
def F(n,s): return ImageFont.truetype(f'/root/.fonts/{n}.ttf',s)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def eo(t): t=cl(t); return 1-(1-t)**3
def eio(t): t=cl(t); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def eob(t): t=cl(t); c=1.7; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def lerp(a,b,t): return a+(b-a)*t
def hsh(n): s=math.sin(n*127.1+311.7)*43758.5453; return s-math.floor(s)
def mix(c1,c2,t): return tuple(int(lerp(a,b,t)) for a,b in zip(c1,c2))
# ---------------- sprites ----------------
@lru_cache(maxsize=400)
def spr_img(cw,name): return Image.open(f'{SPR}/{cw}/{name}.png').convert('RGBA')
@lru_cache(maxsize=900)
def spr_sc(cw,name,q,flip,tint):
    im=spr_img(cw,name); sc=q/200
    im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.BILINEAR)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if tint:
        r,g,b,k=tint; a=im.getchannel('A'); col=Image.new('RGB',im.size,(r,g,b))
        rgb=Image.blend(im.convert('RGB'),col,k/100); im=rgb.convert('RGBA'); im.putalpha(a)
    return im
def put(cv,cw,name,x,y,sc,flip=False,tint=None,alpha=1.,ghost=0,gdx=0):
    """paste sprite so its ground anchor lands on (x,y); returns head (x,y) on screen"""
    if name not in META: return (x,y-1.7*NAT*sc)
    m=META[name]; im=spr_sc(cw,name,max(1,int(round(sc*200))),flip,tint)
    axc=(AX-m[0])*sc; ayc=(AY-m[1])*sc
    if flip: axc=im.width-axc
    px,py=int(x-axc),int(y-ayc)
    for g in range(ghost,0,-1):
        gi=im.copy(); a=gi.getchannel('A').point(lambda v,k=.28/g:int(v*k)); gi.putalpha(a)
        cv.paste(gi,(int(px-gdx*g),py),gi)
    if alpha<.999:
        im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*alpha)))
    cv.paste(im,(px,py),im)
    hx=m[2]*sc; hx=im.width-hx if flip else hx
    return (px+hx,py+m[3]*sc)
def runname(view,ph,drive=False):
    return f'drive_{view}_{int(ph*12)%12:02d}' if drive else f'run_{view}_{int(ph*16)%16:02d}'
# ---------------- effects ----------------
def speedlines(cv,t,amt=1.,col=(255,255,255),y0=0,y1=H,n=40,seed=0,dirx=1,alpha=180):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); f=int(t*FPS)+seed*1000
    for i in range(int(n*amt)):
        y=y0+hsh(f*7.1+i*3.3)*(y1-y0); ln=200+hsh(f*1.3+i)*900; x=hsh(f*2.7+i*5.1)*(W+ln)-ln
        d.line([(x,y),(x+ln,y)],fill=int(alpha*(.4+.6*hsh(i+f))),width=1+int(hsh(i*9+f)*3))
    cv.paste(Image.new('RGB',(W,H),col),(0,0),L)
@lru_cache(64)
def _focus(seed,n,r0,cx,cy):
    L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    for i in range(n):
        a=hsh(seed*31+i*1.7)*2*math.pi; w=.004+hsh(seed+i*2.3)*.012; r=r0*(.85+hsh(i*7+seed)*.6)
        R=2400; d.polygon([(cx+math.cos(a)*r,cy+math.sin(a)*r),(cx+math.cos(a-w)*R,cy+math.sin(a-w)*R),(cx+math.cos(a+w)*R,cy+math.sin(a+w)*R)],fill=255)
    return L
def focus(cv,t,col=(0,0,0),r0=380,cx=W//2,cy=H//2,n=110,alpha=1.,rate=12):
    L=_focus(int(t*rate)%6,n,r0,cx,cy)
    if alpha<1: L=L.point(lambda v:int(v*alpha))
    cv.paste(Image.new('RGB',(W,H),col),(0,0),L)
def flash(cv,a,col=(255,255,255)):
    if a<=0: return cv
    return Image.blend(cv,Image.new('RGB',(W,H),col),cl(a))
def impact(cv,inv=True):
    g=ImageOps.grayscale(cv).point(lambda v:255 if v>90 else 0)
    if inv: g=ImageOps.invert(g)
    return g.convert('RGB')
@lru_cache(4)
def _vig(k):
    y,x=np.mgrid[0:H,0:W]; d=((x-W/2)/(W/2))**2*.75+((y-H/2)/(H/2))**2
    return Image.fromarray((np.clip(1-d*k*.55,0,1)*255).astype(np.uint8))
def vignette(cv,k=1.,col=(0,0,0)):
    return Image.composite(cv,Image.new('RGB',(W,H),col),_vig(round(k,1)))
def chroma(cv,px):
    if px<1: return cv
    r,g,b=cv.split(); return Image.merge('RGB',(ImageChops.offset(r,-int(px),0),g,ImageChops.offset(b,int(px),0)))
def shake(cv,t,amp,seed=0):
    if amp<.5: return cv
    f=int(t*FPS); dx=(hsh(f*3.1+seed)-.5)*2*amp; dy=(hsh(f*5.7+seed+1)-.5)*2*amp
    big=cv.resize((int(W*1.04),int(H*1.04)),Image.BILINEAR); ox=int(W*.02+dx); oy=int(H*.02+dy)
    return big.crop((ox,oy,ox+W,oy+H))
def zoomblur(cv,k=.04,n=2):
    out=cv
    for i in range(1,n+1):
        s=1+k*i; z=cv.resize((int(W*s),int(H*s)),Image.BILINEAR); ox=(z.width-W)//2; oy=(z.height-H)//2
        out=Image.blend(out,z.crop((ox,oy,ox+W,oy+H)),.5/(i+.6))
    return out
def zoom(cv,s,cx=W/2,cy=H/2):
    if abs(s-1)<.002: return cv
    w,h=W/s,H/s; x0=cl(cx-w/2,0,W-w); y0=cl(cy-h/2,0,H-h)
    return cv.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+w,y0+h))
@lru_cache(2)
def _grain(i):
    rng=np.random.default_rng(i); return Image.fromarray((rng.normal(128,22,(H//2,W//2))).clip(0,255).astype(np.uint8)).resize((W,H))
def grain(cv,t,a=.06):
    g=_grain(int(t*FPS)%2).convert('RGB'); return ImageChops.add(cv,ImageChops.subtract(g,Image.new('RGB',(W,H),(128,128,128))),1,0) if False else Image.blend(cv,ImageChops.overlay(cv,g),a*4)
def text(d,xy,s,font,fill=(255,255,255),anchor='mm',stroke=0,sf=(0,0,0)):
    d.text(xy,s,font=font,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=sf)
def tracked(cv,xy,s,font,fill,anchor='mm',stroke=6,sf=(10,8,12),rot=0,shadow=True):
    """bold anime title text with heavy stroke + drop shadow, optional rotation"""
    d0=ImageDraw.Draw(Image.new('L',(1,1))); bb=d0.textbbox((0,0),s,font=font,stroke_width=stroke)
    w,h=bb[2]-bb[0]+40,bb[3]-bb[1]+40; L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    if shadow: d.text((20-bb[0]+8,20-bb[1]+8),s,font=font,fill=(0,0,0,170),stroke_width=stroke,stroke_fill=(0,0,0,170))
    d.text((20-bb[0],20-bb[1]),s,font=font,fill=fill,stroke_width=stroke,stroke_fill=sf)
    if rot: L=L.rotate(rot,Image.BICUBIC,expand=True)
    x,y=xy; ax={'l':0,'m':.5,'r':1}[anchor[0]]; ay={'t':0,'m':.5,'b':1}[anchor[1]]
    cv.paste(L,(int(x-L.width*ax),int(y-L.height*ay)),L)
# ---------------- painted backgrounds ----------------
def grad(top,bot,h=H,w=W):
    a=np.linspace(0,1,h)[:,None,None]; g=np.array(top)[None,None]*(1-a)+np.array(bot)[None,None]*a
    return Image.fromarray(np.repeat(g,w,1).astype(np.uint8))
SKY={'day':((70,120,200),(250,190,140)),'dusk':((30,24,70),(255,120,60)),'night':((4,6,18),(30,36,70)),'gold':((60,70,140),(255,170,80))}
@lru_cache(8)
def crowd_strip(kind,w=4096,h=420,blur=0):
    rng=np.random.default_rng(7); im=Image.new('RGB',(w,h),(26,24,34) if kind!='day' else (60,58,70)); d=ImageDraw.Draw(im)
    rows=14
    for r in range(rows):
        y0=int(h*r/rows); d.rectangle([0,y0+int(h/rows)-6,w,y0+int(h/rows)],fill=(14,12,18))
        for i in range(260):
            x=rng.uniform(0,w); y=y0+rng.uniform(4,h/rows-10)
            c=rng.choice([0,1,2,3,4,5]); col=[(255,106,0),(232,232,232),(60,90,200),(200,40,60),(40,40,50),(150,110,80)][c]
            if kind=='night': col=tuple(int(v*.55) for v in col)
            rr=rng.uniform(5,9); d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=col); d.rectangle([x-rr*1.2,y+rr*.6,x+rr*1.2,y+rr*3],fill=tuple(int(v*.7) for v in col))
    if blur: im=im.resize((w//blur,h),Image.BILINEAR).resize((w,h),Image.BILINEAR)
    return im
@lru_cache(4)
def track_tile(night,blur):
    rng=np.random.default_rng(3); base=np.array((168,56,34) if not night else (110,40,30),np.float32)
    a=np.clip(base[None,None]+rng.normal(0,14,(96,2048,1)),0,255).astype(np.uint8)
    im=Image.fromarray(a)
    if blur: im=im.resize((2048//blur,96),Image.BILINEAR).resize((2048,96),Image.BILINEAR)
    return im
@lru_cache(4)
def ads_strip(night):
    im=Image.new('RGB',(3600,90),(12,12,16)); d=ImageDraw.Draw(im)
    for i in range(12):
        x=i*300; d.rectangle([x,0,x+294,86],fill=(16,16,20)); d.polygon([(x+16,70),(x+44,14),(x+58,14),(x+80,70),(x+66,70),(x+51,36),(x+32,70)],fill=OR)
        d.text((x+92,45),'SLIDER ACADEMY' if i%2==0 else 'COUNTY TRACK',font=F('Anton',28),fill=(240,240,240),anchor='lm')
    d.rectangle([0,84,3600,90],fill=OR); return im
class SideCam:
    """broadcast side tracking shot: camera on the infield, crowd behind the far lanes"""
    def __init__(s,K=2795,hor=380,camh=1.6,z0=8.0,kind='day'): s.K,s.hor,s.camh,s.z0,s.kind=K,hor,camh,z0,kind
    def z(s,lane): return s.z0+(lane-1)*1.22
    def y(s,z): return s.hor+s.camh*s.K/z
    def sx(s,d,z,camx): return W*.5+(d-camx)*s.K/z
    def draw(s,camx,vpx=0.):
        night=s.kind=='night'; cv=grad(*SKY[s.kind]).copy(); blur=3 if vpx<4 else 12 if vpx<20 else 40
        zs=26.; ys=int(s.y(zs)); top=max(-200,int(s.hor-260*s.K/2795))
        st=crowd_strip(s.kind,blur=blur); sh=ys-top; st=st.resize((int(st.width*sh/st.height),sh)) if abs(st.height-sh)>2 else st
        off=int(camx*s.K/zs)%st.width
        for k in range(-1,2): cv.paste(st,(k*st.width-off,top))
        ad=ads_strip(night); ah=int(.9*s.K/22); ad=ad.resize((int(ad.width*ah/90),ah)); ya=int(s.y(22))-ah
        if vpx>6: ad=ad.resize((max(1,ad.width//(2+int(vpx/6))),ah)).resize((ad.width,ah))
        off=int(camx*s.K/22)%ad.width
        for k in range(-1,3): cv.paste(ad,(k*ad.width-off,ya))
        d=ImageDraw.Draw(cv); yf=int(s.y(22)); d.rectangle([0,yf,W,int(s.y(s.z(8)+.61))],fill=(52,90,48) if not night else (20,34,24))
        tb=12 if vpx<4 else 30 if vpx<20 else 80; tile=track_tile(night,tb)
        edges=[s.z(8)+.61]+[s.z(l)+.61 for l in range(7,0,-1)]+[s.z(1)-.61,s.z0-3.2]
        for i in range(len(edges)-1):
            za,zb=edges[i],edges[i+1]; ya,yb=int(s.y(za)),min(H,int(s.y(zb)))
            if yb<=ya: continue
            t=tile.resize((tile.width,yb-ya)); off=int(camx*s.K/((za+zb)/2))%t.width
            for k in range(-1,2): cv.paste(t,(k*t.width-off,ya))
        for l in range(1,10):
            zb=s.z(l)-.61; yb=s.y(zb); d.line([(0,yb),(W,yb)],fill=(240,236,228),width=max(1,int(s.K/zb*.016)))
        return cv
    def line_at(s,cv,d,camx,col=(245,245,245),wm=.05):
        dr=ImageDraw.Draw(cv); za,zb=s.z(8)+.61,s.z(1)-.61
        pts=[(s.sx(d,za,camx),s.y(za)),(s.sx(d,zb,camx),s.y(zb)),(s.sx(d+wm,zb,camx),s.y(zb)),(s.sx(d+wm,za,camx),s.y(za))]
        if max(p[0] for p in pts)>-50 and min(p[0] for p in pts)<W+50: dr.polygon(pts,fill=col)
def race_side(r,t,camx,cam=None,ghost=0,hl='M',tint_far=False,kind=None,only=None,phase_mul=1.):
    """draw all runners of race r at race time t on a SideCam (returns canvas, heads dict)"""
    C=cam or SideCam(kind=kind or ('day' if r=='A' else 'night')); cv=C.draw(camx,vpx=ghost*8)
    if r=='F' or r=='A':
        for dd in (0,100): C.line_at(cv,dd,camx)
    heads={}
    for q in sorted(RC.RACES[r],key=lambda q:-q.lane):
        if only and q.name not in only: continue
        p=q.pos(t); z=C.z(q.lane); sc=C.K/z/NAT; x=C.sx(p,z,camx); y=C.y(z)
        if x<-400 or x>W+400: continue
        ph=(max(0,t-q.rt))*2.25*phase_mul+q.lane*.37; drv=p<14
        nm=runname('side',ph,drv)
        heads[q.name]=put(cv,q.cw,nm,x,y,sc,ghost=ghost if q.vel(t)>3 else 0,gdx=14*sc*ghost)
    return cv,heads,C
