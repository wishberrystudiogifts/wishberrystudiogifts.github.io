/* The envelope that opens the page: velvet ribbon, bow, wax kiss. One tap: the two tails are pulled, the loops run into the knot, the
   ribbon slips away, the flap with the seal lifts, the envelope drops and the mirror stands behind it. The bow is a small WebGL mesh
   (the photo itself bends, nothing fades); without WebGL the bow is a still picture that leaves with the ribbon. Envelope.at(t) = any moment. */
window.Envelope=function(host,opt){'use strict';
var G={"G":{"down":{"x":460,"y":600,"w":330,"h":2196},"top":{"x":460,"y":0,"w":330,"h":652},"up":{"x":480,"y":0,"w":280,"h":690},"left":{"x":0,"y":505,"w":646,"h":295},"right":{"x":646,"y":505,"w":644,"h":295},"seal":{"x":340,"y":1285,"w":560,"h":584}},"bow":{"L":{"b":[197,420,576,810],"t":[0.00391,0.57617,0.2998,0.88086]},"R":{"b":[673,416,1052,850],"t":[0.32227,0.57617,0.61816,0.91504]},"LT":{"b":[100,691,610,1383],"t":[0.00391,0.00391,0.40234,0.54492]},"RT":{"b":[653,689,1166,1403],"t":[0.41406,0.00391,0.81445,0.56152]},"K":{"b":[547,557,694,722],"t":[0.83008,0.00391,0.94531,0.13281]}}},KX=621,KY=635,W=1290,H=2796,A='assets/',box=document.createElement('div');box.className='env';host.appendChild(box);
var st=document.createElement('div');st.className='est';box.appendChild(st);
function im(n,c,g,p){var i=new Image();i.alt='';i.className=c;i.src=A+n;if(g){i.style.left=g.x+'px';i.style.top=g.y+'px';i.style.width=g.w+'px';i.style.height=g.h+'px'}(p||st).appendChild(i);return i}
var body=document.createElement('div');body.className='ebody';st.appendChild(body);
im('env-liner.webp','lin',{x:0,y:0,w:W,h:1640},body);im('env-pocket.webp','poc',{x:0,y:0,w:W,h:H},body);
var fs=im('env-flap.webp','fsh',{x:0,y:0,w:W,h:1640},body),fl=document.createElement('div');fl.className='eflap';st.appendChild(fl);im('env-flap.webp','',{x:0,y:0,w:W,h:1640},fl);var dk=document.createElement('i');fl.appendChild(dk);
var S={};['down','top','up','left','right'].forEach(function(n){S[n]=im('env-'+n+'.webp','str',G.G[n])});
var oc=document.createElement('i');oc.className='eocc';st.appendChild(oc);S.left.style.width=G.G.left.w+3+'px';var cv=document.createElement('canvas');cv.className='ebow';box.appendChild(cv);
var top=document.createElement('div');top.className='est etop';box.appendChild(top);var sl=document.createElement('div');sl.className='eflap';top.appendChild(sl);var wx=im('env-seal.webp','',G.G.seal,sl);
var hint=document.createElement('div');hint.className='ehint';hint.innerHTML='<span>Tap to open</span>';box.appendChild(hint);
var gl=null,prog,vb,ib,NI,tex,atlas=new Image(),s=1,ox=0,oy=0,dpr=1,T=0,N=12,ORDER=['LT','RT','L','R','K'];
var need=[].slice.call(box.querySelectorAll('img')).concat(atlas);atlas.src=A+'env-bow.webp';
function ready(i){return i.decode?i.decode().catch(function(){}):new Promise(function(r){if(i.complete)r();else i.onload=i.onerror=r})}
var c01=function(x){return x<0?0:x>1?1:x},io=function(x){x=c01(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},ei=function(x){x=c01(x);return x*x*(1.6*x-.6+ (1-x)*.6)},seg=function(t,a,b){return c01((t-a)/(b-a))};
function setup(){try{gl=cv.getContext('webgl',{premultipliedAlpha:true,alpha:true,antialias:true})}catch(e){}if(!gl)return;
 function sh(t,x){var o=gl.createShader(t);gl.shaderSource(o,x);gl.compileShader(o);return o}
 prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,'attribute vec4 a;uniform vec4 v;uniform vec2 o;varying vec2 t;void main(){t=a.zw;vec2 p=(a.xy+o)*v.xy+v.zw;gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.);}'));
 gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 t;uniform sampler2D s;uniform float d;void main(){gl_FragColor=d>0.?vec4(.13,.03,.08,1.)*texture2D(s,t,3.6).a*d:texture2D(s,t);}'));
 gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){gl=null;return}gl.useProgram(prog);
 tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,atlas);gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);var l=gl.getAttribLocation(prog,'a');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,0,0);
 var I=[],n=N+1;for(var y=0;y<N;y++)for(var x=0;x<N;x++){var a=y*n+x;I.push(a,a+1,a+n,a+1,a+n+1,a+n)}NI=I.length;ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)}
var AX={LT:[-.545,.838],RT:[.545,.838]},TL=860;
/* where a point of the bow is at time t */
function bend(n,x,y,t){var dx=x-KX,dy=y-KY,u=io(seg(t,.04,.92)),v=ei(seg(t,.62,1.45)),r=Math.sqrt(dx*dx+dy*dy);
 if(n==='K'){var k=seg(t,.8,1.02);k=1+.10*Math.sin(Math.PI*seg(t,.05,.8))-k*1.1;if(k<0)k=0;return[KX+dx*k,KY+dy*k+v*500]}
 if(n==='L'||n==='R'){var far=c01(r/430),q=c01(u*1.12-.10*(1-far)),g=1-q,w=Math.sin(Math.PI*q)*16*far;   /* the loop runs into the knot, its outer end first turning down */
  var px=dx*g,py=dy*g*(1-.22*q)+w*1.6;return[KX+px,KY+py]}
 var a=AX[n],al=dx*a[0]+dy*a[1],pe=dx*-a[1]+dy*a[0],f=al/TL,sg=n==='LT'?-1:1;
 var al2=al+Math.max(0,f)*u*620+v*(2500+300*f),sw=Math.sin(Math.PI*c01(f)*.9)*Math.sin(Math.PI*seg(t,.04,1.2))*46*sg-u*18*f*sg,pe2=pe*(1-.08*u*Math.sin(Math.PI*c01(f)))+sw;
 return[KX+al2*a[0]-pe2*a[1],KY+al2*a[1]+pe2*a[0]]}
function bow(t){if(!gl)return;gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);if(t>1.5)return;
 var uv=gl.getUniformLocation(prog,'v'),uo=gl.getUniformLocation(prog,'o'),ud=gl.getUniformLocation(prog,'d'),n=N+1,B={};gl.uniform4f(uv,s/box.clientWidth,s/box.clientHeight,ox/box.clientWidth,oy/box.clientHeight);
 ORDER.forEach(function(k){var g=G.bow[k],b=g.b,q=g.t,d=new Float32Array(n*n*4),i=0;for(var y=0;y<n;y++)for(var x=0;x<n;x++){var fx=x/N,fy=y/N,p=bend(k,b[0]+(b[2]-b[0])*fx,b[1]+(b[3]-b[1])*fy,t);d[i++]=p[0];d[i++]=p[1];d[i++]=q[0]+(q[2]-q[0])*fx;d[i++]=q[1]+(q[3]-q[1])*fy}B[k]=d});
 var up=1+Math.sin(Math.PI*seg(t,.04,1.1))*1.2;
 [1,0].forEach(function(shadow){ORDER.forEach(function(k){if(shadow&&k==='K')return;gl.bufferData(gl.ARRAY_BUFFER,B[k],gl.DYNAMIC_DRAW);gl.uniform1f(ud,shadow?.40:0);gl.uniform2f(uo,shadow?13*up:0,shadow?21*up:0);gl.drawElements(gl.TRIANGLES,NI,gl.UNSIGNED_SHORT,0)})})}
function fit(){var w=box.clientWidth,h=box.clientHeight;if(!w)return;var wide=w/h>.66;s=wide?h/2150:Math.max(w/W,h/H);ox=(w-W*s)/2;oy=wide?0:Math.min(0,(h-H*s)*(h/s<2050?.10:.5));box.classList.toggle('wide',wide);
 [st,top].forEach(function(e){e.style.transform='translate('+ox+'px,'+oy+'px) scale('+s+')'});dpr=Math.min(2,window.devicePixelRatio||1);cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);
 hint.style.top=(wide?h-86:Math.min(h-104,oy+s*2120))+'px';at(T)}
function at(t){T=t;var p=ei(seg(t,.70,1.40)),f=io(seg(t,1.20,2.20)),d=seg(t,2.0,2.95);d=d*d*(3-2*d)*d;
 var pv=ei(seg(t,.86,1.52)),soft=seg(t,.62,.84);S.left.style.transform=S.right.style.transform='translateX('+(Math.max(1960,box.clientWidth/s/2+800)*p)+'px)';S.top.style.transform=S.up.style.transform=S.down.style.transform='translateY('+(2950*pv)+'px)';S.top.style.opacity=soft;oc.style.opacity=1-seg(t,.45,.85);S.up.style.opacity=1-soft*soft;
 var a=f*112,r='perspective(3000px) rotateX('+a+'deg)',press=1-.05*Math.sin(Math.PI*seg(t,0,.3));fl.style.transform=r;sl.style.transform=r;wx.style.transform='scale('+press+')';dk.style.opacity=Math.sin(Math.min(90,a)*Math.PI/180)*.42;
 fl.style.visibility=sl.style.visibility=a>=89?'hidden':'visible';fs.style.opacity=(1-seg(a,20,80))*.55;fs.style.transform='translate('+(4+a*.25)+'px,'+(14+a*2.2)+'px)';
 var y='translateY('+(d*Math.max(H,box.clientHeight/s+200))+'px)';body.style.transform=y;box.style.background='transparent';bow(t);if(!gl){cv.style.opacity=1-seg(t,.1,.7)}}
var api={el:box,at:at,fit:fit,len:3.0,ready:Promise.all(need.map(ready)).then(function(){setup();fit();if(!gl){var x=cv.getContext('2d');if(x){x.setTransform(s*dpr,0,0,s*dpr,ox*dpr,oy*dpr);ORDER.forEach(function(k){var g=G.bow[k],b=g.b,q=g.t;x.drawImage(atlas,q[0]*1024,q[1]*1024,(q[2]-q[0])*1024,(q[3]-q[1])*1024,b[0],b[1],b[2]-b[0],b[3]-b[1])})}}box.classList.add('in')}),
 play:function(onMirror,onEnd){box.classList.add('go');var t0=null,m=0;requestAnimationFrame(function f(n){if(t0===null)t0=n;var t=(n-t0)/1000;at(Math.min(t,3));if(t>2.3&&!m){m=1;onMirror()}if(t<3)requestAnimationFrame(f);else{api.gone=1;box.remove();if(gl){var l=gl.getExtension('WEBGL_lose_context');if(l)l.loseContext()}if(onEnd)onEnd()}})}};
return api};
