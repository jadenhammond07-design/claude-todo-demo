import cv2,glob,subprocess,numpy as np,math
from turn import view
def ss(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def eout(u): u=min(1,max(0,u)); return 1-(1-u)**3
fe=sorted(glob.glob('../intro/fe2/*.jpg'))
ff=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','vid2.mp4','-y'],stdin=subprocess.PIPE)
N=630; prev_a=0
for i in range(N):
    t=i/60
    if 180<=i<492:
        z=1.0+0.08*eout((t-3.0)/3.0)
        a=0.0
        if t>=6.4:
            u=ss((t-6.4)/1.8); a=90*u; z=lerp=z+(1.0-z)*u
        f=cv2.imread('ff/%04d.jpg'%i)
        l=cv2.imread('fl/%04d.jpg'%i) if i>=384 else f
        img=view(f,l,a,z)
        sp=abs(a-prev_a); prev_a=a
        if sp>0.05:
            k=int(sp*9)|1
            img=cv2.blur(img,(k,1))
    else:
        img=cv2.imread('s2/%04d.jpg'%i)
    d=max(0,(i-(N-20))/19)
    if d>0: img=(img*(1-d)**1.5).astype(np.uint8)
    ff.stdin.write(img.tobytes())
for j,p in enumerate(fe):
    e=cv2.imread(p)
    if j<18: e=(e*((j/18)**1.3)).astype(np.uint8)
    ff.stdin.write(e.tobytes())
ff.stdin.close(); ff.wait()
