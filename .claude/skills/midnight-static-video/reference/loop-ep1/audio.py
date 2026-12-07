import json,re
B='/tmp/claude-0/lp1/'
d=json.load(open(B+'v/timeline.json')); ws=d['words']; TL=d['timeline']; DUR=d['duration']
norm=lambda x:re.sub(r'[^a-z0-9]','',x.lower())
def W(sec,ph,nth=0,end=False):
    ps=[norm(p) for p in ph.split() if norm(p)]; k=0
    for i,w in enumerate(ws):
        if w['sec']==sec and all(i+j<len(ws) and ws[i+j]['sec']==sec and norm(ws[i+j]['w'])==p for j,p in enumerate(ps)):
            if k==nth: return ws[i+len(ps)-1]['e'] if end else w['s']
            k+=1
    raise SystemExit(f"missing {sec} {ph}")
secs=[x for x in TL if 'sec' in x]
S=lambda s:[x for x in secs if x['sec']==s][0]['start']; E=lambda s:[x for x in secs if x['sec']==s][0]['end']
ev=[]
def a(t,n,db=0): ev.append({"t":round(max(0,t),3),"sfx":n,"db":db})
POV={0,5}
# --- automatic: soft transition on every cut (quiet in first-person scenes)
src=open('/tmp/claude-0/gw/engine/src/long/Lp1Beats.ts').read(); src=src[src.index('export const IMP'):]
k=0
for m in re.finditer(r'^\s*(B|CUT)\((?:BL\((\d+), "([^"]+)"(?:, (\d+))?\)|S0\((\d+)\))',src,re.M):
    kind,sec,ph,nth,s0=m.groups(); s=int(s0 or sec)
    t=S(s) if s0 else W(s,ph,int(nth or 0)); k+=1
    if s in POV: continue
    if kind=='CUT': a(t-0.12,["whoosh","popin","whoosh","bloop"][k%4],-7)
tc=[x for x in TL if 'card' in x][0]['start']
a(tc-0.4,"revwhoosh",-2); a(tc+0.1,"boom",0); a(tc+0.1,"subdrop",-4); a(tc+0.15,"glitch3",-6)
# --- sec0 cold open (first person)
a(0.0,"breath",-2); a(0.4,"heartbeat",-2); a(3.0,"heartbeat",-4)
a(W(0,"His body wont listen"),"breath",0)
t=W(0,"Something is standing in the corner"); a(t,"drone",-2); a(t+0.3,"creak",-6)
a(W(0,"Too tall"),"glitch2",-10); a(W(0,"Too thin"),"heartbeat",0)
a(W(0,"It lifts one long finger"),"revswell",-4)
t=W(0,"And points at him"); a(t,"subdrop",-2); a(t,"heartbeat",2)
t=W(0,"Not again"); a(t-0.5,"revswell",-2); a(t,"glitch2",-8); a(W(0,"again")+0.05,"boom",0); a(W(0,"again")+0.05,"subdrop",0)
# --- sec1 morning
t=W(1,"His alarm goes off at seven"); a(t,"alarm",-2); a(t+0.9,"beep",-4)
a(W(1,"He hits snooze"),"click",2); a(W(1,"Twice"),"alarm",-6); a(W(1,"Twice")+0.4,"click",2)
t=W(1,"Downstairs"); a(t-0.3,"stairs",-4); a(t+0.6,"fire",-8); a(t+1.5,"birds",-10)
a(W(1,"Morning sleepyhead")-0.3,"clang_s",-10)
a(W(1,"Lily is drawing"),"pencil",-2); a(W(1,"Ethan look"),"paper",-2)
a(W(1,"She holds up the drawing"),"paper",0); a(W(1,"Two stick figures"),"ding",-8)
a(W(1,"Ethan laughs"),"popin2",-6); t=W(1,"heads out the door"); a(t,"woodsteps",-4); a(t+0.8,"doorslam",-4)
# --- sec2 street
a(S(2),"birds",-6); a(S(2)+0.2,"woodsteps",-8)
a(W(2,"Sprinklers"),"water",-4); a(W(2,"A dog barking"),"bark",-2); a(W(2,"A dog barking")+1.4,"bark",-8)
a(W(2,"The same walk he takes")+0.4,"woodsteps",-8)
t=W(2,"Then Ethan stops"); a(t,"sink",-4); a(t+0.2,"heartbeat",-4)
t=W(2,"Someone is standing on the other side"); a(t,"revswell",-4); a(t+0.6,"drone",-6)
a(W(2,"Blue hoodie"),"popin",-6); a(W(2,"Gray backpack"),"popin",-6); a(W(2,"The same messy brown hair"),"popin2",-4)
t=W(2,"Its him"); a(t-0.2,"boom",0); a(t-0.2,"subdrop",-2); a(t,"glitch2",-10)
a(W(2,"The other Ethan isnt moving"),"heartbeat",-2); a(W(2,"staring at the ground"),"wind",-8)
t=W(2,"A truck rolls by"); a(t,"engine",0); a(t+0.9,"bigwhoosh",0); a(t+1.8,"engine",-6); tg=min(t+2.4,W(2,"When it passes")); a(tg-1.3,"revswell",-4); a(tg,"duuu",3)
t=W(2,"the sidewalk is empty"); a(t-0.1,"sink",0); a(t,"glitch2",-8); a(t+0.1,"subdrop",-2)
a(W(2,"Ethan looks up and down"),"wind",-6); a(W(2,"Nobody"),"heartbeat",-4)
a(W(2,"He tells himself"),"breath",-6)
t=W(2,"And he keeps walking"); a(t,"woodsteps",-4); a(t+1.0,"woodsteps",-4); a(W(2,"A little faster"),"run",-6)
# --- sec3 school
a(S(3),"crowd",-14); a(S(3)+0.4,"clang",-6); a(S(3)+1.6,"clang_s",-8)
a(W(3,"So did you ever figure it out"),"woodsteps",-10)
a(W(3,"What thing"),"popin",-6)
t=W(3,"You called me at midnight"); a(t,"revswell",-6); a(W(3,"You were freaking out"),"glitch2",-12)
a(W(3,"Ethan didnt call anyone"),"sink",-4)
t=W(3,"He checks his phone"); a(t,"click",0); a(t+0.3,"buzz",-8); a(W(3,"No calls"),"bloop",-2)
t=W(3,"At lunch"); a(t,"cityamb",-8); a(W(3,"walk into the corner store"),"ding",-4)
a(W(3,"Ethan takes one bite"),"lick",-2)
t=W(3,"The same man walks out"); a(t,"ding",-2); a(t+0.1,"glitch2",-8); a(W(3,"Already holding a bag"),"paper",-2)
t=W(3,"Three seconds later"); a(t,"tick",0); a(t+0.6,"tick",-2); a(t+1.2,"tick",-4)
t=W(3,"in sixth period"); [a(t+i*1.0,"tick",-4) for i in range(3)]
t=W(3,"the classroom clock stops"); a(t+0.3,"sink",0); a(t+0.3,"subdrop",-4)
a(W(3,"The second hand just hangs there"),"drone",-6); a(W(3,"Nobody else notices"),"heartbeat",-4)
t=W(3,"Then it starts ticking"); [a(t+i*1.0,"tick",-2) for i in range(4)]; a(t,"glitch2",-12)
a(W(3,"Sleep scientists say"),"levitate",-8); a(W(3,"Thats dj vu")-0.2,"revswell",-4)
a(W(3,"So is Ethan just tired"),"heartbeat",-4); a(W(3,"It can make us feel"),"glitch2",-14); a(W(3,"Tell me what you think"),"notify",-6)
# --- sec4 dinner + headphones
t=S(4); a(t,"clang_s",-10); a(t+0.8,"static",-14)
t=W(4,"A weatherman points at a map"); a(t,"static",-8); a(t+0.4,"popin",-6)
t=W(4,"Lily says it with him"); a(t,"revswell",-4); a(W(4,"At the exact same time"),"glitch2",-8)
a(W(4,"Lily How did you know"),"heartbeat",-4)
t=W(4,"He says it every night"); a(t+1.2,"subdrop",-4)
a(W(4,"Mom just keeps eating"),"clang_s",-8); a(W(4,"Like she didnt hear"),"drone",-6)
t=W(4,"That night Ethan finds"); a(t,"creak",-4); a(W(4,"on his pillow"),"sink",-2); a(W(4,"his house keys"),"rattle",-4)
a(W(4,"He left them in his backpack"),"heartbeat",-4); a(W(4,"His backpack is still zipped"),"rattle",-2)
a(W(4,"Lily Were you in my room"),"woodsteps",-8)
t=W(4,"You came in twice"); a(t,"revswell",-2); a(t+0.6,"boom",-2); a(t+0.6,"glitch2",-8)
a(W(4,"He turns off the light"),"click",4); a(W(4,"He turns off the light")+0.2,"sink",-2)
t=W(4,"says eleven fifty eight"); a(t,"tick",-2); a(t+0.9,"tick",-4); a(t+1.8,"tick",-6)
# --- sec5 the figure (first person)
a(S(5)-1.0,"crickets",-12); a(S(5)+0.3,"breath",0)
t=W(5,"He cant move his arms"); a(t,"heartbeat",0); a(t+1.6,"heartbeat",0)
a(W(5,"He tries to yell"),"breath",2); a(W(5,"Nothing comes out"),"sink",-2)
a(W(5,"This has a name"),"drone",-8); a(W(5,"Sleep paralysis"),"notify",-8)
a(W(5,"They see someone in the room"),"revswell",-2); a(W(5,"About eight out"),"heartbeat",-6); a(W(5,"Your mind wakes up"),"breath",-6)
t=W(5,"The clock still says"); a(t,"tick",-2); a(W(5,"eleven fifty nine"),"glitch2",-10)
t=W(5,"the dark is shaped wrong"); a(t,"drone",-2); a(t,"creak",-6)
t=W(5,"Something is standing there"); a(t,"subdrop",-2); a(t+0.3,"heartbeat",2)
a(W(5,"Tall enough"),"creak",-4); a(W(5,"against the ceiling"),"glitch2",-12)
a(W(5,"Arms that hang"),"breath",-2)
t=W(5,"No face"); a(t,"boom",-2); a(t,"glitch3",-12)
a(W(5,"It doesnt come closer"),"heartbeat",0)
t=W(5,"It slowly lifts one arm"); a(t,"revswell",-4); a(t+0.4,"creak",-6)
t=W(5,"the bedroom door"); a(t,"creak",0); a(t+0.6,"wind",-8)
t=W(5,"And points at Ethan"); a(t-0.1,"boom",2); a(t-0.1,"subdrop",0); a(t,"heartbeat",4)
a(W(5,"It shakes its head"),"breath",-4); a(W(5,"Like its sad"),"drone",-4)
t=W(5,"Not again"); a(t-0.6,"revswell",0); a(t,"glitch2",-8); a(W(5,"again")+0.05,"boom",2); a(W(5,"again")+0.05,"subdrop",0)
t=W(5,"Ethan blinks"); a(t+0.2,"sink",0); a(t+0.55,"glitch3",-8)
a(W(5,"The corner is empty"),"breath",-4)
# --- sec6 morning again
t=S(6); a(t,"alarm",-2); a(t+0.9,"beep",-4); a(t+0.2,"glitch2",-10)
a(W(6,"Sunlight"),"popin",-6); a(W(6,"Birds"),"birds",-2); a(W(6,"The smell of pancakes"),"fire",-8)
a(W(6,"Just a bad dream"),"breath",-6)
a(W(6,"Morning sleepyhead")-0.3,"clang_s",-10); a(W(6,"Morning sleepyhead"),"glitch2",-12)
t=W(6,"On the walk to school"); a(t,"woodsteps",-6); a(t+0.3,"birds",-10)
t=W(6,"his phone buzzes"); a(t,"buzz",2); a(t+0.1,"notify",-2)
a(W(6,"No words"),"popin",-6); t=W(6,"Just a photo"); a(t,"camclick",0)
t=W(6,"Its Ethan walking down"); a(t,"bloop",-4); a(W(6,"Taken from behind"),"heartbeat",-2)
t=W(6,"stands the other Ethan"); a(t,"revswell",-2); a(t+0.6,"subdrop",-2)
a(W(6,"This time he isnt looking"),"heartbeat",0)
t=W(6,"straight at the camera"); a(t-1.3,"revswell",-2); a(t,"duuu",4); a(t,"boom",-2); a(t,"glitch3",-8); a(t,"subdrop",-2)
# --- sec7 ending
a(S(7),"drone",-6); a(W(7,"Tell me in the comments"),"notify",-6)
a(W(7,"And subscribe"),"popin2",-4)
t=W(7,"Ethan is going to remember"); a(t,"revswell",-2); a(W(7,"remember",end=True)+0.1,"boom",2); a(W(7,"remember",end=True)+0.1,"glitch2",-8)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
# --- score
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
q(0,E(0)+0.5,"dread",-1)
q(S(1)-0.5,W(1,"Ethan laughs")+3,"warm",-7)
q(S(2)-0.5,W(2,"Then Ethan stops"),"warm",-9); q(W(2,"Then Ethan stops"),W(2,"A truck rolls by"),"eerie",-3)
q(W(2,"A truck rolls by")-1.2,W(2,"A truck rolls by")+0.2,"riser",-4); q(W(2,"the sidewalk is empty"),E(2)+1,"dread",-4)
q(S(3)-0.5,W(3,"At lunch"),"eerie",-6); q(W(3,"At lunch"),W(3,"Sleep scientists say"),"pulse",-4); q(W(3,"Sleep scientists say"),E(3)+1,"eerie",-5)
q(S(4)-0.5,W(4,"Lily says it with him"),"warm",-8); q(W(4,"Lily says it with him"),W(4,"That night Ethan finds"),"eerie",-4)
q(W(4,"That night Ethan finds"),E(4)+1,"dread",-4)
q(S(5)-1.5,W(5,"It slowly lifts one arm"),"dread",-1); q(W(5,"It slowly lifts one arm"),W(5,"Ethan blinks"),"pulse",-2); q(W(5,"Ethan blinks"),E(5)+1,"sad",-6)
q(S(6)-0.5,W(6,"On the walk to school"),"warm",-8); q(W(6,"On the walk to school"),W(6,"straight at the camera"),"eerie",-3)
q(W(6,"straight at the camera"),E(6)+1,"dread",-2); q(S(7)-0.5,DUR,"eerie",-4)
for ph in [(0,"again"),(2,"Its him"),(3,"the classroom clock stops"),(4,"You came in twice"),(5,"And points at Ethan"),(5,"again")]: q(W(*ph),W(*ph)+2.2,"stab",-3)
json.dump(C,open(B+'cues.json','w'))
gaps=[b['t']-x['t'] for x,b in zip(ev,ev[1:])]
print(len(ev),"sfx",len(C),"cues  max gap",round(max(gaps),1),"  avg every",round(DUR/len(ev),2),"s")
