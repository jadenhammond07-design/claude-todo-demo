import json, math
FPS=30; DUR=24.75; N=int(DUR*FPS)
def eio(t): t=min(1,max(0,t)); return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
def L(a,b,u): return [x+(y-x)*u for x,y in zip(a,b)] if isinstance(a,list) else a+(b-a)*u
CAD=2.2; STY={'n':2.2,'e':2.35,'m':2.05}
# shots: (t0,t1,layout,styles,camkeys,slow-mo ranges)
SIDE_W=([-3.3,.86,.2],[0,.84,.1],34)   # split (wide) side
SHOTS=[
 (0,3.35,'split',('e','m'),[(0,[-3.0,.86,.5],[0,.84,.1],34),(3.35,[-3.3,.86,.0],[0,.84,.1],34)]),
 (3.35,6.0,'full','e',[(3.35,[-3.5,.95,1.0],[0,.9,.1],34),(6.0,[-3.6,.9,.2],[0,.9,.1],34)]),
 (6.0,8.1,'full','e',[(6.0,[-2.1,.4,.9],[0,.42,.1],38),(8.1,[-1.95,.38,.4],[0,.42,.1],38)]),
 (8.1,9.51,'full','e',[(8.1,[-3.9,.95,.4],[0,.95,.15],34),(9.51,[-4.1,.95,.0],[0,.95,.1],34)]),
 (9.51,12.0,'full','m',[(9.51,[-2.3,.85,2.5],[0,.92,0],34),(12.0,[-3.0,.82,1.6],[0,.9,0],34)]),
 (12.0,13.2,'full','m',[(12.0,[-2.1,.4,.9],[0,.42,.1],38),(13.2,[-1.95,.38,.5],[0,.42,.1],38)]),
 (13.2,14.79,'drive','m',[(13.2,[-3.6,.72,-.2],[0,.6,-.2],42),(14.79,[-3.5,.72,-.1],[0,.6,-.1],42)]),
 (14.79,21.95,'split',('e','m'),[(14.79,[-3.3,.86,.5],[0,.84,.1],34),(21.95,[-3.2,.86,-.3],[0,.84,.1],34)]),
 (21.95,DUR+.1,'full','n',[(21.95,[-2.7,.8,2.2],[0,.95,0],36),(23.4,[-3.3,.8,1.4],[0,.95,0],36),(24.8,[-3.6,.8,.9],[0,.95,0],36)]),
]
SLOW=[(6.05,8.05,.28),(12.05,13.15,.35)]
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
R=lambda v:[round(x,4) for x in v]
F=[]; SPEED=None
for f in range(N):
    t=f/FPS; sh=[s for s in SHOTS if s[0]<=t<s[1]][0]; a,b,lay,sty,K=sh
    c,l,fov=camAt(K,t); tau=TAU[f]; ta=TAU[int(round(a*FPS))]
    if lay=='drive':
        g=min(.6,(t-13.32)*.42) if t>=13.32 else 0
        F.append({'f':f,'pose':{'drive':round(max(0,g),4)} if t>=13.32 else {'hold':{'lean':112,'aw':-10,'handZ':-.025,'head':94}},'cam':R(c),'look':R(l),'fov':fov,'follow':1,'bulk':1.2,'size':[1080,1920],'pr':2}); continue
    for i,s in enumerate(sty if lay=='split' else (sty,)):
        st={'f':f+5000*i,'pose':{'run':round(tau,5),'style':s,'d0':round(ta,5)},'cam':R(c),'look':R(l),'fov':fov,'follow':1,'blocks':0,
            'size':[1080,960] if lay=='split' else [1080,1920],'pr':2}
        F.append(st)
json.dump(F,open('frames3.json','w')); print(N,len(F))
