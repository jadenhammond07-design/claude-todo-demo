import sys; from PIL import Image, ImageDraw, ImageFilter
import eng, scenes, scenes2, race as RC
from eng import *
from face import face
def fin(cv,n): cv.resize((1280,720),Image.LANCZOS).save(f'thumb-{n}.jpg',quality=92)
# A: screaming face + TOO SMALL?
cv=scenes.bg('red').copy(); focus(cv,1.0,(0,0,0),r0=420,cx=1350)
f=face('M','scream',1.0,blink=False).resize((1250,1250)); cv.paste(f,(800,-20),f)
tracked(cv,(470,330),'DEAD',F('Anton',270),(255,255,255),stroke=12,rot=4); tracked(cv,(500,640),'LAST?',F('Anton',290),OR,stroke=14,rot=-3)
tracked(cv,(480,930),'THEY LAUGHED.',F('Anton',110),(255,255,255),stroke=8); fin(cv,'A')
# B: final race side shot, Micah edging Damon
r='F'; t=scenes.rd(r,97.5); C=SideCam(K=5000,hor=230,kind='night'); cv,h,_=race_side(r,t,RC.get(r,'M').pos(t)+.6,cam=C,ghost=2,only=['M','D','R4'])
speedlines(cv,1.,1.2); cv=vignette(cv,1.1)
tracked(cv,(W/2,170),'12.4 TO 10.31',F('Anton',220),(255,230,60),stroke=14)
fin(cv,'B')
# C: kneel + Damon standing
cv=scenes.s_shadow({'m':'talk'},2,3,{'t':2.0,'text':None}); tracked(cv,(W*.42,180),'"I\'LL SEE YOU',F('Anton',150),(255,255,255),stroke=10); tracked(cv,(W*.42,360),'NEXT MEET."',F('Anton',150),CR,stroke=10); fin(cv,'C')
