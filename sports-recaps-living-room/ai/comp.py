import cv2,numpy as np,json,sys
A=float(sys.argv[1]) if len(sys.argv)>1 else 1.25
only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
quads={int(k):np.array(v,np.float32) for k,v in json.load(open('quads.json')).items()}
REF=111; q0=quads[REF]
HP=900; WP=int(HP*A)
rect=np.array([[0,0],[WP,0],[WP,HP],[0,HP]],np.float32)
P2I0=cv2.getPerspectiveTransform(rect,q0)        # plane -> ref image
I2P0=np.linalg.inv(P2I0)
# claw in plane coords
im0=cv2.imread('src/%04d.jpg'%(REF+1)).astype(int)
red0=(im0[:,:,2]>110)&(im0[:,:,1]<90)&(im0[:,:,0]<90)&(im0[:,:,2]-im0[:,:,1]>60)
ys,xs=np.nonzero(red0); pp=cv2.perspectiveTransform(np.stack([xs,ys],1)[None].astype(np.float32),I2P0)[0]
uc=(pp[:,0].min()+pp[:,0].max())/2; vc=(pp[:,1].min()+pp[:,1].max())/2; hc=pp[:,1].max()-pp[:,1].min()
print('claw plane',uc,vc,hc,WP)
logo=cv2.imread('/home/user/claude-todo-demo/sports-recaps-intro/logo_cut.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
D=hc*0.98
# plane layer supersampled
L=np.zeros((HP,WP,4),np.float32)
lg=cv2.resize(logo,(int(D),int(D)),interpolation=cv2.INTER_AREA)
x0=int(uc-D/2); y0=int(vc-D/2)
# soft red glow behind logo
yy,xx=np.mgrid[0:HP,0:WP]; rr=np.hypot(xx-uc,yy-vc)/(D/2)
glow=np.clip(1-(rr-0.9)/0.6,0,1)**2*0.35
L[...,2]=glow*0.55; L[...,3]=glow
sx0,sy0=max(0,-x0),max(0,-y0); X0,Y0=max(0,x0),max(0,y0)
h=min(lg.shape[0]-sy0,HP-Y0); w=min(lg.shape[1]-sx0,WP-X0)
a=lg[sy0:sy0+h,sx0:sx0+w,3:4]
reg=L[Y0:Y0+h,X0:X0+w]
reg[...,:3]=lg[sy0:sy0+h,sx0:sx0+w,:3]*a+reg[...,:3]*(1-a)
reg[...,3:4]=a+reg[...,3:4]*(1-a)
big=[[-0.4*WP,-0.15*HP],[1.05*WP,-0.15*HP],[1.05*WP,1.15*HP],[-0.4*WP,1.15*HP]]
big=np.array(big,np.float32)
import os; os.makedirs('out',exist_ok=True)
for k in range(243):
    if only and k not in only: continue
    im=cv2.imread('src/%04d.jpg'%(k+1))
    if k in quads and k>=97:
        H=cv2.getPerspectiveTransform(q0,quads[k])@P2I0   # plane->frame k
        hh,ww=im.shape[:2]
        reg=np.zeros((hh,ww),np.uint8)
        cv2.fillPoly(reg,[cv2.perspectiveTransform(big[None],H)[0].astype(np.int32)],255)
        i=im.astype(int); r,g,b=i[:,:,2],i[:,:,1],i[:,:,0]; mx=i.max(2)
        red=((r>70)&(r-g>35)&(r-b>30)).astype(np.uint8)
        red=cv2.dilate(red,np.ones((7,7),np.uint8))&(reg>0)
        blk=((mx<45)&(np.abs(r-b)<16)&(reg>0)).astype(np.uint8)
        scr=cv2.morphologyEx(red|blk,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
        scr=cv2.morphologyEx(scr,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        # remove claw: inpaint red
        if red.any():
            small=cv2.resize(im,(ww//2,hh//2)); rm=cv2.resize(red*255,(ww//2,hh//2))
            fill=cv2.inpaint(small,(rm>0).astype(np.uint8),5,cv2.INPAINT_TELEA)
            fill=cv2.resize(fill,(ww,hh))
            fill=cv2.GaussianBlur(fill,(0,0),3)
            m=cv2.GaussianBlur(red.astype(np.float32),(0,0),1.5)[...,None]
            im=(fill*m+im*(1-m)).astype(np.uint8)
        lay=cv2.warpPerspective(L,H,(ww,hh),flags=cv2.INTER_LINEAR)
        lay=cv2.GaussianBlur(lay,(0,0),0.7)
        sm=cv2.GaussianBlur(scr.astype(np.float32),(0,0),1.2)
        al=(lay[...,3]*sm)[...,None]
        col=lay[...,:3]*255*1.05
        im=np.clip(col*al+im*(1-al),0,255).astype(np.uint8)
    cv2.imwrite('out/%04d.jpg'%(k+1),im,[cv2.IMWRITE_JPEG_QUALITY,95])
