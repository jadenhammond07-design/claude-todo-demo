// ===================== EPISODE 3 ADDITIONS =====================
// lamp prop in Jordan's right hand (bat grip)
const jLamp=new THREE.Group(); {const st=new THREE.Mesh(new THREE.CylinderGeometry(0.018,0.018,0.7,10),mat({color:0x8a7a5a,metalness:.5,roughness:.4})); st.position.y=-0.18; jLamp.add(st); const sh=new THREE.Mesh(new THREE.CylinderGeometry(0.09,0.14,0.16,14,1,true),mat({color:0xe8d8b0,side:THREE.DoubleSide})); sh.position.y=0.22; jLamp.add(sh)}
JORDAN.userData.arms[1][1].add(jLamp); jLamp.position.set(0,-0.3,0.02); jLamp.rotation.set(1.2,0,0); jLamp.visible=false;
// napkin in POV hand
const napT=tex(512,400,(g,w,h)=>{g.fillStyle='#f4f1ea';g.fillRect(0,0,w,h);g.strokeStyle='rgba(0,0,0,.06)';for(let i=0;i<40;i++){g.beginPath();g.moveTo(0,i*10);g.lineTo(w,i*10+4);g.stroke()}
  g.fillStyle='rgba(25,25,60,.9)';g.font='italic bold 56px "Comic Sans MS",cursive';g.textAlign='center';[['14 BIRCH LANE',120],['COME BEFORE DARK',210],['BRING THE BOY',300]].forEach(([s,y],i)=>{g.save();g.translate(w/2,y);g.rotate((i-1)*0.03);g.fillText(s,0,0);g.restore()})});
const napkin=new THREE.Mesh(new THREE.PlaneGeometry(0.2,0.156),new THREE.MeshBasicMaterial({map:napT,color:0xb8b4ac,side:THREE.DoubleSide})); HANDS.add(napkin); napkin.visible=false;
// steam over Dell's cup
const steam=new THREE.Points(new THREE.BufferGeometry().setAttribute('position',new THREE.Float32BufferAttribute(Array.from({length:240},(_,i)=>[(hash(i)-.5)*0.04,hash(i+1)*0.25,(hash(i+2)-.5)*0.04][i%3]),3)),new THREE.PointsMaterial({color:0xffffff,size:0.008,transparent:true,opacity:.35})); DIN.add(steam); steam.visible=false;
// Dell's photo wall + wall clock in the living set
const D3=new THREE.Group(); LIV.add(D3); D3.visible=false;
const photoT=tex(1024,560,(g,w,h)=>{g.fillStyle='#3a3028';g.fillRect(0,0,w,h);
  const kid=(x,y,s,girl,ears)=>{g.fillStyle='#ddd';g.beginPath();g.arc(x,y,s,0,7);g.fill();if(ears){g.beginPath();g.ellipse(x-s,y,s*.35,s*.5,0,0,7);g.ellipse(x+s,y,s*.35,s*.5,0,0,7);g.fill()}
    g.fillStyle='#222';if(girl){g.beginPath();g.arc(x,y-s*.3,s*1.05,Math.PI,0);g.fill();g.fillRect(x-s*1.05,y-s*.3,s*.35,s*1.6);g.fillRect(x+s*.7,y-s*.3,s*.35,s*1.6)}else{g.fillRect(x-s*.9,y-s*1.0,s*1.8,s*.45)}
    g.fillRect(x-s*.38,y-s*.05,s*.18,s*.18);g.fillRect(x+s*.2,y-s*.05,s*.18,s*.18);g.fillRect(x-s*.25,y+s*.45,s*.5,s*.08);g.fillStyle='#bbb';g.fillRect(x-s*.9,y+s*1.05,s*1.8,s*1.6)};
  for(let i=0;i<11;i++){const x=24+(i%4)*250+hash(i)*24,y=20+Math.floor(i/4)*180+hash(i+3)*14,ww=200,hh=160;g.save();g.translate(x+ww/2,y+hh/2);g.rotate((hash(i+9)-.5)*0.12);
    g.fillStyle='#efe9dc';g.fillRect(-ww/2,-hh/2,ww,hh);g.fillStyle='#777';g.fillRect(-ww/2+10,-hh/2+10,ww-20,hh-38);
    g.save();g.translate(-ww/2+10,-hh/2+10);const one=i%3; if(one!==1)kid(one===0?60:90,60,22,true,false); if(one!==2)kid(one===0?120:90,60,22,false,true);g.restore();
    g.fillStyle='#333';g.font='italic 14px serif';g.fillText(['Della & Walter, 1961','Della, 9','Walter, 7','1962','summer','Della & Walt'][i%6],-ww/2+12,hh/2-10);g.restore()}
  const id=g.getImageData(0,0,w,h);for(let i=0;i<id.data.length;i+=4){const l=(id.data[i]+id.data[i+1]+id.data[i+2])/3;id.data[i]=l*1.05;id.data[i+1]=l*.98;id.data[i+2]=l*.88}g.putImageData(id,0,0)});
const photos=plane(2.6,1.42,mat({map:photoT,roughness:.9}),D3); photos.position.set(2.47,1.45,-0.7); photos.rotation.y=-Math.PI/2;
const wcT=tex(256,96,()=>{}); const wclock=box(0.62,0.24,0.05,mat({color:0x111}),-1.0,2.05,-2.45,LIV); const wclockF=plane(0.56,0.2,new THREE.MeshBasicMaterial({map:wcT,toneMapped:false}),LIV); wclockF.position.set(-1.0,2.05,-2.42); wclock.visible=wclockF.visible=false;
let wck=''; function setWClock(s){if(s===wck)return;wck=s;const g=wcT.userData.c.getContext('2d');g.fillStyle='#020500';g.fillRect(0,0,256,96);g.font='bold 74px monospace';g.fillStyle='#4aff7a';g.shadowColor='#4aff7a';g.shadowBlur=12;g.textAlign='center';g.textBaseline='middle';g.fillText(s,128,52);wcT.needsUpdate=true}
const wcL=new THREE.PointLight(0x4aff7a,0,1.6,2); wcL.position.set(-1.0,2.0,-2.2); LIV.add(wcL);
const coolL=new THREE.PointLight(0x6f86c8,0,7,1.4); coolL.position.set(-2.0,2.0,0.4); LIV.add(coolL);
const dellLamp=new THREE.PointLight(0xffb870,0,6,1.6); dellLamp.position.set(-1.6,1.4,-1.7); LIV.add(dellLamp);
const winOpen=new THREE.PointLight(0x7f9ccf,0,5,1.5); winOpen.position.set(-1.5,2.2,1.0); LIV.add(winOpen);
const faceL=new THREE.PointLight(0xb0c0e8,0,4,1.6); faceL.position.set(-0.6,1.7,1.0); LIV.add(faceL);
const hp3T=tex(256,384,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='rgba(220,230,255,.85)';g.beginPath();g.ellipse(128,250,62,80,0,0,7);g.fill();[[60,150,-0.3],[95,110,-0.1],[132,100,0],[168,115,0.12]].forEach(([x,y,r])=>{g.save();g.translate(x,y);g.rotate(r);g.beginPath();g.ellipse(0,0,15,58,0,0,7);g.fill();g.restore()});g.save();g.translate(205,230);g.rotate(0.8);g.beginPath();g.ellipse(0,0,16,48,0,0,7);g.fill();g.restore()});
const hp3=plane(0.3,0.45,new THREE.MeshBasicMaterial({map:hp3T,transparent:true,opacity:0,depthWrite:false,fog:false}),LIV); hp3.position.set(-2.42,1.5,-0.12); hp3.rotation.y=Math.PI/2;
function hideEp3(){faceL.intensity=0;if(typeof hp3!=='undefined')hp3.material.opacity=0;jLamp.visible=false;napkin.visible=false;steam.visible=false;D3.visible=false;wclock.visible=wclockF.visible=false;wcL.intensity=0;coolL.intensity=0;dellLamp.intensity=0;winOpen.intensity=0;fdHole.material.color.setHex(0x8fa0b8);lcurt.rotation.set(0,0,0);
  [JORDAN,DELL].forEach(P=>P.userData.eyes.forEach((e,i)=>{if(e.userData.w)e.material=e.userData.w;e.scale.set(1,1,1);P.userData.pupils[i].visible=true}))}
const show1=show; show=function(n){show1(n);hideEp3()};
function eyesClosed(P){P.userData.eyes.forEach((e,i)=>{e.scale.set(1,0.05,0.3);P.userData.pupils[i].visible=false})}
function eyesBlack(P){P.userData.eyes.forEach((e,i)=>{if(!e.userData.w&&e.material!==BLK_EYE)e.userData.w=e.material;e.material=BLK_EYE;e.scale.set(1.6,1.8,0.6);P.userData.pupils[i].visible=false})}
function livNight(){lampLiv.intensity=0;shade.material.emissiveIntensity=0.05;livAmb.intensity=0.5;livAmb.color.setHex(0x26324e);coolL.intensity=5;S.fog.density=0.05;S.fog.color.setHex(0x05070c);S.background.setHex(0x020306);fDoor.rotation.y=0;rainT.offset.y=0}
function livLit(fl=1){lampLiv.intensity=10*fl;shade.material.emissiveIntensity=0.9*fl;livAmb.intensity=1.8*fl+0.2;livAmb.color.setHex(0x9a8a78);coolL.intensity=0;S.fog.density=0.03;S.fog.color.setHex(0x14100c);S.background.setHex(0x020306);fDoor.rotation.y=0}
// 1) cold open: standing over Jordan asleep on the couch, hands reaching
SH.over=(lt,u,s,f,t)=>{show('living');livNight();place(JORDAN,LIV,0,0,-1.45,0);jCap.forEach(c=>c.visible=false);jHair.visible=true;
  posePerson(JORDAN,t,{sit:true,arms:'down',nod:0.45,tilt:0.25,blinkOff:true,ph:1,talk:0}); const open=s.open!==undefined&&lt>s.open; if(!open)eyesClosed(JORDAN); else {JORDAN.userData.neck.rotation.set(0.05,0,0);JORDAN.userData.pupils.forEach(p=>p.scale.setScalar(0.45))}
  const r=s.reach!==undefined?ease((lt-s.reach)/(s.rd||3)):0; const r0=s.r0||0; const rr=Math.min(1,r0+r*(1-r0));
  if(s.reach!==undefined||s.r0){HL.visible=HR.visible=true;[HL,HR].forEach((H,i)=>{const sx=i?1:-1;H.position.set(sx*lerp(0.16,0.07,rr),lerp(-0.32,-0.08,rr)+Math.sin(t*9+i)*0.004,lerp(-0.42,-0.62,rr));H.rotation.set(lerp(0.6,1.45,rr),-sx*0.2,sx*0.1);H.userData.palm.rotation.set(0,0,0)});handLight.intensity=0.6}
  const look=[0,lerp(1.0,1.1,rr)+(open?0.1:0),-1.4]; camTo([0,1.62,-0.35],look,s.fov||lerp(58,48,u),lt,open?2.4:0.5);
  fx({chroma:0.25+(open?0.4:0),flash:open&&lt<s.open+0.07?0.6:0,dark:s.fadeOut?cl((lt-(s.t1-s.t0-0.12))/0.1):0})};
// 2) lights on: Jordan against the wall with the lamp
SH.wall=(lt,u,s,f,t)=>{show('living');livLit();place(JORDAN,LIV,-1.9,0,-0.2,Math.PI/2-0.25);jCap.forEach(c=>c.visible=false);jHair.visible=true;
  const low=s.lower!==undefined?ease((lt-s.lower)/1.2):(s.down?1:0); posePerson(JORDAN,t,{arms:low>0.5?'down':'fence',talk:talkAt('JORDAN',f),look:0.2,ph:1,nod:0.05});
  const A=JORDAN.userData.arms; if(low<0.5){A[1][0].rotation.set(lerp(-2.2,-0.8,low*2),0,0.3);A[1][1].rotation.set(-0.9,0,0);A[0][0].rotation.set(-0.9,0,-0.3);A[0][1].rotation.set(-1.0,0,0)} jLamp.visible=low<0.9;
  if(s.hands==='phone'){} camTo([-0.5,1.62,0.55],[-1.9,1.3,-0.2],s.fov||lerp(44,38,u),lt,0.6); fx({warm:0.35})};
// 3) phone video (Jordan holds it up)
const drawPhone1=drawPhone; drawPhone=function(mode,o={}){ if(mode!=='video3') return drawPhone1(mode,o); const key=mode+JSON.stringify(o);if(key===scrKey)return;scrKey=key;const g=scrT.userData.c.getContext('2d');const w=360,h=720;
  g.fillStyle='#4a6a50';g.fillRect(0,0,w,h);g.fillStyle='#1a3a20';g.fillRect(0,420,w,300);g.fillStyle='#2a5a34';g.fillRect(30,470,300,120);g.fillRect(30,430,300,60);
  g.fillStyle='#4a8a56';g.beginPath();g.arc(180,445,22,0,7);g.fill();g.fillRect(160,465,40,70);
  g.fillStyle='#000';const k=o.k||0;g.beginPath();g.arc(150+k*4,250,26,0,7);g.fill();g.fillRect(118+k*4,276,64,200);g.fillRect(170+k*4,300,90,16);g.fillRect(100+k*4,300,30,16);
  for(let i=0;i<300;i++){g.fillStyle=`rgba(120,200,130,${hash(i+k*31)*.12})`;g.fillRect(hash(i)*w,hash(i+9+k)*h,2,2)}
  g.fillStyle='#e22';g.beginPath();g.arc(30,60,10,0,7);g.fill();g.fillStyle='#fff';g.font='bold 24px monospace';g.fillText('REC  3:16 AM',48,68);scrT.needsUpdate=true};
SH.vid=(lt,u,s,f,t)=>{show('living');livLit();place(JORDAN,LIV,-1.6,0,-0.1,Math.PI/2-0.5);jCap.forEach(c=>c.visible=false);jHair.visible=true;posePerson(JORDAN,t,{arms:'phone',talk:talkAt('JORDAN',f),ph:1,look:0.3});
  phone.visible=true;HL.visible=HR.visible=false;HANDS.position.set(0,0,0);phone.position.set(0.0,-0.075,-0.17);phone.rotation.set(0,0,0);drawPhone('video3',{k:Math.floor(lt*3)%3});phLight.intensity=1.2;
  camTo([0.0,1.55,0.3],[0,1.5,-1],s.fov||lerp(48,40,u),lt,0.4); fx({warm:0.3})};
// 4) Rosie's: empty booth with steaming cup / napkin
SH.rosie=(lt,u,s,f,t)=>{SH.diner2(lt,u,Object.assign({},s,{tv:'talk'}),f,t);DELL.visible=false;steam.visible=true;steam.position.set(-3.2,0.86,3.55);steam.rotation.y=t*0.4;steam.scale.y=1+Math.sin(t*2)*0.1;
  if(s.view==='booth'){camTo(L3([0,1.62,1.0],[-2.4,1.35,2.6],ease(lt/2.5)),[-3.1,0.95,3.7],lerp(50,38,u),lt,0.6)}
  if(s.view==='napkin'){HR.visible=true;HL.visible=true;napkin.visible=true;napkin.position.set(0,-0.04,-0.3);napkin.rotation.set(-0.35,0,0.04);HR.position.set(0.1,-0.12,-0.32);HR.rotation.set(1.1,-0.4,-0.6);HL.position.set(-0.1,-0.12,-0.32);HL.rotation.set(1.1,0.4,0.6);handLight.intensity=0;camTo([0,1.5,1.0],[0,1.2,2.0],44,lt,0.3)}
  if(s.view==='jordan'){place(JORDAN,DIN,1.0,0,1.6,-2.4);jCap.forEach(c=>c.visible=true);posePerson(JORDAN,t,{arms:'down',talk:talkAt('JORDAN',f),ph:1,look:0});camTo([0.1,1.62,0.4],[1.0,1.5,1.6],42,lt,0.6)}
  fx({warm:0.4})};
// 5) Dell's door: camera outside, door swings open, Dell inside
SH.dellDoor=(lt,u,s,f,t)=>{show('living');D3.visible=true;livLit(0.8);couch.visible=true;dellLamp.intensity=3;S.fog.color.setHex(0x0a0806);
  const op=ease((lt-(s.open||0.3))/0.9); fDoor.rotation.y=op*1.3; place(DELL,LIV,1.15,0,1.4,0); posePerson(DELL,t,{arms:'down',talk:talkAt('DELL',f),blinkOff:true,tinyPupil:true,ph:2});
  place(DELL,LIV,1.3,0,0.7,0); camTo([1.3,1.62,lerp(2.5,1.95,ease(lt/1.5))],[1.3,1.5,0.7],lerp(50,42,u),lt,0.6); fx({warm:0.45})};
// 6) inside Dell's: Dell on the couch, photos, Jordan, hallway
SH.dell=(lt,u,s,f,t)=>{show('living');D3.visible=true;couch.visible=true;const fl=s.flick?(hash(Math.floor(t*11))<0.35?0.25:1):1;livLit(0.7*fl);dellLamp.intensity=4*fl;S.fog.color.setHex(0x0a0806);fDoor.rotation.y=s.doorOpen?1.25:0;fdHole.material.color.setHex(s.view==='hall'?0x1c2436:0x030406);
  place(DELL,LIV,0,0,-1.42,0); posePerson(DELL,t,{sit:true,arms:s.darms||'table',talk:talkAt('DELL',f),blinkOff:true,tinyPupil:true,ph:2,lean:s.lean?ease(lt/1.0)*0.25:0,look:s.dlook!==undefined?ease((lt-(s.dlookAt||0))/1.6)*s.dlook:0});
  place(JORDAN,LIV,-1.35,0,0.25,Math.PI/2+0.35);jCap.forEach(c=>c.visible=false);jHair.visible=true;posePerson(JORDAN,t,{sit:true,arms:'table',talk:talkAt('JORDAN',f),nod:s.jdown?0.45:0.05,look:s.jlook||0,ph:1});
  ENT.visible=false;
  if(s.view==='hall'){if(ENT.parent!==LIV)LIV.add(ENT);const k=ease((lt-(s.entAt||0.4))/0.45);ENT.visible=k<0.98;ENT.position.set(1.15,0,lerp(2.3,4.0,k));ENT.rotation.y=Math.PI;ENT.scale.setScalar(0.92);poseEnt(ENT,t,{crouch:0.75,lean:0.5,headUp:0.15,tilt:0.5,snap:6});entRim.intensity=6;ENT.userData.eyes.forEach(e=>e.scale.setScalar(2.2))}
  const V={dell:[[0,[0,1.2,0.9],[0,1.05,-1.42],42],[1,[0,1.2,0.75],[0,1.08,-1.42],36]],wide:[[0,[0.9,1.5,1.6],[-0.4,0.9,-1.0],58],[1,[0.7,1.5,1.4],[-0.3,0.9,-1.1],52]],
    photos:[[0,[0.9,1.55,0.6],[2.47,1.5,-0.1],50],[1,[1.1,1.55,0.3],[2.47,1.45,-1.1],40]],jordan:[[0,[0.5,1.2,0.9],[-1.35,1.05,0.25],42],[1,[0.45,1.2,0.85],[-1.35,1.0,0.25],36]],
    hall:[[0,[0.95,1.3,0.1],[1.2,1.45,2.5],44],[1,[0.95,1.3,0.2],[1.2,1.5,2.5],38]],clock:[[0,[0,1.2,0.6],[-1.0,1.9,-2.4],40],[1,[0,1.2,0.6],[-1.0,2.0,-2.4],32]]}[s.view||'dell'];
  const kk=keys(V,u); camTo(kk[0],kk[1],kk[2],lt,s.view==='hall'?1.4:0.5); if(s.view==='clock'){wclock.visible=wclockF.visible=true;setWClock(s.time||'6:58');wcL.intensity=1}
  fx({warm:0.5,chroma:s.view==='hall'?0.45:0.15,flash:s.view==='hall'&&lt>(s.entAt||0.4)&&lt<(s.entAt||0.4)+0.06?0.35:0})};
// 7) the wait: every light on, Jordan in the chair, green oven clock
SH.wait=(lt,u,s,f,t)=>{show('living');const fl=s.hum?(hash(Math.floor(t*14))<0.3?0.3:1):1;livLit(fl);wclock.visible=wclockF.visible=true;wcL.intensity=1.2;let tm=s.time||'12:31';if(s.times){for(const [a,b] of s.times)if(lt>=a)tm=b}setWClock(tm);
  place(JORDAN,LIV,-1.35,0,0.25,Math.PI/2+0.35);jCap.forEach(c=>c.visible=false);jHair.visible=true;posePerson(JORDAN,t,{sit:!s.stand,arms:s.stand?'down':'table',talk:talkAt('JORDAN',f),look:s.jlook||0,ph:1});
  const V={room:[[0,[0.9,1.25,1.3],[-0.8,1.0,-0.8],56],[1,[0.8,1.25,1.2],[-0.8,1.0,-0.9],52]],jordan:[[0,[0.5,1.2,0.9],[-1.35,1.05,0.25],42],[1,[0.45,1.2,0.85],[-1.35,1.05,0.25],34]],
    clock:[[0,[0,1.25,0.4],[-1.0,1.95,-2.4],36],[1,[0,1.25,0.4],[-1.0,2.0,-2.4],26]]}[s.view||'room'];
  const kk=keys(V,u); const tilt=s.tilt?ease(u)*0.35:0; camTo(kk[0],kk[1],kk[2],lt,s.tilt?1.4:0.5,tilt);
  if(s.view==='jordan'&&s.scared){JORDAN.userData.pupils.forEach(p=>p.scale.setScalar(0.5))}
  fx({warm:0.3,lid:s.tilt?ease(u)*0.95:0,blur:s.tilt?ease(u)*0.9:0,chroma:s.hum?0.3:0.12})};
// 8) the window: taps, mom's voice, Jordan walks to it, handprint
SH.win3=(lt,u,s,f,t)=>{show('living');livLit(0.9);winOpen.intensity=4;rainT.offset.y=-t*1.4;handprint.material.opacity=0;hp3.material.opacity=s.print!==undefined&&lt>s.print?0.8:0;const cu=s.curtain?ease((lt-s.curtain)/0.6):0;lcurt.position.z=0.3-cu*0.55;lcurt.scale.z=1-cu*0.6;
  const tap=s.taps?s.taps.some(x=>lt>x&&lt<x+0.08):0;
  if(s.jwalk!==undefined){const k=ease((lt-s.jwalk)/1.6);place(JORDAN,LIV,lerp(-1.35,-1.95,k),0,lerp(0.25,0.45,k),lerp(Math.PI/2+0.35,-Math.PI/2,k));jCap.forEach(c=>c.visible=false);jHair.visible=true;
    posePerson(JORDAN,t,{arms:s.grab&&lt>s.grab?'down':'down',walk:k>0&&k<1?0.6:0,talk:talkAt('JORDAN',f),ph:1});
    if(s.grab!==undefined&&lt>s.grab){const g=ease((lt-s.grab)/0.25);HL.visible=HR.visible=true;HR.position.set(lerp(0.2,0.02,g),lerp(-0.4,-0.05,g),lerp(-0.4,-0.7,g));HR.rotation.set(1.3,-0.1,0);HL.position.set(lerp(-0.2,-0.08,g),lerp(-0.4,-0.12,g),-0.6);HL.rotation.set(1.1,0.3,0.3)}}
  const V={win:[[0,[-0.6+(tap?0.004:0),1.6,0.9],[-2.5,1.5,0.32],48],[1,[-0.8,1.6,0.75],[-2.5,1.5,0.32],42]],room:[[0,[0.7,1.55,1.5],[-1.9,1.3,0.3],50],[1,[0.2,1.55,1.3],[-1.9,1.3,0.35],44]]}[s.view||'win'];
  const kk=keys(V,u); camTo(kk[0],kk[1],kk[2],lt,s.grab!==undefined&&lt>s.grab?2:0.5); fx({chroma:tap?0.35:0.15})};
// 9) bathroom 3:17 wake + THANK YOU
SH.bath3=(lt,u,s,f,t)=>{SH.bath2(lt,u,s,f,t); if(s.wake){const bl=blinkAt(lt,[0.25]);grade.uniforms.lid.value=Math.max(bl,lt<0.3?1-lt/0.3:0)}};
// 10) living room, window open, Jordan's back -> turns: wide smile, black eyes
SH.turn=(lt,u,s,f,t)=>{show('living');livNight();coolL.intensity=3;haleFront.intensity=0;dellLamp.intensity=0;faceL.intensity=s.dead&&lt>s.dead?0:2.2;winOpen.intensity=s.dead&&lt>s.dead?0:6;rainT.offset.y=-t*0.4;lcurt.position.z=-0.1;lcurt.rotation.y=Math.sin(t*2.3)*0.25;lcurt.rotation.x=Math.sin(t*1.7)*0.08;
  const k=s.turnAt!==undefined?ease((lt-s.turnAt)/1.8):0; place(JORDAN,LIV,-1.8,0,0.35,lerp(-Math.PI/2,1.0,k)); jCap.forEach(c=>c.visible=false);jHair.visible=true;
  posePerson(JORDAN,t,{arms:'down',talk:talkAt('JORDAN',f),smile:k>0.5?1.45:0,blinkOff:true,ph:1,nod:k>0.5?-0.08:0.1}); if(k>0.6)eyesBlack(JORDAN);
  const V={run:[[0,[1.2,1.62,2.2],[-1.8,1.3,0.35],60],[1,[0.6,1.62,1.5],[-1.8,1.3,0.35],52]],back:[[0,[0.6,1.62,1.5],[-1.8,1.35,0.35],46],[1,[0.4,1.62,1.35],[-1.8,1.4,0.35],40]],face:[[0,[0.2,1.6,1.1],[-1.8,1.55,0.35],38],[1,[-0.4,1.6,0.85],[-1.8,1.6,0.35],28]]}[s.view||'back'];
  const kk=keys(V,u); camTo(kk[0],kk[1],kk[2],lt,s.view==='run'?3:0.7);
  fx({chroma:0.25+(k>0.6?0.35:0),red:k>0.6?0.15:0,dark:s.dead&&lt>s.dead?1:0,flash:s.dead&&lt>s.dead-0.05&&lt<s.dead?0.5:0})};
