import cv2,numpy as np,json
def scr(im):
    i=im.astype(int); r,g,b=i[:,:,2],i[:,:,1],i[:,:,0]; mx=i.max(2)
    red=(r>110)&(g<90)&(b<90)&(r-g>60)
    blk=(mx<40)&(np.abs(r-b)<14)
    return red,blk
REF=112
im=cv2.imread('src/%04d.jpg'%REF)
red,blk=scr(im)
m=(red|blk).astype(np.uint8); m[:, :118]=0; m[:, 700:]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m)
k=max(range(1,n),key=lambda j:(red&(lab==j)).sum())
pts=np.argwhere(lab==k)[:,::-1].astype(np.float32)
hull=cv2.convexHull(pts)
q=cv2.approxPolyDP(hull,0.02*cv2.arcLength(hull,True),True).reshape(-1,2)
print('approx',q)
# order corners: tl,tr,br,bl
s=q.sum(1); d=q[:,1]-q[:,0]
quad=np.array([q[np.argmin(s)],q[np.argmin(d)],q[np.argmax(s)],q[np.argmax(d)]],np.float32)
print('quad',quad)
json.dump(quad.tolist(),open('refquad.json','w'))
o=im.copy(); cv2.polylines(o,[quad.astype(np.int32)],True,(0,255,0),2); cv2.imwrite('sh/q.png',o[100:600,0:600])
