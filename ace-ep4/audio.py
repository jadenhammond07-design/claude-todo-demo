# Ep4 sound: sfx events + score cues -> numpy mix (voice on top, sfx/music ducked) -> mix.wav (-16 LUFS)
import json, subprocess, numpy as np, soundfile as sf, os
SFX=['/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5','/tmp/claude-0/lp4/hx']  # later dirs win (aggressive scare set)
E=[]
def a(t,s,db=0): E.append((max(0,t),s,db))
def scare(t,s="jumpscare",db=7): a(t-7.0,"tension_rise",2); a(t,s,db)
# cold open: night diner
a(0,"hum",-10); a(0.1,"heartbeat",-2); a(2.0,"drone_dark",-2); a(4.5,"duuu",2); a(8.5,"revswell",0); a(9.7,"static",-10)
scare(12.51,"jumpscare",8); a(12.53,"screech_sting",6); a(12.6,"braam_screech",3); a(13.56,"boom",7); a(13.6,"glitch3",0)
a(17.9,"subdrop",0)
# day 6: Jordan at the wall
a(25.1,"whoosh",-4); a(25.2,"drone",-12); a(39.0,"tick",-12); a(46.7,"creak",-2); a(46.8,"revswell",0); a(48.0,"duuu",4); a(54.2,"screech_s",-2); a(55.1,"subdrop",3); a(57.0,"heartbeat",-2)
# birch lane
a(61.7,"whoosh",-2); a(61.8,"wind",-6); a(61.7,"run",-2); a(65.5,"creak",2); a(65.6,"duuu",3); a(72.8,"tick",-12); a(90.0,"duuu",4); a(92.0,"tick",-4); a(93.0,"tick",-4); a(93.4,"subdrop",2)
a(98.2,"drone_dark",-6); a(113.0,"buzz",-6); a(115.0,"duuu",3)
# the text
a(119.4,"whoosh",-4); a(119.5,"hum",-14); a(126.9,"notify",0); a(127.0,"duuu",4); a(132.0,"subdrop",3)
# night diner
a(135.5,"ding",-2); a(135.6,"creak",-2); a(136.0,"drone_dark",-4); a(143.0,"revswell",-2); a(148.8,"duuu",3); a(148.9,"static",-12); a(153.0,"knock",-4); a(153.5,"knock",-4); a(154.1,"knock",-3)
a(156.1,"glitch3",-2); a(156.3,"duuu",5); a(161.4,"subdrop",3); a(165.0,"static",-6); a(165.1,"tick",-2); a(167.0,"heartbeat",0); a(172.0,"heartbeat",1); a(177.0,"heartbeat",2)
a(182.4,"tick",0); a(182.45,"boom",2)
scare(186.5,"jumpscare2",8); a(186.55,"bulbpop",4); a(186.6,"screech_sting",6); a(186.7,"_scream_person",-2); a(187.0,"powerdown",3); a(187.4,"boom",6)
a(188.0,"breath",2); a(192.3,"drone_dark",-2); a(197.5,"duuu",5); a(199.4,"buzz",-4); a(199.5,"hum",-12); a(207.9,"duuu",4); a(208.0,"rumble",-2); a(212.4,"braam_screech",0)
# the other booth
a(216.5,"subdrop",2); a(216.6,"drone_dark",-4); a(224.9,"drone",-12); a(236.9,"heartbeat",0); a(241.4,"revswell",2)
scare(243.45,"jumpscare",7); a(243.5,"wind",3); a(243.5,"_impact_suck",4); a(243.8,"bulbpop",2); a(244.6,"glitch3",2); a(245.0,"boom",5)
a(245.5,"breath",0); a(248.7,"revswell",2); a(249.0,"screech_sting",3); a(250.0,"evillaugh2",-8); a(258.1,"woodsteps",-6); a(258.7,"woodsteps",-6); a(259.3,"woodsteps",-6); a(260.0,"ding",-2); a(260.1,"doorslam",0)
# day 7
a(266.3,"whoosh",-4); a(266.4,"officeamb",-16); a(277.6,"duuu",3); a(279.9,"subdrop",3); a(281.9,"drone_dark",-4)
# night 7: the window
a(286.2,"hum",-10); a(286.3,"tick",-4); a(287.3,"tick",-4); [a(288.22+x,"knock",0) for x in (0.1,0.45,0.8)]; a(288.3,"drone_dark",-2); a(292.85,"knock",2)
scare(293.6,"braam_screech",6); a(294.6,"jumpscare2",6); a(294.65,"powerdown",4); a(294.7,"boom",7); a(294.75,"screech_sting",3)
a(297.0,"drone_dark",-6)
C=[]
def q(s,e,m,db=0): C.append({"s":s,"e":e,"m":m,"db":db})
q(0,8.5,"dread",-2); q(8.5,12.5,"riser",-1); q(12.5,18,"dread",-2); q(18,25,"eerie",-6); q(25,46.6,"dread",-6); q(46.6,61.7,"pulse",-4)
q(61.7,72.8,"pulse",-5); q(72.8,119.4,"eerie",-7); q(119.4,135.5,"dread",-5); q(135.5,165,"pulse",-4); q(165,186.5,"riser",-3); q(186.5,216.5,"dread",-2)
q(216.5,238,"sad",-8); q(238,243.4,"riser",-2); q(243.4,260,"dread",-2); q(260,266.3,"sad",-8); q(266.3,286.2,"eerie",-7); q(286.2,293.6,"riser",-1); q(293.6,310,"dread",-3)
for t in (12.5,186.5,243.4,293.6): q(t,t+2.2,"stab",-4)
T=json.load(open('timeline.json')); DUR=T['dur']+0.5; SR=48000
C=[dict(c,e=min(c['e'],DUR-0.5)) for c in C if c['s']<DUR-1]; json.dump(C,open('cues.json','w'))
subprocess.run(['python3','/home/user/claude-todo-demo/tools/score.py','cues.json',str(DUR),'score.wav'],check=True)
def load(p):
    tmp='_t.wav'; subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-ac','1','-ar',str(SR),tmp],check=True); x,_=sf.read(tmp,dtype='float64'); os.remove(tmp); return x
N=int(DUR*SR); v=np.zeros(N); x=load('voice.wav'); v[:min(N,len(x))]=x[:N]
sx=np.zeros(N); cache={}
for t,s,db in E:
    p=next((d+'/'+s+'.wav' for d in SFX[::-1] if os.path.exists(d+'/'+s+'.wav')),None)
    if not p: print('missing',s); continue
    if s not in cache: y=cache[s]=load(p); cache[s]=y/ (np.abs(y).max()+1e-9)*0.7
    y=cache[s]; i=int(t*SR); y=y[:max(0,N-i)]; sx[i:i+len(y)]+=y*10**((db-9)/20)
m=np.zeros(N); y=load('score.wav'); m[:min(N,len(y))]=y[:N]
# voice envelope for ducking
env=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,'same')); act=np.clip(env/0.03,0,1)
k=np.ones(4800)/4800; act=np.convolve(act,k,'same')
mix=v*1.0+sx*(1-0.55*act)+m*0.55*(1-0.5*act)
sf.write('premix.wav',mix/np.abs(mix).max()*0.9,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i','premix.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95','-ar','48000','-ac','2','mix.wav'],check=True)
os.remove('premix.wav'); print(len(E),'sfx',len(C),'cues dur',DUR)
