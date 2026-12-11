# ovr.py MODULE OUTDIR [a b step]: new-timeline frames = module overlay on mapped old frame + section break cards + new captions
import sys, os, json, math
sys.path.insert(0,os.getcwd()); mod=__import__(sys.argv[1]); import ov_bs as O
from PIL import Image, ImageDraw
M=json.load(open('map.json')); OUTF=sys.argv[2]; os.makedirs(OUTF,exist_ok=True)
real_cap=O.draw_caption; real_title=O.title; O.draw_caption=lambda *a,**k:None
N=int(M['dur']*30)
def old_of(tn):
    for ins in M['inserts']:
        if ins['t0']<=tn<ins['t1']: return ins['hold'],ins
    for s in M['segs']:
        if s['n0']<=tn<s['n1']: return s['o0']+(tn-s['n0'])*s.get('sc',1),None
    s=M['segs'][-1]; return s['o0']+tn-s['n0'],None
def trans(L,d,ins,tn):
    u=tn-ins['t0']; D=ins['t1']-ins['t0']; a=min(1,u/.1,(D-u)/.12); a=max(0,a)
    L.alpha_composite(Image.new('RGBA',L.size,(5,5,8,int(175*a))))
    k=O.back(u/.2); 
    # orange slash band
    w=int(1300*O.eo(u/.18)); d.polygon([(540-w/2,760),(540+w/2,700),(540+w/2,960),(540-w/2,1020)],fill=O.OR+(int(235*a),))
    txt,sub=ins['label'].split(':'); f=O.BI(int(150*(.6+.4*k)))
    while f.getlength(txt)>980: f=O.BI(f.size-6)
    d.text((540,830 if sub else 860),txt,font=f,fill=(10,10,14,int(255*a)),anchor='mm')
    if sub and u>.12:
        k2=O.back((u-.12)/.18); f2=O.BI(int(84*(.6+.4*k2)))
        while f2.getlength(sub)>960: f2=O.BI(f2.size-4)
        d.text((540,1110),sub,font=f2,fill=(255,255,255,int(255*a)),anchor='mm',stroke_width=8,stroke_fill=(0,0,0,int(255*a)))
def one(n):
    tn=n/30; to,ins=old_of(tn); on=max(0,(int(to*30) if ins else round(to*30))); O.title=(lambda *a,**k:None) if ins else real_title; on=min(on,MAXO)
    tmp=f'/tmp/claude-0/-home-user-claude-todo-demo/e7dfaa4e-9e27-516a-93ee-6374e60d26a1/scratchpad/track/_t{os.getpid()}'; os.makedirs(tmp,exist_ok=True)
    for v in ('OUT2','OUT3'):
        if hasattr(mod,v): setattr(mod,v,tmp)
    mod.one(on); im=Image.open(f'{tmp}/{on:04d}.jpg').convert('RGBA')
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    if ins: trans(L,d,ins,tn)
    real_cap(L,d,tn)
    im.alpha_composite(L); im.convert('RGB').save(f'{OUTF}/{n:04d}.jpg',quality=93)
SRCD=os.environ['SRCD']; MAXO=max(int(f[:4]) for f in os.listdir(SRCD) if f.endswith('.jpg') and int(f[:4])<5000)
if __name__=='__main__':
    a=int(sys.argv[3]) if len(sys.argv)>3 else 0; b=int(sys.argv[4]) if len(sys.argv)>4 else N; st=int(sys.argv[5]) if len(sys.argv)>5 else 1
    from multiprocessing import Pool
    with Pool(int(os.environ.get('NP','4'))) as p: p.map(one,range(a,min(b,N),st))
