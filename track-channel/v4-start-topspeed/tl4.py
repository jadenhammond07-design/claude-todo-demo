import json, math
FPS=30; DUR=26.65; N=int(DUR*FPS)
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)] if isinstance(a,list) else a+(b-a)*u
CAD=2.2; STY={'n':2.2,'e':2.35,'m':2.05}
SETP={'lean':112,'aw':-10,'handZ':-.025,'head':94}
DRV_W=[(0,[-3.0,.7,-.1],[0,.58,-.1],34),(3,[-3.1,.7,.2],[0,.62,.2],34)]
SHOTS=[
 (0,2.9,'split',('D','n'),[(0,[-3.3,.86,.3],[0,.84,.1],34),(2.9,[-3.3,.86,-.2],[0,.84,.1],34)]),
 (2.9,7.96,'drive','D',[(2.9,[-3.6,.72,-.3],[0,.6,-.3],42),(4.7,[-3.5,.72,-.1],[0,.6,-.1],42),(7.96,[-3.2,.7,.2],[0,.62,0],42)]),
 (7.96,10.4,'full','n',[(7.96,[-3.6,.95,.9],[0,.9,.1],34),(10.4,[-3.7,.92,.0],[0,.9,.1],34)]),
 (10.4,12.6,'full','n',[(10.4,[-2.7,.5,1.0],[0,.5,.1],40),(12.6,[-2.5,.48,.5],[0,.5,.1],40)]),
 (12.6,14.07,'full','n',[(12.6,[-2.3,.85,2.5],[0,.92,0],34),(14.07,[-2.9,.82,1.7],[0,.92,0],34)]),
 (14.07,20.17,'full','n',[(14.07,[-4.8,1.0,.6],[0,1.6,.1],34),(20.17,[-4.8,1.0,-.4],[0,1.6,.1],34)]),
 (20.17,23.45,'split',('D','n'),[(20.17,[-3.3,.86,.4],[0,.84,.1],34),(23.45,[-3.3,.86,-.2],[0,.84,.1],34)]),
 (23.45,DUR+.1,'full','n',[(23.45,[-2.7,.8,2.2],[0,.95,0],36),(DUR+.1,[-3.3,.8,1.4],[0,.95,0],36)]),
]
SLOW=[(10.45,12.55,.28)]
def sf(t):
    v=1
    for a,b,s in SLOW:
        if a-.15<=t<=b+.15: v=min(v,L(1,s,eio(min((t-a+.15)/.3,(b+.15-t)/.3))))
    return v
TAU=[0]
for f in range(1,N+1): TAU.append(TAU[-1]+sf((f-.5)/FPS)/FPS)
def camAt(K,t):
    if t<=K[0][0]: return K[0][1:]
    for i in range(len(K)-1):
        if K[i][0]<=t<=K[i+1][0]:
            u=eio((t-K[i][0])/(K[i+1][0]-K[i][0])); return [L(K[i][j],K[i+1][j],u) for j in (1,2,3)]
    return K[-1][1:]
def driveG(t,a):
    if a<1: return min(1.12,max(0,(t-.14)*.4))
    if a<3: return min(1.12,max(0,(t-3.1)*.36/1.6)) if t<4.7 else min(1.12,.36+(t-4.7)*.235)
    return min(1.12,max(0,(t-20.17)*.35))
R=lambda v:[round(x,4) for x in v]
F=[]
for f in range(N):
    t=f/FPS; sh=[s for s in SHOTS if s[0]<=t<s[1]][0]; a,b,lay,sty,K=sh
    c,l,fov=camAt(K,t); tau=TAU[f]; ta=TAU[int(round(a*FPS))]
    for i,s in enumerate(sty if lay=='split' else (sty,)):
        size=[1080,960] if lay=='split' else [1080,1920]
        if s=='D':
            g=driveG(t,a); cc,ll,ff=(camAt(DRV_W,t-a) if lay=='split' else (c,l,fov))
            pose={'drive':round(g,4)} if (g>0 or t>=3.1 and a>=1) else {'hold':SETP}
            F.append({'f':f+5000*i,'pose':pose,'cam':R(cc),'look':R(ll),'fov':ff,'follow':1,'size':size,'pr':2})
        else:
            F.append({'f':f+5000*i,'pose':{'run':round(tau,5),'style':s,'d0':round(ta,5)},'cam':R(c),'look':R(l),'fov':fov,'follow':1,'blocks':0,'size':size,'pr':2})
json.dump(F,open('frames4.json','w')); print(N,len(F))
