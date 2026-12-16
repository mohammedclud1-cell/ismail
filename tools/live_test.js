// فحص الموقع المنشور فعليًا: تحميل الصفحات دون أخطاء JavaScript أو ملفات مفقودة
const { chromium } = require('playwright');
const B = process.argv[2] || 'https://mohammedclud1-cell.github.io/ismail/';
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  for (const p of ['', 'diagnostic/', 'path1/', 'path2/', 'path3/', 'goal360/', 'goal/', 'markers/', 'assess/low.html', 'assess/mid.html', 'assess/high.html', 'assess/goal.html']) {
    const pg = await b.newPage(); const errs = [];
    pg.on('pageerror', e => errs.push(e.message)); pg.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
    await pg.goto(B + p, { waitUntil: 'networkidle', timeout: 60000 }).catch(e => errs.push(e.message));
    console.log((errs.length ? 'FAIL ' : 'OK   ') + (p || '/') + (errs.length ? ' ' + errs.join(' | ') : '')); await pg.close();
  }
  await b.close();
})();
