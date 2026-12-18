# generic sound for the 3D debate Shorts: music2 (half-time on the 2nd-last part + tail), whoosh+hit per part, slam hits from big.json, pops per line
import json,subprocess
T=json.load(open('tl.json')); D=T['dur']; s=[e for e in T['tl'] if 'text' in e]; BIG=json.load(open('big.json'))
order=[];[order.append(e['part']) for e in s if e['part'] not in order]; hp=[e for e in s if e['part']==order[-2]]
win=f"{hp[0]['t0']-0.05:.2f}-{hp[-1]['t1']:.2f},{D-1.2:.2f}-{D:.2f}"
subprocess.run(['python3','../../sprint-engine/music2.py','music.wav',str(D),win],check=True)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
ev=[('whoosh',0.0,0.4),('impact',0.1,0.6),('boom',0.1,0.3)]
P0={}
for e in s: P0.setdefault(e['part'],e['t0'])
for p,tp in P0.items():
    if tp>0.5: ev+=[('bigwhoosh',tp-0.18,0.55),('impact',tp,0.6)]
for tp in BIG: ev+=[('impact',tp,0.75),('boom',tp,0.35)]
prev=None
for e in s:
    if e['part']!=prev: prev=e['part']; continue
    ev.append(('popin2' if len(ev)%2 else 'popin',e['t0'],0.4))
last=s[-1]['t0']; ev+=[('ding',last+0.1,0.45)]
inp=[];fl=[];lab=[]
for j,(n,t,v) in enumerate(ev):
    t=max(0,t); inp+=['-i',S+n+'.wav']; fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{j}]"); lab.append(f"[s{j}]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,atrim=0:{D}[o]")
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[o]','sfx.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 f"[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{D},asplit[v][sc];[1:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[o]",
 '-map','[o]','-ar','48000','mix.wav'],check=True)
