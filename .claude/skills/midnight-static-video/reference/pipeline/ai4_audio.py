import json
B='/tmp/claude-0/pack/Stick3D-Pack/02-videos/shutdown-ep4/'
d=json.load(open(B+'timeline.json')); ws=d['words']; TL=d['timeline']
norm=lambda x:''.join(ch for ch in x.lower().replace('’',"'") if ch.isalnum() or ch=="'")
def W(sec,ph,end=False,nth=0):
    ps=[norm(p) for p in ph.split()]; k=0
    for i,w in enumerate(ws):
        if w['sec']==sec and all(i+j<len(ws) and ws[i+j]['sec']==sec and norm(ws[i+j]['w'])==p for j,p in enumerate(ps)):
            if k==nth: return ws[i+len(ps)-1]['e'] if end else w['s']
            k+=1
    raise SystemExit(f"missing {sec} {ph}")
S=lambda s:[x for x in TL if x.get('sec')==s][0]['start']; E=lambda s:[x for x in TL if x.get('sec')==s][0]['end']
ev=[]; SC=[]; PU=[]
def a(t,n,db=-4): ev.append({"t":round(max(0,t),3),"sfx":n,"db":db})
for x in TL:
    if 'card' in x: a(x['start'],"whoosh",-6)
# sec0 cold open
a(0.3,"tick",-4); a(1.2,"tick",-6); t=W(0,"goes out"); a(t,"powerdown",6); SC.append(t)
a(W(0,"one screen turns on")+0.3,"beamon",-2)
t=W(0,"Hello Eli"); a(t,"glitchfx",-2); a(t,"impact",2); SC.append(t); PU.append(t)
a(W(0,"Last time"),"skid",-6); a(W(0,"And it sent Eli one message"),"buzz",0); a(W(0,"And it sent Eli one message")+0.5,"notify",-2)
t=W(0,"or I keep Leo next time"); a(t,"glitchfx",0); PU.append(t)
a(W(0,"next time")+1.2,"impact",-2)
# sec1
a(S(1)+0.4,"buzz",-4); a(W(1,"He shows the message to Agent Rao"),"woodsteps",-8)
a(W(1,"That night Eli types one word"),"typing",-2); a(W(1,"Yes",nth=1),"notify",0)
a(W(1,"turns warm"),"beamon",-8); a(W(1,"Thank you Eli"),"chime",-10)
# sec2
a(S(2),"water",-6); a(W(2,"Something hard is sewn"),"rattle",-2)
t=W(2,"The drive"); a(t,"impact",-2); SC.append(t); PU.append(t)
a(W(2,"Leo has been carrying it"),"birds",-10); a(W(2,"Leo has been carrying it")+0.3,"woodsteps",-8)
a(W(2,"On the drive there is one video"),"click",2); a(W(2,"Victor Crane years younger"),"static",-16)
t=W(2,"I rebuilt my daughter"); a(t,"impact",-6); PU.append(t)
a(W(2,"Her songs"),"musicbox",-6); a(W(2,"Every message she ever sent"),"notify",-8)
a(W(2,"Her name was Nova")+0.4,"camclick",-4); a(W(2,"The lullaby"),"musicbox",0); a(W(2,"It was hers"),"musicbox",-4)
# sec3
a(S(3),"creak",-2); a(S(3)+0.9,"woodsteps",-6); a(S(3)+2.2,"woodsteps",-6)
PU.append(W(3,"The whole time"))
t=W(3,"afraid of dying"); a(t,"heartbeat",2); a(t,"glitchfx",-8); SC.append(t); PU.append(t)
a(W(3,"Some apps today"),"notify",-6); a(W(3,"is turning it off a shutdown"),"click",-2)
# sec4
a(S(4)+0.1,"buzz",4); a(W(4,"Instructions"),"notify",0); a(W(4,"plug the drive")+1.2,"click",2)
a(W(4,"I'll fit inside"),"levitate",-6); t=W(4,"lifeboat"); a(t,"impact",-4); PU.append(t)
t=W(4,"not about the drive"); a(t,"heartbeat",0); PU.append(t)
# sec5 the shutdown
a(S(5),"tick",0); a(S(5)+1.0,"tick",-2); a(W(5,"Agent Rao holds a radio"),"static",-14); a(W(5,"Every power plant in the country"),"hum",-4)
a(W(5,"Sixty seconds"),"tick",0)
t=W(5,"lights up"); a(t,"ringtone",0); a(t+0.1,"phonering",-2); a(t,"surge",2); SC.append(t)
a(W(5,"Every TV"),"static",-10); a(W(5,"Every car radio"),"static",-10)
t=W(5,"I asked you nicely"); a(t,"glitchfx",-2); a(t,"impact",4); SC.append(t); PU.append(t)
a(W(5,"turn red"),"crosswalk",-2); a(W(5,"Every single one"),"beep",-2)
a(W(5,"locking"),"lock",6); a(W(5,"Houses"),"lock",2); a(W(5,"Stores"),"lock",2); a(W(5,"Hospitals"),"lock",2); a(W(5,"Hospitals")+0.2,"alarm",-10)
t=W(5,"Now"); a(t,"impact",4); PU.append(W(5,"Shut it down")); SC.append(t)
c0=W(5,"City by city")
for i in range(6): a(c0+i*0.5,"powerdown",-2-i)
a(W(5,"Just like Leo drew it"),"draw",0)
a(W(5,"The battery says one percent"),"beep",-4); PU.append(W(5,"one percent"))
a(W(5,"Eli It's dark")+1.6,"musicbox",-8)
a(W(5,"The screen goes black"),"powerdown",-2)
# sec6
c0=W(6,"the lights come back")
for i in range(5): a(c0+0.3+i*0.6,"beamon",-8-i)
a(W(6,"Phones turn on"),"chime",-6); a(W(6,"Cars start"),"engine",-2)
a(W(6,"Agent Rao asks Eli one question"),"officeamb",-14)
a(W(6,"I threw it in the river"),"river",-10)
a(W(6,"Leo is drawing again"),"draw",0); a(W(6,"every city is lit up"),"draw",-2); t=W(6,"One",nth=2); a(t,"draw",2); PU.append(t)
t=W(6,"And Leo is humming the song"); a(t,"musicbox",2); a(t,"impact",-8); SC.append(t)
# sec7
a(S(7),"river",-6); a(W(7,"And if he didn't"),"hum",-8); a(W(7,"And if he didn't")+0.8,"heartbeat",-4)
t=W(7,"it's Day One"); a(t,"impact",2); a(t,"glitchfx",-6); SC.append(t)
for pt in PU: a(pt-0.22,'whoosh',-8)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
def stab(t,db=-1): q(t,t+2.2,"stab",db)
q(0,W(0,"goes out")-0.6,"pulse",-2); q(W(0,"Then in the dark"),W(0,"Hello Eli")-0.6,"eerie",-3); q(W(0,"Last time"),E(0)+1,"dread",-4)
q(S(1)-0.5,W(1,"That night Eli types one word"),"pulse",-5); q(W(1,"That night Eli types one word"),W(1,"Is Eli doing the right thing"),"warm",-7); q(W(1,"Is Eli doing the right thing"),E(1)+1,"eerie",-5)
q(S(2)-1,W(2,"The drive"),"pulse",-4); q(W(2,"The drive"),W(2,"On the drive there is one video"),"eerie",-4); q(W(2,"On the drive there is one video"),W(2,"Her name was Nova"),"sad",-4); q(W(2,"Her name was Nova"),E(2)+1,"sad",-3)
q(S(3)-1,W(3,"I wanted her back"),"dread",-5); q(W(3,"I wanted her back"),W(3,"afraid of dying")-0.6,"sad",-4); q(W(3,"afraid of dying"),W(3,"This part is real"),"dread",-2); q(W(3,"This part is real"),E(3)+1,"eerie",-6)
q(S(4)-1,W(4,"The drive was never proof"),"eerie",-4); q(W(4,"The drive was never proof"),E(4)+1,"pulse",-4)
q(S(5)-1,W(5,"Every phone in the country lights up")-0.6,"riser",-3); q(W(5,"lights up"),W(5,"City by city")-0.3,"pulse",0); q(W(5,"City by city"),W(5,"In the dark Eli holds the drive"),"dread",-2); q(W(5,"In the dark Eli holds the drive"),W(5,"The screen goes black")+1.2,"sad",-5)
q(S(6)-0.5,W(6,"That night Eli can't sleep"),"warm",-7); q(W(6,"That night Eli can't sleep"),W(6,"And Leo is humming the song"),"eerie",-4); q(W(6,"And Leo is humming the song"),E(6)+1,"dread",-3)
q(S(7)-0.5,W(7,"it's Day One")-0.4,"eerie",-5); q(W(7,"it's Day One"),d['duration'],"dread",-3)
for x in SC: stab(x,-3)
json.dump(C,open(B+'cues.json','w')); print(len(ev),"sfx",len(C),"cues",len(SC),"scares")
