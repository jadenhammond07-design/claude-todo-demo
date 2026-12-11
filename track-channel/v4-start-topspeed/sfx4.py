import json, tl4
from tl4 import *
E=[]
def ev(t,s,db): E.append({'t':round(t,3),'sfx':s,'db':db})
for f in range(1,N):
    t=f/FPS; sh=[s for s in SHOTS if s[0]<=t<s[1]][0]
    for s in (sh[3] if sh[2]=='split' else (sh[3],)):
        if s=='D': continue
        c=STY[s]; p0=(TAU[f-1]*c+.05-.33)%.5; p1=(TAU[f]*c+.05-.33)%.5
        if p1<p0: ev(t,'stamp',-15 if sh[2]=='split' else -11)
for a,*_ in SHOTS[1:]: ev(a-.08,'whoosh',-10)
for t,s,db in [(0,'crowd',-20),(.14,'boom',-5),(.14,'impact',-6),(.59,'impact',-7),(1.48,'pop',-11),(3.1,'boom',-3),(3.1,'impact',-4),(3.1,'subdrop',-6),(3.5,'pop',-10),(4.74,'tick',-11),(5.52,'impact',-5),(6.29,'pop',-10),(8.47,'pop',-10),(9.82,'tick',-11),(10.4,'bigwhoosh',-8),(10.54,'pop',-11),(11.26,'heartbeat',-10),(11.89,'impact',-8),(12.61,'boom',-6),(14.07,'riser',-13),(14.13,'pop',-11),(15.37,'pop',-11),(16.13,'impact',-8),(17.97,'subdrop',-6),(17.97,'impact',-6),(20.17,'boom',-5),(20.17,'impact',-5),(20.94,'pop',-11),(22.72,'pop',-11),(23.45,'boom',-6),(23.55,'popin',-9)]:
    ev(t,s,db)
json.dump(E,open('sfx.json','w')); print(len(E))
