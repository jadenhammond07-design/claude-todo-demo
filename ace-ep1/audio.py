import json
E=[]
def a(t,s,db=0): E.append({"t":round(max(0,t),2),"sfx":s,"db":db})
def scare(t,s="jumpscare",db=7,rise=True):
    if rise: a(t-7.0,"tension_rise",2)
    a(t,s,db)
# cold open
a(0,"breath",2); a(0.3,"heartbeat",0); scare(2.9,"braam_screech",6,rise=False); a(5.2,"duuu",6); a(6.7,"boom",6); a(6.75,"glitch3",0)
# diner
a(11.4,"whoosh",0); a(27.2,"static",-12); a(42.05,"revswell",-2); a(45.6,"drone_dark",-6); a(56.4,"ding",0); a(56.9,"doorslam",-4)
# walk home
for i in range(10): a(61+i*0.62,"woodsteps",-6)
for t in (62.2,64.1,66.0,67.3): a(t,"bark",-2)
a(68.4,"growl",-4); a(74.86,"whoosh",0); a(75.6,"buzz",-4); a(78.3,"buzz",-4); a(80.39,"bulbpop",4); a(80.45,"powerdown",0); a(80.6,"duuu",2)
a(82.2,"lock",2); a(82.9,"lock",2)
a(83.73,"rainamb",-6); a(85.3,"rainamb",-8); a(84.2,"thunder",-2)
for x in (0.3,0.9,1.5): a(88.72+x,"knock",0)
a(90.72,"whoosh",-2); a(91.3,"duuu",5); a(96.3,"screech_s",-2)
# night 1
for i in range(5): a(99.6+i*1.0,"tick",-6)
a(103.2,"beep",-2); a(104.17,"heartbeat",2); a(106.0,"heartbeat",2); a(107.32,"creak",4); a(108.0,"creak",2); a(109.32,"drone_dark",0)
scare(113.6,"jumpscare",8); a(117.13,"crawl",2); a(117.4,"creak",2); a(118.3,"creak",0); a(119.0,"breath",0)
a(122.0,"revswell",2); a(123.9,"screech_sting",8); a(123.95,"braam_screech",4); a(124.9,"subdrop",4)
# morning
a(129.1,"alarm",-4); a(130.0,"birds",-10); a(145.63,"subdrop",0); a(149.1,"duuu",4); a(155.7,"splash",-6); a(160.4,"wind",-4); a(166.3,"screech_s",-4); a(167.6,"duuu",4)
# diner day 1
a(175.2,"whoosh",0); a(184.2,"evillaugh",-10); a(186.8,"click",0); a(188.2,"duuu",4); a(195.2,"heartbeat",0)
# hale
a(206.7,"gate",-2); a(214.9,"drone_dark",-6); a(223.6,"subdrop",0); a(229.1,"rattle",-2); for_=[a(231+i*0.6,"woodsteps",-6) for i in range(8)]
# night 2
a(240.4,"camclick",2); a(243.4,"beep",0); [a(244.8+i*1.0,"tick",-6) for i in range(3)]
a(250.6,"revswell",2); a(251.3,"breath",-2); a(252.6,"heartbeat",2); a(254.6,"subdrop",0)
# footage
a(256.6,"click",0); [a(258.7+i*1.2,"glitch2",-6) for i in range(3)]; a(262.6,"static",-10); a(262.65,"glitchfx",0); a(264.1,"drone_dark",0)
a(265.8,"crawl",2); scare(267.8,"jumpscare2",7); a(270.3,"creak",2); a(273.65,"braam_screech",4); a(275.3,"woodsteps",-4); a(276.0,"woodsteps",-4)
a(277.3,"glitch3",-2); a(280.5,"woodsteps",-4); a(281.2,"woodsteps",-4); a(284.6,"paper",0); a(286.0,"duuu",6); a(286.1,"chime",-8)
# forum
[a(291.6+i*0.5,"typing",-6) for i in range(4)]; a(301.1,"click",0); a(302.2,"drone_dark",-4); a(310.9,"heartbeat",2); a(312.5,"subdrop",2); a(317.9,"tick",-4)
# hale's house
[a(327.5+i*0.6,"woodsteps",-6) for i in range(5)]; a(331.3,"hum",-6); [a(339.6+i*0.55,"knock",2) for i in range(3)]
[a(342.4+i*0.6,"woodsteps",-6) for i in range(4)]; a(344.4,"creak",2); a(346.0,"duuu",5); scare(349.1,"evillaugh",2); a(355.0,"evillaugh2",-6)
a(357.2,"run",0); a(357.3,"heartbeat",2); a(358.4,"clang_s",-2)
# mirror
a(363.1,"sink",-2); a(363.6,"splash",-2); a(367.3,"drone_dark",-2); a(371.7,"revswell",2); a(372.9,"screech_s",2); scare(376.25,"shatter",6); a(376.27,"jumpscare",6)
[a(379.2+i*0.9,"drip",-2) for i in range(4)]
# jordan
a(383.4,"phonering",-6); a(391.1,"static",-14); a(399.6,"buzz",0); a(399.9,"bulbpop",0); a(400.0,"duuu",6); a(406.7,"woodsteps",-6); a(407.4,"woodsteps",-6)
a(412.4,"doorslam",-2); a(417.3,"beep",-2); a(417.4,"static",-14)
# night 3
a(427.6,"click",2); a(428.0,"rattle",-4); a(432.1,"water",-6); [a(436.5+i*0.8,"tick",-4) for i in range(3)]
a(438.9,"buzz",0); a(439.6,"bulbpop",-2); a(440.8,"revswell",2); a(443.9,"heartbeat",4); a(444.94,"sink",2); a(442.34,"tension_rise",2); a(449.3,"boom",4)
a(449.4,"breath",4); scare(451.85,"jumpscare",8,rise=False); a(454.7,"rattle",2)
for i in range(3): a(460.6+i*0.7,"knock",6)
a(464.9,"click",0); a(465.0,"powerdown",-2); a(466.3,"drone_dark",0); a(470.2,"lock",2); a(470.5,"rattle",0); a(472.2,"revswell",2)
a(475.49,"boom",8); a(475.5,"screech_sting",6); a(479.4,"duuu",4); a(482.6,"evillaugh2",-6)
E.sort(key=lambda e:e['t']); json.dump(E,open('sfx.json','w'))
C=[]
def q(s,e,m,db=0): C.append({"s":s,"e":e,"m":m,"db":db})
q(0,11.6,"dread",-2); q(11.6,42,"eerie",-8); q(42,60.8,"eerie",-4); q(60.8,74.8,"dread",-4); q(74.8,82,"pulse",-2); q(83.7,99.5,"dread",-3)
q(99.5,107,"eerie",-4); q(107,113.6,"pulse",0); q(113.6,126,"dread",0); q(129.1,145,"eerie",-8); q(145,175.4,"dread",-3)
q(175.4,206.7,"eerie",-6); q(206.7,237,"dread",-4); q(237,256.5,"eerie",-3); q(256.5,265.7,"dread",-3); q(265.7,291.4,"pulse",-1)
q(291.4,327.3,"eerie",-4); q(327.3,357,"dread",-2); q(357,363,"pulse",0); q(363,383.3,"dread",-2); q(383.3,399.5,"eerie",-5); q(399.5,427.2,"dread",-3)
q(427.2,442,"eerie",-4); q(442,449.3,"riser",-2); q(449.3,475.5,"pulse",-1); q(475.5,485,"dread",-3)
for t in (5.2,91.3,113.6,149.1,188.2,273.6,286,346,376.3,400,451.9,475.5): q(t,t+2.2,"stab",-4)
json.dump(C,open('cues.json','w')); print(len(E),'sfx',len(C),'cues')
