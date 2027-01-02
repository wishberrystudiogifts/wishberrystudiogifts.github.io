(function(){'use strict';
/* The guest's page. Party(D) builds it once. D: mode 'demo' | 'site' | 'preview', guest, host, date, time, place, addr, note, plan [{t,what}], wear,
   strip (address of the photo strip, '' = none), bring (ask what she is bringing), event (her reply goes there), shop (address), link (this page)
   Party.update(D) shows new words without starting again (the preview in the hostess's form). */
window.Party=function(D){
var demo=D.mode==='demo',anyone=!D.guest,reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,page=document.getElementById('page');
function el(t,c,x,p){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;if(p)p.appendChild(e);return e}
function img(s,c,p){var i=el('img',c,null,p);i.src='assets/'+s;i.alt='';return i}
var MO=['January','February','March','April','May','June','July','August','September','October','November','December'],DA=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
var dp,tm,when;function dates(){dp=(D.date||'2027-02-13').split('-').map(Number);tm=(D.time||'19:00').split(':').map(Number);when=new Date(dp[0],dp[1]-1,dp[2],tm[0],tm[1])}dates();
function hour(h,m){return((h%12)||12)+(m?':'+('0'+m).slice(-2):'')+(h<12?' am':' pm')}function clock(){return hour(tm[0],tm[1])}
function short(s){var p=/^(\d\d):(\d\d)$/.exec(s||'');return p?((+p[1]%12)||12)+':'+p[2]+(+p[1]<12?' am':''):s||''}
function first(){return D.guest||'Hey you'}
/* ---- the mirror ---- */
document.body.classList.add('shut');
var sc=el('section','scene dim',null,page);sc.setAttribute('role','button');sc.tabIndex=0;sc.setAttribute('aria-label','Tap to open your invitation');
var stage=el('div','stage',null,sc);['l','r'].forEach(function(o){img('wall-foot.webp','wall b '+o,stage);img('wall-top.webp','wall t '+o,stage)});var glass=el('div','glass',null,stage);img('room.webp','bevel',glass);var pane=el('div','pane',null,glass);img('room.webp','room',pane);el('div','fog',null,pane);var twin=img('lipstick.webp','twin',pane);el('div','sheen',null,pane);el('div','edge',null,glass);img('mirror-foot.webp','mirror foot',stage);img('mirror-top.webp','mirror top',stage);
var cv=el('canvas','words',null,stage),K=(window.devicePixelRatio||1)>2.2?1.9:(window.devicePixelRatio||1)>1.4?1.6:1;cv.width=851*K;cv.height=2294*K;
var strip=el('div','strip',null,stage);var photo=el('img','',null,strip);photo.alt='';photo.addEventListener('error',function(){if(D.strip){D.strip='';set();if(done)W.draw(1)}});
var kiss=img('kiss.webp','kiss',stage),stick=el('div','stick',null,stage),H=2677,k=0,Z=1.24;img('lipstick-sh.webp','sh',stick);img('lipstick.webp','',stick);
var next=el('button','next','See the plan',sc);next.type='button';
/* the mirror is as tall as the screen allows: its glass is shortened in the middle on short phones, the arch and the shelf always stay */
function fit(){var w=sc.clientWidth,h=sc.clientHeight,s=Math.min(w/905,h/1975);H=Math.max(2130,Math.min(2677,h/s));if(H*s<h)s=h/H;stage.style.height=H+'px';
 k=(2677-H)/547;stage.style.transform='translate('+(-642*s)+'px,'+Math.min(0,(h-H*s)*.42)+'px) scale('+s+')';}
function mix(a,b){return a+(b-a)*k}
function words(){return[
 {text:first()+',',x:418,y:mix(588,488),size:430,fit:first().length>9?790:775,slope:4,width:33,thick:.088},
 {text:'be my',x:432,y:mix(850,712),size:Math.max(190,Math.min(276,.8*Math.min(430,(first().length>9?790:775)/Lipstick.measure(first()+',')*1000))),slope:4,width:27},
 {text:'Galentine?',x:421,y:mix(1126,975),size:400,fit:770,slope:4,width:36,thick:.125},
 {text:MO[dp[1]-1].slice(0,3)+' '+dp[2],x:D.strip?222:425,y:mix(1470,1255),size:D.strip?215:270,fit:D.strip?352:470,slope:5,width:D.strip?15:19},
 {text:clock(),x:D.strip?215:425,y:mix(1665,1422)+(D.strip?0:24),size:D.strip?205:240,fit:D.strip?320:400,slope:5,width:D.strip?16:18}]}
var W,DUR;
function set(){fit();strip.hidden=!D.strip;if(D.strip&&photo.getAttribute('src')!==D.strip)photo.src=D.strip;kiss.style.left=D.strip?'':'820px';cv.width=Math.round(851*K);cv.getContext('2d').setTransform(K,0,0,K,0,0);W=Lipstick.write(cv,words(),{seed:7,glass:1});DUR=reduce?1:Math.min(9400,W.total*1.5);strip.style.top=mix(1396,1205)+'px';strip.style.width=mix(262,214)+'px';kiss.style.top=mix(2004,1634)+'px';
 if(!started)stick.style.transform='translate(560px,'+(H-432)+'px) scale(.62) rotate(20deg)'}
var started=0,done=false,resized;set();addEventListener('resize',function(){clearTimeout(resized);resized=setTimeout(function(){if(started&&!done)return;set();if(done){W.draw(1)}},120)});
/* the bullet follows the line, the far end of the case follows more slowly, like a hand: no shaking (31 Dec) */
var SX=null,SY=0,VX=330,VY=540,V0=Math.atan2(540,330);
function place(){if(!W.tip)return;var x=217+W.tip[0],y=166+W.tip[1]-26*(W.lift||0);if(SX===null){SX=x;SY=y}SX+=(x-SX)*.10;SY+=(y-SY)*.10;
 var g=(Math.atan2(SY+VY-y,SX+VX-x)-V0)*180/Math.PI;g=Math.max(-14,Math.min(14,g));stick.style.transform='translate('+(x-25*Z)+'px,'+(y-8*Z)+'px) scale('+Z+') rotate('+(-9+g)+'deg)';
 /* its reflection meets the bullet where it touches the glass and leans the other way */
 var l=26*(W.lift||0),z=Z*.93;twin.style.opacity=.42;twin.style.transform='translate('+(x-243+8-25*z)+'px,'+(y-189+2*l+6-8*z)+'px) scale('+z+') rotate('+(-27+g*.6)+'deg)'}
function finish(){if(done)return;done=true;stick.style.transition='transform .9s cubic-bezier(.5,0,.8,.4),opacity .3s .6s';stick.style.transform='translate(1250px,2500px) rotate(20deg)';stick.style.opacity=0;twin.style.transition='opacity .35s';twin.style.opacity=0;strip.classList.add('in');setTimeout(function(){kiss.classList.add('in')},reduce?0:650);
 setTimeout(function(){next.classList.add('in');document.body.classList.remove('shut')},reduce?0:900)}
/* how far the writing is when "<name>, be my" is on the glass: then the envelope may go */
function freeAt(){var a=W.strokes.map(function(s){var l=0;for(var i=1;i<s.p.length;i++)l+=Math.hypot(s.p[i][0]-s.p[i-1][0],s.p[i][1]-s.p[i-1][1]);return l}),part=0,all=0;W.strokes.forEach(function(s,i){all+=a[i];if(s.line<2)part+=a[i]});return part/all}
function open(){if(started)return;started=1;SX=null;sc.classList.remove('dim');sc.classList.add('open');sc.removeAttribute('role');sc.removeAttribute('tabindex');sc.style.cursor='default';var p0=217+W.strokes[0].p[0][0],q0=166+W.strokes[0].p[0][1];stick.style.transition='transform .85s cubic-bezier(.4,0,.2,1)';stick.style.transform='translate('+(p0-25*Z)+'px,'+(q0-8*Z)+'px) scale('+Z+') rotate(-9deg)';setTimeout(function(){stick.style.transition='none'},880);
 var t0=null,wait=reduce?0:900,cut=freeAt(),out=0;requestAnimationFrame(function f(n){if(t0===null)t0=n;var t=(n-t0-wait)/DUR;if(t>0){W.draw(Math.min(1,t));place(t)}if(!out&&t>=cut-.05){out=1;if(env&&!env.gone&&env.release)env.release()}if(t<1)requestAnimationFrame(f);else finish()})}
/* ---- the envelope in front of it ---- */
var env=reduce||!window.Envelope?null:Envelope(sc),asked=0,isReady=0;
if(D.mode==='preview'&&env){env.el.remove();env=null}
if(env)sc.classList.add('cover');
function plain(){if(env){env.el.remove();env=null}sc.classList.remove('cover');var o=el('div','hint',null,sc);el('span','','Tap to open',o)}   /* no envelope: the mirror is the first screen */
function lift(){env.play(function(){sc.classList.remove('dim')},open)}
function tap(){if(started)return;if(!env){open();return}if(asked)return;asked=1;if(isReady)lift()}
if(!env)plain();else{env.ready.then(function(){isReady=1;if(asked)lift()},plain);addEventListener('resize',function(){if(env&&!env.gone)env.fit()})}
sc.addEventListener('click',function(e){if(e.target!==next)tap()});sc.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();tap()}});
function replay(name){D.guest=name;started=0;done=false;next.classList.remove('in');[strip,kiss].forEach(function(e){e.classList.remove('in')});sc.classList.remove('open');sc.classList.add('dim');stick.style.transition='none';stick.style.opacity=1;twin.style.transition='none';twin.style.opacity=0;set();document.title='You’re invited, '+name+'!';sc.scrollIntoView({behavior:reduce?'auto':'smooth'});setTimeout(open,reduce?50:900)}
window.__env=env;window.__at=function(t){if(env)env.el.style.display='none';started=1;sc.classList.remove('dim');sc.classList.add('open');W.draw(t);place(t);if(t>=1){finish()}};
/* ---- the plan ---- */
var plan=el('div','plan',null,page);next.addEventListener('click',function(){plan.scrollIntoView({behavior:reduce?'auto':'smooth'})});
function head(p,t,mid){var h=el('h2','',t,p),c=el('canvas','h',null,p);c.setAttribute('aria-hidden','true');c.width=1040;c.height=mid?372:300;Lipstick.write(c,[mid?{text:t,x:520,y:232,size:290,fit:880,slope:4,width:25}:{text:t,x:44,y:200,size:215,fit:950,align:'left',slope:3,width:15}],{seed:t.length*3+5}).draw(1);return h}
var box,s;
function tick(){if(!box)return;var m=Math.floor((when-Date.now())/6e4),v=[Math.floor(m/1440),Math.floor(m/60)%24,m%60];box.ul.hidden=m<0;if(m<0)return;box.forEach(function(b,i){b.textContent=v[i];b.nextSibling.textContent=['day','hour','minute'][i]+(v[i]===1?'':'s')})}setInterval(tick,2e4);
function sec(t){var s=el('section','sec',null,plan);head(s,t);return s}
function out(a,u){a.href=u;a.target='_blank';a.rel='noopener';return a}
function fill(){while(plan.firstChild)plan.removeChild(plan.firstChild);
 s=sec('when');el('p','big',DA[when.getDay()]+', '+MO[dp[1]-1]+' '+dp[2],s);el('p','sub','from '+clock()+(D.note?', '+D.note:''),s);
 var ul=el('ul','count',null,s);box=['days','hours','minutes'].map(function(n){var li=el('li','',null,ul),b=el('b','','0',li);el('span','',n,li);return b});box.ul=ul;tick();
 if(D.place||D.addr){s=sec('where');el('p','big',D.place||D.addr,s);if(D.place&&D.addr)el('p','sub',D.addr,s)}
 var two=el('div','two',null,s);if(D.addr)out(el('a','btn','Get directions',two),'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(D.addr));
 var cb=el('button','btn','Add to calendar',two);cb.type='button';cb.onclick=calendar;
 if(D.plan&&D.plan.length){s=sec('the plan');var ol=el('ol','line',null,s);D.plan.forEach(function(p){var li=el('li','',null,ol);el('b','',short(p.t),li);el('span','',p.what,li)})}
 /* the three colours belong to our own example line; any other words of the hostess stand alone (she may have written "All black") */
 if(D.wear){s=sec('what to wear');if(D.wear.toLowerCase().replace(/[^a-z]/g,'')==='somethingredsomethingpinkoranythingleopard'){var sw=el('div','sw',null,s);
  [['Red lips','#a30b24',['#6d0315','#d33550','#7b0418']],['Blush','#e79aa4',['#c9717f','#ffc9cf','#d5808c']],['Leopard','#c98a4b',0]].forEach(function(k,i){var d=el('div','',null,sw),c=el('canvas','',null,d);c.width=300;c.height=170;swatch(c,k[1],k[2],i);el('span','',k[0],d)})}el('p','wear',D.wear,s)}
 reply();if(demo)tries()}
function swatch(c,col,b,n){var x=c.getContext('2d'),r=(function(z){return function(){z=(z*16807)%2147483647;return z/2147483647}})(n*991+77);x.lineCap='round';
 for(var j=0;j<46;j++){var u=(j+.5)/46,y=26+u*118,l=22+r()*20,e=278-r()*34;x.strokeStyle=!b?col:(r()<.6?col:b[Math.floor(r()*3)]);x.globalAlpha=.72+r()*.28;x.lineWidth=3.4+r()*2.4;x.beginPath();x.moveTo(l,y+10);x.bezierCurveTo(110,y-14,190,y+12,e,y-10);x.stroke()}
 if(!b){x.globalAlpha=1;for(j=0;j<30;j++){var px=48+(j%8)*28+r()*12,py=42+Math.floor(j/8)*28+r()*12,R=8+r()*4;x.strokeStyle='#2c140c';x.lineWidth=5;for(var g=0;g<3;g++){var a0=g*2.1+r();x.beginPath();x.ellipse(px,py,R,R*.75,r(),a0,a0+1.35);x.stroke()}x.fillStyle='#8a4a1e';x.beginPath();x.arc(px,py,R*.45,0,7);x.fill()}}}

/* the reply: the shared form (shared/rsvp.js) in this page's clothes; on "yes" the kiss, then "you're in!" */
function reply(){var s=sec('so, you in?'),f=el('div','reply',null,s),stamp=img('kiss.webp','stamp',f),h=el('div','',null,f),past=Date.now()-when>864e5;
 if(past){el('p','big','The party is over',h);el('p','sub','Thank you for coming, gorgeous.',h);return}
 WBRsvp.form(h,{event:D.event,demo:D.mode!=='site',host:D.host,title:'Save me a seat',yesText:'I’m in',noText:'Can’t make it',maxParty:6,
  wishLabel:D.bring?'What are you bringing? (optional)':'A note for '+D.host+' (optional)',wishPlaceholder:D.bring?'Prosecco, dessert, your playlist…':'',noWishLabel:'A note for '+D.host+' (optional)',
  onDone:function(a,how){thanks(s,h,a,how)}});
 var n=h.querySelector('input.wbr-input');if(n&&!n.value&&D.guest&&(demo?0:1))n.value=D.guest;var w=h.querySelector('.wbr-wish');if(w)w.rows=2;
 var pr=h.querySelector('.wbr-privacy');if(pr)pr.textContent=D.mode==='site'?'Only '+D.host+' sees your reply. It is deleted '+WBRsvp.keepDays+' days after the party.':demo?'On your own page every reply lands in one private list. This is a sample, so nothing is sent.':'This is a preview, so nothing is sent.';
 var y=h.querySelector('.wbr-yes'),no=h.querySelector('.wbr-no'),mark=function(){stamp.classList.toggle('in',y.getAttribute('aria-pressed')==='true')};y.addEventListener('click',mark);no.addEventListener('click',mark);mark()}
function thanks(s,h,a,how){var t=el('section','thanks'),yes=a.yes;img('kiss.webp','bigkiss',t);head(t,yes?'you’re in!':'miss you!',1);
 el('p','big',yes?'See you '+MO[dp[1]-1].slice(0,3)+'\u00a0'+dp[2]+', '+a.name:'Next time, '+a.name,t);
 el('p','sub',how==='demo'?'This is a sample, so nothing was sent.':D.host+' has your reply'+(yes&&a.wish&&D.bring?' and knows you’re bringing: '+a.wish:'')+'.',t);
 var row=el('div','two mid',null,t);if(yes){var c=el('button','btn','Add to calendar',row);c.type='button';c.onclick=calendar}
 var b=el('button','btn','Change my reply',row);b.type='button';b.onclick=function(){t.replaceWith(s);var x=h.querySelector('.wbr-done .wbr-link');if(x)x.click();s.scrollIntoView({block:'start'})};
 if(D.shop){var m=el('p','fine made','Planning your own? ',t);out(el('a','','Wishberry Studio made this',m),D.shop)}
 s.replaceWith(t);t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}
/* the sample page only: write any name, and put your own three photos on the mirror (they stay in this browser) */
function tries(){var s=sec('try a name');el('p','sub','Every guest gets her own link, with her own name on the mirror.',s);var tf=el('form','try',null,s),ti=el('input','',null,tf);ti.maxLength=16;ti.setAttribute('aria-label','A name to write on the mirror');ti.placeholder='Your best friend’s name';ti.id='tryname';el('button','btn full','Write it',tf).type='submit';
 tf.addEventListener('submit',function(e){e.preventDefault();var v=ti.value.replace(/[<>]/g,'').trim();if(v){ti.blur();replay(v)}});
 if(!window.Booth)return;s=sec('your photos');el('p','sub','Three photos of you and your girls become the photo strip on the mirror. Here they stay on your phone.',s);
 var h=el('div','',null,s),go=el('button','btn full wide','See it on the mirror',s),b=Booth(h,{onchange:function(){go.hidden=b.count()<3}});go.type='button';go.hidden=true;
 go.onclick=function(){go.disabled=true;b.blob().then(function(x){go.disabled=false;if(!x)return;D.strip=URL.createObjectURL(x);replay(D.guest)},function(){go.disabled=false})}}
/* ---- the calendar: the hour as it is written on the invitation, wherever the phone thinks it is ---- */
function calendar(){var z=function(n){return('0'+n).slice(-2)},st=function(d){return d.getFullYear()+z(d.getMonth()+1)+z(d.getDate())+'T'+z(d.getHours())+z(d.getMinutes())+'00'},e=new Date(+when+4*36e5),
 ti='Galentine’s at '+(D.place||D.host+'’s'),pl=[D.place,D.addr].filter(Boolean).join(', '),tx=D.link?'The invitation: '+D.link:'',es=function(x){return x.replace(/\\/g,'\\\\').replace(/;/g,'\\;').replace(/,/g,'\\,')},
 L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//WishberrystudioGifts//Invitation//EN','BEGIN:VEVENT','UID:'+(D.event||'sample')+'@wishberrystudiogifts.github.io','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\.\d+/g,''),'DTSTART:'+st(when),'DTEND:'+st(e),'SUMMARY:'+es(ti)];
 if(pl)L.push('LOCATION:'+es(pl));if(tx)L.push('DESCRIPTION:'+es(tx));L=L.concat('END:VEVENT','END:VCALENDAR').map(function(l){var o='',n=0;Array.from(l).forEach(function(c){var b=new TextEncoder().encode(c).length;if(n+b>74){o+='\r\n ';n=1}o+=c;n+=b});return o});
 var g=el('dialog','cal',null,document.body),u=URL.createObjectURL(new Blob([L.join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}));g.setAttribute('aria-label','Add to your calendar');
 el('p','big','Add to your calendar',g);var a=el('a','btn','Apple or Outlook calendar',g);a.href=u;a.download='galentines.ics';
 out(el('a','btn','Google Calendar',g),'https://calendar.google.com/calendar/render?action=TEMPLATE&text='+encodeURIComponent(ti)+'&dates='+st(when)+'/'+st(e)+(pl?'&location='+encodeURIComponent(pl):'')+(tx?'&details='+encodeURIComponent(tx):''));
 var c=el('button','btn plain','Close',g);c.type='button';c.onclick=function(){g.close()};g.addEventListener('click',function(x){if(x.target===g)g.close()});g.addEventListener('close',function(){setTimeout(function(){URL.revokeObjectURL(u)},6e4);g.remove()});g.showModal()}
fill();
if(D.mode!=='site'||D.shop)el('p','foot','Made with love by Wishberry Studio',page);
document.title='You’re invited'+(D.guest?', '+D.guest:'')+'!';
if(D.mode==='preview'){started=1;sc.classList.remove('dim');sc.classList.add('open');W.draw(1);finish()}
Party.update=function(n){for(var k in n)D[k]=n[k];dates();set();W.draw(done?1:0);fill()};
Party.replay=function(){replay(D.guest)};
};
})();
