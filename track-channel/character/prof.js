const { chromium } = require('playwright'); const fs=require('fs');
const [,,out,opts]=process.argv;
(async()=>{ const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1080,height:1920}}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForFunction("window.ready===true",{timeout:180000});
 const r=await p.evaluate(o=>window.renderProfile(o),JSON.parse(opts||'{}')); console.log(r);
 const d=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));
 fs.writeFileSync(out,Buffer.from(d.split(',')[1],'base64')); await b.close(); })();
