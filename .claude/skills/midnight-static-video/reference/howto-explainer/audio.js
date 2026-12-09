const m=require('/tmp/claude-0/hx/beats.js'); const fs=require('fs');
const src=fs.readFileSync('/tmp/claude-0/gw/engine/src/long/HxBeats.ts','utf8'); const body=src.slice(src.indexOf('function build'));
const A=(s,p,n)=>m.W(s,p,n||0)-0.15; const ev=[]; const add=(t,sfx,db)=>ev.push({t:+Math.max(0,t).toFixed(3),sfx,db});
const sec0=s=>m.IMP.find(b=>b)&&0;
const re=(name)=>new RegExp(name+'\\(c, t, A\\((\\d+), "([^"]+)"(?:, (\\d))?\\)','g');
let k=0; for (const n of ['pill','card','plateCard','chan','badge','sticky','descBanner']) { let x; const r=re(n); while((x=r.exec(body))) { k++; add(A(+x[1],x[2],+(x[3]||0)), ['popin','popin2','bloop'][k%3], n==='badge'||n==='descBanner'?-6:-11); } }
let x; const rt=/term\(c, t, A\((\d+), "([^"]+)"\)(?: \+ [\d.]+)?, A\((\d+), "([^"]+)"(?:, (\d))?\)/g;
while((x=rt.exec(body))) { const a=A(+x[1],x[2]), b=A(+x[3],x[4],+(x[5]||0)); for(let t=a;t<b-0.5;t+=1.45) add(t,'typerun',-17); }
for (const n of ['likeBtn','subBtn']) { const r=re(n); while((x=r.exec(body))) { const a=A(+x[1],x[2],+(x[3]||0)); add(a,'popin',-8); add(a+0.85,'click',-2); } }
{ const r=re('stat'); while((x=r.exec(body))) { const a=A(+x[1],x[2]); add(a-0.9,'riser',-10); add(a+1.6,'ding',-9); } }
{ const r=/tick\(c, [^;]*?A\((\d+), "([^"]+)"\)( \+ [\d.]+)?/g; while((x=r.exec(body))) { add(A(+x[1],x[2])+(parseFloat((x[3]||'').replace('+',''))||0)+0.3,'click',-12); } }
// cuts
const starts=m.IMP.map(b=>b.s); m.IMP.forEach((b,i)=>{ if(i && b.cut) add(b.s-0.1,'whoosh',-12); });
// step intros (text STEP n): boom softly at section start for 3..10
const TL=require('/tmp/claude-0/hx/v/timeline.json').timeline; TL.forEach(s=>{ if(s.sec>=3&&s.sec<=10){ add(s.start-0.6,'revwhoosh',-8); add(s.start-0.2,'boom',-12);} });
// hook: monster clip
add(0.2,'drone',-10); add(0.5,'heartbeat',-8);
// reveal braam
const hit=m.W(7,'one deep hit'); add(hit+0.9,'duuu',2); add(hit+0.9,'subdrop',-4); add(hit+0.95,'glitch3',-12);
// sound step examples
add(A(7,'Footsteps')+0.1,'stairs',-6); add(A(7,'A phone buzzing')+0.1,'buzz',-6); add(A(7,'Rain on the bus'),'rainamb',-10);
// chipmunk / fake waves
add(A(4,'What if')+0.1,'ding',-8);
ev.sort((a,b)=>a.t-b.t); const out=[]; for(const e of ev){ const p=out.findLast?.(o=>o.sfx!=='typerun'); if(e.sfx!=='typerun'&&p&&e.t-p.t<0.2&&!['duuu','subdrop','glitch3','ding','click'].includes(e.sfx)) continue; out.push(e); }
fs.writeFileSync('/tmp/claude-0/hx/sfx-events.json',JSON.stringify(out)); console.log(out.length,'events');
// music: soft warm/pulse bed, eerie for hook + reveal
const D=m.DUR, cues=[]; const sec=s=>TL.find(x=>x.sec===s).start;
cues.push({s:0,e:sec(1),m:'eerie',db:-9});
const ms=['pulse','warm','pulse','warm','pulse','warm','pulse','warm','pulse','warm','warm'];
for(let s=1;s<12;s++){ const a=sec(s), b=s<11?sec(s+1):D; if(s===7){ cues.push({s:a,e:hit-0.3,m:'pulse',db:-11}); cues.push({s:hit+0.9,e:hit+5,m:'dread',db:-6}); cues.push({s:hit+5,e:b,m:'warm',db:-11}); continue;} cues.push({s:+a.toFixed(2),e:+b.toFixed(2),m:ms[s-1],db:-11}); }
fs.writeFileSync('/tmp/claude-0/hx/cues.json',JSON.stringify(cues)); console.log('dur',D);
