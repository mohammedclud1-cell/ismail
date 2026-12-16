const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../site'), O = path.resolve(__dirname, '../docs/screens');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2' };
http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || '' }); r.end(d); }); }).listen(8768, async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } }); const U = 'http://localhost:8768/';
  // نتيجة الاختبار التشخيصي
  await p.goto(U + 'diagnostic/'); await p.click('#start');
  const qs = await p.evaluate(() => DANA_DATA.questions.map(q => q.correct));
  for (let i = 0; i < 20; i++) { await p.click(`#opts .opt >> nth=${i < 11 ? qs[i] : (qs[i] + 1) % 4}`); await p.click('#next'); }
  await p.waitForTimeout(500); await p.screenshot({ path: O + '/03_diagnostic_result.png' });
  // المسار الثالث داخل البيئة
  await p.goto(U + 'path3/'); await p.waitForTimeout(2500); await p.click('#go'); await p.waitForTimeout(2000);
  await p.screenshot({ path: O + '/07_path3_vr.png' });
  // المسار الأول: محطة الفرز
  await p.goto(U + 'path1/'); for (const k of [0,1,2,3,4]) await p.click(`.it >> nth=${k}`); await p.click('#nextSt'); await p.waitForTimeout(300);
  await p.screenshot({ path: O + '/04b_path1_sort.png' });
  await b.close(); process.exit(0);
});
