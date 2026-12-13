import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
U='/root/.claude/uploads/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/'
for name,f in [('puma','a594f008-image.jpg'),('adi','bbe987b1-image.webp'),('nike','8bc0cda9-image.jpg')]:
    im=Image.open(U+f).convert('RGB'); im=im.resize((im.width*3,im.height*3),Image.LANCZOS); a=np.asarray(im).astype(int)
    mn=a.min(2); sat=a.max(2)-mn
    bg=(mn>196)&(sat<24)
    lab,_=ndimage.label(bg); edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    fg=~np.isin(lab,list(edge)); fg=ndimage.binary_opening(fg,iterations=2)
    l2,n=ndimage.label(fg); sizes=ndimage.sum(fg,l2,range(1,n+1)); fg=np.isin(l2,[i+1 for i,s in enumerate(sizes) if s>400])
    if name!='nike': fg=ndimage.binary_fill_holes(fg)
    else:
        yy=np.arange(a.shape[0])[:,None]; fg&=~((sat<40)&(yy>int(a.shape[0]*272/450)))
        l2,n=ndimage.label(fg); sizes=ndimage.sum(fg,l2,range(1,n+1)); fg=np.isin(l2,[i+1 for i,s in enumerate(sizes) if s>400])
    fg=ndimage.binary_erosion(fg,iterations=2)
    alpha=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))
    o=im.convert('RGBA'); o.putalpha(alpha); o=o.crop(o.getbbox())
    o=o.resize((900,int(o.height*900/o.width)),Image.LANCZOS); o.save(f'shoes/{name}.png'); print(name,o.size)
S=Image.new('RGBA',(950,1100),(30,30,40,255)); y=20
for n in ['nike','adi','puma']:
    o=Image.open(f'shoes/{n}.png'); S.alpha_composite(o,(25,y)); y+=o.height+30
S.convert('RGB').save('shoes_prev.jpg')
