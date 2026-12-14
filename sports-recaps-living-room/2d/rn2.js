const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const [a,b,step,out,face]=[parseFloat(process.argv[2]),parseFloat(process.argv[3]),parseFloat(process.argv[4]),process.argv[5],process.argv[6]];
 const W=face?2752:1920;
 const br=await chromium.launch();const p=await br.newPage({viewport:{width:W,height:1080}});
 await p.goto('file://'+__dirname+'/toon.html');
 await p.addStyleTag({content:"@font-face{font-family:'Russo One';src:url('file:///root/.fonts/RussoOne.ttf')}"});
 await p.evaluate(e=>setEnv(e),JSON.parse(fs.readFileSync(__dirname+'/env.json')));
 await p.evaluate(()=>render(9.0)); await p.waitForTimeout(500);
 fs.mkdirSync(out,{recursive:true});
 for(let i=Math.round(a*60);i<Math.round(b*60);i+=Math.round(step*60)){const t=i/60;
  if(face) await p.evaluate(([t,f])=>renderFace(t,f),[t,face]); else await p.evaluate(t=>render(t),t);
  await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
 await br.close();
})();
