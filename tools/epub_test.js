const { chromium } = require('playwright');
const T = 'file:///home/user/TCIT419_Dana_Matter/dist/_epub/OEBPS/text/', O = process.argv[2];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 800, height: 1000 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(T + '07_diagnostic.xhtml');
  await p.click('#quiz .qbtn');
  for (let i = 0; i < 20; i++) {
    const c = await p.evaluate(i => window.BOOK_DATA.questions[i].correct, i);
    const pick = i < 16 ? c : (c + 1) % 4; // 16 صحيحة => 80
    await p.click(`#quiz .opt >> nth=${pick}`);
    await p.click('#quiz .qbtn >> nth=1');
  }
  console.log('result:', (await p.textContent('#quiz h2')), '|', (await p.textContent('#quiz a.btn')), '|', await p.getAttribute('#quiz a.btn', 'href'));
  await p.screenshot({ path: O + '/epub_diag.png' });
  await p.goto(T + '12_path_mid.xhtml');
  await p.click('.assess .opt >> nth=0'); await p.click('.assess .opt >> nth=2');
  console.log('assess fb:', (await p.textContent('.assess .fbx')).slice(0, 120));
  // كل الروابط الداخلية تشير إلى ملفات موجودة
  const fs = require('fs'); const files = fs.readdirSync('/home/user/TCIT419_Dana_Matter/dist/_epub/OEBPS/text'); let bad = [];
  for (const f of files) { await p.goto(T + f); const hs = await p.$$eval('a[href]', as => as.map(a => a.getAttribute('href')).filter(h => !/^https?:/.test(h)));
    hs.forEach(h => { if (!files.includes(h.split('#')[0])) bad.push(f + ' -> ' + h); }); await p.screenshot({ path: `${O}/epub_${f.replace('.xhtml', '')}.png` }); }
  console.log('broken internal links:', bad.length ? bad : 'none');
  await p.goto(T + '16_webar.xhtml'); console.log('video duration:', await p.$eval('video', v => new Promise(r => v.readyState >= 1 ? r(v.duration) : v.onloadedmetadata = () => r(v.duration))));
  console.log('errors:', errs.length ? errs : 'none'); await b.close();
})();
