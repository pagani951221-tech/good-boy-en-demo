// One dog, pictured in every state of the job (Blender, src/blend). The page turns one state into the next strand by strand:
// a hair gives way when the brush, the water, the wind or the scissors have passed and its turn has come. Whose turn it is, the light and dark of the strands say.
(() => {
  const R = document.documentElement, q = s => document.querySelector(s), { min, max, abs, sin, cos, exp, log2, hypot, PI, sign } = Math;
  const cl = (x, a = 0, b = 1) => min(b, max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lp = (a, b, t) => a + (b - a) * t;
  const cv = q('#dog'), sec = q('.show'), pin = q('.pin'), img = q('.still img'), caps = [...document.querySelectorAll('.caps>li')], still = () => R.classList.add('no3d');
  const gl = !matchMedia('(prefers-reduced-motion:reduce)').matches && cv.getContext('webgl2', { antialias: false, powerPreference: 'high-performance' });
  // a phone may drop the picture while the page is in the background: load once more; the stills only when it happens twice within a minute (as lost() in _shared/3d/lib.js)
  const S = (() => { try { return sessionStorage.glAt, sessionStorage; } catch { return {}; } })(), ago = () => Date.now() - (+S.glAt || 0);
  if (!gl || (+S.glLost > 1 && ago() < 6e5)) return still();
  { const e = gl.getExtension('WEBGL_debug_renderer_info'); if (e && /swiftshader|llvmpipe|basic render/i.test(gl.getParameter(e.UNMASKED_RENDERER_WEBGL))) return still(); }
  const phone = min(screen.width, screen.height) < 700, dir = `dog/${phone ? 'm' : 'd'}/`;

  // ── pictures: left, top, width, height in cm, seen on the plane through the head
  const A = [-13.5, 10.5, 27, 28.5], SIZE = { before: A, combed: A, wet: A, suds: A, blown: [-16, 10.5, 29.5, 28.5], trimmed: A, done: A, short: A, long: A, whole: [-13.5, 10.5, 27, 47.5], shut: [-4.2, 1.9, 8.4, 3.6], 'shut-b': [-4.2, 1.9, 8.4, 3.6],
    brush: [-5.8, 5.4, 20, 20], comb: [-9.5, 2, 19, 5], shower: [-5, 11.1, 18, 15], dryer: [-12.5, 7.3, 23, 23], scA: [-6, 10.1, 12, 21], scB: [-6, 10.1, 12, 21], tuft: [-2.1, 2.1, 4.2, 4.2] };
  const LID = { before: [.80, .775, .747], combed: [.983, .981, .977], blown: [.978, .974, .968], trimmed: [.986, .985, .983], done: [.989, .988, .986], short: [.908, .787, .687], long: [.947, .86, .773] };   // measured beside the eyes, against the picture of the closed eyes
  const T = {}, tick = () => new Promise(requestAnimationFrame), has = n => T[n] ? cl((t - T[n].at) / .5) : 0;
  let ext, t = 0;
  const load = async n => {
    const r = await fetch(`${dir}${n}.${ext}`); if (!r.ok) throw Error(n);
    const b = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' }), x = gl.createTexture(), w = b.width, h = b.height, put = () => gl.bindTexture(gl.TEXTURE_2D, x);
    await tick(); put(); gl.texStorage2D(gl.TEXTURE_2D, 1 + (log2(max(w, h)) | 0), gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    // in slices, one per frame, so that nothing stutters
    const N = max(1, Math.ceil(w * h / 1.6e6)), H = Math.ceil(h / N);
    for (let i = 0; i < N; i++) { if (i) await tick(); const y = i * H, k = min(H, h - y), c = N > 1 ? await createImageBitmap(b, 0, y, w, k, { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' }) : b; put(); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, gl.RGBA, gl.UNSIGNED_BYTE, c); if (c !== b) c.close(); }
    await tick(); put(); gl.generateMipmap(gl.TEXTURE_2D); b.close(); const s = SIZE[n]; T[n] = { x, at: t, r: s, c: w / (n == 'tuft' ? 12.6 : s[2]) };
  };

  // ── shaders
  const todo = [], para = gl.getExtension('KHR_parallel_shader_compile');
  const prog = (v, f) => {
    const p = gl.createProgram(), u = {}; for (const [k, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(k); gl.shaderSource(o, '#version 300 es\nprecision highp float;\n' + s); gl.compileShader(o); gl.attachShader(p, o); }
    gl.linkProgram(p); todo.push({ p, u }); return { p, u };
  };
  // the card translates them on the side; the page never stands still for it
  const built = async () => { for (const { p, u } of todo) { while (para && !gl.isContextLost() && !gl.getProgramParameter(p, para.COMPLETION_STATUS_KHR)) await tick(); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error([...gl.getAttachedShaders(p)].map(s => gl.getShaderInfoLog(s)).join() + gl.getProgramInfoLog(p)); for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); } } };
  const DOG = `uniform sampler2D t0,t1,t2,ts,e0,e1,tl,td,th;
uniform vec4 x0,x1,x2,xs,xe,xl;   // left, top, 1/width, 1/height in cm
uniform vec4 L,G;                 // which level of detail: as seen, and blurred; for t0, t1, t2, ts
uniform vec2 Le;                  // the same for e and l
uniform vec4 V;                   // px per cm, where the middle of the dog stands, height of the canvas
uniform vec4 P;                   // way and progress of t0 to t1, then to t2
uniform vec4 K;                   // head: turn, nod, lean; breath
uniform vec4 J;                   // how near we stand, where we look, wind
uniform vec4 B;                   // suds there, suds sliding off, the whole dog, eyes shut
uniform vec4 F;                   // shadow on the floor, the whole dog below the edge of the bust (less than 0: not there yet), closed eyes of the tangled coat there; time
uniform vec3 Z[3];                // colour of the coat round the eyes in t0, t1, t2, for the lids
out vec4 o;
float ha(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float no(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(ha(i),ha(i+vec2(1,0)),f.x),mix(ha(i+vec2(0,1)),ha(i+1.),f.x),f.y);}
vec2 at(vec4 x,vec2 q){return vec2((q.x-x.x)*x.z,(x.y-q.y)*x.w);}
vec4 pic(sampler2D t,vec4 x,vec2 q,float l){vec2 u=at(x,q),e=step(vec2(0),u)*step(u,vec2(1));return textureLod(t,u,l)*e.x*e.y;}
float lu(vec4 c){return dot(c.rgb,vec3(.3333))+.75*(1.-c.a);}
// how far the change has come at this place
float way(float m,float p,vec2 q,float hand){
  if(m<1.5)return hand*p;                                                                                   // where a hand has brushed
  if(m<2.5)return smoothstep(-1.6,1.6,q.y-(12.5-p*42.)+5.5*(no(vec2(q.x*.75,3.))*.65+no(vec2(q.x*2.1,9.))*.35));      // water runs down from the crown, in streams
  if(m<3.5)return smoothstep(-2.4,2.4,q.x-(17.-p*37.)+4.5*(no(vec2(q.y*.45,5.))-.5));                       // wind from the right
  if(m<4.5)return smoothstep(-1.8,1.8,q.y-(12.5-p*34.)-.05*q.x*q.x);                                        // brushed down
  if(m<5.5){float a=atan(q.x-.1,q.y-.3),k=smoothstep(-.09,.09,-2.85+5.7*min(1.,p/.8)-a),b=smoothstep(-1.5,1.5,q.y+4.-(p-.72)*-62.);return mix(b,k,smoothstep(-8.,-5.6,q.y+.03*q.x*q.x));}  // scissors round the head, then the chest
  return smoothstep(-.5,.5,q.y-(-3.-p*14.5)-.02*q.x*q.x);                                                   // the scarf comes down
}
float turn(float m,float w,vec4 a,vec4 A,vec4 b,vec4 B){if(m>5.5)return w;float s=clamp(.5+2.6*((lu(b)-lu(B))-(lu(a)-lu(A))),0.,1.);if(m<1.5||m>2.5)s=1.-s;return smoothstep(-.17,.17,w*1.36-.18-s);}
void main(){
  vec2 p=vec2(gl_FragCoord.x-V.y,gl_FragCoord.y-(V.w-V.z))/V.x,q=p;const vec4 xd=vec4(-13.5,10.5,1./27.,1./47.5),xh=vec4(-13.5,10.5,1./27.,1./28.5);
  // the dog has depth: near parts move more when he turns his head or we step closer
  for(int i=0;i<3;i++){float d=textureLod(td,clamp(at(xd,q),0.,1.),0.).r*18.-6.,h=smoothstep(-9.5,-4.6,q.y);vec2 s=h*(K.xy*(d+1.5)+K.z*vec2(q.y+7.,-q.x))+K.w*vec2(q.x,.6)*smoothstep(-5.,-10.,q.y);q=J.yz+(p-s-J.yz)*(1.-d/J.x)/(1.-d/92.);}
  vec4 hd=textureLod(th,clamp(at(xh,q),0.,1.),0.);q-=(hd.rg-.50196)*2.8;
  if(J.w>.0){float f=smoothstep(4.,12.5,length((q-vec2(1.5,-1.))*vec2(1.,.8))),n=no(q*.4+vec2(F.w*1.7,F.w*.5));if(P.z==3.&&J.w>.05)f*=way(3.,P.w,q,0.);q+=J.w*f*vec2(.32*sin(F.w*8.5+q.y*.9+n*4.)+.15*sin(F.w*14.+q.x*1.2+n*5.),.15*sin(F.w*11.+q.x*.9+n*4.));}
  vec4 c=pic(t0,x0,q,L.x),C=pic(t0,x0,q,G.x);float w=0.;
  // a hair that stands out beyond the outline goes with the place it grows from
  vec2 k=q-vec2(.2,clamp(q.y,-16.,1.));hd.b=textureLod(th,clamp(at(xh,q-k/max(length(k),.1)*2.6*(1.-C.a)),0.,1.),0.).b;
  // brushed hair stands higher: next to hair that is not brushed yet it is still on its way up
  k*=P.x<1.5?1.2*(1.-smoothstep(.40,1.,hd.b))*smoothstep(3.6,6.6,length(k*vec2(1.,.85)))/max(length(k),.1):0.;
  if(P.y>0.){vec4 b=pic(t1,x1,q+k,L.y),D=pic(t1,x1,q+k,G.y);w=turn(P.x,way(P.x,P.y,q,hd.b),c,C,b,D);c=mix(c,b,w);C=mix(C,D,w);}
  if(B.z>0.){float e=B.z;e=max(e,F.y*smoothstep(-15.,-16.8,q.y));if(e>0.)c=mix(c,pic(e0,xe,q,Le.x),e);}
  if(F.y<0.)c*=mix(1.,smoothstep(-17.8,-14.5,q.y),-F.y);                                                       // the whole dog has not arrived yet: the bust ends softly
  if(P.w>0.){vec4 b=pic(t2,x2,q,L.z);c=mix(c,b,turn(P.z,way(P.z,P.w,q,hd.b),c,C,b,pic(t2,x2,q,G.z)));}
  if(B.w>0.){                       // he blinks: the upper lid, a picture of its own with the hair on it, comes down over the ball of the eye with a soft shade before it; at the end the lower lid meets it
    vec2 a=q-vec2(-1.82,-.63),b=q-vec2(2.62,.08);bool l=dot(a,a)<dot(b,b);float k=l?.36:-.05;vec2 e=l?a:b;e=vec2((e.x*cos(k)+e.y*sin(k))*(l?-1.:1.),e.y*cos(k)-e.x*sin(k));
    float x=(e.x-.17)/.81,v=(e.x-.26)/.93,h=.035*(1.+x),n=max(0.,1.-x*x),S=h-.36*pow(max(0.,1.-v*v),.6),y=mix(S,h+.56*pow(n,.55),pow(1.-B.w,.7+.9*min(1.,x*x))),z=mix(h-.56*pow(n,.6),S,smoothstep(.45,1.,B.w));                 // where the lids meet, the edge of the upper and of the lower one
    float d=e.y-y,u=z-e.y,i=smoothstep(1.,.8,abs(x)),g=mix(.35,.02,i),t=d>-u?(y-S)*smoothstep(1.2,0.,d):(z-S)*smoothstep(.8,0.,u);vec2 r=clamp(at(xl,q+vec2(sin(k),-cos(k))*t),0.,1.);
    vec4 L=textureLod(tl,r,Le.y);float m=P.y>0.?way(P.x,P.y,q,hd.b):0.;L.rgb*=mix(mix(Z[0],Z[1],m),Z[2],P.w>0.?way(P.z,P.w,q,hd.b):0.);if(F.z>0.)L=mix(textureLod(e1,r,Le.y),L,m);
    c.rgb*=1.-.6*i*smoothstep(-.42,0.,d)*smoothstep(.05,0.,d)*smoothstep(0.,.1,-u);c=mix(c,L,smoothstep(1.15,.85,length((e-vec2(.15,-.05))/vec2(1.25,e.y<-.05?.85:1.05)))*max(smoothstep(0.,.2,B.w)*smoothstep(-g,g,d+.05),max(smoothstep(.45,.7,B.w)*smoothstep(-g,g,u),smoothstep(.85,1.,B.w))));
    c.rgb*=1.-.6*i*smoothstep(.8,1.,B.w)*smoothstep(40.,16.,V.x)*smoothstep(1.4/V.x+.03,0.,abs(d+.02));}                         // seen from far the line between the lids would vanish
  if(B.x>0.){
    // suds: grow bubble by bubble from the crown down; later they slide off to the sides and burst. They throw a little shade on the coat
    vec2 z=q;z.y+=B.y*(2.+3.5*no(vec2(q.x*.33,4.)));z.x*=1.-.12*B.y;vec4 f=pic(ts,xs,z,L.w);float g=B.x*1.7-.12-(10.-q.y)*.022-1.05*B.y,m=clamp((g-.55*no(z*2.6)-.45*no(z*6.5+7.))/.22+.5,0.,1.);
    c.rgb*=1.-.34*pic(ts,xs,z+vec2(-.22,.42),G.w).a*m*(1.-f.a);c=f*m+c*(1.-f.a*m);}
  if(F.x>0.){vec2 a=(q-vec2(1.6,-34.2))/vec2(12.5,1.7),l=(q-vec2(-4.5,-34.6))/vec2(2.9,.55),r=(q-vec2(5.1,-34.6))/vec2(2.9,.55);float s=F.x*min(.8,.40*exp(-dot(a,a)*1.5)+.42*exp(-dot(l,l)*1.4)+.42*exp(-dot(r,r)*1.4));c+=(1.-c.a)*vec4(vec3(.11,.15,.36)*s,s);}
  o=c;}`;
  const main = prog('void main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0,1);}', DOG);
  // a tool: a flat picture that is moved, turned and mirrored; the same picture, blurred, is its shadow
  const tool = prog(`uniform vec4 p,r,c;uniform vec2 S;out vec2 v;void main(){vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1),a=vec2(r.x+k.x*r.z,r.y-k.y*r.w);float C=cos(p.w),s=sin(p.w);a=vec2(a.x*C-a.y*s,a.x*s+a.y*C)*p.z;vec2 g=(p.xy+vec2(a.x,-a.y))/S*2.-1.;gl_Position=vec4(g.x,-g.y,0,1);v=c.xy+k*c.zw;}`,
    `uniform sampler2D t;uniform vec3 a;in vec2 v;out vec4 o;void main(){vec4 c=textureLod(t,v,a.y)*a.x;o=a.z>0.?vec4(mix(vec3(1),vec3(.50,.43,.40),c.a),1):c;}`);
  // water: thin streaks from the shower to the crown, small drops that jump off
  const rain = prog(`uniform vec4 V,N;uniform vec2 S;uniform float T,top;out vec3 v;float h(float n){return fract(sin(n*12.9898)*43758.5453);}
void main(){float i=float(gl_InstanceID),a=h(i+1.),b=h(i+31.),c=h(i+77.),d=h(i+113.);vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1),p;bool sp=i>110.;float s,w=.035+.03*d;
  float x=N.x+(b*2.-1.)*N.z,cr=top-.07*(x+.4)*(x+.4)-c*1.8;
  if(!sp){s=fract(T*(2.1+a)+d);float y=mix(N.y,cr,s*(.6+.4*s)),l=(.5+1.1*s)*(.7+.6*c);p=vec2(x+(x-N.x)*.22*s+(k.x-.5)*w*2.,min(N.y,max(cr,y+k.y*l)));v=vec3(k,(.34+.4*c)*N.w);}
  else{s=fract(T*(1.4+a)+d);vec2 u=vec2((b*2.-1.)*7.,3.+4.*c);p=vec2(x*1.1+u.x*s*.5,cr+u.y*s*.5-7.*s*s*.5)+(k-.5)*w*3.2;v=vec3(k,(1.-s)*.8*N.w);}
  vec2 g=(V.yz+vec2(p.x,-p.y)*V.x)/S*2.-1.;gl_Position=vec4(g.x,-g.y,0,1);}`,
    `in vec3 v;out vec4 o;void main(){vec2 k=abs(v.xy*2.-1.);float a=v.z*(1.-k.x*k.x)*(1.-k.y*k.y*k.y);o=vec4(vec3(.96,.98,1.)*a,a);}`);

  // ── what hands and comb have done: brushed (stays), pushed (springs back). One cell is a quarter of a centimetre
  const GW = 112, GH = 118, CW = 27 / GW, CH = 28.5 / GH, mk = new Float32Array(GW * GH), px = new Float32Array(GW * GH), pz = new Float32Array(GW * GH), cap = new Float32Array(GW * GH), hb = new Uint8Array(GW * GH * 4).fill(128); let live = 2, fill = 0, sil, th, td;
  const MAT = [-6.2, -4.9];                                                                              // the mat behind the ear: no brush gets through
  for (let i = 0; i < cap.length; i++) cap[i] = ss(.95, 2.5, hypot(-13.5 + (i % GW + .5) * CW - MAT[0], (10.5 - ((i / GW | 0) + .5) * CH - MAT[1]) * .82));
  const area = (x0, z0, x1, z1, r, f) => { for (let j = max(0, (10.5 - max(z0, z1) - r) / CH | 0), J = min(GH - 1, (10.5 - min(z0, z1) + r) / CH | 0); j <= J; j++) for (let i = max(0, (min(x0, x1) - r + 13.5) / CW | 0), I = min(GW - 1, (max(x0, x1) + r + 13.5) / CW | 0); i <= I; i++) f(j * GW + i, -13.5 + (i + .5) * CW, 10.5 - (j + .5) * CH); };
  const stroke = (a, b, r, paint = 1) => { const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz, l = Math.sqrt(l2) || 1, am = cl(l * 2.2) * .62;
    area(a[0], a[1], b[0], b[1], r, (n, x, z) => { const u = l2 ? cl(((x - a[0]) * dx + (z - a[1]) * dz) / l2) : 0, d = hypot(x - a[0] - dx * u, z - a[1] - dz * u), w = 1 - ss(r * .5, r, d); if (w <= 0) return; if (paint) mk[n] = max(mk[n], min(cap[n], w * paint)); px[n] += (dx / l * am - px[n]) * w * .55; pz[n] += (dz / l * am - pz[n]) * w * .55; }); live = 2; };
  const settle = dt => { if (!live) return; const k = exp(-dt / .42); let m = 0; for (let i = 0; i < mk.length; i++) { px[i] *= k; pz[i] *= k; if (fill) mk[i] += (cap[i] - mk[i]) * (1 - exp(-dt * 5)); m = max(m, abs(px[i]), abs(pz[i])); hb[i * 4] = 128 + px[i] * 91; hb[i * 4 + 1] = 128 + pz[i] * 91; hb[i * 4 + 2] = mk[i] * 255; } fill = max(0, fill - dt);
    if (m < .01 && !fill) live--; gl.bindTexture(gl.TEXTURE_2D, th); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, GW, GH, gl.RGBA, gl.UNSIGNED_BYTE, hb); };

  // ── where the dog stands at every stop: px per cm, and the point of the dog that sits on a point of the screen
  let W, H, port, dpr, V = [], SH = [], slow = 0, soft = 1;
  const size = () => {
    W = pin.clientWidth; H = pin.clientHeight; port = W / H < .95; dpr = min(devicePixelRatio, 2, Math.sqrt((phone ? 1.7e6 : 5e6) / (W * H))) * soft; cv.width = W * dpr; cv.height = H * dpr;
    // the first stop is where the style sheet puts the still picture, so the hand-over cannot be seen
    const b = img.getBoundingClientRect(), a = pin.getBoundingClientRect(), u = b.width / 27, v = (u, cx, cz, x, y) => [u, x - cx * u, y + cz * u, x, y], f = i => H - caps[i].offsetHeight, top = 58, s = [[u, b.left - a.left + 13.5 * u, b.top - a.top + 10.5 * u, W * .6, H * .5]];
    if (port) { let k = min(W / 13.2, (f(1) - 54) / 15.9); s.push(v(k, -3, -1, min(W * .33 + 3.2 * k, W - 7.2 * k), 54 + 9.5 * k)); k = min(W / 19, (f(2) - top) / 18.5); s.push(v(k, 0, 9.4, W * (W > 600 ? .42 : .5), top + 4.4 * k)); k = min(W / 23, (f(3) - top) / 17); s.push(v(k, 0, 9.4, W * .575, top + 12)); k = min(W / 20.5, (f(4) - top) / 17.5); s.push(v(k, 0, 8.2, W * (W > 600 ? .37 : .545), top + 8 + (W > 600 ? 3.8 : 1.6) * k)); for (const j of [2, 3, 4]) s[j][2] = max(s[j][2], max(f(2), f(3), f(4)) + 8 - 17.6 * s[j][0]);                       // the pictures end at the chest: that edge stays under the words
      k = (f(5) - top - 26) / 45.5; s.push(v(k, 0, -34.6, W * .5, f(5) - 18)); k = min(W / 18, (f(6) - top) / 15.5); s.push(v(k, 0, 8, W * .5, top + 8)); }
    else { const k = (H - 74) / 17; s.push(v(k, -3, -1, max(W * .545, caps[1].offsetLeft + caps[1].offsetWidth + 5.3 * k) + 3.2 * k, 74 + 9.6 * k), v(.80 * u, 0, -1, W * .335, H * .6), v(.77 * u, 0, 0, max(W * .67, caps[3].offsetLeft + caps[3].offsetWidth + 12 + 10 * u), H * .455), v(.88 * u, 0, 0, W * .335, H * .54), v(.365 * u, 0, -12.3, W * .68, H * .505), v(.78 * u, 0, -2, W * .745, H * .5)); }
    V = s; SH = caps.map((e, i) => i ? e.offsetHeight : q('.low').offsetHeight); cap_ = -1;
  };
  const CAM = [[.05, 1], [0, .6], [.12, .7], [.05, .5], [.56, 1], [0, .8]];
  // he steps back for the whole picture only when it has arrived. At the prices he is as big as the size chosen, his feet stay where they are
  const view = f => { const i = min(5, f | 0), k = ss(...CAM[i], f - i), p = j => j == 5 && has('whole') < 1 ? V[4].map((v, n) => lp(v, V[5][n], has('whole'))) : V[j], a = p(i), b = p(i + 1), u = a[0] * (b[0] / a[0]) ** k, e = abs(b[0] - a[0]) < 1e-3 ? k : (u - a[0]) / (b[0] - a[0]), g = lp(k, e, .5), n = i == 5 ? lp(1, coat.s, k) : 1, g0 = port ? H - SH[6] : H, y = y => g0 + (y - g0) * n; return { u: u * n, x: lp(a[1], b[1], g), y: y(lp(a[2], b[2], g)), n: u * n / V[0][0], fx: lp(a[3], b[3], k), fy: y(lp(a[4], b[4], k)) }; };

  // ── scroll: every stop has a stretch where nothing moves
  const goal = () => { const r = cl(-sec.getBoundingClientRect().top / (sec.offsetHeight - H)) * 6.8, k = min(6, r | 0); return min(6, k + (k < 6 ? ss(.30, .94, r - k) : 0)); };
  const IN = [0, .4, .1, .3, .1, .2, .4], OUT = [.3, .12, .12, .2, .1, .3, 1];                            // from how far before a stop to how far behind it its words have clear ground
  let at = null, last = 0, cap_ = -1, to = 0, ended = 0;
  const m = { x: 0, y: 0, tx: 0, ty: 0, lean: 0, wait: 9, bl: 0, bt: 2.4, joy: 0 }, hand = { x: 0, z: 0, X: 0, Z: 0, idle: 9, a: .5, on: 0, down: 0, last: null, auto: null }, coat = { c: 2, k: 0, from: 2, to: 2, p: 1, s: .84 };
  const run = (pts, len, r, then) => { hand.auto = { t: 0, len, pts, r, then }; hand.last = null; };
  // one side as the page opens; all of it when asked: left, right, down the middle
  const ONE = [[-3.4, 5], [-5.4, 3.4], [-6.6, -.6], [-6.4, -5.5], [-6.8, -10], [-7, -14]], LEFT = [[-1.6, 5.4], [-4.8, 4], [-6.6, -1], [-6.4, -6.5], [-6.6, -15]], RIGHT = [[2, 5.6], [5.4, 4], [7, -.6], [6.6, -6.5], [6.8, -15]], MID = [[.6, 5.6], [.4, 1.6], [-.3, -4.6], [-.2, -9], [0, -15.5]];

  // ── one frame
  const bind = (P, n, i, x) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(P.u[n], i); };
  let C;                                                                                                  // the camera of this frame
  const X = (x, z) => [(C.x + x * C.u) * dpr, (C.y - z * C.u) * dpr];
  const put = (n, x, z, sc, a, al = 1, shade = 0, part) => {
    const e = T[n]; if (!e || al <= .01) return; const [sx, sy] = X(x, z), k = C.u * dpr * sc, l = max(0, log2(e.c / k) - .2), r = e.r, c = part ?? [0, 0, 1, 1]; gl.useProgram(tool.p); gl.uniform2f(tool.u.S, cv.width, cv.height); gl.uniform4f(tool.u.r, ...r); gl.uniform4f(tool.u.c, ...c); bind(tool, 't', 0, e.x);
    if (shade) { gl.blendFuncSeparate(gl.ZERO, gl.SRC_COLOR, gl.ZERO, gl.ONE); gl.uniform4f(tool.u.p, sx + shade * .42 * C.u * dpr, sy + shade * .62 * C.u * dpr, k, a); gl.uniform3f(tool.u.a, al * .62, max(l, log2(e.c / sc * .30 * shade)), 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniform4f(tool.u.p, sx, sy, k, a); gl.uniform3f(tool.u.a, al, l, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  // the outline of the cut head, for the scissors
  const EDGE = [8.4, 8.4, 8.4, 8.4, 8.2, 7.9, 7.6, 7.4, 7.3, 7.2, 7.2, 7.1, 7.1, 7.2, 7.2, 7.2, 7.2, 7.5, 7.5, 7.5, 7.6, 7.5, 7.5, 7.3, 7.3, 7.3, 7.2, 7.1, 7, 6.9, 6.9, 6.9, 6.9, 7, 7, 7.1, 7.3, 7.6, 7.9, 8.2, 8.3, 8, 8.4, 8.4, 8.4], edge = a => { const i = cl((a + 2.75) / 5.5) * (EDGE.length - 1), k = min(EDGE.length - 2, i | 0); return lp(EDGE[k], EDGE[k + 1], i - k); };
  const bits = []; let bitT = 0;

  const draw = dt => {
    const f = at, C0 = C = view(f), i = min(5, f | 0), u = f - i, z = C.n; let a, b, c, s, d0, d1, P = [1, 0, 0, 0], B = [0, 0, 0, 0], below = 0, two = 0, floor = 0, wind = 0;
    const bl = m.bl, dog = ['short', 'long', 'done', 'done'];
    if (i < 2) { a = 'before'; b = 'combed'; P[1] = has(b); if (i) { c = 'wet'; P[2] = 2; P[3] = ss(.34, .92, u) * has(c); s = 'suds'; B[0] = ss(.66, 1, u) * has(s) * has(c); } if (T['shut-b']) { d1 = 'shut-b'; two = 1; } }
    else if (i == 2) { a = 'wet'; c = 'blown'; P[2] = 3; P[3] = ss(.44, .97, u) * has(c); s = 'suds'; B[0] = has(s) * (u < .5 ? 1 : 0); B[1] = ss(.02, .46, u) * 1.6; wind = ss(.42, .62, u); }
    else if (i == 3) { a = 'blown'; b = 'combed'; P[0] = 4; P[1] = ss(.10, .52, u) * has(b); c = 'trimmed'; P[2] = 5; P[3] = cut(f) * has(c); wind = 1 - ss(.0, .22, u); }
    else if (i == 4 && u < .54) { a = 'combed'; b = 'trimmed'; P[0] = 5; P[1] = cut(f) * has(b); c = 'done'; P[2] = 6; P[3] = ss(.32, .54, u) * has(c); }
    else { a = dog[coat.from]; b = dog[coat.to]; P[0] = 4; P[1] = coat.p; const k = ss(5.6, 5.95, f); if (k < 1 && (coat.to != 2 || coat.from != 2)) { c = b; a = b = 'done'; if (a == c) c = null; P = [4, 0, 4, k]; if (!T[c]) c = null; } if (!T[a]) a = 'done'; if (!T[b]) P[1] = 0; if (a == b) P[1] = 0; const o = i == 4 ? ss(.54, .60, u) : 1; floor = o * has('whole'); below = o * lp(-1, 1, has('whole')); if (floor > 0) { d0 = 'whole'; B[2] = max(.001, floor * (i == 4 ? 1 : 1 - ss(.10, .55, u))); } }
    if (!T[a]) a = T.trimmed ? 'trimmed' : 'combed';
    if (!T[b]) { b = null; P[1] = 0; } if (!T[c]) { c = null; P[3] = 0; } if (!T[s]) { s = null; B[0] = 0; } if (!T[d0]) B[2] = 0; if (T.shut) B[3] = bl;
    // the dog
    gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.disable(gl.BLEND); gl.useProgram(main.p); const U = main.u, k = C.u * dpr, no = T[a], lod = n => max(0, log2((T[n] || no).c / k) - .3), G = n => max(lod(n) + 1.5, log2((T[n] || no).c * .35));
    [['t0', a], ['t1', b], ['t2', c], ['ts', s], ['e0', d0], ['e1', d1], ['tl', 'shut']].forEach(([n, l], j) => bind(main, n, j, (T[l] || no).x)); bind(main, 'td', 7, td); bind(main, 'th', 8, th);
    for (const [n, l] of [['x0', a], ['x1', b], ['x2', c], ['xs', s], ['xe', d0], ['xl', 'shut']]) { const r = (T[l] || no).r; gl.uniform4f(U[n], r[0], r[1], 1 / r[2], 1 / r[3]); }
    gl.uniform4f(U.L, lod(a), lod(b), lod(c), lod(s)); gl.uniform4f(U.G, G(a), G(b), G(c), G(s)); gl.uniform2f(U.Le, lod(d0), lod('shut')); gl.uniform4f(U.V, k, C.x * dpr, C.y * dpr, cv.height); gl.uniform4f(U.P, ...P); gl.uniform4f(U.B, ...B);
    gl.uniform4f(U.K, m.tx, m.ty, m.lean, .0045 * sin(t * 1.9)); gl.uniform4f(U.J, 92 / (1 + .5 * max(-.4, z - 1)), (C.fx - C.x) / C.u, (C.y - C.fy) / C.u, wind * .9 + .02); gl.uniform4f(U.F, floor, below, two, t); gl.uniform3fv(U['Z[0]'], [a, b, c].flatMap(n => LID[n] || LID.done)); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.BLEND);
    things(f, i, u, dt);
  };
  const cut = f => ss(3.47, 4.41, f) * .5 + cl((f - 3.47) / .94) * .5;
  const things = (f, i, u, dt) => {
    // the brush, in a hand or by itself
    if (hand.on > .01) { const o = 1 - hand.on; put('brush', hand.X + (hand.a > 0 ? 1 : -1) * o * 3, hand.Z - o * 4, .62 * (1 + .1 * o), hand.a - .40, hand.on, .8 + o); }
    // the comb goes down behind the ear, meets the mat, pulls, comes back
    const co = ss(.62, .92, f) * ss(1.30, 1.12, f); if (co > .01) { const s = comb(); put('comb', s.x - (1 - co) * 9, s.z, (port ? .50 : W < H * 1.5 ? .40 : .46) * (1 + .05 * s.up), s.a, co, .5 + s.up); }
    // shower
    const sh = ss(1.22, 1.44, f) * ss(2.30, 2.10, f); if (sh > .01 && T.shower) { const x = port && W < 600 ? 1.7 + 5 * (1 - sh) : -.3, y = 11.9 + 9 * (1 - sh) + .12 * sin(t * 1.3); gl.useProgram(rain.p); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); const r = rain.u; gl.uniform4f(r.V, C.u * dpr, C.x * dpr, C.y * dpr, 0); gl.uniform4f(r.N, x + .3, y - .7, 2.7, ss(.75, 1, sh)); gl.uniform2f(r.S, cv.width, cv.height); gl.uniform1f(r.T, t); gl.uniform1f(r.top, lp(5.4, 7.9, i == 1 ? ss(.7, .95, u) : 1 - ss(.05, .2, u))); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 170); put('shower', x, y, .66, .03 * sin(t * .9) - (port ? .1 : 0), 1); }
    // dryer
    const dr = ss(2.30, 2.56, f) * ss(3.24, 3.02, f); if (dr > .01) { const o = 1 - dr; put('dryer', (port ? 13.6 : 16.2) + 14 * o + .15 * sin(t * 1.7), (port ? -12.4 : -11.4) - 4 * o + .3 * sin(t * 1.1), .84, -.42 + .05 * sin(t * .8), 1, 1.6); }
    // scissors round the head, clippings
    const p = cut(f), sc = ss(3.38, 3.56, f) * ss(4.42, 4.30, f); if (sc > .01) { const w = cl(-2.85 + 5.7 * min(1, p / .8), -2.4, 2.4), r = edge(w), n = [sin(w), cos(w)], g = [cos(w), -sin(w)], o = (1 - sc) * 9, sn = (.5 + .5 * sin(t * 9)) ** .7, x = .1 + n[0] * (r + .3 + o) - g[0] * 3.9, y = .3 + n[1] * (r + .3 + o) - g[1] * 3.9, th = -w - PI / 2, op = .07 + .17 * sn;
      put('scB', x, y, .62, th - op, 1, .7); put('scA', x, y, .62, th + op, 1, .7);
      bitT -= dt * (1 + 8 * cl(abs(m.dc) * 2)); if (bitT < 0 && sc > .9 && p < .8 && abs(w) > .8 && bits.length < 30) { bitT = .20 + Math.random() * .16; const e = Math.random() * 2.2; bits.push({ x: .1 + n[0] * (r + .5) + g[0] * e, y: .3 + n[1] * (r + .5) + g[1] * e, u: n[0] * 3 + (Math.random() - .5) * 3, v: n[1] * 3 + 1.5, a: Math.random() * 6, w: (Math.random() - .5) * 5, k: Math.random() * 3 | 0, s: .42 + .34 * Math.random() }); } }
    for (let j = bits.length; j--;) { const e = bits[j]; e.v -= 34 * dt; e.v *= exp(-dt * 1.5); e.u *= exp(-dt * 1.2); e.x += (e.u + sin(t * 3 + e.a) * .8) * dt; e.y += e.v * dt; e.a += e.w * dt; if ((C.y - e.y * C.u) > H + 60) bits.splice(j, 1); else put('tuft', e.x, e.y, e.s, e.a, ss(3.3, 3.5, f) * ss(4.75, 4.5, f), 0, [e.k / 3, 0, 1 / 3, 1]); }
  };
  // the comb's way in time: 0 to .9 s down through the hair, then three short pulls at the mat, then off and back up. It starts below the words of the header and tips as it goes down
  const comb = () => { const s = m.ct % 4.2, d = ss(0, 1., s), pull = s > 1 && s < 2.5 ? max(0, sin((s - 1) * 4 * PI / 1)) * .28 : 0, off = ss(2.5, 3., s) * (1 - ss(3.6, 4.1, s)), back = ss(2.7, 3.7, s), k = d * (1 - back); return { x: -8.9 + .5 * d, z: lp(min(4.4, (C.y - 78) / C.u - .95), -2.5, k) - pull, a: lp(.04, .30, k), up: off, on: s < 1, pull }; };

  const frame = now => {
    requestAnimationFrame(frame); if (!seen) { last = 0; return; } const real = last ? (now - last) / 1000 : .016; last = now; const dt = min(.05, real); t += dt;
    // where the page wants us, and how fast we may go there: fast enough to follow, slow enough to see the change. A jump over several stops shows only the last one
    const g = held ?? goal(); if (at == null) at = g; if (abs(g - at) > 1.35) at = g - sign(g - at) * .95; const was = at, v = (g - at) * (1 - exp(-dt * 6.5)); at += cl(v, -dt * 1.9, dt * 1.9); if (abs(g - at) < .0004) at = g; m.dc = (at - was) / max(dt, .001);
    // words: on only while scroll and picture are both there
    const k = Math.round(g), a = port ? .4 : IN[k], b = port ? (k ? .3 : .03) : OUT[k], inn = v => v >= k - a && v <= k + b, c = inn(g) && inn(at) ? k : -1; if (c != cap_) { cap_ = c; caps.forEach((e, j) => e.classList.toggle('on', j == c)); pin.style.setProperty('--sheet', SH[k] + 'px'); }
    // the brush by itself, when nobody touches the dog
    const hero = at < .3; hand.idle += dt; m.wait -= dt; if (m.wait < 0 && hero && !hand.auto && !hand.down) { m.wait = 11; run(m.n++ % 2 ? RIGHT : ONE, 1.8, 3.4); }
    if (hand.auto) { const o = hand.auto; o.t += dt / o.len; const s = cl(o.t), e = s * s * (3 - 2 * s) * .6 + s * .4, n = e * (o.pts.length - 1), j = min(o.pts.length - 2, n | 0), h = [lp(o.pts[j][0], o.pts[j + 1][0], n - j), lp(o.pts[j][1], o.pts[j + 1][1], n - j)]; go(h, o.r); hand.own = 1; if (o.t >= 1 || !hero) { hand.auto = null; hand.last = null; if (hero && o.then) o.then(); else hand.idle = 1; } }
    const use = hero && (hand.auto || hand.down || hand.idle < (hand.own ? .25 : .9)); hand.on += ((use ? 1 : 0) - hand.on) * (1 - exp(-dt * (use ? 16 : 7))); const e = 1 - exp(-dt * (hand.own ? 22 : 45)); if (hand.on < .05) { hand.X = hand.x; hand.Z = hand.z; } hand.X += (hand.x - hand.X) * e; hand.Z += (hand.z - hand.Z) * e; hand.a += ((hand.x < 0 ? -.1 : .42) - hand.a) * (1 - exp(-dt * 7));
    // the comb brushes too, all the way from the crown, and pulls at the mat
    if (at > .85 && at < 1.2) { m.ct += dt; const s = comb(); if (s.on || s.pull > .02) for (let j = -3; j <= 3; j++) stroke([s.x + j * .95, s.z - .2 + j * s.a], [s.x + j * .95, s.z - .5 + j * s.a], s.on ? 1.1 : 1.5, 0);
      if (s.on) area(s.x - 3, 9, s.x + 3, s.z, 1.6, (n, x, z) => { const w = (1 - ss(-.2, 1.5, abs(x - s.x) - 2.6 + .4 * sin(z * 2.1) + .25 * sin(z * 5.3))) * ss(-.9, .1, z - s.z - (x - s.x) * s.a); mk[n] = max(mk[n], min(cap[n], w)); }); } else m.ct = 0;
    settle(dt); m.joy *= exp(-dt * .7);
    // he looks at you, leans into the brush, blinks
    const l = 1 - exp(-dt * 3.2), h = hand.on * cl(hand.x / 9, -1, 1); m.tx += (m.x * .085 + .012 * sin(t * .53) + .03 * wd(at) - m.tx) * l; m.ty += (-m.y * .05 + .006 * sin(t * .71) - .02 * m.joy - m.ty) * l; m.lean += (.028 * h * m.joy + .006 * sin(t * .43) - m.lean) * l;
    m.bt -= dt; if (at > .3 && at < 2.7 && m.bt < .5 && !m.bl) m.bt = .5; if (m.bt < -.2) m.bt = 4 + Math.random() * 4; m.bl = ss(0, -.07, m.bt) * ss(-.2, -.1, m.bt);          // a fifth of a second; not while we look at the mat, not in the bath
    // the coat chosen at the prices
    if (coat.p < 1) { coat.p = min(1, coat.p + dt / .8); if (coat.p >= 1) coat.from = coat.to; } else if (coat.to != coat.c && T[['short', 'long', 'done', 'done'][coat.c]]) { coat.from = coat.to; coat.to = coat.c; coat.p = .001; } coat.s += ([.84, .92, 1][coat.k] - coat.s) * (1 - exp(-dt * 5));
    draw(dt);
    // a slow device gets fewer pixels, a very slow one the still pictures
    if (t > 1.5 && real < .5) { slow = real > .024 ? slow + 1 : max(0, slow - .5); if (slow > 50) { slow = 0; if (soft > .55) { soft *= .8; size(); } else if (real > .05 && scrollY < 40) { seen = false; still(); } } }
  };
  const wd = f => ss(2.5, 2.8, f) * (1 - ss(3.05, 3.2, f)); let seen = true, held = null; m.n = 0; m.ct = 0; m.dc = 0;

  // ── hands: a mouse brushes when it passes over the dog; a finger brushes sideways, up and down it scrolls
  const cm = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left - C.x) / C.u, (C.y - (e.clientY - r.top)) / C.u]; };
  const over = p => { const i = (p[0] + 13.5) * 6 | 0, j = (10.5 - p[1]) * 6 | 0; return i >= 0 && i < 162 && j >= 0 && j < 285 && sil[(j * 162 + i) * 4 + 1] > 90; };
  const go = (p, r = 2.9) => { const l = hand.last; if (l) { stroke(l, p, r); m.joy = min(1, m.joy + hypot(p[0] - l[0], p[1] - l[1]) * .05); } hand.last = p; hand.x = p[0]; hand.z = p[1]; hand.idle = 0; };
  const move = e => { if (at == null || !sil) return; m.x = e.clientX / innerWidth * 2 - 1; m.y = e.clientY / innerHeight * 2 - 1; if (e.pointerType != 'mouse' && !hand.down) return; const p = cm(e); if (e.pointerType != 'mouse') p[1] += 1.1; if (!hand.down && !over(p)) { hand.last = null; return; } hand.auto = null; hand.own = 0; m.wait = 11;
    if (at < .3) go(p); else { if (hand.last) stroke(hand.last, p, 2.4, 0); hand.last = p; } };
  cv.addEventListener('pointerdown', e => { if (at == null || !sil) return; const p = cm(e); if (!over(p)) return; hand.down = 1; hand.last = null; move(e); });
  cv.addEventListener('pointermove', move); for (const k of ['pointerup', 'pointercancel', 'pointerleave']) cv.addEventListener(k, () => { hand.down = 0; hand.last = null; });
  q('#brush').addEventListener('click', () => { m.wait = 14; run(LEFT, 1, 4.6, () => run(RIGHT, 1, 4.6, () => run(MID, 1, 4.4, () => { fill = 1; live = 2; hand.idle = 1; }))); });
  document.addEventListener('coat', e => { coat.c = e.detail.c; coat.k = e.detail.k; });

  // ── start: the first two states, then the rest in the order of the page
  const tex = (w, h, d) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, d); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return x; };
  const start = async () => {
    await (img.complete ? 0 : new Promise(r => { img.onload = img.onerror = r; })); ext = /webp/.test(img.currentSrc) ? 'webp' : 'avif';
    const map = new Image(); map.src = 'dog/map.png'; await Promise.all([built(), map.decode(), load('before'), load('combed'), load('brush')]);
    const c = Object.assign(document.createElement('canvas'), { width: 162, height: 285 }).getContext('2d', { willReadFrequently: true }); c.drawImage(map, 0, 0); sil = c.getImageData(0, 0, 162, 285).data; td = tex(162, 285, new Uint8Array(sil.buffer)); th = tex(GW, GH, hb);
    size(); let q0; addEventListener('resize', () => { clearTimeout(q0); q0 = setTimeout(size, 60); }); new IntersectionObserver(e => { seen = e[0].isIntersecting; }, { rootMargin: '10%' }).observe(sec);
    // every program draws once behind the still picture; we show him when the card is done with it
    at = goal(); draw(0); put('brush', 0, 40, .1, 0); gl.useProgram(rain.p); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, 1); const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); do await tick(); while (gl.clientWaitSync(f, gl.SYNC_FLUSH_COMMANDS_BIT, 0) == gl.TIMEOUT_EXPIRED);
    if (scrollY > 40) R.classList.add('cut'); requestAnimationFrame(n => { frame(n); R.classList.add('live'); cv.dataset.ready = 1; document.dispatchEvent(new Event('ready3d')); });
    if (scrollY < innerHeight * .4) m.wait = 1;
    for (const l of [['comb', 'shut', 'shut-b'], ['wet', 'suds', 'shower'], ['blown', 'dryer'], ['trimmed', 'scA', 'scB', 'tuft'], ['done', 'whole'], ['short', 'long']]) await Promise.all(l.map(n => load(n).catch(e => console.warn('picture missing', n))));       // without it he simply stays as he was
    cv.dataset.all = 1;
  };
  cv.addEventListener('webglcontextlost', () => { seen = false; setTimeout(function go() { if (document.hidden) return document.addEventListener('visibilitychange', go, { once: true }); S.glLost = (ago() < 6e4 ? +S.glLost || 0 : 0) + 1; S.glAt = Date.now(); location.reload(); }, 300); });
  window.DOG = { draw, T, m, hand, coat, mk, view, comb, get at() { return at; }, get C() { return C; }, hold(f) { held = f; if (f != null) at = f; }, bits };
  start().catch(e => { console.warn(e); seen = false; still(); });
})();
