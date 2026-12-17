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
 'A':[Runner('R1',1,'R1',11.2,1.0,4.6,.03),Runner('R2',2,'R2',11.4,1.0,4.4,.03),Runner('R3',3,'R3',10.9,.9,5.0,.025),
      Runner('D',4,'D',10.5,.8,5.4,.015),Runner('R4',5,'R4',11.0,.9,4.8,.025),Runner('R5',6,'R5',11.6,1.05,4.2,.03),
      Runner('M',7,'M',12.4,.55,1.2,.034,rt=.13),Runner('R6',8,'R6',11.8,1.05,4.0,.035)],
 'F':[Runner('R1',1,'R1',10.85,1.1,4.6,.022),Runner('R2',2,'R2',10.62,1.05,4.8,.02),Runner('R3',3,'R3',10.5,1.05,5.0,.018),
      Runner('M',4,'M',10.31,1.0,5.6,.008,rt=.14),Runner('D',5,'D',10.33,.95,5.2,.014,rt=.13),Runner('R4',6,'R4',10.45,1.02,5.0,.018),
      Runner('R5',7,'R5',10.7,1.08,4.8,.022),Runner('R6',8,'R6',10.9,1.1,4.5,.024)]}
def get(r,name): return [x for x in RACES[r] if x.name==name][0]
if __name__=='__main__':
    for r in RACES:
        M=get(r,'M')
        for d in [10,30,40,50,60,70,80,90,99.9]:
            t=M.time_at(d); order=sorted(RACES[r],key=lambda q:-q.pos(t))
            print(r,d,' '.join(f'{q.name}:{q.pos(t)-d:+.1f}' for q in order))
