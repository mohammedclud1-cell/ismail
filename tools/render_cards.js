// يحوّل بطاقات SVG إلى PNG بخطوط عربية صحيحة عبر Chromium
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.resolve(__dirname, '../site/markers/cards');
  const fontsDir = path.resolve(__dirname, '../site/assets/fonts');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 600, height: 840 }, deviceScaleFactor: 1 });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    await p.setContent(`<html><head><style>
      @font-face{font-family:"Baloo Bhaijaan 2";src:url("file://${fontsDir}/baloo-bhaijaan2.woff2")}
      @font-face{font-family:"Tajawal";src:url("file://${fontsDir}/tajawal-700.woff2");font-weight:700}
      body{margin:0}</style></head><body>${svg}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.locator('svg').first().screenshot({ path: path.join(dir, f.replace('.svg', '.png')) });
    console.log('png', f);
  }
  await b.close();
})();
