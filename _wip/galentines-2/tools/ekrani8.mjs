// Real screens for the listing pictures: a local service, one party made with the form, replies of invented guests.
//   node _wip/galentines-2/tools/ekrani8.mjs <out folder> <photo1,photo2,photo3>     (run from the repository root)
import path from 'node:path';import { spawn } from 'node:child_process';import { createRequire } from 'node:module';
const R=process.cwd(),{ startService, sleep }=await import(path.join(R,'service/test/helpers.mjs')),require=createRequire(import.meta.url);
let pw;try{pw=require('playwright')}catch(e){pw=require('/home/claude/.npm-global/lib/node_modules/playwright')}
const [out,ph]=process.argv.slice(2),DIR='/product/galentines-lipstick-1-2026-12-31/',P='http://127.0.0.1:8884';
const svc=await startService({port:8883,vars:{VERIFIER:'mock',STAGE:'shots'}}),child=spawn('node',[path.join(R,'service/tools/pages-server.mjs'),'--port=8884','--root='+R,'--keys='+svc.url],{stdio:'ignore'});await sleep(1500);
const b=await pw.chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
async function phone(){const c=await b.newContext({viewport:{width:390,height:812},deviceScaleFactor:2.5,isMobile:true,hasTouch:true,reducedMotion:'reduce'});await c.addInitScript(u=>{localStorage.setItem('wb.serviceUrl',u)},svc.url);const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.addInitScript(()=>{addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='::-webkit-scrollbar{display:none}';document.head.appendChild(s)})});return p}
const shot=async(p,n)=>{await sleep(500);await p.screenshot({path:`${out}/${n}.png`});console.log(n)},top=async(p,sel,dy=70)=>{await p.evaluate(([s,d])=>{const e=typeof s==='string'?document.querySelector(s):s;scrollTo(0,e.getBoundingClientRect().top+scrollY-d)},[sel,dy]);await sleep(300)};
const sec=async(p,i,dy=40)=>{await p.evaluate(([i,d])=>{const e=document.querySelectorAll('.plan .sec')[i];scrollTo(0,e.getBoundingClientRect().top+scrollY-d)},[i,dy]);await sleep(300)};
try{
 const h=await phone();await h.goto(P+DIR+'personalize-k4mx.html?new=1');await h.fill('#wb-order','1000000944');await h.click('#wb-gate button[type=submit]');await h.waitForSelector('.wedc-title');
 await h.fill('#gal-host','Emma');await h.fill('#gal-date','2027-02-13');await h.fill('#gal-time','19:00');await h.fill('#gal-place','Emma’s place');await h.fill('#gal-addr','48 Juniper Lane, Austin, TX');await h.fill('#gal-note','until we run out of songs');
 await h.evaluate(()=>scrollTo(0,0));await shot(h,'forma');await h.evaluate(()=>{const e=document.querySelector('#gal-host').closest('.wedc-step');scrollTo(0,e.getBoundingClientRect().top+scrollY-56)});await h.evaluate(()=>document.activeElement.blur());await shot(h,'forma2');
 await h.evaluate(()=>document.querySelectorAll('.wedc-step').forEach(d=>{d.open=true}));
 await h.fill('#gal-w0','Bubbly and tiny snacks');await h.fill('#gal-w1','Pasta night, no diets allowed');await h.fill('#gal-t1','20:00');await h.click('.wedc-add');await h.fill('#gal-w2','Karaoke until the neighbors complain');await h.fill('#gal-t2','21:30');await h.fill('#gal-wear','Something red, something pink, or anything leopard.');
 await h.setInputFiles('.booth input[type=file]',ph.split(','));await h.waitForSelector('.booth-ok');await h.evaluate(()=>{const e=document.querySelector('.booth').closest('.wedc-step');scrollTo(0,e.getBoundingClientRect().top+scrollY-56)});await h.evaluate(()=>document.activeElement.blur());await shot(h,'traka');
 await h.click('.wedc-bar .wedc-primary');await h.waitForSelector('.wedc-ok');for(const n of['Mia','Grace','Ava','Olivia']){await h.fill('#gal-name',n);await h.press('#gal-name','Enter')}
 const link=await h.getAttribute('.gal-names a','href'),list=await h.getAttribute('#gal-guests','href');await h.evaluate(()=>document.activeElement.blur());await top(h,'.wedc-links',60);await shot(h,'linkovi');
 const base=link.replace(/&to=.*/,'').replace(/^https?:\/\/[^/]+/,P);
 for(const [n,w,yes] of[['Ava','red velvet cupcakes',1],['Grace','the good playlist',1],['Mia','two bottles of prosecco',1],['Chloe','',0],['Olivia','tiramisu, obviously',1]]){const g=await phone();await g.goto(base+'&to='+n);await g.waitForSelector('.scene');await g.click('.scene');await g.waitForSelector('.next.in');await sleep(900);if(n==='Olivia'||n==='Ava')await shot(g,'ogledalo-'+n);
  if(n==='Olivia'){await sec(g,0);await shot(g,'kada');await sec(g,1);await shot(g,'gde');await sec(g,2);await shot(g,'plan');await sec(g,4,30);await g.click('.wbr-yes');await g.fill('.wbr-wish',w);await g.evaluate(()=>document.activeElement.blur());await sleep(900);await sec(g,4,30);await shot(g,'odgovor')}
  else{await g.click(yes?'.wbr-yes':'.wbr-no');if(w)await g.fill('.wbr-wish',w)}
  await g.click('.wbr-send');await g.waitForSelector('.thanks');await sleep(700);if(n==='Olivia'){await top(g,'.thanks',60);await shot(g,'hvala')}await g.context().close()}
 const l=await phone();await l.goto(list.replace(/^https?:\/\/[^/]+/,P));await l.waitForFunction(()=>/tiramisu/.test(document.body.innerText));await shot(l,'spisak');
 for(const n of['Charlotte','Isabella','Ruby']){const g=await phone();await g.goto(P+DIR+'#to='+n);await g.waitForSelector('.scene');await g.click('.scene');await g.waitForSelector('.next.in');await sleep(900);await shot(g,'ogledalo-'+n);await g.context().close()}
 {const g=await phone();await g.goto(base);await g.waitForSelector('.scene');await g.click('.scene');await g.waitForSelector('.next.in');await sleep(900);await shot(g,'ogledalo-grupa')}
}catch(e){console.log('ERR',String(e).slice(0,600))}
await b.close();child.kill();await svc.stop();process.exit(0);
