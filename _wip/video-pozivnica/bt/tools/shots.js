const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:2700,height:2025}});
for(const k of process.argv.slice(2)){await p.goto('file:///home/claude/vi/li/s'+k+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:'out/etsy-listing-'+k+'.jpg',type:'jpeg',quality:92});}
await b.close();})();
