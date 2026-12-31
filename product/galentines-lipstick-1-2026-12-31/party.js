/* Opens the guest's page: #w=<the party>&to=<her name> · the bare address = the public sample · ?preview=1 = the preview in the hostess's form */
(function(){'use strict';
var ID='[A-Za-z0-9_-]{22}',C=window.WB_CONFIG||{},KEY='galentines-2',P=(C.products||{})[KEY]||{},SHOP=P.listingUrl||C.shopUrl||'https://wishberrystudiogifts.etsy.com';
var SAMPLE={mode:'demo',guest:'Olivia',host:'Emma',date:'2027-02-13',time:'19:00',place:'Emma’s place',addr:'48 Juniper Lane, Austin, TX',note:'until we run out of songs',
 plan:[{t:'19:00',what:'Bubbly and tiny snacks'},{t:'20:00',what:'Pasta night, no diets allowed'},{t:'21:30',what:'Karaoke until the neighbors complain'}],wear:'Something red, something pink, or anything leopard.',strip:'assets/strip.webp',bring:true,shop:SHOP};
function name(v){return String(v||'').replace(/[<>\u0000-\u001f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g,'').trim().slice(0,16)}
function s(v){return typeof v==='string'?v:''}
/* what the service keeps -> what the page shows */
function party(b,mode){var d=b.data||{},off=d.off&&typeof d.off==='object'?d.off:{};return{mode:mode,host:s(d.host)||'Your host',date:s(b.date),time:s(d.time),place:s(d.place),addr:s(d.addr),note:s(d.note),
 plan:off.plan?[]:(Array.isArray(d.plan)?d.plan:[]).filter(function(x){return x&&s(x.what)}).map(function(x){return{t:s(x.t),what:x.what}}),wear:off.wear?'':s(d.wear),bring:!off.bring,shop:off.madeBy?'':SHOP}}
function say(t,x,again){document.title=t;document.body.textContent='';document.documentElement.className='wb-plain';document.body.className='wb-page';var m=document.createElement('main');m.className='wb-card';document.body.appendChild(m);
 [['h1',t],['p',x]].forEach(function(k){var e=document.createElement(k[0]);e.textContent=k[1];m.appendChild(e)});if(again){var b=document.createElement('button');b.type='button';b.className='wb-btn wb-primary';b.textContent='Try again';b.onclick=function(){location.reload()};m.appendChild(b)}}
window.openParty=function(){
 var h=location.hash.slice(1),q=new URLSearchParams(h),id=q.get('w')||'',to=name(q.get('to'));
 if(/[?&]preview=1(&|$)/.test(location.search)&&window.top!==window.self){var on=0;addEventListener('message',function(e){if(e.origin!==location.origin||e.source!==parent||!e.data||e.data.wb!=='galentine')return;var m=e.data;
   if(m.play){if(on)Party.replay();return}if(m.show){var x=document.querySelector(m.show);if(x)x.scrollIntoView({block:'start'});return}
   var D=party(m,'preview');D.guest=name(m.guest);D.strip=s(m.strip);if(on)Party.update(D);else{on=1;Party(D)}});parent.postMessage({wb:'galentine-ready'},location.origin);return}
 addEventListener('hashchange',function(){location.reload()});
 if(!id){var D=Object.assign({},SAMPLE);if(to)D.guest=to;Party(D);return}
 if(!new RegExp('^'+ID+'$').test(id))return say('This link isn’t complete','A part of it is missing. Please ask your host to send it to you again, the whole link.');
 var U=ProductLink.serviceUrl();fetch(U+'/api/site/'+id,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'}).then(function(r){return r.json().then(function(b){return{s:r.status,b:b}})}).then(function(r){
  if(r.s===200&&r.b.ok&&r.b.product===KEY){var D=party(r.b,'site');D.guest=to;D.event=r.b.event;D.strip=r.b.photo?U+'/api/site/'+id+'/photo?v='+r.b.photoV:'';D.link=location.href;Party(D)}
  else if(r.s===429)say('Please try again a little later','This page was opened many times from your internet connection in the last hour. Nothing is lost.',1);
  else say('This party page isn’t available','The link may be incomplete, or the page has already closed. Please ask your host to send it again.')},function(){say('We couldn’t open your invitation','Please check your internet connection and try again.',1)})};
window.GalSample=SAMPLE;
})();
