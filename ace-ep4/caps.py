import json,re
T=json.load(open('timeline.json'))
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h}:{m:02d}:{s:05.2f}"
NUM=[("Fourteen Birch Lane","14 Birch Lane"),("four hundred miles","400 miles"),("Forty years","40 years"),("twenty years","20 years"),("Nine years","9 years"),("One twelve","1:12"),("Two forty","2:40"),("Three oh nine","3:09"),("five nights","5 nights"),("Five minutes","5 minutes"),("I was nine","I was 9"),("Twenty four year old","24-year-old"),("two in the morning","2 in the morning"),("Two in the morning","2 in the morning"),("eleven times","11 times"),("ten minutes","10 minutes"),("fifty years","50 years"),("Seventy seven","77"),("three hours","3 hours"),("two days","2 days"),("Night one","Night 1"),("Night four","Night 4"),("Night six","Night 6"),("Two energy","2 energy"),("Four alarms","4 alarms"),("half past eleven","11:30"),("two voices","2 voices"),("Two nights","2 nights"),("three in the morning","3 in the morning"),("Two of them","2 of them"),("an hour","an hour"),("three seventeen","3:17"),("Three seventeen","3:17"),("three sixteen","3:16"),("Three sixteen","3:16"),("three in the morning","3 in the morning"),("Eleven o'clock","11 o'clock"),("Two o'clock","2 o'clock"),("Three o'clock","3 o'clock"),("Two thirty","2:30"),("nine years","9 years"),("Forty minutes","40 minutes"),("one in five","1 in 5"),("One in five","1 in 5"),("Four minutes","4 minutes"),("three A.M.","3 AM"),("Three coffees","3 coffees"),("three long","3 long"),("eleven","11"),("Three sixteen. Sixty seconds","3:16. 60 seconds"),("six nights","6 nights"),("the last six","the last 6"),("Forty years","40 years")]
COL={'ACE':'&H00FFFFFF&','ACEX':'&H00FFFFFF&','IT':'&H004040FF&','JORDAN':'&H0080E5FF&','HALE':'&H0080E5FF&','DELL':'&H0080E5FF&','NEWS':'&H00F0D0A0&','ROSIE':'&H0080E5FF&','MOM':'&H00C0A0FF&'}
ev=[]
for it in T['items']:
    if it['k']!='line': continue
    txt=it['text']
    for a,b in NUM: txt=txt.replace(a,b)
    w=txt.split(); 
    # proportional word timing by characters
    tot=sum(len(x)+1 for x in w); t=it['t']; d=it['dur']; times=[]
    for x in w: dt=d*(len(x)+1)/tot; times.append((t,t+dt)); t+=dt
    grp=[];cur=[]
    for i,x in enumerate(w):
        cur.append(i); s=' '.join(w[j] for j in cur)
        if i==len(w)-1 or len(s)>=26 or x[-1] in '.?!' or len(s)+1+len(w[i+1])>34: grp.append(cur); cur=[]
    for g in grp: ev.append((times[g[0]][0],times[g[-1]][1],' '.join(w[j] for j in g),it['spk']))
H=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","WrapStyle: 0","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0.5,0,1,5,3,2,160,160,70,1",
"Style: Title,Anton,170,&H00F0F0F0,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,6,5,60,60,0,1",
"Style: Sub,Bebas Neue,64,&H002020D0,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,12,0,1,0,3,5,60,60,0,1",
"Style: Sec,Bebas Neue,58,&H00E8E8E8,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,8,0,1,3,0,7,80,80,70,1",
"Style: Card,Inter,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,3,18,0,8,200,200,90,1",
"Style: Q,Inter,52,&H0080E5FF,&H00FFFFFF,&H00000000,&HC8101010,1,0,0,0,100,100,0,0,3,20,0,8,180,180,110,1",
"Style: End,Anton,120,&H002020E0,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,4,0,1,0,6,5,60,60,0,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i,(s,e,txt,spk) in enumerate(ev):
    if i+1<len(ev): e=min(e+0.25,ev[i+1][0]-0.02)
    H.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(50,50)\\c{COL[spk]}}}{txt}")
# title
H.append(f"Dialogue: 1,{ts(14.0)},{ts(17.6)},Title,,0,0,0,,{{\\fad(400,500)\\pos(960,470)}}THE THING INSIDE ACE")
H.append(f"Dialogue: 1,{ts(14.6)},{ts(17.6)},Sub,,0,0,0,,{{\\fad(400,500)\\pos(960,640)}}THE FINALE  ·  LET ME IN")
for it in T['items']:
    if it['k']=='sec' and it['t']>1 and it['name']!='END':
        H.append(f"Dialogue: 1,{ts(it['t']+0.2)},{ts(it['t']+3.2)},Sec,,0,0,0,,{{\\fad(300,400)}}{it['name']}")
H.append(f"Dialogue: 1,{ts(0.4)},{ts(3.4)},Sec,,0,0,0,,{{\\fad(300,400)}}3:17 AM")
H.append(f"Dialogue: 2,{ts(100.5)},{ts(108.6)},Card,,0,0,0,,{{\\fad(250,300)}}REAL FACT: survivor's guilt is a real, well-known reaction after someone you love is hurt in your place")
H.append(f"Dialogue: 2,{ts(176.0)},{ts(182.2)},Q,,0,0,0,,{{\\fad(200,200)}}COMMENT: Would YOU take it back\\Nto save your best friend?")
H.append(f"Dialogue: 2,{ts(282.0)},{ts(286.0)},Q,,0,0,0,,{{\\fad(200,200)}}COMMENT: Should Rosie open the door?")
H.append(f"Dialogue: 2,{ts(302.4)},{ts(307.6)},End,,0,0,0,,{{\\fad(300,300)\\pos(960,430)}}IS IT REALLY OVER?")
H.append(f"Dialogue: 2,{ts(303.2)},{ts(307.6)},Sub,,0,0,0,,{{\\fad(300,300)\\pos(960,600)\\c&H00FFFFFF&}}SUBSCRIBE · MORE FROM THE DARK")
open('captions.ass','w').write('\n'.join(H)); print(len(ev),'caption lines')
