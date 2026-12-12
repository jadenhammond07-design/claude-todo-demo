import json
E=[]
def a(t,s,db=0): E.append({"t":round(max(0,t),2),"sfx":s,"db":db})
def scare(t,s="jumpscare",db=7,rise=True):
    if rise: a(t-7.0,"tension_rise",2)
    a(t,s,db)
def pops(t0,ts):
    for x in ts: a(t0+x,"bulbpop",4); a(t0+x+0.02,"buzz",-6)
# cold open: street 3:17
a(0,"wind",-2); a(0.1,"breath",2); a(0.3,"heartbeat",0); a(2.5,"duuu",3); a(4.0,"heartbeat",2)
pops(5.23,[0.2,1.0,1.8,2.6]); a(5.3,"revswell",0)
scare(8.39,"jumpscare",8,rise=False); a(1.39,"tension_rise",0); a(8.4,"screech_sting",6); a(9.89,"boom",6); a(9.95,"glitch3",0)
# last time
a(14.8,"subdrop",0); a(20.0,"rattle",-2)
# night 3 door
a(25.4,"rattle",0); a(27.5,"creak",-2); a(29.8,"drone_dark",-4); a(31.6,"breath",-6)
scare(35.08,"jumpscare2",7); a(35.1,"run",-4)
a(37.2,"duuu",2); a(41.0,"birds",-14)
# morning
a(45.0,"birds",-12); a(49.5,"rattle",-6); a(56.2,"subdrop",0); a(57.8,"duuu",3); a(63.6,"heartbeat",2)
# blood / mirror
a(66.9,"sink",-2); a(67.0,"water",-6); a(70.0,"water",-6); a(73.3,"duuu",3); a(76.3,"drone_dark",-2); a(80.0,"revswell",0)
a(82.4,"screech_s",-2); a(84.4,"duuu",5)
scare(88.27,"shatter",6); a(88.3,"jumpscare",7); a(88.35,"bulbpop",4)
# diner day
a(91.7,"whoosh",0); a(96.2,"click",0); a(97.0,"ring",-10); a(99.9,"static",-14); a(108.1,"duuu",4); a(113.7,"drone_dark",-8)
a(132.5,"revswell",-2); a(139.4,"heartbeat",2)
a(141.4,"braam_screech",3); a(144.1,"rattle",-2); a(144.6,"subdrop",2)
# hale's house
[a(148.1+i*0.6,"woodsteps",-8) for i in range(14)]; a(152.9,"duuu",0)
a(158.0,"wind",-8); a(162.3,"creak",2); a(165.9,"creak",0); a(166.0,"wind",-10); a(174.5,"duuu",3)
a(175.4,"paper",-4); a(184.3,"subdrop",2); a(187.7,"growl",0); a(189.2,"whoosh",-6); a(193.6,"growl",2); a(196.0,"heartbeat",0); a(199.0,"breath",-6)
a(202.9,"paper",0); [a(211.6+x,"paper",-2) for x in (0,4.45,7.9,16.9)]; a(224.0,"drone_dark",0); a(232.4,"revswell",0)
scare(235.53,"creak",6,rise=True); a(235.6,"duuu",6)
a(239.4,"braam_screech",5); a(239.45,"jumpscare",6); a(239.5,"buzz",-2); a(242.0,"evillaugh2",-8)
a(244.68,"doorslam",8); a(244.7,"boom",4); a(246.1,"creak",2)
# texts
a(248.0,"notify",-2); a(251.1,"notify",0); a(254.0,"notify",0); a(258.25,"notify",2); a(258.3,"duuu",3); a(262.9,"heartbeat",0)
# night walk
a(268.7,"pencil",-4); [a(274.4+i*0.6,"woodsteps",-6) for i in range(10)]
[a(280.0+i*0.6,"woodsteps",-6) for i in range(3)]; [a(280.3+i*0.6,"woodsteps",-10) for i in range(3)]; a(282.2,"woodsteps",-10); a(287.0,"woodsteps",-10)
a(287.8,"whoosh",0); a(288.0,"duuu",3); a(290.0,"growl",-4)
# rosie's at midnight
a(298.3,"lock",-2); a(298.6,"creak",-2); a(298.4,"static",-16); a(300.0,"static",-18); a(307.7,"woodsteps",-8)
a(323.9,"subdrop",0); a(345.4,"subdrop",2); a(346.5,"duuu",4)
a(351.9,"static",-8); a(352.0,"revswell",2); a(354.0,"buzz",-2); a(355.8,"duuu",6); a(360.5,"heartbeat",2)
a(373.9,"drone_dark",0); a(376.2,"revswell",2); a(377.6,"sink",2); a(379.2,"beep",0); a(379.25,"boom",4)
# 3:17 again
a(381.5,"wind",-2); a(381.6,"breath",2); a(382.0,"heartbeat",2)
pops(386.84,[0.2,0.75,1.3,1.85]); a(386.9,"revswell",2)
scare(390.0,"jumpscare2",8); a(390.05,"screech_sting",6)
a(391.5,"run",2); a(392.0,"breath",4); a(393.4,"heartbeat",2)
a(395.7,"lock",-2); a(396.0,"duuu",4); a(402.6,"subdrop",2)
a(405.4,"ringtone",-2); a(409.8,"click",0)
a(419.5,"duuu",4); a(422.4,"creak",4)
scare(422.98,"jumpscare",8); a(423.0,"braam_screech",5); a(424.4,"breath",-4)
a(426.69,"boom",8); a(426.7,"screech_sting",4); a(430.1,"drone_dark",-6); a(432.2,"evillaugh2",-6)
E.sort(key=lambda e:e['t']); json.dump(E,open('sfx.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":s,"e":e,"m":m,"db":db})
q(0,5.2,"dread",-2); q(5.2,8.4,"riser",-2); q(8.4,14.8,"dread",-2); q(14.8,25.3,"eerie",-6); q(25.3,35.1,"pulse",-2); q(35.1,45,"dread",-3)
q(45,66.8,"eerie",-6); q(66.8,76.2,"dread",-4); q(76.2,88.3,"pulse",-1); q(88.3,91.6,"dread",-2)
q(91.6,113.7,"eerie",-8); q(113.7,139.4,"dread",-5); q(139.4,147.9,"dread",-2)
q(147.9,165.8,"eerie",-6); q(165.8,202.9,"dread",-3); q(202.9,228.5,"eerie",-4); q(228.5,235.5,"riser",-2); q(235.5,247.8,"pulse",0)
q(247.8,268.6,"eerie",-5); q(268.6,279.7,"eerie",-6); q(279.7,298.2,"pulse",-3)
q(298.2,338,"dread",-5); q(338,351.9,"eerie",-3); q(351.9,374,"dread",-2); q(374,381.4,"riser",-2)
q(381.4,386.8,"dread",-2); q(386.8,390,"riser",-1); q(390,395.6,"pulse",0); q(395.6,419,"dread",-4); q(419,423,"riser",-2); q(423,435.1,"dread",-3)
for t in (8.4,35.1,88.3,141.4,239.4,244.7,355.8,390,423): q(t,t+2.2,"stab",-4)
json.dump(C,open('cues.json','w')); print(len(E),'sfx',len(C),'cues')
