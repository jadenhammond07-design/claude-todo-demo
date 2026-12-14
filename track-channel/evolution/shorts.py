# Cut 2 vertical Shorts from the long video: frame scaled into 9:16 with a title on top and a CTA bar
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,122,26); WHT=(250,250,250); BK=(10,10,12)
SRC='../../evolution-of-speed-LONG.mp4'
TL=json.load(open('tl.json')); sent=[e for e in TL['tl'] if 'text' in e]
def find(prefix):
    return [e for e in sent if e['text'].startswith(prefix)][0]
def overlay(fn,l1,l2):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,620),fill=BK+(255,)); d.rectangle((0,1300,1080,1920),fill=BK+(255,))
    d.text((540,330),l1,font=AN(96),fill=WHT,anchor='mm',stroke_width=5,stroke_fill=BK)
    d.text((540,460),l2,font=AN(120),fill=OR,anchor='mm',stroke_width=5,stroke_fill=BK)
    d.text((540,1480),'FULL VIDEO ON THE CHANNEL',font=RU(44),fill=WHT,anchor='mm')
    d.rounded_rectangle((170,1570,910,1700),65,fill=OR); d.text((540,1636),'FOLLOW SLIDER ACADEMY',font=AN(70),fill=BK,anchor='mm')
    d.text((60,120),'SLIDER',font=AN(54),fill=WHT,anchor='lm'); d.text((62,165),'ACADEMY',font=RU(22),fill=OR,anchor='lm')
    im.save(fn)
def cut(out,a,b,l1,l2):
    overlay('ov.png',l1,l2)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.2f}','-to',f'{b:.2f}','-i',SRC,'-i','ov.png','-filter_complex',
      '[0:v]scale=1210:-2,crop=1080:ih,pad=1080:1920:0:(1920-ih)/2:color=0x0a0a0c[v];[v][1:v]overlay=0:0,format=yuv420p[o]',
      '-map','[o]','-map','0:a','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k','-af',f'afade=t=out:st={b-a-0.6:.2f}:d=0.6','-movflags','+faststart',out],check=True)
r=find('Now watch the history'); e=find('But a lot of it is everything')
cut('../../sliderA-evolution-short-1-one-race.mp4',r['t0']-0.3,e['t1']+0.4,'EVERY 100M RECORD','IN ONE RACE')
a=0.0; b=find("Let's go back to the start")['t0']-0.1
cut('../../sliderA-evolution-short-2-1896-vs-now.mp4',a,b,'1896 VS TODAY','WHAT CHANGED?')
