# Short: TOP 7 COLLEGE SPRINTERS & HURDLERS RIGHT NOW (countdown with look-alike characters)
import sys; sys.path.insert(0,'..')
from kit import *
CH=build_caps([('One ten hurdles','110m hurdles'),('one ten hurdles','110m hurdles'),('thirteen twenty eight','13.28'),('Nine ninety two','9.92'),('under twenty','U20'),
 ('sixteen','16'),('Twelve ninety five','12.95'),('Number two','#2'),('hundred meter','100m'),('Nine seventy two','9.72'),('Nineteen sixty three','19.63'),
 ('two hundred','200'),('Twelve seventy five','12.75'),('hundred','100'),('seven','7'),('Number one','#1'),('number one','#1')])
KEY=('#1','#2','7','WORLD','RECORD.','RECORD','13.28','9.92','U20','16.','12.95','9.72','19.63','12.75','PINK','BANDANA.','NEW','BALANCE','OLYMPIC','GOLD','FASTEST','CHAMP.','COLLEGE.','COMMENT')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
SK=[(92,58,38),(120,78,50),(75,46,30),(140,95,62)]
# name, school, abbreviation, jersey, trim, event, time, extra line, skin, extras
A={'N7':("JA'SHAUN LLOYD",'TEXAS STATE','TXST',(110,20,30),(200,160,70),'110m HURDLES','13.28','THE PINK BANDANA',SK[0],{'bandana':True}),
   'N6':('TATE TAYLOR','TEXAS TECH','TTU',(200,16,46),(20,20,20),'100m','9.92','WORLD U20 CHAMPION',SK[1],{}),
   'N5':('QUINCY WILSON','MARYLAND','MD',(225,24,54),(255,210,0),'400m','OLY GOLD @ 16','4×400 · PARIS 2024',SK[2],{'nb':True}),
   'N4':('KENDRICK SMALLWOOD','TEXAS','TEXAS',(191,87,0),(255,255,255),'110m HURDLES','12.95','#2 IN THE WORLD 2026',SK[3],{}),
   'N3':('KANYINSOLA AJAYI','AUBURN','AU',(12,35,64),(232,119,34),'100m','9.72w','NCAA CHAMPION',SK[2],{}),
   'N2':('JAIDEN REID','LSU','LSU',(70,29,124),(253,208,35),'200m','19.63','COLLEGIATE RECORD',SK[1],{}),
   'N1':("JA'KOBE THARP",'AUBURN','AU',(232,119,34),(12,35,64),'110m HURDLES','12.75','WORLD RECORD',SK[0],{'crown':True})}
RANK={'N7':7,'N6':6,'N5':5,'N4':4,'N3':3,'N2':2,'N1':1}
def athlete(img,cx,cy,sc,jer,trim,ab,skin,ex,t):
    # front-view cartoon sprinter; (cx,cy)=feet centre, height ~ 900*sc
    L=Image.new('RGBA',(700,1000),(0,0,0,0)); d=ImageDraw.Draw(L); X=350; b=6*math.sin(t*3.2)
    sk2=tuple(max(0,c-22) for c in skin)
    # legs
    for sx in (-1,1):
        d.rounded_rectangle((X+sx*70-38,640,X+sx*70+38,930),34,fill=skin)
        sh=(150,150,160) if ex.get('nb') else trim; d.rounded_rectangle((X+sx*70-58,905,X+sx*70+52,965),26,fill=sh,outline=(20,20,20),width=4)
        if ex.get('nb'): txt(d,(X+sx*70-2,935),'N',AN(46),(255,255,255),sw=3,sf=(30,30,30))
        else: d.line((X+sx*70-40,945,X+sx*70+40,945),fill=WH,width=6)
    # shorts
    d.polygon([(X-120,560+b),(X+120,560+b),(X+130,720),(X+10,720),(X,680),(X-10,720),(X-130,720)],fill=jer)
    d.line((X-125,700,X-15,700),fill=trim,width=10); d.line((X+15,700,X+125,700),fill=trim,width=10)
    # arms (power pose: fists at hips)
    for sx in (-1,1):
        d.line([(X+sx*120,300+b),(X+sx*190,440+b),(X+sx*135,560+b)],fill=skin,width=56,joint='curve')
        d.ellipse((X+sx*135-36,560+b-36,X+sx*135+36,560+b+36),fill=sk2)
    # tank top
    d.polygon([(X-125,290+b),(X-70,250+b),(X-45,330+b),(X+45,330+b),(X+70,250+b),(X+125,290+b),(X+120,590+b),(X-120,590+b)],fill=jer)
    d.line([(X-70,250+b),(X-45,330+b),(X+45,330+b),(X+70,250+b)],fill=trim,width=10)
    f=AN(130 if len(ab)<=3 else (100 if len(ab)<=4 else 84)); txt(d,(X,440+b),ab,f,trim,sw=5,sf=(0,0,0) if trim!=(20,20,20) else (255,255,255))
    # neck + head
    d.rounded_rectangle((X-34,190+b,X+34,270+b),20,fill=sk2)
    hy=135+b; d.ellipse((X-95,hy-110,X+95,hy+110),fill=skin)
    d.ellipse((X-108,hy-20,X-80,hy+30),fill=sk2); d.ellipse((X+80,hy-20,X+108,hy+30),fill=sk2)
    d.chord((X-97,hy-118,X+97,hy+40),180,360,fill=(20,16,14))   # short hair
    if ex.get('bandana'):
        d.polygon([(X-100,hy-48),(X+100,hy-48),(X+97,hy-10),(X-97,hy-10)],fill=(255,105,180))
        for i in range(5): d.ellipse((X-80+i*40,hy-38,X-68+i*40,hy-26),fill=(255,255,255))
        d.polygon([(X+95,hy-30),(X+165,hy-70+8*math.sin(t*6)),(X+150,hy-10)],fill=(255,105,180)); d.polygon([(X+95,hy-25),(X+170,hy+10+8*math.sin(t*6+1)),(X+130,hy+20)],fill=(240,80,160))
    for sx in (-1,1): d.ellipse((X+sx*38-13,hy+5,X+sx*38+13,hy+31),fill=(255,255,255)); d.ellipse((X+sx*38-6,hy+12,X+sx*38+6,hy+24),fill=(15,10,10))
    d.arc((X-40,hy+30,X+40,hy+80),20,160,fill=(40,20,15),width=7)
    L=L.resize((int(700*sc),int(1000*sc)),Image.BILINEAR); img.alpha_composite(L,(int(cx-350*sc),int(cy-965*sc)))
    if ex.get('crown'): pe(img,'👑',cx,cy-1000*sc-40*math.sin(t*3)*0-10,190*sc)
def slot(img,t,p):
    nm,sch,ab,jer,trim,ev,tm,line,skin,ex=A[p]; i0,i1,i2,i3=[S(p,i) for i in range(4)]
    put(img,clip('ABC'[RANK[p]%3],(t-i0)*30+RANK[p]*17),sat=.35,bri=.35); rays(img,t,jer,cy=900,a=60); dim(img,.25,tuple(c//4 for c in jer)); grad(img,.6,.9)
    d=ImageDraw.Draw(img)
    k=pop(t,i0); s=RANK[p]
    slam(img,f'#{s}',170,350,260 if s>1 else 300,t,i0,YL if s==1 else WH,12,rot=6)
    # character slides in
    u=eo((t-i1)/.45) if t>=i1 else 0
    if u>0: athlete(img,W/2+170+(1-u)*900,1460,.78,jer,trim,ab,skin,ex,t)
    if t>=i1:
        slam(img,nm,W/2,545,96 if len(nm)<15 else 80,t,i1,WH,9)
        pill(d,W/2,655,sch,AN(56),jer,trim if trim!=(20,20,20) else WH,pop(t,i1+.15),outline=WH)
    if t>=i2:
        kk=pop(t,i2); card_box(d,300,1120,470,330,kk,col=(14,14,20),out=trim if trim!=(20,20,20) else WH)
        if kk>.6: txt(d,(300,1010),ev,AN(52),(200,200,210)); txt(d,(300,1130),tm,AN(150 if len(tm)<7 else 72),YL,sw=6)
    if t>=i3: stamp(img,line,1440,(255,105,180) if ex.get('bandana') else (RD if s==1 else (20,120,60)),t-i3,80)
    if p=='N7' and t>=i2-.9 and t<i3: pe(img,'🎀',780,560,0)
def g_hook(img,t):
    t1=S('HOOK',1); put(img,clip('B',t*30),z=1+.04*t); grad(img,.7,.9); rays(img,t,YL,a=30); d=ImageDraw.Draw(img)
    slam(img,'TOP 7',W/2,480,330,t,0.05,YL,14)
    slam(img,'COLLEGE SPRINTERS',W/2,720,100,t,.5,WH,9); slam(img,'+ HURDLERS',W/2,840,100,t,.8,WH,9)
    txt(d,(W/2,950),'RIGHT NOW · 2026',AN(60),(200,200,210),sw=4) if t>1.1 else None
    if t>=t1: stamp(img,'#1 BROKE A WORLD RECORD',1200,RD,t-t1,84); pe(img,'🤯',W/2,1400,170,pop(t,t1+.3))
def g_outro(img,t):
    t0,t1=S('OUTRO',0),S('OUTRO',1); dim(img,1,(10,10,14)); rays(img,t,OR,a=26); d=ImageDraw.Draw(img)
    slam(img,'WHO IS TOO LOW?',W/2,360,120,t,t0,WH,12)
    order=['N7','N6','N5','N4','N3','N2','N1']
    for i,p in enumerate(order):
        nm=A[p][0]; kk=pop(t,t0+.08*i); y=560+i*130
        if kk>.1:
            d.rounded_rectangle((150,y-52,930,y+52),26,fill=(22,22,30),outline=A[p][3],width=6)
            txt(d,(220,y),f'#{RANK[p]}',AN(70),YL if RANK[p]==1 else WH,sw=3); txt(d,(300,y),nm,AN(56),WH,anchor='lm',sw=3); txt(d,(905,y),A[p][6],AN(50),YL,anchor='rm',sw=3)
    if t>=t1: slam(img,'COMMENT YOUR #1',W/2,1520,100,t,t1,YL,10); pe(img,'👇',W/2,1640+20*abs(math.sin(t*7)),0)
G={'HOOK':g_hook,'OUTRO':g_outro}
for p in A: G[p]=(lambda pp: (lambda img,t: slot(img,t,pp)))(p)
BIG=[0.05,S('HOOK',1)]+[S(p,0) for p in A]+[S(p,3) for p in A]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.5)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
