const { chromium } = require('playwright'); const fs=require('fs');
const [,,out,from,to,step,pr]=process.argv; fs.mkdirSync(out,{recursive:true});
const D=JSON.parse(fs.readFileSync('shots.json')); const a=+from,b=+to,st=+(step||1);
(async()=>{ const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>console.log('PAGEERR',e.message)); p.on('console',m=>{if(m.type()==='error')console.log('ERR',m.text())});
 await p.goto('http://127.0.0.1:8766/ace2.html?pr='+(pr||0.75)); await p.waitForFunction("window.ready===true",{timeout:180000});
 await p.evaluate(d=>window.load(d),D);
 const LIST=from.startsWith('list:')?JSON.parse(fs.readFileSync(from.slice(5))):null; const FR=LIST||(()=>{const r=[];for(let f=a;f<b;f+=st)r.push(f);return r})();
 let cnt=0; for(const f of FR){ const n=`${out}/${String(f).padStart(5,'0')}.jpg`; if(fs.existsSync(n))continue; if(++cnt>60)break;
   const r=await p.evaluate(f=>{window.renderFrame(f);return document.querySelector('canvas').toDataURL('image/jpeg',0.92)},f);
   fs.writeFileSync(n,Buffer.from(r.split(',')[1],'base64')); }
 await br.close(); })();
