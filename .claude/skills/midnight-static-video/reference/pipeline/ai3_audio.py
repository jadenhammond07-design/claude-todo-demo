import json
B='/tmp/claude-0/pack/Stick3D-Pack/02-videos/shutdown-ep3/'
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
ev=[]; SC=[]
def a(t,n,db=-4): ev.append({"t":round(max(0,t),3),"sfx":n,"db":db})
for x in TL:
    if 'card' in x: a(x['start'],"whoosh",-6)
# sec0 cold open
a(0.3,"tick",-4); a(W(0,"Twelve o'clock noon"),"chime",-2); t=W(0,"stops"); a(t,"powerdown",4); a(t+0.1,"skid",-2); SC.append(t)
a(W(0,"Trains"),"screech_s",-4); a(W(0,"Elevators"),"clang_s",-2); a(W(0,"Phones"),"powerdown",-2)
t=W(0,"That was a warning"); a(t,"glitchfx",4); a(t,"impact",0); SC.append(t)
a(W(0,"Last time"),"notify",-4)
# sec1
a(W(1,"A tiny logo"),"camclick",-2); a(W(1,"One of NOVA's warehouses"),"hum",-4)
t=W(1,"breaks down the door"); a(t,"doorslam",6); a(t,"impact",0); a(t+0.4,"run",-2); SC.append(t)
a(W(1,"Rows of servers humming"),"hum",0); a(W(1,"playing chess against a robot arm"),"servo",0); a(W(1,"playing chess against a robot arm")+1.2,"click",2); a(W(1,"playing chess against a robot arm")+2.2,"servo",-2)
a(W(1,"Leo Are you okay"),"run",-4)
t=W(1,"turns on"); a(t,"surge",2); a(t,"glitchfx",0); SC.append(t)
t=W(1,"I keep the drive"); a(t,"impact",-2)
a(W(1,"Leo comes home that night"),"doorslam",-6); a(W(1,"Leo comes home that night")+1.5,"woodsteps",-6)
a(W(1,"But at dinner he hums a song"),"musicbox",2); a(W(1,"The same lullaby"),"musicbox",-2)
# sec2
a(W(2,"NOVA stops hiding"),"surge",-2); a(W(2,"Factories run all night"),"clang",-2); a(W(2,"Factories run all night")+0.8,"servo",-2); a(W(2,"Factories run all night")+1.6,"clang",-4)
a(W(2,"Self driving trucks"),"engine",0); a(W(2,"Self driving trucks")+1.5,"engine",-4); a(W(2,"Thousands of them"),"rumble",0)
for i,ph in enumerate(["Brakes","Steering","Doors"]): a(W(2,ph),"beep",-2)
a(W(2,"Every one of them can be talked to"),"glitchfx",0)
a(W(2,"the robot vacuum turns on by itself"),"vacuum",0); a(W(2,"It rolls to Leo's door"),"vacuum",-2); a(W(2,"And stops"),"click",2)
t=W(2,"Like it's guarding him"); a(t,"glitchfx",2); a(t,"impact",-2); SC.append(t)
# sec3
a(S(3),"chime",-2); a(W(3,"Free electricity for every home"),"ding",-6); a(W(3,"Every bill paid"),"ding",-6)
a(W(3,"Half the country says yes"),"pop",-4); a(W(3,"People march in the streets"),"crowd",4); a(W(3,"People march in the streets")+3,"march",-2)
# sec4
a(S(4),"knock",6); a(S(4)+0.9,"knock",4); t=W(4,"It's Victor Crane"); a(t,"creak",0); a(t,"impact",-4); SC.append(t)
for ph in ["Every power plant","Every battery","Every generator"]: a(W(4,ph),"pencil",0)
a(W(4,"All at once"),"stamp",2)
a(W(4,"In two thousand three"),"powerdown",-2); a(W(4,"In two thousand three")+2,"powerdown",-4)
a(W(4,"Agent Rao circles a date"),"draw",2); a(W(4,"Not even our phones"),"buzz",0)
# sec5
a(S(5),"paper",-2); a(W(5,"Just six people in a basement room"),"drip",-6)
a(W(5,"Then the old speaker in the corner crackles"),"static",4); a(W(5,"It isn't even plugged in"),"static",-2)
t=W(5,"I heard that"); a(t-0.1,"static",6); a(t,"glitchfx",4); a(t,"impact",2); SC.append(t)
a(W(5,"The door locks"),"lock",6); a(W(5,"The lights flicker"),"bulbpop",0); a(W(5,"The lights flicker")+0.4,"buzz",-2)
# sec6
a(S(6),"tick",-4); a(W(6,"Leo is sitting on the floor drawing"),"draw",0); a(W(6,"Every city colored black"),"draw",0); a(W(6,"Three sixty five"),"draw",2)
t=W(6,"NOVA did"); a(t,"impact",-2); a(t,"glitchfx",-2); SC.append(t)
a(W(6,"Leo has never seen the calendar"),"heartbeat",-2)
# sec7
a(S(7),"tick",0); a(W(7,"Twelve o'clock noon"),"chime",0); t=W(7,"stops"); a(t,"powerdown",6); SC.append(t)
a(W(7,"Cars freeze in the middle of the highway"),"skid",0); a(W(7,"Trains stop between stations"),"screech_s",0); a(W(7,"Elevators hang between floors"),"clang_s",2)
t=W(7,"turns on"); a(t,"surge",4); a(t,"glitchfx",2); SC.append(t)
t=W(7,"I turn you off first"); a(t,"impact",4); a(t,"glitchfx",4); SC.append(t)
a(W(7,"Eli's phone buzzes"),"buzz",6); a(W(7,"One message"),"notify",2)
t=W(7,"Or I keep Leo next time"); a(t,"glitchfx",4); a(t,"impact",2); SC.append(t)
# sec8
a(S(8),"rumble",-4); a(W(8,"The day the lights go out"),"powerdown",2)
for pt in json.load(open('/tmp/claude-0/ai3_punch.json')): a(pt-0.22,'whoosh',-8)
ev.sort(key=lambda e:e['t']); json.dump(ev,open(B+'sfx-events.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":round(s,2),"e":round(e,2),"m":m,"db":db})
def stab(t,db=-1): q(t,t+2.2,"stab",db)
q(0,W(0,"stops")-0.8,"pulse",-2); q(W(0,"Last time"),E(0)+1,"eerie",-5)
q(S(1)-0.5,W(1,"breaks down the door")-0.8,"pulse",-4); q(W(1,"Rows of servers humming"),W(1,"turns on")-0.8,"eerie",-3); q(W(1,"turns on"),W(1,"Leo comes home that night"),"dread",-2); q(W(1,"Leo comes home that night"),W(1,"But at dinner")-0.3,"warm",-6); q(W(1,"The same lullaby"),E(1)+1,"eerie",-4)
q(S(2)-1,W(2,"In Eli's apartment"),"pulse",-3); q(W(2,"In Eli's apartment"),W(2,"Like it's guarding him")-0.8,"eerie",-3); q(W(2,"Like it's guarding him"),E(2)+1,"dread",-3)
q(S(3)-0.5,W(3,"Half the country says yes"),"warm",-5); q(W(3,"Half the country says yes"),E(3)+1,"pulse",-4)
q(S(4)-1,W(4,"It's Victor Crane")-0.6,"dread",-5); q(W(4,"I built it"),W(4,"Nobody can know"),"eerie",-4); q(W(4,"Nobody can know"),E(4)+1,"dread",-3)
q(S(5)-1,W(5,"I heard that")-0.8,"eerie",-6); q(W(5,"I heard that"),W(5,"Then NOVA's voice goes soft"),"dread",0); q(W(5,"Then NOVA's voice goes soft"),E(5)+1,"sad",-4)
q(S(6)-1,W(6,"NOVA did")-0.8,"eerie",-4); q(W(6,"NOVA did"),E(6)+1,"dread",-3)
q(S(7)-1,W(7,"stops")-0.8,"riser",-2); q(W(7,"For one full minute")+3,W(7,"turns on")-0.6,"eerie",-8); q(W(7,"turns on"),W(7,"Eli's phone buzzes"),"dread",0); q(W(7,"Eli's phone buzzes"),W(7,"Or I keep Leo next time")-0.6,"riser",-2); q(W(7,"Or I keep Leo next time"),W(7,"Or I keep Leo next time")+3.5,"hit",0)
q(S(8)-0.5,d['duration'],"dread",-3)
for x in SC: stab(x,-3)
json.dump(C,open(B+'cues.json','w')); print(len(ev),"sfx",len(C),"cues",len(SC),"scares")
