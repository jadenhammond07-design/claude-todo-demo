# generic Slider Academy Short sound: music2 (half-time at cards) + whoosh/hit per card + pops on key lines, voice on top
import json,subprocess
T=json.load(open('tl.json')); D=T['dur']
cards=[e['t'] for e in T['tl'] if 'card' in e]; s=[e for e in T['tl'] if 'text' in e]
win=",".join(f"{c-0.05:.2f}-{c+0.75:.2f}" for c in cards)+f",{D-1.6:.2f}-{D:.2f}"
_w=[e for e in s if e['part']=='WHY']; win=f"{_w[0]['t0']-0.05:.2f}-{_w[-1]['t1']:.2f},{D-1.2:.2f}-{D:.2f}"
subprocess.run(['python3','../../sprint-engine/music2.py','music.wav',str(D),win],check=True)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
ev=[('whoosh',0.1,0.4),('impact',0.3,0.5)]
for c in cards: ev+=[('riser',c-0.9,0.25),('bigwhoosh',c-0.05,0.6),('impact',c+0.25,0.7),('ding2',c+0.3,0.35)]
P0={}
for e in s: P0.setdefault(e['part'],e['t0'])
for p,tp in P0.items():
    if tp>0.5: ev+=[('bigwhoosh',tp-0.18,0.55),('impact',tp,0.6)]
ST=lambda p,i:[e for e in s if e['part']==p][i]['t0']
for tp in [ST('HOOK',1),ST('WHO',5),ST('WHY',1),ST('OUTRO',2),ST('HOW',2)+0.55,ST('GET',0)+2.6]: ev+=[('impact',tp,0.75),('boom',tp,0.35)]
for i in range(4): ev.append(('popin',ST('WHO',i),0.5))
prev=None
for e in s:
    if e['part']!=prev: prev=e['part']; continue
    ev.append(('popin2' if len(ev)%2 else 'popin',e['t0'],0.4))
last=[e for e in s if e['part']=='OUTRO'][-1]['t0']; ev+=[('ding',last+0.1,0.45),('boom',last,0.4)]
inp=[];fl=[];lab=[]
for j,(n,t,v) in enumerate(ev):
    inp+=['-i',S+n+'.wav']; fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{j}]"); lab.append(f"[s{j}]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,atrim=0:{D}[o]")
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[o]','sfx.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 f"[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{D},asplit[v][sc];[1:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[o]",
 '-map','[o]','-ar','48000','mix.wav'],check=True)
