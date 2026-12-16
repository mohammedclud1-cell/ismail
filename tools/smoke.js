const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../site'), OUT = process.argv[2];
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8766, async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const pages = ['', 'diagnostic/', 'path1/', 'path2/', 'path3/', 'goal360/', 'goal/', 'markers/', 'assess/low.html', 'assess/mid.html', 'assess/high.html', 'assess/goal.html'];
  for (const vp of [{ n: 'desk', w: 1280, h: 800 }, { n: 'phone', w: 390, h: 844 }]) {
    for (const pg of pages) {
      const p = await b.newPage({ viewport: { width: vp.w, height: vp.h } });
      const errs = [];
      p.on('pageerror', e => errs.push('pageerror: ' + e.message));
      p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
      p.on('requestfailed', r => errs.push('failed: ' + r.url()));
      p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
      await p.goto('http://localhost:8766/' + pg, { waitUntil: 'load' });
      await p.waitForTimeout(pg.startsWith('path3') ? 2500 : 600);
      const name = (pg || 'home').replace(/[\/\.]/g, '_');
      await p.screenshot({ path: `${OUT}/${vp.n}_${name}.png` });
      console.log(vp.n, pg || 'home', errs.length ? errs.join(' | ') : 'OK');
      await p.close();
    }
  }
  await b.close(); srv.close();
});
