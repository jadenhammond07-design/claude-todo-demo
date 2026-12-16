# 2 vertical Shorts: manga-panel frame (black, orange slashes, speed lines) - new look
import json, subprocess, math
from PIL import Image, ImageDraw, ImageFont
AN=lambda s:ImageFont.truetype('/root/.fonts/Anton.ttf',s); RU=lambda s:ImageFont.truetype('/root/.fonts/RussoOne.ttf',s)
OR=(255,106,0); WHT=(250,250,250); BK=(8,6,10)
SRC='../../sliderA-the-kid-they-cut-LONG.mp4'
EV=json.load(open('tl.json'))['tl']
def overlay(fn,l1,l2,tag):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y0,y1 in ((0,585),(1335,1920)):
        d.rectangle((0,y0,1080,y1),fill=BK+(255,))
        for i in range(40):
            a=i/40*2*math.pi; d.line([(540,(y0+y1)/2),(540+math.cos(a)*1400,(y0+y1)/2+math.sin(a)*1400)],fill=(40,30,30,255),width=6)
        d.rectangle((0,y0 if y0 else 0,1080,y1),outline=None)
    d.rectangle((0,585,1080,1335),fill=(0,0,0,0))
    d.polygon([(0,560),(1080,520),(1080,585),(0,605)],fill=OR+(255,)); d.polygon([(0,1315),(1080,1355),(1080,1335),(0,1300)],fill=OR+(255,))
    d.polygon([(0,1335),(1080,1355),(1080,1380),(0,1360)],fill=WHT+(255,))
    d.rounded_rectangle((300,150,780,215),12,fill=(232,40,60,255)); d.text((540,183),tag,font=AN(42),fill=WHT,anchor='mm')
    d.text((540,320),l1,font=AN(96),fill=WHT,anchor='mm',stroke_width=6,stroke_fill=BK)
    d.text((540,445),l2,font=AN(120),fill=OR,anchor='mm',stroke_width=6,stroke_fill=BK)
    d.text((540,1500),'FULL STORY: THE KID THEY CUT',font=RU(44),fill=WHT,anchor='mm')
    d.polygon([(150,1590),(950,1590),(910,1720),(110,1720)],fill=OR+(255,)); d.text((530,1655),'FOLLOW SLIDER ACADEMY',font=AN(66),fill=BK,anchor='mm')
    d.text((60,80),'SLIDER ACADEMY',font=AN(46),fill=WHT,anchor='lm')
    im.save(fn)
def cut(out,a,b,l1,l2,tag):
    overlay('ov.png',l1,l2,tag)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.2f}','-to',f'{b:.2f}','-i',SRC,'-i','ov.png','-filter_complex',
      '[0:v]scale=1340:-2,crop=1080:ih,pad=1080:1920:0:(1920-ih)/2:color=0x08060a[v];[v][1:v]overlay=0:0,format=yuv420p[o]',
      '-map','[o]','-map','0:a','-c:v','libx264','-crf','20','-c:a','aac','-b:a','192k','-af',f'afade=t=in:d=0.2,afade=t=out:st={b-a-0.6:.2f}:d=0.6','-movflags','+faststart',out],check=True)
    import os; os.remove('ov.png')
cut('../../sliderA-kid-short-1-last-20m.mp4',EV[105]['t0']-.2,EV[114]['t0']+EV[114].get('sub')[0]['t1']-EV[114]['t0']+.8,'THEY SAID HE WAS','TOO SMALL','LAST 20 METERS')
cut('../../sliderA-kid-short-2-first-race.mp4',EV[37]['t0'],EV[49]['t0']+5.2,'HE LED FOR 30M.','THEN THIS.','FIRST RACE EVER')
