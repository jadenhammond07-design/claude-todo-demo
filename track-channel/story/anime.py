# cel-shade + outline + recolor the 3D sprinter sprites into anime colorways
import numpy as np, os, sys, json
from PIL import Image, ImageFilter
from multiprocessing import Pool
SRC=sys.argv[1]; DST=sys.argv[2]
CW={'M':((22,22,30),(255,106,0),(141,92,60),(18,14,12)),
    'D':((176,20,42),(245,245,245),(88,56,40),(12,9,8)),
    'R1':((30,70,190),(255,210,40),(205,155,115),(70,45,25)),
    'R2':((20,130,70),(240,240,240),(118,78,52),(14,10,8)),
    'R3':((105,40,160),(255,190,60),(172,118,82),(30,20,14)),
    'R4':((228,228,232),(30,90,220),(212,168,128),(120,80,40)),
    'R5':((0,135,150),(25,25,25),(98,64,44),(10,8,8)),
    'R6':((84,86,98),(230,40,40),(150,100,70),(20,15,12)),
    'CO':((34,40,66),(245,245,245),(118,78,54),(172,172,178),(44,54,92)),
    'H1':((34,36,48),(200,40,60),(205,158,118),(80,50,30),(112,114,124)),
    'H2':((40,40,60),(245,245,245),(96,62,44),(12,10,10),(170,40,52)),
    'H3':((30,30,34),(255,200,40),(160,110,76),(14,10,10),(40,110,72))}
def hue(r,g,b):
    mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b); d=mx-mn+1e-6
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    return h,mx,(mx-mn)/(mx+1e-6)
def q3(t,lv=(.3,.62),out=(.58,.82,1.0)):
    return np.where(t<lv[0],out[0],np.where(t<lv[1],out[1],out[2]))
def proc(args):
    fn,cw=args; out=f'{DST}/{cw}/{fn}'
    if os.path.exists(out): return
    im=np.asarray(Image.open(f'{SRC}/{fn}').convert('RGBA')).astype(np.float32)/255
    r,g,b,a=im[...,0],im[...,1],im[...,2],im[...,3]
    h,V,S=hue(r,g,b); L=.3*r+.59*g+.11*b
    sm=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255
    Vs=sm(V); Ls=sm(L)
    hair=(h>200)&(h<265)&(S>.45)&(V>.05)
    acc=(S>.5)&((h<48)|(h>345))&(V>.28)&~hair
    wht=(S<.16)&(V>.86)
    kit=(V<.17)&~hair&~acc
    skin=~(hair|acc|wht|kit)
    suit=None
    cs=[np.array(c,np.float32)/255 for c in CW[cw]]; kc,ac,sc,hc=cs[:4]
    if len(cs)>4:
        ys,xs=np.nonzero(hair)
        if len(xs):
            yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]; cx,cy=xs.mean(),ys.mean()+20
            headm=((xx-cx)**2+(yy-cy)**2)<56**2
            suit=skin&~headm; skin=skin&headm
    o=np.zeros(im.shape[:2]+(3,),np.float32)
    ts=q3(np.clip(Ls/.62,0,1.2)); ts=np.where(Ls>.74,1.1,ts)
    o[skin]=sc*ts[skin,None]
    tk=q3(np.clip(Vs/.15,0,1.5),(.4,.8),(.62,.84,1.0)); bright=kit.mean() if False else 0
    kcol=kc*tk[...,None]; kcol=np.where((Vs>.14)[...,None],np.minimum(1,kcol+.08),kcol)
    o[kit]=kcol[kit]
    th=q3(np.clip(V/1.0,0,1),(.35,.7),(.6,.85,1.15)); o[hair]=np.minimum(1,hc*th[hair,None]+np.array([.02,.02,.05])*(th[hair,None]>1))
    if suit is not None: o[suit]=cs[4]*ts[suit,None]
    ta=q3(np.clip(V/1.0,0,1),(.5,.8),(.7,.88,1.0)); o[acc]=ac*ta[acc,None]
    tw=q3(np.clip(V,0,1),(.85,.95),(.82,.92,1.0)); o[wht]=np.array([1,1,1.0])*tw[wht,None]
    al=(a>.45).astype(np.uint8)*255
    A=Image.fromarray(al); ol=np.asarray(A.filter(ImageFilter.MaxFilter(7))).astype(np.float32)/255
    ol=np.asarray(Image.fromarray((ol*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255
    base=np.zeros(im.shape,np.float32); base[...,:3]=np.array([.05,.035,.06]); base[...,3]=ol
    fa=np.clip((a-.2)/.5,0,1)[...,None]
    rgb=o*fa+base[...,:3]*(1-fa); A2=np.maximum(ol,fa[...,0])
    res=np.dstack([rgb,A2]); res=(np.clip(res,0,1)*255).astype(np.uint8)
    I=Image.fromarray(res,'RGBA'); bb=I.getbbox()
    I.crop(bb).save(out)
    ys,xs=np.nonzero(hair); hx,hy=(float(xs.mean())-bb[0],float(ys.min()*.5+ys.mean()*.5)-bb[1]) if len(xs) else (0,0)
    return fn,cw,[bb[0],bb[1],round(hx,1),round(hy,1)]
if __name__=='__main__':
    fns=sorted(f for f in os.listdir(SRC) if f.endswith('.png'))
    cws=sys.argv[3].split(',') if len(sys.argv)>3 else list(CW)
    for c in cws: os.makedirs(f'{DST}/{c}',exist_ok=True)
    meta=json.load(open(f'{DST}/meta.json')) if os.path.exists(f'{DST}/meta.json') else {}
    with Pool(4) as p:
        for r in p.imap_unordered(proc,[(f,c) for c in cws for f in fns]):
            if r: meta[r[0][:-4]]=r[2]
    json.dump(meta,open(f'{DST}/meta.json','w'))
