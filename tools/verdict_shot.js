// لقطات حقيقية: حكم تحقق الهدف وخطة الدعم في صفحة تقييم الهدف
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../site'), OUT = process.argv[2];
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8770, async () => {
  const b = await chromium.launch(); const errs = [];
  for (const [name, act, wrongFirst] of [['16_goal_support', 3, 3], ['17_goal_achieved', 5, 0]]) {
    const p = await b.newPage({ viewport: { width: 820, height: 1000 } }); p.on('pageerror', e => errs.push(e.message));
    await p.goto('http://localhost:8770/assess/goal.html');
    await p.evaluate(c => { const k = 'dana_matter_progress_v1'; const s = JSON.parse(localStorage.getItem(k) || '{}'); s.goal_activity = { correct: c, total: 5 }; localStorage.setItem(k, JSON.stringify(s)); }, act);
    await p.reload();
    const opts = await p.$$('#q .opt'); const texts = await Promise.all(opts.map(o => o.textContent()));
    const right = texts.findIndex(t => t.includes('قول سارة غير صحيح'));
    let clicked = 0;
    for (let i = 0; i < opts.length && clicked < wrongFirst; i++) if (i !== right) { await opts[i].click(); clicked++; await p.waitForTimeout(300); }
    await opts[right].click(); await p.waitForTimeout(800);
    console.log(name, '->', (await p.textContent('#result')).replace(/\s+/g, ' ').slice(0, 160));
    await p.screenshot({ path: OUT + '/' + name + '.png', fullPage: true }); await p.close();
  }
  console.log('errors:', errs.length ? errs : 'none'); await b.close(); srv.close();
});
