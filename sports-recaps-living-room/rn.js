const { chromium } = require('playwright'); const fs=require('fs');
const [,,out,from,to]=process.argv; fs.mkdirSync(out,{recursive:true});
(async()=>{ const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});
 await p.goto('http://127.0.0.1:8768/room.html'); await p.waitForFunction("window.ready===true",{timeout:180000}); await p.waitForTimeout(500);
 const FR=from.startsWith('list:')?from.slice(5).split(',').map(Number):(()=>{const r=[];for(let f=+from;f<+to;f++)r.push(f);return r})();
 for(const f of FR){ const n=`${out}/${String(f).padStart(4,'0')}.jpg`; if(fs.existsSync(n))continue;
   const r=await p.evaluate(f=>{window.renderFrame(f);return document.querySelector('canvas').toDataURL('image/jpeg',0.93)},f);
   fs.writeFileSync(n,Buffer.from(r.split(',')[1],'base64')); }
 await br.close(); console.log('DONE',from,to)})();
