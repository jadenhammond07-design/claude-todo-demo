import json, math
FPS=30
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)]
P={'S':([-3.9,1.0,.9],[0,1.15,.15],40),'SC':([-3.0,1.0,.8],[0,1.1,.1],40),'L':([-2.6,.45,.9],[0,.75,.1],44),
   'F3':([-2.5,.9,2.6],[0,1.1,0],40),'HO':([-.35,1.0,4.6],[0,1.15,0],34),'R3':([-2.3,1.3,-2.5],[0,1.1,.4],40)}
for k,(c,l,f) in list(P.items()):
    c2=[l[i]+(c[i]-l[i])*1.35 for i in range(3)]; c2[2]-=.4; P[k]=(c2,[l[0],l[1],l[2]-.4],f)
def mv(p,m):
    c,l,f=P[p]
    if m=='push': return (L(l,c,.82),l,f)
    if m in P: return P[m]
    return (c,l,f)
LK={'hook':('or','r'),'r5':('gr','g'),'r4':('bl','b'),'r3':('pu','r'),'r2':('or','r'),'r1':('gr','g'),'hm':('bl','b'),'cta':('or','r')}
SHT={'hook':[('S','push',.5,'n'),('HO','push',.5,'n')],'r5':[('SC','push',.5,'m'),('F3','push',.5,'m')],'r4':[('R3','F3',.5,'e'),('HO','push',.5,'e')],
     'r3':[('S','push',.5,'m'),('L','push',.5,'m')],'r2':[('F3','push',.34,'e'),('SC','push',.33,'e'),('HO','push',.33,'e')],
     'r1':[('S','push',.34,'e'),('HO','push',.33,'e'),('F3','push',.33,'e')],'hm':[('L','push',1,'n')],'cta':[('HO','push',1,'n')]}
TL=json.load(open('tl.json')); shots=[]; frames=[]
for bi,b in enumerate(TL['beats']):
    t0=0 if bi==0 else b['t0']; t1=b['t1']; acc=t0; lk=LK[b['id']]
    for i,(cam,m,frac,sty) in enumerate(SHT[b['id']]):
        a=acc; z=t1 if i==len(SHT[b['id']])-1 else acc+(t1-t0)*frac; acc=z
        f0=int(round(a*FPS)); f1=int(round(z*FPS))
        shots.append({'beat':b['id'],'t0':a,'t1':z,'f0':f0,'f1':f1,'bt0':b['t0'],'sent':b['sent']})
        c0,l0,fv0=mv(cam,None); c1,l1,fv1=mv(cam,m); n=f1-f0; rate=.6 if b['id'] in ('hm','cta') else .8
        for k in range(n):
            u=eio(k/max(1,n-1)); c=L(c0,c1,u); l=L(l0,l1,u); fv=fv0+(fv1-fv0)*u; tau=1.3+k/FPS*rate
            ph=tau*{'n':2.2,'e':2.35,'m':2.05}[sty]+.05
            frames.append({'f':f0+k,'cam':[round(x,4) for x in c],'look':[round(x,4) for x in l],'fov':round(fv,3),'follow':1,'size':[1080,1920],'pr':1,'nobk':1,
              'look2':lk[0],'tlook':lk[1],'blocks':0,'pose':{'run':round(tau,5),'style':sty,'d0':1.3,'q':54},'_k':f"r{sty}{int(round(ph*54))%54:03d}"})
frames.sort(key=lambda s:(s['_k'],s['f']))
json.dump(shots,open('shots.json','w')); json.dump(frames,open('frames.json','w')); print(len(frames))
