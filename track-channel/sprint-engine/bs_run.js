// muscle/elastic body: scale limb + torso radii
const BULKG={L:1.15,C:1.1,AR:1.16,AL:1.16,D:1.18,T:1.09,P:1.07,W:1.04};
const _bp0=buildPose; buildPose=function(p){_bp0(p);const b=p.bulk||1;if(b===1)return;const k=(b-1)/.13;
  for(const q of PR){const m=BULKG[q.g];if(!m)continue;const f=1+(m-1)*k;if(q.t==='c'){q.r1*=f;q.r2*=f}else q.r=q.r.map(v=>v*f);q.lo=q.lo.map(v=>v-.03);q.hi=q.hi.map(v=>v+.03)}};
// ===================== RUN styles (elastic / muscle / normal) for renderBS =====================
const STY={n:{lean:11,cad:2.2,bump:.022,bulk:1},e:{lean:8,cad:2.35,bump:.045,bulk:.94},m:{lean:15,cad:2.05,bump:.01,bulk:1.2}};
function makeLF(lean,bump){const NS2=160,c=[],st=[];for(let i=0;i<NS2;i++){c.push(solveLift(i/NS2,lean));st.push(stanceAt(i/NS2))}
  const v=c.slice();
  for(let i=0;i<NS2;i++)if(!st[i]){let a=i,b=i;while(!st[(a-1+NS2)%NS2])a--;while(!st[(b+1)%NS2])b++;const A=(a-1+NS2)%NS2,B=(b+1)%NS2,n=b-a+2,s=(i-a+1)/n;v[i]=lerp(c[A],c[B],s)+bump*Math.sin(Math.PI*s)}
  const co=[];for(let k=0;k<=4;k+=2){let a=0,b=0;for(let i=0;i<NS2;i++){a+=v[i]*Math.cos(2*Math.PI*k*i/NS2);b+=v[i]*Math.sin(2*Math.PI*k*i/NS2)}co.push([k,a/NS2*(k?2:1),b/NS2*(k?2:1)])}
  return ph=>co.reduce((s,[k,a,b])=>s+a*Math.cos(2*Math.PI*k*ph)+b*Math.sin(2*Math.PI*k*ph),0)}
const LFS={};
function runPose(r){const S=STY[r.style||'n'];const lean=S.lean*D;if(!LFS[r.style||'n'])LFS[r.style||'n']=makeLF(lean,S.bump);
  const ph=r.run*S.cad+.05, sp=sprintPose(ph,lean), lift=LFS[r.style||'n'](ph);
  // stance-foot speed scales with cadence (same stride geometry)
  const rootZ=1.5+SPEED*(S.cad/CAD)*(r.run-(r.d0||0));
  return {lean,lift,yaw:sp.yaw,leg:sp.legs,arm:sp.arms,rootZ,bulk:S.bulk,headLean:lean*.35}}
window.BS.runPose=runPose;
