const { chromium } = require('playwright'); const fs=require('fs');
const [,,file,out,from,to,q]=process.argv; fs.mkdirSync(out,{recursive:true});
const F=JSON.parse(fs.readFileSync(file)); const a=+(from||0), b=Math.min(+(to||F.length),F.length);
(async()=>{ const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1080,height:1920}}); p.on('console',m=>{if(['error','warning'].includes(m.type()))console.log('ERR',m.text())}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://127.0.0.1:8765/bs3.html'); await p.waitForFunction("window.ready===true",{timeout:180000});
 let cnt=0; for(let i=a;i<b;i++){ const st=F[i]; if(!st) continue; const n0=String(st.f??i).padStart(4,'0'); if(fs.existsSync(`${out}/${n0}.json`)&&fs.existsSync(`${out}/${n0}.jpg`)) continue; if(++cnt>60) break; const t0=Date.now();
   const r=await p.evaluate(st=>{const o=window.renderBS(st);return [o,document.querySelector('canvas').toDataURL('image/jpeg',0.94)]},st);
   const n=String(st.f??i).padStart(4,'0'); fs.writeFileSync(`${out}/${n}.jpg`,Buffer.from(r[1].split(',')[1],'base64')); fs.writeFileSync(`${out}/${n}.json`,r[0]);
   if(q!=='q')console.log(n,(Date.now()-t0)+'ms',r[0].slice(0,0)); }
 await br.close(); })();
