const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
for(const j of jobs){await p.setContent('<html dir="rtl"><body style="margin:0;background:#fff;font-family:Tajawal,sans-serif"><div id="w" style="display:inline-block;padding:4px">'+j.svg+'</div></body></html>');
await p.waitForTimeout(80);await (await p.$('#w')).screenshot({path:j.out});}await b.close();})();