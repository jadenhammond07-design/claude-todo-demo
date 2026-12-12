import os,subprocess,time
N=14570;B=600
while True:
    left=0
    for b in range(0,N,B):
        out=f'seg/{b:05d}.mp4'
        if os.path.exists(out): continue
        left+=1
        fr=[f'fr/{f:05d}.jpg' for f in range(b,min(b+B,N))]
        if not all(os.path.exists(x) and os.path.getsize(x)>0 for x in fr): continue
        time.sleep(2)
        r=subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-start_number',str(b),'-i','fr/%05d.jpg','-frames:v',str(len(fr)),'-vf','hqdn3d=8:6:12:12','-c:v','libx264','-preset','veryfast','-crf','22','-maxrate','5M','-bufsize','10M','-pix_fmt','yuv420p',out+'.tmp.mp4'])
        if r.returncode==0:
            os.rename(out+'.tmp.mp4',out)
            for x in fr: open(x,'w').close()
            print('packed',b,flush=True)
    if left==0: print('PACKDONE',flush=True); break
    time.sleep(20)
