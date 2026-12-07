const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  const names = process.argv.slice(2);
  for (const n of names) { const t = Date.now(); await p.goto('file:///tmp/claude-0/lp1/plates.html?plate=' + n); await p.waitForFunction(() => document.documentElement.dataset.ready === 'true', null, { timeout: 300000 });
    const url = await p.evaluate(() => document.getElementById('painting').toDataURL('image/png')); fs.writeFileSync('/tmp/claude-0/gw/engine/public/loop-ep1/' + n + '.png', Buffer.from(url.split(',')[1], 'base64')); console.log(n, ((Date.now() - t) / 1000).toFixed(1) + 's'); }
  await b.close(); })();
