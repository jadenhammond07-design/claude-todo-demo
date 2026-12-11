# sfxr.py DIR "drops(old)" : shift old sfx/music cues onto the new timeline, add break hits, build sfx.wav, music.wav, mix.wav
import json, sys, subprocess
d=sys.argv[1]; M=json.load(open(d+'/map.json')); S=json.load(open(d+'/old/sfx.json'))
def new_of(t):
    for s in M['segs']:
        sc=s.get('sc',1)
        if s['o0']-1e-6<=t<s['o0']+(s['n1']-s['n0'])*sc-1e-6: return s['n0']+(t-s['o0'])/sc
    s=M['segs'][-1]
    return s['n0']+t-s['o0'] if t>=s['o0'] else None
E=[]
for e in S:
    n=new_of(e['t'])
    if n is not None: E.append(dict(e,t=round(n,3)))
for ins in M['inserts']: E+= [{'t':round(ins['t0'],3),'sfx':'bigwhoosh','db':-6},{'t':round(ins['t0']+.08,3),'sfx':'impact','db':-6},{'t':round(ins['t0']+.08,3),'sfx':'boom','db':-10}]
json.dump(E,open(d+'/sfx.json','w'))
D=M['dur']; P='/tmp/claude-0/pack/Stick3D-Pack'
drops=[]
for x in (sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else []):
    a,b=map(float,x.split('-')); na,nb=new_of(a),new_of(b-.01)
    if na is not None and nb is not None: drops.append(f'{na:.2f}-{nb:.2f}')
drops+= [f"{i['t0']:.2f}-{i['t1']:.2f}" for i in M['inserts']]
subprocess.run(f"cd {d} && ffmpeg -y -loglevel error -f lavfi -i anullsrc=r=44100:cl=mono -t {D} sil.wav && python3 {P}/tools/mix_sfx_story.py sil.wav sfx.json sfx.wav {P}/sfx-ep5 && python3 ../music2.py music.wav {D} '{','.join(drops)}' && ../mix2.sh . {D}",shell=True,check=True)
