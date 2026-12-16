// لقطات حقيقية لصفحات الكتاب المستخرجة (dist/_epub) في Chromium
const { chromium } = require('playwright'); const path = require('path');
const T = path.resolve(__dirname, '../dist/_epub/OEBPS/text'), O = path.resolve(__dirname, '../docs/screens');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 800, height: 1000 } });
  for (const [f, out, scroll] of [['12_path_mid.xhtml', '12_epub_path_mid.png', 0], ['15_goal.xhtml', '13_epub_goal.png', 0], ['10_routing.xhtml', '14_epub_routing.png', 0], ['17_final_assess.xhtml', '18_epub_final.png', 0], ['09_skills.xhtml', '25_epub_diag_tpack.png', 1]]) {
    await p.goto('file://' + T + '/' + f); await p.waitForTimeout(600);
    if (scroll) await p.evaluate(() => { const h = [...document.querySelectorAll('h2')].find(x => x.textContent.includes('TPACK')); if (h) h.scrollIntoView(); });
    await p.screenshot({ path: O + '/' + out }); console.log('shot', out);
  }
  await b.close();
})();
