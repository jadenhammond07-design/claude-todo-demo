import cv2,numpy as np,math
F=960/math.tan(math.radians(35)); OFF=416
H,W=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def view(front,left,a_deg,z):
    a=math.radians(a_deg)
    rx=(xx-960)/(F*z); ry=(yy-540)/(F*z)
    dx=rx*math.cos(a)-math.sin(a); dz=rx*math.sin(a)+math.cos(a)
    useL=(-dx>dz)
    with np.errstate(divide='ignore',invalid='ignore'):
        fu=F*dx/dz+960+OFF; fv=F*ry/dz+540
        lu=F*dz/(-dx)+960+OFF; lv=F*ry/(-dx)+540
    mx=np.where(useL,-1,fu).astype(np.float32); my=np.where(useL,-1,fv).astype(np.float32)
    A=cv2.remap(front,np.nan_to_num(mx,nan=-1),np.nan_to_num(my,nan=-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    mx2=np.where(useL,lu,-1).astype(np.float32); my2=np.where(useL,lv,-1).astype(np.float32)
    B=cv2.remap(left,np.nan_to_num(mx2,nan=-1),np.nan_to_num(my2,nan=-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return np.where(useL[...,None],B,A)
if __name__=='__main__':
    f=cv2.imread('tf/0240.jpg'); l=cv2.imread('tl/0450.jpg')
    out=[cv2.resize(view(f,l,a,1.0),(640,360)) for a in (0,25,45,65,80,90)]
    cv2.imwrite('turntest.jpg',np.vstack([np.hstack(out[:3]),np.hstack(out[3:])]))
