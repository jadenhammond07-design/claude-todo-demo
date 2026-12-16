# 2 vertical Shorts cut from the long 4x100 video, relay-stripe frame (different from older Shorts)
import json, subprocess
from PIL import Image, ImageDraw, ImageFont
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,122,26); WHT=(250,250,250); BK=(9,11,20); LC=[(64,160,255),(60,220,120),(255,197,49),(255,90,60)]
SRC='../../sliderA-perfect-4x100-relay-LONG.mp4'
TL=json.load(open('tl.json')); sent=[e for e in TL['tl'] if 'text' in e]
find=lambda p:[e for e in sent if e['text'].startswith(p)][0]
def overlay(fn,l1,l2,tag):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1080,600),fill=BK+(255,)); d.rectangle((0,1320,1080,1920),fill=BK+(255,))
    for i in range(4): d.rectangle((i*270,560,(i+1)*270,600),fill=LC[i]+(255,)); d.rectangle((i*270,1320,(i+1)*270,1350),fill=LC[i]+(255,))
    d.rounded_rectangle((330,180,750,240),30,fill=LC[3]+(255,)); d.text((540,210),tag,font=AN(40),fill=BK,anchor='mm')
    d.text((540,330),l1,font=AN(92),fill=WHT,anchor='mm',stroke_width=5,stroke_fill=BK)
    d.text((540,455),l2,font=AN(116),fill=OR,anchor='mm',stroke_width=5,stroke_fill=BK)
    d.text((540,1470),'FULL VIDEO: THE PERFECT 4x100',font=RU(42),fill=WHT,anchor='mm')
    d.rounded_rectangle((170,1570,910,1700),65,fill=OR); d.text((540,1636),'FOLLOW SLIDER ACADEMY',font=AN(70),fill=BK,anchor='mm')
    d.text((60,100),'SLIDER',font=AN(54),fill=WHT,anchor='lm'); d.text((62,145),'ACADEMY',font=RU(22),fill=OR,anchor='lm')
    im.save(fn)
def cut(out,a,b,l1,l2,tag):
    overlay('ov.png',l1,l2,tag)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.2f}','-to',f'{b:.2f}','-i',SRC,'-i','ov.png','-filter_complex',
      '[0:v]scale=1300:-2,crop=1080:ih,pad=1080:1920:0:(1920-ih)/2:color=0x090b14[v];[v][1:v]overlay=0:0,format=yuv420p[o]',
      '-map','[o]','-map','0:a','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k','-af',f'afade=t=out:st={b-a-0.6:.2f}:d=0.6','-movflags','+faststart',out],check=True)
cut('../../sliderA-4x100-short-1-anchor.mp4',find('Leg four.')['t0']-0.3,find("That's what anchors")['t1']+0.5,'WHO SHOULD RUN','THE ANCHOR?','LEG 4')
cut('../../sliderA-4x100-short-2-arm-back.mp4',find('So when do you put')['t0']-0.3,find("That's it.")['t1']+0.5,'WHEN DO YOU PUT','YOUR ARM BACK?','HANDOFFS')
