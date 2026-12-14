const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const [a,b,step,out]=[parseFloat(process.argv[2]),parseFloat(process.argv[3]),parseFloat(process.argv[4]),process.argv[5]];
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080}});
 await p.goto('file://'+__dirname+'/toon.html');
 await p.addStyleTag({content:"@font-face{font-family:'Russo One';src:url('file:///root/.fonts/RussoOne.ttf')}"});
 await p.evaluate(e=>setEnv(e),JSON.parse(fs.readFileSync(__dirname+'/env.json')));
 await p.evaluate(()=>render(8.5)); await p.waitForTimeout(500);
 fs.mkdirSync(out,{recursive:true});
 let i=0;for(let t=a;t<b-1e-6;t+=step){await p.evaluate(t=>render(t),t);await p.screenshot({path:`${out}/${String(Math.round(t*60)).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});i++}
 await br.close();console.log(i);
})();
