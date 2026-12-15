const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--allow-file-access-from-files']});const p=await b.newPage();
await p.goto('file:///home/claude/vi/li/start.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.pdf({path:'/home/claude/vi/pkg/2-fajlovi-za-kupca/01-START-HERE-Black-Tie-Birthday-Dinner-Video-Invitation.pdf',width:'8.5in',height:'11in',printBackground:true});
await b.close();})();
