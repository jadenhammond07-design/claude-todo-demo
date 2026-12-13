import json, subprocess
TL=json.load(open('tl.json')); SH=json.load(open('shots.json')); DUR=TL['dur']; E=[]
def ev(t,s,db):
    if 0<=t<DUR: E.append({'t':round(t,3),'sfx':s,'db':db})
B={b['id']:b for b in TL['beats']}
for s in SH:
    if s['f0']>0: ev(s['t0']-.06,'whoosh',-13)
for b in TL['beats']:
    t0=b['t0']; S=b['sent']
    ev(t0+.02,'pop',-10)
    for se in S[1:]: ev(se['t0'],'pop',-13)
    for se in S:
        tx=se['text'].lower(); i=tx.find(' next ')
        if False: ev(se['t0']+(se['t1']-se['t0'])*(i+6)/len(tx)+.15,'impact',-6); ev(se['t0']+(se['t1']-se['t0'])*(i+6)/len(tx)+.15,'boom',-9)
def W(bid,word):
    for se in B[bid]['sent']:
        tx=se['text'].lower(); i=tx.find(word)
        if i>=0: return se['t0']+(se['t1']-se['t0'])*i/len(tx)
    return -1
ev(B['hook']['sent'][2]['t0'],'impact',-7)
for k in ('nike','adi','puma'): ev(B[k]['t0']+.05,'bigwhoosh',-8)
for k,w in [('nike','problem'),('twist','four hundred'),('twist','paying')]: ev(W(k,w),'impact',-7)
for w in ('number three','number two','number one'): ev(W('verdict',w),'boom',-8 if w!='number one' else -5); ev(W('verdict',w),'impact',-9)
ev(B['bait']['sent'][2]['t0'],'impact',-8)
json.dump(E,open('sfx.json','w'))
P='/tmp/claude-0/pack/Stick3D-Pack'; r1=W('verdict','number one')
subprocess.run(f"ffmpeg -y -loglevel error -f lavfi -i anullsrc=r=44100:cl=mono -t {DUR} sil.wav && python3 {P}/tools/mix_sfx_story.py sil.wav sfx.json sfx.wav {P}/sfx-ep5 && python3 ../track/music2.py music.wav {DUR} '{r1-.9:.2f}-{r1:.2f}' && bash ../track/mix2.sh . {DUR}",shell=True,check=True)
