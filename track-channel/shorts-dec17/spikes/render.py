# Debate Short 1: SUPER SPIKES. Are today's records real, or is it the shoes?
import sys; sys.path.insert(0,'..')
from kit import *
REPL=[('nine point four','9.4'),('Twenty millimeters','20 millimeters'),("shouldn't","shouldn't")]
CH=build_caps(REPL); KEY=('RECORDS',"SHOULDN'T",'COUNT','SUPER','SPIKES','NAILS','TRAMPOLINE','FOAM','CARBON','PLATE','SPRINGBOARD','FALLING','RULE','20','MAX','REAL?','SHOES?','BOLT','9.4','YES','NO.','COMMENT')
TH=dict(acc=YL,cap=WH,dim=(0,0,0),capy=1690,capsw=9)
P0=parts()
def shoe(img,cx,cy,s,kind,t=0,squash=0.0,flex=0.0):
    # side-view spike facing right. kind 'old' = thin sole, 'super' = thick foam + carbon plate
    L=Image.new('RGBA',(int(420*s),int(300*s)),(0,0,0,0)); d=ImageDraw.Draw(L); ox,oy=L.width*0.5,L.height*0.55
    P=lambda x,y:(ox+x*s,oy+y*s)
    sole=12 if kind=='old' else 46*(1-0.35*squash)
    up=[P(-170,0),P(-172,-60),P(-150,-95),P(-95,-100),P(-40,-80),P(40,-55),P(130,-30),P(175,-8),P(178,0)]
    d.polygon(up,fill=(30,30,36),outline=WH,width=max(2,int(4*s)))
    for i in range(4): x=-60+i*45; d.line([P(x,-78+i*12),P(x+30,-70+i*12)],fill=WH,width=max(2,int(5*s)))
    d.line([P(-150,-45),P(150,-18)],fill=OR,width=max(3,int(9*s)))
    if kind=='old':
        d.rectangle([P(-172,0),P(178,sole)],fill=(70,70,80))
    else:
        d.rounded_rectangle([P(-172,0),P(178,sole)],int(14*s),fill=OR)
        for i in range(6): d.line([P(-150+i*55,sole*0.3),P(-130+i*55,sole*0.7)],fill=(255,170,80),width=max(2,int(4*s)))
        bend=-18*flex; d.line([P(-160,sole*0.5),P(10,sole*0.5+bend*0.3),P(170,sole*0.5+bend)],fill=(15,15,18),width=max(3,int(8*s)))
    for i in range(5):
        x=40+i*28; d.polygon([P(x,sole),P(x+12,sole),P(x+6,sole+26)],fill=(210,210,220))
    img.alpha_composite(L,(int(cx-L.width/2),int(cy-L.height/2)))
# ---------------- sections ----------------
def g_hook(img,t):
    t1=S('HOOK',1); fz=t1+0.05
    if t<fz:
        put(img,clip('B',20+t*30)); grad(img,0.7,0.9); d=ImageDraw.Draw(img); rec(d,t)
        slam(img,"TODAY'S RECORDS",W/2,430,110,t,0.05)
        slam(img,"DON'T COUNT?",W/2,590,150,t,0.75,RD,12,stretch=True)
    else:
        fi=20+fz*30; J=joints('B',fi); f_='1' if J['toe1'][1]>J['toe-1'][1] else '-1'; x=(J['toe'+f_][0]+J['heel'+f_][0])/2; y=(J['toe'+f_][1]+J['heel'+f_][1])/2
        u=eo((t-fz)/0.5); z=1+0.9*u; cx=W/2+(x-W/2)*u; cy=H/2+(y-H/2)*u
        put(img,clip('B',fi),z,cx,cy,sat=1-0.5*u); grad(img,0.6,0.85); d=ImageDraw.Draw(img); rec(d,t,'PAUSED')
        x0=min(max(0,cx*z-W/2),W*z-W); y0=min(max(0,cy*z-H/2),H*z-H)
        p=eo((t-fz-0.2)/0.4); sx=x*z-x0; sy=y*z-y0-20*z; r=190
        if p>0: d.arc((sx-r,sy-r,sx+r,sy+r),-90,-90+360*p,fill=RD,width=16)
        slam(img,'BECAUSE OF THESE',W/2,450,120,t,fz,YL)
def g_what(img,t):
    t0,t1,t2=[S('WHAT',i) for i in range(3)]
    if t<t1:
        put(img,clip('C',(t-t0)*30+10)); grad(img,0.6,0.9); rays(img,t,OR,a=25)
        slam(img,'SUPER',W/2,520,230,t,t0,YL,12); slam(img,'SPIKES',W/2,760,230,t,t0+0.25,WH,12,stretch=True)
        return
    put(img,clip('B',(t-t0)*30),sat=0.4,bri=0.35); rays(img,t,(120,30,20),a=30); d=ImageDraw.Draw(img)
    k=pop(t,t1); card_box(d,W/2,560,900,470,k,out=GR)
    if k>0.6:
        txt(d,(W/2,400),'OLD SPIKES',AN(80),GR); shoe(img,W/2,600,1.5*k,'old')
        if t>t1+0.6: pe(img,'🔩',W/2-150,700,90,pop(t,t1+0.6)); pe(img,'🔩',W/2+170,700,90,pop(t,t1+0.75),rot=30)
    k2=pop(t,t2)
    if k2>0:
        b=abs(math.sin((t-t2)*7))*math.exp(-(t-t2)*1.2); sq=max(0,math.cos((t-t2)*7))*math.exp(-(t-t2)*1.2)
        card_box(d,W/2,1180,900,520,k2,out=OR)
        if k2>0.6:
            txt(d,(W/2,1000),'SUPER SPIKES',AN(84),YL); shoe(img,W/2,1210-60*b,1.5*k2,'super',squash=sq*0.8)
            pe(img,'🤸',W/2+330,1060,110,pop(t,t2+0.3))
def g_how(img,t):
    t0,t1=S('HOW',0),S('HOW',1); u=t-t0
    rays(img,t,OR,a=34); d=ImageDraw.Draw(img)
    sq=max(0,math.sin(u*6))*0.9 if t<t1 else 0.15*max(0,math.sin(u*6)); fl=0 if t<t1 else max(0,math.sin((t-t1)*5))
    shoe(img,W/2,820,2.3,'super',squash=sq,flex=fl)
    slam(img,'BOUNCY FOAM',W/2,330,120,t,t0,OR)
    if t<t1:
        for i in range(3):
            a=(u*1.5+i/3)%1; y=1040-260*a; x=W/2-200+i*200
            d.polygon([(x,y-40),(x-34,y),(x+34,y)],fill=YL+(int(255*(1-a)),)); d.rectangle((x-12,y,x+12,y+50),fill=YL+(int(255*(1-a)),))
        pill(d,W/2,1150,'ENERGY BACK ⬆'.replace(' ⬆',''),AN(64),YL,BG0,pop(t,t0+0.8))
    else:
        slam(img,'+ CARBON PLATE',W/2,470,100,t,t1,WH)
        x=W/2+300; d.line([(x-120,1000),(x+0,940)],fill=YL,width=12)
        stamp(img,'SPRINGBOARD',1170,(40,40,50),t-t1-1.1,110)
def g_proof(img,t):
    t0,t1,t2,t3=[S('PROOF',i) for i in range(4)]
    put(img,clip('C',(t-t0)*30+40)); grad(img,0.75,0.9); d=ImageDraw.Draw(img); rec(d,t,'LIVE')
    if t<t1:
        slam(img,'RECORDS',W/2,420,150,t,t0,YL); slam(img,'FALLING',W/2,580,150,t,t0+0.3,RD,stretch=True)
        for i in range(6):
            ti=t0+0.4+i*0.28
            if t<ti: continue
            v=t-ti; x=180+(i%3)*360+(i//3)*120; y=700+i//3*90+900*v*v; r=v*220*(1 if i%2 else -1)
            if y<1600:
                L=Image.new('RGBA',(230,110),(0,0,0,0)); g=ImageDraw.Draw(L); g.rounded_rectangle((5,5,225,105),20,fill=RD,outline=WH,width=5); txt(g,(115,55),'WR ❌'.replace(' ❌',''),AN(70),WH)
                L=L.rotate(r,expand=True,resample=Image.BICUBIC); img.alpha_composite(L,(int(x-L.width/2),int(y-L.height/2)))
    elif t<t2:
        slam(img,'WORLD ATHLETICS',W/2,420,100,t,t1); stamp(img,'NEW RULE',600,RD,t-t1-0.5,140)
        pe(img,'🚨',W/2,800,160,pop(t,t1+0.8),rot=12*math.sin(t*14))
    else:
        dim(img,0.45); d=ImageDraw.Draw(img)
        shoe(img,W/2+60,760,2.1,'super')
        p=eo((t-t2)/0.4); y0=791; y1=y0+97*p; x=180
        d.line([(x-25,y0),(x+40,y0)],fill=YL,width=8); d.line([(x-25,y1),(x+40,y1)],fill=YL,width=8); d.line([(x,y0),(x,y1)],fill=YL,width=8)
        slam(img,'20 mm',W/2,420,220,t,t2+0.2,YL,12)
        if t>t3: stamp(img,'MAX FOR SPRINTS',1150,RD,t-t3,110)
def g_debate(img,t):
    t0,t1,t2=[S('DEBATE',i) for i in range(3)]
    split(img,t,(25,90,40),(150,25,35)); put(img,clip('A',(t-t0)*30+60),sat=0.2,bri=0.55); dim(img,0.25); d=ImageDraw.Draw(img)
    slam(img,'BE HONEST',W/2,350,110,t,t0)
    if t>t1:
        k=pop(t,t1); card_box(d,290,800,430,430,k,col=(20,70,35),out=GN)
        if k>0.6: pe(img,'🏃',290,740,180,k); txt(d,(290,930),'REAL?',AN(100),WH)
    if t>t2:
        k=pop(t,t2); card_box(d,790,800,430,430,k,col=(90,20,25),out=RD)
        if k>0.6: pe(img,'👟',790,740,180,k,rot=-10*math.sin(t*8)); txt(d,(790,930),'SHOES?',AN(100),WH)
        slam(img,'VS',W/2,800,120,t,t2+0.1,YL,12)
def g_outro(img,t):
    t0,t1,t2=[S('OUTRO',i) for i in range(3)]
    put(img,clip('A',(t-t0)*30+20)); grad(img,0.8,0.9); d=ImageDraw.Draw(img); rec(d,t)
    slam(img,'BOLT',W/2,400,200,t,t0,YL,12); slam(img,'+ SUPER SPIKES',W/2,560,90,t,t0+0.35)
    if t>t0+0.9:
        slam(img,'9.58',W/2-220,730,130,t,t0+0.9,GR); d=ImageDraw.Draw(img)
        if t>t0+1.1: d.line([(W/2-330,735),(W/2-110,725)],fill=RD,width=14)
        slam(img,'9.4?',W/2+230,730,170,t,t0+1.2,GN,12,stretch=True)
    if t>t1:
        k=pop(t,t1); s=1+0.06*math.sin(t*9)
        pill(d,W/2-220,1000,'YES',AN(120*s),GN,BG0,k,pad=60); pill(d,W/2+220,1000,'NO',AN(120*s),RD,WH,pop(t,t1+0.15),pad=70)
    if t>t2:
        pe(img,'👇',W/2,1300+20*abs(math.sin(t*7)),150,pop(t,t2)); slam(img,'COMMENT',W/2,1180,110,t,t2,WH)
G={'HOOK':g_hook,'WHAT':g_what,'HOW':g_how,'PROOF':g_proof,'DEBATE':g_debate,'OUTRO':g_outro}
BIG=[S('HOOK',1),S('WHAT',2),S('HOW',1),S('PROOF',1)+0.5,S('PROOF',2)+0.2,S('PROOF',3),S('DEBATE',2),S('OUTRO',0)+1.2]
for p,tp in P0.items(): imp(tp,1.3)
for e in sent: imp(e['t0'],0.6)
for tp in BIG: imp(tp,1.6)
def frame(fi):
    t=fi/FPS; img=Image.new('RGBA',(W,H),BG0+(255,)); G[part_at(t)](img,t)
    post(img,t,fi,CH,KEY,TH,list(P0.values()))
if __name__=='__main__':
    json.dump(BIG,open('big.json','w')); run(frame)
