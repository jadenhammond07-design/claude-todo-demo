import json, numpy as np, soundfile as sf
T=json.load(open('timeline.json')); DUR=T['dur']; FPS=30
H=9
S=[
(0,'d4',{'view':'booth','jsmile':1.2,'clock':'3:17'}),
(4.4,'dnight',{'view':'door','jsmile':1.2,'clock':'3:17'}),
(8.49,'d4',{'view':'jumpj','jsmile':1.6,'clock':'3:17'}),
(9.69,'d4',{'view':'jumpj','jsmile':1.6,'jblack':1,'clock':'3:17'}),
(12.06,'d4',{'view':'jumpj','jsmile':1.6,'jblack':1,'ent':1,'entAt':0.45,'shake':2.5,'tvLoud':1,'clock':'3:17','fadeOut':1}),
(13.56,'black',{}),
(17.96,'black',{}),
(25.13,'tday',{'view':'back'}),
(38.39,'tday',{'view':'face'}),
(46.62,'tday',{'view':'face','turnAt':0.2}),
(55.06,'tday',{'view':'back'}),
(61.69,'street2',{'view':'walk','mode':'dusk','z0':-14,'z1':6,'noDog':1}),
(65.47,'dellDoor',{'open':-2}),
(72.77,'dell4',{'view':'wide'}),
(74.77,'dell4',{'view':'dell'}),
(82.05,'dell4',{'view':'photos'}),
(84.84,'dell4',{'view':'dell','lean':1}),
(92.01,'dell4',{'view':'clock','time':'6:58'}),
(94.01,'dell4',{'view':'wide'}),
(96.75,'dell4',{'view':'dell'}),
(100.38,'dell4',{'view':'photos'}),
(109.27,'dell4',{'view':'dell'}),
(113.02,'dell4',{'view':'wide','flick':1}),
(119.39,'ph4',{'view':'chair'}),
(126.9,'ph4',{'view':'phone'}),
(135.5,'dnight',{'view':'door','jsmile':1.2,'clock':'3:14'}),
(143.02,'d4',{'view':'booth','jsmile':1.3,'acecup':1,'clock':'3:14'}),
(144.9,'d4',{'view':'hands','jsmile':1.3,'acecup':1,'clock':'3:14'}),
(146.4,'d4',{'view':'booth','jsmile':1.3,'acecup':1,'clock':'3:15'}),
(148.81,'d4',{'view':'jumpj','jsmile':1.5,'jblack':1,'acecup':1,'clock':'3:15'}),
(156.07,'d4',{'view':'table','jsmile':1.5,'sugar':'help','sugarAt':0.2,'acecup':1,'clock':'3:15'}),
(161.46,'d4',{'view':'booth','jsmile':1.5,'jblack':1,'acecup':1,'clock':'3:15','shake':1.5}),
(163.97,'d4',{'view':'jumpj','jsmile':1.6,'jblack':1,'acecup':1,'clock':'3:16'}),
(165.06,'d4',{'view':'clock','clock':'3:16','tvLoud':1,'jsmile':1.3}),
(167.06,'d4',{'view':'booth','jsmile':1.3,'acecup':1,'clock':'3:16'}),
(169.82,'d4',{'view':'hands','jsmile':1.3,'acecup':1,'clock':'3:16'}),
(175.8,'d4',{'view':'booth','jsmile':1.3,'acecup':1,'clock':'3:16'}),
(182.41,'d4',{'view':'clock','clock':'3:17','tvLoud':1,'jsmile':1.3}),
(183.91,'d4',{'view':'jumpj','jsmile':1.6,'jblack':1,'acecup':1,'clock':'3:17'}),
(186.47,'d4',{'view':'jumpj','jsmile':1.6,'jblack':1,'ent':1,'entAt':0.15,'shake':3,'out':[[0.5,1.5]],'flashes':[0.05,0.9,1.2],'clock':'3:17','tvLoud':1}),
(187.97,'d4',{'view':'hands','red':1,'shake':1.5,'jnormal':1,'jslump':99,'clock':'3:17','lid':0.3}),
(192.33,'d4',{'view':'booth','red':1,'jnormal':1,'jslump':99,'clock':'3:17'}),
(197.59,'d4',{'view':'hands','red':1,'move':0.1,'jnormal':1,'clock':'3:17'}),
(199.39,'d4',{'view':'booth','jnormal':1,'jslump':1.0,'clock':'3:18'}),
(203.68,'d4',{'view':'booth','jnormal':1,'clock':'3:18'}),
(207.96,'d4',{'view':'hands','red':1,'move':0.1,'jnormal':1,'clock':'3:18','shake':1.2}),
(212.41,'d4',{'view':'booth','red':1,'jnormal':1,'clock':'3:18','shake':2.5}),
(216.47,'d4',{'view':'dellb','dell':1,'dark2':1,'jnormal':1,'clock':'3:18'}),
(220.65,'d4',{'view':'dellwide','dell':1,'jnormal':1,'clock':'3:18'}),
(224.92,'d4',{'view':'dellb','dell':1,'jnormal':1,'clock':'3:19'}),
(236.88,'d4',{'view':'booth','dell':1,'jnormal':1,'red':1,'clock':'3:19'}),
(238.49,'d4',{'view':'dellb','dell':1,'jnormal':1,'clock':'3:19'}),
(243.43,'d4',{'view':'dellb','dell':1,'jnormal':1,'flashes':[0.05,0.35,0.7,1.1],'out':[[0.4,0.7],[1.15,1.5]],'shake':3,'clock':'3:19','tvLoud':1}),
(245.43,'d4',{'view':'booth','dell':1,'jnormal':1,'clock':'3:19'}),
(248.66,'d4',{'view':'dellb','dell':1,'dblack':0.3,'jnormal':1,'clock':'3:19'}),
(258.09,'d4',{'view':'walk','dell':1,'dblack':-5,'dwalk':0.0,'jnormal':1,'clock':'3:20'}),
(261.6,'dnight',{'view':'door','jsmile':0,'clock':'3:20','fadeOut':1}),
(266.28,'rosie',{'view':'booth','target':'wide'}),
(273.37,'rosie',{'target':'wide'}),
(277.55,'rosie',{'target':'cup'}),
(279.86,'rosie',{'target':'dellfar','push':0.6}),
(281.86,'rosie',{'target':'cup'}),
(286.22,'d4',{'view':'clock','clock':'3:17','noJ':1}),
(288.22,'d4',{'view':'win','noJ':1,'taps':[0.1,0.45,0.8],'sil':0.2,'clock':'3:17'}),
(292.85,'d4',{'view':'win','noJ':1,'taps':[0.0],'sil':-5,'print':0.25,'clock':'3:17'}),
(293.5,'d4',{'view':'win','noJ':1,'sil':-5,'print':-1,'out':[[1.1,9]],'clock':'3:17'}),
(296.9,'black',{}),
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
