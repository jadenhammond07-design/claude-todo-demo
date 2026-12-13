// ===================== GYM + ROOM module =====================
const GYM=new THREE.Group(), ROOM=new THREE.Group(); GYM.visible=false; ROOM.visible=false; S.add(GYM); S.add(ROOM);
const stdM=(c,r=.8,m=0,e)=>{const o=new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});if(e){o.emissive=new THREE.Color(e[0]);o.emissiveIntensity=e[1]}return o};
const box=(g,w,h,d,mat,x,y,z)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;g.add(m);return m};
const cyl=(g,r,h,mat,x,y,z,rx=0,rz=0,seg=24)=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,seg),mat);m.position.set(x,y,z);m.rotation.set(rx,0,rz);m.castShadow=m.receiveShadow=true;g.add(m);return m};
// --- gym: rubber floor, concrete walls, neon, rack, dumbbells, plates, bench
{const fT=tex(1024,1024,(g,w,h)=>{g.fillStyle='#17171a';g.fillRect(0,0,w,h);for(let i=0;i<30000;i++){g.fillStyle=`rgba(${hash(i)>.5?60:0},${hash(i)>.5?60:0},${hash(i)>.5?70:0},.25)`;g.fillRect(hash(i+1)*w,hash(i+2)*h,2,2)}g.strokeStyle='#0a0a0c';g.lineWidth=6;for(let k=0;k<=4;k++){g.beginPath();g.moveTo(k*w/4,0);g.lineTo(k*w/4,h);g.stroke();g.beginPath();g.moveTo(0,k*h/4);g.lineTo(w,k*h/4);g.stroke()}},[6,6]);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(24,24),new THREE.MeshStandardMaterial({map:fT,roughness:.95}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;GYM.add(fl);
 const wT=tex(1024,512,(g,w,h)=>{g.fillStyle='#2b2b30';g.fillRect(0,0,w,h);for(let i=0;i<20000;i++){g.fillStyle=`rgba(255,255,255,${hash(i)*.05})`;g.fillRect(hash(i+1)*w,hash(i+2)*h,2,2)}g.fillStyle='rgba(0,0,0,.35)';for(let y=0;y<h;y+=64)g.fillRect(0,y,w,3);for(let r=0;r<8;r++)for(let x=(r%2)*64;x<w;x+=128)g.fillRect(x,r*64,3,64)},[3,2]);
 const wm=new THREE.MeshStandardMaterial({map:wT,roughness:.9});
 const back=new THREE.Mesh(new THREE.PlaneGeometry(24,7),wm);back.position.set(0,3.5,-4.2);back.receiveShadow=true;GYM.add(back);
 const side=new THREE.Mesh(new THREE.PlaneGeometry(24,7),wm);side.position.set(4.6,3.5,0);side.rotation.y=-Math.PI/2;GYM.add(side);
 const side2=side.clone();side2.position.set(-6,3.5,0);side2.rotation.y=Math.PI/2;GYM.add(side2);
 const nT=tex(1024,256,(g,w,h)=>{g.clearRect(0,0,w,h);g.font='italic 900 150px Inter';g.textAlign='center';g.textBaseline='middle';g.shadowColor='#ff3b3b';g.shadowBlur=40;g.fillStyle='#ffd6d6';g.fillText('NO DAYS OFF',w/2,h/2)});
 const neon=new THREE.Mesh(new THREE.PlaneGeometry(4.2,1.05),new THREE.MeshBasicMaterial({map:nT,transparent:true,fog:false}));neon.position.set(-.4,2.9,-4.15);GYM.add(neon);
 const strip=new THREE.Mesh(new THREE.BoxGeometry(14,.05,.05),new THREE.MeshBasicMaterial({color:0xff3030}));strip.position.set(0,.6,-4.15);GYM.add(strip);
 const nl=new THREE.PointLight(0xff4040,8,9);nl.position.set(-.4,2.6,-3.4);GYM.add(nl);
 // squat rack around the origin (athlete stands at x=0,z=0 facing +z)
 const steel=stdM(0x1c1c20,.45,.7), red=stdM(0xd02020,.5,.3);
 for(const x of[-.62,.62])for(const z of[-.45,.45])box(GYM,.07,2.3,.07,steel,x,1.15,z);
 for(const z of[-.45,.45])box(GYM,1.31,.07,.07,steel,0,2.28,z); for(const x of[-.62,.62])box(GYM,.07,.07,.97,steel,x,2.28,0);
 for(const x of[-.62,.62]){box(GYM,.07,.07,.97,steel,x,.04,0);box(GYM,.1,.05,.12,red,x,1.25,.48);box(GYM,.04,.04,.9,red,x,.55,0)}
 // plate tree + dumbbell rack + bench
 const blackR=stdM(0x111113,.85), gold=stdM(0xd02020,.6);
 for(let i=0;i<4;i++){const p=cyl(GYM,.225,.06,blackR,2.4,.24+i*.0,-2.6+i*.07,Math.PI/2,0,32)}
 const dr=new THREE.Group();box(dr,2.6,.06,.5,steel,0,.55,0);box(dr,2.6,.06,.5,steel,0,.95,-.1);for(const x of[-1.25,1.25])box(dr,.06,1.0,.6,steel,x,.5,0);
 for(let i=0;i<9;i++){for(const [y,z] of[[.62,0],[1.02,-.1]]){cyl(dr,.012,.32,steel,-1.1+i*.27,y,z,0,Math.PI/2,8);for(const s of[-1,1])cyl(dr,.045+i*.003,.07,blackR,-1.1+i*.27+s*.15,y,z,0,Math.PI/2,16)}}
 dr.position.set(-2.4,0,-3.5);GYM.add(dr);
 const bench=new THREE.Group();box(bench,.32,.08,1.2,stdM(0x0e0e10,.7),0,.45,0);box(bench,.06,.42,.06,steel,0,.21,-.5);box(bench,.06,.42,.06,steel,0,.21,.5);bench.position.set(2.2,0,.6);bench.rotation.y=.3;GYM.add(bench);
 const gk=new THREE.SpotLight(0xfff0dd,30,12,.7,.5);gk.position.set(-1.2,4.2,2.2);gk.target.position.set(0,.9,0);gk.castShadow=true;gk.shadow.mapSize.set(2048,2048);GYM.add(gk);GYM.add(gk.target);
 const gr=new THREE.SpotLight(0xff5040,14,10,.6,.6);gr.position.set(2.5,2.6,-2.8);gr.target.position.set(0,1.1,0);GYM.add(gr);GYM.add(gr.target);
 const gf=new THREE.PointLight(0xcfd8ff,3,8);gf.position.set(-2,1.6,3);GYM.add(gf);}
// barbell (bar along x)
const BAR=new THREE.Group();{const ch=stdM(0xc8ccd4,.25,.95), bl=stdM(0x111113,.8), rd=stdM(0xd02020,.6);
 cyl(BAR,.014,2.2,ch,0,0,0,0,Math.PI/2,16); for(const s of[-1,1]){cyl(BAR,.025,.42,ch,s*.9,0,0,0,Math.PI/2,16);cyl(BAR,.225,.055,bl,s*.78,0,0,0,Math.PI/2,40);cyl(BAR,.225,.05,bl,s*.84,0,0,0,Math.PI/2,40);cyl(BAR,.2,.04,rd,s*.895,0,0,0,Math.PI/2,40);cyl(BAR,.04,.03,ch,s*.93,0,0,0,Math.PI/2,16)}}
BAR.visible=false;S.add(BAR);
// --- room: wood floor, walls, bed, nightstand, lamp, clock, window
const CLK={c:document.createElement('canvas')};CLK.c.width=512;CLK.c.height=192;CLK.t=new THREE.CanvasTexture(CLK.c);CLK.t.colorSpace=THREE.SRGBColorSpace;
function setClock(s){const g=CLK.c.getContext('2d');g.fillStyle='#050505';g.fillRect(0,0,512,192);g.font='bold 120px monospace';g.textAlign='center';g.textBaseline='middle';g.shadowColor='#ff2020';g.shadowBlur=24;g.fillStyle='#ff3a3a';g.fillText(s,256,100);CLK.t.needsUpdate=true}
setClock('10:00');
{const wT=tex(1024,1024,(g,w,h)=>{for(let i=0;i<16;i++){g.fillStyle=`hsl(28,${35+hash(i)*15}%,${22+hash(i+3)*8}%)`;g.fillRect(0,i*h/16,w,h/16);g.fillStyle='rgba(0,0,0,.4)';g.fillRect(0,i*h/16,w,3);for(let k=0;k<30;k++){g.fillStyle=`rgba(0,0,0,${hash(i*31+k)*.12})`;g.fillRect(hash(i*7+k)*w,i*h/16+4,hash(k)*200,h/16-8)}}},[4,4]);
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(14,14),new THREE.MeshStandardMaterial({map:wT,roughness:.75}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;ROOM.add(fl);
 const wallM=stdM(0x2a3044,.95);const bw=new THREE.Mesh(new THREE.PlaneGeometry(14,5),wallM);bw.position.set(0,2.5,-2.6);bw.receiveShadow=true;ROOM.add(bw);
 const sw=new THREE.Mesh(new THREE.PlaneGeometry(14,5),wallM);sw.position.set(-3.2,2.5,0);sw.rotation.y=Math.PI/2;ROOM.add(sw);
 // window with moonlight
 const winT=tex(256,256,(g,w,h)=>{const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#0a1636');gr.addColorStop(1,'#1d3570');g.fillStyle=gr;g.fillRect(0,0,w,h);g.fillStyle='#e8eeff';g.beginPath();g.arc(w*.7,h*.3,22,0,7);g.fill();for(let i=0;i<40;i++){g.fillStyle='rgba(255,255,255,.7)';g.fillRect(hash(i)*w,hash(i+1)*h*.8,2,2)}g.fillStyle='#111';g.fillRect(w/2-4,0,8,h);g.fillRect(0,h/2-4,w,8)});
 const win=new THREE.Mesh(new THREE.PlaneGeometry(1.4,1.4),new THREE.MeshBasicMaterial({map:winT,fog:false}));win.position.set(1.4,2.0,-2.58);ROOM.add(win);
 box(ROOM,1.56,.08,.12,stdM(0x15151a),1.4,1.26,-2.55);
 const moon=new THREE.SpotLight(0x8fa8ff,18,10,.6,.7);moon.position.set(1.4,2.2,-2.3);moon.target.position.set(-.4,.4,.6);moon.castShadow=true;ROOM.add(moon);ROOM.add(moon.target);
 // bed (to the left of the athlete)
 const bed=new THREE.Group();box(bed,1.5,.35,2.1,stdM(0x1a1a1f,.7),0,.18,0);box(bed,1.44,.22,2.0,stdM(0xe8e6ee,.9),0,.46,0);box(bed,1.46,.12,1.3,stdM(0xc23030,.85),0,.6,.33);
 box(bed,.55,.14,.36,stdM(0xf4f4f8,.9),-.35,.64,-.78);box(bed,.55,.14,.36,stdM(0xf4f4f8,.9),.35,.64,-.78);box(bed,1.56,1.0,.08,stdM(0x1a1a1f,.6),0,.6,-1.06);
 bed.position.set(-1.65,0,-1.3);ROOM.add(bed);
 // nightstand + lamp + clock + phone
 const ns=new THREE.Group();box(ns,.5,.55,.42,stdM(0x2a2018,.7),0,.275,0);const lampB=cyl(ns,.06,.3,stdM(0x222222,.5,.4),-.12,.7,-.05);
 const shade=new THREE.Mesh(new THREE.CylinderGeometry(.11,.16,.2,24,1,true),new THREE.MeshStandardMaterial({color:0xffe2b0,emissive:0xffb060,emissiveIntensity:.25,side:THREE.DoubleSide}));shade.position.set(-.12,.92,-.05);ns.add(shade);
 const ll=new THREE.PointLight(0xffb060,1.5,4);ll.position.set(-.12,.9,-.05);ns.add(ll);
 const clk=box(ns,.22,.09,.08,stdM(0x0a0a0a,.4),.12,.6,.05);const face=new THREE.Mesh(new THREE.PlaneGeometry(.2,.075),new THREE.MeshBasicMaterial({map:CLK.t}));face.position.set(.12,.6,.091);ns.add(face);
 const cg=new THREE.PointLight(0xff3030,.6,1.2);cg.position.set(.12,.62,.2);ns.add(cg);
 box(ns,.08,.012,.16,stdM(0x050505,.3,.5),.05,.556,.13);
 ns.position.set(-.55,0,-2.2);ROOM.add(ns);
 const rk=new THREE.SpotLight(0xffd0a0,10,9,.6,.7);rk.position.set(-.8,2.6,2.4);rk.target.position.set(0,1,0);ROOM.add(rk);ROOM.add(rk.target);
 ROOM.add(new THREE.HemisphereLight(0x5060a0,0x201810,.35));}
// --- custom poses: squat / rdl / stand ---
function footPose(lean,lift,zf,arms,headLean){const fa=Math.PI/2;const legs=[-1,1].map(s=>legIK(s,lift,[0,.036,zf],'heel',fa));return {lean,lift,rootZ:0,leg:legs,arm:arms,headLean}}
function solveGrip(p){let A={fw:-.6,eb:2.0,ab:1.0};
 const err=a=>{buildPose({...p,arm:[a,a]});const tg=G.T(.42,1.43,-.105),w=G['arm1'].wr;return Math.hypot(w[0]-tg[0],w[1]-tg[1],w[2]-tg[2])};
 let e=err(A),stp=.4;for(let it=0;it<40;it++){let imp=false;for(const k of['fw','ab','eb'])for(const d of[stp,-stp]){const B={...A};B[k]+=d;B.ab=Math.max(0,Math.min(1.7,B.ab));B.eb=Math.max(0,Math.min(2.8,B.eb));const e2=err(B);if(e2<e){e=e2;A=B;imp=true}}if(!imp)stp*=.5;if(stp<.01)break}
 return [A,A]}
function customPose(P){
 if(P.squat!==undefined){const u=P.squat; const lean=(.08+.62*u), lift=.03-.43*u, zf=-.03+.2*u;
   const p=footPose(lean,lift,zf,[{fw:-.4,eb:2.2,ab:1.1},{fw:-.4,eb:2.2,ab:1.1}],lean*.15);
   p.arm=solveGrip(p); return p}
 if(P.rdl!==undefined){const u=P.rdl; const lean=.05+1.2*u, lift=.025-.09*u, zf=-.03+.17*u;
   const arms=[0,1].map(()=>({fw:-lean+.02, eb:.05, ab:.13}));
   return footPose(lean,lift,zf,arms,lean*.55)}
 if(P.stand!==undefined){const t=P.stand, g=P.gest||0; const lean=.03;
   const arms=[{fw:.05-lean,eb:.25,ab:.12},{fw:(.05+g*(.7+.12*Math.sin(t*3)))-lean,eb:.25+g*(1.1+.15*Math.sin(t*2.3)),ab:.12+g*.1}];
   return footPose(lean,.028,-.03,arms,-.05)}
 return null}
window.BS.custom=customPose;
const _rbs=window.renderBS;
window.renderBS=(st)=>{
 const sc=st.scene||'track'; const inGym=sc==='gym', inRoom=sc==='room';
 GYM.visible=inGym; ROOM.visible=inRoom;
 if(inGym||inRoom){st.blocks=0; st.follow=0;}
 const bd=S.getObjectByName('backdrop');
 if(inGym||inRoom){Wg.visible=false; if(bd)bd.visible=false; if(typeof BG!=='undefined')BG.visible=false; S.background=new THREE.Color(inGym?0x0c0c0e:0x0a0d18); S.fog.near=8; S.fog.far=20; if(st.clock)setClock(st.clock)}
 else {Wg.visible=true; if(bd)bd.visible=true; if(typeof BG!=='undefined')BG.visible=true}
 BAR.visible=false;
 if(st.pose&&st.pose.custom&&(st.pose.squat!==undefined||st.pose.rdl!==undefined)){
   const p=customPose(st.pose); buildPose(p); BAR.visible=true;
   if(st.pose.squat!==undefined){const q=G.T(0,1.43,-.105); BAR.position.set(0,q[1],q[2])}
   else {const a=G['arm1'].wr, b=G['arm-1'].wr, d=G['arm1'].d2; BAR.position.set(0,(a[1]+b[1])/2+d[1]*.07,(a[2]+b[2])/2+d[2]*.07)}
 }
 return _rbs(st)};
