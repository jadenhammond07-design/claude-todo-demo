import json,subprocess,os,sys
exec(open('caps.py').read().split("H=[")[0])   # gives ev (caption groups) + ts + COL
CL=[
 ("comein",165.06,199.39,"I HAD 60 SECONDS TO SAVE HIM"),
 ("letmein",266.28,296.9,"SHE SAID SHE'D DO ANYTHING"),
]
ENDD=3.6
os.makedirs('shorts',exist_ok=True)
def ass(a,b,hook):
    H=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 0","","[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Cap,Inter,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,2,70,70,330,1",
    "Style: Hook,Anton,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,7,0,8,60,60,190,1",
    "Style: End,Anton,120,&H002020E0,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,7,0,5,60,60,0,1",
    "Style: End2,Anton,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,6,0,5,60,60,0,1",
    "","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    D=b-a
    H.append(f"Dialogue: 1,{ts(0)},{ts(D)},Hook,,0,0,0,,{{\\fad(150,0)}}{hook}")
    for s,e,t,spk in ev:
        if s>=a-0.05 and s<b:
            H.append(f"Dialogue: 0,{ts(s-a)},{ts(min(e+0.25,b)-a)},Cap,,0,0,0,,{{\\c{COL[spk]}}}{t}")
    H.append(f"Dialogue: 2,{ts(D+0.15)},{ts(D+ENDD)},End,,0,0,0,,{{\\pos(540,820)\\fad(80,0)}}SUBSCRIBE...")
    H.append(f"Dialogue: 2,{ts(D+0.9)},{ts(D+ENDD)},End2,,0,0,0,,{{\\pos(540,1010)\\fad(120,0)}}OR IT FINDS YOU")
    H.append(f"Dialogue: 2,{ts(D+0.9)},{ts(D+ENDD)},End,,0,0,0,,{{\\pos(540,1160)\\fad(120,0)}}AT 3:17")
    return '\n'.join(H)
SFX='/tmp/claude-0/pack/Stick3D-Pack/sfx-ep5/'
for name,a,b,hook in CL:
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    D=b-a; open(f'shorts/{name}.ass','w').write(ass(a,b,hook))
    fc=(f"[0:v]setpts=PTS-STARTPTS,fps=30,split[x][y];"
        f"[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
        f"[y]crop=ih*1.11:ih:(iw-ih*1.11)/2:0,scale=1080:972[fg];[bg][fg]overlay=0:474,setsar=1,format=yuv420p[v0];"
        f"color=black:s=1080x1920:r=30:d={ENDD},setsar=1,format=yuv420p[blk];[v0][blk]concat=n=2:v=1:a=0[v1];[v1]ass=shorts/{name}.ass[v];"
        f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[am];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.6,adelay=0|0[js];[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=2.2,adelay=700|700[it];"
        f"[js][it]amix=inputs=2:normalize=0,apad=whole_dur={ENDD},atrim=0:{ENDD},aformat=sample_rates=48000:channel_layouts=stereo[ae];[am][ae]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5,alimiter=limit=0.95[a]")
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(D),'-i','clean.mp4','-i','mix.wav','-i',SFX+'screech_sting.wav','-i','sub_it.wav','-filter_complex',fc,'-map','[v]','-map','[a]',
        '-c:v','libx264','-preset','medium','-crf','23','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-t',str(D+ENDD),f'shorts/{name}.mp4'],check=True)
    print(name,round(D+ENDD,1),'s',os.path.getsize(f'shorts/{name}.mp4')//1000000,'MB',flush=True)
