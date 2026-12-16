const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../site'), Y4M = process.argv[2], OUT = process.argv[3];
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8767, async () => {
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + Y4M, '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 640, height: 800 }, permissions: ['camera'] });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:8767/goal/');
  await p.click('#startAR');
  // المهمة 1: بالون مقابل كرة حديد — نتوقع ثم ننتقل للملاحظة
  await p.click('#pm button >> nth=0'); await p.click('#pv button >> nth=0'); await p.click('#toObs');
  let seen = [];
  for (let i = 0; i < 90; i++) { await p.waitForTimeout(1000); seen = await p.evaluate(() => window.__goal.visible); if (seen.length >= 2) break; }
  console.log('visible targets:', seen, 'step:', await p.evaluate(() => window.__goal.step));
  await p.waitForTimeout(1500);
  await p.screenshot({ path: OUT });
  console.log('errors:', errs.length ? errs : 'none');
  await b.close(); srv.close();
});
