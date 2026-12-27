/* The living Tuscan evening: one photo, one WebGL canvas. Night falls (n 0..1), the candles light the table, the villa's windows, stars and
   fireflies come on, leaves move in the breeze, the camera can come closer (zoom). No video, no second photo.
   WBLiving.start(canvas, photoUrl, sheetUrl, spec) -> draw(t, {n, zoom}). Sheet: ../candles/make_sheet.py */
window.WBLiving = (function () {
  'use strict';
  var TAU = Math.PI * 2, FR = 3, gl, U = {}, S, fire, fx, light, box, texF;
  var VS = 'attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;v.y=1.-v.y;gl_Position=vec4(a,0.,1.);}';
  var FS = `precision highp float; varying vec2 v; uniform sampler2D P,F; uniform vec2 SZ; uniform vec4 B; uniform float t,n,zoom,gust; uniform vec3 fl[3]; uniform float lum[3];
  float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
  float el(vec2 p,vec2 c,vec2 r){return 1.-smoothstep(.72,1.05,length((p-c)/r));}
  float bump(vec2 p,vec2 c,float r){vec2 d=(p-c)/r;return exp(-dot(d,d));}
  void main(){
    vec2 c=vec2(565.,850.), p=c+(v*SZ-c)/zoom;
    // leaves in the breeze
    float bush=max(el(p,vec2(985.,705.),vec2(165.,105.)),max(el(p,vec2(330.,785.),vec2(95.,48.)),el(p,vec2(140.,745.),vec2(140.,70.))));
    float flo=el(p,vec2(560.,905.),vec2(128.,78.));
    vec2 w=vec2(ns(p*.018+vec2(t*.55,t*.2)),ns(p*.018+vec2(7.-t*.3,t*.5)))-.5, w2=vec2(ns(p*.035+vec2(t*.8,3.)),ns(p*.035+vec2(9.,t*.7)))-.5;
    vec2 q=p+(w*9.*bush+w2*4.2*flo)*(.55+.9*gust);
    vec3 o=texture2D(P,q/SZ).rgb; float L=dot(o,vec3(.3,.59,.11));
    vec3 lin=o*o;                                                         // light adds up in linear space
    // night: cool and dark, the last glow stays low in the sky
    float sky=1.-smoothstep(380.,470.,p.y), hor=exp(-pow((p.y-430.)/110.,2.));
    vec3 cool=mix(vec3(.050,.066,.115),vec3(.040,.066,.170),sky)+vec3(.13,.055,.045)*hor*sky;
    vec3 nightc=mix(vec3(L*L),lin,.62)*cool*1.25;
    vec3 col=mix(lin,nightc,n);
    // candle light on the linen, the wood, the flowers and the glasses
    float table=smoothstep(890.,935.,p.y), obj=max(max(max(el(p,vec2(562.,945.),vec2(150.,125.)),el(p,vec2(455.,865.),vec2(62.,52.))),max(el(p,vec2(395.,960.),vec2(48.,130.)),el(p,vec2(727.,955.),vec2(48.,130.)))),el(p,vec2(566.,815.),vec2(105.,120.)))*smoothstep(.16,.42,L);
    float lit=0.; for(int i=0;i<3;i++){ vec2 b=vec2(fl[i].x,960.); vec2 d=(p-b)/vec2(300.,p.y>960.?430.:140.); lit+=lum[i]/(1.+3.2*dot(d,d)+3.*pow(dot(d,d),2.)); }
    lit/=3.; float near=0.; for(int i=0;i<3;i++) near+=lum[i]*bump(p,fl[i].xy+vec2(0.,20.),75.);
    float on=max(table,obj); vec3 warm=vec3(1.,.50,.20);
    col+=lin*warm*on*(lit*1.6+near*.6)*(.10+.90*n);
    // the air around the flames
    for(int i=0;i<3;i++) col+=vec3(1.,.42,.13)*(bump(p,fl[i].xy,46.)*.055+bump(p,fl[i].xy,150.)*.016)*lum[i]*(.25+.75*n);
    // the villa's windows
    float win=smoothstep(.30,.52,o.r-o.b)*(max(el(p,vec2(695.,497.),vec2(20.,24.)),el(p,vec2(790.,498.),vec2(20.,24.))));
    float wf=.95+.05*sin(t*1.3); col=mix(col,lin*vec3(1.55,1.25,.9)*wf,win*n);
    col+=vec3(1.,.45,.13)*(bump(p,vec2(695.,497.),34.)+bump(p,vec2(790.,498.),34.))*.10*n*wf;
    // stars, brighter higher up
    vec2 g=floor(p/26.), r=vec2(h1(g+3.1),h1(g+8.7)); float s=h1(g+1.7);
    float star=step(.80,s)*exp(-dot(p-(g+.15+.7*r)*26.,p-(g+.15+.7*r)*26.)/(.6+1.6*fract(s*91.)))*(.55+.45*sin(t*(1.+3.*r.x)+s*40.));
    col+=vec3(.8,.88,1.)*star*(.25+.75*fract(s*57.))*smoothstep(.45,1.,n)*(1.-smoothstep(130.,370.,p.y));
    // fireflies
    for(int i=0;i<18;i++){ float k=float(i), a=h1(vec2(k,2.)), b=h1(vec2(k,5.)), e=h1(vec2(k,9.));
      vec2 m=vec2(60.+1030.*a+55.*sin(t*(.25+.3*b)+k)+22.*sin(t*.9+k*2.), 640.+430.*b*b+34.*sin(t*(.33+.25*e)+k*1.7)+12.*sin(t*1.1+k));
      float sz=.8+.9*b, bl=pow(max(0.,sin(t*(.75+.5*e)+k*2.4)),2.2)*smoothstep(.30+.4*a,.55+.4*a,n);
      col+=(vec3(1.,.92,.45)*bump(p,m,3.6*sz)*1.2+vec3(.70,.72,.16)*bump(p,m,17.*sz)*.13)*bl; }
    // the flames themselves
    vec2 f=(p-B.xy)/B.zw; if(f.x>0.&&f.y>0.&&f.x<1.&&f.y<1.){ vec3 a=texture2D(F,f).rgb; col+=a*a; }
    vec2 vg=(v-.5)*vec2(1.,.9); col*=1.-(.25+.35*n)*smoothstep(.30,.78,length(vg));
    col=col/(1.+max(0.,max(col.r,max(col.g,col.b))-1.)); col=sqrt(max(col,0.));
    col+=(h1(v*SZ+fract(t)*61.)-.5)*.014;                                 // film grain, hides banding in the dark
    gl_FragColor=vec4(col,1.);
  }`;
  function load(u) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = u; }); }
  function canvas(w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
  function wave(t, seed, l) { for (var s = 0, i = 0; i < l.length; i++) s += l[i][1] * Math.sin(TAU * l[i][0] * t + seed * (i * 1.7 + 2.3) + i); return s; }
  function tex(unit) { var x = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, x); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); }); return x; }
  async function start(cv, photo, sheetUrl, spec) {
    S = spec; var im = await load(photo), sh = await load(sheetUrl), H = S.h - S.below;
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
    gl = cv.getContext('webgl', { antialias: false, preserveDrawingBuffer: true, alpha: false });
    var pr = gl.createProgram(); [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]].forEach(function (s) { var o = gl.createShader(s[0]); gl.shaderSource(o, s[1]); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); });
    gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
    ['P', 'F', 'SZ', 'B', 't', 'n', 'zoom', 'gust', 'fl', 'lum'].forEach(function (k) { U[k] = gl.getUniformLocation(pr, k); });
    tex(0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, base); texF = tex(1);
    gl.uniform1i(U.P, 0); gl.uniform1i(U.F, 1); gl.uniform2f(U.SZ, S.sceneW, S.sceneH); gl.uniform4f.apply(gl, [U.B].concat(box)); gl.viewport(0, 0, cv.width, cv.height);
    return draw;
  }
  function draw(t, o) {
    var H = S.h - S.below, fl = [], lu = [], G = Math.pow(.5 + .5 * wave(t, 4, [[.11, .65], [.23, .35]]), 2);
    fx.globalCompositeOperation = 'source-over'; fx.globalAlpha = 1; fx.fillStyle = '#000'; fx.fillRect(0, 0, fire.width, fire.height); fx.globalCompositeOperation = 'lighter';
    S.flames.forEach(function (f, i) {
      var tt = t - i * .16, gust = Math.pow(.5 + .5 * wave(tt, 4, [[.11, .65], [.23, .35]]), 2), lean = 8 * gust * (.55 + .45 * wave(tt, 1.1, [[.5, .6], [.9, .4]])) + 2 * wave(t, 5 + i * 3.1, [[.38, .55], [.75, .3], [1.6, .15]]);
      var rip = .5 + 1.4 * gust, tall = 1.06 + .10 * wave(t, 9 + i * 2.3, [[.63, .45], [1.5, .3], [3.9, .25]]) - .15 * gust, lum = .93 + .10 * wave(t, 13 + i * 1.9, [[.88, .35], [2.6, .35], [5.6, .3]]) - .16 * gust;
      var up = f.height, foot = Math.round(f.y) - box[1], mid = f.x - Math.round(f.x) + S.w / 2, left = Math.round(f.x) - S.w / 2 - box[0], slim = 1 + (1 - tall) * .4; fx.globalAlpha = Math.max(.5, Math.min(1, lum + .06));
      for (var y = Math.floor((foot - H * tall) * FR); y < (foot + 1) * FR; y++) {
        var a = (foot - (y + .5) / FR) / up, src = H - a * up / (a > 0 ? tall : 1), k = Math.max(0, Math.min(a, 1.7)); if (src < 0) continue;
        var dx = lean * Math.pow(k, 1.75) + rip * k * Math.sin(TAU * (2.4 * t - k * .6) + i * 2), wide = 1 + (slim - 1) * Math.min(1, k * 2);
        fx.drawImage(light[i], 0, Math.max(0, src * 4 - 2 / FR), S.w * 4, 4 / FR, (left + mid + dx - mid * wide) * FR, y, S.w * wide * FR, 1);
      }
      fl.push(f.x + lean * .4, f.y - up * .5, 0); lu.push(lum);
    });
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, texF); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, fire);
    gl.uniform1f(U.t, t); gl.uniform1f(U.n, o.n); gl.uniform1f(U.zoom, o.zoom || 1); gl.uniform1f(U.gust, G); gl.uniform3fv(U.fl, fl); gl.uniform1fv(U.lum, lu); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { start: start };
})();
