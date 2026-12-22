# racekit: heats, kits, simple sprint model shared by plan.py and ov.py
import math
HZ=[13.72+9.14*i for i in range(10)]
# kit: b body, a accent, skin, hair(opt), hs hair scale
K={
'LYLES':dict(b=0x16245a,a=0xd22030,skin=0x5a3d2b,hair=0xe9e4d8,hs=[1.04,1.0,1.1]),
'SPEED':dict(b=0xc8102e,a=0x0a8a3c,skin=0x4a3020,hair=0x121212,hs=[1.05,1.08,1.1]),
'ANTHONY':dict(b=0x9d2235,a=0xffffff,skin=0x4a3020,hair=0x121212),
'METCALF':dict(b=0x002244,a=0x69be28,skin=0x3e281b),
'BOLT':dict(b=0xfed100,a=0x009b3a,skin=0x4a3020,hair=0x121212,hs=[1.0,.9,1.02]),
'HILL':dict(b=0x008e97,a=0xfc4c02,skin=0x4a3020,hair=0x121212,hs=[1.02,.9,1.04]),
'JOHNSON':dict(b=0x16245a,a=0xd4af37,skin=0x4a3020),
'ACHANE':dict(b=0xf2f2f2,a=0x008e97,skin=0x5a3d2b,hair=0x121212,hs=[1.06,1.12,1.12]),
'HOLLOWAY':dict(b=0x0021a5,a=0xfa4616,skin=0x4a3020,hair=0x121212,hs=[1.02,.9,1.04]),
'ALLEN':dict(b=0x004c54,a=0xa5acaf,skin=0x6b4a33,hair=0x2a1a10),
'TINCH':dict(b=0xb22234,a=0xffffff,skin=0x4a3020,hair=0x121212,hs=[1.08,1.2,1.15]),
'NEHEMIAH':dict(b=0xaa0000,a=0xb3995d,skin=0x4a3020,hair=0x121212,hs=[1.12,1.15,1.15]),
'POWELL':dict(b=0x16245a,a=0xd22030,skin=0x4a3020),
'GOODWIN':dict(b=0xbf5700,a=0xffffff,skin=0x4a3020,hair=0x121212),
'DAVIS':dict(b=0x16245a,a=0xd22030,skin=0x6b4a33,hair=0x3a2418,hs=[1.3,1.35,1.35]),
'RAMSEY':dict(b=0x101010,a=0xffb612,skin=0x4a3020,hair=0x121212,hs=[1.06,1.1,1.12]),
}
# heat: ev, D, track star A (far lane), famous B (near lane): (key, display name, mark, note)
H={
'h1':('100',100,('LYLES','NOAH LYLES',9.79,'OLYMPIC CHAMP'),('SPEED','ISHOWSPEED',11.0,'ESTIMATE')),
'h2':('100',100,('ANTHONY','JORDAN ANTHONY',9.95,'NCAA CHAMP'),('METCALF','DK METCALF',10.37,'NFL WR')),
'h3':('200',200,('BOLT','USAIN BOLT',19.19,'WORLD RECORD'),('HILL','TYREEK HILL',20.14,'NFL WR')),
'h4':('200',200,('JOHNSON','MICHAEL JOHNSON',19.32,'OLYMPIC CHAMP'),('ACHANE','DE\'VON ACHANE',20.20,'NFL RB')),
'h5':('110H',110,('HOLLOWAY','GRANT HOLLOWAY',12.81,'WORLD CHAMP'),('ALLEN','DEVON ALLEN',12.84,'NFL WR')),
'h6':('110H',110,('TINCH','CORDELL TINCH',12.87,'WORLD CHAMP'),('NEHEMIAH','RENALDO NEHEMIAH',12.93,'1981 WR • 49ERS')),
'h7':('LJ',0,('POWELL','MIKE POWELL',8.95,'WORLD RECORD'),('GOODWIN','MARQUISE GOODWIN',8.45,'NFL WR • OLYMPIAN')),
'h8':('LJ',0,('DAVIS','TARA DAVIS-WOODHALL',7.20,'OLYMPIC CHAMP'),('RAMSEY','JALEN RAMSEY',7.81,'NFL DB • HS JUMP')),
}
RT=.15
def tau(ev): return 1.0 if ev=='110H' else 1.2
def vmax(T,D,ev):
    u=T-RT; tt=tau(ev); return D/(u-tt*(1-math.exp(-u/tt)))
def z(T,D,ev,t):
    """distance from start at t seconds after gun"""
    if t<=RT: return 0.0
    tt=tau(ev); V=vmax(T,D,ev)
    if t<=T:
        u=t-RT; return V*(u-tt*(1-math.exp(-u/tt)))
    vf=V*(1-math.exp(-(T-RT)/tt)); return D+vf*1.4*(1-math.exp(-(t-T)/1.4))
def gap(h):
    ev,D,A,B=H[h]; w,l=(A,B) if A[2]<=B[2] else (B,A)
    return D-z(l[2],D,ev,w[2])
def hb(zz):
    for hz in HZ:
        d=zz-hz
        if -1.9<d<1.2: return round(math.sin(math.pi*(d+1.9)/3.1),3)
    return 0
