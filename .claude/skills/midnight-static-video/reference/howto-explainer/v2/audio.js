const m=require('/tmp/claude-0/hx2/beats.js'); const fs=require('fs');
const src=fs.readFileSync('/tmp/claude-0/gw/engine/src/long/HxBeats.ts','utf8'); const body=src.slice(src.indexOf('function build'));
const A=(s,p,n)=>m.W(s,p,n||0)-0.15; const ev=[]; const add=(t,sfx,db)=>ev.push({t:+Math.max(0,t).toFixed(3),sfx,db});
const re=(name)=>new RegExp(name+'\\(c, t, A\\((\\d+), "([^"]+)"(?:, (\\d))?\\)','g');
let k=0,x; for (const n of ['pill','card','plateCard','chan','badge','sticky','descBanner']) { const r=re(n); while((x=r.exec(body))) { k++; add(A(+x[1],x[2],+(x[3]||0)), ['popin','popin2','bloop','pop'][k%4], n==='badge'||n==='descBanner'||n==='sticky'?-6:-10); } }
const rt=/term\(c, t, A\((\d+), "([^"]+)"\)(?: \+ [\d.]+)?, A\((\d+), "([^"]+)"(?:, (\d))?\)/g;
while((x=rt.exec(body))) { const a=A(+x[1],x[2]), b=A(+x[3],x[4],+(x[5]||0)); for(let t=a;t<b-0.5;t+=1.45) add(t,'typerun',-16); }
// promptBeat terminals
const rp=/promptBeat\((\d+), "([^"]+)", "([^"]+)", "([^"]+)"/g; while((x=rp.exec(body))) { const s=+x[1]; add(A(s,x[2]),'stamp',-8); const a=A(s,x[3]), b=A(s,x[4]); for(let t=a;t<b;t+=1.45) add(t,'typerun',-16); }
for (const n of ['likeBtn','subBtn']) { const r=re(n); while((x=r.exec(body))) { const a=A(+x[1],x[2],+(x[3]||0)); add(a,'popin',-8); add(a+0.85,'click',-2); } }
{ const r=re('stat'); while((x=r.exec(body))) { const a=A(+x[1],x[2]); add(a-0.9,'riser',-11); add(a+1.6,'ding',-9); } }
// word slams = punchy impact
{ const r=/slam\(A\((\d+), "([^"]+)"(?:, (\d))?\)/g; while((x=r.exec(body))) add(A(+x[1],x[2],+(x[3]||0))+0.12,'impact',-9); }
// whip transitions on every cut
m.IMP.forEach((b,i)=>{ if(i && b.cut) add(b.s-0.12,'whoosh',-11); });
// step intros: riser in, boom on the STEP slam
const TL=require('/tmp/claude-0/hx2/v/timeline.json').timeline; const S0=s=>TL.find(q=>q.sec===s).start;
for (const s of [3,4,5,6,7,8,9,11]) { add(S0(s)-0.9,'riser2',-12); add(S0(s)+0.45,'boom',-9); }
add(S0(10)+0.45,'boom',-8); add(S0(10)+0.5,'chime',-10);
// next-up teaser cards
{ const r=/nextUp\(A\((\d+), "([^"]+)"/g; while((x=r.exec(body))) { const a=A(+x[1],x[2]); add(a,'bigwhoosh',-10); add(a+0.25,'ding2',-12); } }
// hook: monster clip + growth
add(0.2,'drone',-11); add(0.4,'heartbeat',-9); add(A(0,'to millions')||1,'riser',-10);
// screenshot this
add(A(10,'Screenshot this')+0.3,'camclick',-2);
// reveal braam
const w=m.TL? null:null; const words=require('/tmp/claude-0/hx2/v/timeline.json').words.filter(q=>q.sec===7);
const ri=words.findIndex(q=>/reveal/i.test(q.w)); const hit=words[ri+1].s;
add(hit-0.05,'duuu',2); add(hit-0.05,'subdrop',-4); add(hit,'glitch3',-14);
add(A(7,'Footsteps')+0.1,'stairs',-6); add(A(7,'A phone buzzing')+0.1,'buzz',-6); add(A(7,'Rain on the bus'),'rainamb',-12);
ev.sort((a,b)=>a.t-b.t); const out=[]; for(const e of ev){ let p=null; for(let i=out.length-1;i>=0;i--) if(out[i].sfx!=='typerun'){p=out[i];break;} if(e.sfx!=='typerun'&&p&&e.t-p.t<0.18&&!['duuu','subdrop','glitch3','ding','click','camclick','boom','impact','stairs','buzz','rainamb','bigwhoosh','chime','stamp','ding2'].includes(e.sfx)) continue; out.push(e); }
fs.writeFileSync('/tmp/claude-0/hx2/sfx-events.json',JSON.stringify(out)); console.log(out.length,'events, hit',hit.toFixed(2));
const D=m.DUR, cues=[]; cues.push({s:0,e:S0(1),m:'eerie',db:-9});
for(let s=1;s<13;s++){ const a=S0(s), b=s<12?S0(s+1):D; if(s===7){ cues.push({s:a,e:hit-0.4,m:'pulse',db:-10}); cues.push({s:hit,e:hit+4,m:'dread',db:-6}); cues.push({s:hit+4,e:b,m:'pulse',db:-10}); continue;} cues.push({s:+a.toFixed(2),e:+b.toFixed(2),m:s===12?'warm':'pulse',db:s===12?-11:-10}); }
fs.writeFileSync('/tmp/claude-0/hx2/cues.json',JSON.stringify(cues)); console.log('dur',D);
