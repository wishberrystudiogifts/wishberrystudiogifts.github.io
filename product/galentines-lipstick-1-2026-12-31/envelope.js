/* The envelope that opens the page: pink paper over the WHOLE screen, a velvet ribbon with a bow, a wax kiss. One tap: the two tails are
   pulled, the loops run into the knot, the ribbon slips away, the flap with the seal lifts, the lining slides down and the mirror stands IN the open
   envelope while the lipstick writes her name; then release() lets the envelope drop out of the way.
   Everything is drawn in ONE WebGL canvas (31 Dec 2026: the first version moved a dozen big page layers with filters and flickered on real
   screens), so each frame is complete. No WebGL: Envelope() returns null and the page starts at the mirror. api.at(t) = any moment. */
window.Envelope=function(host,opt){'use strict';
var G={"G":{"down":{"x":460,"y":600,"w":330,"h":2196},"top":{"x":460,"y":0,"w":330,"h":652},"up":{"x":480,"y":0,"w":280,"h":690},"left":{"x":0,"y":505,"w":646,"h":295},"right":{"x":646,"y":505,"w":644,"h":295},"seal":{"x":340,"y":1285,"w":560,"h":584}},"bow":{"L":{"b":[163,386,610,844],"t":[0.00391,0.49316,0.27686,0.77246]},"R":{"b":[639,382,1086,884],"t":[0.30273,0.49316,0.57568,0.7998]},"LT":{"b":[66,657,644,1417],"t":[0.00391,0.00391,0.35645,0.46777]},"RT":{"b":[619,655,1200,1437],"t":[0.37109,0.00391,0.72559,0.48145]},"K":{"b":[513,523,728,756],"t":[0.74219,0.00391,0.87354,0.146]}}},KX=621,KY=635,W=1290,H=2796,N=14,TAU=1.08,END=3.15,A='assets/';
var box=document.createElement('div');box.className='env';var cv=document.createElement('canvas');box.appendChild(cv);
var gl=null;try{gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:true,depth:false,stencil:false,powerPreference:'high-performance'})}catch(e){}
if(!gl)return null;
var hint=document.createElement('div');hint.className='ehint';hint.innerHTML='<span>Tap to open</span>';box.appendChild(hint);host.appendChild(box);
var FILES={poc:'env-pocket',flap:'env-flap',fsh:'env-flapsh',lin:'env-liner',down:'env-down',top:'env-top',up:'env-up',left:'env-left',right:'env-right',bow:'env-bow',seal:'env-seal'},T={},prog,U={},vb,NI,s=1,w=1,h=1,oy=0,sx=1,now=0,playing=0;
var c01=function(x){return x<0?0:x>1?1:x},sm=function(x){x=c01(x);return x*x*(3-2*x)},io=function(x){x=c01(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},ei=function(x){x=c01(x);return x*x},seg=function(t,a,b){return c01((t-a)/(b-a))};
function load(k){return new Promise(function(ok,no){var i=new Image();i.onload=function(){ok([k,i])};i.onerror=no;i.src=A+FILES[k]+'.webp'})}
function shader(t,x){var o=gl.createShader(t);gl.shaderSource(o,x);gl.compileShader(o);return o}
function init(L){prog=gl.createProgram();
 gl.attachShader(prog,shader(gl.VERTEX_SHADER,'attribute vec4 a;uniform vec2 v;uniform vec2 o;varying vec2 t;void main(){t=a.zw;vec2 p=(a.xy+o)/v;gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.);}'));
 gl.attachShader(prog,shader(gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 t;uniform sampler2D s;uniform vec4 c;uniform float b;void main(){vec4 q=b>0.?vec4(.13,.03,.08,1.)*texture2D(s,t,b).a:texture2D(s,t);gl_FragColor=vec4(q.rgb*c.rgb,q.a)*c.a;}'));
 gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw 0;gl.useProgram(prog);['v','o','c','b'].forEach(function(n){U[n]=gl.getUniformLocation(prog,n)});
 gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
 L.forEach(function(x){var t=T[x[0]]=gl.createTexture(),m=x[0]==='bow';gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,x[1]);if(m)gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,m?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)});
 vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);var l=gl.getAttribLocation(prog,'a');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,4,gl.FLOAT,false,0,0);
 var I=[],n=N+1;for(var y=0;y<N;y++)for(var x=0;x<N;x++){var a=y*n+x;I.push(a,a+1,a+n,a+1,a+n+1,a+n)}NI=I.length;gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)}
/* one textured sheet; f maps envelope units to screen pixels */
var buf=new Float32Array((N+1)*(N+1)*4);
function mesh(x0,y0,x1,y1,q,f){for(var y=0,i=0;y<=N;y++)for(var x=0;x<=N;x++){var a=x/N,b=y/N,p=f(x0+(x1-x0)*a,y0+(y1-y0)*b);buf[i++]=p[0];buf[i++]=p[1];buf[i++]=q[0]+(q[2]-q[0])*a;buf[i++]=q[1]+(q[3]-q[1])*b}return buf}
function draw(tex,m,shade,alpha,dx,dy,blur){gl.bindTexture(gl.TEXTURE_2D,T[tex]);gl.bufferData(gl.ARRAY_BUFFER,m,gl.DYNAMIC_DRAW);if(shade.length)gl.uniform4f(U.c,shade[0],shade[1],shade[2],alpha);else gl.uniform4f(U.c,1-(1-shade)*.62,1-(1-shade)*1.12,1-(1-shade)*.98,alpha);gl.uniform1f(U.b,blur||0);gl.uniform2f(U.o,dx||0,dy||0);gl.drawElements(gl.TRIANGLES,NI,gl.UNSIGNED_SHORT,0)}
var ALL=[0,0,1,1];
function rib(x,y){return[w/2+(x-W/2)*s,oy+y*s]}            /* ribbon, bow, seal: true proportions, centred */
function pap(x,y){return[x*sx,oy+y*s]}                     /* paper: as wide as the screen */
var AX={LT:[-.545,.838],RT:[.545,.838]},TL=860;
function bend(n,x,y,t){var dx=x-KX,dy=y-KY,u=io(seg(t,.02,.95)),v=ei(seg(t,.66,1.5)),r=Math.sqrt(dx*dx+dy*dy);
 if(n==='K'){var k=1+.08*Math.sin(Math.PI*seg(t,.05,.8))-sm(seg(t,.80,1.0));return rib(KX+dx*k,KY+dy*k)}
 if(n==='L'||n==='R'){var far=c01(r/430),q=c01(u*1.12-.10*(1-far)),g=1-q;return rib(KX+dx*g,KY+dy*g*(1-.22*q)+Math.sin(Math.PI*q)*26*far)}
 var a=AX[n],al=dx*a[0]+dy*a[1],pe=dx*-a[1]+dy*a[0],f=al/TL,g2=n==='LT'?-1:1,al2=al+Math.max(0,f)*u*620+v*3100,sw=Math.sin(Math.PI*c01(f)*.9)*Math.sin(Math.PI*seg(t,.02,1.2))*42*g2-u*18*f*g2,pe2=pe+sw;
 return rib(KX+al2*a[0]-pe2*a[1],KY+al2*a[1]+pe2*a[0])}
var rel=0,let_=0,held=0,HOLD=.17;
function at(t){now=t;if(!T.bow)return;t=t/TAU;gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2f(U.v,w,h);
 var f=io(seg(t,1.24,2.16)),d=io(seg(t,2.0,2.72)),fall=d*HOLD*h+ei(rel)*(h*(1-HOLD)+60),a=f*100,ra=a*Math.PI/180,down=function(x,y){var p=pap(x,y);p[1]+=fall;return p};
 if(rel>=1)return;
 if(a>0&&d<1)draw('lin',mesh(0,0,W,1640,ALL,function(x,y){var p=down(x,y);p[1]+=d*1750*s;return p}),1,1);
 if(d>0){for(var q=7;q>0;q--)draw('poc',mesh(0,0,W,H,ALL,down),1,.07*d,0,-(44+q*9)*s,.01);var ed=sm(seg(d,.0,.35));draw('poc',mesh(0,0,W,H,ALL,down),[4.2,.6,1.5],ed,0,-44*s,.01);for(q=1;q<4;q++)draw('poc',mesh(0,0,W,H,ALL,down),1,.10*ed,0,-q*7*s,.01)}   /* the lining along the opening, with its shadow on the mirror */
 draw('poc',mesh(0,0,W,H,ALL,down),1,1);
 if(a<89){var P=3000,flp=function(x,y){var z=y*Math.sin(ra),k=P/(P-z);return[w/2+(x*sx-w/2)*k,oy+y*Math.cos(ra)*k*s]};
  var so=(1-seg(a,24,80))*.5,ex=120/903*W,ey=120/903*W;draw('fsh',mesh(-ex,-ey,W+ex,1640+ey,ALL,pap),1,so,(4+a*.25)*s,(14+a*2.4)*s);
  draw('flap',mesh(0,0,W,1640,ALL,flp),1-.40*Math.sin(ra),1)}
 /* ribbon: one length leaves to the right, the other slides down */
 var half=Math.max(0,Math.ceil((w/s/W-1)/2-.001)),far=W/2+w/s/2+half*W+60,p=ei(seg(t,.80,1.42))*far*s,pv=ei(seg(t,.92,1.56))*(H+260)*s,soft=sm(seg(t,.60,.82)),g;
 if(t<1.56){g=G.G.down;draw('down',mesh(g.x,g.y,g.x+g.w,g.y+g.h,ALL,rib),1,1,0,pv);g=G.G.top;if(soft>0)draw('top',mesh(g.x,g.y,g.x+g.w,g.y+g.h,ALL,rib),1,soft,0,pv);g=G.G.up;if(soft<1)draw('up',mesh(g.x,g.y,g.x+g.w,g.y+g.h,ALL,rib),1,1-soft*soft,0,pv)}
 if(t<1.42){var m;for(var i=-half;i<=half;i++){m=Math.abs(i)%2;['left','right'].forEach(function(k){g=G.G[k];var x0=g.x,x1=g.x+g.w;if(m){x0=W-x0;x1=W-x1}draw(k,mesh(i*W+x0,g.y,i*W+x1,g.y+g.h,ALL,rib),1,1,p,0)})}}
 if(t<1.5){var up=1+Math.sin(Math.PI*seg(t,.02,1.1))*1.1,B={};['LT','RT','L','R','K'].forEach(function(k){var b=G.bow[k].b;B[k]=new Float32Array(mesh(b[0],b[1],b[2],b[3],G.bow[k].t,function(x,y){return bend(k,x,y,t)}))});
  ['LT','RT','L','R'].forEach(function(k){draw('bow',B[k],1,.40,13*up*s,21*up*s,4.4)});['LT','RT','L','R','K'].forEach(function(k){draw('bow',B[k],1,1)})}
 if(a<89){g=G.G.seal;var pr=1-.05*Math.sin(Math.PI*seg(t,0,.30)),mx=g.x+g.w/2,my=g.y+g.h/2;draw('seal',mesh(g.x,g.y,g.x+g.w,g.y+g.h,ALL,function(x,y){x=mx+(x-mx)*pr;y=my+(y-my)*pr;var z=y*Math.sin(ra),k=3000/(3000-z);return[w/2+(x-W/2)*s*k,oy+y*Math.cos(ra)*k*s]}),1-.12*Math.sin(ra),1)}}
function fit(){if(playing&&!held)return;var W0=box.clientWidth,H0=box.clientHeight;if(!W0||!H0)return;w=W0;h=H0;var narrow=w/h<.62;s=narrow?Math.max(w/W,h/H):h/2160;sx=w/W;oy=narrow?Math.min(0,(h-H*s)*(h/s<2100?.10:.5)):0;
 var d=Math.min(3,window.devicePixelRatio||1);d=Math.min(d,Math.sqrt(4.2e6/(w*h)));cv.width=Math.round(w*d);cv.height=Math.round(h*d);hint.style.top=Math.min(h-88,oy+s*2080)+'px';at(now)}
var api={el:box,release:function(){let_=1},at:at,fit:fit,end:END,ready:Promise.all(Object.keys(FILES).map(load)).then(function(L){init(L);fit();box.classList.add('in')}),
 play:function(cover,mirror,done){playing=1;box.classList.add('go');cover();var last=null,t=0,m=0;requestAnimationFrame(function f(n){var dt=last===null?0:Math.min(.034,(n-last)/1000);last=n;t+=dt;if(t>=END)t=END;if(let_&&t>=END)rel=Math.min(1,rel+dt/.75);if(!held||rel>0)at(t);held=t>=END;if(t>2.42&&!m){m=1;mirror()}
  if(rel<1)requestAnimationFrame(f);else{api.gone=1;box.remove();var l=gl.getExtension('WEBGL_lose_context');if(l)l.loseContext();if(done)done()}})}};
return api};
