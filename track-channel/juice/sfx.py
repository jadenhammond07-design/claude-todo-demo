import json, subprocess
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']; FPS=30
E=[]
def ev(t,s,db):
    if 0<=t<DUR: E.append({'t':round(t,3),'sfx':s,'db':db})
def st_t(s,k): return s['sent'][min(k,len(s['sent'])-1)]['t0'] if isinstance(k,int) else s['bt0']+k
inbreak=lambda t:any(b['lead0']-.1<=t<b['t1'] for b in TL['breaks'])
for s in SH:
    if s['f0']>0 and not inbreak(s['t0']): ev(s['t0']-.06,'whoosh',-14)
    if s['mode']=='run':
        rate=s['ex'].get('rate',1); cad={'n':2.2,'e':2.35,'m':2.05}[s['ex'].get('sty','n')]
        n=s['f1']-s['f0']
        for k in range(1,n):
            p0=((1.3+(k-1)/FPS*rate)*cad+.05-.33)%.5; p1=((1.3+k/FPS*rate)*cad+.05-.33)%.5
            if p1<p0 and not inbreak(s['t0']+k/FPS): ev(s['t0']+k/FPS,'stamp',-17 if rate<1 else -15)
    seen=set()
    for e in s['ov']:
        t=st_t(s,e[1])
        if not (s['t0']-.01<=t<s['t1']) or (e[0],t) in seen: continue
        seen.add((e[0],t))
        if e[0]=='stamp': ev(t,'impact',-7)
        elif e[0] in ('card','stat','next','list','xlist','num','tag','big','recap'): ev(t,'pop',-12 if e[0]!='big' else -8)
        if e[0]=='big': ev(t,'boom',-8)
    if s['mode']=='gfx': ev(s['t0']+.05,'pop',-11)
    if s['ex'].get('hud')=='race':
        g=s['ex']['gun']; ev(g,'doorslam',-3); ev(g,'impact',-6); ev(g+.1,'crowd',-15); ev(g+5,'crowd',-14); ev(g+10,'crowd',-13); ev(g+15,'crowd',-13)
        import racekit as R; T=min(R.H[s['ex']['heat']][2][2],R.H[s['ex']['heat']][3][2]); ev(g+T,'boom',-9)
    if s['ex'].get('hud')=='lj1': ev(s['t0']+1.6+.37/.7,'stamp',-6); ev(s['t0']+1.6+1.22/.7,'impact',-8); ev(s['t0']+1.6+1.22/.7,'crowd',-14)
    if s['ex'].get('hud')=='replay': ev(s['t0'],'revwhoosh',-8)
for b in TL['breaks']:
    ev(b['t0']-.25,'bigwhoosh',-6); ev(b['t0']+.02,'boom',-5); ev(b['t0']+.02,'impact',-6)
json.dump(E,open('sfx.json','w')); print(len(E))
P='/tmp/claude-0/pack/Stick3D-Pack'
drops=','.join(f"{b['lead0']-.1:.2f}-{b['t1']+.15:.2f}" for b in TL['breaks'])
subprocess.run(f"ffmpeg -y -loglevel error -f lavfi -i anullsrc=r=44100:cl=mono -t {DUR} sil.wav && python3 {P}/tools/mix_sfx_story.py sil.wav sfx.json sfx.wav {P}/sfx-ep5 && python3 ../track/music2.py music.wav {DUR} '{drops}' && bash ../track/mix2.sh . {DUR}",shell=True,check=True)
