import json,re
B='/tmp/claude-0/lp3/'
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
POV={0,7}
# --- automatic: soft transition on every cut (quiet in first-person scenes)
src=open('/tmp/claude-0/gw/engine/src/long/Lp3Beats.ts').read(); src=src[src.index('export const IMP'):]
k=0
for m in re.finditer(r'^\s*(B|CUT)\((?:BL\((\d+), "([^"]+)"(?:, (\d+))?\)|S0\((\d+)\))',src,re.M):
    kind,sec,ph,nth,s0=m.groups(); s=int(s0 or sec)
    t=S(s) if s0 else W(s,ph,int(nth or 0)); k+=1
    if s in POV: continue
    if kind=='CUT': a(t-0.12,["whoosh","popin","whoosh","bloop"][k%4],-7)
tc=[x for x in TL if 'card' in x][0]['start']
a(tc-0.4,"revwhoosh",-2); a(tc+0.1,"boom",0); a(tc+0.1,"subdrop",-4); a(tc+0.15,"glitch3",-6)


# --- sec0 cold open (first person, one finger)
a(0.0,"breath",-2); a(0.3,"heartbeat",0); a(2.2,"heartbeat",-2); a(0.5,"drone",-4)
t=W(0,"Last time it held"); a(t,"glitch2",-10); a(t,"static",-14)
t=W(0,"This time it holds"); a(t,"revswell",-4); a(W(0,"holds up one"),"creak",-6); a(W(0,"one"),"boom",-2); a(W(0,"one"),"subdrop",-2)
t=W(0,"Last one"); a(t-1.2,"revswell",-2); a(t,"duuu",3); a(t,"heartbeat",2); a(W(0,"one",1)+0.6,"glitch3",-8)
t=W(0,"And somewhere in the dark"); a(t,"creak",-2); a(t+0.6,"breath",-6)
t=W(0,"Dont stay awake"); a(t-0.6,"revswell",-2); a(t+1.2,"boom",0); a(t+1.2,"subdrop",0); a(t+1.25,"glitch3",-8)
# --- sec1 tuesday again
a(S(1),"static",-12); a(S(1)+0.3,"paper",-4); a(W(1,"you figured it out again"),"revswell",-6); a(W(1,"Someone in his own"),"glitch2",-12)
t=W(1,"His alarm goes off"); a(t,"alarm",-2); a(t+0.9,"beep",-4)
a(W(1,"Birds"),"birds",-2); a(W(1,"Pancakes"),"fire",-6); a(W(1,"Tuesday October fourteenth"),"glitch2",-12)
t=W(1,"He folds the note"); a(t+0.6,"paper",0); a(t+1.6,"paper",-2)
a(W(1,"If the day keeps coming"),"heartbeat",-4); a(W(1,"And this time he has a plan"),"woodsteps",-6)
a(W(1,"Morning sleepyhead")-0.3,"clang_s",-10); a(W(1,"Ethan look"),"paper",-2)
t=W(1,"colored in black"); a(t-0.8,"revswell",-4); a(t,"pencil",-2); a(W(1,"black"),"boom",-2); a(W(1,"black"),"glitch2",-10)
t=W(1,"He lives at night"); a(t,"subdrop",-4); a(t+0.6,"heartbeat",-2)
a(W(1,"He just takes the drawing"),"woodsteps",-6); a(W(1,"He just takes the drawing")+1.6,"doorslam",-6)
# --- sec2 follow him
a(S(2),"woodsteps",-6); a(S(2)+0.4,"birds",-10); a(W(2,"The sprinklers"),"water",-4); a(W(2,"The dog"),"bark",-2)
t=W(2,"the other Ethan"); a(t-0.8,"revswell",-4); a(t,"glitch2",-10); a(t,"heartbeat",-2)
a(W(2,"Standing in the shade"),"wind",-10); a(W(2,"This time he follows"),"heartbeat",-2)
t=W(2,"The other Ethan walks fast"); [a(t+i*0.45,"woodsteps",-8) for i in range(0,6)]
a(W(2,"Past the school"),"crowd",-18); a(W(2,"Past the corner"),"cityamb",-10)
t=W(2,"But when Ethan walks faster"); a(t,"run",-4); a(t+1.6,"run",-6)
t=W(2,"He leads Ethan all the way"); a(t,"wind",-6); a(t+0.4,"crows",-10)
a(W(2,"The one that closed"),"creak",-6)
t=W(2,"Then he walks behind a bus"); a(t,"woodsteps",-8); a(t+1.5,"woodsteps",-10)
t=W(2,"gone"); a(t,"sink",0); a(t,"subdrop",-4); a(t+0.1,"glitch2",-12)
a(W(2,"On the bench"),"wind",-10); a(W(2,"Ethans backpack"),"heartbeat",-2)
t=W(2,"right now"); a(t-1.2,"revswell",-2); a(t,"duuu",2); a(t,"boom",-2)
# --- sec3 the notebook
a(S(3),"rattle",-8); a(S(3)+0.6,"paper",-2); a(W(3,"A notebook"),"paper",0)
t=W(3,"Every page"); [a(t+i*0.45,"paper",-4) for i in range(4)]
for ph in ["Try three","Try nine","Try twelve","Try thirty one","Try forty"]: a(W(3,ph),"pencil",-4); a(W(3,ph)+0.8,"pencil",-6)
t=W(3,"Ethans hands start shaking"); a(t,"heartbeat",0); a(t+0.6,"breath",-4)
for ph in ["The call","The photo","The keys","The note"]: a(W(3,ph),"glitch2",-10); a(W(3,ph),"camclick",-6)
t=W(3,"It was never a prank"); a(t,"sink",-2); t=W(3,"It was him"); a(t,"boom",-2); a(t,"subdrop",-2); [a(t+0.4+i*0.33,"glitch2",-14-i) for i in range(4)]
a(W(3,"He turns to the last page"),"paper",0)
t=W(3,"Try forty six"); a(t-1.0,"revswell",-2); a(t,"duuu",2); a(t,"pencil",-4)
a(W(3,"Theyre both"),"heartbeat",-2); a(W(3,"wrong way out"),"boom",-4)
t=W(3,"The rest of the page"); a(t+0.3,"paper",2); a(t+0.4,"subdrop",-4)
a(W(3,"Tell me in the comments"),"notify",-6)
# --- sec4 the last bus
a(S(4),"crickets",-12); t=W(4,"eleven fifty nine"); a(t,"tick",0); a(t+0.2,"glitch2",-10)
a(W(4,"far away"),"draw",-4); a(W(4,"That night he tells Mom"),"static",-14)
a(W(4,"He tells Maya nothing"),"click",-2); a(W(4,"But shes waiting"),"cityamb",-12); a(W(4,"But shes waiting")+0.2,"rainamb",-16)
t=W(4,"At nine forty"); a(t,"engine",0); a(t+1.5,"rumble",-4); a(t+2.3,"screech_s",-10)
a(W(4,"Out of Town"),"beep",-6)
t=W(4,"Ethan gets on"); a(t-0.4,"surge",-8); a(t+0.6,"stairs",-6)
t=W(4,"Maya watches"); a(t+0.4,"engine",-2); a(t+0.6,"rumble2",-4)
a(W(4,"The bus is empty"),"shiphum",-8); a(W(4,"Rain on the windows"),"rainamb",-4); a(W(4,"Street lights"),"whoosh",-8)
a(W(4,"seventeen hours"),"popin",-4); a(W(4,"your brain slows down"),"levitate",-8)
t=W(4,"You start missing"); a(t,"heartbeat",-4); a(t+0.4,"rumble",-10)
a(W(4,"Ethan has been awake"),"breath",-6)
# --- sec5 welcome back
a(S(5),"rainamb",-6); a(S(5)+0.2,"rumble",-8); a(W(5,"A green sign")+0.2,"bigwhoosh",-4)
a(W(5,"Ethan breathes"),"breath",-2); a(W(5,"Eleven oclock"),"rainamb",-8); a(W(5,"Nothing but dark trees"),"wind",-8)
t=W(5,"Welcome to Maple Grove"); a(t-0.8,"bigwhoosh",-4); a(t-1.2,"revswell",-2); a(t,"duuu",3); a(t,"boom",-2)
a(W(5,"Ethan stands up"),"heartbeat",-2); a(W(5,"Through the front window"),"rumble",-6)
a(W(5,"The traffic light"),"crosswalk",-10); a(W(5,"The coffee stain"),"sink",-4)
t=W(5,"We left"); a(t,"boom",-2); a(t,"glitch2",-10)
a(W(5,"The driver doesnt"),"drone",-6)
t=W(5,"End of the line"); a(t,"subdrop",-2); a(t,"bulbpop",-4); a(t+0.3,"buzz",-8)
t=W(5,"The doors open"); a(t+0.4,"surge",-2); a(t+0.5,"crank",-8)
a(W(5,"time can feel slower"),"tick",-2); a(W(5,"time can feel slower")+1.2,"tick",-4)
t=W(5,"For Ethan the next"); a(t,"heartbeat",0); a(t+1.6,"heartbeat",-2); a(t+0.5,"levitate",-8)
# --- sec6 what the other Ethan did
a(S(6),"tick",0); a(S(6)+0.2,"crickets",-12); a(W(6,"The corner is empty"),"wind",-8)
t=W(6,"The other Ethan"); a(t-1.2,"revswell",-2); a(t,"duuu",3); a(t,"glitch3",-8)
a(W(6,"Who are you"),"heartbeat",-4); a(W(6,"You Forty six"),"drone",-4)
a(W(6,"I stayed awake past"),"tick",-4); a(W(6,"fifty nine"),"glitch2",-8)
t=W(6,"The day reset"); a(t,"alarm",-10); a(W(6,"reset"),"glitch3",-6)
t=W(6,"woke up"); a(t-0.8,"revswell",-2); a(t,"boom",0); a(t,"subdrop",-2); a(t,"creak",-4)
a(W(6,"Ethan looks down"),"heartbeat",-4); a(W(6,"in my room"),"boom",-4)
t=W(6,"Eleven fifty eight"); a(t,"tick",0); a(t+1,"tick",-2)
a(W(6,"You have one left"),"subdrop",-4); a(W(6,"Go to sleep Ethan"),"heartbeat",-2)
a(W(6,"Go to sleep",1)+0.5,"glitch2",-10)
t=W(6,"A truck rolls"); a(t,"engine",2); a(t+0.6,"bigwhoosh",0); a(t+0.3,"rumble2",-2)
t=W(6,"When it passes"); a(t,"sink",0); a(t+0.4,"wind",-8)
t=W(6,"eleven fifty nine",1); a(t,"tick",2); a(t+1.4,"glitch3",-6); a(t+1.8,"powerdown",-2); a(t+1.9,"boom",0); a(t+1.9,"subdrop",0)
# --- sec7 one (first person)
a(S(7),"breath",0); a(S(7)+0.2,"heartbeat",-2); a(W(7,"And he cant move"),"heartbeat",0); a(W(7,"And he cant move")+0.3,"breath",-4)
t=W(7,"Its at the foot"); a(t-1.0,"revswell",-2); a(t,"duuu",4); a(t,"boom",-2); a(t,"heartbeat",2)
a(W(7,"Leaning over the blanket"),"creak",-4); a(W(7,"Leaning over the blanket")+0.6,"crawl",-8)
a(W(7,"raises"),"creak",-6); t=W(7,"One",1); a(t,"boom",0); a(t,"subdrop",-2)
a(W(7,"Then it does something"),"drone",-4)
t=W(7,"turns its head"); a(t,"crank",-6); a(W(7,"the door"),"creak",-2)
a(W(7,"Like its waiting"),"breath",-6)
t=W(7,"Last one"); a(t-1.2,"revswell",-2); a(t,"heartbeat",4); a(W(7,"one",2)+0.6,"glitch3",-8)
t=W(7,"Ethan blinks"); a(t+0.6,"sink",0); a(t+0.6,"glitch3",-8); a(W(7,"Its gone"),"breath",-4)
# --- sec8 who's downstairs
t=S(8); a(t,"alarm",-2); a(t+0.9,"beep",-4); a(W(8,"Birds"),"birds",-2); a(W(8,"Pancakes"),"fire",-8); a(W(8,"Tuesday October fourteenth"),"glitch2",-10)
a(W(8,"Ethans alive"),"breath",-2); a(W(8,"He walks to the top"),"woodsteps",-6)
t=W(8,"And stops"); a(t,"sink",-2); a(t+0.3,"heartbeat",-2)
a(W(8,"Downstairs he hears"),"clang_s",-10); a(W(8,"Downstairs he hears")+0.5,"fire",-12)
t=W(8,"In his voice"); a(t-0.6,"revswell",-4); a(t,"heartbeat",0)
t=W(8,"Thanks Mom"); a(t-0.4,"drone",-4); a(t+0.9,"glitch2",-10)
t=W(8,"So whos sitting"); a(t-1.0,"revswell",-2); a(t+0.4,"duuu",3); a(t+0.4,"boom",-2)
a(W(8,"Tell me in the comments"),"notify",-6); t=W(8,"Episode Four"); a(t,"boom",-2); a(t,"glitch2",-8)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
# --- score
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
q(0,E(0)+0.5,"dread",-1)
q(S(1)-0.5,W(1,"His alarm goes off"),"eerie",-6); q(W(1,"His alarm goes off"),W(1,"Ethan looks at the drawing"),"warm",-8); q(W(1,"Ethan looks at the drawing"),E(1)+1,"eerie",-5)
q(S(2)-0.5,W(2,"the other Ethan"),"warm",-9); q(W(2,"the other Ethan"),W(2,"The other Ethan walks fast"),"eerie",-5); q(W(2,"The other Ethan walks fast"),W(2,"gone"),"pulse",-3); q(W(2,"gone"),E(2)+1,"dread",-4)
q(S(3)-0.5,W(3,"Ethans hands start shaking"),"eerie",-5); q(W(3,"Ethans hands start shaking"),W(3,"Try forty six"),"pulse",-4); q(W(3,"Try forty six"),E(3)+1,"dread",-4)
q(S(4)-0.5,W(4,"At nine forty"),"eerie",-6); q(W(4,"At nine forty"),W(4,"The bus is empty"),"pulse",-5); q(W(4,"The bus is empty"),E(4)+1,"sad",-6)
q(S(5)-0.5,W(5,"Eleven thirty"),"sad",-6); q(W(5,"Eleven thirty"),W(5,"Welcome to Maple Grove"),"riser",-3); q(W(5,"Welcome to Maple Grove"),E(5)+1,"dread",-4)
q(S(6)-0.5,W(6,"The other Ethan"),"eerie",-5); q(W(6,"The other Ethan"),W(6,"Eleven fifty eight"),"dread",-5); q(W(6,"Eleven fifty eight"),W(6,"eleven fifty nine",1)+2,"pulse",-3)
q(S(7)-1.0,W(7,"Its at the foot"),"dread",-3); q(W(7,"Its at the foot"),W(7,"Ethan blinks"),"pulse",-2); q(W(7,"Ethan blinks"),E(7)+1,"sad",-6)
q(S(8)-0.5,W(8,"He walks to the top"),"warm",-9); q(W(8,"He walks to the top"),W(8,"So whos sitting"),"eerie",-4); q(W(8,"So whos sitting"),DUR,"dread",-3)
for ph in [(0,"Last one"),(2,"right now"),(3,"Try forty six"),(5,"Welcome to Maple Grove"),(6,"The other Ethan"),(7,"Its at the foot"),(8,"So whos sitting")]: q(W(*ph),W(*ph)+2.2,"stab",-3)
json.dump(C,open(B+'cues.json','w'))
gaps=[b['t']-x['t'] for x,b in zip(ev,ev[1:])]
print(len(ev),"sfx",len(C),"cues  max gap",round(max(gaps),1),"  avg every",round(DUR/len(ev),2),"s")
