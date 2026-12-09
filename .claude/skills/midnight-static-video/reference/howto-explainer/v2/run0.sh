P=/tmp/claude-0/pack/Stick3D-Pack; L=/tmp/claude-0/hx2/v; cd $L && rm -rf sec/* && /root/.tts-venv/bin/python - <<'F'
import re, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("/root/.tts-models/kokoro-v1.0.onnx","/root/.tts-models/voices-v1.0.bin"); sr=24000
s=open('/home/user/claude-todo-demo/howto-SCRIPT.txt').read()
parts=re.split(r'=+\nPART \d+: ([^\n]+)\n=+\n', s)[1:]
names=["00_hook","01_money","02_tools","03_prompt","04_ideas","05_chars","06_voices","07_sound","08_bugs","09_pack","10_memory","11_outro"]
assert len(parts)//2==len(names)
spk={}
for i in range(0,len(parts),2):
    b=names[i//2]; body=parts[i+1].strip(); out=[]; words=[]
    for tk in re.split(r'(<break time="[0-9.]+s" />)', body):
        m=re.match(r'<break time="([0-9.]+)s" />',tk)
        if m: out.append(np.zeros(int(sr*float(m.group(1))*0.9),dtype=np.float32)); continue
        tk=re.sub(r'\s+',' ',tk).strip()
        if not tk: continue
        words+=tk.split()
        say=tk.replace('summed-up','summed up').replace('TikTok','Tick Tock').replace('PM','P.M.')
        sents=[x for x in re.split(r'(?<=[.!?"])\s+(?=[A-Z"])', say) if x.strip()]
        for j,x in enumerate(sents):
            n=len(x.split()); a,_=k.create(x,voice="am_puck",speed=1.1 if n>4 else 1.04,lang="en-us"); a=a.astype(np.float32)
            nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+480]; a=a/max(1e-6,np.max(np.abs(a)))*0.9; out.append(a)
            if j<len(sents)-1: out.append(np.zeros(int(sr*(0.22 if n<=4 else 0.16)),dtype=np.float32))
    out.append(np.zeros(int(sr*0.25),dtype=np.float32))
    w=np.concatenate(out); w=w/np.max(np.abs(w))*0.95; sf.write(f"sec/{b}_raw.wav",w,sr)
    open(f'sec/{b}.txt','w').write(' '.join(words)); spk[b]=["N"]*len(words); print(b, round(len(w)/sr,1), flush=True)
json.dump(spk,open('speakers.json','w'))
F
for f in sec/*_raw.wav; do b=$(basename $f _raw.wav); ffmpeg -nostdin -y -v error -i $f -af "loudnorm=I=-15:TP=-1.5" -ar 24000 sec/$b.wav; rm $f; done
cd sec && for f in *.txt; do b=${f%.txt}; mkdir -p al_$b && cp $f al_$b/script.txt && cp /tmp/claude-0/hx2/spX.json al_$b/spoken.json; python3 -I $P/tools/voice/align.py $b.wav al_$b/script.txt al_$b/words.json 2>&1 | tail -1 | cut -c1-200 | sed "s/^/$b: /"; done
