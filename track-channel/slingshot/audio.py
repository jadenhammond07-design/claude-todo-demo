import json,subprocess
T=json.load(open('tl.json')); D=T['dur']
cards=[e['t'] for e in T['tl'] if 'card' in e]
s=[e for e in T['tl'] if 'text' in e]
def sx(p,i): return [e for e in s if e['part']==p][i]['t0']
win=",".join(f"{c-0.05:.2f}-{c+0.75:.2f}" for c in cards)+f",{D-1.6:.2f}-{D:.2f}"
subprocess.run(['python3','../sprint-engine/music2.py','music.wav',str(D),win],check=True)
S='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
ev=[]
ev+=[('whoosh',0.15,0.4),('impact',0.35,0.45)]
h1=sx('HOOK',1); ev+=[('revwhoosh',h1-0.6,0.5),('boom',h1,0.6),('impact',h1,0.5)]
for i in range(3): ev.append(('popin2' if i<2 else 'popin',sx('HOOK',2)+i*0.35,0.55))
for c in cards: ev+=[('revwhoosh',c-0.45,0.45),('whoosh',c,0.45),('impact',c+0.34,0.75),('bigwhoosh',c+0.3,0.45)]
ev+=[('pencil',sx('L1',2),0.5),('popin',sx('L1',4)-0.2,0.5),('popin',sx('L2',2)-0.2,0.5),('popin',sx('L3',2)-0.2,0.5)]
ev+=[('tension_rise',sx('L3',2)-2.0,0.35),('bigwhoosh',sx('L3',2),0.8),('boom',sx('L3',2)+0.05,0.55)]
O0=sx('OUTRO',0); ev+=[('popin2',O0-0.1,0.5),('popin',sx('OUTRO',1),0.6),('click',sx('OUTRO',1)+0.5,0.6),('ding',sx('OUTRO',1)+0.55,0.4)]
inp=[];fl=[];lab=[]
for j,(n,t,v) in enumerate(ev):
    inp+=['-i',S+n+'.wav']; fl.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}|{int(t*1000)}[s{j}]"); lab.append(f"[s{j}]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,atrim=0:{D}[o]")
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fl),'-map','[o]','sfx.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','voice.wav','-i','music.wav','-i','sfx.wav','-filter_complex',
 f"[0:a]aformat=channel_layouts=stereo,apad,atrim=0:{D},asplit[v][sc];[1:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[o]",
 '-map','[o]','-ar','48000','mix.wav'],check=True)
