const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const d = '/home/user/TCIT419_Dana_Matter/site/assets/img/'; const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
 for (const f of fs.readdirSync(d).filter(f => f.endsWith('.html'))) { await p.goto('file://' + d + f); await p.waitForTimeout(200); await p.locator('svg').screenshot({ path: d + f.replace('.html', '.png') }); fs.unlinkSync(d + f); }
 await b.close(); console.log(fs.readdirSync(d)); })();
