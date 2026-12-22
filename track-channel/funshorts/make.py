import subprocess
from PIL import Image,ImageDraw,ImageFont
AN=lambda s: ImageFont.truetype('/root/.fonts/Anton.ttf',s); BI=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf',s)
OR=(255,106,0); RED=(255,60,60); GRN=(80,230,120); YEL=(255,212,0)
S=[ # name, src, t0, t1, line1, line2, colour
 ('bear','../../events-LONG.mp4',62.1,94.7,'THE 400m','IS A BEAR',RED),
 ('hardest','../../events-LONG.mp4',262.9,289.7,'HARDEST EVENT','IN TRACK?',GRN),
 ('excuse','../../teammates-LONG.mp4',43.6,58.6,'EVERY TEAM HAS','THIS SPRINTER',YEL),
 ('hider','../../teammates-LONG.mp4',96.1,112.0,'THE LONG RUN','HIDER',OR),
 ('thrower','../../teammates-LONG.mp4',112.0,130.1,'THE THROWERS','BE LIKE',OR),
]
def card(l1,l2,col,end=False):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for y,t,c,f in [(330,l1,(255,255,255),AN(140)),(500,l2,col,AN(160))]:
        d.text((540,y),t,font=f,fill=c,anchor='mm',stroke_width=10,stroke_fill=(0,0,0))
    t='SLIDER ACADEMY'; f=BI(46); w=d.textlength(t,font=f)
    d.rounded_rectangle((540-w/2-26,1400,540+w/2+26,1480),16,fill=(255,106,0)); d.text((540,1440),t,font=f,fill=(255,255,255),anchor='mm')
    if end:
        d.rounded_rectangle((90,1530,990,1680),24,fill=(0,0,0,215))
        d.text((540,1605),'FULL VIDEO ON MY CHANNEL',font=AN(78),fill=(255,255,255),anchor='mm')
    return im
for n,src,a,b,l1,l2,col in S:
    card(l1,l2,col).save(n+'_a.png'); card(l1,l2,col,True).save(n+'_b.png')
    D=b-a+.4; e=D-3
    fc=(f"[0:v]split[v1][v2];[v1]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.25[bg];"
        f"[v2]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[m];[m][1:v]overlay=0:0:enable='lt(t,{e})'[m2];[m2][2:v]overlay=0:0:enable='gte(t,{e})'[v];"
        f"[0:a]afade=t=in:d=0.05,afade=t=out:st={D-.3}:d=0.3[a]")
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(D),'-i',src,'-loop','1','-i',n+'_a.png','-loop','1','-i',n+'_b.png',
        '-filter_complex',fc,'-map','[v]','-map','[a]','-t',str(D),'-r','30','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','192k','-movflags','+faststart',f'../../short-track-{n}.mp4'],check=True)
    print(n,round(D,1))
