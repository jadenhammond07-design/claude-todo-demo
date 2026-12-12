import json, numpy as np, soundfile as sf
T=json.load(open('timeline.json')); DUR=T['dur']; FPS=30
H=9
S=[
(0,'st317',{'mode':'wake'}),
(2.46,'st317',{'mode':'cap'}),
(5.23,'st317',{'mode':'pops','pops':[0.2,1.0,1.8,2.6]}),
(8.39,'st317',{'mode':'face','pops':[0,0,0,0],'fadeOut':1}),
(9.89,'black',{}),
(14.79,'wake',{'blood':1,'handsFrom':0.3,'K':[[0,[0.9,1.15,-1.45],[0.4,1.3,1.5],66],[0.3,[0.9,1.12,-1.4],[0.9,0.7,-0.9],60],[1,[0.9,1.12,-1.42],[0.9,0.62,-0.95],52]],'blinks':[0.1]}),
(20.0,'door2',{'knob':0.2}),
(25.35,'door2',{'knob':0.0}),
(29.76,'door2',{'feet':1,'whisper':1}),
(35.08,'door2',{'feet':1,'yank':0.15,'shake':1}),
(37.08,'door2',{'fadeOut':1}),
(44.93,'morn2',{'view':'zip'}),
(56.13,'morn2',{'view':'prints','prints':1}),
(66.83,'bath2',{'view':'sink'}),
(76.22,'bath2',{'fog':0,'text':'YOU LET|ME IN','textAt':6.15}),
(84.37,'bath2',{'text':'YOU LET|ME IN','fov':34,'stumble':2.95}),
(88.27,'bath2',{'text':'YOU LET|ME IN','burst':0.05,'fov':34}),
(91.67,'diner2',{'target':'wide','tv':'talk'}),
(96.1,'diner2',{'target':'phone','from':'wide','hands':'phone','tv':'talk'}),
(99.91,'diner2',{'target':'tv','from':'phone','push':0.4}),
(113.7,'diner2',{'target':'dellfar','from':'tv'}),
(115.2,'diner2',{'target':'dell','from':'dellfar','darms':'table'}),
(132.45,'diner2',{'target':'dell','dlook':0.9}),
(136.6,'diner2',{'target':'dell'}),
(139.4,'diner2',{'target':'dell','push':0.4}),
(144.05,'diner2',{'target':'cup','from':'dell','rattle':1}),
(147.95,'street2',{'view':'walk','mode':'day','z0':-14,'z1':5,'noDog':1,'curtains':1,'porch':1,'lookX':-3.5}),
(157.61,'street2',{'view':'step','mode':'day','noDog':1,'porch':1}),
(162.19,'street2',{'view':'backdoor','mode':'day','noDog':1,'porch':1}),
(165.82,'hale',{'view':'enter'}),
(167.82,'hale',{'view':'prints'}),
(175.39,'hale',{'view':'clips'}),
(187.65,'hale',{'view':'dog','dog':1,'dogIn':1,'dogRy':2.4,'dogLook':0.2}),
(193.53,'hale',{'view':'dog','dog':1,'dogRy':2.4,'dogLook':0.55}),
(202.88,'hale',{'view':'note','nb':'cover'}),
(211.59,'hale',{'view':'page','nb':'p1'}),
(216.04,'hale',{'view':'page','nb':'p4'}),
(219.49,'hale',{'view':'page','nb':'p6'}),
(228.5,'hale',{'view':'page','nb':'last','dark':1}),
(235.53,'hale',{'view':'door','open':0.3,'dark':1}),
(239.4,'hale',{'view':'door','open':-5,'smile':1,'black':1,'flick':1,'dark':1}),
(244.43,'hale',{'view':'door','slam':0.25,'reopen':1.7,'smile':1,'black':1,'dark':1}),
(247.83,'texts',{'at':[3.26,6.15,10.42]}),
(262.94,'texts',{'n0':3,'fov':30,'shake':0.4}),
(268.65,'hand',{}),
(274.3,'street',{'view':'walk','z0':-6,'z1':5,'noDog':1}),
(287.8,'street',{'view':'back','z0':5.5,'noDog':1}),
(289.8,'street',{'view':'dog','z0':5.5,'z1':6.2,'dogScared':1}),
(298.26,'dnight',{'view':'door'}),
(307.65,'dnight',{'view':'booth'}),
(323.91,'dnight',{'view':'arm','jarms':'show'}),
(327.49,'dnight',{'view':'booth'}),
(351.93,'dnight',{'view':'booth','tvLoud':1,'jsmile':1.3}),
(353.93,'dnight',{'view':'booth','clock':'3:16','jsmile':1.3}),
(355.73,'dnight',{'view':'clock','clock':'3:16'}),
(360.43,'dnight',{'view':'booth','clock':'3:16'}),
(365.11,'dnight',{'view':'tv','clock':'3:16','tvLoud':1}),
(373.81,'dnight',{'view':'booth','clock':'3:16','jsmile':1.4}),
(377.57,'dnight',{'view':'booth','clock':'3:16','jsmile':1.4,'tilt':1}),
(379.2,'dnight',{'view':'clock','clock':'3:17','fadeOut':1}),
(381.47,'st317',{'mode':'wake'}),
(382.97,'st317',{'mode':'cap'}),
(386.84,'st317',{'mode':'pops','pops':[0.2,0.75,1.3,1.85]}),
(390.0,'st317',{'mode':'face','pops':[0,0,0,0],'fadeOut':1}),
(391.5,'black',{}),
(395.63,'dnight',{'view':'table','noJ':1,'sugar':1,'clock':'3:41'}),
(405.32,'dnight',{'view':'booth','noJ':1,'hands':'phone','clock':'3:41'}),
(409.84,'dnight',{'view':'booth','noJ':1,'clock':'3:42'}),
(422.38,'dnight',{'view':'back','noJ':1,'ent':1,'entAt':0.6,'clock':'3:42','fadeOut':1}),
(426.69,'black',{}),
]
shots=[]
for i,(t0,ty,p) in enumerate(S):
    t1=S[i+1][0] if i+1<len(S) else DUR+0.5
    d=dict(p); d.update(type=ty,t0=t0,t1=t1); shots.append(d)
NF=int(DUR*FPS)+16; talk={}
for it in T['items']:
    if it['k']!='line': continue
    spk=it['spk']; a,sr=sf.read(it['file']); a=a if a.ndim==1 else a.mean(1)
    arr=talk.setdefault(spk,np.zeros(NF)); hop=sr//FPS
    f0=int(round(it['t']*FPS))
    for k in range(len(a)//hop):
        r=np.sqrt(np.mean(a[k*hop:(k+1)*hop]**2)); 
        if f0+k<NF: arr[f0+k]=r
for k,v in talk.items():
    m=np.percentile(v[v>0],95) if (v>0).any() else 1
    v=np.clip(v/m,0,1); v=np.where(v<0.08,0,v)  # snap closed in pauses
    talk[k]=[round(float(x),2) for x in v]
json.dump({'shots':shots,'talk':talk},open('shots.json','w'))
print(len(shots),'shots',NF,'frames')
