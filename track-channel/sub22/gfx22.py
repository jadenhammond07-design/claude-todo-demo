# gfx22.py : 200m graphics. Helpers (txt, font, panel, card, stamp, ...) are injected from ov.py at import time.
import math, random
from PIL import Image, ImageDraw

# ---------- top-down 200m track ----------
TS=7.0; TCX,TCY=600,520; RIN=36.5; LW=1.22; BEND=115.61
TRK=(150,44,28); TRK2=(120,34,22); INF=(28,70,40)
def rrun(L): return 36.8+(L-1)*LW
def tpos(L,dm,cx=TCX,cy=TCY,s=TS):
    rr=rrun(L)
    if dm<BEND:
        th=math.pi/2+BEND/rr-dm/rr; return (cx+rr*s*math.cos(th),cy+rr*s*math.sin(th))
    return (cx+(dm-BEND)*s,cy+rr*s)
def tdir(L,dm):
    a=tpos(L,max(0,dm-.5)); b=tpos(L,dm+.5); n=math.dist(a,b) or 1; return ((b[0]-a[0])/n,(b[1]-a[1])/n)
def arcpts(r,a0,a1,cx=TCX,cy=TCY,n=60):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def draw_track(img,hl=(),hcol=None,dim=1.0):
    L=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(L); s=TS; ro=(RIN+8*LW)*s; ri=RIN*s
    xf=TCX+84.39*s
    # infield
    d.polygon(arcpts(ri,90,270)+[(xf+60,TCY-ri),(xf+60,TCY+ri)],fill=INF+(230,))
    # bend + home straight + faded back straight
    d.polygon(arcpts(ro,90,270)+arcpts(ri,270,90),fill=TRK+(255,))
    d.rectangle([TCX,TCY+ri,xf+60,TCY+ro],fill=TRK+(255,))
    for i in range(12):
        a=int(255*(1-i/12)); d.rectangle([TCX+i*25,TCY-ro,TCX+(i+1)*25,TCY-ri],fill=TRK+(a,))
    for L_ in hl:
        r0=(RIN+(L_-1)*LW)*s; r1=r0+LW*s
        d.polygon(arcpts(r1,90,270)+arcpts(r0,270,90),fill=(hcol or (255,200,60))+(120,))
        d.rectangle([TCX,TCY+r0,xf,TCY+r1],fill=(hcol or (255,200,60))+(120,))
    for k in range(9):
        r=(RIN+k*LW)*s; d.line(arcpts(r,90,270),fill=(235,235,235,255),width=2)
        d.line([(TCX,TCY+r),(xf+60,TCY+r)],fill=(235,235,235,255),width=2)
        d.line([(TCX,TCY-r),(TCX+300,TCY-r)],fill=(235,235,235,120),width=2)
    d.line([(xf,TCY+ri),(xf,TCY+ro)],fill=(255,255,255,255),width=6)
    if dim<1: L.putalpha(L.getchannel('A').point(lambda v:int(v*dim)))
    img.alpha_composite(L)
    return ImageDraw.Draw(img)
def lab(d,xy,text,col=None,size=40,fill=(10,10,14,235)):
    col=col or OR; f=font('eb',size); w=f.getlength(text); x,y=xy
    d.rounded_rectangle([x-w/2-18,y-size*.75,x+w/2+18,y+size*.75],12,fill=fill,outline=col,width=4); txt(d,(x,y),text,f)
def arrow(d,a,b,col,w=10,hd=34):
    d.line([a,b],fill=col,width=w); ang=math.atan2(b[1]-a[1],b[0]-a[0])
    p1=(b[0]-hd*math.cos(ang-.45),b[1]-hd*math.sin(ang-.45)); p2=(b[0]-hd*math.cos(ang+.45),b[1]-hd*math.sin(ang+.45)); d.polygon([b,p1,p2],fill=col)
def title(d,t,y=110,size=96): txt(d,(W/2,y),t,font('an',size),sw=6)
def inward(p,dist=150):
    x,y=p
    if x>TCX+5: return (x,y-dist)
    v=(TCX-x,TCY-y); n=math.hypot(*v) or 1; return (x+v[0]/n*dist,y+v[1]/n*dist)
def wt(s,k,frac):
    z=s['sent'][min(k,len(s['sent'])-1)]; return z['t0']-s['bt0']+(z['t1']-z['t0'])*frac

# ---------- graphics ----------
def g_double(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'THE DOUBLE TEST',170,110)
    if tb>st_t(s,1):
        k=back((tb-st_t(s,1))/.3); L=Image.new('RGBA',(1500,220),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(750,110),'100m × 2 + 0.4',font('an',170),sw=8); scaled_paste(img,L,k,W/2,430)
        if tb>st_t(s,1)+.8: card(img,'MOST SPRINTERS',None,tb-st_t(s,1)-.8,y=560)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); f=font('an',150); y=780
        parts=[('11.00',WH),(' × 2',WH),(' + 0.4',OR),(' = 22.4',RED)]; tot=sum(f.getlength(p) for p,_ in parts); x=W/2-tot/2
        for i,(p,c) in enumerate(parts):
            if tt>i*.35: txt(d,(x,y),p,f,fill=c,anchor='lm',sw=7)
            x+=f.getlength(p)
def g_chang(img,tb,s):
    d=ImageDraw.Draw(img)
    stat(img,'CHANG & KRAM · 2007',['UNIVERSITY OF COLORADO','SPRINTERS ON CURVES','MEASURED EACH LEG'],tb,'L')
    if tb>st_t(s,1):
        tt=tb-st_t(s,1); x0=1180; txt(d,(1480,300),'PUSH FORCE ON A CURVE',font('bi',48),fill=OR,sw=5)
        shrink=.18*eo((tb-st_t(s,2))/1.0) if tb>st_t(s,2) else 0
        for i,(nm,frac,col) in enumerate([('RIGHT',1.0,GRN),('LEFT',.84-shrink,RED)]):
            k=eo((tt-i*.35)/.6); y=400+i*170
            d.rectangle([x0,y,x0+560,y+90],fill=(40,40,48)); d.rectangle([x0,y,x0+560*frac*k,y+90],fill=col)
            txt(d,(x0-20,y+45),nm,font('eb',46),anchor='rm')
        if tt>1.2: txt(d,(1460,780),'INSIDE LEG PUSHES LESS',font('eb',44),fill=WH,sw=5)
    if tb>st_t(s,2): stamp(img,'TIGHTER CURVE = WEAKER LEFT',RED,tb-st_t(s,2)-.6,y=820) if tb>st_t(s,2)+.6 else None
def g_churchill(img,tb,s):
    d=ImageDraw.Draw(img)
    stat(img,'CHURCHILL ET AL. · 2015',['FILMED REAL SPRINTERS','STRAIGHT vs BEND'],tb,'L')
    if tb>st_t(s,1):
        k=back((tb-st_t(s,1))/.3); L=Image.new('RGBA',(700,330),(0,0,0,0)); g=ImageDraw.Draw(L)
        txt(g,(350,140),'−2.3%',font('an',230),fill=RED,sw=8); txt(g,(350,290),'SPEED ON THE BEND',font('eb',44),fill=WH,sw=5)
        scaled_paste(img,L,k,1460,330 if tb>st_t(s,2) else 480)
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); x0=1180
        for i,(nm,base,new,col,arw) in enumerate([('LEFT FOOT · GROUND TIME',.62,.80,RED,'▲ LONGER'),('RIGHT STEP · LENGTH',.80,.66,RED,'▼ SHORTER')]):
            k=eo((tt-i*.4)/.6); y=560+i*170
            txt(d,(x0,y-30),nm,font('eb',38),fill=(210,210,220),anchor='lm')
            d.rectangle([x0,y,x0+560,y+70],fill=(40,40,48)); v=base+(new-base)*k
            d.rectangle([x0,y,x0+560*v,y+70],fill=col); d.line([(x0+560*base,y-8),(x0+560*base,y+78)],fill=WH,width=4)
            if k>.6: txt(d,(x0+560*v+20,y+35),arw,font('eb',36),fill=WH,anchor='lm')
def g_lanes(img,tb,s):
    hl=(1,2) if tb<st_t(s,2) else (8,)
    d=draw_track(img,hl,(255,200,60) if tb<st_t(s,2) else TEAL)
    title(d,'LANE 1 vs LANE 8',110)
    if tb<st_t(s,2):
        p=tpos(1,40); lab(d,inward(p,140),'TIGHTEST CURVE',RED)
        if tb>st_t(s,1): stat(img,'LANES 1 & 2',['TIGHTER CURVE','LEFT LEG WORKS HARDER'],tb-st_t(s,1),'R')
    else:
        tt=tb-st_t(s,2)
        for L_ in range(1,9):
            p=tpos(L_,0); runner_dot(d,p[0],p[1],TEAL if L_==8 else (170,170,180),16 if L_==8 else 10)
        p8=tpos(8,0); dv=tdir(8,0)
        if tb>st_t(s,3):
            k=eo((tb-st_t(s,3))/.4); C=Image.new('RGBA',img.size,(0,0,0,0)); g=ImageDraw.Draw(C)
            a=math.atan2(dv[1],dv[0]); R=420*k
            g.polygon([p8,(p8[0]+R*math.cos(a-.35),p8[1]+R*math.sin(a-.35)),(p8[0]+R*math.cos(a+.35),p8[1]+R*math.sin(a+.35))],fill=(90,220,255,70))
            img.alpha_composite(C); d=ImageDraw.Draw(img)
            lab(d,(p8[0]+60,p8[1]-60),'NOBODY AHEAD',TEAL)
        lab(d,inward(tpos(8,30),190),'LANE 8',TEAL)
        if tb>st_t(s,4): stamp(img,'RUNNING BLIND',TEAL[:3] if False else (20,120,170),tb-st_t(s,4),y=820)
def g_curvemap(img,tb,s):
    m=s['ex'].get('m','force')
    if m=='line': return g_line(img,tb,s)
    d=draw_track(img)
    if m=='force':
        title(d,'WHY CURVES ARE HARD',110)
        dm=8+40*eo(cl(tb/3.2)); p=tpos(4,dm)
        if tb>st_t(s,1):
            tt=tb-st_t(s,1); dv=tdir(4,dm); e=(p[0]+dv[0]*520,p[1]+dv[1]*520)
            dashed(d,p,e,RED,6,22); k=eo(cl(tt/1.2)); g=(p[0]+dv[0]*480*k,p[1]+dv[1]*480*k)
            runner_dot(d,g[0],g[1],(120,120,130),14); lab(d,(e[0]+40,e[1]-50),'WITHOUT IT',RED)
            stamp(img,'THE CURVE THROWS YOU OUT',RED,tt-.8,y=820) if tt>.8 else None
        c=inward(p,160); arrow(d,p,c,GRN,10); lab(d,inward(p,215),'PUSH IN',GRN)
        runner_dot(d,p[0],p[1],OR,18)
        stat(img,'EVERY STEP',['PUSH TOWARD THE INSIDE','LEAN INTO IT'],tb-.6,'R')
    else:  # sling
        title(d,'THE SLINGSHOT',110)
        sched=[(0,40),(.9,100),(2.2,BEND),(3.6,175),(4.8,200)]; dm=200
        for (ta,da),(tz,dz) in zip(sched,sched[1:]):
            if ta<=tb<tz: dm=da+(dz-da)*(tb-ta)/(tz-ta); break
        for i in range(40):
            q=tpos(4,max(0,dm-i*1.2)); r=14*(1-i/40); d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=OR+(0,) if False else OR)
        p=tpos(4,dm); runner_dot(d,p[0],p[1],OR,20)
        lab(d,inward(tpos(4,60),150),'95% · RELAXED',TEAL)
        if dm>=BEND-2:
            e=tpos(4,BEND); tt=tb-2.2; k=back(cl(tt/.3))
            for j in range(6):
                y=e[1]-60+j*22; d.line([(e[0]+40,y),(e[0]+40+300*eo(cl(tt/.4)),y)],fill=WH,width=4)
            L=Image.new('RGBA',(700,160),(0,0,0,0)); g=ImageDraw.Draw(L); txt(g,(350,80),'SLINGSHOT!',font('an',130),fill=OR,sw=8)
            scaled_paste(img,L,k,e[0]+250,e[1]-150)
        if tb>st_t(s,2): stamp(img,'RACES ARE WON HERE',GRN,tb-st_t(s,2),y=820)
def g_line(img,tb,s):
    d=ImageDraw.Draw(img); C=(1500,1450); ri,ro=950,1250
    P=arcpts(ro,268,196,C[0],C[1])+arcpts(ri,196,268,C[0],C[1]); d.polygon(P,fill=TRK)
    d.line(arcpts(ri,268,196,C[0],C[1]),fill=WH,width=10); d.line(arcpts(ro,268,196,C[0],C[1]),fill=WH,width=10)
    d.polygon(arcpts(ri-6,268,196,C[0],C[1])+[(C[0],C[1])],fill=INF)
    k=eo(cl(tb/1.6))
    pin=arcpts(ri+70,262,262-60*k,C[0],C[1]); pout=arcpts(ro-70,262,262-60*k,C[0],C[1])
    if len(pin)>1: d.line(pin,fill=GRN,width=14,joint='curve')
    if tb>st_t(s,1) and len(pout)>1: d.line(pout,fill=RED,width=14,joint='curve')
    title(d,'HUG THE INSIDE',110)
    lab(d,arcpts(ri+70,228,228,C[0],C[1])[0],'≈ 1 FOOT FROM THE LINE',GRN)
    if tb>st_t(s,1):
        lab(d,arcpts(ro-70,238,238,C[0],C[1])[0],'OUTSIDE',RED)
        stat(img,'RUN WIDE',['+2 METERS ON THE BEND','≈ 0.2 SECONDS LOST'],tb-st_t(s,1),'R')
    if tb>st_t(s,2):
        tt=tb-st_t(s,2); q=arcpts(ri,232,232,C[0],C[1])[0]; r=40+10*math.sin(tt*10)
        d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],outline=RED,width=8)
        stamp(img,'NEVER STEP ON THE LINE',RED,tt,y=820) if tb<st_t(s,3) else stamp(img,'= DISQUALIFIED',RED,tb-st_t(s,3),y=820)
def g_stagger(img,tb,s):
    m=s['ex'].get('m','stagger')
    if m=='blocks':
        d=ImageDraw.Draw(img); C=(1500,1500); ri,ro=1050,1300
        d.polygon(arcpts(ro,272,198,C[0],C[1])+arcpts(ri,198,272,C[0],C[1]),fill=TRK)
        d.line(arcpts(ri,272,198,C[0],C[1]),fill=WH,width=10); d.line(arcpts(ro,272,198,C[0],C[1]),fill=WH,width=10)
        title(d,'SET YOUR BLOCKS',110)
        b=arcpts(1235,266,266,C[0],C[1])[0]; aim=arcpts(ri+15,236,236,C[0],C[1])[0]
        if tb>st_t(s,1):
            tt=tb-st_t(s,1); ang=math.degrees(math.atan2(aim[1]-b[1],aim[0]-b[0]))
            B=Image.new('RGBA',(170,80),(0,0,0,0)); g=ImageDraw.Draw(B); g.rounded_rectangle([0,10,170,70],10,fill=(60,60,70),outline=WH,width=4)
            g.rectangle([20,0,50,80],fill=(200,200,210)); g.rectangle([100,0,130,80],fill=(200,200,210))
            B=B.rotate(-ang,expand=True,resample=Image.BICUBIC); scaled_paste(img,B,back(cl(tt/.3)),b[0],b[1])
            lab(d,(b[0]+40,b[1]+120),'OUTSIDE EDGE',OR)
            if tt>1.6:
                k=eo(cl((tt-1.6)/.8)); e=(b[0]+(aim[0]-b[0])*k,b[1]+(aim[1]-b[1])*k); arrow(d,b,e,GRN,10)
                if k>.9: lab(d,(aim[0]-40,aim[1]+110),'AIM AT THE INSIDE LINE',GRN)
        if tb>st_t(s,2): card(img,'FIRST STEPS GO STRAIGHT',None,tb-st_t(s,2),y=760)
    else:
        d=draw_track(img); title(d,'THE STAGGER',110)
        k=0 if tb<st_t(s,2) else eo(cl((tb-st_t(s,2)-.2)/2.2))
        for L_ in range(1,9):
            dm=200*k; p=tpos(L_,dm); hl=L_ in (3,8) and tb>st_t(s,1)
            runner_dot(d,p[0],p[1],OR if L_==3 and hl else (TEAL if hl else (190,190,200)),16 if hl else 11)
        if st_t(s,1)<tb<st_t(s,2):
            lab(d,inward(tpos(3,0),120),'LANE 3',OR); lab(d,(tpos(8,0)[0]-20,tpos(8,0)[1]-60),'LANE 8 · WAY AHEAD?',TEAL)
            stamp(img,'DON\'T PANIC',RED,tb-st_t(s,1)-.8,y=820) if tb>st_t(s,1)+.8 else None
        if tb>st_t(s,2): stat(img,'THE STAGGER IS FAIR',['OUTSIDE LANES = BIGGER CURVE','SO THEY START AHEAD'],tb-st_t(s,2),'R')
        if tb>st_t(s,3): stamp(img,'EVERYBODY RUNS 200 m',GRN,tb-st_t(s,3),y=820)
def g_energy(img,tb,s):
    d=ImageDraw.Draw(img); stat(img,'SPENCER & GASTIN · 2001',['WHERE SPRINTERS','GET THEIR ENERGY'],tb,'L')
    cx,cy,R=1400,560,260
    if tb>st_t(s,2):
        k=eo((tb-st_t(s,2))/.9); d.pieslice([cx-R,cy-R,cx+R,cy+R],-90,-90+360*.71*k,fill=OR)
        if k>.6: txt(d,(cx-40,cy+40),'70%',font('an',110),sw=6); txt(d,(cx,cy+R+50),'ANAEROBIC · FAST TANK',font('eb',42),fill=OR,sw=5)
    if tb>st_t(s,3):
        k=eo((tb-st_t(s,3))/.7); d.pieslice([cx-R,cy-R,cx+R,cy+R],-90+360*.71,-90+360*(.71+.29*k),fill=TEAL)
        if k>.6: txt(d,(cx+150,cy-140),'30%',font('an',80),fill=(10,10,14)); txt(d,(cx,cy+R+105),'AEROBIC',font('eb',42),fill=TEAL,sw=5)
    if tb>st_t(s,2): d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=WH,width=6)
def gauge(d,cx,cy,v,lab_,col):
    d.rounded_rectangle([cx-110,cy-260,cx+110,cy+260],30,fill=(30,30,36),outline=WH,width=6)
    h=500*max(0,v); d.rounded_rectangle([cx-95,cy+245-h,cx+95,cy+245],22,fill=col if v>.15 else RED)
    txt(d,(cx,cy+320),lab_,font('eb',42),fill=WH,sw=4)
def g_tank(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'YOUR FAST TANK',150,100); dm=200*cl((tb-.3)/3.6)
    gauge(d,640,560,1-dm/120,'ALL OUT EARLY',OR); gauge(d,1280,560,1-dm/215,'95% + RELAXED',GRN)
    txt(d,(W/2,560),f'{int(dm)} m',font('an',120),sw=6)
    if dm>150: stamp(img,'SAND AT 150 m',RED,tb-(.3+3.6*150/200),y=330)
def g_records(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'200m LEGENDS',130,100); m=s['ex'].get('m',0)
    rows=[('USAIN BOLT','19.19','BERLIN 2009'),('NOAH LYLES','19.31','EUGENE 2022'),('MICHAEL JOHNSON','19.32','ATLANTA 1996')]
    for i,(nm,tm,wh) in enumerate(rows):
        hot=(m==0 and i==0) or (m==1 and i==2); t0=.15*i if m==1 else (0 if i==0 else 99)
        if tb<t0: continue
        k=eo((tb-t0)/.4); y=330+i*175; x0=260+(1-k)*-500
        panel(d,[x0,y-70,x0+1400,y+70],edge=OR if hot else (90,90,100),fill=(10,10,14,235) if hot else (10,10,14,170))
        txt(d,(x0+50,y),nm,font('an',90),fill=WH if hot or m==0 else (170,170,180),anchor='lm')
        txt(d,(x0+930,y),tm,font('an',110),fill=OR if hot else (200,200,210),anchor='mm')
        txt(d,(x0+1360,y),wh,font('eb',36),fill=(200,200,210),anchor='rm')
    if m==0 and tb>st_t(s,1): stamp(img,'WORLD RECORD',OR,tb-st_t(s,1)-.4,y=820) if tb>st_t(s,1)+.4 else None
    if m==1:
        if st_t(s,1)<tb<st_t(s,2): card(img,'STRAIGHT UP · SHORT FAST STEPS',None,tb-st_t(s,1),y=840)
        if tb>st_t(s,2): stamp(img,'LASTED 12 YEARS',GRN,tb-st_t(s,2),y=820)
def g_lyles22(img,tb,s):
    d=ImageDraw.Draw(img); x0,x1=220,1720; n=8; ytop=300; lh=66
    for i in range(n):
        y=ytop+i*lh; d.rectangle([x0,y,x1,y+lh-6],fill=TRK); txt(d,(x0-30,y+lh/2),str(i+1),font('eb',34),anchor='rm')
    d.line([(x1,ytop-20),(x1,ytop+n*lh+10)],fill=WH,width=8); txt(d,(x0,ytop-40),'100 m',font('eb',34),fill=(200,200,210)); txt(d,(x1,ytop-40),'200 m',font('eb',34),fill=(200,200,210))
    LY=4; u=cl((tb-.3)/5.6)
    def prog(i):
        lead=.06 if i!=LY else 0
        base=u+lead*(1-u)**0 * (1-eo(u)) * 1.0
        if i==LY: return eo(u)*1.0
        return min(1,lead*(1-u)+eo(u)*(.955+.004*(i%3)))
    for i in range(n):
        x=x0+(x1-x0)*prog(i); y=ytop+i*lh+lh/2-3; runner_dot(d,x,y,OR if i==LY else (190,190,200),24 if i==LY else 17)
    title(d,'THE LYLES PATTERN',170,100)
    if tb>st_t(s,1) and tb<st_t(s,2)+1.2: tagj(d,(x0+(x1-x0)*prog(LY),ytop+LY*lh+lh/2),'LYLES · NOT LEADING',tb-st_t(s,1),260,240)
    if tb>st_t(s,2)+1.6: stamp(img,'SLOWS DOWN THE LEAST',GRN,tb-st_t(s,2)-1.6,y=820)
def g_week(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'YOUR TRAINING WEEK',150,100)
    days=[('MON','SPEED',OR),('TUE','WEIGHTS',TEAL),('WED','SPEED\nENDURANCE',(170,60,255)),('THU','SPEED',OR),('FRI','LIGHT',(150,150,160)),('SAT','MEET',RED),('SUN','REST',(90,90,100))]
    for i,(dn,w,col) in enumerate(days):
        tt=tb-.08*i
        if tt<0: continue
        k=back(cl(tt/.3)); x=210+i*250; hot=col==OR and tb>st_t(s,1)
        L=Image.new('RGBA',(230,330),(0,0,0,0)); g=ImageDraw.Draw(L)
        panel(g,[5,5,225,325],edge=col if hot or col!=OR else (120,120,130),w=8 if hot else 4)
        txt(g,(115,60),dn,font('an',70),fill=col if hot else WH)
        txt(g,(115,200),w,font('eb',34 if '\n' not in w else 30),fill=WH,anchor='mm') if '\n' not in w else g.multiline_text((115,200),w,font=font('eb',28),fill=WH,anchor='mm',align='center')
        scaled_paste(img,L,k*(1.08 if hot else 1),x,500)
    if tb>st_t(s,2): card(img,'BLOCKS · FLYING 30s · CURVES',None,tb-st_t(s,2),y=740)
def g_food(img,tb,s):
    d=ImageDraw.Draw(img); title(d,'THE DAY BEFORE',150,100)
    items=[('RICE',(240,235,220)),('PASTA',(240,200,90)),('CHICKEN',(210,140,70))]
    for i,(nm,col) in enumerate(items):
        tt=tb-st_t(s,1)-i*.3
        if tt<0: continue
        k=back(cl(tt/.3)); L=Image.new('RGBA',(400,300),(0,0,0,0)); g=ImageDraw.Draw(L)
        panel(g,[5,5,395,295],edge=GRN); g.ellipse([120,40,280,170],fill=col,outline=WH,width=4); txt(g,(200,235),nm,font('an',70))
        scaled_paste(img,L,k,W/2+(i-1)*460,460)
    if tb>st_t(s,2): card(img,'💧 WATER ALL DAY'.replace('💧 ',''),None,tb-st_t(s,2),y=670)
    if tb>st_t(s,3): stamp(img,'NOTHING NEW',RED,tb-st_t(s,3),y=820)
CUES={'cues':[(2,0,'PUSH'),(3,15,'DRIVE'),(4,65,'FAST + RELAXED'),(5,BEND,'SLINGSHOT'),(6,160,'TALL + LOOSE'),(7,200,'RUN THROUGH')],
      'vis':[(1,0,'BLOCKS'),(1,60,'CURVE'),(1,BEND,'SLINGSHOT'),(1,165,'STAY TALL'),(1,200,'THROUGH THE LINE')]}
def g_cuesmap(img,tb,s):
    m=s['ex'].get('m','cues'); cues=CUES[m]
    if m=='vis':
        times=[wt(s,1,f) for f in (0,.18,.36,.6,.82)]
    else: times=[st_t(s,k) for k,_,_ in cues]
    d=draw_track(img,dim=.55 if m=='vis' else 1)
    title(d,'RUN IT IN YOUR HEAD' if m=='vis' else 'YOUR RACE CUES',110)
    if m=='vis':
        V=Image.new('RGBA',img.size,(60,40,140,60)); img.alpha_composite(V); d=ImageDraw.Draw(img)
    dm=0
    for i,(t0,(k,dd,_)) in enumerate(zip(times,cues)):
        if tb>=t0:
            nt=times[i+1] if i+1<len(times) else t0+1; nd=cues[i+1][1] if i+1<len(cues) else dd
            dm=dd+(nd-dd)*cl((tb-t0)/max(.1,nt-t0))
    if tb>=times[0]:
        for i in range(30):
            q=tpos(4,max(0,dm-i*1.5)); r=12*(1-i/30); d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=OR)
        p=tpos(4,dm); runner_dot(d,p[0],p[1],OR,18)
    offs={0:(0,-120),15:(-80,-70)}
    for t0,(k,dd,text) in zip(times,cues):
        if tb<t0: continue
        q=tpos(4,dd)
        if dd<BEND: tp=inward(q,150 if dd<30 else 170)
        else: tp=(q[0],q[1]-{BEND:130,160:240,165:240,200:130}.get(dd,130))
        if dd==15: tp=(tp[0]+190,tp[1]+10)
        kk=back(cl((tb-t0)/.25)); d.line([q,tp],fill=WH,width=3)
        L=Image.new('RGBA',(560,110),(0,0,0,0)); g=ImageDraw.Draw(L); f=font('an',64); w=f.getlength(text)
        g.rounded_rectangle([280-w/2-24,10,280+w/2+24,100],16,fill=(10,10,14,235),outline=OR if m=='cues' else (180,160,255),width=5); txt(g,(280,55),text,f)
        scaled_paste(img,L,kk,tp[0],tp[1])
GFX22={'double':g_double,'chang':g_chang,'churchill':g_churchill,'lanes':g_lanes,'curvemap':g_curvemap,'stagger':g_stagger,'energy':g_energy,
       'tank':g_tank,'records':g_records,'lyles22':g_lyles22,'week':g_week,'food':g_food,'cuesmap':g_cuesmap}
