# Short: how scientists raised VO2 max (look: lab heart-monitor screen, neon on black grid)
import sys; sys.path.insert(0,'..')
from common import *
BKG=(5,12,14); GRID=(14,40,34); NEON=(60,255,170); CYAN=(70,220,255); RED=(255,70,90); WHT=(240,250,245); DIM=(90,130,120); YEL=(255,220,80)
def make_bg():
    im=Image.new('RGB',(W,H),BKG); d=ImageDraw.Draw(im)
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=GRID,width=2)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill=GRID,width=2)
    a=np.array(im).astype(np.float32); yy,xx=np.mgrid[0:H,0:W]
    a*=(1-0.45*(((xx-540)/760)**2+((yy-960)/1200)**2)).clip(0.4,1)[...,None]
    a[::4]*=0.9
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=make_bg()
REPL=[('nineteen sixty six','1966'),('twenty year olds','20 year olds'),('three weeks','3 weeks'),('twenty seven percent','27%'),('Thirty years','30 years'),('thirty years','30 years'),
('two thousand seven','2007'),('four groups','4 groups'),('eight weeks','8 weeks'),('four minute','4 minute'),('ninety percent','90%'),('seven percent','7%'),('twenty seconds','20 seconds'),
('ten seconds','10 seconds'),('eight rounds','8 rounds'),('six weeks','6 weeks'),('fourteen percent','14%'),('four by fours','4x4s'),('Five','5')]
CH=build_caps(REPL); KEY=('VO2','%','1966','2007','BED','INTERVALS','TABATA','GENES','CEILING','HEART','4X4S','AGING','20','10','8','6','4','5','30','3','HERITAGE')
def cardfx(img,d,u,top,bot):
    k=eb(u/0.3) if u<0.8 else 1-eio((u-0.8)/0.2); fl=1 if (int(u*30)%5) else 0.6
    w,h=820*k,380*k; cx,cy=540,900
    if w<10: return
    d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),fill=(4,16,14),outline=NEON,width=8)
    d.rectangle((cx-w/2,cy-h/2,cx+w/2,cy-h/2+80*k),fill=NEON)
    txt(d,(cx,cy-h/2+40*k),top,RU(46*k),BKG)
    txt(d,(cx,cy+50*k),bot,AN(150*k),tuple(int(c*fl) for c in WHT))
TH=dict(acc=NEON,cap=WHT,capsf=(0,0,0),capsw=8,dim=(0,8,6),cardfx=cardfx,capy=1690)
def ecg(d,t,y0=330,amp=70,col=NEON,bpm=150):
    pts=[]
    for x in range(40,1041,6):
        ph=((x/260)-t*bpm/60)%1.0
        v=0
        if 0.40<ph<0.44: v=-0.25
        elif 0.44<ph<0.48: v=1.0
        elif 0.48<ph<0.52: v=-0.45
        elif 0.62<ph<0.72: v=0.18*math.sin((ph-0.62)/0.1*math.pi)
        pts.append((x,y0-v*amp))
    d.line(pts,fill=col,width=6,joint='curve')
def head(d,t):
    logo(d,60,120,WHT,NEON)
    d.text((1020,110),'VO2 MAX LAB',font=RU(30),fill=NEON,anchor='rm'); d.ellipse((1032,98,1056,122),fill=RED if int(t*2)%2 else (90,20,30))
    ecg(d,t)
def bar(d,x,y,w,h,k,col,lab,val,vcol=None):
    d.rectangle((x,y,x+w,y+h),outline=DIM,width=4)
    if k>0: d.rectangle((x+6,y+6,x+6+max(2,(w-12)*k),y+h-6),fill=col)
    d.text((x,y-34),lab,font=RU(34),fill=WHT,anchor='lm'); d.text((x+w,y-34),val,font=AN(52),fill=vcol or col,anchor='rm')
def g_hook(img,t):
    d=ImageDraw.Draw(img); k=eb((t-0.1)/0.4)
    # bed
    cx,cy=540,760
    if k>0:
        d.rounded_rectangle((cx-320*k,cy,cx+320*k,cy+70*k),16,fill=(40,70,90)); d.rectangle((cx-320*k,cy-90*k,cx-290*k,cy+150*k),fill=(90,120,140)); d.rectangle((cx+290*k,cy-40*k,cx+320*k,cy+150*k),fill=(90,120,140))
        d.rounded_rectangle((cx-280*k,cy-60*k,cx-160*k,cy),26,fill=WHT); d.ellipse((cx-170*k,cy-80*k,cx-90*k,cy),fill=(230,200,170))
        d.rounded_rectangle((cx-100*k,cy-55*k,cx+280*k,cy+5*k),26,fill=CYAN)
        txt(d,(cx-40,cy-150*k),'Z z z',AN(70*k),WHT)
    if t>1.6: kk=eb((t-1.6)/0.3); txt(d,(540,1020),'3 WEEKS IN BED',AN(110*kk),RED,sw=5)
    t1=S('HOOK',1)
    if t>t1:
        kk=eb((t-t1)/0.3); txt(d,(540,1200),'WHAT RAISES',AN(90*kk),WHT,sw=5); txt(d,(540,1330),'YOUR VO2 MAX?',AN(130*kk),NEON,sw=6)
def g_bed(img,t):
    d=ImageDraw.Draw(img)
    if t>S('BED',0): k=eb((t-S('BED',0))/0.3); txt(d,(540,520),'DALLAS · 1966',AN(90*k),CYAN,sw=4)
    if t>S('BED',1):
        k=eo((t-S('BED',1))/0.5)
        for i in range(5):
            x=240+i*150; a=eb(k*1.3-i*0.08)
            if a>0: d.ellipse((x-30*a,620,x+30*a,680),fill=WHT); d.rounded_rectangle((x-42*a,690,x+42*a,800),20,fill=CYAN)
        txt(d,(540,860),'5 MEN · AGE 20',RU(44),WHT)
    if t>S('BED',2):
        k=eo((t-S('BED',2))/1.2); bar(d,140,1000,800,90,1-0.27*k,NEON if k<0.5 else RED,'VO2 MAX',f'-{int(27*k)}%',RED)
    if t>S('BED',3):
        k=eo((t-S('BED',3))/1.0)
        bar(d,140,1200,800,70,0.27*k/0.3,RED,'3 WEEKS IN BED','-27%')
        bar(d,140,1360,800,70,0.12*k/0.3,YEL,'30 YEARS OF AGING','-12%',YEL)
def g_four(img,t):
    d=ImageDraw.Draw(img)
    if t>S('FOUR',0): k=eb((t-S('FOUR',0))/0.3); txt(d,(540,520),'NORWAY · 2007 · 8 WEEKS',AN(72*k),CYAN,sw=4)
    rows=[('EASY LONG RUNS',0.04,'~0%',DIM,S('FOUR',1)),('THRESHOLD RUNS',0.05,'~0%',DIM,S('FOUR',1)+0.4),('15/15 INTERVALS',0.55,'+5.5%',CYAN,S('FOUR',2)),('4X4 INTERVALS',0.72,'+7.2%',NEON,S('FOUR',2)+0.5)]
    for i,(lab,v,s,c,t0) in enumerate(rows):
        if t>t0: bar(d,140,680+i*150,800,70,v*eo((t-t0)/0.7),c,lab,s,c if c!=DIM else WHT)
    if t>S('FOUR',2)+1.0:
        # 4 x 4 min blocks @ 90% HR
        x0=140; y=1340
        for i in range(4):
            k=eo((t-S('FOUR',2)-1.0-i*0.2)/0.3); x=x0+i*205
            d.rectangle((x,y+120-110*k,x+150,y+120),fill=NEON); d.rectangle((x+150,y+90,x+205,y+120),fill=DIM)
        d.text((x0,y+160),'4 MIN @ ~90% MAX HR',font=RU(36),fill=WHT,anchor='lm')
def g_tabata(img,t):
    d=ImageDraw.Draw(img); t0=S('TABATA',0)
    txt(d,(540,520),'JAPAN · TABATA',AN(80),CYAN,sw=4)
    u=max(0,t-t0-0.4); cyc=(u*2.2)%30; on=cyc<20; rem=(20-cyc) if on else (30-cyc)
    cx,cy,r=540,880,230; d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=DIM,width=26)
    frac=(cyc/20) if on else ((cyc-20)/10)
    d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*frac,fill=RED if on else NEON,width=26)
    txt(d,(cx,cy-40),f'{int(rem)+1}',AN(200),WHT); txt(d,(cx,cy+110),'ALL OUT' if on else 'REST',AN(70),RED if on else NEON)
    rd=min(8,int(u*2.2/30)+1)
    for i in range(8): x=540-7*50+i*100; d.ellipse((x-24,1160-24,x+24,1160+24),fill=RED if i<rd else DIM)
    txt(d,(540,1230),'20 ON · 10 OFF · 8 ROUNDS',RU(44),WHT)
    if t>S('TABATA',1): k=eb((t-S('TABATA',1))/0.3); txt(d,(540,1400),'+14% VO2 MAX',AN(130*k),NEON,sw=6); txt(d,(540,1500),'AFTER 6 WEEKS',RU(44),WHT)
def g_genes(img,t):
    d=ImageDraw.Draw(img); t0=S('GENES',0)
    for i in range(26):
        y=520+i*24; ph=t*2+i*0.45; x1=540+200*math.sin(ph); x2=540-200*math.sin(ph)
        d.line([(x1,y),(x2,y)],fill=DIM,width=4); d.ellipse((x1-12,y-12,x1+12,y+12),fill=NEON); d.ellipse((x2-12,y-12,x2+12,y+12),fill=CYAN)
    if t>S('GENES',1): k=eb((t-S('GENES',1))/0.3); txt(d,(540,1170),'SAME TRAINING',AN(90*k),WHT,sw=5)
    rng=np.random.default_rng(3); vals=np.clip(rng.normal(0.45,0.25,24),0.02,1)
    if t>S('GENES',2):
        x0,x1=140,940; d.line([(x0,1440),(x1,1440)],fill=DIM,width=4); txt(d,(x0,1475),'NO GAIN',RU(30),DIM,anchor='lm'); txt(d,(x1,1475),'HUGE GAIN',RU(30),NEON,anchor='rm')
        k=eo((t-S('GENES',2))/1.6)
        for i,v in enumerate(vals):
            x=x0+(x1-x0)*(0.45+(v-0.45)*k); y=1290+(i%6)*24
            d.ellipse((x-14,y-14,x+14,y+14),fill=NEON if v>0.6 else (CYAN if v>0.3 else RED))
    if t>S('GENES',4): k=eb((t-S('GENES',4))/0.3); d.rounded_rectangle((180,1540-50*k,900,1540+50*k),20,fill=YEL); txt(d,(540,1542),'GENES = PART OF YOUR CEILING',AN(56*k),BKG)
def g_outro(img,t):
    d=ImageDraw.Draw(img)
    for i,s in enumerate(['HARD INTERVALS','STAY CONSISTENT','OFF THE COUCH']):
        ti=S('OUTRO',0)+i*0.8
        if t>ti:
            k=eb((t-ti)/0.3); y=560+i*120; d.rectangle((150,y-34,218,y+34),outline=NEON,width=6)
            d.line([(162,y),(182,y+22),(210,y-24)],fill=NEON,width=9); d.text((260,y),s,font=AN(80*k),fill=WHT,anchor='lm')
    if t>S('OUTRO',1):
        k=eb((t-S('OUTRO',1))/0.3); txt(d,(540,1000),'4X4s',AN(170*k),NEON,sw=6); txt(d,(540,1130),'OR',AN(80*k),WHT); txt(d,(540,1260),'TABATAS?',AN(170*k),RED,sw=6)
    if t>S('OUTRO',2):
        k=max(0.2,eb((t-S('OUTRO',2))/0.35)); f=AN(74*k*(1+0.04*math.sin(t*8))); tw=d.textlength('FOLLOW SLIDER ACADEMY',font=f)
        d.rounded_rectangle((W/2-tw/2-40,1450-52*k,W/2+tw/2+40,1450+52*k),52,fill=NEON); txt(d,(W/2,1452),'FOLLOW SLIDER ACADEMY',f,BKG)
G={'HOOK':g_hook,'BED':g_bed,'FOUR':g_four,'TABATA':g_tabata,'GENES':g_genes,'OUTRO':g_outro}
def frame(fi):
    t=fi/FPS; img=BG.copy(); d=ImageDraw.Draw(img); head(d,t)
    G[part_at(t)](img,t); caption(img,t,CH,KEY,TH); card(img,t,TH); finish(img,t,fi)
if __name__=='__main__': run(frame)
