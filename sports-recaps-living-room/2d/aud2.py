import subprocess
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
REC='/root/.claude/uploads/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/67949126-ScreenRecording_12-13-2026_18-40-32_1.mp4'
MUS='/home/user/claude-todo-demo/sports-recaps-intro/music-samples/29-hbcu-band-real-B.mp3'
E=10.5; D=16.5
ev=[('hum',0.0,0.25),('lock',0.55,0.8),('creak',0.95,0.75),('bigwhoosh',2.25,0.7),('woodsteps',3.0,0.3),('whoosh',6.5,0.45),('click',8.3,0.8),('beamon',8.35,0.35),('bigwhoosh',9.6,0.9),
    ('impact',E,0.55),('boom',E,0.35),
    ('popin',E+0.55,0.8),('popin2',E+0.7,0.8),
    ('click',E+1.75,1.0),('camclick',E+1.75,0.6),('ding2',E+1.78,0.7),('popin2',E+1.8,0.6),
    ('click',E+2.65,1.0),('camclick',E+2.65,0.6),('ding',E+2.68,0.7),('notify',E+2.75,0.6),
    ('whoosh',E+3.7,0.8)]
inp=['-i',REC,'-i',MUS,'-i',MUS]; fl=[]
fl.append("[0:a]atrim=1.35:8.2,asetpts=PTS-STARTPTS,aresample=48000,acompressor=threshold=-24dB:ratio=4:makeup=8,highpass=f=280,lowpass=f=3000,aecho=0.85:0.6:35|55|80:0.3|0.22|0.15,aecho=1.0:0.5:220:0.22,afade=t=out:st=6.2:d=0.6,adelay=3000|3000,apad,atrim=0:%s,volume=1.0[vo]"%D)
fl.append("[1:a]aresample=48000,atrim=0:10[m1];[2:a]aresample=48000,atrim=2:10,asetpts=PTS-STARTPTS[m2];[m1][m2]acrossfade=d=0.5[mm];[mm]atrim=0:%s,afade=t=in:d=0.4,afade=t=out:st=15.0:d=1.5,volume=0.62[mus]"%D)
labs=[]
for j,(n,t,v) in enumerate(ev):
    inp+=['-i',S+n+'.wav']; k=j+3
    fl.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%s,adelay=%d|%d[s%d]"%(k,v,int(t*1000),int(t*1000),j)); labs.append('[s%d]'%j)
fl.append("%samix=inputs=%d:normalize=0,atrim=0:%s[sfx]"%(''.join(labs),len(labs),D))
fl.append("[vo]aformat=channel_layouts=stereo,asplit[v][sc];[mus]aformat=channel_layouts=stereo[mu];[mu][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=300[md]")
fl.append("[md][v][sfx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95,atrim=0:%s[out]"%D)
subprocess.run(['ffmpeg','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','mix2.wav','-y'],check=True)
