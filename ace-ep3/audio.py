import json
E=[]
def a(t,s,db=0): E.append({"t":round(max(0,t),2),"sfx":s,"db":db})
def scare(t,s="jumpscare",db=7,rise=True):
    if rise: a(t-7.0,"tension_rise",2)
    a(t,s,db)
# cold open over the couch
a(0,"hum",-10); a(0.1,"breath",0); a(0.4,"heartbeat",0); a(3.1,"drone_dark",-2); a(4.6,"duuu",3); a(7.1,"heartbeat",3); a(9.1,"revswell",0)
scare(11.66,"jumpscare",8,rise=False); a(4.66,"tension_rise",1); a(11.68,"screech_sting",6); a(12.87,"boom",7); a(12.95,"glitch3",0)
# last time / 3:19
a(17.3,"subdrop",0); a(27.4,"surge",-2); a(27.5,"breath",2); a(36.8,"click",-2); a(38.3,"static",-14); a(41.9,"drone_dark",-4); a(47.0,"duuu",3); a(51.2,"subdrop",-2)
a(60.3,"heartbeat",-2); a(62.9,"duuu",2)
# rosie's day
a(66.95,"whoosh",-2); a(67.0,"officeamb",-16); a(72.4,"subdrop",-2); a(78.0,"paper",0); a(79.5,"duuu",2); a(90.1,"subdrop",2); a(91.5,"duuu",4)
# birch lane
a(93.9,"wind",-6); [a(94.0+i*0.6,"woodsteps",-8) for i in range(12)]; a(101.7,"creak",2); a(101.8,"duuu",3); a(105.2,"tick",-10)
a(115.3,"duuu",5); a(118.8,"tick",-4); a(119.8,"tick",-4); a(120.8,"drone_dark",-4); a(128.5,"subdrop",2); a(138.0,"revswell",-2)
a(143.7,"heartbeat",0); a(155.0,"duuu",3); a(161.2,"subdrop",2); a(166.0,"duuu",5); a(174.9,"braam_screech",2)
a(189.5,"drone_dark",-2); a(192.7,"duuu",4)
a(195.44,"buzz",-2); a(195.5,"bulbpop",-2); a(196.0,"tension_rise",0)
scare(200.75,"jumpscare2",7,rise=False); a(200.8,"screech_sting",4); a(201.3,"creak",-2); a(206.9,"heartbeat",0); a(210.9,"doorslam",4)
# the wait
a(214.2,"whoosh",-4); a(216.5,"hum",-12); a(222.0,"tick",-12); a(228.3,"drone",-12); a(239.5,"tick",-6); a(241.0,"beep",-6); a(242.6,"beep",-6)
[a(243.4+x,"knock",-2) for x in (0.1,0.5,0.9,2.0,2.4)]; a(244.9,"drone_dark",-2); a(249.8,"duuu",4); [a(253.8+x,"knock",0) for x in (0.2,0.6)]
a(253.8,"tension_rise",-2); a(258.7,"woodsteps",-6); a(259.3,"woodsteps",-6)
scare(261.35,"jumpscare",6,rise=False); a(261.4,"impact",4); a(261.95,"screech_s",-2); a(263.4,"breath",2); a(264.5,"heartbeat",2)
a(267.9,"beep",-4); a(269.5,"hum",-2); a(271.1,"buzz",0); a(272.6,"duuu",3); a(275.9,"revswell",2); a(277.9,"riser",0); a(279.9,"subdrop",4); a(281.07,"boom",4)
# bathroom 3:17
a(285.0,"glitch3",-2); a(285.1,"breath",0); a(289.4,"hum",-14); a(296.2,"drone_dark",-2); a(298.0,"revswell",0); a(301.1,"duuu",4)
a(302.4,"tension_rise",-2); a(305.7,"run",2); a(307.1,"wind",-2); a(308.6,"heartbeat",2)
a(313.1,"drone_dark",-2); a(318.8,"revswell",2)
scare(320.69,"braam_screech",5,rise=False); a(321.5,"jumpscare2",7); a(322.7,"evillaugh2",-6); a(324.0,"powerdown",4); a(324.0,"boom",7); a(324.1,"screech_sting",3)
a(327.4,"drone_dark",-6)
E.sort(key=lambda e:e['t']); json.dump(E,open('sfx.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":s,"e":e,"m":m,"db":db})
q(0,4.6,"dread",-2); q(4.6,11.7,"riser",-2); q(11.7,17.3,"dread",-2); q(17.3,27.4,"eerie",-6); q(27.4,51,"dread",-5); q(51,66.9,"eerie",-6)
q(66.9,93.8,"eerie",-8); q(93.8,118.8,"eerie",-6); q(118.8,143.7,"dread",-5); q(143.7,177.5,"pulse",-4); q(177.5,195.4,"dread",-4); q(195.4,200.7,"riser",-2); q(200.7,214.1,"dread",-2)
q(214.1,243.4,"eerie",-7); q(243.4,253.8,"dread",-3); q(253.8,261.3,"riser",-1); q(261.3,269.5,"dread",-3); q(269.5,281,"pulse",-2)
q(281,296.2,"eerie",-5); q(296.2,302.4,"dread",-3); q(302.4,307.1,"riser",-1); q(307.1,320.7,"pulse",-1); q(320.7,327.4,"dread",-1); q(327.4,336.2,"dread",-4)
for t in (11.7,200.7,261.3,320.7,324.0): q(t,t+2.2,"stab",-4)
json.dump(C,open('cues.json','w')); print(len(E),'sfx',len(C),'cues')
