(function(){'use strict';
var D={guest:'Olivia',ask:['be my','Galentine?'],host:'Emma',date:'2027-02-13',time:'19:00',place:'Emma’s place',addr:'48 Juniper Lane, Austin, TX',
 plan:[['7:00','Bubbly and tiny snacks'],['8:00','Pasta night, no diets allowed'],['9:30','Karaoke until the neighbors complain']],
 wear:'Something red, something pink, or anything leopard.',strip:'the girls'};
var q=new URLSearchParams(location.hash.slice(1)),to=(q.get('to')||'').replace(/[<>]/g,'').trim().slice(0,16);if(to)D.guest=to;
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,page=document.getElementById('page');
function el(t,c,x,p){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;if(p)p.appendChild(e);return e}
function img(s,c,p){var i=el('img',c,null,p);i.src='assets/'+s;i.alt='';return i}
var MO=['January','February','March','April','May','June','July','August','September','October','November','December'],DA=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
var dp=D.date.split('-').map(Number),tm=D.time.split(':').map(Number),when=new Date(dp[0],dp[1]-1,dp[2],tm[0],tm[1]);
function clock(){return((tm[0]%12)||12)+(tm[1]?':'+('0'+tm[1]).slice(-2):'')+(tm[0]<12?' am':' pm')}
/* ---- the mirror ---- */
document.body.classList.add('shut');
var sc=el('section','scene dim',null,page);sc.setAttribute('role','button');sc.tabIndex=0;sc.setAttribute('aria-label','Tap to open your invitation');
var stage=el('div','stage',null,sc);['l','r'].forEach(function(o){img('wall-foot.webp','wall b '+o,stage);img('wall-top.webp','wall t '+o,stage)});img('mirror-foot.webp','mirror foot',stage);img('mirror-top.webp','mirror top',stage);var glass=el('div','glass',null,stage);el('div','fog',null,glass);el('div','shine',null,glass);
var cv=el('canvas','words',null,stage),K=(window.devicePixelRatio||1)>2.2?1.9:(window.devicePixelRatio||1)>1.4?1.6:1;cv.width=851*K;cv.height=2294*K;
var strip=el('div','strip',null,stage);img('strip.webp','',strip);
var kiss=img('kiss.webp','kiss',stage),stick=el('div','stick',null,stage),H=2677,k=0,Z=1.24;img('lipstick-sh.webp','sh',stick);img('lipstick.webp','',stick);
var next=el('button','next','See the plan',sc);next.type='button';
/* the mirror is as tall as the screen allows: its glass is shortened in the middle on short phones, the arch and the shelf always stay */
function fit(){var w=sc.clientWidth,h=sc.clientHeight,s=Math.min(w/905,h/1975);H=Math.max(2130,Math.min(2677,h/s));if(H*s<h)s=h/H;stage.style.height=H+'px';
 k=(2677-H)/547;stage.style.transform='translate('+(-642*s)+'px,'+Math.min(0,(h-H*s)*.42)+'px) scale('+s+')';}
function mix(a,b){return a+(b-a)*k}
function words(){return[
 {text:D.guest+',',x:418,y:mix(588,488),size:430,fit:D.guest.length>9?790:775,slope:4,width:33,thick:.088},
 {text:D.ask[0],x:432,y:mix(850,712),size:Math.max(190,Math.min(276,.8*Math.min(430,(D.guest.length>9?790:775)/Lipstick.measure(D.guest+',')*1000))),slope:4,width:27},
 {text:D.ask[1],x:421,y:mix(1126,975),size:400,fit:770,slope:4,width:36,thick:.125},
 {text:MO[dp[1]-1].slice(0,3)+' '+dp[2],x:222,y:mix(1470,1255),size:215,fit:352,slope:5,width:15},
 {text:clock(),x:215,y:mix(1665,1422),size:205,fit:320,slope:5,width:16}]}
var W,DUR;
function set(){fit();cv.width=Math.round(851*K);cv.getContext('2d').setTransform(K,0,0,K,0,0);W=Lipstick.write(cv,words(),{seed:7});DUR=reduce?1:Math.min(9400,W.total*1.5);strip.style.top=mix(1396,1205)+'px';strip.style.width=mix(262,214)+'px';kiss.style.top=mix(2004,1634)+'px';
 if(!started)stick.style.transform='translate(560px,'+(H-432)+'px) scale(.62) rotate(20deg)'}
var started=0,done=false,resized;set();addEventListener('resize',function(){clearTimeout(resized);resized=setTimeout(function(){if(started&&!done)return;set();if(done){W.draw(1)}},120)});
/* the bullet follows the line, the far end of the case follows more slowly, like a hand: no shaking (31 Dec) */
var SX=null,SY=0,VX=330,VY=540,V0=Math.atan2(540,330);
function place(){if(!W.tip)return;var x=217+W.tip[0],y=166+W.tip[1]-26*(W.lift||0);if(SX===null){SX=x;SY=y}SX+=(x-SX)*.10;SY+=(y-SY)*.10;
 var g=(Math.atan2(SY+VY-y,SX+VX-x)-V0)*180/Math.PI;g=Math.max(-14,Math.min(14,g));stick.style.transform='translate('+(x-25*Z)+'px,'+(y-8*Z)+'px) scale('+Z+') rotate('+(-9+g)+'deg)'}
function finish(){if(done)return;done=true;stick.style.transition='transform .9s cubic-bezier(.5,0,.8,.4),opacity .3s .6s';stick.style.transform='translate(1250px,2500px) rotate(20deg)';stick.style.opacity=0;strip.classList.add('in');setTimeout(function(){kiss.classList.add('in')},reduce?0:650);
 setTimeout(function(){next.classList.add('in');document.body.classList.remove('shut')},reduce?0:900)}
/* how far the writing is when "<name>, be my" is on the glass: then the envelope may go */
function freeAt(){var a=W.strokes.map(function(s){var l=0;for(var i=1;i<s.p.length;i++)l+=Math.hypot(s.p[i][0]-s.p[i-1][0],s.p[i][1]-s.p[i-1][1]);return l}),part=0,all=0;W.strokes.forEach(function(s,i){all+=a[i];if(s.line<2)part+=a[i]});return part/all}
function open(){if(started)return;started=1;SX=null;sc.classList.remove('dim');sc.classList.add('open');sc.removeAttribute('role');sc.removeAttribute('tabindex');sc.style.cursor='default';var p0=217+W.strokes[0].p[0][0],q0=166+W.strokes[0].p[0][1];stick.style.transition='transform .85s cubic-bezier(.4,0,.2,1)';stick.style.transform='translate('+(p0-25*Z)+'px,'+(q0-8*Z)+'px) scale('+Z+') rotate(-9deg)';setTimeout(function(){stick.style.transition='none'},880);
 var t0=null,wait=reduce?0:900,cut=freeAt(),out=0;requestAnimationFrame(function f(n){if(t0===null)t0=n;var t=(n-t0-wait)/DUR;if(t>0){W.draw(Math.min(1,t));place(t)}if(!out&&t>=cut-.05){out=1;if(env&&!env.gone&&env.release)env.release()}if(t<1)requestAnimationFrame(f);else finish()})}
/* ---- the envelope in front of it ---- */
var env=reduce||!window.Envelope?null:Envelope(sc),asked=0,isReady=0;
if(env)sc.classList.add('cover');
function plain(){if(env){env.el.remove();env=null}sc.classList.remove('cover');var o=el('div','hint',null,sc);el('span','','Tap to open',o)}   /* no envelope: the mirror is the first screen */
function lift(){env.play(function(){sc.classList.remove('dim')},open)}
function tap(){if(started)return;if(!env){open();return}if(asked)return;asked=1;if(isReady)lift()}
if(!env)plain();else{env.ready.then(function(){isReady=1;if(asked)lift()},plain);addEventListener('resize',function(){if(env&&!env.gone)env.fit()})}
sc.addEventListener('click',function(e){if(e.target!==next)tap()});sc.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();tap()}});
function replay(name){D.guest=name;started=0;done=false;next.classList.remove('in');[strip,kiss].forEach(function(e){e.classList.remove('in')});sc.classList.remove('open');sc.classList.add('dim');stick.style.transition='none';stick.style.opacity=1;set();document.title='You’re invited, '+name+'!';sc.scrollIntoView({behavior:reduce?'auto':'smooth'});setTimeout(open,reduce?50:900)}
window.__env=env;window.__at=function(t){if(env)env.el.style.display='none';started=1;sc.classList.remove('dim');sc.classList.add('open');W.draw(t);place(t);if(t>=1){finish()}};
/* ---- the plan ---- */
var plan=el('div','plan',null,page);next.addEventListener('click',function(){plan.scrollIntoView({behavior:reduce?'auto':'smooth'})});
function head(p,t,mid){var h=el('h2','',t,p),c=el('canvas','h',null,p);c.setAttribute('aria-hidden','true');c.width=1040;c.height=mid?372:300;Lipstick.write(c,[mid?{text:t,x:520,y:232,size:290,fit:880,slope:4,width:25}:{text:t,x:44,y:200,size:215,fit:950,align:'left',slope:3,width:15}],{seed:t.length*3+5}).draw(1);return h}
var s=el('section','sec',null,plan);head(s,'when');el('p','big',DA[when.getDay()]+', '+MO[dp[1]-1]+' '+dp[2],s);el('p','sub','from '+clock()+', until we run out of songs',s);
var ul=el('ul','count',null,s),box=['days','hours','minutes'].map(function(n){var li=el('li','',null,ul),b=el('b','','0',li);el('span','',n,li);return b});
function tick(){var m=Math.max(0,Math.floor((when-Date.now())/6e4));box[0].textContent=Math.floor(m/1440);box[1].textContent=Math.floor(m/60)%24;box[2].textContent=m%60;[Math.floor(m/1440),Math.floor(m/60)%24,m%60].forEach(function(v,i){box[i].nextSibling.textContent=['day','hour','minute'][i]+(v===1?'':'s')})}tick();setInterval(tick,2e4);
s=el('section','sec',null,plan);head(s,'where');el('p','big',D.place,s);el('p','sub',D.addr,s);var two=el('div','two',null,s);
var a=el('a','btn','Get directions',two);a.href='https://maps.google.com/?q='+encodeURIComponent(D.addr);a.target='_blank';a.rel='noopener';el('button','btn','Add to calendar',two).type='button';
s=el('section','sec',null,plan);head(s,'the plan');var ol=el('ol','line',null,s);D.plan.forEach(function(p){var li=el('li','',null,ol);el('b','',p[0],li);el('span','',p[1],li)});
s=el('section','sec',null,plan);head(s,'what to wear');var sw=el('div','sw',null,s);
[['Red lips','#a30b24',['#6d0315','#d33550','#7b0418']],['Blush','#e79aa4',['#c9717f','#ffc9cf','#d5808c']],['Leopard','#c98a4b',0]].forEach(function(k,i){var d=el('div','',null,sw),c=el('canvas','',null,d);c.width=300;c.height=170;swatch(c,k[1],k[2],i);el('span','',k[0],d)});el('p','wear',D.wear,s);
function swatch(c,col,b,n){var x=c.getContext('2d'),r=(function(z){return function(){z=(z*16807)%2147483647;return z/2147483647}})(n*991+77);x.lineCap='round';
 for(var j=0;j<46;j++){var u=(j+.5)/46,y=26+u*118,l=22+r()*20,e=278-r()*34;x.strokeStyle=!b?col:(r()<.6?col:b[Math.floor(r()*3)]);x.globalAlpha=.72+r()*.28;x.lineWidth=3.4+r()*2.4;x.beginPath();x.moveTo(l,y+10);x.bezierCurveTo(110,y-14,190,y+12,e,y-10);x.stroke()}
 if(!b){x.globalAlpha=1;for(j=0;j<30;j++){var px=48+(j%8)*28+r()*12,py=42+Math.floor(j/8)*28+r()*12,R=8+r()*4;x.strokeStyle='#2c140c';x.lineWidth=5;for(var g=0;g<3;g++){var a0=g*2.1+r();x.beginPath();x.ellipse(px,py,R,R*.75,r(),a0,a0+1.35);x.stroke()}x.fillStyle='#8a4a1e';x.beginPath();x.arc(px,py,R*.45,0,7);x.fill()}}}

s=el('section','sec',null,plan);head(s,'so, you in?');var rs=s;var f=el('div','reply',null,s);el('p','big','Save me a seat',f);
var stamp=img('kiss.webp','stamp',f);var an=el('div','ans',null,f),B=[['I’m in'],['Can’t make it']].map(function(k){var b=el('button','',k[0],an);b.type='button';b.setAttribute('aria-pressed','false');b.onclick=function(){B.forEach(function(o){o.setAttribute('aria-pressed',o===b)});stamp.classList.toggle('in',b===B[0]);l2.textContent=b===B[0]?'What are you bringing?':'A note for '+D.host};return b});
el('label','','Your name',f);var n1=el('input','',null,f);n1.value=to;var l2=el('label','','What are you bringing?',f);el('input','',null,f).placeholder='Prosecco, dessert, your playlist…';var go=el('button','btn full','Send my reply',f);go.type='button';
go.onclick=function(){var yes=B[0].getAttribute('aria-pressed')==='true',no=B[1].getAttribute('aria-pressed')==='true';if(!yes&&!no){B[0].focus();return}
 var nm=n1.value.replace(/[<>]/g,'').trim()||D.guest,what=f.querySelectorAll('input')[1].value.replace(/[<>]/g,'').trim();thanks(yes,nm,what)};
function thanks(yes,nm,what){var t=el('section','thanks',null,null);var k=img('kiss.webp','bigkiss',t);head(t,yes?'you’re in!':'miss you!',1);
 el('p','big',yes?'See you '+MO[dp[1]-1].slice(0,3)+'\u00a0'+dp[2]+', '+nm:'Next time, '+nm,t);
 if(yes){var u=el('ul','who',null,t);[['Ava','red velvet cupcakes'],['Grace','the good playlist'],[nm,what||'just herself']].forEach(function(p){var li=el('li','',null,u);el('b','',p[0],li);el('span','',p[1],li)})}
 var again=el('button','btn','Change my reply',t);again.type='button';again.onclick=function(){t.replaceWith(rs);rs.scrollIntoView({block:'start'})};
 rs.replaceWith(t);t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}el('p','fine','Emma sees every reply in one list, so nobody brings the fifth tiramisu.',f);
s=el('section','sec',null,plan);head(s,'try a name');el('p','sub','Every guest gets her own link, with her own name on the mirror.',s);var tf=el('form','try',null,s),ti=el('input','',null,tf);ti.maxLength=16;ti.setAttribute('aria-label','A name to write on the mirror');ti.placeholder='Your best friend’s name';ti.id='tryname';el('button','btn full','Write it',tf).type='submit';
tf.addEventListener('submit',function(e){e.preventDefault();var v=ti.value.replace(/[<>]/g,'').trim();if(v){ti.blur();replay(v)}});
el('p','foot','Made with love by Wishberry Studio',page);
})();
