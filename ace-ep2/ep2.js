// ===================== EPISODE 2 ADDITIONS =====================
// --- props in camera space: Jordan's red cap, DON'T SLEEP hand ---
const capP=new THREE.Group(); {const cm=mat({color:0xb52020,roughness:.6}); const d=new THREE.Mesh(new THREE.SphereGeometry(0.09,20,12,0,Math.PI*2,0,Math.PI*0.45),cm); capP.add(d); const b=new THREE.Mesh(new THREE.CylinderGeometry(0.075,0.075,0.008,20,1,false,-Math.PI/2,Math.PI),cm); b.position.set(0,0.01,0.075); capP.add(b); const bt=new THREE.Mesh(new THREE.SphereGeometry(0.01,8,6),cm); bt.position.y=0.09; capP.add(bt);} HANDS.add(capP); capP.visible=false;
const inkT=tex(256,256,(g,w,h)=>{g.clearRect(0,0,w,h);g.save();g.translate(w/2,h/2);g.rotate(-0.12);g.fillStyle='rgba(20,20,30,.92)';g.font='bold 46px "Comic Sans MS",cursive';g.textAlign='center';g.fillText("DON'T",0,-12);g.fillText('SLEEP',0,40);g.restore()});
const ink=new THREE.Mesh(new THREE.PlaneGeometry(0.085,0.1),new THREE.MeshBasicMaterial({map:inkT,transparent:true,depthWrite:false})); ink.rotation.x=-Math.PI/2; ink.rotation.z=0; ink.position.y=0.0135; HR.userData.palm.add(ink); ink.visible=false;
// Jordan cap toggle (cap = last two meshes added to head before arms)
const jCap=JORDAN.userData.head.children.filter(c=>c.material&&c.material.color&&c.material.color.getHex()===0xb52020);
// Jordan scratches on right forearm
const scr=[]; {const f=JORDAN.userData.arms[1][1]; for(const [ax,az,ry] of [[0,0.039,0],[0,-0.039,0],[0.039,0,Math.PI/2],[-0.039,0,Math.PI/2]])for(let k=0;k<3;k++){const s=new THREE.Mesh(new THREE.BoxGeometry(0.007,0.17,0.004),new THREE.MeshBasicMaterial({color:0x9a0a0a})); s.position.set(ax+(az?(-0.013+k*0.013):0),-0.13,az+(ax?(-0.013+k*0.013):0)); s.rotation.set(0,ry,0.15); f.add(s); scr.push(s)}}
const jHair=new THREE.Mesh(new THREE.SphereGeometry(0.165,20,14,0,Math.PI*2,0,Math.PI*0.45),mat({color:0x1e140c})); jHair.position.y=0.02; jHair.scale.set(.98,1.1,1.02); JORDAN.userData.head.add(jHair); jHair.visible=false;
// --- bedroom: feet shadows under the door, reversed prints to window ---
const feet=new THREE.Group(); BED.add(feet); for(const x of [-0.12,0.12]){const m=box(0.14,0.03,0.02,new THREE.MeshBasicMaterial({color:0x000000,fog:false}),x,0.013,2.225,feet)} feet.position.x=1.2; feet.visible=false;
const spillT=tex(256,128,()=>{}); const spill=plane(1.3,0.7,new THREE.MeshBasicMaterial({map:spillT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}),BED); spill.rotation.x=-Math.PI/2; spill.position.set(1.2,0.007,1.9); spill.visible=false;
let spK=''; function drawSpill(fx_){const k=fx_===null?'n':fx_.toFixed(2); if(k===spK)return; spK=k; const g=spillT.userData.c.getContext('2d'); g.clearRect(0,0,256,128); const gr=g.createLinearGradient(0,128,0,0); gr.addColorStop(0,'rgba(255,190,110,.75)'); gr.addColorStop(1,'rgba(255,190,110,0)'); g.fillStyle=gr; g.beginPath(); g.moveTo(40,128); g.lineTo(216,128); g.lineTo(256,0); g.lineTo(0,0); g.fill();
  if(fx_!==null){g.globalCompositeOperation='destination-out'; for(const x of [100,156]){const xx=x+fx_*220; const g2=g.createLinearGradient(0,128,0,0); g2.addColorStop(0,'rgba(0,0,0,1)'); g2.addColorStop(1,'rgba(0,0,0,0.2)'); g.fillStyle=g2; g.beginPath(); g.moveTo(xx-14,128); g.lineTo(xx+14,128); g.lineTo(xx+30,0); g.lineTo(xx-30,0); g.fill()} g.globalCompositeOperation='source-over'} spillT.needsUpdate=true}
const prints2=new THREE.Group(); BED.add(prints2); for(let i=0;i<8;i++){const p=plane(0.11,0.24,new THREE.MeshStandardMaterial({map:fpT,transparent:true,depthWrite:false,roughness:.9}),prints2);p.rotation.x=-Math.PI/2;const u=i/7;p.position.set(lerp(0.0,-1.85,u),0.004,lerp(-0.3,-0.5,u)+(i%2?0.09:-0.09));p.rotation.z=-Math.PI/2;p.scale.setScalar(1.25)} prints2.visible=false;
const zipB=new THREE.Mesh(new THREE.TorusGeometry(0.04,0.006,6,16,Math.PI*1.35),mat({color:0xeeeeee})); zipB.position.set(0.18,0.42,-1.4); zipB.rotation.set(0,Math.PI/2,0.8); BED.add(zipB); zipB.visible=false;
// --- bathroom: fog writing on the mirror ---
let fogKey=''; function setFog(k,txt){const key=k.toFixed(2)+txt; if(key===fogKey)return; fogKey=key; const g=glassT.userData.c.getContext('2d'); g.clearRect(0,0,512,512);
  g.fillStyle=`rgba(210,220,228,${0.06+0.5*k})`; g.fillRect(0,0,512,512);
  if(txt){g.save();g.globalCompositeOperation='destination-out';g.font='bold 74px "Comic Sans MS",cursive';g.textAlign='center';g.lineWidth=14;g.lineCap='round';
    const words=txt.split('|'); words.forEach((w,i)=>{g.fillStyle='rgba(0,0,0,.92)';g.fillText(w,256,200+i*100)});
    for(let i=0;i<10;i++){g.fillRect(120+hash(i)*270,215+hash(i+4)*120,4,30+hash(i+7)*60)} g.restore()}
  glassT.needsUpdate=true; cracked=-1}
// water stream in the sink
const water=new THREE.Mesh(new THREE.CylinderGeometry(0.008,0.012,0.16,8),new THREE.MeshStandardMaterial({color:0xcfe4ff,transparent:true,opacity:.55,roughness:.1})); water.position.set(0,0.95,-1.15); BATH.add(water); water.visible=false;
// --- diner: TV modes, booth cup, wall clock, sugar writing, TV glow ---
const drawTV0=drawTV; drawTV=function(mode,t){ if(mode==='talk'||mode==='break') return drawTV0(mode,t); const g=tvT.userData.c.getContext('2d');const w=512,h=288;
  if(mode==='static'){const id=g.createImageData(w,h);for(let i=0;i<id.data.length;i+=4){const v=hash(i*0.37+Math.floor(t*30)*13.1)*255;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255}g.putImageData(id,0,0);tvT.needsUpdate=true;return}
  if(mode==='missing'){const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#1a2a4a');gr.addColorStop(1,'#0a1020');g.fillStyle=gr;g.fillRect(0,0,w,h);
    g.fillStyle='#ddd';g.fillRect(40,30,170,180);g.fillStyle='#2f5aa8';g.fillRect(55,140,140,70);g.fillStyle='#d7d2c8';g.beginPath();g.arc(125,105,42,0,7);g.fill();g.fillStyle='#b52020';g.beginPath();g.arc(125,90,44,Math.PI,0);g.fill();g.fillRect(125,82,60,10);g.fillStyle='#111';g.fillRect(108,100,8,8);g.fillRect(134,100,8,8);g.fillRect(115,124,22,4);
    g.fillStyle='#fff';g.font='bold 34px sans-serif';g.fillText('JORDAN REYES',236,80);g.font='24px sans-serif';g.fillStyle='#cdd';g.fillText('Age 24',236,118);g.fillText('Last seen 2:00 AM',236,150);
    g.fillStyle='#c41414';g.fillRect(0,232,w,56);g.fillStyle='#fff';g.font='bold 30px sans-serif';g.fillText('MISSING: PINE HOLLOW MAN',14,270);g.fillStyle='#ffd400';g.fillRect(0,224,140,10);tvT.needsUpdate=true}};
const cup=new THREE.Group(); DIN.add(cup); {const c=new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.038,0.09,16),mat({color:0xf2efe8,roughness:.3})); c.position.y=0.045; cup.add(c); const sau=new THREE.Mesh(new THREE.CylinderGeometry(0.08,0.08,0.01,20),mat({color:0xf2efe8,roughness:.3})); cup.add(sau); const cof=new THREE.Mesh(new THREE.CircleGeometry(0.04,16),mat({color:0x2a160a})); cof.rotation.x=-Math.PI/2; cof.position.y=0.085; cup.add(cof)} cup.position.set(-3.2,0.78,3.55);
const dClockT=tex(256,96,()=>{}); const dClock=box(0.7,0.26,0.06,mat({color:0x111}),0,2.72,4.46,DIN); const dClockF=plane(0.64,0.22,new THREE.MeshBasicMaterial({map:dClockT,toneMapped:false}),DIN); dClockF.position.set(0,2.72,4.425); dClockF.rotation.y=Math.PI;
let dck=''; function setDClock(s){if(s===dck)return;dck=s;const g=dClockT.userData.c.getContext('2d');g.fillStyle='#050000';g.fillRect(0,0,256,96);g.font='bold 76px monospace';g.fillStyle='#ff2a1a';g.shadowColor='#ff2a1a';g.shadowBlur=14;g.textAlign='center';g.textBaseline='middle';g.fillText(s,128,52);dClockT.needsUpdate=true} setDClock('12:00');
const dClockL=new THREE.PointLight(0xff2a1a,0,2.2,2); dClockL.position.set(0,2.6,4.2); DIN.add(dClockL);
const sugarT=tex(512,256,(g,w,h)=>{g.clearRect(0,0,w,h);for(let i=0;i<500;i++){g.fillStyle=`rgba(255,255,255,${.2+hash(i)*.4})`;g.fillRect(hash(i+1)*w,hash(i+2)*h,2,2)}g.font='bold 110px "Comic Sans MS",cursive';g.textAlign='center';g.fillStyle='rgba(245,240,230,.95)';g.shadowColor='rgba(255,255,255,.6)';g.shadowBlur=6;g.fillText('SHE KNEW',w/2,165);g.shadowBlur=0;g.globalCompositeOperation='destination-out';for(let i=0;i<3000;i++){g.fillStyle=`rgba(0,0,0,${hash(i+5)*.7})`;g.fillRect(hash(i+7)*w,hash(i+8)*h,2,2)}});
const sugar=plane(0.9,0.45,new THREE.MeshBasicMaterial({map:sugarT,transparent:true,depthWrite:false}),DIN); sugar.rotation.x=-Math.PI/2; sugar.rotation.z=Math.PI; sugar.position.set(0,0.781,3.7); sugar.visible=false;
const tvGlow=new THREE.PointLight(0xbfd0ff,0,7,1.4); tvGlow.position.set(-3.0,2.0,0.2); DIN.add(tvGlow);
const dinAmb0=DIN.children.find(c=>c.isAmbientLight); const dinNightAmb=new THREE.AmbientLight(0x22304a,0); DIN.add(dinNightAmb);
// --- street: curtains that close as Ace passes ---
houses.forEach(hh=>{hh.curt=[]; hh.wins.forEach(w=>{const c=box(0.03,1.0,1.2,mat({color:0x6a3030}),3.54,w.position.y,w.position.z,hh.hg); c.scale.z=0.001; c.visible=false; hh.curt.push(c)})});
// --- Hale's interior (restyled living room) ---
const HALEX=new THREE.Group(); LIV.add(HALEX); HALEX.visible=false;
const sheetM=mat({color:0xcfcbc0,roughness:.95}); const sheetCouch=box(2.15,0.95,1.0,sheetM,0,0.48,-1.6,HALEX); const sheetChair=box(0.8,1.0,0.8,sheetM,-1.7,0.5,-1.4,HALEX); const sheetLamp=box(0.4,1.6,0.4,sheetM,1.6,0.8,-1.9,HALEX);
const clipT=tex(1024,560,(g,w,h)=>{g.fillStyle='#4a4038';g.fillRect(0,0,w,h);const HL=['MAN FOUND SMILING IN BED','3RD BREAK-IN: NOTHING TAKEN','LOCAL TEEN MISSING','"HE STOOD THERE ALL NIGHT"','NEIGHBOR HEARD LAUGHING','WOMAN WAKES UP IN STREET','SECOND MISSING IN A MONTH','DOG FOUND HIDING, SHAKING'];
  for(let i=0;i<14;i++){const x=20+(i%5)*200+hash(i)*20,y=20+Math.floor(i/5)*180+hash(i+3)*20,ww=170,hh=150;g.save();g.translate(x+ww/2,y+hh/2);g.rotate((hash(i+9)-.5)*0.15);g.fillStyle='#d8d0b8';g.fillRect(-ww/2,-hh/2,ww,hh);g.fillStyle='#222';g.font='bold 15px serif';g.fillText(HL[i%HL.length].slice(0,20),-ww/2+8,-hh/2+24);g.font='11px serif';g.fillStyle='#555';for(let l=0;l<7;l++)g.fillRect(-ww/2+8,-hh/2+38+l*14,ww-16-hash(i*7+l)*40,4);g.fillStyle='#333';g.font='bold 13px monospace';g.fillText((1974+i*3)+' · 3:17 AM',-ww/2+8,hh/2-10);g.strokeStyle='rgba(200,20,20,.9)';g.lineWidth=4;g.beginPath();g.ellipse(-ww/2+70,hh/2-14,62,15,0,0,7);g.stroke();g.restore()}
  g.strokeStyle='rgba(200,20,20,.7)';g.lineWidth=3;for(let i=0;i<8;i++){g.beginPath();g.moveTo(hash(i)*w,hash(i+1)*h);g.lineTo(hash(i+2)*w,hash(i+3)*h);g.stroke()}});
const clips=plane(2.6,1.42,mat({map:clipT,roughness:.9}),HALEX); clips.position.set(2.47,1.45,-0.7); clips.rotation.y=-Math.PI/2;
const dustL=new THREE.SpotLight(0xe8dcc0,0,9,0.35,0.8,1.2); dustL.position.set(-2.4,2.3,0.3); dustL.target.position.set(0.6,0,-0.3); dustL.castShadow=true; dustL.shadow.mapSize.set(1024,1024); HALEX.add(dustL,dustL.target);
const haleFill=new THREE.PointLight(0xd8c8a8,0,8,1.3); haleFill.position.set(0.8,2.2,0.2); HALEX.add(haleFill);
const haleFront=new THREE.PointLight(0xc8d0e0,0,4,1.5); haleFront.position.set(0.6,1.7,1.0); HALEX.add(haleFront);
const dustPrints=new THREE.Group(); HALEX.add(dustPrints); for(let i=0;i<8;i++){const p=plane(0.11,0.24,new THREE.MeshStandardMaterial({map:fpT,transparent:true,depthWrite:false,roughness:.9,color:0x9a9a9a}),dustPrints);p.rotation.x=-Math.PI/2;const u=i/7;p.position.set(lerp(1.2,0.3,u)+(i%2?0.09:-0.09),0.004,lerp(2.1,0.0,u));p.rotation.z=Math.PI}
const motes=new THREE.Points(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(Array.from({length:900},(_,i)=>[(hash(i)-.5)*4.6,hash(i+1)*2.5,(hash(i+2)-.5)*4.6][i%3]),3)),new THREE.PointsMaterial({color:0xfff2d8,size:0.012,transparent:true,opacity:.55})); HALEX.add(motes);
const nbT=tex(700,460,()=>{}); const nb=new THREE.Group(); HALEX.add(nb); nb.position.set(0,0.41,-0.4); box(0.36,0.02,0.25,mat({color:0x3a2a1a}),0,0,0,nb); const nbPage=plane(0.34,0.23,new THREE.MeshStandardMaterial({map:nbT,roughness:.9}),nb); nbPage.rotation.x=-Math.PI/2; nbPage.position.y=0.012;
let nbKey=''; function drawNB(k){if(k===nbKey)return;nbKey=k;const g=nbT.userData.c.getContext('2d');const w=700,h=460;g.fillStyle='#e8dfc8';g.fillRect(0,0,w,h);g.strokeStyle='rgba(80,110,160,.35)';g.lineWidth=2;for(let y=60;y<h;y+=36){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke()}g.fillStyle='rgba(30,30,60,.92)';g.font='italic 30px "Comic Sans MS",cursive';
  if(k==='cover'){g.fillStyle='#3a2a1a';g.fillRect(0,0,w,h);g.fillStyle='#d8c8a0';g.font='bold 54px serif';g.textAlign='center';g.fillText('hollow_man_77',w/2,h/2);g.font='24px serif';g.fillText('W. HALE',w/2,h/2+50);g.textAlign='left'}
  const P={p1:['Night 1.','It came in through the window.'],p4:['Night 4.','It wants out. It\'s tired of me.'],p6:['Night 6.','It found someone new.','A boy on my street. He makes coffee.'],last:['It needs a door.','It needs a door.','It needs a door.','It needs a door.','It needs a door.']}[k];
  if(P)P.forEach((s,i)=>g.fillText(s,40,52+i*72-(k==='last'?0:0)));nbT.needsUpdate=true} drawNB('cover');
// --- the entity, front-on street approach helper ---
const backGlow=new THREE.PointLight(0xffc890,0,6,1.5); backGlow.position.set(0,0.4,-1.4); ENT.add(backGlow);
function headAim(){ENT.updateMatrixWorld(true);const hp=new THREE.Vector3();ENT.userData.head.getWorldPosition(hp);return [hp.x,hp.y,hp.z]}
function hideEp2(){ENT.userData.eyes.forEach(e=>e.scale.setScalar(1));if(typeof backGlow!=='undefined')backGlow.intensity=0;spill.visible=false;capP.visible=false;ink.visible=false;feet.visible=false;prints2.visible=false;water.visible=false;sugar.visible=false;HALEX.visible=false;tvGlow.intensity=0;dinNightAmb.intensity=0;dClockL.intensity=0;scr.forEach(s=>s.visible=false);jCap.forEach(c=>c.visible=true);if(typeof jHair!=='undefined')jHair.visible=false;skinM.color.setHex(0xd7d2c8);zipB&&(zipB.visible=false);haleFront.intensity=0;houses.forEach(h=>h.curt.forEach(c=>c.visible=false));couch.visible=true;shade.visible=true;dinSun.intensity=2.4;dinTop.intensity=3;dinAmb0.intensity=0.6;dwin.material.color.setHex(0x8fa4b8);cup.visible=true;entRim.intensity=5}
const show0=show; show=function(n){show0(n);hideEp2()};
// ===== EP2 SHOTS =====
// street at 3:17: standing in the road, cap in hand, streetlights dying toward him
SH.st317=(lt,u,s,f,t)=>{show('street');streetMode('night');DOG.visible=false;HALE.porch.intensity=0;
  const P=[0.6,1.62,-46]; const pops=s.pops||[]; const lightsZ=[16,2,-12,-26]; const idx=[4,3,2,1].map(i=>SL[i]); stAmb.intensity=1.1; stMoon.intensity=0.8; S.fog.density=0.02;
  SL.forEach((l,i)=>{l.sp.intensity=90;l.b.material.emissiveIntensity=3});
  let dead=pops.filter(x=>lt>=x).length; idx.forEach((l,i)=>{const on=i>=dead; const fl=(!on)?0:1; l.sp.intensity=90*fl; l.b.material.emissiveIntensity=3*fl});
  // near lights behind camera stay on dimly
  ENT.visible=false; if(ENT.parent!==ST)ST.add(ENT);
  let look=[0.6,1.5,30], fov=50;
  if(s.mode==='wake'){look=keys([[0,[0.9,1.3,-34]],[1,[0.4,1.45,-28]]],u)[0];fov=60}
  if(s.mode==='cap'){look=[0.62,0.5,-45];fov=52}
  if(s.mode==='pops'){look=[-0.2,1.6,-10];fov=lerp(55,40,u); if(dead<4){const zz=P[2]+[22,22,14,8][Math.min(3,dead)]; if(dead>0){ENT.visible=true;ENT.position.set(-0.4,0,zz);backGlow.intensity=25;entRim.intensity=14;ENT.userData.eyes.forEach(e=>e.scale.setScalar(3.2));ENT.rotation.y=Math.PI;ENT.scale.setScalar(1);poseEnt(ENT,t,{tilt:0.5,snap:4})}}}
  if(s.mode==='face'){ENT.visible=true;const k=ease(lt/0.35);ENT.position.set(0.6,0,lerp(-43.8,-44.85,k));ENT.rotation.y=Math.PI;ENT.scale.setScalar(0.95);poseEnt(ENT,t,{crouch:1.25,reach:0.55,lean:0.7,headUp:0.55,tilt:0.25,snap:10});entRim.intensity=9;const hp=headAim();camTo(P,hp,lerp(50,30,k),lt,1.8);fx({flash:lt<0.08?0.8:0,chroma:0.6,red:0.15,dark:s.fadeOut?cl((lt-(s.t1-s.t0-0.15))/0.12):0});return}
  if(!ENT.visible)entRim.intensity=5;
  camTo(P,look,fov,lt,s.mode==='pops'?0.9:1.2);
  if(s.mode==='cap'||s.mode==='wake'&&u>0.7){capP.visible=true;HR.visible=true;HL.visible=false;HR.position.set(0.06,-0.25,-0.42);HR.rotation.set(0.9,-0.2,-0.1);capP.position.set(0.06,-0.215,-0.42);capP.rotation.set(-0.6,0.4,0.1);handLight.intensity=1.2}else{HL.visible=HR.visible=false}
  const bl=s.mode==='wake'?blinkAt(lt,[0.15,0.8]):0; fx({lid:s.mode==='wake'?Math.max(bl,lt<0.25?1-lt/0.25:0):0,blur:s.mode==='wake'?Math.max(0,0.8-lt*0.6):0,chroma:0.25})};
// the bedroom door with feet shadows
SH.door2=(lt,u,s,f,t)=>{SH.wake(lt,u,Object.assign({},s,{look:'door',blood:true,zip:true,handsFrom:9,blinks:[]}),f,t); spill.visible=true; hallLight.intensity=0.8; feet.visible=!!s.feet;
  if(s.feet){const k=s.yank?ease((lt-s.yank)/0.18):0; feet.position.x=1.2+k*1.6; feet.visible=k<0.95; drawSpill(k<0.95?k:null); camTo([1.05,1.0,-0.1],[1.2,0.15,2.2],lerp(34,26,u),lt,s.shake?2.2:0.6)} else drawSpill(null)};
// morning: zip tie snapped / prints to the window
SH.morn2=(lt,u,s,f,t)=>{show('bedroom');bedLights('day');setClock('7:48');prints.visible=false;prints2.visible=!!s.prints;zip.visible=zipTail.visible=true;
  sunL.intensity=12;bedAmb.intensity=0.8; zip.visible=false; zipB.visible=true; const K={zip:[[0,[-0.35,0.75,-1.05],[0.16,0.42,-1.4],42],[1,[-0.2,0.66,-1.15],[0.16,0.42,-1.4],30]],prints:[[0,[1.0,1.3,-0.4],[0.2,0,-0.5],58],[0.6,[0.9,1.35,-0.3],[-1.5,0.2,-0.5],55],[1,[0.8,1.35,-0.3],[-2.0,1.2,-0.5],48]]}[s.view||'zip'];
  const kk=keys(K,u); camTo(kk[0],kk[1],kk[2],lt,0.6); fx({warm:0.5})};
// bathroom: bloody hands under the tap, fog writing
SH.bath2=(lt,u,s,f,t)=>{show('bath');bathLight.intensity=s.burst&&lt>s.burst?0:5; bulbBar.material.emissiveIntensity=s.burst&&lt>s.burst?0:1.5;
  place(ACE,MIR,0,0,0.35,0); ACE.scale.setScalar(0.9); posePerson(ACE,lt,{nod:s.view==='sink'?0.6:0.1,arms:'down',ph:0,talk:talkAt('ACEX',f)*0.6});
  if(s.view==='sink'){bathLight.intensity=2.6;skinM.color.setHex(0x8a2a24);water.visible=true;water.scale.y=1+Math.sin(t*30)*0.05;handsPose('splash',lt,{k:0.5+Math.sin(lt*5)*0.15});[HL,HR].forEach(H=>H.userData.blood.forEach((b,i)=>b.visible=i%2===0||lt<2));camTo([0,1.55,-0.55],[0,0.85,-1.05],46,lt,0.4);setFog(0,'');fx({});return}
  const fogK=s.fog!==undefined?cl((lt-s.fog)/2.0):1; setFog(fogK,s.text&&lt>(s.textAt||0)?s.text:'');
  const back=s.stumble&&lt>s.stumble?ease((lt-s.stumble)/0.3)*0.4:0;
  camTo([0,1.62,-0.3+back],[0,1.62,-2.0],s.fov||lerp(48,40,u),lt,0.4+(s.stumble&&lt>s.stumble?2.2:0));
  fx({chroma:s.text?0.3:0.15,flash:s.burst&&lt>s.burst&&lt<s.burst+0.08?0.9:0,dark:s.burst&&lt>s.burst+0.1?1:0})};
// diner day 3: no Jordan, news, Dell in the booth (Ace sits opposite)
SH.diner2=(lt,u,s,f,t)=>{show('diner');S.fog.color.setHex(0x2a2220);S.fog.density=0.025;S.background.setHex(0x020306);place(DELL,DIN,-3,0,4.25,Math.PI);JORDAN.visible=false;
  posePerson(DELL,t,{sit:true,arms:s.darms||'table',talk:talkAt('DELL',f),look:s.dlook||0,blinkOff:true,tinyPupil:true,ph:2}); drawTV(s.tv||'missing',t); setDClock('9:12');
  const T={wide:[[0.0,1.62,-0.4],[0,1.3,4],62],tv:[[0.1,1.62,-0.2],[-3.6,2.3,-0.2],42],phone:[[0,1.62,-0.35],[0,1.0,0.2],55],dellfar:[[0.0,1.62,-0.2],[-3,1.15,4.2],38],dell:[[-3,1.25,3.32],[-3,1.32,4.25],44],cup:[[-3.05,1.15,3.3],[-3.2,0.8,3.55],32]};
  const A=T[s.from||s.target],B=T[s.target]; const k=ease(lt/0.6); camTo(L3(A[0],B[0],k),L3(A[1],B[1],k),lerp(A[2],B[2],k)-(s.push||0)*u*10,lt,0.6);
  cup.position.set(-3.2+(s.rattle?(hash(f)-.5)*0.006:0),0.78,3.55);
  if(s.hands==='phone'){handsPose('phone',lt);drawPhone('calls2',{time:'9:14'});phone.position.set(0.0,-0.1,-0.3)}
  fx({warm:0.35,chroma:s.rattle?0.3:0.15,dark:s.target==='cup'?0.3:0})};
// street day walk with curtains closing; porch step
SH.street2=(lt,u,s,f,t)=>{SH.street(lt,u,s,f,t); if(s.curtains){const cz=cam.position.z; houses.forEach(h=>h.curt.forEach((c,j)=>{c.visible=true;const k=ease((cz-(h.z-4)+j*0.3)/1.4);c.scale.z=Math.max(0.001,k)}))}
  if(s.view==='step'){camTo([-3.4,1.55,HALE.z-1.8],[-5.3,0.25,HALE.z+0.2],40,lt,0.5)}};
// Hale's dusty interior
SH.hale=(lt,u,s,f,t)=>{show('living');HALEX.visible=true;couch.visible=false;shade.visible=false;lampLiv.intensity=0;livAmb.intensity=s.dark?0.9:1.6;livAmb.color.setHex(0x6a7088);dustL.intensity=(s.dark||s.view==='page'||s.view==='note')?12:40;haleFill.intensity=s.dark?3:7;doorDay.intensity=0;S.fog.density=0.035;S.fog.color.setHex(0x1a1c20);S.background.setHex(0x020306);
  motes.rotation.y=t*0.01; motes.position.y=Math.sin(t*0.3)*0.05; fDoor.rotation.y=0; drawNB(s.nb||'cover');
  DOG.visible=false; if(s.dog){place(DOG,LIV,s.dogX??0.9,0,s.dogZ??-0.9,s.dogRy??(Math.PI/2+0.4));const du=DOG.userData;du.tail.rotation.z=0.3;du.hd.rotation.set(0,s.dogLook??0,-0.35);du.body.position.y=0.33;const k=s.dogIn?ease(lt/1.2):1;DOG.position.x=lerp(1.8,s.dogX??0.9,k)}
  HALEp.visible=false;
  const V={enter:[[0,[1.2,1.62,2.0],[0.6,1.0,-1.5],60],[1,[1.0,1.62,1.2],[0.0,0.9,-1.5],56]],prints:[[0,[1.1,1.6,1.6],[0.9,0,0.6],55],[1,[0.9,1.55,1.2],[0.5,0,-0.2],48]],
    clips:[[0,[0.6,1.6,0.4],[2.47,1.5,-0.2],52],[1,[0.9,1.6,0.2],[2.47,1.45,-1.2],44]],dog:[[0,[0.2,1.55,1.0],[0.9,0.4,-0.9],50],[1,[0.2,1.5,0.9],[0.9,0.4,-0.9],44]],
    note:[[0,[0.05,1.25,0.15],[0,0.41,-0.42],40],[1,[0.0,1.05,-0.05],[0,0.41,-0.42],32]],page:[[0,[0.0,0.95,-0.15],[0,0.41,-0.42],30],[1,[0.0,0.92,-0.18],[0,0.41,-0.42],28]],
    door:[[0,[0.0,1.62,-0.7],[1.2,1.25,2.5],50],[1,[0.0,1.62,-0.5],[1.2,1.35,2.5],40]]}[s.view||'enter'];
  const kk=keys(V,u); camTo(kk[0],kk[1],kk[2],lt,s.view==='page'?0.25:0.6);
  if(s.view==='door'){const op=s.open?ease((lt-s.open)/0.6):(s.slam!==undefined&&lt<s.slam?1:0); let ang=op*1.3; if(s.slam!==undefined&&lt>=s.slam)ang=Math.max(0,1.3*(1-cl((lt-s.slam)/0.12))); if(s.reopen&&lt>s.reopen)ang=ease((lt-s.reopen)/0.5)*1.3; fDoor.rotation.y=ang; doorDay.intensity=ang>0.1?14*(s.flick&&hash(Math.floor(t*12))<0.3?0.2:1):0; fdHole.material.color.setHex(0xd8e0ea);
    const hereH=ang>0.3&&!(s.reopen&&lt>s.reopen); haleFront.intensity=hereH?(s.flick&&hash(Math.floor(t*12))<0.3?0.5:5):0; if(hereH){place(HALEp,LIV,1.3,0,2.25,Math.PI);posePerson(HALEp,t,{arms:'down',talk:talkAt('HALE',f),smile:s.smile?1.35:0,black:!!s.black,blinkOff:true,ph:3});HALEp.userData.eyes.forEach((e,i)=>{if(!e.userData.w&&e.material!==BLK_EYE)e.userData.w=e.material;e.material=s.black?BLK_EYE:(e.userData.w||e.material);if(s.black){e.scale.set(1.6,1.8,0.6);HALEp.userData.pupils[i].visible=false}})}}
  fx({warm:0.1,chroma:s.black?0.45:0.15,flash:s.slam!==undefined&&lt>s.slam&&lt<s.slam+0.06?0.4:0})};
// phone texts at night (bedroom)
SH.texts=(lt,u,s,f,t)=>{show('bedroom');bedLights('night');setClock('10:41');let n=0;for(const x of (s.at||[]))if(lt>=x)n++;handsPose('phone',lt,{shake:s.shake||0});drawPhone('texts2',{time:'10:41',n:(s.n0||0)+n});phLight.intensity=1.5;
  camTo([0.9,1.1,-1.4],[0.9,0.95,-0.5],s.fov||lerp(44,36,u),lt,0.4);phone.position.set(0,-0.03,-0.28);fx({})};
// hand with DON'T SLEEP written on it
SH.hand=(lt,u,s,f,t)=>{show('bedroom');bedLights('dim');roomLamp.intensity=2;setClock('11:20');HR.visible=true;HL.visible=false;ink.visible=true;HR.position.set(0.02,-0.16,-0.34);HR.rotation.set(1.05,-0.1,0.1);handLight.intensity=0;roomLamp.intensity=1;camTo([0.9,1.15,-1.2],[0.9,0.6,0.5],48,lt,0.4);fx({warm:0.2})};
// night walk with copied footsteps, turn around
SH.walk2=(lt,u,s,f,t)=>{SH.street(lt,u,Object.assign({},s,{noDog:!s.dogStare}),f,t); if(s.dogStare){place(DOG,ST,-1.9,0,cam.position.z-1.2,Math.PI/2);DOG.userData.hd.rotation.set(0,0.6,-0.3);DOG.userData.body.position.y=0.3;DOG.userData.tail.rotation.z=0.2}};
// diner at midnight: closed, TV static, Jordan in the booth
SH.dnight=(lt,u,s,f,t)=>{show('diner');dinSun.intensity=0;dinTop.intensity=0;dinNightAmb.intensity=0.55;dinAmb0.intensity=0.06;dwin.material.color.setHex(0x0b1424);S.fog.color.setHex(0x05070c);S.fog.density=0.05;S.background.setHex(0x020306);
  drawTV('static',t); const tf=0.6+0.4*hash(Math.floor(t*20)); tvGlow.intensity=(s.tvLoud?9:5)*tf; setDClock(s.clock||'12:04'); dClockL.intensity=1.2; DELL.visible=false; cup.visible=false;
  JORDAN.visible=false; if(!s.noJ){place(JORDAN,DIN,0,0,4.25,Math.PI); jCap.forEach(c=>c.visible=false); posePerson(JORDAN,t,{sit:true,arms:s.jarms||'table',talk:talkAt('JORDAN',f),blinkOff:true,smile:s.jsmile||0,tinyPupil:!!s.jsmile,ph:1,nod:0.05});
    jHair.visible=true; if(s.jarms==='show'){const A=JORDAN.userData.arms[1];A[0].rotation.set(-1.25,0,0.2);A[1].rotation.set(-0.5,0.0,0);scr.forEach(x=>x.visible=true)}}
  sugar.visible=!!s.sugar;
  ENT.visible=false; if(s.ent){if(ENT.parent!==DIN)DIN.add(ENT);ENT.visible=true;const k=ease((lt-(s.entAt||0))/0.9);ENT.position.set(0.4,0,-0.4);ENT.rotation.y=0;ENT.scale.setScalar(0.95);poseEnt(ENT,t,{crouch:lerp(1.2,0.1,k),tilt:0.45,headUp:0.25,snap:6});entRim.intensity=4}
  const V={door:[[0,[3.6,1.62,-3.5],[0,1.2,4.0],62],[1,[2.2,1.62,-1.0],[0,1.2,4.2],58]],booth:[[0,[0,1.25,3.32],[0,1.32,4.25],46],[1,[0,1.25,3.32],[0,1.34,4.25],40]],clock:[[0,[0,1.25,3.32],[0,2.4,4.4],40],[1,[0,1.25,3.32],[0,2.7,4.45],26]],
    arm:[[0,[0,1.25,3.32],[-0.2,1.12,3.85],36],[1,[0,1.22,3.36],[-0.2,1.12,3.82],28]],table:[[0,[0,1.35,3.25],[0,0.78,3.7],50],[1,[0,1.25,3.3],[0,0.78,3.72],40]],
    tv:[[0,[0.5,1.5,2.0],[-3.6,2.3,-0.2],44],[1,[0.5,1.5,2.0],[-3.6,2.3,-0.2],38]],back:[[0,[0,1.4,3.3],[0,1.4,1.5],60],[0.4,[0,1.4,3.3],[0.4,1.7,-0.4],48],[1,[0,1.4,3.3],[0.4,2.6,-0.4],40]]}[s.view||'booth'];
  const kk=keys(V,u); camTo(kk[0],kk[1],kk[2],lt,s.view==='back'?1.4:0.5,s.tilt?ease(u)*0.35:0);
  if(s.hands==='phone'){handsPose('phone',lt,{shake:0.6});drawPhone('incoming',{time:'3:41'});phLight.intensity=1.5;phone.position.set(0,-0.06,-0.3)}
  fx({chroma:0.25+(s.tvLoud?0.25:0),lid:s.tilt?ease(u)*0.9:0,blur:s.tilt?ease(u)*0.8:0,dark:s.fadeOut?cl((lt-(s.t1-s.t0-0.15))/0.12):0,flash:s.ent&&lt>(s.entAt||0)+0.5&&lt<(s.entAt||0)+0.58?0.5:0})};
// running in black (just dark with breath) -> reuse black
// extra phone screens
const drawPhone0=drawPhone; drawPhone=function(mode,o={}){ if(!['texts2','incoming','calls2'].includes(mode)) return drawPhone0(mode,o); const key=mode+JSON.stringify(o);if(key===scrKey)return;scrKey=key;const g=scrT.userData.c.getContext('2d');const w=360,h=720;g.fillStyle='#0b0d12';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='bold 22px sans-serif';g.fillText(o.time||'',20,36);
  if(mode==='texts2'){g.font='bold 30px sans-serif';g.fillText('Jordan',20,92);g.fillStyle='#9aa';g.font='18px sans-serif';g.fillText('mobile',20,118);const M=[['dont come looking for me','10:39 PM'],['meet me at rosies. midnight. come alone.','10:40 PM'],['ace dont go. thats not me','10:41 PM']];let y=160;
    M.slice(0,o.n||0).forEach(([m,tm],i)=>{g.font='24px sans-serif';const words=m.split(' ');const L=[];let cur='';words.forEach(wd=>{if((cur+' '+wd).trim().length>20){L.push(cur.trim());cur=wd}else cur+=' '+wd});L.push(cur.trim());const bh=L.length*34+24;g.fillStyle=i===2?'#5a1a1a':'#2b2f38';g.fillRect(16,y,300,bh);g.fillStyle='#fff';L.forEach((l,j)=>g.fillText(l,30,y+38+j*34));g.fillStyle='#9aa';g.font='16px sans-serif';g.fillText(tm,30,y+bh+20);y+=bh+44})}
  if(mode==='incoming'){g.fillStyle='#16301e';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='22px sans-serif';g.textAlign='center';g.fillText('incoming call',w/2,180);g.font='bold 52px sans-serif';g.fillText('JORDAN',w/2,250);g.fillStyle='#2ecc55';g.beginPath();g.arc(w/2+80,560,44,0,7);g.fill();g.fillStyle='#e33';g.beginPath();g.arc(w/2-80,560,44,0,7);g.fill();g.textAlign='left'}
  if(mode==='calls2'){g.font='bold 34px sans-serif';g.fillText('Recents',20,100);for(let i=0;i<7;i++){const y=150+i*72;g.fillStyle='#ff5050';g.font='bold 26px sans-serif';g.fillText('Jordan',24,y);g.fillStyle='#9aa';g.font='20px sans-serif';g.fillText('Outgoing · no answer',24,y+26);g.fillText((9)+':'+String(6+i).padStart(2,'0'),w-80,y)}}
  scrT.needsUpdate=true};
