const { chromium } = require('playwright'); const fs=require('fs');
const [,,from,to,out,step]=process.argv; fs.mkdirSync(out,{recursive:true});
(async()=>{ const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1080,height:1920}}); p.on('console',m=>{if(['error','warning'].includes(m.type()))console.log('ERR',m.text())}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForFunction("window.ready===true",{timeout:180000});
 for(let f=+from;f<+to;f+=(+step||1)){ const d=await p.evaluate(f=>{window.renderFrame(f);return document.querySelector('canvas').toDataURL('image/jpeg',0.95)},f);
   fs.writeFileSync(`${out}/${String(f).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64')); }
 await b.close(); })();
