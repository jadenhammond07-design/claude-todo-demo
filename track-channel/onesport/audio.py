import json,subprocess
T=json.load(open('tl.json')); D=T['dur']
cards=[e['t'] for e in T['tl'] if 'card' in e]
s=[e for e in T['tl'] if 'text' in e]
def sx(p,i): return [e for e in s if e['part']==p][i]['t0']
win=",".join(f"{c-0.05:.2f}-{c+0.75:.2f}" for c in cards)+f",{D-1.6:.2f}-{D:.2f}"
subprocess.run(['python3','../sprint-engine/music2.py','music.wav',str(D),win],check=True)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
ev=[]
ev+=[('whoosh',0.1,0.4),('impact',0.3,0.5)]
h1=sx('HOOK',1)
for i in range(3): ev.append(('popin2',h1+i*0.22,0.5))
ev+=[('boom',h1+0.9,0.55),('impact',h1+0.9,0.4)]
for c in cards: ev+=[('bigwhoosh',c-0.05,0.6),('impact',c+0.25,0.7),('ding2',c+0.3,0.35)]
for p in ['SPEED','POWER','SPRING','ENDURE','SKILL']: ev+=[('notify',sx(p,1),0.4),('riser',sx(p,1)-0.4,0.0)]
ev+=[('revswell',sx('SPEED',3)-0.2,0.4),('whoosh',sx('SPEED',3)+1.2,0.5)]
ev+=[('whoosh',sx('POWER',2),0.45),('boom',sx('POWER',3),0.7),('impact',sx('POWER',3),0.5)]
ev+=[('whoosh',sx('SPRING',2),0.4),('popin',sx('SPRING',3),0.5),('impact',sx('SPRING',4),0.4)]
ev+=[('heartbeat',sx('ENDURE',2),0.35),('impact',sx('ENDURE',4),0.7),('glitchfx',sx('ENDURE',4),0.3)]
ev+=[('stamp',sx('SKILL',2)+0.8,0.5),('tension_rise',sx('SKILL',3),0.25),('impact',sx('SKILL',4),0.55)]
for i in range(1,4): ev.append(('popin',sx('PROOF',i),0.5))
for i in range(3): ev.append(('stamp',sx('PROOF',4)+i*0.12,0.45))
ev+=[('boom',sx('PROOF',5),0.6),('chime',sx('PROOF',5)+0.1,0.4)]
ev+=[('stamp',sx('OUTRO',0)-0.4,0.45),('stamp',sx('OUTRO',1)+0.35,0.45),('tick',sx('OUTRO',2),0.5),('popin2',sx('OUTRO',3),0.5),('popin',sx('OUTRO',5),0.6),('ding',sx('OUTRO',5)+0.1,0.4)]
ev=[e for e in ev if e[2]>0]
inp=[];fl=[];lab=[]
for j,(n,t,v) in enumerate(ev):
    inp+=['-i',S+n+'.wav']; fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{j}]"); lab.append(f"[s{j}]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,atrim=0:{D}[o]")
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[o]','sfx.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 f"[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{D},asplit[v][sc];[1:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[o]",
 '-map','[o]','-ar','48000','mix.wav'],check=True)
