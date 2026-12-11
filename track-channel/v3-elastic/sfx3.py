import json, tl3
from tl3 import *
E=[]
def ev(t,s,db): E.append({'t':round(t,3),'sfx':s,'db':db})
# footsteps from the run cycle (stance starts at phase .33/.83)
for f in range(1,N):
    t=f/FPS; sh=[s for s in SHOTS if s[0]<=t<s[1]][0]
    if sh[2]=='drive': continue
    for s in (sh[3] if sh[2]=='split' else (sh[3],)):
        c=STY[s]; p0=(TAU[f-1]*c+.05-.33)%.5; p1=(TAU[f]*c+.05-.33)%.5
        if p1<p0: ev(t,'stamp',-15 if sh[2]=='split' else -11)
for a,*_ in SHOTS[1:]: ev(a-.08,'whoosh',-10)
for t,s,db in [(0,'riser',-14),(.94,'impact',-6),(.94,'boom',-8),(1.94,'pop',-11),(3.98,'popin',-9),(4.35,'tick',-12),(5.22,'tick',-12),(6.0,'bigwhoosh',-8),(6.16,'heartbeat',-10),(6.98,'impact',-8),(8.21,'revswell',-10),(9.51,'boom',-6),(10.03,'impact',-6),(10.45,'pop',-10),(11.17,'tick',-12),(12.07,'heartbeat',-10),(13.35,'boom',-3),(13.35,'impact',-4),(13.35,'subdrop',-5),(14.79,'whoosh',-8),(15.47,'impact',-8),(15.47,'pop',-10),(17.27,'impact',-8),(17.27,'pop',-10),(20.01,'boom',-5),(20.01,'impact',-5),(20.47,'pop',-11),(21.25,'pop',-11),(21.95,'boom',-6),(22.03,'popin',-9)]:
    ev(t,s,db)
json.dump(E,open('sfx.json','w')); print(len(E))
