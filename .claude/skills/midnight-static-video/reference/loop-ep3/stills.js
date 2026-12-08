const { openBrowser, selectComposition, renderStill } = require('/tmp/claude-0/gw/engine/node_modules/@remotion/renderer');
const fr = require('/tmp/claude-0/lp3/frames.json'); const fs = require('fs');
(async () => { const serveUrl = '/tmp/claude-0/lp3b'; const b = await openBrowser('chrome');
  const comp = await selectComposition({ serveUrl, id: 'Loop3', puppeteerInstance: b });
  fs.mkdirSync('/tmp/claude-0/lp3/st', { recursive: true });
  for (let i = 0; i < fr.length; i++) { await renderStill({ composition: comp, serveUrl, frame: fr[i], output: `/tmp/claude-0/lp3/st/${String(i).padStart(3, '0')}.png`, puppeteerInstance: b, scale: 0.25 }); }
  await b.close({ silent: true }); console.log('done'); })().catch(e => { console.error(e.message); process.exit(1); });
