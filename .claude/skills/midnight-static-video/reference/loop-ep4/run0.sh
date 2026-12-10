P=/tmp/claude-0/pack/Stick3D-Pack; L=/tmp/claude-0/lp4/v; mkdir -p $L/sec && cd $L && rm -rf sec/* && /root/.tts-venv/bin/python - <<'E'
import re, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import subprocess
R={"ETHAN":1.1,"OTHER":1.1,"THINGE":1.1,"ETHANX":1.1,"OTHERX":1.1,"LILYX":1.34,"LILY":1.34,"MAYA":1.1}
def younger(a,r):
    sf.write("/tmp/claude-0/vt/c_in.wav",a,24000)
    subprocess.run(["ffmpeg","-y","-v","error","-i","/tmp/claude-0/vt/c_in.wav","-af",f"asetrate={int(24000*r)},aresample=24000:resampler=soxr","/tmp/claude-0/vt/c_out.wav"],check=True)
    return sf.read("/tmp/claude-0/vt/c_out.wav",dtype="float32")[0]
k=Kokoro("/root/.tts-models/kokoro-v1.0.onnx","/root/.tts-models/voices-v1.0.bin"); sr=24000
VO={"N":("am_michael",0.95),"ETHAN":("am_echo",1.0),"MOM":("af_bella",0.95),"LILY":("af_jessica",1.0),"MAYA":("af_aoede",1.0),"THING":("am_onyx",0.7),"TV":("am_fenrir",1.0),"MAN":("am_liam",1.0),"DRIVER":("am_adam",0.95),"OTHER":("am_echo",0.92),"THINGE":("am_echo",0.85),"ETHANX":("am_echo",1.12),"OTHERX":("am_echo",1.15),"LILYX":("af_jessica",1.1),"TEACHER":("af_sarah",0.95)}
s=open('/home/user/claude-todo-demo/loop-ep4-SCRIPT.txt').read()
parts=re.split(r'=+\nPART \d+: ([^\n]+)\n=+\n', s)[1:]
names=["00_bench","01_table","02_mirror","03_night","04_page","05_invis","06_busy","07_run","08_room","09_hall","10_1159","11_wed"]
assert len(parts)//2==len(names),len(parts)//2
spk={}
for i in range(0,len(parts),2):
    b=names[i//2]; body=parts[i+1].strip()
    toks=re.split(r'(<v \w+>|</v>|<break time="[0-9.]+s" />)', body); voice="N"; out=[]; out2=[]; words=[]
    for tk in toks:
        if not tk: continue
        m=re.match(r'<v (\w+)>',tk)
        if m: voice=m.group(1); continue
        if tk=='</v>': voice="N"; continue
        m=re.match(r'<break time="([0-9.]+)s" />',tk)
        if m: z=np.zeros(int(sr*float(m.group(1))*(1.6 if voice=="THING" else 0.85)),dtype=np.float32); out.append(z); out2.append(z); continue
        tk=re.sub(r'\s+',' ',tk).strip()
        if not tk: continue
        words+=[(w,voice) for w in tk.split()]
        say=tk.replace('déjà vu','day zhah voo'); sents=[x for x in re.split(r'(?<=[.!?"])\s+(?=[A-Z"])', say) if x.strip()]
        vn,sp=VO[voice]
        for j,x in enumerate(sents):
            n=len(x.split()); r=R.get(voice,1.0); a,_=k.create(x,voice=vn,speed=(sp if n>4 else sp-0.03)/r,lang="en-us"); a=a.astype(np.float32)
            if r!=1.0: a=younger(a,r)
            nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+480]; a=a/max(1e-6,np.max(np.abs(a)))*0.9; raw=a
            if voice.endswith("X"):
                sf.write("/tmp/claude-0/vt/x_in.wav",a,24000); up=(1.14+0.08*min(j,4)) if voice=="OTHERX" else 1.10+0.05*min(j,3); vib=",vibrato=f=6.5:d=0.22" if voice=="OTHERX" else ""
                subprocess.run(["ffmpeg","-y","-v","error","-i","/tmp/claude-0/vt/x_in.wav","-af",f"rubberband=pitch={up}:formant=preserved,highpass=f=110,equalizer=f=2600:t=q:w=1.2:g=7,equalizer=f=300:t=q:w=1:g=-3,acompressor=threshold=0.08:ratio=6:attack=3:release=60:makeup=3,asoftclip=type=tanh:param=1.6,tremolo=f=8:d=0.12"+vib,"/tmp/claude-0/vt/x_out.wav"],check=True)
                p=sf.read("/tmp/claude-0/vt/x_out.wav",dtype="float32")[0]; p=p[:len(raw)] if len(p)>=len(raw) else np.pad(p,(0,len(raw)-len(p))); a=p/max(1e-6,np.max(np.abs(p)))*0.95
            out.append(a); out2.append(raw)
            if j<len(sents)-1: z=np.zeros(int(sr*(0.45 if n<=4 else 0.32)),dtype=np.float32); out.append(z); out2.append(z)
    z=np.zeros(int(sr*0.5),dtype=np.float32); out.append(z); out2.append(z)
    w=np.concatenate(out); w=w/np.max(np.abs(w))*0.95; sf.write(f"sec/{b}_raw.wav",w,sr)
    w2=np.concatenate(out2); w2=w2/np.max(np.abs(w2))*0.95; sf.write(f"sec/{b}_al.wav",w2,sr); assert len(w)==len(w2)
    open(f'sec/{b}.txt','w').write(' '.join(x for x,_ in words)); spk[b]=[v for _,v in words]; print(b, round(len(w)/sr,1), flush=True)
json.dump(spk,open('speakers.json','w'))
E
for f in sec/*_raw.wav; do b=$(basename $f _raw.wav); ffmpeg -nostdin -y -v error -i $f -af "loudnorm=I=-15:TP=-1.5:linear=true" -ar 24000 sec/$b.wav; rm $f; done

cd sec && for f in *.txt; do b=${f%.txt}; mkdir -p al_$b && cp $f al_$b/script.txt && cp /tmp/claude-0/lp4/spE.json al_$b/spoken.json; python3 -I $P/tools/voice/align.py ${b}_al.wav al_$b/script.txt al_$b/words.json 2>&1 | tail -1 | cut -c1-200 | sed "s/^/$b: /"; done
