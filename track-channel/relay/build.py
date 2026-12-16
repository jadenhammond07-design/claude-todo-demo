# builds scenes.json (one entry per spoken sentence) for the 4x100 relay video
import json, re
TL=json.load(open('tl.json')); sent=[e for e in TL['tl'] if 'text' in e]
T=lambda a,b='',**k:dict(t='title',a=a,b=b,**k)
R=lambda a,b='':dict(t='roast',a=a,b=b)
O=lambda hl:dict(t='oval',hl=hl)
Z=lambda m,**k:dict(t='zone',m=m,**k)
A=lambda m:dict(t='arm',m=m)
ST=lambda v,l,s='':dict(t='stat',v=v,l=l,s=s)
WD=lambda w:dict(t='word',w=w)
NUM=lambda n,a:dict(t='num',n=n,a=a)
HOOK=['WHO RUNS WHICH LEG','THE PERFECT HANDOFF','WHEN TO PUT YOUR ARM BACK','WHEN TO LET GO','WHY CHEMISTRY WINS']
L1=['QUICK REACTION','EXPLOSIVE FIRST 10 STEPS','STAYS ON THE INSIDE']
KN=['THEIR SPEED','WHERE THE GO MARK GOES','HOW THEY CALL IT','IF THEY DIE AT THE END']
RUN=['NO LOOKING BACK','NO CELEBRATING','RUN.']
CK=['LEG 1 · BEST STARTER','LEG 2 · TOP SPEED + STRENGTH','LEG 3 · CURVE + TAKE & GIVE','LEG 4 · THE DOG','30M ZONE','GO MARK','LOUD CALL','ARM BACK LATE','FEEL THE GRIP','PRACTICE TILL BORING']
LS=lambda items,n,head='',auto=False:dict(t='list',items=items,n=n,head=head,auto=auto)
CH=lambda n:dict(t='check',items=CK,n=n)
P=lambda leg,name,tr:dict(t='profile',leg=leg,name=name,tr=tr)
S={
0:T('PARIS 2024 OLYMPICS',"TEAM USA · MEN'S 4x100"),
2:Z('dq',lab='USA · 1ST EXCHANGE'),3:dict(t='dq',a='TEAM USA',b='PASS OUTSIDE THE ZONE'),
4:ST('37.50','CANADA · OLYMPIC GOLD','PARIS 2024'),
5:T('THE TRUTH','ABOUT THE 4x100'),6:T('NOT THE 4 FASTEST','PEOPLE',strike=1),7:T('THE 4 BEST','TEAMMATES'),
8:O(0),9:LS(HOOK,1,'TODAY'),10:LS(HOOK,2,'TODAY'),11:LS(HOOK,3,'TODAY'),12:LS(HOOK,4,'TODAY'),13:LS(HOOK,5,'TODAY'),
14:T('DROPPING THE STICK?','STAY TO THE END'),15:R('THIS IS PROBABLY WHY','YOUR TEAM IS TRASH'),16:T("LET'S FIX IT."),
17:O(1),19:P(1,'THE STARTER',[['REACTION',98],['FIRST 10 STEPS',96],['CURVE RUNNING',86],['TOP SPEED',82]]),
21:T('YOUR FASTEST','IS NOT ALWAYS YOUR BEST STARTER'),22:dict(t='race',m='wake'),
24:T('REACTS TO THE GUN','LIKE IT INSULTED THEIR MOTHER'),25:LS(L1,1,'LEG 1 NEEDS'),26:LS(L1,2,'LEG 1 NEEDS'),27:LS(L1,3,'LEG 1 NEEDS'),
28:dict(t='hands',hl=0),29:dict(t='carry',hl=1),30:T('YOUR BEST STARTER','NOT YOUR BEST TALKER'),31:R('NEEDS 20M TO GET GOING?','WE KNOW HOW THIS ENDS'),
32:O(2),34:P(2,'THE BACK STRAIGHT',[['TOP SPEED',97],['STRENGTH',92],['SPEED ENDURANCE',95],['TAKE + GIVE',90]]),
36:Z('setup'),38:dict(t='carry',hl=2),40:T('TOP SPEED + STRENGTH','HOLD IT FOR A LONG TIME'),41:dict(t='race',m='die'),42:R('','NOT HERE.'),
43:dict(t='hands',hl=1),44:T('RECEIVE','+ GIVE'),46:R("NO LEG 2?",'YOU HAVE A PROBLEM'),
48:O(3),50:T('MOST UNDERRATED','LEG ON THE TEAM'),51:P(3,'THE SECOND CURVE',[['CURVE SKILL',97],['TAKE + GIVE',95],['NERVES',93],['TOP SPEED',88]]),
53:dict(t='hands',hl=2),54:ST('200M','THE PERFECT LEG 3 RUNS IT'),56:T('NO PANIC','WHEN IT GETS LOUD'),57:T('NOT WHERE YOU HIDE','YOUR SLOWEST',strike=1),
58:R('PASSED ON THE TURN','EVERY SINGLE TIME'),
59:O(4),61:P(4,'THE ANCHOR',[['TOP END SPEED',98],['HEART',100],['WILL TO WIN',99],['EGO',12]]),62:dict(t='hands',hl=2),
63:T('YOU WANT','A CLOSER'),66:dict(t='race',m='cooked'),
71:R("DON'T PUT THE KID RUNNING 12s",'ON THE ANCHOR'),72:R('ARGUES WITH THE COACH?','NOT ON ANCHOR EITHER'),73:T('PUT THE DOG','ON THE ANCHOR'),
74:ST('37.29','USA · WORLD CHAMPIONS','TOKYO 2025 · LYLES ON ANCHOR'),
76:T('THE HANDOFF','WHERE RACES ARE WON'),78:T('RULE #1'),79:Z('setup'),81:T("IT'S THE BATON",'NOT YOUR FEET'),82:Z('line'),
84:Z('dq',lab='PARIS 2024 · USA'),86:dict(t='dq',a='TEAM USA',b='PARIS 2024'),
87:Z('mark'),90:Z('good',lab='HIT THE MARK = FULL SEND'),93:A('look'),94:T('BLIND','EXCHANGE'),
95:Z('good',lab='TOP SPEED · END OF ZONE'),96:T('INCOMING SLOWS DOWN?','YOU MESSED UP'),97:T('OUTGOING WAITS?','YOU MESSED UP'),98:R('NOBODY HAS THE STICK?','YOU REALLY MESSED UP'),
99:A('early'),102:A('call'),104:WD('STICK!'),105:WD('HAND!'),106:WD('GO!'),107:T('WHATEVER YOUR','TEAM USES'),108:T('ONE WORD.'),109:WD('LOUD.'),
110:A('target'),111:A('taxi'),112:A('place'),114:dict(t='sweep'),115:T('INCOMING RUNNER:',"DON'T CALL TOO EARLY"),117:A('far'),118:A('near'),
120:T('THE RELEASE','NOBODY TEACHES THIS'),122:dict(t='release',m='grip'),127:dict(t='release',m='lane'),
132:T('RECEIVER:',"IT'S YOUR JOB NOW"),134:LS(RUN,1),135:LS(RUN,2),136:LS(RUN,3),
137:R('QUICK','ROAST'),138:T('WHY YOUR 4x100','IS LOSING'),
139:NUM(1,'LOOKING BACK'),141:A('look'),143:R('','STOP IT.'),
144:NUM(2,'LEAVING TOO EARLY'),146:Z('early'),147:NUM(3,'LEAVING TOO LATE'),149:Z('late'),
150:NUM(4,'THE WRONG HANDS'),152:dict(t='hands',hl=-1,wrong=1),153:NUM(5,'POPULARITY LINEUP'),155:T('4 COOL KIDS','NOT 4 RIGHT PEOPLE'),
156:NUM(6,'NOBODY PRACTICED'),158:LS(['WARMED UP','TALKED ABOUT THE FIT','TOOK PICTURES','FIRST HANDOFF EVER'],4,'MEET DAY',auto=True),
159:R('EVERYONE ACTS','SHOCKED'),160:T('EVERY ONE','IS A FREE FIX'),162:T('STOP DOING','GOOFY STUFF'),
163:T('THE REAL SECRET'),164:WD('CHEMISTRY'),165:dict(t='versus'),
168:LS(KN,1,'YOU KNOW'),169:LS(KN,2,'YOU KNOW'),170:LS(KN,3,'YOU KNOW'),171:LS(KN,4,'YOU KNOW'),
172:T('AND YOU','ADJUST'),173:Z('move',lab='TIRED LEGS'),175:Z('move',lab='HEADWIND'),
177:ST('100x','THE SAME HANDOFF','UNTIL YOU CAN DO IT ASLEEP'),178:ST('36.84','JAMAICA · WORLD RECORD','LONDON 2012'),179:T('4 PEOPLE','TRUSTING EACH OTHER'),
180:R('ONLY PRACTICE THE DAY BEFORE?','THEN DROP IT?'),182:R('THAT IS WHY','YOUR TEAM IS TRASH'),
183:CH(0),**{184+i:CH(i+1) for i in range(10)},
194:T('COMMENT','YOUR 4x1 TIME + YOUR LEG'),196:R('RUN 12s ON THE ANCHOR?','WE NEED TO TALK'),197:dict(t='follow'),
}
REP=[('four by one','4x1'),('thirty seven point five zero','37.50'),('thirty seven point two nine','37.29'),('thirty six point eight four','36.84'),
('twenty twenty five','2025'),('twenty twelve','2012'),('one hundred and thirty meters','130m'),('forty meters','40m'),('twenty meters','20m'),
('eighty meters','80m'),('fifty meters','50m'),('fifteen meters','15m'),('thirty meter','30m'),('thirty meters','30m'),('thirty more','30 more'),
('first ten steps','first 10 steps'),('two hundred','200'),('twelves','12s'),('three seconds','3 seconds'),('two steps','2 steps'),
('a hundred times','100 times'),('the hundred','the 100'),('three people','3 people')]
for w,n in [('one',1),('two',2),('three',3),('four',4)]: REP+=[(f'Leg {w}',f'Leg {n}'),(f'leg {w}',f'leg {n}')]
for w,n in [('one',1),('two',2),('three',3),('four',4),('five',5),('six',6)]: REP+=[(f'Number {w}',f'#{n}'),(f'number {w}',f'#{n}')]
REP+=[('four fast','4 fast'),('four slower','4 slower'),('four best','4 best'),('four fastest','4 fastest'),('four people','4 people'),('four cool','4 cool'),('four right','4 right'),('third leg','3rd leg')]
out=[]
for i,e in enumerate(sent):
    c=e['text']
    for a,b in REP: c=c.replace(a,b)
    out.append({'scene':S.get(i),'cap':c})
assert out[0]['scene']
json.dump(out,open('scenes.json','w'),indent=0)
print(len(out),sum(1 for o in out if o['scene']))
