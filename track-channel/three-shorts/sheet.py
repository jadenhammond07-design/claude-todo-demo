import json,subprocess,sys
from PIL import Image,ImageDraw
T=json.load(open('tl.json'))
fr=sorted(set([int((e['t1']-0.15)*30) for e in T['tl'] if 'text' in e]+[int((e['t']+0.45)*30) for e in T['tl'] if 'card' in e]+[10]))
subprocess.run(['python3','render.py',','.join(map(str,fr))],check=True)
cols=8; w,h=270,480; rows=(len(fr)+cols-1)//cols; im=Image.new('RGB',(w*cols,h*rows))
for i,f in enumerate(fr):
    a=Image.open('fr/%05d.jpg'%f).resize((w,h)); ImageDraw.Draw(a).text((4,4),'%.1f'%(f/30),fill='yellow'); im.paste(a,((i%cols)*w,(i//cols)*h))
im.save(sys.argv[1] if len(sys.argv)>1 else 'sheet.jpg',quality=80)
