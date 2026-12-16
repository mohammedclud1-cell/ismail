// تسجيل شاشة حقيقي لنشاط الواقع المعزز (المهمة الأولى) باستخدام كاميرا محاكاة تعرض بطاقتي البالون وكرة الحديد
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../site'), Y4M = process.argv[2], OUTDIR = process.argv[3];
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8769, async () => {
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + Y4M, '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 540, height: 900 }, permissions: ['camera'], recordVideo: { dir: OUTDIR, size: { width: 540, height: 900 } } });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:8769/goal/'); await p.waitForTimeout(2500);
  await p.click('#startAR'); await p.waitForTimeout(1500);
  await p.click('#pm button >> nth=0'); await p.waitForTimeout(900);
  await p.click('#pv button >> nth=0'); await p.waitForTimeout(900);
  await p.click('#toObs');
  for (let i = 0; i < 90; i++) { await p.waitForTimeout(1000); if ((await p.evaluate(() => window.__goal.visible)).length >= 2) break; }
  await p.waitForTimeout(3500);
  await p.click('#toExp'); await p.waitForTimeout(1200);
  await p.selectOption('#rm', 'iron'); await p.waitForTimeout(700);
  await p.selectOption('#rv', 'balloon'); await p.waitForTimeout(700);
  await p.selectOption('#rs', 'n'); await p.waitForTimeout(700);
  await p.click('#chk'); await p.waitForTimeout(4000);
  const v = p.video(); await ctx.close(); console.log('video:', await v.path(), 'errors:', errs.length ? errs : 'none');
  await b.close(); srv.close();
});
