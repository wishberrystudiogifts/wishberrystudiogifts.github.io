/* The hostess's page (31 Dec 2026): personalize-….html after the order number, and edit.html#s=<party>&k=<her key>. The party is kept by the service
   (service/src/site.js, README §18): the guests' link stays the same after every change. The three photos are made into ONE strip in her browser
   (booth.js) and only that strip is sent. The guests' names are never sent: each one stands only in that guest's own link and in this browser.
   Kept: host time place addr note wear · plan [{t, what}] · off { plan wear bring madeBy } true = off. The date is the service's own "date". */
(function(){'use strict';
var KEY='galentines-2',ID='[A-Za-z0-9_-]{22}',DAY=/^\d{4}-\d{2}-\d{2}$/,IDEAS=['Bubbly and snacks','Pasta night','Cocktails','Cake','Movie and pajamas','Karaoke','Gift swap'],F={},E,root,dirty,busy,ready,tmr;
var KEEP=function(){return window.WBRsvp?WBRsvp.keepDays:60};
function el(t,c,x,p){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;if(p)p.appendChild(e);return e}
function btn(c,t,p,f){var b=el('button',c,t,p);b.type='button';if(f)b.addEventListener('click',f);return b}
function clear(e){while(e.firstChild)e.removeChild(e.firstChild);return e}
function out(a,u){a.href=u;a.target='_blank';a.rel='noopener';return a}
function str(v){return typeof v==='string'?v:''}
function store(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'null');if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(v))}catch(e){}return null}
function api(m,path,body){var o={method:m,mode:'cors',cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'};if(body instanceof Blob){o.headers={'Content-Type':'image/jpeg'};o.body=body}else if(body){o.headers={'Content-Type':'text/plain;charset=UTF-8'};o.body=JSON.stringify(body)}
 return fetch(ProductLink.serviceUrl()+path,o).then(function(r){return r.json().then(function(b){return{s:r.status,b:b||{}}},function(){return{s:r.status,b:{}}})},function(){return{s:0,b:{}}})}
function folder(){return location.origin+'/'+String(WB_CONFIG.products[KEY].folder).replace(/^\/+|\/+$/g,'')+'/'}
function guestUrl(n){return folder()+'#w='+E.site+(n?'&to='+encodeURIComponent(n):'')}
function editUrl(){return folder()+'edit.html#s='+E.site+'&k='+E.edit}
function smooth(){return matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}
function message(t,lines,again){document.title=t;document.documentElement.className='wb-plain';clear(document.body).className='wb-page';var m=el('main','wb-card',null,document.body);el('h1',null,t,m);lines.forEach(function(x){el('p',null,x,m)});if(again)btn('wb-btn wb-primary wb-wide','Try again',m,function(){location.reload()})}
var HELP='Need help? Message us on Etsy. We reply within 24 hours.';

window.GalMaker={
 buyer:function(session){if(!session||session.mode!=='hash')return message('Open your page with your order number',['This page needs your personal link. '+HELP]);start({hash:session.hash})},
 edit:function(){window.addEventListener('hashchange',function(){location.reload()});if(window.top!==window.self)return message('Open this page in its own tab',['For your safety, your edit page does not open inside another website.']);
  var m=new RegExp('#s=('+ID+')&k=('+ID+')(?![A-Za-z0-9_-])').exec('#'+location.hash.replace(/^#/,''));if(!m)return message('This link isn’t complete',['Open your edit link exactly as you saved it, the whole link.','Lost it? While your personal link from Etsy is open, that page always brings you back here.',HELP]);start({site:m[1],edit:m[2]})}};

function start(e){E=e;document.body.classList.add('wedc-body');root=el('div','wedc',null,document.body);el('p','wedc-loading','Opening your page…',root);
 (E.site?api('POST','/api/site/mine',{site:E.site,edit:E.edit}):api('POST','/api/site',{hash:E.hash})).then(function(r){var b=r.b;
  if(r.s===200&&b.ok){take(b);return photoBack().then(function(){form()})}
  if(E.hash&&r.s===400&&b.error==='bad_date'){E.d=hold({});E.date='2027-02-13';E.v=null;E.strip='';return form()}   /* no party yet */
  if(r.s===404)return message('We can’t open this page',['The link may be incomplete, or your page has already closed. It closes '+KEEP()+' days after the party.',HELP]);
  if(r.s===410)return message(b.error==='closed'?'This party page has closed':'Your personal link has expired',[b.error==='closed'?'The page and its guest list are deleted '+KEEP()+' days after the party.':'Your party page itself keeps working: open it with the edit link you saved.',HELP]);
  if(r.s===429)return message('Please try again a little later',['This page was opened many times from your internet connection in the last hour. Nothing is lost.'],1);
  message('We couldn’t open your page',['Please check your internet connection and try again.'],1)})}
function hold(d){d=JSON.parse(JSON.stringify(d||{}));d.plan=(Array.isArray(d.plan)?d.plan:[]).filter(function(x){return x&&typeof x==='object'}).map(function(x){return{t:str(x.t),what:str(x.what)}});d.off=d.off&&typeof d.off==='object'?d.off:{};return d}
function take(b){if(b.site)E.site=b.site;if(b.edit)E.edit=b.edit;E.v=b.v;E.event=b.event;E.key=b.key;E.date=b.date;E.photoV=b.photo?b.photoV:'';E.d=hold(b.data)}
/* the strip that is already saved, so one photo of it can be changed */
function photoBack(){E.saved=null;if(!E.photoV)return Promise.resolve();return fetch(ProductLink.serviceUrl()+'/api/site/'+E.site+'/photo?v='+E.photoV,{credentials:'omit',referrerPolicy:'no-referrer'}).then(function(r){return r.ok?r.blob():null}).then(function(b){if(b)E.saved=b},function(){})}
function draftKey(){return'galDraft-'+(E.site||KEY)}

function form(note){var dr=store(draftKey()),d,g,n=0;dirty=false;E.changedPhoto=false;
 if(dr&&dr.d&&dr.v===E.v){E.d=hold(dr.d);E.date=str(dr.date);dirty=true}else if(dr)store(draftKey(),null);d=E.d;if(!E.site&&!dirty){d.time='19:00';d.plan=[{t:'19:00',what:''},{t:'',what:''}]}
 clear(root);F={};ready=false;document.title=E.site?'Edit your Galentine’s party':'Make your Galentine’s invitation';
 el('div','wedc-top','Galentine’s party',root);el('h1','wedc-title',E.site?'Your party page':'Make your invitation',root);el('p','wedc-lead',E.site?'Change anything, any time. The links you sent stay the same.':'Fill in the form, add three photos, and send each guest a link with her own name.',root);
 F.note=el('p','wedc-note',note||'',root);F.note.hidden=!note;F.note.setAttribute('role','status');
 if(dirty&&E.site){F.note.textContent='We kept the changes you hadn’t saved yet. ';F.note.hidden=false;btn('wedc-link','Discard them',F.note,function(){store(draftKey(),null);reload()})}
 var grid=el('div','wedc-grid',null,root),pv=F.pv=el('section','wedc-pv',null,grid);pv.setAttribute('aria-label','Preview');var box=el('div','wedc-phone',null,pv),fr=F.frame=el('iframe',null,null,box);fr.title='What your guests see';fr.src=folder()+'index.html?preview=1';
 btn('wedc-tapover',null,box,function(){full(true)}).setAttribute('aria-label','See the whole page');btn('wedc-btn wedc-small','▶ Watch the lipstick write',el('div','wedc-pvbtns',null,pv),function(){full(true);tell({play:1})});btn('wedc-btn wedc-back','← Back to the form',pv,function(){full(false)});
 var col=F.col=el('form','wedc-form',null,grid);col.noValidate=true;col.addEventListener('submit',function(e){e.preventDefault();save()});
 function group(t,at,open){var s=el('details','wedc-step',null,col);s.open=!!open;var h=el('summary','wedc-sum',null,s);el('span','wedc-num',String(++n),h);el('h2','wedc-h',t,h);var b=el('div','wedc-in',null,s);s.addEventListener('focusin',function(){if(F.at!==at){F.at=at;tell({show:at})}});return b}
 function two(p,a,b){var t=el('div','wedc-two',null,p);a(el('div',null,null,t));b(el('div',null,null,t))}
 g=group('The party','.scene',1);
 field(g,d,'host','Your name',{max:30,ph:'Emma'});
 two(g,function(a){field(a,E,'date','Date',{type:'date'})},function(a){field(a,d,'time','Starts at',{type:'time'})});
 field(g,d,'place','Where',{max:60,ph:'Emma’s place'});field(g,d,'addr','Address',{opt:1,max:140,ph:'48 Juniper Lane, Austin, TX',help:'Guests get a button that opens it in their maps.'});
 field(g,d,'note','How long it goes on',{opt:1,max:60,ph:'until we run out of songs',help:'It stands after the time: “from 7 pm, until we run out of songs”.'});
 g=group('Your photo strip','.scene',1);el('p','wedc-help','It lands on the mirror after her name. Leave it out and the date is written bigger instead.',g);
 F.booth=Booth(g,{onchange:function(){E.changedPhoto=true;dirty=true;bar();strip()}});
 el('p','wedc-help','Your three photos stay on this device. Only the finished strip is saved, and everyone with your party link can see it.',g);
 g=group('The evening','.plan');sw(g,'plan','Show the plan');F.plan=el('div',null,null,g);plan();
 field(g,d,'wear','What to wear',{opt:1,max:120,ph:'Something red, something pink, or anything leopard.'});
 g=group('Replies','.reply');el('p','wedc-help','Guests reply right on the page and you see every reply in your private list.',g);sw(g,'bring','Ask each guest what she is bringing');sw(g,'madeBy','Show a small “Wishberry Studio made this” line after a guest replies');
 F.err=el('p','wedc-err wedc-saveerr',null,col);F.err.hidden=true;F.err.setAttribute('role','alert');F.links=el('section','wedc-links',null,col);F.links.hidden=true;
 var lg=el('p','wedc-help',null,col);lg.appendChild(document.createTextNode('What you write here and your photo strip are kept by our small service so that your links can stay the same. They are deleted '+KEEP()+' days after the party. '));out(el('a',null,'Terms and privacy',lg),'/shared/terms.html');
 var br=el('div','wedc-bar',null,root);F.state=el('span','wedc-state',null,br);F.state.setAttribute('role','status');btn('wedc-btn wedc-see','Preview',br,function(){full(true)});F.save=btn('wedc-btn wedc-primary','',br,save);
 bar();(E.saved?F.booth.load(E.saved).catch(function(){}):Promise.resolve()).then(strip);if(E.site)links()}

function field(p,o,k,label,c){var w=el('div','wedc-field',null,p),id='gal-'+k,l=el('label','wedc-label',label,w),i=el('input','wedc-input',null,w);l.htmlFor=i.id=id;if(c.opt){l.appendChild(document.createTextNode(' '));el('span','wedc-opt','(optional)',l)}
 i.type=c.type||'text';if(c.max)i.maxLength=c.max;if(c.ph)i.placeholder=c.ph;i.autocomplete='off';i.value=str(o[k]);var er=el('p','wedc-err',null,w);er.id=id+'-err';er.hidden=true;i.setAttribute('aria-describedby',er.id);if(c.help)el('p','wedc-help',c.help,w);i.addEventListener('input',function(){o[k]=i.value;er.hidden=true;changed()});return i}
function sw(p,k,t){var l=el('label','wedc-sw',null,p),c=el('input',null,null,l);c.type='checkbox';c.checked=!E.d.off[k];c.id='gal-off-'+k;el('span',null,t,l);c.addEventListener('change',function(){if(c.checked)delete E.d.off[k];else E.d.off[k]=true;changed()})}
function plan(){var b=clear(F.plan),a=E.d.plan;a.forEach(function(r,i){var q=el('div','wedc-prow',null,b),t=el('div','wedc-field wedc-ptime',null,q),l=el('label','wedc-label','Time',t),x=el('input','wedc-input',null,t);x.type='time';x.value=r.t;l.htmlFor=x.id='gal-t'+i;x.addEventListener('input',function(){r.t=x.value;changed()});
  var w=el('div','wedc-field',null,q),m=el('label','wedc-label','What',w),y=el('input','wedc-input',null,w);y.maxLength=60;y.placeholder=i?'Karaoke until the neighbors complain':'Bubbly and tiny snacks';y.value=r.what;m.htmlFor=y.id='gal-w'+i;y.addEventListener('input',function(){r.what=y.value;changed()});
  btn('wedc-link wedc-rm','Remove',q,function(){a.splice(i,1);plan();changed()}).setAttribute('aria-label','Remove line '+(i+1))});
 if(a.length<8){var ch=el('div','wedc-chips',null,b);btn('wedc-chip wedc-add','+ Add a line',ch,function(){add('')});IDEAS.forEach(function(t){if(!a.some(function(r){return r.what===t}))btn('wedc-chip',t,ch,function(){add(t)})})}
 function add(t){var e=a.filter(function(r){return!r.what})[0];if(t&&e)e.what=t;else a.push({t:'',what:t});plan();changed()}}

function tidy(){var o={},d=E.d;Object.keys(d).forEach(function(k){var v=d[k];if(k==='plan'||k==='off')return;if(typeof v==='string')v=v.trim();if(v!==''&&v!=null)o[k]=v});var p=d.plan.filter(function(r){return r.what.trim()});if(p.length)o.plan=p.map(function(r){return{t:r.t,what:r.what.trim()}});if(Object.keys(d.off).length)o.off=d.off;return o}
function changed(){dirty=true;store(draftKey(),{v:E.v,date:E.date,d:E.d});bar();clearTimeout(tmr);tmr=setTimeout(show,250)}
function tell(m){if(!ready)return;m.wb='galentine';try{F.frame.contentWindow.postMessage(m,location.origin)}catch(e){}}
function show(){var o=tidy();if(!o.host)o.host='Emma';if(!o.place&&!o.addr)o.place=o.host+'’s place';tell({date:DAY.test(E.date)?E.date:'2027-02-13',data:o,guest:(names()[0]||'Olivia'),strip:E.strip||''})}
function strip(){var me=F.booth;me.blob().then(function(b){if(F.booth!==me)return;E.blob=b;if(E.strip)URL.revokeObjectURL(E.strip);E.strip=b?URL.createObjectURL(b):'';show()},function(){})}
window.addEventListener('message',function(e){if(e.origin===location.origin&&F.frame&&e.source===F.frame.contentWindow&&e.data&&e.data.wb==='galentine-ready'){ready=true;show()}});
window.addEventListener('beforeunload',function(e){if(dirty&&(E.site||E.changedPhoto)){e.preventDefault();e.returnValue=''}});document.addEventListener('keydown',function(e){if(e.key==='Escape')full(false)});
function full(on){if(!F.pv)return;F.pv.classList.toggle('wedc-full',on);document.documentElement.classList.toggle('wedc-lock',on&&getComputedStyle(F.pv).position==='fixed')}
function bar(){if(!F.save)return;F.save.textContent=busy?'Saving…':E.site?'Save changes':'Make my invitation';F.save.disabled=!!busy;F.state.textContent=busy?'':E.site?(dirty?'Not saved':'Saved ✓'):''}
function bad(id,t){var i=document.getElementById(id),e=document.getElementById(id+'-err'),s=i.closest('details');if(s)s.open=true;e.textContent=t;e.hidden=false;full(false);i.focus();i.scrollIntoView({block:'center',behavior:smooth()});return false}
function fail(t){F.err.textContent=t;F.err.hidden=false;full(false);F.err.scrollIntoView({block:'center',behavior:smooth()})}
function valid(){if(!str(E.d.host).trim())return bad('gal-host','Please write your name.');if(!DAY.test(E.date))return bad('gal-date','Please choose the date. It also decides when everything is deleted.');if(!str(E.d.time))return bad('gal-time','Please choose the time.');if(!str(E.d.place).trim())return bad('gal-place','Please write where it is.');
 var n=F.booth.count();if(n===1||n===2){fail(n===2?'Your photo strip needs one more photo. Add it, or remove the other two to go without a strip.':'Your photo strip needs two more photos. Add them, or remove this one to go without a strip.');return false}return true}
function save(){if(busy||!valid())return;F.err.hidden=true;busy=true;bar();var first=!E.site,data=tidy(),sent=JSON.stringify([E.date,E.d]);
 (first?api('POST','/api/site',{hash:E.hash,date:E.date,data:data}):api('POST','/api/site/save',{site:E.site,edit:E.edit,v:E.v,date:E.date,data:data})).then(function(r){var b=r.b;
  if(r.s===200&&b.ok&&!(first&&b.made===false)){store(draftKey(),null);if(first){E.site=b.site;E.edit=b.edit;E.event=b.event;E.key=b.key;var nm=store('galNames-new');if(nm){store('galNames-'+E.site,nm);store('galNames-new',null)}}E.v=b.v;dirty=JSON.stringify([E.date,E.d])!==sent;if(dirty)changed();
   return photo().then(function(ok){busy=false;if(!ok)dirty=true;bar();full(false);F.note.hidden=true;links(1);if(!ok)fail('Your words are saved, but the photo strip isn’t there yet. Please check your internet connection and tap “Save changes” again.')})}
  busy=false;bar();
  if(r.s===200||r.s===409){if(b.site){E.site=b.site;E.edit=b.edit}F.err.textContent='This page was changed on another device in the meantime, so nothing was overwritten. ';F.err.hidden=false;btn('wedc-link','Load the latest version',F.err,reload);F.err.scrollIntoView({block:'center'});return}
  if(r.s===400&&b.error==='bad_date')return bad('gal-date','Please choose a date that is not in the past.');if(r.s===400)return fail('That is a little too much text for one page. Please shorten it and save again.');
  if(r.s===429)return fail('That was a lot of saves in a short time. Please wait a few minutes and save again. Nothing you typed is lost.');if(r.s===410)return fail('Your personal link has expired. '+HELP);if(r.s===404)return fail('This page has closed, so it can’t be changed any more. '+HELP);
  fail('We couldn’t save just now. Please check your internet connection and try again. Nothing you typed is lost.')})}
/* after the words: a new strip is sent, a removed one is deleted; true = done or nothing to do */
function photo(){if(!E.changedPhoto)return Promise.resolve(true);E.changedPhoto=false;return F.booth.blob().then(function(b){if(!b&&!E.photoV)return true;return api(b?'PUT':'DELETE','/api/site/'+E.site+'/photo?k='+E.edit,b||undefined).then(function(r){if(r.s!==200||!r.b.ok){E.changedPhoto=true;return false}E.photoV=r.b.photoV;return true})},function(){E.changedPhoto=true;return false})}
function reload(){api('POST','/api/site/mine',{site:E.site,edit:E.edit}).then(function(r){if(r.s!==200||!r.b.ok)return fail('We couldn’t load it just now. Please try again in a minute.');store(draftKey(),null);take(r.b);photoBack().then(function(){form('This is the latest version.');window.scrollTo(0,0)})})}

/* ---- the links ---- */
function names(v){var k='galNames-'+(E.site||'new');if(v){store(k,v);return v}v=store(k);return Array.isArray(v)?v.filter(function(x){return typeof x==='string'}):[]}
function copy(p,t,v,c){var b=btn(c||'wedc-btn',t,p,function(){var ok=function(){b.textContent='Copied ✓';setTimeout(function(){b.textContent=t},2200)},old=function(){var x=el('textarea',null,null,document.body);x.value=v;x.style.cssText='position:fixed;opacity:0';x.select();try{if(document.execCommand('copy'))ok()}catch(e){}x.remove()};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(v).then(ok,old);else old()});return b}
function links(scroll){var b=clear(F.links),touch=matchMedia('(pointer:coarse)').matches,g,r,h;b.hidden=false;if(scroll)el('p','wedc-ok','✓ Saved. Your guests see it right away.',b).setAttribute('role','status');
 function text(n){return(n?n+', be':'Be')+' my Galentine? '+guestUrl(n)}
 g=el('div','wedc-lbox',null,b);h=el('h2','wedc-h','A link for each guest',g);el('p','wedc-help','Type a name and send her that link. The lipstick writes her name on the mirror.',g);
 var ad=el('form','gal-add',null,g),i=el('input','wedc-input',null,ad);i.maxLength=16;i.placeholder='Olivia';i.id='gal-name';i.autocomplete='off';i.setAttribute('aria-label','Guest’s name');el('button','wedc-btn wedc-primary','Add',ad).type='submit';var ul=el('ul','gal-names',null,g);
 ad.addEventListener('submit',function(e){e.preventDefault();var v=i.value.replace(/[<>]/g,'').trim();if(!v)return;var a=names();if(a.indexOf(v)<0)names([v].concat(a).slice(0,60));i.value='';list();show();i.focus()});
 function list(){clear(ul);names().forEach(function(n){var li=el('li',null,null,ul);el('b',null,n,li);if(touch&&navigator.share)btn('wedc-btn','Send',li,function(){navigator.share({text:text(n)}).catch(function(){})});copy(li,'Copy link',guestUrl(n));out(el('a','wedc-btn','See it',li),guestUrl(n));btn('wedc-link','✕',li,function(){names(names().filter(function(x){return x!==n}));list()}).setAttribute('aria-label','Remove '+n+' from this list')})}
 list();el('p','wedc-help','This list of names stays only on this device. Removing a name does not switch her link off.',g);
 g=el('div','wedc-lbox',null,b);el('h2','wedc-h','One link for a group chat',g);el('p','wedc-help','The mirror says “Hey you, be my Galentine?”',g);r=el('div','wedc-lbtns',null,g);copy(r,'Copy the group link',guestUrl(''),'wedc-btn wedc-primary');out(el('a','wedc-btn','WhatsApp',r),'https://wa.me/?text='+encodeURIComponent(text('')));out(el('a','wedc-btn','Open it',r),guestUrl(''));
 g=el('div','wedc-lbox',null,b);el('h2','wedc-h','Who’s coming',g);el('p','wedc-help','Every reply lands here: who is in, and what she is bringing. Keep this link to yourself.',g);var hu=WBRsvp.hostUrl(E.event,E.key,E.d.off.bring?'':'bring');r=el('div','wedc-lbtns',null,g);out(el('a','wedc-btn wedc-primary','Open the guest list',r),hu).id='gal-guests';copy(r,'Copy guest list link',hu);
 g=el('div','wedc-lbox wedc-keep',null,b);el('h2','wedc-h','Keep your edit link',g);el('p','wedc-help wedc-strong','With it you can change the party any time. We don’t store it, so please save it now. Not for guests.',g);var eu=el('input','wedc-input wedc-url',null,g);eu.id='gal-edit';eu.readOnly=true;eu.value=editUrl();eu.setAttribute('aria-label','Your edit link');eu.addEventListener('focus',function(){this.select()});
 r=el('div','wedc-lbtns',null,g);copy(r,'Copy edit link',editUrl(),'wedc-btn wedc-primary');el('a','wedc-btn','Email it to myself',r).href='mailto:?subject='+encodeURIComponent('My Galentine’s party: edit link (keep this)')+'&body='+encodeURIComponent('My private edit link. Not for guests!\n\n'+editUrl());
 if(scroll)b.scrollIntoView({behavior:smooth(),block:'start'})}
})();
