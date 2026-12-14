import numpy as np, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS,DUR=1920,1080,30,10.0
N=int(FPS*DUR); os.makedirs('f3',exist_ok=True); random.seed(5); np.random.seed(5)
LOGO=Image.open('logo_cut.png').convert('RGBA')
# --- shards for the shatter-assemble transition
LA=np.array(LOGO); lh,lw=LA.shape[:2]
K=46; seeds=np.stack([np.random.rand(K)*lw,np.random.rand(K)*lh],1)
gy,gx=np.mgrid[0:lh,0:lw]
lab=np.argmin((gx[...,None]-seeds[:,0])**2+(gy[...,None]-seeds[:,1])**2,axis=2)
SH=[]
for k in range(K):
    m=(lab==k)&(LA[...,3]>0)
    if m.sum()<50: continue
    ys,xs=np.where(m); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    pc=LA[y0:y1,x0:x1].copy(); pc[...,3]=np.where(m[y0:y1,x0:x1],pc[...,3],0)
    ang=random.uniform(0,2*math.pi); dist=random.uniform(900,1600)
    SH.append(dict(img=Image.fromarray(pc),cx=(x0+x1)/2-lw/2,cy=(y0+y1)/2-lh/2,dx=math.cos(ang)*dist,dy=math.sin(ang)*dist,rot=random.uniform(-540,540),d=random.uniform(0,0.35)))
RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
SLAM=5.6; LOGO_IN=4.4
WORDS=[(1.6,3.0,"NFL"),(3.2,4.4,"NBA")]
HITS=[1.6,3.2]
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3

# faint dark smoke only
sm=np.random.rand(20,36); smoke=Image.fromarray((sm*255).astype(np.uint8)).resize((W*2,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(70))
smoke=np.array(smoke).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W]
rad=np.sqrt(((xx-W/2)/(W*0.55))**2+((yy-H/2)/(H*0.55))**2)
VIG=np.clip(1-rad**2*0.9,0,1)[...,None]
SPOT=np.exp(-(rad*1.6)**2)[...,None]  # soft center light

def metal_text(s,size):
    f=RU(size); d=ImageDraw.Draw(Image.new('L',(1,1))); bb=d.textbbox((0,0),s,font=f)
    w,h=bb[2]-bb[0]+60,bb[3]-bb[1]+60
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((30-bb[0],30-bb[1]),s,font=f,fill=255)
    # silver gradient fill
    g=np.linspace(0,1,h)[:,None]
    col=np.where(g<0.5,235-g*120,175+(g-0.5)*140)  # bright top, dip, lift
    rgb=np.stack([col,col,col*1.04],2).repeat(w,1).clip(0,255).astype(np.uint8)
    img=Image.fromarray(rgb).convert('RGBA'); img.putalpha(m)
    # thin dark edge
    edge=m.filter(ImageFilter.MaxFilter(7))
    out=Image.new('RGBA',(w,h),(10,10,14,0)); out.putalpha(edge)
    out.alpha_composite(img); return out
WL={s:metal_text(s,260) for _,_,s in WORDS}

def paste_c(base,layer,cx,cy,scale=1.0,alpha=1.0):
    if scale<=0.01 or alpha<=0: return
    l=layer.resize((max(1,int(layer.width*scale)),max(1,int(layer.height*scale))),Image.LANCZOS)
    if alpha<1: l.putalpha(l.getchannel('A').point(lambda v:int(v*alpha)))
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))

FR=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(N)
for fi in FR:
    t=fi/FPS
    sh=0
    for b in HITS:
        if 0<=t-b<0.2: sh=max(sh,10*(1-(t-b)/0.2))
    if 0<=t-SLAM<0.5: sh=max(sh,26*(1-(t-SLAM)/0.5))
    ox,oy=random.uniform(-sh,sh),random.uniform(-sh,sh)
    off=int((t*40)%W)
    base=smoke[:,off:off+W,None]*np.array([22,22,28],np.float32)
    glow=0.0
    if t>SLAM: glow=0.55+0.1*math.sin(t*4)
    base=base+SPOT*np.array([60,8,10],np.float32)*glow
    img=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert('RGBA')
    # words
    for st,en,s in WORDS:
        if st<=t<en:
            k=(t-st)/0.14; sc=1.35-0.35*eo(k)
            sc*=1+0.05*(t-st)  # slow drift in
            fade=min(1,(en-t)/0.15)
            paste_c(img,WL[s],W/2+ox,H/2+oy,sc,fade)
    # logo
    if t>=LOGO_IN:
        if t<SLAM:
            for p in SH:
                k=(t-LOGO_IN-p['d'])/(SLAM-LOGO_IN-p['d'])
                if k<=0: continue
                e=1-(1-k)**3; r=(1-e)
                pi=p['img'].rotate(p['rot']*r,resample=Image.BICUBIC,expand=True)
                if k<0.3: pi.putalpha(pi.getchannel('A').point(lambda v,a=k/0.3:int(v*a)))
                cx=W/2+p['cx']+p['dx']*r+ox; cy=H/2+p['cy']+p['dy']*r+oy
                img.alpha_composite(pi,(int(cx-pi.width/2),int(cy-pi.height/2)))
            al=0; sc=1
        else: sc=(1.1-0.1*eo((t-SLAM)/0.35))*(1+0.04*(t-SLAM)/(DUR-SLAM)); al=1
        if al==0: lg=None
        else: lg=LOGO
        if lg is not None and 6.8<=t<7.7:
            k=(t-6.8)/0.9; sx=int(-300+k*(LOGO.width+600))
            band=Image.new('L',LOGO.size,0); ImageDraw.Draw(band).polygon([(sx,0),(sx+110,0),(sx-90,LOGO.height),(sx-200,LOGO.height)],fill=160)
            band=ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(18)),LOGO.getchannel('A'))
            wl=Image.new('RGBA',LOGO.size,(255,255,255,0)); wl.putalpha(band); lg=LOGO.copy(); lg.alpha_composite(wl)
        if lg is not None: paste_c(img,lg,W/2+ox,H/2+oy,sc,al)
    # subtle shockwave ring at slam
    if 0<=t-SLAM<0.7:
        k=(t-SLAM)/0.7; R=380+k*1100; L=Image.new('RGBA',(W,H),(0,0,0,0))
        ImageDraw.Draw(L).ellipse((W/2-R,H/2-R,W/2+R,H/2+R),outline=(255,255,255,int(120*(1-k))),width=6)
        img.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))
    arr=np.array(img.convert('RGB')).astype(np.float32)*VIG
    fl=0
    for b in HITS:
        if 0<=t-b<0.06: fl=max(fl,0.25)
    if 0<=t-SLAM<0.22: fl=max(fl,0.9*(1-(t-SLAM)/0.22))
    if fl: arr=arr*(1-fl)+255*fl
    arr+=np.random.normal(0,5,(H,W,1))
    if t<0.5: arr*=t/0.5
    if t>DUR-0.6: arr*=max(0,(DUR-t)/0.6)
    arr=np.clip(arr,0,255).astype(np.uint8); arr[:96]=0; arr[-96:]=0
    Image.fromarray(arr).save('f3/%04d.jpg'%fi,quality=92)
print('DONE')
