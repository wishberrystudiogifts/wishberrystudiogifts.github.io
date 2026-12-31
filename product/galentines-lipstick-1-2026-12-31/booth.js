/* The photo booth strip (31 Dec 2026): the hostess picks three photos, moves and zooms each one in its frame, and the browser makes one
   strip of them in the look of a photo booth. The three photos never leave her phone: only the finished strip is sent (maker.js).
     var b = Booth(parent, { onchange: fn });   b.count()  0-3 · b.blob()  a Promise of the strip as a JPEG, or null while a frame is empty
     b.load(url)  puts a strip that is already saved back into the three frames · Booth.draw / Booth.size  the picture itself */
window.Booth=(function(){'use strict';
var W=640,H=1852,FR=[56,630,1204].map(function(y){return{x:36,y:y,w:568,h:540}}),SIDE=1500,MAX=300000;
function el(t,c,x,p){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;if(p)p.appendChild(e);return e}
function canvas(w,h){var c=document.createElement('canvas');c.width=w;c.height=h;return c}
function read(file){return new Promise(function(ok,no){var u=URL.createObjectURL(file),i=new Image();
 i.onload=function(){var w=i.naturalWidth,h=i.naturalHeight,k=Math.min(1,SIDE/Math.max(w,h));URL.revokeObjectURL(u);if(!w||!h)return no();
  try{var c=canvas(Math.max(1,Math.round(w*k)),Math.max(1,Math.round(h*k))),x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(i,0,0,c.width,c.height);ok(c)}catch(e){no()}};
 i.onerror=function(){URL.revokeObjectURL(u);no()};i.src=u})}
/* one frame: the part of the photo she chose, in w x h pixels */
function crop(s,w,h){var c=canvas(w,h),x=c.getContext('2d'),k=scale(s,w,h);x.imageSmoothingQuality='high';x.fillStyle='#777';x.fillRect(0,0,w,h);
 x.drawImage(s.c,w/2-s.x*s.c.width*k,h/2-s.y*s.c.height*k,s.c.width*k,s.c.height*k);return c}
function scale(s,w,h){return Math.max(w/s.c.width,h/s.c.height)*s.z}
function clamp(s){var k=scale(s,FR[0].w,FR[0].h),a=FR[0].w/2/k/s.c.width,b=FR[0].h/2/k/s.c.height;s.x=Math.min(1-a,Math.max(a,s.x));s.y=Math.min(1-b,Math.max(b,s.y))}
/* photo booth paper: black and white, light evened out between the three photos, warm print, darker corners, fine grain */
function tone(c,seed){var x=c.getContext('2d'),w=c.width,h=c.height,I=x.getImageData(0,0,w,h),d=I.data,n=w*h,L=new Float32Array(n),hist=new Uint32Array(256),i,v;
 for(i=0;i<n;i++){v=.36*d[i*4]+.5*d[i*4+1]+.14*d[i*4+2];L[i]=v;hist[v|0]++}
 var lo=0,hi=255,s=0;while(lo<90&&(s+=hist[lo])<n*.006)lo++;s=0;while(hi>150&&(s+=hist[hi])<n*.006)hi--;
 var sum=0;for(i=0;i<n;i+=7)sum+=Math.min(1,Math.max(0,(L[i]-lo)/(hi-lo)));var mean=sum/Math.ceil(n/7),g=Math.min(1.35,Math.max(.72,Math.log(.47)/Math.log(Math.min(.8,Math.max(.2,mean)))));
 var z=seed*7919+11,cx=w/2,cy=h/2,R=1/(cx*cx+cy*cy);
 for(i=0;i<n;i++){v=Math.pow(Math.min(1,Math.max(0,(L[i]-lo)/(hi-lo))),g);v=v+(v*v*(3-2*v)-v)*.55;
  var px=i%w-cx,py=(i/w|0)-cy,q=(px*px+py*py)*R;v*=1-.3*q*q;z=(z*16807)%2147483647;v=.045+v*.9+(z/2147483647-.5)*.045;v=v<0?0:v>1?1:v;
  d[i*4]=v*255;d[i*4+1]=v*251;d[i*4+2]=v*243}
 x.putImageData(I,0,0);return c}
function paper(x,w,h){var g=x.createLinearGradient(0,0,w,h);g.addColorStop(0,'#f8f5ef');g.addColorStop(1,'#ece7de');x.fillStyle=g;x.fillRect(0,0,w,h)}
function draw(shots){var c=canvas(W,H),x=c.getContext('2d');paper(x,W,H);
 FR.forEach(function(f,i){var p=crop(shots[i],f.w,f.h);if(!shots[i].printed)tone(p,i+1);x.drawImage(p,f.x,f.y);x.strokeStyle='rgba(30,22,18,.5)';x.lineWidth=2;x.strokeRect(f.x,f.y,f.w,f.h)});return c}
function jpeg(c,q){return new Promise(function(ok,no){c.toBlob(function(b){b&&b.type==='image/jpeg'?ok(b):no(new Error('no jpeg'))},'image/jpeg',q)}).then(function(b){return b.size>MAX&&q>.5?jpeg(c,q-.08):b})}

function make(p,o){var S=[null,null,null],at=-1,want=0,root=el('div','booth',null,p),st=el('div','booth-strip',null,root),side=el('div','booth-side',null,root),B=[],inp=el('input','',null,root),err;
 inp.type='file';inp.accept='image/*';inp.multiple=true;inp.hidden=true;
 FR.forEach(function(f,i){var b=el('button','booth-frame',null,st);b.type='button';b.style.top=f.y/H*100+'%';b.style.left=f.x/W*100+'%';b.style.width=f.w/W*100+'%';b.style.height=f.h/H*100+'%';
  var c=el('canvas','',null,b);c.width=426;c.height=405;el('span','','+',b);
  b.addEventListener('click',function(){if(b.moved){b.moved=0;return}if(!S[i])ask(i);else{at=i;paint()}});
  var P=null;b.addEventListener('pointerdown',function(e){if(!S[i]||at!==i)return;P=[e.clientX,e.clientY];b.moved=0;try{b.setPointerCapture(e.pointerId)}catch(x){}});
  b.addEventListener('pointermove',function(e){if(!P||!S[i])return;var dx=e.clientX-P[0],dy=e.clientY-P[1];if(!b.moved&&Math.abs(dx)+Math.abs(dy)<5)return;b.moved=1;P=[e.clientX,e.clientY];shift(i,dx/b.clientWidth*FR[i].w,dy/b.clientHeight*FR[i].h)});
  ['pointerup','pointercancel'].forEach(function(n){b.addEventListener(n,function(){if(P&&b.moved)tell();P=null})});
  b.addEventListener('keydown',function(e){var k={ArrowLeft:[14,0],ArrowRight:[-14,0],ArrowUp:[0,14],ArrowDown:[0,-14]}[e.key];if(k&&S[i]&&at===i){e.preventDefault();shift(i,k[0],k[1]);tell()}});B.push(b)});
 function shift(i,dx,dy){var s=S[i],k=scale(s,FR[i].w,FR[i].h);s.x-=dx/k/s.c.width;s.y-=dy/k/s.c.height;clamp(s);show(i)}
 function show(i){var c=B[i].firstChild,s=S[i];if(!s)return;var p=crop(s,c.width,c.height);if(!s.printed)tone(p,i+1);c.getContext('2d').drawImage(p,0,0)}
 function ask(i){want=i;inp.click()}
 function tell(){if(o.onchange)o.onchange()}
 inp.addEventListener('change',function(){var f=Array.prototype.slice.call(inp.files||[]);inp.value='';if(!f.length)return;var to=[want];
  for(var j=0;j<3;j++)if(j!==want&&!S[j])to.push(j);to.sort(function(a,b){return a===want?-1:b===want?1:a-b});f=f.slice(0,to.length);root.classList.add('busy');var bad=0,done=[];
  f.reduce(function(q,x,n){return q.then(function(){return read(x).then(function(c){var s={c:c,z:1,x:.5,y:c.height>c.width?.42:.5};clamp(s);S[to[n]]=s;done.push(to[n])},function(){bad++})})},Promise.resolve()).then(function(){root.classList.remove('busy');
   at=done.length?done[0]:at;paint();if(bad)fail('We can’t open '+(bad===1?'one of these pictures':'these pictures')+' here. Please choose a JPG or PNG photo.');if(done.length)tell()})});
 function fail(t){err.textContent=t;err.hidden=false}
 function btn(c,t,p,f){var b=el('button',c,t,p);b.type='button';b.addEventListener('click',f);return b}
 function count(){return S.filter(Boolean).length}
 function paint(){while(side.firstChild)side.removeChild(side.firstChild);var n=count();
  B.forEach(function(b,i){b.classList.toggle('full',!!S[i]);b.classList.toggle('on',at===i&&!!S[i]);b.setAttribute('aria-label',S[i]?'Photo '+(i+1)+(at===i?', selected: drag it to move it':', tap to move or zoom it'):'Choose photo '+(i+1));show(i)});
  if(!n){el('p','booth-lead','Pick three photos of you and your girls.',side);btn('wedc-btn wedc-primary','Choose three photos',side,function(){ask(0)});el('p','wedc-help','Choose them all at once, or tap a frame. We turn them into a black-and-white photo booth strip.',side)}
  else{if(at<0||!S[at])at=S[0]?0:S[1]?1:2;var s=S[at];el('p','booth-lead','Photo '+(at+1),side);el('p','wedc-help','Drag it in its frame to move it.',side);
   var l=el('label','booth-zoom','Zoom',side),r=el('input','',null,l);r.type='range';r.min=1;r.max=3;r.step=.02;r.value=s.z;r.addEventListener('input',function(){s.z=+r.value;clamp(s);show(at)});r.addEventListener('change',tell);
   var row=el('div','booth-row',null,side);btn('wedc-btn','Change photo',row,function(){ask(at)});
   if(at>0)btn('wedc-btn','Move up',row,function(){swap(at-1)});if(at<2)btn('wedc-btn','Move down',row,function(){swap(at+1)});
   btn('wedc-link','Remove this photo',side,function(){S[at]=null;at=-1;paint();tell()});
   if(n<3){el('p','booth-need',n===2?'One more photo and your strip is ready.':'Two more photos and your strip is ready.',side);btn('wedc-btn wedc-primary',n===2?'Add the last photo':'Add two photos',side,function(){ask(S.indexOf(null))})}
   else el('p','booth-ok','✓ Your strip is ready',side)}
  err=el('p','wedc-err',null,side);err.hidden=true;err.setAttribute('role','alert')}
 function swap(j){var t=S[at];S[at]=S[j];S[j]=t;at=j;paint();tell()}
 paint();
 return{count:count,blob:function(){return count()<3?Promise.resolve(null):jpeg(draw(S),.88)},
  load:function(b){return read(b).then(function(c){var k=c.width/W;FR.forEach(function(f,i){var m=canvas(Math.round((f.w-6)*k),Math.round((f.h-6)*k));m.getContext('2d').drawImage(c,(f.x+3)*k,(f.y+3)*k,(f.w-6)*k,(f.h-6)*k,0,0,m.width,m.height);S[i]={c:m,z:1,x:.5,y:.5,printed:1};clamp(S[i])});at=0;paint()})}}}
make.draw=draw;make.size=[W,H];return make})();
