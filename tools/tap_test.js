// اختبار لمس حقيقي على الجوال (محاكاة iPhone 13): يدير الكاميرا إلى كل جسم في دكان الطوّاش 360° ويلمس لوحته
const {chromium, devices}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13']});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+require('path').resolve(__dirname,'../site')+'/goal360/index.html');await p.waitForTimeout(4000);
await p.tap('#go');await p.waitForTimeout(1000);
const vp=p.viewportSize();
for (const yaw of [0,-90,180,90]) {
  await p.evaluate(y=>{const cam=document.querySelector('[camera]');const lc=cam.components['look-controls'];lc.yawObject.rotation.y=y*Math.PI/180;lc.pitchObject.rotation.x=0;},yaw);
  await p.waitForTimeout(500);
  // tap the label (always large) at ~38% height
  await p.touchscreen.tap(vp.width/2, vp.height*0.38); await p.waitForTimeout(700);
  console.log(yaw, await p.textContent('#ptitle'));
}
console.log('chips on:', await p.$$eval('.chip.on', e=>e.length));
await p.screenshot({path:require('path').join(__dirname,'../docs/screens/24b_360_tap_phone.png')});
await b.close();})();
