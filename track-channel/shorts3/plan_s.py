# plan_s.py : vertical Shorts plan for core / lactic / plyo  -> <short>/shots.json, all 3D frames -> frames.json (f = short_index*10000 + frame)
import json, math
FPS=30
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)]
P={'S':([-3.9,1.0,.9],[0,1.15,.15],40),'SC':([-3.0,1.0,.8],[0,1.1,.1],40),'L':([-2.6,.45,.9],[0,.75,.1],44),
   'F3':([-2.5,.9,2.6],[0,1.1,0],40),'HO':([-.35,1.0,4.6],[0,1.15,0],34),'R3':([-2.3,1.3,-2.5],[0,1.1,.4],40),
   'T':([-1.7,1.1,1.2],[0,1.15,.2],40),'FT':([-1.7,.3,.8],[0,.45,.25],44)}
def _adj():
    for k,(c,l,f) in list(P.items()):
        sc=1.0 if k in ('T','FT') else 1.35
        c2=[l[i]+(c[i]-l[i])*sc for i in range(3)]; c2[2]-=.4; l2=[l[0],l[1],l[2]-.4]
        P[k]=(c2,l2,f)
_adj()
def mv(p,m):
    c,l,f=P[p]; c=list(c); l=list(l)
    if m is None: return (c,l,f)
    if m=='push': return (L(l,c,.82),l,f)
    if m=='pull': return (L(l,c,1.18),l,f)
    if m in P: return P[m]
SH={
'core':(('or','r'),{
 'hook':([('run','S','push',1,{})],[('title',0,'YOUR CORE',None),('title',1,'YOUR CORE','IS THE PROBLEM'),('core',1)]),
 'why':([('run','SC',None,1,{'rate':.5})],[('chain',0),('leak',1),('stamp',1,'ENERGY LEAK',(255,60,50))]),
 'leak':([('run','S','push',1,{'rate':.5})],[('hline',0,'hip1','HIPS HIGH'),('core',0),('card',0.8,'ALL POWER → TRACK',None)]),
 'cross':([('run','HO','push',1,{'rate':.5})],[('card',1,'RIGHT ARM + LEFT LEG',None),('cross',1),('core',2)]),
 'health':([('run','R3','F3',1,{'rate':.6})],[('tag',0,'back','LOWER BACK',-260,-120),('stat',1,'USAIN BOLT',['SCOLIOSIS','CORE WORK = PRIORITY'])]),
 'do':([('run','T',None,1,{'rate':.45})],[('list',0,'CORE · 3× A WEEK',[(1,'PLANKS'),(2,'DEAD BUGS'),(3,'PALLOF PRESSES'),(4,'HANGING LEG RAISES'),(5,'2–3 SETS EACH')])]),
 'cta':([('gfx','cta',None,1,{})],[]),
}),
'lactic':(('pu','r'),{
 'hook':([('run','F3','push',1,{'rate':.6})],[('title',0,'THE 300m BURN',None),('stamp',1,'NOT LACTIC ACID',(255,60,50))]),
 'myth':([('gfx','fuel',None,1,{})],[]),
 'real':([('gfx','acid',None,1,{})],[]),
 'train':([('run','S','push',1,{})],[('list',0,'TRAIN IT',[(1,'SPEED ENDURANCE'),(2,'150s + 300s'),(2,'RACE PACE'),(2,'LONG REST')])]),
 'recover':([('run','SC',None,1,{'rate':.35})],[('stamp',0,'DON\'T LIE DOWN',(255,60,50)),('card',1,'WALK · JOG EASY',None),('card',2,'CLEARS IT FASTER',570)]),
 'sore':([('gfx','clock',None,1,{})],[]),
 'relax':([('run','T',None,1,{'rate':.5})],[('title',0,'BONUS',None),('tag',1,'sh1','LOOSE SHOULDERS',260,-160)]),
 'cta':([('gfx','cta',None,1,{})],[]),
}),
'plyo':(('bl','b'),{
 'hook':([('run','L','push',1,{})],[('title',0,'GET FASTER',None),('big',1,'JUMP.')]),
 'what':([('run','FT',None,1,{'rate':.4})],[('list',0,'PLYOS',[(1,'BOUNDS'),(2,'POGO HOPS'),(3,'BOX JUMPS'),(4,'HURDLE HOPS')]),('stamp',5,'LEGS = SPRINGS',(255,106,0),1000)]),
 'spring':([('gfx','spring',None,1,{})],[]),
 'ground':([('run','FT','push',1,{'rate':.25})],[('contact',0,'< 0.10 s ON THE GROUND'),('card',1,'HIT HARD · GET OFF FAST',450)]),
 'power':([('run','S','push',1,{})],[('card',0,'MORE FORCE · LESS TIME',None),('stamp',1,'FORCE = FAST',(255,106,0))]),
 'how':([('run','SC',None,1,{'rate':.6})],[('list',0,'START HERE',[(0,'POGO HOPS + BOUNDS'),(1,'2× A WEEK'),(1,'80–100 CONTACTS'),(1,'WHEN FRESH'),(2,'QUALITY > QUANTITY')])]),
 'cta':([('gfx','cta',None,1,{})],[]),
}),
}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
frames=[]
for si,(name,(lk,B)) in enumerate(SH.items()):
    TL=json.load(open(f'{name}/tl.json')); shots=[]
    for bi,b in enumerate(TL['beats']):
        sh,ov=B[b['id']]; t0=0 if bi==0 else b['t0']; t1=b['t1']; acc=t0
        for i,(mode,cam,mvv,frac,ex) in enumerate(sh):
            a=acc; z=t1 if i==len(sh)-1 else acc+(t1-t0)*frac; acc=z
            f0=int(round(a*FPS)); f1=int(round(z*FPS))
            s={'beat':b['id'],'t0':a,'t1':z,'f0':f0,'f1':f1,'mode':mode,'bt0':b['t0'],'sent':b['sent'],'ov':ov,'ex':ex}
            if mode=='gfx': s['gfx']=cam; shots.append(s); continue
            shots.append(s)
            c0,l0,fv0=mv(cam,None); c1,l1,fv1=mv(cam,mvv) if mvv else (c0,l0,fv0); rate=ex.get('rate',1); sty=ex.get('sty','n'); n=f1-f0
            for k in range(n):
                u=eio(k/max(1,n-1)); c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u; tau=1.3+k/FPS*rate
                ph=tau*{'n':2.2,'e':2.35,'m':2.05}[sty]+.05
                frames.append({'f':si*10000+f0+k,'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':1,'size':[1080,1920],'pr':1,'nobk':1,
                  'look2':lk[0],'tlook':lk[1],'blocks':0,'pose':{'run':round(tau,5),'style':sty,'d0':1.3,'q':54},'_k':f"r{sty}{int(round(ph*54))%54:03d}"})
    json.dump(shots,open(f'{name}/shots.json','w'))
frames.sort(key=lambda s:(s['_k'],s['f']))
json.dump(frames,open('frames.json','w')); print('3D frames',len(frames))
