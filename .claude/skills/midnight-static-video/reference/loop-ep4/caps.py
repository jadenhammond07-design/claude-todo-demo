import json, re
L='/tmp/claude-0/lp4/'
d=json.load(open(L+'v/timeline.json')); ws=d['words']
norm=lambda x:''.join(ch for ch in x.lower() if ch.isalnum() or ch=="'")
U="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); T="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    s=[]
    if n>=100: s+= [U[n//100],"hundred"]; n%=100
    if n>=20: s.append(T[n//10]); n%=10; 
    if n: s.append(U[n])
    return s
REP=[(["eleven","fifty","nine"],"11:59"),(["eleven","fifty","eight"],"11:58"),(["eleven","fifty"],"11:50"),(["nine","forty"],"9:40"),(["ten","thirty"],"10:30"),(["eleven","oclock"],"11:00"),(["eleven","thirty"],"11:30"),(["seven","oclock"],"7:00"),(["at","seven"],"at 7"),
(["try","three"],"Try 3"),(["try","nine"],"Try 9"),(["try","twelve"],"Try 12"),(["try","thirty","one"],"Try 31"),(["try","forty","six"],"Try 46"),(["try","forty","seven"],"Try 47"),(["twelve","hours"],"12 hours"),(["twelve","oclock"],"12:00"),(["at","ten"],"At 10"),(["eleven","thirty"],"11:30"),(["try","forty"],"Try 40"),(["forty","six","tries"],"46 tries"),(["forty","times"],"40 times"),
(["seventeen","hours"],"17 hours"),(["thirty","seconds"],"30 seconds"),(["two","times"],"2 times"),(["two","fingers"],"2 fingers"),(["october","fourteenth"],"October 14th"),(["episode","four"],"Episode 4"),(["forty","seven","tuesdays"],"47 Tuesdays"),(["try","one"],"Try 1"),(["october","fifteenth"],"October 15th"),(["at","nine"],"At 9"),(["half","an","hour"],"30 minutes")]
REP.sort(key=lambda r:-len(r[0]))
toks=[]; i=0
while i<len(ws):
    for pat,rep in REP:
        n=len(pat)
        if i+n<=len(ws) and all(ws[i+j]['sec']==ws[i]['sec'] and re.sub(r'[^a-z0-9]','',ws[i+j]['w'].lower())==pat[j] for j in range(n)):
            last=ws[i+n-1]['w']; tail=re.sub(r'^.*?([.,!?…"]*)$',r'\1',last); lead='"' if ws[i]['w'].startswith('"') else ''
            rr2=(rep[0].lower()+rep[1:]) if ws[i]['w'].lstrip('"')[:1].islower() else rep; toks.append({'w':lead+rr2+tail,'s':ws[i]['s'],'e':ws[i+n-1]['e'],'sec':ws[i]['sec'],'spk':ws[i].get('spk','N')}); i+=n; break
    else: toks.append(dict(ws[i])); i+=1
for t in toks: t['q']=t.get('spk','N')
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h}:{m:02d}:{s:05.2f}"
groups=[]; cur=[]
for j,x in enumerate(toks):
    cur.append(x); nxt=toks[j+1] if j+1<len(toks) else None
    txt=' '.join(y['w'] for y in cur)
    end_sent=x['w'].rstrip('"')[-1:] in '.?!…'
    if (not nxt or nxt.get('spk')!=x.get('spk') or nxt['sec']!=x['sec'] or nxt['s']-x['e']>0.35 or end_sent or len(txt)>=30 or (x['w'].rstrip('"').endswith(',') and len(cur)>=3)
        or (nxt and len(txt)+1+len(nxt['w'])>38)): groups.append(cur); cur=[]
CYN='{\\c&H003A23E5&}'; YEL='{\\c&H0080E5FF&}'; WHT='{\\c&H00FFFFFF&}'
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","WrapStyle: 0","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,Inter,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0.5,0,1,5,3,2,160,160,64,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi,g in enumerate(groups):
    s=g[0]['s']; e=g[-1]['e']+0.3
    if gi+1<len(groups): e=min(e,groups[gi+1][0]['s']-0.02)
    out=[]; col=None
    for x in g:
        c=CYN if x['q'] in ('THING','OTHER','THINGE','OTHERX') else (YEL if x['q']!='N' else WHT)
        out.append((c if c!=col else '')+x['w'].replace('…','...')); col=c
    ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(60,60)}}"+' '.join(out))
open(L+'captions.ass','w').write('\n'.join(ass))
print(len(groups),'caption lines'); print('\n'.join(' '.join(x['w'] for x in g) for g in groups[:14]))
print([ ' '.join(x['w'] for x in g) for g in groups if any(ch.isdigit() for ch in ' '.join(x['w'] for x in g))][:14])
