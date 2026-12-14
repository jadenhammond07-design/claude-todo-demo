import cv2,numpy as np,json
N=243; REF=112
quad=np.array(json.load(open('refquad.json')),np.float32)
G=[cv2.cvtColor(cv2.imread('src/%04d.jpg'%(i+1)),cv2.COLOR_BGR2GRAY) for i in range(N)]
# note: src files are 1-based; frame index i -> src/%04d (i+1). REF=112 used src/0112 -> idx 111
REF=111
Hs={REF:np.eye(3)}
def run(step):
    H=np.eye(3); i=REF
    while 0<=i+step<N:
        j=i+step
        qi=cv2.perspectiveTransform(quad[None],H@np.eye(3) if False else Hs[i])[0]
        mask=np.zeros_like(G[i]); 
        c=qi.mean(0); qd=(qi-c)*1.15+c
        cv2.fillPoly(mask,[qd.astype(np.int32)],255)
        p=cv2.goodFeaturesToTrack(G[i],600,0.01,6,mask=mask)
        if p is None or len(p)<12: break
        p2,stt,_=cv2.calcOpticalFlowPyrLK(G[i],G[j],p,None,winSize=(31,31),maxLevel=4)
        ok=stt.ravel()==1
        if ok.sum()<12: break
        h,inl=cv2.findHomography(p[ok],p2[ok],cv2.RANSAC,2.0)
        Hs[j]=h@Hs[i]; i=j
run(1); run(-1)
out={k:cv2.perspectiveTransform(quad[None],v)[0].tolist() for k,v in Hs.items()}
json.dump(out,open('quads.json','w'))
print(min(out),max(out))
for k in [101,111,140,170,200,242]:
    if k in out:
        im=cv2.imread('src/%04d.jpg'%(k+1)); cv2.polylines(im,[np.array(out[k],np.int32)],True,(0,255,0),3)
        cv2.imwrite('sh/t_%03d.jpg'%k,cv2.resize(im,(448,256)))
