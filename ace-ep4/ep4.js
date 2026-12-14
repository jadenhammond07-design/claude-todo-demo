// ===================== EPISODE 4 ADDITIONS (finale) =====================
// sugar: HELP ME ACE
const sugarT2=tex(512,256,(g,w,h)=>{g.clearRect(0,0,w,h);for(let i=0;i<500;i++){g.fillStyle=`rgba(255,255,255,${.2+hash(i)*.4})`;g.fillRect(hash(i+1)*w,hash(i+2)*h,2,2)}g.font='bold 92px "Comic Sans MS",cursive';g.textAlign='center';g.fillStyle='rgba(245,240,230,.95)';g.shadowColor='rgba(255,255,255,.6)';g.shadowBlur=6;g.fillText('HELP ME',w/2,118);g.fillText('ACE',w/2,212);g.shadowBlur=0;g.globalCompositeOperation='destination-out';for(let i=0;i<3000;i++){g.fillStyle=`rgba(0,0,0,${hash(i+5)*.7})`;g.fillRect(hash(i+7)*w,hash(i+8)*h,2,2)}});
const sugarM1=sugar.material.map;
// diner window: silhouette + handprint from outside
const silT=tex(256,512,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='rgba(0,0,0,.92)';g.beginPath();g.ellipse(128,150,62,78,0,0,7);g.fill();g.beginPath();g.ellipse(128,72,34,26,0,0,7);g.fill();g.beginPath();g.moveTo(10,512);g.quadraticCurveTo(20,250,128,240);g.quadraticCurveTo(236,250,246,512);g.fill()});
const sil=plane(0.75,1.5,new THREE.MeshBasicMaterial({map:silT,transparent:true,opacity:0,depthWrite:false,fog:false}),DIN); sil.position.set(1.4,1.55,4.47); sil.rotation.y=Math.PI;
const hp4=plane(0.26,0.4,new THREE.MeshBasicMaterial({map:hp3T,transparent:true,opacity:0,depthWrite:false,fog:false}),DIN); hp4.position.set(0.95,1.75,4.465); hp4.rotation.y=Math.PI;
const dellRim=new THREE.PointLight(0x8fa8ff,0,3,1.6); dellRim.position.set(-2.4,1.9,3.3); DIN.add(dellRim);
const entF=new THREE.PointLight(0xc8d4ff,0,4,1.2); entF.position.set(0.2,2.1,3.2); DIN.add(entF);
const aceCup=cup.clone(); DIN.add(aceCup); aceCup.visible=false;
function hideEp4(){entF.intensity=0;dwin.material.color.setHex(0x8fa4b8);sil.material.opacity=0;hp4.material.opacity=0;dellRim.intensity=0;aceCup.visible=false;sugar.material.map=sugarM1;}
const show3=show; show=function(n){show3(n);hideEp4()};
// phone: the text
const drawPhone3=drawPhone; drawPhone=function(mode,o={}){ if(mode!=='texts4') return drawPhone3(mode,o); const key=mode+JSON.stringify(o);if(key===scrKey)return;scrKey=key;const g=scrT.userData.c.getContext('2d');const w=360,h=720;g.fillStyle='#0b0d12';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='bold 22px sans-serif';g.fillText(o.time||'11:52',20,36);
  g.font='bold 30px sans-serif';g.fillText('Jordan',20,92);g.fillStyle='#9aa';g.font='18px sans-serif';g.fillText('mobile',20,118);
  const L=['ROSIES.','3:17.','COME ALONE.','I ORDERED FOR YOU.'];const bh=L.length*36+26;g.fillStyle='#5a1a1a';g.fillRect(16,170,310,bh);g.fillStyle='#fff';g.font='bold 26px sans-serif';L.forEach((l,j)=>g.fillText(l,32,210+j*36));g.fillStyle='#9aa';g.font='16px sans-serif';g.fillText('11:51 PM',30,170+bh+22);scrT.needsUpdate=true};
// living room at night, empty chair, phone in hand
SH.ph4=(lt,u,s,f,t)=>{show('living');livLit(0.28);coolL.intensity=2;
  if(s.view==='chair'){SH.wait(lt,u,{view:'room',time:'11:58'},f,t);JORDAN.visible=false;livLit(0.35);return}
  else {handsPose('phone',lt,{shake:0.4});drawPhone('texts4',{});phLight.intensity=1.2;phone.position.set(0,-0.06,-0.3);camTo([0,1.62,0.2],[0,1.25,-0.6],lerp(50,42,u),lt,0.4)}
  fx({chroma:0.2})};
// THE NIGHT DINER, episode 4 version
SH.d4=(lt,u,s,f,t)=>{if(s.ent&&s.view==='jumpj')s=Object.assign({},s,{view:'entj'}); const MY=['entj','dellb','dellwide','win','walk','hands','jumpj'].includes(s.view); SH.dnight(lt,u,Object.assign({},s,{ent:0,view:MY?'booth':s.view}),f,t);
  // Jordan state
  if(!s.noJ){ if(s.jnormal){posePerson(JORDAN,t,{sit:true,arms:'table',talk:talkAt('JORDAN',f),ph:1,nod:s.jslump&&lt<s.jslump?0.5:0.05,look:0})}
    else if(s.jblack){eyesBlack(JORDAN)} }
  // the cup at Ace's seat
  if(s.acecup){aceCup.visible=true;aceCup.position.set(0.28,0.78,3.48);steam.visible=true;steam.position.set(0.28,0.86,3.48);steam.rotation.y=t*0.4}
  if(s.sugar==='help'){sugar.visible=true;sugar.material.map=sugarT2;sugar.material.opacity=s.sugarAt!==undefined?cl((lt-s.sugarAt)/1.2):1;sugar.material.transparent=true}
  // Dell in her booth (in the dark)
  if(s.dell){DELL.visible=true;let px=-3,pz=4.25,ry=1.87,walk=0,sit=true;
    if(s.dwalk!==undefined&&lt>s.dwalk){const k=cl((lt-s.dwalk)/3.0);sit=false;walk=k<1?0.6:0;px=lerp(-2.4,2.6,k);pz=lerp(3.0,-2.8,k);ry=lerp(2.4,2.3,k)}
    place(DELL,DIN,px,0,pz,ry); posePerson(DELL,t,{sit,arms:sit?'table':'down',walk,talk:talkAt('DELL',f),blinkOff:true,tinyPupil:!s.dblack,ph:2,smile:s.dblack&&lt>s.dblack?1.5:0,nod:0.02});
    if(s.dblack!==undefined&&lt>s.dblack+0.6)eyesBlack(DELL); dellRim.intensity=s.dark2?0.8:2.6; dellRim.position.set(px+0.5,1.5,pz-0.7)}
  // window: silhouette + handprint + taps
  if(s.view==='win')dwin.material.color.setHex(0x3a5278); sil.material.opacity=s.sil!==undefined?0.85*cl((lt-s.sil)/1.5):0; hp4.material.opacity=s.print!==undefined&&lt>s.print?0.85:0;
  const tap=s.taps?s.taps.some(x=>lt>x&&lt<x+0.08):0;
  // the monster, jump version (from dnight)
  ENT.visible=false; if(s.ent){if(ENT.parent!==DIN)DIN.add(ENT);ENT.visible=lt>(s.entAt||0);const k=ease((lt-(s.entAt||0))/0.35);ENT.position.set(lerp(0.9,0.5,k),0,lerp(4.2,3.95,k));ENT.rotation.y=Math.PI+0.35;ENT.scale.setScalar(lerp(0.9,1.05,k));poseEnt(ENT,t,{crouch:lerp(1.3,0.4,k),tilt:0.3,headUp:0.1,lean:0.6,snap:8});entRim.intensity=8;entF.intensity=9;ENT.userData.eyes.forEach(e=>e.scale.setScalar(2.2))}
  // extra views
  const V={dellb:[[0,[0,1.25,3.32],[-3,1.15,4.25],30],[1,[0,1.25,3.32],[-3,1.2,4.25],22]],
    dellwide:[[0,[0.4,1.3,3.1],[-2.2,1.1,4.0],56],[1,[0.4,1.3,3.1],[-2.0,1.1,3.6],50]],
    win:[[0,[0.4+(tap?0.006:0),1.6,1.8],[1.2,1.65,4.49],46],[1,[0.5,1.6,2.3],[1.1,1.7,4.49],38]],
    walk:[[0,[0.3,1.25,3.3],[-2.4,1.3,3.0],50],[0.5,[0.3,1.25,3.3],[0.6,1.4,0.6],56],[1,[0.3,1.25,3.3],[2.4,1.4,-2.6],56]],
    hands:[[0,[0,1.32,3.25],[0,0.78,3.7],50],[1,[0,1.28,3.28],[0,0.78,3.72],42]],
    entj:[[0,[0,1.25,3.0],[0.15,1.45,4.2],56],[1,[0,1.2,2.85],[0.3,2.0,4.2],64]],
    jumpj:[[0,[0,1.25,3.32],[0,1.4,4.25],50],[1,[0,1.25,3.5],[0,1.6,4.25],34]]}[s.view];
  if(V){const kk=keys(V,u);camTo(kk[0],kk[1],kk[2],lt,s.shake||0.5)} if(s.view==='walk'){camTo([0.3,1.25,3.3],[DELL.position.x,1.3,DELL.position.z],lerp(40,30,u),lt,0.5)}
  if(s.view==='hands'){const mv=s.move!==undefined?ease((lt-s.move)/1.2):0;handsPose('look',t,{shake:mv*2});[HL,HR].forEach((H,i)=>{const sx=i?1:-1;H.position.y+=mv*0.05+Math.sin(t*11+i*2)*0.01*mv;H.rotation.z+=sx*0.7*mv;H.rotation.x-=0.3*mv});handLight.intensity=0.12}
  // lights out windows + flashes
  let dark=0; if(s.out)for(const [a,b] of s.out)if(lt>=a&&lt<b)dark=1;
  const fl=s.flashes?s.flashes.some(x=>lt>x&&lt<x+0.07):0;
  fx({chroma:0.25+(s.tvLoud?0.25:0)+(fl?0.4:0)+(s.red?0.2:0),red:s.red?0.18:0,dark:Math.max(dark,s.fadeOut?cl((lt-(s.t1-s.t0-0.15))/0.12):0),flash:fl?0.6:(s.ent&&lt>(s.entAt||0)&&lt<(s.entAt||0)+0.1?0.55:0),lid:s.lid?s.lid:0})};
// daytime version of the window shot (Jordan facing the wall/window)
SH.tday=(lt,u,s,f,t)=>{SH.turn(lt,u,s,f,t);livLit(0.95);faceL.intensity=1.2;winOpen.intensity=3;fx({chroma:0.15+(s.turnAt!==undefined&&lt>s.turnAt+1?0.3:0),red:0,warm:0.3})};
// Dell's house without Jordan
SH.dell4=(lt,u,s,f,t)=>{SH.dell(lt,u,s,f,t);JORDAN.visible=false};
