const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});await p.goto('file://'+process.cwd()+'/scene.html');await p.waitForTimeout(500);
for(let i=0;i<126;i++){await p.evaluate(n=>window.draw(n),i);await p.screenshot({path:`f/${String(i).padStart(4,'0')}.png`});}await b.close();})();
