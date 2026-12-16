const { chromium } = require('playwright'); const fs=require('fs');
const [,,jobf,out]=process.argv; fs.mkdirSync(out,{recursive:true}); const J=JSON.parse(fs.readFileSync(jobf));
(async()=>{ const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:900,height:900}}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://127.0.0.1:8766/sprite.html'); await p.waitForFunction("window.ready===true",{timeout:300000});
 for(const j of J){ if(fs.existsSync(`${out}/${j.name}.png`)) continue; const t0=Date.now();
   const d=await p.evaluate(j=>window.renderSprite(j),j); fs.writeFileSync(`${out}/${j.name}.png`,Buffer.from(d.split(',')[1],'base64')); console.log(j.name,Date.now()-t0); }
 await br.close(); })();
