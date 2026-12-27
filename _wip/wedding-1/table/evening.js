/* "A Seat at the Long Table": one photo, one WebGL canvas. Day falls into night (n 0..1), candles light the table, the ten bulbs over the arch
   are separate lights (bulbs: ten values, 1 = fully on), stars, fireflies, a breeze in the arch, the camera can come closer (zoom).
   WBEvening.start(canvas, {photo, mask, sheet, spec}) -> draw(t, {n, zoom, bulbs, flame}). Masks and spec: make_masks.py */
window.WBEvening = (function () {
  'use strict';
  var vw = 0, vh = 0, TAU = Math.PI * 2, FR = 3, gl, U = {}, S, fire, fx, light, box, texF, NF;
  var VS = 'attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;v.y=1.-v.y;gl_Position=vec4(a,0.,1.);}';
  function FS(S) { var v2 = function (a) { return 'vec2(' + a[0].toFixed(1) + ',' + a[1].toFixed(1) + ')'; }, Lt = S.light, dw = S.dark_window; return `precision highp float; varying vec2 v; uniform sampler2D P,F,M; uniform vec2 SZ; uniform vec4 B; uniform float t,n,zoom,gust,dim; uniform vec3 fl[NF]; uniform float lum[NF]; uniform vec3 bu[NB]; uniform vec4 ff[14];
  float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
  float bump(vec2 p,vec2 c,float r){vec2 d=(p-c)/r;return exp(-dot(d,d));}
  void main(){
    vec2 c=${v2(S.camera)}, p=c+(v*SZ-c)/zoom; vec3 m=texture2D(M,p/SZ).rgb;
    vec2 w=vec2(ns(p*.022+vec2(t*.6,t*.2)),ns(p*.022+vec2(7.-t*.3,t*.5)))-.5;                 // breeze in the arch and the low flowers
    vec3 o=texture2D(P,(p+w*4.6*m.g*(.5+.9*gust))/SZ).rgb; float L=dot(o,vec3(.3,.59,.11)); vec3 lin=o*o;
    float sky=m.b, hor=exp(-pow((p.y-${S.horizon.toFixed(1)})/130.,2.));                         // night: cool and dark, the last glow stays low in the sky
    vec3 cool=mix(vec3(.050,.066,.115),vec3(.036,.058,.150),sky)+vec3(.16,.066,.050)*hor*sky;
    float mid=4.*n*(1.-n)*sky; vec3 dusk=lin*mix(vec3(.62,.62,.98),vec3(1.20,.98,.72),clamp(hor*1.15,0.,1.));      // half-way the sky goes through lilac and peach, never grey
    vec3 col=mix(lin,mix(vec3(L*L),lin,.62)*cool*1.25,n); col=mix(col,dusk*mix(1.,.62,n),mid*.80);
    vec2 d=(p-vec2(${Lt[0].toFixed(1)},${Lt[1].toFixed(1)}))/vec2(${Lt[2].toFixed(1)},p.y>${Lt[1].toFixed(1)}?${Lt[3].toFixed(1)}:${Lt[4].toFixed(1)}); float dd=dot(d,d), all=0., near=0., air=0., wide=0.;
    for(int i=0;i<NF;i++){ all+=lum[i]; near+=lum[i]*bump(p,fl[i].xy+vec2(0.,26.),70.); air+=lum[i]*bump(p,fl[i].xy,38.); wide+=lum[i]*bump(p,fl[i].xy,150.); }
    all/=float(NF); float lit=all*(1./(1.+2.6*dd+2.4*dd*dd)); vec3 warm=vec3(1.,.50,.20);
    col+=lin*warm*m.r*(lit*1.75+near*.42)*n;                                          // candle light on linen, wood, flowers, glass
    col+=lin*warm*m.g*(1.-m.r)*all*exp(-pow((p.y-FEET)/210.,2.))*.35*n;                         // and on the feet of the arch
    col+=vec3(1.,.42,.13)*(air*.045+wide*.009)*n;
    col*=dim;                                                                                  // while the letter is read; the bulbs and the flames stay as they are
    // the bulbs: glass, halo, and their light on the arch, the chairs and the table
    float ba=0.; for(int i=0;i<NB;i++){ ba+=bu[i].z/float(NB); vec2 q=p-bu[i].xy; float r2=dot(q,q); if(r2<14400.){ float core=smoothstep(12.,6.,length(q*vec2(1.,.82))), b=bu[i].z; col=mix(col,lin*mix(vec3(.30,.25,.20)*(1.-.75*n),vec3(1.15,1.,.82),min(b,1.)),core); 
      col+=vec3(1.,.52,.19)*b*(exp(-r2/90.)*.55+exp(-r2/520.)*.16+exp(-r2/3000.)*.040)*(.35+.65*n); } }
    float up=0.; for(int i=0;i<NB;i++) up+=bu[i].z*bump(p,vec2(bu[i].x,ARCHY),150.); 
    col+=lin*vec3(1.,.62,.32)*ba*n*(m.g*(1.-m.r)*(up*.34+.10)+ .085*(1.-m.b)*exp(-pow((p.y-FEET-40.)/520.,2.)));
    ${S.windows.map(function (w, i) { return `{ float e=1.-smoothstep(.75,1.15,length((p-${v2(w)})/${v2([w[2], w[3]])})), g=.95+.05*sin(t*1.3+${i}.); col=mix(col,lin*vec3(1.45,1.15,.8)*g,e*n*smoothstep(.12,.30,o.r-o.b)); col+=vec3(1.,.45,.13)*bump(p,${v2(w)},32.)*.10*n*g; }`; }).join('\n    ')}
    { vec2 q=abs(p-${v2(dw)})/${v2([dw[2], dw[3]])}; float e=(1.-smoothstep(.7,1.2,max(q.x,q.y)))*smoothstep(.35,.75,n); col=mix(col,vec3(.85,.42,.12),e*.85); col+=vec3(1.,.45,.13)*bump(p,${v2(dw)},22.)*.07*smoothstep(.35,.75,n); }
    if(m.b>.02){ vec2 g=floor(p/26.), r=vec2(h1(g+3.1),h1(g+8.7)), q=p-(g+.15+.7*r)*26.; float s=h1(g+1.7);   // stars
      col+=vec3(.8,.88,1.)*step(.80,s)*exp(-dot(q,q)/(.6+1.6*fract(s*91.)))*(.55+.45*sin(t*(1.+3.*r.x)+s*40.))*(.25+.75*fract(s*57.))*smoothstep(.45,1.,n)*(1.-smoothstep(STARS*.4,STARS,p.y))*m.b; }
    for(int i=0;i<14;i++){ vec2 q=p-ff[i].xy; float r2=dot(q,q); if(r2<3600.){ float z=ff[i].z; col+=(vec3(1.,.92,.45)*exp(-r2/(13.*z*z))*1.2+vec3(.70,.72,.16)*exp(-r2/(290.*z*z))*.13)*ff[i].w; } }
    vec2 f=(p-B.xy)/B.zw; if(f.x>0.&&f.y>0.&&f.x<1.&&f.y<1.){ vec3 a=texture2D(F,f).rgb; col+=a*a; }
    col*=1.-.54*n*smoothstep(.34,.80,length((v-.5)*vec2(1.,.9)));
    col=col/(1.+max(0.,max(col.r,max(col.g,col.b))-1.)); col=sqrt(max(col,0.));
    col+=(h1(v*SZ+fract(t)*61.)-.5)*.014; gl_FragColor=vec4(col,1.);                             // film grain, hides banding in the dark
  }`.replace(/NF/g, S.flames.length).replace(/NB/g, S.bulbs.length).replace(/ARCHY/g, S.arch[0].toFixed(1)).replace(/FEET/g, S.arch[1].toFixed(1)).replace(/STARS/g, (S.horizon - 35).toFixed(1)); }
  function load(u) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = u; }); }
  function canvas(w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
  function wave(t, seed, l) { for (var s = 0, i = 0; i < l.length; i++) s += l[i][1] * Math.sin(TAU * l[i][0] * t + seed * (i * 1.7 + 2.3) + i); return s; }
  function tex(unit) { var x = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, x); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); }); return x; }
  async function start(cv, o) {
    S = o.spec; var im = await load(o.photo), sh = await load(o.sheet), mk = await load(o.mask), H = S.h - S.below;
    var base = canvas(S.sceneW, S.sceneH), b = base.getContext('2d'); b.drawImage(im, 0, 0, S.sceneW, S.sceneH);
    light = [];
    S.flames.forEach(function (f, i) {                                    // the photo without flames; the light of each flame on black
      var x = Math.round(f.x) - S.w / 2, y = Math.round(f.y) - H, back = canvas(S.w, S.h), c = back.getContext('2d'); c.drawImage(sh, 0, i * S.h, S.w, S.h, 0, 0, S.w, S.h);
      var org = b.getImageData(x, y, S.w, S.h), cl = c.getImageData(0, 0, S.w, S.h), d = new ImageData(S.w, S.h);
      for (var k = 0; k < d.data.length; k += 4) { for (var j = 0; j < 3; j++) { var A = org.data[k + j] / 255, C = cl.data[k + j] / 255; d.data[k + j] = Math.sqrt(Math.max(0, A * A - C * C)) * 255; } if (k / 4 / S.w >= H - 3) d.data[k] = d.data[k + 1] = d.data[k + 2] = 0; d.data[k + 3] = 255; }
      var one = canvas(S.w, S.h), big = canvas(S.w * 4, S.h * 4); one.getContext('2d').putImageData(d, 0, 0); var g = big.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(one, 0, 0, big.width, big.height); light.push(big);
      b.drawImage(back, 0, 0, S.w, H - 3, x, y, S.w, H - 3);
    });
    var xs = S.flames.map(function (f) { return f.x; }), ys = S.flames.map(function (f) { return f.y; });
    box = [Math.floor(Math.min.apply(0, xs)) - 60, Math.floor(Math.min.apply(0, ys)) - 80]; box.push(Math.ceil(Math.max.apply(0, xs)) + 60 - box[0], Math.ceil(Math.max.apply(0, ys)) + 12 - box[1]);
    fire = canvas(box[2] * FR, box[3] * FR); fx = fire.getContext('2d');
    gl = cv.getContext('webgl', { antialias: false, preserveDrawingBuffer: !!o.keep, powerPreference: 'low-power', alpha: false });
    if (!gl) throw Error('no webgl'); var pr = gl.createProgram(); [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS(S)]].forEach(function (s) { var o = gl.createShader(s[0]); gl.shaderSource(o, s[1]); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); });
    gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    ['P', 'F', 'SZ', 'B', 't', 'n', 'zoom', 'gust', 'fl', 'lum', 'M', 'bu', 'ff', 'dim'].forEach(function (k) { U[k] = gl.getUniformLocation(pr, k); });
    tex(0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, base); texF = tex(1); tex(2); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, mk); gl.uniform1i(U.M, 2);
    gl.uniform1i(U.P, 0); gl.uniform1i(U.F, 1); gl.uniform2f(U.SZ, S.sceneW, S.sceneH); gl.uniform4f.apply(gl, [U.B].concat(box)); return function (t, q) { if (gl.drawingBufferWidth !== vw || gl.drawingBufferHeight !== vh) { vw = gl.drawingBufferWidth; vh = gl.drawingBufferHeight; gl.viewport(0, 0, vw, vh); } draw(t, q); };
  }
  function draw(t, o) {
    var H = S.h - S.below, fl = [], lu = [], bs = [], fs = [], n = o.n, boost = o.flame || 1, G = Math.pow(.5 + .5 * wave(t, 4, [[.11, .65], [.23, .35]]), 2);
    fx.globalCompositeOperation = 'source-over'; fx.globalAlpha = 1; fx.fillStyle = '#000'; fx.fillRect(0, 0, fire.width, fire.height); fx.globalCompositeOperation = 'lighter';
    S.flames.forEach(function (f, i) {
      var tt = t - i * .16, gust = Math.pow(.5 + .5 * wave(tt, 4, [[.11, .65], [.23, .35]]), 2), lean = 6 * gust * (.55 + .45 * wave(tt, 1.1, [[.5, .6], [.9, .4]])) + 2 * wave(t, 5 + i * 3.1, [[.38, .55], [.75, .3], [1.6, .15]]);
      var rip = .5 + 1.4 * gust, tall = 1.06 + .10 * wave(t, 9 + i * 2.3, [[.63, .45], [1.5, .3], [3.9, .25]]) - .15 * gust, lum = .93 + .10 * wave(t, 13 + i * 1.9, [[.88, .35], [2.6, .35], [5.6, .3]]) - .16 * gust; lum *= boost; tall *= 1 + (boost - 1) * .8;
      var up = f.height, foot = Math.round(f.y) - box[1], mid = f.x - Math.round(f.x) + S.w / 2, left = Math.round(f.x) - S.w / 2 - box[0], slim = 1 + (1 - tall) * .4; fx.globalAlpha = Math.max(.5, Math.min(1, lum + .06));
      for (var y = Math.floor((foot - H * tall) * FR); y < (foot + 1) * FR; y++) {
        var a = (foot - (y + .5) / FR) / up, src = H - a * up / (a > 0 ? tall : 1), k = Math.max(0, Math.min(a, 1.7)); if (src < 0) continue;
        var dx = lean * Math.pow(k, 1.75) + rip * k * Math.sin(TAU * (2.4 * t - k * .6) + i * 2), wide = 1 + (slim - 1) * Math.min(1, k * 2);
        fx.drawImage(light[i], 0, Math.max(0, src * 4 - 2 / FR), S.w * 4, 4 / FR, (left + mid + dx - mid * wide) * FR, y, S.w * wide * FR, 1);
      }
      fl.push(f.x + lean * .4, f.y - up * .5, 0); lu.push(lum);
    });
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texF); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, fire);
    gl.uniform1f(U.t, t); gl.uniform1f(U.n, o.n); gl.uniform1f(U.dim, o.dim === undefined ? 1 : o.dim); gl.uniform1f(U.zoom, o.zoom || 1); gl.uniform1f(U.gust, G); gl.uniform3fv(U.fl, fl); gl.uniform1fv(U.lum, lu); 
    S.bulbs.forEach(function (b, i) { bs.push(b[0], b[1], (o.bulbs ? o.bulbs[i] : 1) * (1 + .03 * wave(t, i * 2.1, [[.31, .6], [.77, .4]]))); });
    for (var i = 0; i < 14; i++) {                                        // fireflies over the lawn and beside the table
      var h = function (k) { var x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }, a = h(1), b = h(2), e = h(3), q = Math.max(0, Math.min(1, (n - .30 - .4 * a) / .25));
      var col = i % 7, side = i % 2 ? 1 : -1;                               // one per place over the lawn, left and right of the table, never in a heap
      fs.push(S.camera[0] + side * S.sceneW * (.13 + (col + .5) / 7 * .35) + 34 * Math.sin(t * (.25 + .3 * b) + i) + 14 * Math.sin(t * .9 + i * 2), S.meadow[0] + (S.meadow[1] - S.meadow[0]) * ((i * 5 + 2) % 14 + .5) / 14 + 22 * Math.sin(t * (.33 + .25 * e) + i * 1.7) + 9 * Math.sin(t * 1.1 + i), .7 + .8 * b, Math.pow(Math.max(0, Math.sin(t * (.6 + .4 * e) + i * 2.4)), 2.2) * q * q * (3 - 2 * q));
    }
    gl.uniform3fv(U.bu, bs); gl.uniform4fv(U.ff, fs); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { start: start };
})();
