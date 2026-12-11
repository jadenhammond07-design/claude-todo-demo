// ===================== BLOCK START module =====================
// World (track) coords: start line at z=0, athlete runs toward +z. The athlete model stays near the origin;
// everything else (track, blocks, line, prints) is shifted by -rootZ each frame.
const DG=Math.PI/180;
const FL=.30; // one foot length (for the measuring prints)
const PED=[{s:-1,x:-.08,z:-.45,fa:45*DG},{s:1,x:.08,z:-.78,fa:30*DG}]; // front (left) flatter, rear (right) steeper
const pedPt=(P,ly,lz,fa=P.fa)=>[P.x,ly*Math.cos(fa)+lz*Math.sin(fa),P.z-ly*Math.sin(fa)+lz*Math.cos(fa)];
const HEEL_LY=.165, HEEL_LZ=.0125+.033;
const dYZ=a=>[0,-Math.cos(a),Math.sin(a)];
// planar 2-link leg IK. target in athlete space. mode 'heel' or 'toe'. fa = foot angle from vertical.
function legIK(s,lift,target,mode,fa){const hip=[s*.08,.93+lift,0],A=.45,B=.435;let sa=.4,th=0,clamp=0;
  const fd=dYZ(fa);
  for(let it=0;it<6;it++){const d2=dYZ(sa);const an=mode==='heel'?add(target,add(mul(d2,-.045),mul(fd,.035))):add(target,add(mul(d2,-.05),mul(fd,-.16)));
    const vy=an[1]-hip[1],vz=an[2]-hip[2];let D=Math.hypot(vy,vz);clamp=Math.max(0,D-(A+B-.002));const Dc=Math.min(D,A+B-.002);
    const phi=Math.atan2(vz,-vy),al=Math.acos(clamp1((A*A+Dc*Dc-B*B)/(2*A*Dc)));th=phi+al;
    const kn=add(hip,mul(dYZ(th),A));sa=Math.atan2(an[2]-kn[2],-(an[1]-kn[1]))}
  return {th,kf:th-sa,pf:sa+Math.PI/2-fa,clamp}}
const clamp1=x=>Math.max(-1,Math.min(1,x));
const armP=(w,eb,lean,ab=.09)=>({fw:w*DG-lean,eb:eb*DG,ab});
// ---- hold poses (hands on the track, both feet on the pedals) ----
// spec: lean (deg), aw (arm world deg, + forward), handZ (fingertip z, world), head (deg)
function solveHold(sp){const lean=sp.lean*DG;const arms=[armP(sp.aw,0,lean,.085),armP(sp.aw,0,lean,.085)];
  const legs0=[{th:0,kf:0,pf:0},{th:0,kf:0,pf:0}];
  buildPose({lean,lift:0,leg:legs0,arm:arms,headLean:(sp.head??sp.lean*.8)*DG});
  const A=G['arm1'], tip=add(A.wr,mul(A.d2,.118));
  const rootZ=sp.handZ-tip[2], lift=(sp.handY??.006)-tip[1];
  const legs=PED.map(P=>{const t=pedPt(P,HEEL_LY,HEEL_LZ);t[2]-=rootZ;return legIK(P.s,lift,t,'heel',P.fa)});
  return {lean,lift,rootZ,leg:legs,arm:arms,headLean:(sp.head??sp.lean*.8)*DG,clamp:Math.max(legs[0].clamp,legs[1].clamp)}}
const MARKS={lean:70,aw:0,handZ:-.025,head:58}, SETP={lean:112,aw:-10,handZ:-.025,head:94};
const lerpSpec=(a,b,u)=>{const o={};for(const k in a)o[k]=lerp(a[k],b[k],u);return o};
// ---- drive phase (g = seconds after the gun) ----
function cr(keys,t){const n=keys.length;if(t<=keys[0][0])return keys[0].slice(1);if(t>=keys[n-1][0])return keys[n-1].slice(1);
  let i=0;while(keys[i+1][0]<=t)i++;const P1=keys[i],P2=keys[i+1],P0=keys[Math.max(0,i-1)],P3=keys[Math.min(n-1,i+2)];const u=(t-P1[0])/(P2[0]-P1[0]);
  // Catmull-Rom with non-uniform tangent scaling
  const out=[];for(let j=1;j<P1.length;j++){const m1=(P2[j]-P0[j])/(P2[0]-P0[0]||1)*(P2[0]-P1[0]),m2=(P3[j]-P1[j])/(P3[0]-P1[0]||1)*(P2[0]-P1[0]);
    const u2=u*u,u3=u2*u;out.push((2*u3-3*u2+1)*P1[j]+(u3-2*u2+u)*m1+(-2*u3+3*u2)*P2[j]+(u3-u2)*m2)}return out}
let DRV=null;
function buildDrive(){const S0=solveHold(SETP);
  // front ankle on the pedal at set, block-exit hip along a 45 deg line from it
  const pf=pedPt(PED[0],HEEL_LY,HEEL_LZ); const exitHip=[0,pf[1]+.86*Math.cos(43*DG)+.06,pf[2]+.86*Math.sin(43*DG)-.06];
  const zx=exitHip[2], lx=exitHip[1]-.93;
  const X=window.BSX||{E:.69,LX:-.035,RF:.85,SH:.1}; const f=X.E/.46;
  const root=[[0,S0.rootZ,S0.lift],[.08,S0.rootZ+.023*f,S0.lift+.015],[.16,S0.rootZ+.091*f,S0.lift+.01],[.24,S0.rootZ+.205*f,S0.lift+X.LX*.25-.01],[.30,S0.rootZ+.32*f,S0.lift+X.LX*.7],[.36,S0.rootZ+X.E,S0.lift+X.LX],
    ...[[.47,.308,-.02],[.62,.803,-.01],[.70,1.091,.01],[.83,1.598,.02],[.90,1.885,.04],[1.02,2.401,.045],[1.12,2.851,.06]].map(([t,dz,dl])=>[t,S0.rootZ+X.E+dz+(X.SH||0),S0.lift+dl])];
  const lean=[[0,112],[.08,104],[.16,84],[.36,52],[.47,49],[.62,47],[.70,45],[.83,43],[.9,42],[1.02,40],[1.12,39]];
  const rootAt=g=>cr(root,g), leanAt=g=>cr(lean,g)[0]*DG;
  // stance phases per leg: pedal (heel on face, then toe roll) or ground (toe fixed)
  const ph={'-1':[{k:'pedal',P:PED[0],t0:-9,roll:.3,t1:.36},{k:'ground',t0:.70,t1:.83,ahead:.12}],
            '1':[{k:'pedal',P:PED[1],t0:-9,roll:.1,t1:.16},{k:'ground',t0:.47,t1:.62,ahead:.10},{k:'ground',t0:.90,t1:1.02,ahead:.12}]};
  const stanceIK=(s,st,g)=>{const [rz,lift]=rootAt(g);
    if(st.k==='pedal'){const P=st.P;if(g<=st.roll){const t=pedPt(P,HEEL_LY,HEEL_LZ);t[2]-=rz;return legIK(s,lift,t,'heel',P.fa)}
      if(!st.toe){const t=pedPt(P,HEEL_LY,HEEL_LZ);const d=dYZ(P.fa);st.toe=add(t,add(mul(d,.195),[0,0,0]));st.toe=add(t,[0,-Math.cos(P.fa)*.195+Math.sin(P.fa)*0,Math.sin(P.fa)*.195])}
      const u=clamp((g-st.roll)/(st.t1-st.roll));const fa=P.fa+u*u*(-.25-P.fa*.0)+0;const t=st.toe.slice();t[2]-=rz;return legIK(s,lift,t,'toe',P.fa-(window.BSX?window.BSX.RF:.85)*u*u)}
    if(!st.P){const [rz0]=rootAt(st.t0);st.P=[s*.08,.021,rz0+st.ahead]}
    const u=clamp((g-st.t0)/(st.t1-st.t0)); const fa=cr([[0,68],[.35,76],[.7,70],[1,50]],u)[0]*DG; const t=st.P.slice();t[2]-=rz;return legIK(s,lift,t,'toe',fa)};
  // swing keys (deg) between stances; first/last keys are filled from the stance IK so nothing pops
  const sw={'1':[[[.16],[.24,24,108,-10],[.31,52,122,0],[.38,64,112,10],[.43,48,78,8],[.47]],[[.62],[.68,-14,76,-28],[.74,20,124,-8],[.80,58,122,4],[.86,48,82,8],[.90]],[[1.02],[1.08,-10,80,-25],[1.12,10,110,-10]]],
            '-1':[[[.36],[.44,-26,62,-30],[.52,6,118,-14],[.60,52,124,2],[.66,48,84,8],[.70]],[[.83],[.89,-14,80,-28],[.96,24,124,-8],[1.04,56,120,4],[1.12,50,100,6]]]};
  for(const s of['1','-1'])for(const K of sw[s]){const a=K[0][0],b=K[K.length-1][0];const stA=ph[s].find(q=>Math.abs(q.t1-a)<1e-6),stB=ph[s].find(q=>Math.abs(q.t0-b)<1e-6);
    const A=stanceIK(+s,stA,a);K[0]=[a,A.th/DG,A.kf/DG,A.pf/DG];if(stB){const B=stanceIK(+s,stB,b);K[K.length-1]=[b,B.th/DG,B.kf/DG,B.pf/DG]}}
  // arms: world angle (deg, + forward) and elbow (deg); s=-1 punches forward first
  const arm={'-1':[[0,-9,0],[.05,-6,10],[.16,34,78],[.30,62,98],[.40,52,96],[.50,8,84],[.60,-40,58],[.70,-48,62],[.80,10,80],[.90,50,96],[1.0,20,90],[1.12,-38,60]],
             '1':[[0,-9,0],[.05,-14,14],[.16,-46,36],[.30,-70,58],[.40,-58,64],[.50,-6,80],[.60,46,96],[.70,52,98],[.80,-4,80],[.90,-48,60],[1.0,-30,66],[1.12,36,92]]};
  DRV={S0,rootAt,leanAt,at(g){const [rootZ,lift]=rootAt(g),ln=leanAt(g);const legs=[-1,1].map(s=>{const st=ph[s].find(q=>g>=q.t0&&g<=q.t1);if(st){const r=stanceIK(s,st,g);r.st=1;return r}
      const K=sw[s].find(K=>g>K[0][0]&&g<K[K.length-1][0])||sw[s][sw[s].length-1];const v=cr(K,g);return {th:v[0]*DG,kf:v[1]*DG,pf:v[2]*DG}});
    const arms=[-1,1].map(s=>{const v=cr(arm[s],g);return armP(v[0],v[1],ln,.09+.03*clamp(g/.2))});
    return {lean:ln,lift,rootZ,leg:legs,arm:arms,headLean:ln*(g<.2?lerp(.82,.85,g/.2):.85)}}};
  return DRV}
// ---- scene pieces ----
const BG=new THREE.Group(); S.add(BG);
const lineM=new THREE.MeshStandardMaterial({color:0xf4f1ea,roughness:.8,emissive:0xff6a00,emissiveIntensity:0});
const sline=new THREE.Mesh(new THREE.BoxGeometry(LANE-.02,.004,.05),lineM); sline.position.set(0,.002,.025); BG.add(sline); // line: z 0..0.05, front edge = 0? (rear edge at 0)
sline.position.z=-.025; // the line's far edge is the start line: athletes stay behind it
const printT=tex(256,512,(g,w,h)=>{g.clearRect(0,0,w,h);g.save();g.translate(w/2,h/2);
  const P=new Path2D('M0,-232 C70,-232 92,-150 88,-70 C84,0 66,40 62,110 C58,170 52,232 0,232 C-52,232 -58,170 -62,110 C-66,40 -84,0 -88,-70 C-92,-150 -70,-232 0,-232Z');
  g.fillStyle='rgba(255,106,0,.28)';g.fill(P);g.lineWidth=14;g.strokeStyle='#ff7a18';g.stroke(P);g.restore()});
printT.wrapS=printT.wrapT=THREE.ClampToEdgeWrapping;
const prints=[[-.34,-FL/2],[-.34,-FL*1.5],[.34,PED[0].z-FL/2]].map(([x,z])=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(.1,FL),new THREE.MeshBasicMaterial({map:printT,transparent:true,opacity:0,depthWrite:false}));
  m.rotation.x=-Math.PI/2; m.position.set(x,.004,z); BG.add(m); return m});
// half print marker (front pedal is 1.5 lengths): a thin tick
let sceneInit=false; const athleteObjs=()=>[...Object.values(V3),band,visor,...pins['-1'],...pins['1']];
let lastKey='';
function setAthleteVisible(v){for(const o of athleteObjs())if(o)o.visible=v}
const proj=(p)=>{const v=new THREE.Vector3(...p).project(cam);const W=R.domElement.width/R.getPixelRatio(),H=R.domElement.height/R.getPixelRatio();return [+((v.x+1)/2*W).toFixed(1),+((1-v.y)/2*H).toFixed(1),v.z<1?1:0]};
window.BS={solveHold,buildDrive,MARKS,SETP,PED,FL,get DRV(){return DRV||buildDrive()}};
// st: {pose:{hold:spec}|{drive:g}|null, cam:[x,y,z], look:[x,y,z], fov, prints:[a,a,a], blocks:0..1, glow, peds:[fa,fa]}
window.renderBS=(st)=>{
  if(!sceneInit){sceneInit=true;R.setSize(1080,1920);comp.setSize(1080,1920);cam.aspect=1080/1920;studioSet({});marks.visible=false;}
  if(st.size){R.setPixelRatio(st.pr||2);R.setSize(st.size[0],st.size[1]);comp.setSize(st.size[0],st.size[1]);cam.aspect=st.size[0]/st.size[1];}
  let p=null;
  if(st.pose&&st.pose.hold)p=solveHold(st.pose.hold); else if(st.pose&&st.pose.drive!==undefined)p=(DRV||buildDrive()).at(st.pose.drive); else if(st.pose&&st.pose.run!==undefined)p=window.BS.runPose(st.pose);
  if(p&&st.bulk)p.bulk=st.bulk;
  const rootZ=p?p.rootZ:(st.rootZ||0);
  if(p){setAthleteVisible(true);if(st.breath)p.lift+=st.breath;const k=JSON.stringify([p.lean,p.lift,p.leg,p.arm,p.headLean,p.bulk,p.yaw]);if(k!==lastKey&&!st.nr){lastKey=k;poseAthlete(p)}else buildPose(p);UK.value.set(p.lift,p.lean,p.yaw||0)}else setAthleteVisible(false);
  Wg.position.set(LANE*.5,0,-rootZ-.58); BG.position.z=-rootZ; dust.position.z=0;
  cam.fov=st.fov||34; cam.updateProjectionMatrix();
  const fo=(st.follow||0)*(rootZ-(DRV||buildDrive()).S0.rootZ); const cp=[st.cam[0],st.cam[1],st.cam[2]+fo], lk=[st.look[0],st.look[1],st.look[2]+fo]; cam.position.set(cp[0],cp[1],cp[2]-rootZ); cam.lookAt(lk[0],lk[1],lk[2]-rootZ);
  studioSet({});
  if(st.bdDist){const bd=S.getObjectByName('backdrop');const dir=new THREE.Vector3().subVectors(new THREE.Vector3(0,.45,0),cam.position).normalize();bd.position.copy(cam.position).addScaledVector(dir,st.bdDist);bd.lookAt(cam.position);bd.scale.setScalar(st.bdDist/9)}
  if(st.fog){S.fog.near=st.fog[0];S.fog.far=st.fog[1]}
  if(st.keybg){const bd=S.getObjectByName('backdrop');bd.visible=false;Wg.visible=false;S.background=new THREE.Color(st.keybg);S.fog.near=100;S.fog.far=200;BG.visible=false}
  // blocks: fixed on the track (override studioSet's follow-the-foot placement)
  const bk=st.blocks??1; blocks.visible=bk>0&&!st.keybg; blocks.position.set(0,(1-eo(bk))*0.6,-rootZ); blocks.children[0].position.set(0,.018,-.62);
  blocks.userData.pedals.forEach((g,i)=>{const P=PED[i];g.position.set(P.x,0,P.z);g.rotation.set(-(st.peds?st.peds[i]:P.fa),0,0)});
  prints.forEach((m,i)=>{m.material.opacity=(st.prints||[0,0,0])[i]*(i===1?.55:1)});
  lineM.emissiveIntensity=st.glow||0;
  bokeh.uniforms.focus.value=cam.position.distanceTo(new THREE.Vector3(st.focus?st.focus[0]:lk[0],st.focus?st.focus[1]:lk[1],(st.focus?st.focus[2]:lk[2])-rootZ));
  bokeh.uniforms.aperture.value=st.ap??.012; grade.uniforms.uT.value=(st.f||0)*1.37;
  if(!st.nr)comp.render();
  // 2D points for overlays (screen px)
  const o={};const W=q=>[q[0],q[1],q[2]+rootZ];
  if(p){for(const s of[-1,1]){const L=G['leg'+s],A=G['arm'+s];o['hip'+s]=proj(L.hip);o['kn'+s]=proj(L.kn);o['an'+s]=proj(L.an);o['toe'+s]=proj(L.toe);o['heel'+s]=proj(L.heel);o['sh'+s]=proj(A.sh);o['el'+s]=proj(A.el);o['wr'+s]=proj(A.wr);o['tip'+s]=proj(add(A.wr,mul(A.d2,.118)))}
    o.head=proj(G.hc);o.eye=proj(at(G.FH,G.hc,0,.0,.09));o.gaze=proj(at(G.FH,G.hc,0,.35,.25));o.back=proj(G.T(0,1.3,-.1));
    o.kfF=+(180-p.leg[0].kf/DG).toFixed(1);o.kfR=+(180-p.leg[1].kf/DG).toFixed(1);o.hipY=+((.93+p.lift)).toFixed(3);o.shY=+G['arm1'].sh[1].toFixed(3);o.clamp=+(p.clamp||0).toFixed(3)}
  const R0=z=>z-rootZ;
  o.line=proj([0,0,R0(0)]);o.lineL=proj([-LANE/2,0,R0(0)]);o.lineR=proj([LANE/2,0,R0(0)]);
  PED.forEach((P,i)=>{o['pedBot'+i]=proj([P.x,0,R0(P.z)]);const t=pedPt(P,.2,.0125);o['pedTop'+i]=proj([t[0],t[1],R0(t[2])]);o['pedBack'+i]=proj([P.x,0,R0(P.z-.2*Math.sin(P.fa))])});
  o.pr0a=proj([-.34,0,R0(0)]);o.pr0b=proj([-.34,0,R0(-FL*1.5)]);o.pr1a=proj([.34,0,R0(PED[0].z)]);o.pr1b=proj([.34,0,R0(PED[1].z)]);
  o.rootZ=+rootZ.toFixed(3);
  return JSON.stringify(o)};
window.BS.ev=(c)=>eval(c);
