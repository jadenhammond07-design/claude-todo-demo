const { openBrowser, selectComposition, renderStill } = require('/tmp/claude-0/gw/engine/node_modules/@remotion/renderer');
const fr = JSON.parse(process.argv[2]);
(async () => { const serveUrl = '/tmp/claude-0/hxb'; const b = await openBrowser('chrome');
  const comp = await selectComposition({ serveUrl, id: 'HowTo', puppeteerInstance: b });
  for (const f of fr) await renderStill({ composition: comp, serveUrl, frame: f, output: `/tmp/claude-0/hx/th/f${f}.png`, puppeteerInstance: b, scale: 1 });
  await b.close({ silent: true }); console.log('done'); })().catch(e => { console.error(e.message); process.exit(1); });
