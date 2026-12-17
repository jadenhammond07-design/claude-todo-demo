# v2 Shorts: blurred full-bleed backdrop + centered wide crop, bold yellow highlight hook at top, lower progress-style "story" tag (new look)
import json, subprocess, os
from PIL import Image, ImageDraw, ImageFont
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,106,0); WHT=(250,250,250); BK=(10,10,14); YL=(255,226,40)
SRC='../../sliderA-the-kid-they-cut-LONG.mp4'
EV=json.load(open('tl.json'))['tl']
def overlay(fn,l1,l2):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,430),fill=(0,0,0,150))
    for i,(txt,sz,fg,bgc,y) in enumerate(((l1,92,BK,WHT,150),(l2,118,BK,YL,300))):
        f=AN(sz)
        while d.textlength(txt,font=f)>960: sz-=4; f=AN(sz)
        bb=d.textbbox((540,y),txt,font=f,anchor='mm'); d.rectangle((bb[0]-26,bb[1]-16,bb[2]+26,bb[3]+16),fill=bgc+(255,))
        d.text((540,y),txt,font=f,fill=fg,anchor='mm')
    d.rectangle((0,1640,1080,1920),fill=(0,0,0,170))
    d.text((540,1700),'SLIDER ACADEMY  ·  THE KID THEY CUT',font=RU(42),fill=WHT,anchor='mm')
    d.rounded_rectangle((240,1760,840,1850),45,fill=OR+(255,)); d.text((540,1805),'FULL STORY ON CHANNEL',font=AN(54),fill=BK,anchor='mm')
    im.save(fn)
def cut(out,a,b,l1,l2):
    overlay('ov.png',l1,l2)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.2f}','-to',f'{b:.2f}','-i',SRC,'-i','ov.png','-filter_complex',
      '[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=24:2,eq=brightness=-0.12[bg];[b]scale=1080:-2,scale=1180:-2,crop=1080:ih[fg];[bg][fg]overlay=0:(H-h)/2+40[v];[v][1:v]overlay=0:0,format=yuv420p[o]',
      '-map','[o]','-map','0:a','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k','-af',f'afade=t=in:d=0.15,afade=t=out:st={b-a-0.6:.2f}:d=0.6','-movflags','+faststart',out],check=True)
    os.remove('ov.png')
i97=next(i for i,e in enumerate(EV) if e['s']['k']=='race_side' and e['s'].get('close') and e['s']['race']=='F')
cr=next(i for i,e in enumerate(EV) if e['s']['k']=='crowd')
cut('../../sliderA-kid-short-1-last-20m.mp4',EV[i97]['t0'],EV[cr]['t1'],'DEAD LAST IN HIS 1ST RACE.','LAST 20M OF THE FINAL:')
st=[i for i,e in enumerate(EV) if e['s']['k']=='blocks' and e['s']['race']=='A'][1]
fc=next(i for i,e in enumerate(EV) if i>st and e['s']['k']=='face')
cut('../../sliderA-kid-short-2-first-race.mp4',EV[st]['t0'],EV[fc]['t1'],'HE LED FOR 30 METERS.','THEN THIS HAPPENED')
