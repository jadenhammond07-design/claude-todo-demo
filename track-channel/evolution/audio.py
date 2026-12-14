import json,subprocess
T=json.load(open('tl.json')); D=T['dur']
cards=[e['t'] for e in T['tl'] if 'card' in e]
sent=[e for e in T['tl'] if 'text' in e]; SC=json.load(open('scenes.json'))
win=",".join(f"{c-0.05:.2f}-{c+1.1:.2f}" for c in cards)+f",{D-2.0:.2f}-{D:.2f}"
subprocess.run(['python3','../sprint-engine/music2.py','music.wav',str(D),win],check=True)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
ev=[('impact',0.3,0.5),('whoosh',0.1,0.35)]
for c in cards: ev+=[('bigwhoosh',c-0.05,0.7),('impact',c+0.3,0.75),('boom',c+0.3,0.35)]
for e,s in zip(sent,SC):
    sc=s['scene']
    if not sc: continue
    t=e['t0']-0.15; k=sc['t']
    if any(abs(t-c-1.1)<0.6 for c in cards): continue
    ev.append(('whoosh',t-0.05,0.22))
    if k in ('stat','year'): ev.append(('impact',t+0.1,0.45))
    if k=='stat2': ev+=[('impact',t+0.2,0.4),('impact',t+1.1,0.4)]
    if k=='title': ev.append(('popin',t+0.05,0.35))
    if k=='list':
        n=len(sc['items'])
        for i in range(n): ev.append(('popin2',t+0.2+i*0.9*0+i*min(1,1),0.0))
    if k=='race': ev+=[('crowd',t,0.25),('beep',t+0.65,0.4)]
    if k=='speedo': ev.append(('revswell',t+0.1,0.4))
    if k=='icon' and sc['i'] in ('watch','clock'): ev.append(('tick',t+0.2,0.5))
    if k=='icon' and sc['i']=='camera': ev.append(('camclick',t+0.3,0.5))
    if k=='stat' and sc.get('strike'): ev.append(('stamp',t+1.0,0.6))
    if k=='phone': ev.append(('notify',t+0.3,0.35))
    if k=='bars': ev.append(('riser',t,0.3))
    if k=='follow': ev+=[('popin',t+2.6,0.6),('ding',t+2.7,0.4)]
ev=[x for x in ev if x[2]>0]
# mix in chunks (ffmpeg input limit) then combine
import os
parts=[]
for ci in range(0,len(ev),60):
    chunk=ev[ci:ci+60]; inp=[];fl=[];lab=[]
    for j,(n,t,v) in enumerate(chunk):
        inp+=['-i',S+n+'.wav']; ms=int(max(0,t)*1000)
        fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:6,volume={v},adelay={ms}|{ms}[s{j}]"); lab.append(f"[s{j}]")
    fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,apad,atrim=0:{D}[o]")
    fn=f'sfx{ci}.wav'; subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[o]',fn],check=True); parts.append(fn)
inp=sum([['-i',p] for p in parts],[])
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',''.join(f'[{i}:a]' for i in range(len(parts)))+f"amix=inputs={len(parts)}:normalize=0[o]",'-map','[o]','sfx.wav'],check=True)
for p in parts: os.remove(p)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 f"[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{D},asplit[v][sc];[1:a]volume=0.26[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[o]",
 '-map','[o]','-ar','48000','mix.wav'],check=True)
