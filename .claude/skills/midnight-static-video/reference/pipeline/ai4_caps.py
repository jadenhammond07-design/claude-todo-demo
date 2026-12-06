import json, re
L='/tmp/claude-0/pack/Stick3D-Pack/02-videos/shutdown-ep4/'
d=json.load(open(L+'timeline.json')); ws=d['words']
import glob, os
secs=sorted(os.path.basename(x)[:-4] for x in glob.glob(L+'sec/*.txt'))
for i,b in enumerate(secs):
    src=open(L+f'sec/{b}.txt').read().split(); sw=[w for w in ws if w['sec']==i]
    assert len(src)==len(sw),(b,len(src),len(sw))
    for w,t in zip(sw,src): w['w']=t
norm=lambda x:''.join(ch for ch in x.lower() if ch.isalnum() or ch=="'")
U="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); T="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    s=[]
    if n>=100: s+= [U[n//100],"hundred"]; n%=100
    if n>=20: s.append(T[n//10]); n%=10; 
    if n: s.append(U[n])
    return s
REP=[(["day"]+words(n),f"Day {n}") for n in (269,280,291,302,315,322,330,331,336,340,350,358,364,365,368)]
REP+=[(["eleven","fortyeight"],"11:48"),(["eleven","fortyseven"],"11:47"),(["eleven","fortynine"],"11:49"),(["three","hundred","sixty","five","days"],"365 days"),(["day","twelve"],"Day 12"),(["fifteen","to","twenty"],"15 to 20"),(["forty","seconds"],"40 seconds"),(["sixty","seconds"],"60 seconds"),(["part","six"],"Part 6"),(["lasts","twelve"],"lasts 12")]
REP+=[(["twelve","o'clock"],"12 o'clock"),(["fifty","tiny"],"50 tiny"),(["two","thousand","three"],"2003"),(["fifty","million"],"50 million"),(["three","sixty","five"],"365"),(["thirty","five","days"],"35 days"),(["fifteen","billion"],"15 billion"),(["seven","out","of","ten"],"7 out of 10"),(["ninety","seven","days"],"97 days"),(["part","three"],"Part 3"),(["two","in","the","morning"],"2 in the morning"),(["three","oh","seven"],"3:07"),(["two","fifty","nine"],"2:59"),(["three","o'clock"],"3:00"),(["nineteen","sixty","six"],"1966"),(["nineteen","eighty","eight"],"1988"),(["one","billion"],"1 billion"),(["twenty","four"],"24"),(["two","hundred","fourteen","days"],"214 days"),(["one","hundred","fifty","one","days"],"151 days"),(["ten","times"],"10 times"),(["four","minutes"],"4 minutes"),(["part","two"],"Part 2"),(["four","in","the","morning"],"4 in the morning"),(["three","in","the","morning"],"3 in the morning"),(["seven","minutes"],"7 minutes")]
REP+=[(["eleven","fifty","nine","p","m"],"11:59 PM"),(["eleven","fifty","eight","p","m"],"11:58 PM"),(["eleven","fifty","nine"],"11:59"),(["three","a","m"],"3 AM"),(["one","percent"],"1%"),(["ten","thousand"],"10,000"),(["two","minutes"],"2 minutes"),(["three","days"],"3 days"),(["fifty"],"50"),(["seventy"],"70"),(["ninety"],"90"),(["twelve","floors"],"12 floors")]
REP.sort(key=lambda r:-len(r[0]))
toks=[]; i=0
while i<len(ws):
    for pat,rep in REP:
        n=len(pat)
        if i+n<=len(ws) and all(ws[i+j]['sec']==ws[i]['sec'] and norm(ws[i+j]['w']).replace('-','')==pat[j] for j in range(n)):
            last=ws[i+n-1]['w']; tail=re.sub(r'^.*?([.,!?…"]*)$',r'\1',last); lead='"' if ws[i]['w'].startswith('"') else ''
            toks.append({'w':lead+rep+tail,'s':ws[i]['s'],'e':ws[i+n-1]['e'],'sec':ws[i]['sec'],'spk':ws[i].get('spk','N')}); i+=n; break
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
CYN='{\\c&H00FFE65E&}'; YEL='{\\c&H0080E5FF&}'; WHT='{\\c&H00FFFFFF&}'
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","WrapStyle: 0","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,Inter,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0.5,0,1,5,3,2,160,160,64,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi,g in enumerate(groups):
    s=g[0]['s']; e=g[-1]['e']+0.3
    if gi+1<len(groups): e=min(e,groups[gi+1][0]['s']-0.02)
    out=[]; col=None
    for x in g:
        c=CYN if x['q'].startswith('NOVA') else (YEL if x['q']!='N' else WHT)
        out.append((c if c!=col else '')+x['w'].replace('…','...')); col=c
    ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(60,60)}}"+' '.join(out))
open(L+'captions.ass','w').write('\n'.join(ass))
print(len(groups),'caption lines'); print('\n'.join(' '.join(x['w'] for x in g) for g in groups[:14]))
print([ ' '.join(x['w'] for x in g) for g in groups if any(ch.isdigit() for ch in ' '.join(x['w'] for x in g))][:14])
