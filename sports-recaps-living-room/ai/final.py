import cv2,numpy as np,json,subprocess
quads={int(k):np.array(v,np.float32) for k,v in json.load(open('quads.json')).items()}
q0=quads[111]; HP=900; WP=1008
rect=np.array([[0,0],[WP,0],[WP,HP],[0,HP]],np.float32)
P2I0=cv2.getPerspectiveTransform(rect,q0)
H=cv2.getPerspectiveTransform(q0,quads[242])@P2I0
uc,vc,D=336.0994,465.8002,701.8317*0.98
pts=np.array([[[uc,vc],[uc,vc-D/2],[uc,vc+D/2]]],np.float32)
p=cv2.perspectiveTransform(pts,H)[0]*(1920/1344); p[:,1]-=8.5
cx,cy=p[0]; dia=np.linalg.norm(p[2]-p[1])
print('logo last',cx,cy,dia)
TX,TY,TD=960,430,680*0.78
s_end=TD/dia
cap=cv2.VideoCapture('ai60.mp4'); A=[]
while True:
    ok,f=cap.read()
    if not ok: break
    A.append(f)
n=len(A); T=50
fe=sorted(__import__('glob').glob('../intro/fe/*.jpg'))
ff=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','vid.mp4','-y'],stdin=subprocess.PIPE)
for i,f in enumerate(A):
    k=i-(n-T)
    if k>=0:
        u=k/(T-1); uu=u*u*u
        s_=1+1.9*uu
        ox=cx+(960-cx)*min(1,u*1.4); oy=cy+(540-cy)*min(1,u*1.4)
        M=np.array([[s_,0,ox-s_*cx],[0,s_,oy-s_*cy]],np.float32)
        f=cv2.warpAffine(f,M,(1920,1080),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        if uu>0.05:
            prev=f
        d=max(0,(k-(T-22))/21)
        f=(f*(1-d)**1.5).astype(np.uint8)
    ff.stdin.write(f.tobytes())
for j,p_ in enumerate(fe):
    e=cv2.imread(p_)
    if j<18: e=(e*((j/18)**1.3)).astype(np.uint8)
    ff.stdin.write(e.tobytes())
ff.stdin.close(); ff.wait()
print('frames',n+len(fe)-1)
