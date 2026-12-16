# simple 100m race model: per runner velocity curve, solved to hit a target time
import numpy as np
DT=0.002
def curve(vm,tau,tp,dec,T=16):
    t=np.arange(0,T,DT); v=vm*(1-np.exp(-t/tau)); v=np.where(t>tp,v*(1-dec*(t-tp)),v); v=np.maximum(v,2)
    return t,np.cumsum(v)*DT
def solve(target,tau,tp,dec,rt=.15):
    lo,hi=5.,15.
    for _ in range(50):
        vm=(lo+hi)/2; t,x=curve(vm,tau,tp,dec); i=np.searchsorted(x,100); tf=(t[i] if i<len(t) else 99)+rt
        lo,hi=(vm,hi) if tf>target else (lo,vm)
    return vm
class Runner:
    def __init__(s,name,lane,cw,target,tau,tp,dec,rt=.15):
        s.name,s.lane,s.cw,s.T,s.rt=name,lane,cw,target,rt; vm=solve(target,tau,tp,dec,rt); s.t,s.x=curve(vm,tau,tp,dec)
    def pos(s,t):  # distance at race time t (gun = 0)
        u=t-s.rt
        if u<=0: return 0.0
        return float(np.interp(u,s.t,s.x)) if u<s.t[-1] else 100+(u-s.t[-1])*8
    def vel(s,t): return (s.pos(t+.02)-s.pos(t-.02))/.04
    def time_at(s,d): return float(np.interp(d,s.x,s.t))+s.rt
RACES={
 'A':[Runner('R1',1,'R1',11.45,1.0,4.6,.03),Runner('R2',2,'R2',11.6,1.0,4.4,.03),Runner('R3',3,'R3',11.1,.9,5.0,.025),
      Runner('D',4,'D',10.9,.8,5.4,.018),Runner('R4',5,'R4',11.25,.9,4.8,.025),Runner('R5',6,'R5',11.8,1.05,4.2,.03),
      Runner('M',7,'M',12.4,.55,1.2,.03,rt=.13),Runner('R6',8,'R6',11.95,1.05,4.0,.035)],
 'F':[Runner('R1',1,'R1',11.32,1.15,4.6,.025),Runner('R2',2,'R2',11.15,1.1,4.8,.022),Runner('R3',3,'R3',11.02,1.1,5.0,.02),
      Runner('M',4,'M',10.89,1.05,5.6,.010,rt=.14),Runner('D',5,'D',10.91,1.0,5.2,.016,rt=.13),Runner('R4',6,'R4',11.0,1.08,5.0,.02),
      Runner('R5',7,'R5',11.22,1.12,4.8,.024),Runner('R6',8,'R6',11.4,1.15,4.5,.026)]}
def get(r,name): return [x for x in RACES[r] if x.name==name][0]
if __name__=='__main__':
    for r in RACES:
        M=get(r,'M')
        for d in [10,30,40,50,60,70,80,90,99.9]:
            t=M.time_at(d); order=sorted(RACES[r],key=lambda q:-q.pos(t))
            print(r,d,' '.join(f'{q.name}:{q.pos(t)-d:+.1f}' for q in order))
