const { chromium } = require('playwright'); const fs=require('fs');
const [,,file,out]=process.argv; fs.mkdirSync(out,{recursive:true}); const F=JSON.parse(fs.readFileSync(file));
(async()=>{ const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await br.newPage({viewport:{width:1080,height:1920}}); p.on('pageerror',e=>console.log('PAGEERR',e.message));
 await p.goto('http://127.0.0.1:8765/bs.html'); await p.waitForFunction("window.ready===true",{timeout:180000});
 const res=await p.evaluate(F=>F.map(st=>window.renderBS(Object.assign({},st,{nr:1}))),F);
 res.forEach((r,i)=>fs.writeFileSync(`${out}/${String(F[i].f).padStart(4,'0')}.json`,r)); console.log('json',res.length); await br.close(); })();
