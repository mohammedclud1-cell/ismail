const { chromium } = require('playwright'); const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../site'), O=path.resolve(__dirname,'../docs/screens');
const T={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.png':'image/png','.woff2':'font/woff2'};
http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return;}r.writeHead(200,{'Content-Type':T[path.extname(f)]||''});r.end(d);});}).listen(8770,async()=>{
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}); const U='http://localhost:8770/';
 const errs=[]; const pg=async()=>{const p=await b.newPage({viewport:{width:1280,height:900}}); p.on('pageerror',e=>errs.push(e.message)); return p;};
 // ---- path1
 let p=await pg(); await p.goto(U+'path1/');
 for(const k of [0,1,2,3,4]){ await p.click(`button.it[data-i="${k}"]`); await p.waitForTimeout(k<4?1500:300); if(k===1) await p.screenshot({path:O+'/04_path1.png'}); }
 await p.click('#nextSt');
 const S2={'لؤلؤة':'soft','حجر مرجان':'rough','ريشة نورس':'soft','حبل الغوّاص':'rough','باطن المحارة':'soft','خشب السفينة':'rough'};
 for(let i=0;i<6;i++){ const btn=p.locator('#tray .it:not([disabled])').first(); const t=await btn.textContent(); const k=Object.keys(S2).find(x=>t.includes(x)); await btn.click(); await p.click(`.bin[data-b="${S2[k]}"]`); }
 await p.click('#nextSt');
 await p.click('#put'); await p.click('#ch .opt[data-w="b"]'); await p.waitForTimeout(2600); await p.click('#put'); await p.click('#ch .opt[data-w="b"]'); await p.click('#nextSt');
 await p.click('#pour'); await p.waitForTimeout(1400); await p.click('#ch .opt[data-w="jar"]'); await p.click('#nextSt');
 console.log('path1 end visible:', await p.isVisible('#end'), 'pearls:', await p.locator('.pearl.on').count()); await p.close();
 // ---- path2
 p=await pg(); await p.goto(U+'path2/');
 const addW=async ws=>{for(const w of ws) await p.click(`.weights .wt[data-w="${w}"]`);};
 await addW([5,1,1]); await p.fill('#val','7'); await p.click('#check'); await p.screenshot({path:O+'/05_path2.png'}); await p.waitForTimeout(2500);
 await addW([10,5]); await p.fill('#val','2'); await p.click('#check');
 console.log('path2 wrong-count fb:', (await p.textContent('#fb')).slice(0,60));
 await p.fill('#val','15'); await p.click('#check'); await p.waitForTimeout(2500);
 await addW([10,1,1]); await p.fill('#val','12'); await p.click('#check'); await p.waitForTimeout(2600);
 await p.click('.match [data-i="0"]'); await p.screenshot({path:O+'/05b_path2_balance.png'}); await p.click('#nextSt');
 for(const v of [70,35]){ await p.fill('#val',String(v)); await p.click('#check'); await p.waitForTimeout(2200);}
 const pb=p.locator('#pour'); const bx=await pb.boundingBox(); await p.mouse.move(bx.x+10,bx.y+10); await p.mouse.down(); await p.waitForTimeout(45*110+60); await p.mouse.up();
 let lvlTxt=await p.evaluate(()=>document.querySelector('#c1 .wl').getAttribute('y'));
 const lvl=Math.round((260-parseFloat(lvlTxt))/220*100); console.log('poured level',lvl);
 for(let i=lvl;i>45;i--) await p.click('#spill');
 if(lvl<45){ for(let i=lvl;i<45;i++){ await p.mouse.move(bx.x+10,bx.y+10); await p.mouse.down(); await p.waitForTimeout(60); await p.mouse.up(); } }
 await p.screenshot({path:O+'/05c_path2_cylinder.png'});
 await p.fill('#val','45'); await p.click('#check'); console.log('cyl fb:', (await p.textContent('#fb')).slice(0,50));
 if(await p.isVisible('#nextSt')){ await p.click('#nextSt');
  for(let i=0;i<4;i++) await p.selectOption(`.tool[data-i="${i}"]`,'0');
  await p.click('#check'); await p.screenshot({path:O+'/05d_path2_capacity.png'}); await p.click('#nextSt'); }
 console.log('path2 end visible:', await p.isVisible('#end'), 'badges:', await p.locator('.badge.on').count()); await p.close();
 // ---- goal360
 p=await pg(); await p.goto(U+'goal360/'); await p.waitForTimeout(2500); await p.click('#go');
 for(const id of ['balloon','sponge','stone','iron']) { await p.evaluate(id=>document.querySelector(`.obj[data-id="${id}"]`).emit('click'),id); await p.waitForTimeout(200); }
 await p.waitForTimeout(800); await p.screenshot({path:O+'/22_goal360.png'});
 await p.click('#toPred'); await p.click('#save'); console.log('360 empty fb:', (await p.textContent('#fb')).slice(0,30));
 const n=await p.locator('table.pred select').count();
 for(let i=0;i<n;i++){ const s=p.locator('table.pred select').nth(i); const v=await s.locator('option').nth(1).getAttribute('value'); await s.selectOption(v); }
 await p.screenshot({path:O+'/23_goal360_pred.png'}); await p.click('#save');
 console.log('360 saved:', JSON.stringify(await p.evaluate(()=>DANA.store.get().goal360_pred)).slice(0,80), '| panel:', await p.textContent('#ptitle'));
 await p.goto(U+'goal/'); await p.waitForTimeout(1500); await p.click('#noCam'); await p.waitForTimeout(400); await p.screenshot({path:O+'/24_goal_prefilled.png'});
 console.log('goal prefilled:', await p.evaluate(()=>document.body.innerText.includes('توقعك من دكان الطوّاش')));
 await p.close();
 // ---- path3
 p=await pg(); await p.goto(U+'path3/'); await p.waitForTimeout(2500); await p.click('#go');
 const emit=async id=>p.evaluate(id=>document.getElementById(id).emit('click'),id);
 await emit('stone1'); await p.click('#pbody .opt[data-p="up"]'); await p.waitForTimeout(1800); await p.click('#s1b .opt[data-v="30"]');
 for(const [id,f] of [['o_wood','1'],['o_stone','0'],['o_cork','1'],['o_iron','0']]){ await emit(id); await p.click(`#pbody .opt[data-p="${f}"]`); await p.waitForTimeout(1100);}
 for(const id of ['k_wood','k_stone','k_iron']) await emit(id);
 await p.click('#pbody .opt[data-a="1"]');
 console.log('challenge visible:', await p.evaluate(()=>document.getElementById('st4').getAttribute('visible')));
 await emit('w_stone'); await p.waitForTimeout(800);
 console.log('path3 chips on:', await p.locator('.chip.on').count(), '| panel:', (await p.textContent('#ptitle')));
 await p.screenshot({path:O+'/07b_path3_done.png'}); await p.close();
 console.log('errors:', errs.length?errs:'none'); await b.close(); process.exit(0);
});
