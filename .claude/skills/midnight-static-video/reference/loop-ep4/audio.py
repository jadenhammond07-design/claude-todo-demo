import json,re
B='/tmp/claude-0/lp4/'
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
POV=set()
src=open('/tmp/claude-0/gw/engine/src/long/Lp4Beats.ts').read(); src=src[src.index('export const IMP'):]
k=0
for m in re.finditer(r'^\s*(B|CUT)\((?:BL\((\d+), "([^"]+)"(?:, (\d+))?\)|S0\((\d+)\)|stepA)',src,re.M):
    kind,sec,ph,nth,s0=m.groups()
    if sec is None and s0 is None: continue
    s=int(s0 or sec); t=S(s) if s0 else W(s,ph,int(nth or 0)); k+=1
    if s in POV: continue
    if kind=='CUT': a(t-0.12,["whoosh","popin","whoosh","bloop"][k%4],-8)
tc=[x for x in TL if 'card' in x][0]['start']
a(tc-0.4,"revwhoosh",-2); a(tc+0.1,"boom",0); a(tc+0.1,"subdrop",-4); a(tc+0.15,"glitch3",-6)

def SCARE(t,big=True,rise=True):
    if rise: a(t-7.0,"tension_rise",-2)
    a(t,"jumpscare" if big else "jumpscare2",2 if big else 0); a(t,"screech_sting",-2); a(t,"subdrop",0); a(t+0.05,"glitch3",-6)
def REVEAL(t): a(t-1.0,"revswell",-2); a(t,"duuu",3); a(t,"braam_screech",-2); a(t,"boom",-2)
# sec0 THE BENCH cold open
a(0,"drone_dark",-6); a(0.3,"crickets",-14); a(0.3,"buzz",-14)
t=W(0,"starts to ring"); a(t-0.3,"phonering",-2); a(t+1.6,"phonering",-4)
a(W(0,"He picks it up"),"click",-2); t=W(0,"Dont come home tonight"); a(t,"static",-12); a(t+1.5,"subdrop",-4)
a(W(0,"Click"),"click",0)
for i in range(4):
    t=W(0,"Off",i); a(t,"bulbpop",-2); a(t,"powerdown",-12)
    t=W(0,"On",i+1); a(t,"buzz",-4); a(t,"heartbeat",-4+i*2)
REVEAL(W(0,"Something very tall is standing"))
a(W(0,"Its in the road"),"crawl",-4); a(W(0,"Its halfway"),"crawl",-2)
SCARE(W(0,"right in front"))
tc=[x for x in TL if 'card' in x][0]['start']
a(tc-0.4,"revwhoosh",-2); a(tc+0.1,"boom",0); a(tc+0.15,"glitch3",-6)
# sec1 TABLE
a(S(1),"static",-10); a(W(1,"Try forty seven"),"glitch2",-8); a(W(1,"The thing in his room"),"heartbeat",-4)
a(W(1,"Ethan creeps down"),"stairs",-6); REVEAL(W(1,"is Ethan"))
a(W(1,"She walks right past"),"woodsteps",-8); a(W(1,"puts a plate"),"clang_s",-8)
a(W(1,"Ethan grabs her arm"),"whoosh",-4); a(W(1,"She just shivers"),"wind",-8)
a(W(1,"Ethan grabs a marker"),"pencil",-2); a(W(1,"MOM IM HERE"),"pencil",-2)
a(W(1,"wipes it off"),"paper",-2); a(W(1,"wipes it off"),"sink",-4)
t=W(1,"And smiles"); a(t,"glitch2",-8); a(t,"subdrop",-4)
t=W(1,"My turn"); a(t,"duuu",3); a(t+0.7,"screech_sting",-4); a(t+0.7,"boom",-2)
# sec2 MIRROR
a(S(2),"water",-8); a(W(2,"He wipes it"),"paper",-8); a(W(2,"No reflection"),"heartbeat",0)
a(W(2,"Then slowly his face"),"revswell",-6)
SCARE(W(2,"something very tall is standing"))
a(W(2,"He spins around"),"whoosh",0); a(W(2,"He spins around")+0.6,"sink",-2)
a(W(2,"When he looks back"),"heartbeat",-2); a(W(2,"someone has drawn"),"pencil",-6)
t=W(2,"No fingers"); a(t,"braam_screech",-2); a(t,"boom",-2)
# sec3 NIGHT ONE
a(S(3),"heartbeat",-6); a(W(3,"He told me not"),"drone",-8); a(W(3,"She slides him"),"paper",0)
a(W(3,"colored in blue"),"pencil",-4); a(W(3,"colored in black"),"pencil",-4)
t=W(3,"something very tall"); a(t-0.8,"revswell",-2); a(t,"jumpscare2",-2); a(t,"braam_screech",-4)
t=W(3,"Tonight"); a(t,"subdrop",-2); a(t+0.2,"glitch3",-6)
# sec4 TORN PAGE
a(S(4),"rattle",-6); a(W(4,"And inside"),"paper",0); a(W(4,"Try forty six"),"pencil",-4)
a(W(4,"It only lets"),"heartbeat",-2); t=W(4,"Forever"); REVEAL(t)
a(W(4,"Sorry"),"pencil",-2); a(W(4,"Sorry")+0.2,"drip",-6); a(W(4,"Heres something real"),"popin",-4)
a(W(4,"Its called sleep"),"levitate",-8); a(W(4,"The other Ethan knew"),"glitch2",-10); a(W(4,"Would you have trusted"),"notify",-6)
# sec5 INVISIBLE
a(S(5),"heartbeat",-6); a(W(5,"He knocks a cup")+0.6,"glass",-2); a(W(5,"At school"),"officeamb",-14)
t=W(5,"walks right through"); a(t,"whoosh",-2); a(t,"glitch2",-6)
a(W(5,"Then Ms Park"),"paper",-10); a(W(5,"And from the back row"),"sink",-2)
a(W(5,"Ethan turns around"),"whoosh",-4); t=W(5,"still moving"); a(t-0.6,"creak",-2); a(t+0.3,"creak",0); a(t+0.3,"screech_sting",-6)
# sec6 ETHAN'S BUSY
a(S(6),"crickets",-12); a(S(6)+0.5,"phonering",-6); t=W(6,"Ethans busy"); a(t,"static",-12); a(t+0.6,"subdrop",-2)
a(W(6,"Click"),"click",0); a(W(6,"And then Ethan gets it"),"heartbeat",-2); a(W(6,"The other Ethan doesnt need"),"drone",-6)
a(W(6,"At ten"),"wind",-10); a(W(6,"Ethan bangs"),"knock",2); a(W(6,"Ethan bangs")+0.5,"knock",0)
t=W(6,"He gets up"); a(t,"heartbeat",0); t=W(6,"closes the curtains"); a(t+0.2,"whoosh",0); a(t+0.3,"boom",-4)
t=W(6,"At eleven thirty"); a(t+1.0,"notify",-2); a(W(6,"Its Ethan sitting"),"heartbeat",0)
t=W(6,"From under the streetlight"); a(t,"buzz",-2); REVEAL(t+0.6)
a(W(6,"He looks up"),"bulbpop",-4)
# sec7 RUN
a(S(7),"drone_dark",-4); a(S(7),"heartbeat",0); a(S(7)+1.3,"heartbeat",0)
t=W(7,"It leans down"); a(t,"crank",-4); a(W(7,"once"),"crank",0); a(W(7,"twice"),"crank",0); a(W(7,"twice"),"glitch2",-6)
a(W(7,"Its close enough"),"breath",-4); a(W(7,"Then it speaks"),"revswell",-4)
SCARE(W(7,"Run"),big=False)
t=W(7,"Ethan runs"); a(t,"run",0); a(t+1.5,"run",-2)
for ph in ["One","By one","Every time one dies","Closer"]: t=W(7,ph); a(t,"bulbpop",0); a(t,"powerdown",-8)
a(W(7,"Closer"),"crawl",0); a(W(7,"Ethan dives"),"skid",-4); a(W(7,"He holds his breath"),"breath",-4)
a(W(7,"The lights stop"),"heartbeat",-2); a(W(7,"He counts to ten"),"tick",-6); a(W(7,"He peeks"),"heartbeat",-2)
a(W(7,"Then something drips"),"drip",2)
SCARE(W(7,"Its on the roof"))
a(W(7,"Folded up"),"crawl",0); t=W(7,"Ethan runs again"); a(t,"run",0); a(t+1.2,"run",-2); a(t,"crawl",-4)
a(W(7,"The front door is open"),"creak",0)
# sec8 ROOM
a(S(8),"stairs",-2); a(W(8,"Into his room"),"creak",-6); a(W(8,"The other Ethan is in his bed"),"breath",-10)
a(W(8,"The foot of the bed"),"heartbeat",-4); t=W(8,"Then Ethan hears breathing"); a(t,"breath",0); a(t+1.2,"breath",-2)
a(W(8,"He turns around"),"whoosh",-2); SCARE(W(8,"Its in the doorway"))
t=W(8,"It takes one step"); a(t+0.1,"creak",0); a(W(8,"Its knee"),"crank",0); a(W(8,"the wrong way"),"boom",-2)
a(W(8,"Ethan squeezes"),"whoosh",-4); a(W(8,"Eleven fifty eight"),"tick",0)
# sec9 HALL
a(S(9),"buzz",-6); a(S(9)+0.4,"bulbpop",-6); a(W(9,"In every single one"),"pencil",-2); t=W(9,"scratched"); a(t,"braam_screech",-6)
t=W(9,"It follows him"); a(t,"crawl",0); a(t+1.5,"crawl",-2); a(t+3,"crawl",0)
a(W(9,"Lilys door is open"),"creak",-4); a(W(9,"One small eye"),"heartbeat",0)
a(W(9,"Lily"),"impact",-6); a(W(9,"Mom",1),"heartbeat",2); t=W(9,"A door opens"); a(t,"creak",-2)
a(W(9,"she looks right at him"),"revswell",-6); a(W(9,"Im here Mom"),"heartbeat",-4)
# sec10 11:59
t=S(10); a(t,"tick",2); a(t+0.9,"tick",0); a(W(10,"The thing stops"),"sink",0); a(W(10,"Its head turns"),"crank",0)
a(W(10,"Back to the bedroom"),"crank",0); a(W(10,"The other Ethan wakes up"),"breath",-2)
t=W(10,"No",0); a(t-0.3,"tension_rise",-6); a(t,"jumpscare2",0); a(t,"screech_sting",-4)
a(W(10,"It was supposed"),"revswell",-2)
t=W(10,"slams"); a(t,"doorslam",4); a(t,"duuu",4); a(t,"boom",0); a(t,"subdrop",0); a(t+0.2,"powerdown",-4)
a(W(10,"Twelve oclock"),"tick",0)
# sec11 WEDNESDAY
t=S(11); a(t,"alarm",-4); a(t+0.4,"rainamb",-4); a(W(11,"Rain"),"thunder",-6)
a(W(11,"Wednesday October fifteenth"),"chime",-8); a(W(11,"He made it"),"breath",-4); a(W(11,"Downstairs Mom says"),"fire",-14)
a(W(11,"Wheres the other one"),"heartbeat",-2); a(W(11,"The night one"),"drone",-4)
SCARE(W(11,"theres a small handprint"),big=False)
a(W(11,"But in his backpack"),"rattle",-6); a(W(11,"He turns to the last page"),"paper",0)
a(W(11,"Someone has written"),"heartbeat",-2); REVEAL(W(11,"Try one")); a(W(11,"Try one"),"pencil",-4)
a(W(11,"So who wrote it"),"notify",-6)
t=W(11,"Again"); a(t,"alarm",-6); a(t+0.4,"glitch3",-4); a(t+0.5,"jumpscare2",-2); a(t+0.5,"subdrop",0)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
q(0,W(0,"Across the street"),"dread",-3); q(W(0,"Across the street"),W(0,"right in front"),"pulse",-1); q(W(0,"Something very tall"),W(0,"right in front"),"riser",-3)
q(S(1)-0.5,W(1,"is Ethan"),"eerie",-6); q(W(1,"is Ethan"),E(1)+0.5,"dread",-4); q(W(1,"Ethan grabs a marker"),W(1,"My turn"),"pulse",-4)
q(S(2)-0.5,W(2,"something very tall is standing"),"pulse",-3); q(W(2,"Then slowly"),W(2,"something very tall is standing"),"riser",-4); q(W(2,"something very tall is standing"),E(2)+0.5,"dread",-3)
q(S(3)-0.5,E(3)+0.5,"eerie",-5); q(W(3,"And behind the black one"),E(3)+0.5,"dread",-4)
q(S(4)-0.5,W(4,"Heres something real"),"dread",-5); q(W(4,"Heres something real"),E(4)+0.5,"eerie",-7)
q(S(5)-0.5,E(5)+0.5,"eerie",-5); q(W(5,"And from the back row"),E(5)+0.5,"riser",-4)
q(S(6)-0.5,W(6,"At ten"),"dread",-5); q(W(6,"At ten"),W(6,"At eleven thirty"),"sad",-7); q(W(6,"At eleven thirty"),E(6)+0.5,"pulse",-3)
q(S(7)-0.5,W(7,"Run"),"pulse",-1); q(W(7,"Then it speaks"),W(7,"Run"),"riser",-3); q(W(7,"Ethan runs"),W(7,"Ethan dives"),"pulse",0)
q(W(7,"Ethan dives"),W(7,"Its on the roof"),"dread",-4); q(W(7,"He peeks"),W(7,"Its on the roof"),"riser",-4); q(W(7,"Ethan runs again"),E(7)+0.5,"pulse",-1)
q(S(8)-0.5,W(8,"Its in the doorway"),"dread",-3); q(W(8,"Then Ethan hears"),W(8,"Its in the doorway"),"riser",-3); q(W(8,"Its in the doorway"),E(8)+0.5,"pulse",-2)
q(S(9)-0.5,E(9)+0.5,"pulse",-2); q(W(9,"Lily"),W(9,"A door opens"),"riser",-4)
q(S(10)-0.5,W(10,"slams")+0.4,"dread",-1); q(W(10,"The other Ethan wakes"),W(10,"slams"),"riser",-2)
q(S(11)-0.5,W(11,"Wheres the other one"),"sad",-7); q(W(11,"Wheres the other one"),DUR,"dread",-3)
for ph in [(0,"right in front"),(1,"is Ethan"),(2,"something very tall is standing"),(7,"Its on the roof"),(8,"Its in the doorway"),(10,"slams"),(11,"Try one")]: q(W(*ph),W(*ph)+2.2,"stab",-3)
json.dump(C,open(B+'cues.json','w'))
gaps=[b['t']-x['t'] for x,b in zip(ev,ev[1:])]
print(len(ev),"sfx",len(C),"cues  max gap",round(max(gaps),1),"avg every",round(DUR/len(ev),2),"s")
