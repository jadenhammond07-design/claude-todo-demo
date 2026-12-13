import json, numpy as np, soundfile as sf
T=json.load(open('timeline.json')); DUR=T['dur']; FPS=30
H=9
S=[
(0,'over',{'fov':58}),
(3.12,'over',{'reach':0,'rd':5.5}),
(9.09,'over',{'r0':0.75,'reach':0,'rd':2.5,'fov':42}),
(11.66,'over',{'r0':1,'open':0.05,'fov':34,'fadeOut':1}),
(12.87,'black',{}),
(17.27,'black',{}),
(27.43,'wall',{}),
(36.77,'vid',{}),
(46.99,'wall',{'fov':40}),
(51.17,'wall',{'lower':0.1}),
(56.05,'wall',{'down':1,'fov':36}),
(66.95,'rosie',{'view':'booth','target':'wide'}),
(74.96,'rosie',{'view':'booth','target':'wide'}),
(77.97,'rosie',{'view':'napkin','target':'wide'}),
(83.7,'rosie',{'view':'jordan','target':'wide'}),
(85.51,'rosie',{'view':'booth','target':'wide'}),
(93.88,'street2',{'view':'walk','mode':'dusk','z0':-12,'z1':4,'noDog':1}),
(101.71,'dellDoor',{'open':0.2}),
(105.17,'dell',{'view':'wide'}),
(107.17,'dell',{'view':'photos'}),
(117.03,'dell',{'view':'dell'}),
(118.81,'dell',{'view':'clock','time':'6:58'}),
(120.81,'dell',{'view':'dell'}),
(136.02,'dell',{'view':'jordan'}),
(138.04,'dell',{'view':'dell'}),
(141.71,'dell',{'view':'dell','lean':1}),
(153.19,'dell',{'view':'dell'}),
(166.02,'dell',{'view':'dell','darms':'down'}),
(177.55,'dell',{'view':'jordan','jdown':1}),
(179.55,'dell',{'view':'wide','jdown':1}),
(189.5,'dell',{'view':'dell'}),
(195.44,'dell',{'view':'dell','flick':1,'dlook':0.9,'dlookAt':0.2}),
(199.25,'dell',{'view':'hall','doorOpen':1,'entAt':1.5,'flick':1}),
(206.96,'dell',{'view':'dell','dlook':0}),
(214.16,'wait',{'view':'room','time':'12:31'}),
(224.83,'wait',{'view':'jordan'}),
(228.26,'wait',{'view':'room','time':'12:58'}),
(237.44,'wait',{'view':'jordan'}),
(239.5,'wait',{'view':'clock','times':[[0,'1:12'],[1.5,'2:40']]}),
(243.4,'win3',{'view':'win','taps':[0.1,0.5,0.9,2.0,2.4]}),
(249.76,'win3',{'view':'room','jwalk':99}),
(253.78,'win3',{'view':'win','taps':[0.2,0.6]}),
(258.71,'win3',{'view':'room','jwalk':0.0}),
(261.35,'win3',{'view':'room','jwalk':-5,'grab':0.0,'print':0.6}),
(263.39,'win3',{'view':'win','print':-1}),
(267.87,'wait',{'view':'clock','time':'3:09'}),
(269.49,'wait',{'view':'room','hum':1,'time':'3:10'}),
(272.61,'wait',{'view':'jordan','hum':1,'scared':1,'jlook':0}),
(277.86,'wait',{'view':'jordan','tilt':1,'stand':1}),
(281.07,'black',{}),
(284.97,'bath3',{'wake':1,'fov':44,'fog':99}),
(289.39,'bath3',{'fov':38,'fog':99}),
(296.18,'bath3',{'fog':0,'text':'THANK|YOU','textAt':1.3}),
(302.39,'bath3',{'text':'THANK|YOU','fov':34,'stumble':2.0}),
(307.12,'turn',{'view':'run'}),
(310.29,'turn',{'view':'back'}),
(320.69,'turn',{'view':'face','turnAt':0.0}),
(322.69,'turn',{'view':'face','turnAt':-5,'dead':1.25}),
(323.98,'black',{}),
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
