const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8765, async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  p.on('console', m => console.log('page:', m.text()));
  await p.goto('http://localhost:8765/tools/mindc/compile.html'); await p.waitForFunction(() => window.ready);
  const cards = fs.readdirSync(path.join(root, 'site/markers/cards')).filter(f => f.endsWith('.png')).sort();
  console.log('compiling', cards);
  const b64 = await p.evaluate(u => compileTargets(u), cards.map(c => '/site/markers/cards/' + c));
  fs.writeFileSync(path.join(root, 'site/goal/targets.mind'), Buffer.from(b64, 'base64'));
  console.log('targets.mind bytes', fs.statSync(path.join(root, 'site/goal/targets.mind')).size);
  await b.close(); srv.close();
});
