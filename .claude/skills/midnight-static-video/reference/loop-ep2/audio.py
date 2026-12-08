import json,re
B='/tmp/claude-0/lp2/'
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
src=open('/tmp/claude-0/gw/engine/src/long/Lp2Beats.ts').read(); src=src[src.index('export const IMP'):]
k=0
for m in re.finditer(r'^\s*(B|CUT)\((?:BL\((\d+), "([^"]+)"(?:, (\d+))?\)|S0\((\d+)\))',src,re.M):
    kind,sec,ph,nth,s0=m.groups(); s=int(s0 or sec)
    t=S(s) if s0 else W(s,ph,int(nth or 0)); k+=1
    if s in POV: continue
    if kind=='CUT': a(t-0.12,["whoosh","popin","whoosh","bloop"][k%4],-7)
tc=[x for x in TL if 'card' in x][0]['start']
a(tc-0.4,"revwhoosh",-2); a(tc+0.1,"boom",0); a(tc+0.1,"subdrop",-4); a(tc+0.15,"glitch3",-6)

# --- sec0 cold open (first person, closer)
a(0.0,"breath",-2); a(0.3,"heartbeat",0); a(2.2,"heartbeat",-2)
t=W(0,"And this time"); a(t,"drone",-2); a(W(0,"closer"),"subdrop",-2); a(W(0,"closer"),"creak",-6)
a(W(0,"It raises two long fingers"),"revswell",-4); a(W(0,"It raises two long fingers")+1.2,"creak",-8)
t=W(0,"Then it points at the clock"); a(t,"tick",-2); a(t+1.0,"tick",-4); a(W(0,"Eleven fifty nine"),"glitch2",-10)
t=W(0,"Then it points at Ethan"); a(t-1.3,"revswell",-4); a(t,"duuu",3); a(t,"heartbeat",2)
t=W(0,"Youve"); a(t-0.4,"breath",-2); a(W(0,"here",end=True)+0.2,"boom",0); a(W(0,"here",end=True)+0.2,"subdrop",0)
# --- sec1 recap + morning
a(S(1),"static",-10); a(S(1)+0.2,"wind",-10); a(W(1,"Something stood in the corner"),"glitch2",-10)
a(W(1,"And a stranger sent him"),"buzz",-4); t=W(1,"staring right at"); a(t,"heartbeat",-2); a(t+0.4,"glitch3",-10)
a(W(1,"Ethan deleted the photo")+0.6,"click",2); a(W(1,"Ethan deleted the photo")+0.7,"bloop",-4)
a(W(1,"He told himself"),"breath",-6)
t=W(1,"His alarm goes off"); a(t,"alarm",-2); a(t+0.9,"beep",-4)
a(W(1,"Pancakes"),"fire",-6); a(W(1,"Birds"),"birds",-2); a(W(1,"The same blue sky"),"popin",-8)
a(W(1,"Morning sleepyhead")-0.3,"clang_s",-10)
t=W(1,"Ethan stops chewing"); a(t,"sink",-2); a(W(1,"She said that yesterday"),"revswell",-6); a(W(1,"The exact same way"),"glitch2",-12)
a(W(1,"Moms say the same"),"breath",-8); t=W(1,"And he goes to school"); a(t,"doorslam",-6); a(t+0.4,"woodsteps",-6)
# --- sec2 the story
a(S(2),"crowd",-14); a(S(2)+0.3,"clang_s",-10); a(S(2)+1.0,"woodsteps",-10)
a(W(2,"Okay you have to hear this"),"popin2",-8); a(W(2,"My cousin takes his dog"),"bark",-12)
t=W(2,"Jumps out the window"); a(t-0.2,"revswell",-6); a(t,"sink",-2); a(W(2,"lands in the mail truck"),"glitch2",-12)
a(W(2,"Maya stares at him"),"heartbeat",-2)
t=W(2,"I havent told anyone"); a(t,"subdrop",-4)
a(W(2,"The words were just"),"levitate",-8); t=W(2,"That feeling has a name"); a(t+0.9,"boom",-4); a(t+0.9,"glitch3",-10)
a(W(2,"About two out of three"),"popin",-4); a(W(2,"About two out of three")+0.3,"popin",-6); a(W(2,"It usually lasts"),"tick",-6)
t=W(2,"Ethans doesnt go away"); a(t-0.3,"revswell",-4); a(W(2,"go away"),"heartbeat",-2)
a(W(2,"Have you ever known"),"notify",-6)
# --- sec3 the crash
a(S(3),"cityamb",-6); a(S(3)+0.3,"woodsteps",-8); a(S(3)+0.8,"birds",-12)
a(W(3,"A red car waits"),"engine",-10); a(W(3,"A red car waits")+0.4,"crosswalk",-10)
a(W(3,"A woman holds a coffee cup"),"popin",-8); a(W(3,"A man walks a little"),"bark",-12)
t=W(3,"And Ethan knows"); a(t,"heartbeat",-2); a(t+0.4,"drone",-4)
t=W(3,"The van isnt going to stop"); a(t-0.3,"revswell",-4); a(t,"glitch2",-10)
t=W(3,"A white van comes"); a(t,"engine",2); a(t+0.5,"bigwhoosh",-2); a(W(3,"Too fast"),"skid",0)
t=W(3,"It slams into the back"); a(t,"impact",4); a(t,"boom",2); a(t+0.05,"glass",0); a(t+0.1,"shatter",-4); a(t+0.1,"subdrop",0); a(t+0.15,"duuu",-2); a(t+0.6,"caralarm",-8)
t=W(3,"The woman drops her coffee"); a(t+0.6,"splash",-2)
t=W(3,"The dog barks"); a(t,"bark",2); a(t+0.6,"bark",-2); a(t+1.2,"bark",-4)
t=W(3,"horn gets stuck"); a(t,"caralarm_s",-2); a(t+2.0,"caralarm_s",-8)
a(W(3,"Nobody is hurt"),"sink",-6)
t=W(3,"But Ethan cant breathe"); a(t,"heartbeat",2); a(t+0.3,"breath",0)
t=W(3,"Hes seen this before"); a(t,"revswell",-4); a(t+0.8,"glitch2",-10)
a(W(3,"The same cars"),"popin",-4); a(W(3,"The same corner"),"popin",-4); a(W(3,"The same coffee"),"popin2",-2)
t=W(3,"These arent coincidences"); a(t,"boom",-2); a(t,"subdrop",-4)
a(W(3,"He has lived this moment"),"drone",-4)
# --- sec4 paying attention
t=S(4); a(t,"clang_s",-10); a(t+0.6,"static",-14)
a(W(4,"At dinner the weatherman"),"static",-8)
t=W(4,"This time Ethan says it too"); a(t,"revswell",-4); a(W(4,"At the exact same time"),"glitch2",-10)
a(W(4,"Ethan Youre copying me"),"popin2",-4)
a(W(4,"Mom laughs"),"clang_s",-10); a(W(4,"Ethan doesnt"),"sink",-4)
t=W(4,"He checks the calendar"); a(t,"woodsteps",-8); a(W(4,"Tuesday October fourteenth"),"draw",-2); a(W(4,"Tuesday October fourteenth")+0.6,"heartbeat",-4)
t=W(4,"He checks his phone"); a(t,"click",0); a(W(4,"Tuesday October fourteenth",1),"glitch2",-10); a(W(4,"Tuesday October fourteenth",1),"subdrop",-4)
a(W(4,"That night"),"crickets",-12); a(W(4,"That night")+0.3,"creak",-8)
t=W(4,"Eleven fifty seven"); a(t,"tick",-2); a(W(4,"Eleven fifty eight"),"tick",-2); a(W(4,"His eyes close"),"breath",-4)
# --- sec5 it's closer (first person)
a(S(5)-1.0,"crickets",-12); a(S(5)+0.2,"breath",0)
t=W(5,"His body doesnt"); a(t,"heartbeat",0); a(t+1.5,"heartbeat",0)
a(W(5,"Scientists say"),"drone",-8); a(W(5,"Your brain keeps"),"breath",-6); a(W(5,"a body that wont move"),"heartbeat",-2)
t=W(5,"The corner is empty"); a(t,"sink",-2); a(t+0.4,"wind",-10)
t=W(5,"Then Ethan sees it"); a(t,"creak",-4); a(t+0.4,"revswell",-4)
t=W(5,"Its standing at the foot"); a(t-1.3,"revswell",-2); a(t,"duuu",4); a(t,"boom",-2); a(t,"glitch3",-10); a(t,"heartbeat",2)
t=W(5,"It raises two long fingers"); a(t+0.2,"creak",-6); a(W(5,"Two",1),"boom",-2); a(W(5,"Two",1),"subdrop",-2)
t=W(5,"Then it points at the clock"); a(t,"tick",-2); a(t+1.0,"tick",-4); a(W(5,"Eleven fifty nine"),"glitch2",-10)
t=W(5,"Then it points at Ethan"); a(t-0.1,"boom",2); a(t-0.1,"subdrop",0); a(t,"heartbeat",4)
a(W(5,"And slowly shakes its head"),"breath",-4)
t=W(5,"Youve"); a(t-0.6,"revswell",0); a(W(5,"here",end=True)+0.2,"boom",2); a(W(5,"here",end=True)+0.2,"subdrop",0)
t=W(5,"Ethan blinks"); a(t+0.2,"sink",0); a(t+0.55,"glitch3",-8); a(W(5,"Its gone"),"breath",-4)
# --- sec6 the pieces
t=S(6); a(t,"crickets",-14); a(W(6,"He turns on the lamp"),"click",4)
a(W(6,"and writes everything down"),"pencil",-2)
for ph in ["The other Ethan across","The call he never made","The man in the yellow","The clock that stopped","The keys on his pillow","The weatherman","The crash"]: a(W(6,ph),"pencil",-4)
t=W(6,"Its the same day"); a(t,"boom",-2); a(t,"draw",-2); a(W(6,"Over and over"),"glitch2",-10)
a(W(6,"And the thing in his room"),"drone",-6)
t=W(6,"Two fingers"); a(t,"draw",0); a(t+0.4,"draw",0); a(W(6,"Like this is the second time"),"heartbeat",-2)
a(W(6,"What do you think"),"notify",-6)
# --- sec7 the test
a(S(7),"breath",-6); t=W(7,"He tears a page"); a(t+0.3,"paper",2)
t=W(7,"If you find this"); a(t,"pencil",0); a(t+1.4,"pencil",-2)
t=W(7,"He folds it"); a(t,"paper",0); a(W(7,"inside his old math book"),"paper",-2); a(W(7,"on the bottom shelf"),"woodsteps",-8)
a(W(7,"Nobody ever touches"),"wind",-10)
a(W(7,"If tomorrow is really"),"tick",-6); t=W(7,"But if its still Tuesday"); a(t,"heartbeat",-2); a(t+0.6,"revswell",-4)
t=W(7,"eleven fifty nine"); a(t,"tick",0); a(t+0.3,"glitch2",-8)
t=W(7,"goes black"); a(t-0.2,"powerdown",-2); a(t+0.2,"boom",0); a(t+0.2,"subdrop",0)
# --- sec8 the note
t=S(8); a(t,"alarm",-2); a(t+0.9,"beep",-4); a(t+0.2,"glitch2",-10)
a(W(8,"Birds"),"birds",-2); a(W(8,"Pancakes"),"fire",-8); a(W(8,"Tuesday October fourteenth"),"glitch2",-10); a(W(8,"Tuesday October fourteenth"),"heartbeat",-2)
t=W(8,"He runs to the shelf"); a(t,"run",-2)
t=W(8,"Pulls out the math book"); a(t+0.2,"paper",0)
t=W(8,"The note is still there"); a(t,"sink",-2); a(t,"heartbeat",0)
a(W(8,"His handwriting"),"revswell",-6)
t=W(8,"But underneath"); a(t,"drone",-4); a(t+0.5,"heartbeat",-2)
t=W(8,"You figured it out again"); a(t-1.3,"revswell",-2); a(t,"duuu",4); a(t,"boom",-2); a(t,"glitch3",-8); a(t,"subdrop",-2)
a(W(8,"So who wrote it"),"heartbeat",-2)
t=W(8,"And how many times"); [a(t+i*0.4,"glitch2",-14-i) for i in range(4)]
a(W(8,"Tell me in the comments"),"notify",-6); a(W(8,"subscribe for Episode Three"),"popin2",-4)
t=W(8,"what the other Ethan did"); a(t-1.3,"revswell",-2); a(t,"duuu",2); a(t+0.1,"glitch2",-8)

# --- extension scenes (v2)
t=W(1,"On the way he passes"); a(t,"woodsteps",-6); a(t+0.3,"birds",-10); a(W(1,"The sidewalk is empty"),"sink",-2); a(W(1,"The sidewalk is empty")+0.2,"wind",-10)
a(W(1,"The sprinklers come on"),"water",-4); a(W(1,"A dog barks two houses"),"bark",-2)
a(W(1,"Ethan counts"),"heartbeat",-4); a(W(1,"One"),"tick",-2); a(W(1,"Two",1),"tick",-2); a(W(1,"Three"),"tick",-2)
t=W(1,"The dog barks again"); a(t,"bark",2); a(t+0.05,"glitch2",-10); a(W(1,"Exactly like yesterday"),"subdrop",-4)
a(W(2,"In sixth period"),"crowd",-16); a(W(2,"In sixth period")+0.4,"tick",-6)
t=W(2,"He waits"); [a(t+i*1.0,"tick",-4) for i in range(int(W(2,"And freezes")-t))]
t=W(2,"And freezes"); a(t,"sink",0); a(t,"subdrop",-4); a(W(2,"One"),"heartbeat",-2); a(W(2,"Two",1),"heartbeat",-2); a(W(2,"Three",1),"heartbeat",-2)
t=W(2,"Then it starts ticking"); [a(t+i*1.0,"tick",-2) for i in range(4)]; a(t,"glitch2",-12)
a(W(3,"He tries to warn them"),"run",-6); t=W(3,"Hey"); a(t,"popin2",-6)
a(W(3,"The woman with the coffee"),"sink",-6); a(W(3,"She doesnt move"),"heartbeat",-2); a(W(3,"She doesnt move")+0.6,"revswell",-6)
t=W(3,"Ethan runs the whole way"); a(t,"run",0); a(t+1.2,"run",-2); a(W(3,"He doesnt look back"),"run",-4); a(W(3,"He already knows"),"caralarm_s",-16)
a(W(4,"Mom Whats tomorrow"),"clang_s",-12); a(W(4,"Taco day"),"popin2",-4); a(W(4,"Ethan nods"),"drone",-8)
t=W(6,"He searches online"); a(t+0.3,"typing",-4); a(t+2.4,"bloop",-6)
t=W(6,"But one old post"); a(t,"click",0); a(t+0.2,"static",-12)
t=W(6,"When it runs out"); a(t-1.2,"revswell",-4); a(t,"boom",-2); a(t,"glitch3",-10)
a(W(6,"The kid never posted"),"subdrop",-2); a(W(6,"The kid never posted"),"heartbeat",-2)
t=W(6,"The clock on his phone"); a(t,"click",0); a(W(6,"He could call Maya"),"bloop",-6)
t=W(6,"Then he remembers"); a(t,"revswell",-6); a(t+0.1,"glitch2",-10)
a(W(6,"Ethan puts the phone down"),"click",0); t=W(6,"Maybe he has made it"); [a(t+i*0.33,"glitch2",-14-i) for i in range(4)]
t=W(7,"Then he sets three alarms"); a(W(7,"Eleven fifty"),"popin",-4); a(W(7,"Eleven fifty five"),"popin",-4); a(W(7,"Eleven fifty eight"),"popin",-4)
a(W(7,"This time he is going"),"heartbeat",-4)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
# --- score
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
q(0,E(0)+0.5,"dread",-1)
q(S(1)-0.5,W(1,"His alarm goes off"),"eerie",-6); q(W(1,"His alarm goes off"),W(1,"Ethan stops chewing"),"warm",-8); q(W(1,"Ethan stops chewing"),E(1)+1,"eerie",-6)
q(S(2)-0.5,W(2,"Jumps out the window"),"warm",-9); q(W(2,"Jumps out the window"),W(2,"He waits"),"eerie",-4); q(W(2,"He waits"),W(2,"Then it starts ticking"),"pulse",-3); q(W(2,"Then it starts ticking"),E(2)+1,"eerie",-5)
q(S(3)-0.5,W(3,"And Ethan knows"),"warm",-9); q(W(3,"And Ethan knows"),W(3,"A white van comes"),"pulse",-3)
q(W(3,"A white van comes")-1.2,W(3,"It slams into the back"),"riser",-3); q(W(3,"It slams into the back"),E(3)+1,"dread",-4)
q(S(4)-0.5,W(4,"This time Ethan says it too"),"warm",-8); q(W(4,"This time Ethan says it too"),W(4,"That night"),"eerie",-4); q(W(4,"That night"),E(4)+1,"dread",-4)
q(S(5)-1.5,W(5,"Its standing at the foot"),"dread",-2); q(W(5,"Its standing at the foot"),W(5,"Ethan blinks"),"pulse",-2); q(W(5,"Ethan blinks"),E(5)+1,"sad",-6)
q(S(6)-0.5,W(6,"He searches online"),"eerie",-5); q(W(6,"He searches online"),W(6,"When it runs out"),"pulse",-4); q(W(6,"When it runs out"),E(6)+1,"dread",-4); q(S(7)-0.5,W(7,"The clock turns"),"pulse",-5); q(W(7,"The clock turns"),W(7,"goes black")+0.3,"riser",-3)
q(S(8)-0.5,W(8,"But underneath"),"eerie",-5); q(W(8,"But underneath"),W(8,"You figured it out again"),"riser",-3); q(W(8,"You figured it out again"),DUR,"dread",-3)
for ph in [(0,"here"),(3,"It slams into the back"),(5,"Its standing at the foot"),(5,"here"),(8,"You figured it out again")]: q(W(*ph),W(*ph)+2.2,"stab",-3)
json.dump(C,open(B+'cues.json','w'))
gaps=[b['t']-x['t'] for x,b in zip(ev,ev[1:])]
print(len(ev),"sfx",len(C),"cues  max gap",round(max(gaps),1),"  avg every",round(DUR/len(ev),2),"s")
