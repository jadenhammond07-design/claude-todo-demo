P=/tmp/claude-0/pack/Stick3D-Pack; L=$P/02-videos/shutdown-ep3; mkdir -p $L/sec && cd $L && /root/.tts-venv/bin/python - <<'E'
import re, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("/root/.tts-models/kokoro-v1.0.onnx","/root/.tts-models/voices-v1.0.bin"); sr=24000
VO={"N":("am_michael",0.95),"NOVA":("af_heart",0.9),"NOVA2":("af_heart",0.88),"NOVA3":("af_heart",0.86),"VIC":("bm_george",0.9),"ELI":("am_puck",0.95),"LEO":("af_sky",1.0),"RAO":("af_sarah",0.95)}
s=open('/home/user/claude-todo-demo/shutdown-ep3-SCRIPT.txt').read()
parts=re.split(r'=+\nPART \d+: ([^\n]+)\n=+\n', s)[1:]
names=["00_hook","01_day269","02_day280","03_day291","04_day302","05_day315","06_day322","07_day330","08_end"]
assert len(parts)//2==len(names),len(parts)//2
spk={}
for i in range(0,len(parts),2):
    b=names[i//2]; body=parts[i+1].strip(); open(f'sec/{b}.src','w').write(body)
    toks=re.split(r'(<v \w+>|</v>|<break time="[0-9.]+s" />)', body); voice="N"; out=[]; words=[]
    for tk in toks:
        if not tk: continue
        m=re.match(r'<v (\w+)>',tk)
        if m: voice=m.group(1); continue
        if tk=='</v>': voice="N"; continue
        m=re.match(r'<break time="([0-9.]+)s" />',tk)
        if m: out.append(np.zeros(int(sr*float(m.group(1))*0.9),dtype=np.float32)); continue
        tk=re.sub(r'\s+',' ',tk).strip()
        if not tk: continue
        words+=[(w,voice) for w in tk.split()]
        say=tk.replace('NOVA','Nova'); sents=[x for x in re.split(r'(?<=[.!?"])\s+(?=[A-Z"])', say) if x.strip()]
        vn,sp=VO[voice]
        for j,x in enumerate(sents):
            n=len(x.split()); a,_=k.create(x,voice=vn,speed=sp if n>4 else sp-0.03,lang="en-gb" if voice=="VIC" else "en-us"); a=a.astype(np.float32)
            nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-240):nz[-1]+480]; a=a/max(1e-6,np.max(np.abs(a)))*0.9; out.append(a)
            if j<len(sents)-1: out.append(np.zeros(int(sr*(0.45 if n<=4 else 0.32)),dtype=np.float32))
    out.append(np.zeros(int(sr*0.5),dtype=np.float32))
    w=np.concatenate(out); w=w/np.max(np.abs(w))*0.95; sf.write(f"sec/{b}_raw.wav",w,sr)
    open(f'sec/{b}.txt','w').write(' '.join(x for x,_ in words)); spk[b]=[v for _,v in words]; print(b, round(len(w)/sr,1), flush=True)
json.dump(spk,open('speakers.json','w'))
E
for f in sec/*_raw.wav; do b=$(basename $f _raw.wav); ffmpeg -nostdin -y -v error -i $f -af "loudnorm=I=-15:TP=-1.5" -ar 24000 sec/$b.wav; rm $f; done
python3 -c "
import json;d=json.load(open('/tmp/claude-0/spB.json'))
d.update({'lullaby':'lulla by','o\'clock':'oclock','Self':'self','vacuum':'vacuum','streetlight':'street light','unplugs':'un plugs','Rao':'rao','Rao.':'rao','Rao,':'rao','pajamas':'pajamas','dashboard':'dash board','doorbell':'door bell','doorbells':'door bells','Doorbells.':'door bells','Fridges.':'fridges','warehouses':'ware houses','who\'s':'whos','Who\'s':'whos','it\'s':'its','grid.':'grid'})
json.dump(d,open('/tmp/claude-0/spC.json','w'))"
cd sec && for f in *.txt; do b=${f%.txt}; mkdir -p al_$b && cp $f al_$b/script.txt && cp /tmp/claude-0/spC.json al_$b/spoken.json; python3 -I $P/tools/voice/align.py $b.wav al_$b/script.txt al_$b/words.json 2>&1 | tail -1 | cut -c1-160 | sed "s/^/$b: /"; done