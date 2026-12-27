// Fast web renderer for the bounce engine (three.js, no GPU needed): draws a baked scene (core/anim.py bake JSON)
// with the project's Roblox avatars. One light "uber" shader, real mirrored wet ground, distance fog, rain, lightning,
// soft shadows, background blur, bloom and a film grade. Space: the engine's own (1 unit = 1 stud, z up, camera +y).
import * as THREE from 'three';
export { THREE };
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const NL = 10;
export const lin = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };      // sRGB hex -> linear
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export function rng(seed) { let s = seed >>> 0 || 1; return (a = 0, b = 1) => { s = (s * 1664525 + 1013904223) >>> 0; return a + (b - a) * s / 4294967296; }; }

export const U = {
  uTime: { value: 0 }, uFlash: { value: 0 }, uClip: { value: 0 }, uLit: { value: 0.42 },
  uSky: { value: V3(.1, .12, .2) }, uGnd: { value: V3(.03, .03, .05) },
  uKeyDir: { value: V3(0, .6, .8) }, uKeyCol: { value: V3(1, 1, 1) }, uRim: { value: V3(.2, .3, .6) },
  uFogCol: { value: V3(.05, .06, .1) }, uFogTop: { value: V3(.02, .025, .05) }, uFogD: { value: .008 }, uFogMax: { value: .95 }, uFogLow: { value: 0 },
  uPL: { value: Array.from({ length: NL }, () => new THREE.Vector4(0, 0, -999, 1)) },
  uPC: { value: Array.from({ length: NL }, () => V3(0, 0, 0)) },
  uShadow: { value: null }, uShadowM: { value: new THREE.Matrix4() }, uShadowK: { value: 1 },
  uActGain: { value: 1 },
};
const NOISE = `
float h1(float n){return fract(sin(n)*43758.5453);} float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+17.;a*=.5;}return s;}`;
const COMMON = `
uniform float uTime,uFlash,uClip,uLit,uFogD,uFogMax,uFogLow,uShadowK,uActGain; uniform vec3 uSky,uGnd,uKeyDir,uKeyCol,uRim,uFogCol,uFogTop;
uniform vec4 uPL[${NL}]; uniform vec3 uPC[${NL}]; uniform sampler2D uShadow; uniform mat4 uShadowM;` + NOISE + `
float unpackD(vec4 v){return dot(v,vec4(1.,1./255.,1./65025.,1./16581375.));}
float shadowAt(vec3 w,vec3 n){ if(uShadowK<.01) return 1.; vec4 p=uShadowM*vec4(w+n*.06,1.); vec3 q=p.xyz/p.w*.5+.5; if(q.x<.01||q.y<.01||q.x>.99||q.y>.99||q.z>1.) return 1.;
 float s=0.; for(int i=0;i<4;i++){vec2 o=vec2(i<2?-.6:.6,(i==0||i==2)?-.6:.6)/1024.; s+=step(q.z-.0025,unpackD(texture2D(uShadow,q.xy+o)));} return mix(1.,s*.25,uShadowK);}
vec3 lights(vec3 w,vec3 N,vec3 V,float sp,out vec3 S){ vec3 c=mix(uGnd,uSky,N.z*.5+.5)*(1.+uFlash*3.5); S=vec3(0.);
 float k=max(dot(N,uKeyDir),0.); float sh=shadowAt(w,N); c+=uKeyCol*k*sh*(1.+uFlash*1.4); vec3 H=normalize(uKeyDir+V); S+=uKeyCol*pow(max(dot(N,H),0.),28.)*sp*sh;
 for(int i=0;i<${NL};i++){ vec3 d=uPL[i].xyz-w; float r2=dot(d,d); float a=1./(1.+r2*uPL[i].w); a*=a; if(a<.002) continue; vec3 l=d*inversesqrt(r2); float nl=max(dot(N,l)*.85+.15,0.); c+=uPC[i]*a*nl; vec3 h=normalize(l+V); S+=uPC[i]*a*pow(max(dot(N,h),0.),40.)*sp*1.5; }
 return c;}
vec3 fogColor(vec3 dir){ return mix(uFogCol,uFogTop,smoothstep(-.05,.55,dir.z))*(1.+uFlash*2.6); }
float fogAmt(vec3 w,float d){ float f=1.-exp(-pow(d*uFogD,1.35)); f+=uFogLow*(1.-exp(-d*.02))*exp(-max(w.z,0.)*.09)*(.7+.6*vn(w.xy*.05+uTime*.12)); return min(f,uFogMax);}
`;
const VS = `
attribute vec3 col; attribute vec4 aux; varying vec3 vW,vN,vC; varying vec4 vA; varying vec2 vUv;
#ifdef CROWD
attribute vec4 iPos; attribute vec3 iA,iB,iC; attribute float part; uniform float uTime; uniform float uCheer;
#endif
void main(){ vec3 p=position; vec3 n=normal; vC=vec3(1.); vA=vec4(0.);
#ifdef COL
 vC=col; vA=aux;
#endif
#ifdef USE_INSTANCING
 p=(instanceMatrix*vec4(p,1.)).xyz; n=normalize(mat3(instanceMatrix)*n);
#ifdef USE_INSTANCING_COLOR
 vC*=instanceColor;
#endif
#endif
#ifdef CROWD
 vC= part<.5?iA:(part<1.5?iB:(part<2.5?iC:(part<3.5?iB*.6:(part<4.5?vec3(.02):iA)))); vA=vec4(0.,0.,0.,.3);
 float ph=fract(iPos.x*7.31+iPos.y*3.17); 
 if(part>4.5){ float up=uCheer*step(ph,.55)*(2.5+.35*sin(uTime*9.+ph*40.)); float c=cos(up),s=sin(up); vec3 q=p-vec3(0.,0.,4.); p=vec3(q.x,q.y*c-q.z*s,q.y*s+q.z*c)+vec3(0.,0.,4.); n=vec3(n.x,n.y*c-n.z*s,n.y*s+n.z*c);}
 p.z+=abs(sin(uTime*(2.+uCheer*6.)+ph*30.))*(.06+uCheer*.45*step(ph,.6));
 float a=iPos.w, ca=cos(a),sa=sin(a); p=vec3(p.x*ca-p.y*sa,p.x*sa+p.y*ca,p.z); n=vec3(n.x*ca-n.y*sa,n.x*sa+n.y*ca,n.z); p+=vec3(iPos.xy,iPos.z);
#endif
 vUv=uv; vec4 w=modelMatrix*vec4(p,1.); vW=w.xyz; vN=mat3(modelMatrix)*n; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FS = COMMON + `
varying vec3 vW,vN,vC; varying vec4 vA; varying vec2 vUv;
uniform sampler2D map; uniform vec3 tint; uniform float uRough;
void main(){ if(uClip>.5&&vW.z<.02) discard; vec3 N=normalize(vN); vec3 D=vW-cameraPosition; float d=length(D); vec3 V=-D/d; 
#ifdef TWOSIDE
 if(dot(N,V)<0.) N=-N;
#endif
 vec3 b=vC*tint; vec3 E=vec3(0.); float sp=vA.w;
#ifdef MAP
 vec4 tx=texture2D(map,vUv);
 #ifdef CUT
 if(tx.a<.4) discard;
 #endif
 #ifdef FACE
 float inb=step(0.,vUv.x)*step(vUv.x,1.)*step(0.,vUv.y)*step(vUv.y,1.); b=mix(tint,pow(tx.rgb,vec3(2.2)),tx.a*inb);
 #else
 b=pow(tx.rgb,vec3(2.2))*tint;
 #endif
#endif
#ifdef COL
 E=b*vA.x; float st=floor(vA.y+.5); float sd=floor(vA.z*8.+.5)*.125;
 if(st>.5&&abs(N.z)<.6){ float u=abs(N.x)>abs(N.y)?vW.y:vW.x; float side=abs(N.x)>abs(N.y)?17.:3.; vec2 cs=st<1.5?vec2(2.7,4.4):(st<2.5?vec2(1.7,3.3):vec2(4.2,5.0)); vec2 q=vec2(u,vW.z)/cs; vec2 id=floor(q),f=fract(q);
  float fw=max(fwidth(q.x),fwidth(q.y)); float far=smoothstep(.25,.7,fw);
  float r=h2(id+sd*13.7+side),r2=h2(id*1.7+sd*5.1+side+9.);
  float in_=0.; float aa=fw*1.2+.01;
  if(st<1.5){ float hw=.27*sqrt(clamp((.90-f.y)/.34,0.,1.)); in_=smoothstep(aa,-aa,abs(f.x-.5)-hw)*smoothstep(.14-aa,.14+aa,f.y); }
  else if(st<2.5){ in_=smoothstep(aa,-aa,abs(f.x-.5)-.27)*smoothstep(aa,-aa,abs(f.y-.5)-.36); }
  else if(st<3.5){ in_=smoothstep(aa,-aa,abs(f.x-.5)-.25)*smoothstep(aa,-aa,abs(f.y-.5)-.29); }
  float mull=1.-.75*smoothstep(.05,.02,abs(f.x-.5))*(1.-far)-.6*smoothstep(.03,.01,abs(f.y-.48))*(1.-far);
  float lit=step(1.-uLit,r); vec3 wc=mix(vec3(1.,.50,.15),vec3(1.,.72,.38),r2); wc=mix(wc,vec3(.45,.68,1.),step(.90,r2));
  if(st>3.5) in_=0.;
  // stone / brick
  vec2 bq= st>2.5&&st<3.5||st>4.5 ? vec2(u/.9,vW.z/.36):vec2(u/3.1,vW.z/1.55); bq.x+=.5*mod(floor(bq.y),2.); vec2 bf=fract(bq); float bw=max(fwidth(bq.x),fwidth(bq.y)); float jo=(1.-smoothstep(.0,.07,min(bf.x*(st>2.5?.4:.5),bf.y))) *(1.-smoothstep(.15,.5,bw));
  b*= (.78+.44*mix(h2(floor(bq)),.5,smoothstep(.2,.6,bw)))*(1.-.5*jo)*(.75+.5*fbm(vec2(u,vW.z*.35)*.12+sd));
  float streak=.75+.25*vn(vec2(u*1.3,vW.z*.05)); b*=streak;
  if(st<2.5){ b*=1.-.35*smoothstep(.32,.5,abs(f.x-.5))*0.-.3*smoothstep(.08,.0,f.y); b*=1.+.35*smoothstep(.40,.5,abs(f.x-.5)); }
  vec3 glass=vec3(.012,.018,.035)+uFlash*vec3(.25,.3,.42);
  float flick=1.; 
  vec3 win=wc*(.55+1.0*r2)*lit*mull*2.0*flick;
  float cov=mix(in_,.30,far); b=mix(b,glass,cov); vec3 av=vec3(1.,.6,.27)*uLit*1.5; E+=mix(win*in_,av*.42,far)*(st>3.5?0.:1.); if(in_>.5) sp=1.2;
 }
#endif
 vec3 S; vec3 L=lights(vW,N,V,sp,S); 
#ifdef ACTOR
 float rim=pow(1.-max(dot(N,V),0.),2.6);
#ifdef CROWD
 rim*=.38;
#endif
 L*=uActGain; E+=uRim*rim*(.35+.65*max(N.z,0.)+.4*abs(N.x))*(1.+uFlash*3.);
#endif
 vec3 c=b*L+S*.5; float f=fogAmt(vW,d); c=mix(c,fogColor(-V),f)+E*(1.-f*.72); if(!(dot(c,c)<1.e9)) c=vec3(0.);
 gl_FragColor=vec4(c,1.); }`;
export function uber(o = {}) {
  const defs = {}; if (o.col !== false && !o.map && !o.crowd) defs.COL = 1; if (o.map) defs.MAP = 1; if (o.face) defs.FACE = 1; if (o.cut) defs.CUT = 1; if (o.actor) defs.ACTOR = 1; if (o.crowd) defs.CROWD = 1; if (o.two) defs.TWOSIDE = 1; if (o.flat) delete defs.COL;
  return new THREE.ShaderMaterial({ defines: defs, vertexShader: VS, fragmentShader: FS, side: o.two ? THREE.DoubleSide : THREE.FrontSide,
    uniforms: { ...U, map: { value: o.map || null }, tint: { value: V3(...(o.tint || [1, 1, 1])) }, uRough: { value: .5 }, uCheer: { value: 0 } } });
}
export const MAT = { solid: uber(), two: uber({ two: 1 }) };

// ------------------------------------------------------------------ geometry batches
export class Batch {
  constructor() { this.p = []; this.n = []; this.c = []; this.a = []; this.i = []; }
  _v(p, n, c, a) { this.p.push(...p); this.n.push(...n); this.c.push(...c); this.a.push(...a); return this.p.length / 3 - 1; }
  quad(a, b, c, d, col, ax) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [d[0] - a[0], d[1] - a[1], d[2] - a[2]]; let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...n) || 1; n = n.map(q => q / l); const i = [a, b, c, d].map(q => this._v(q, n, col, ax)); this.i.push(i[0], i[1], i[2], i[0], i[2], i[3]); }
  tri(a, b, c, col, ax) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...n) || 1; n = n.map(q => q / l); const i = [a, b, c].map(q => this._v(q, n, col, ax)); this.i.push(...i); }
  // o: {em: glow, win: 1 gothic | 2 ribs | 3 brick+windows | 4 stone | 5 brick, seed, spec, yaw (deg)}
  box(x, y, z, sx, sy, sz, color, o = {}) { // x, y centre; z = BOTTOM
    const c = typeof color === 'string' ? lin(color) : color, ax = [o.em || 0, o.win || 0, o.seed || 0, o.spec ?? .25]; const a = (o.yaw || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), hx = sx / 2, hy = sy / 2;
    const P = (i, j, k) => { const u = i * hx, v = j * hy; return [x + u * ca - v * sa, y + u * sa + v * ca, z + k * sz]; };
    this.quad(P(-1, 1, 0), P(-1, 1, 1), P(1, 1, 1), P(1, 1, 0), c, ax); this.quad(P(1, -1, 0), P(1, -1, 1), P(-1, -1, 1), P(-1, -1, 0), c, ax);
    this.quad(P(1, 1, 0), P(1, 1, 1), P(1, -1, 1), P(1, -1, 0), c, ax); this.quad(P(-1, -1, 0), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, 0), c, ax);
    this.quad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1), c, ax); if (z > .05) this.quad(P(-1, 1, 0), P(1, 1, 0), P(1, -1, 0), P(-1, -1, 0), c, ax); return this; }
  cone(x, y, z, r0, r1, h, color, o = {}) { const n = o.sides || 4, rot = (o.rot ?? (n === 4 ? 45 : 0)) * Math.PI / 180, c = typeof color === 'string' ? lin(color) : color, ax = [o.em || 0, o.win || 0, o.seed || 0, o.spec ?? .25];
    for (let k = 0; k < n; k++) { const a = rot + 2 * Math.PI * k / n, b = rot + 2 * Math.PI * (k + 1) / n; const A = [x + r0 * Math.cos(a), y + r0 * Math.sin(a), z], B = [x + r0 * Math.cos(b), y + r0 * Math.sin(b), z];
      if (r1 > .001) { const C = [x + r1 * Math.cos(b), y + r1 * Math.sin(b), z + h], D = [x + r1 * Math.cos(a), y + r1 * Math.sin(a), z + h]; this.quad(A, B, C, D, c, ax); this.tri(D, C, [x, y, z + h], c, ax); } else this.tri(A, B, [x, y, z + h], c, ax); } return this; }
  // pointed gothic arch plate standing on z, facing +y (yaw turns it); w wide, h high, extruded by dep
  lancet(x, y, z, w, h, dep, color, o = {}) { const c = typeof color === 'string' ? lin(color) : color, ax = [o.em || 0, o.win || 0, o.seed || 0, o.spec ?? .25]; const a = (o.yaw || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a); const sp = h * (o.spring ?? .6), pts = [[-w / 2, 0], [-w / 2, sp]], N = 7;
    for (let k = 1; k <= N; k++) { const u = k / N; pts.push([-w / 2 * Math.sqrt(Math.max(0, 1 - Math.pow(u, 1.7))) , sp + (h - sp) * u]); } const all = pts.concat(pts.slice(0, -1).reverse().map(q => [-q[0], q[1]]));
    const P = (q, k) => { const u = q[0], v = k; return [x + u * ca - v * sa, y + u * sa + v * ca, z + q[1]]; };
    for (let k = 0; k < all.length - 1; k++) { const A = all[k], B = all[k + 1]; this.tri(P([0, sp * .8], dep), P(A, dep), P(B, dep), c, ax); if (!o.flat) this.quad(P(A, 0), P(B, 0), P(B, dep), P(A, dep), c, ax); } this.tri(P([0, sp * .8], dep), P(all[all.length - 1], dep), P(all[0], dep), c, ax); return this; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute('aux', new THREE.Float32BufferAttribute(this.a, 4)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(this.p.length / 3 * 2), 2)); g.setIndex(this.i); return g; }
  mesh(parent, two = true) { if (!this.i.length) return null; const m = new THREE.Mesh(this.geo(), two ? MAT.two : MAT.solid); parent && parent.add(m); return m; }
}

// ------------------------------------------------------------------ world
export const W = { scene: new THREE.Scene(), lights: [], halos: [], cones: [], ticks: [], ground: null, env: {}, casters: [] };
export const cam = new THREE.PerspectiveCamera(50, 9 / 16, .15, 3000); cam.up.set(0, 0, 1);
export let R = null, RES = [720, 1280];
let rtMain, rtRefl, rtSh, rtA, rtB, rtC, rtD, rtE, rtF, quadScene, quadCam, quad;
const light = (p, color, power, range) => { const l = { p: V3(...p), c: V3(...(typeof color === 'string' ? lin(color) : color)), i: power, r: range, on: 1 }; W.lights.push(l); return l; };
export { light };
const HF = THREE.HalfFloatType;
export function init(w, h, canvas) {
  RES = [w, h]; R = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setPixelRatio(1); R.setSize(w, h, false); R.autoClear = true; R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping;
  const rt = (a, b, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), { type: HF, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
  rtMain = rt(w, h, { samples: 4, depthBuffer: true, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) });
  rtRefl = rt(w * .5, h * .5, { depthBuffer: true }); rtSh = new THREE.WebGLRenderTarget(1024, 1024, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); U.uShadow.value = rtSh.texture;
  rtA = rt(w / 4, h / 4); rtB = rt(w / 4, h / 4); rtC = rt(w / 4, h / 4); rtD = rt(w / 4, h / 4); rtE = rt(w / 16, h / 16); rtF = rt(w / 16, h / 16);
  quadScene = new THREE.Scene(); quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quadScene.add(quad);
}
const depthMat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'vec4 pk(float d){vec4 e=fract(vec4(1.,255.,65025.,16581375.)*d);e-=e.yzww*vec4(1./255.,1./255.,1./255.,0.);return e;} void main(){gl_FragColor=pk(gl_FragCoord.z);}' });
const FSQ = 'varying vec2 v; void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const pass = (fs, u) => new THREE.ShaderMaterial({ vertexShader: FSQ, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false });
const PB = pass(`varying vec2 v; uniform sampler2D t; uniform vec2 px; uniform float th; void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)*px;c+=min(texture2D(t,v+o).rgb,vec3(14.));}c*=.25;float l=max(c.r,max(c.g,c.b));c*=smoothstep(th,th+.9,l);gl_FragColor=vec4(c,1.);}`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: .75 } });
const PC = pass(`varying vec2 v; uniform sampler2D t,dz; uniform vec2 px; uniform float n,f,D,k; void main(){vec4 s=vec4(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)*px;vec2 q=v+o;float z=texture2D(dz,q).r*2.-1.;float d=2.*n*f/(f+n-z*(f-n));float w=smoothstep(D*1.12,D*1.7+3.,d)+.0005;s+=vec4(min(texture2D(t,q).rgb,vec3(8.))*w,w);}gl_FragColor=s*.25;}`, { t: { value: null }, dz: { value: null }, px: { value: new THREE.Vector2() }, n: { value: .15 }, f: { value: 3000 }, D: { value: 10 }, k: { value: 1 } });
const PG = pass(`varying vec2 v; uniform sampler2D t; uniform vec2 d; void main(){vec4 s=texture2D(t,v)*.204;s+=(texture2D(t,v+d*1.41)+texture2D(t,v-d*1.41))*.304;s+=(texture2D(t,v+d*3.29)+texture2D(t,v-d*3.29))*.094;gl_FragColor=s;}`, { t: { value: null }, d: { value: new THREE.Vector2() } });
const PF = pass(NOISE + `varying vec2 v; uniform sampler2D t,b1,b2,df,dz; uniform float n,f,D,dofK,bloom,expo,sat,soft,time,flash,fade,glitch,vig; uniform vec3 shad,high;
void main(){ vec2 q=v; if(glitch>0.){float l=floor(v.y*90.);q.x+=(h1(l+floor(time*24.)*7.)-.5)*.06*glitch*step(.72,h1(l*3.1+floor(time*24.)));} 
 vec3 c=texture2D(t,q).rgb; if(glitch>0.){c.r=texture2D(t,q+vec2(.006*glitch,0.)).r;c.b=texture2D(t,q-vec2(.006*glitch,0.)).b;}
 if(dofK>0.){float z=texture2D(dz,q).r*2.-1.;float d=2.*n*f/(f+n-z*(f-n));float w=smoothstep(D*1.12,D*1.7+3.,d)*dofK;vec4 b=texture2D(df,q);c=mix(c,b.rgb/max(b.a,1e-4),clamp(w,0.,1.));}
 c+=texture2D(b1,q).rgb*bloom+texture2D(b2,q).rgb*bloom*1.15; c*=expo; if(soft>0.){float m=max(c.r,max(c.g,c.b)); float lim=.72; if(m>lim) c*=mix(1.,(lim+(m-lim)/(1.+(m-lim)*1.15))/m,soft);}
 c=max(c,0.); c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2));
 float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,sat); c+=shad*(1.-smoothstep(0.,.45,l))+high*smoothstep(.45,1.,l);
 vec2 e=(v-.5)*vec2(1.,1.15); c*=1.-vig*smoothstep(.28,.85,length(e)); c+=(h2(v*913.+fract(time)*71.)-.5)*.022; c*=fade; gl_FragColor=vec4(c,1.);} `,
  { t: { value: null }, b1: { value: null }, b2: { value: null }, df: { value: null }, dz: { value: null }, n: { value: .15 }, f: { value: 3000 }, D: { value: 10 }, dofK: { value: 0 }, bloom: { value: .55 }, expo: { value: 1 }, sat: { value: 1.12 }, soft: { value: 0 }, time: { value: 0 }, flash: { value: 0 }, fade: { value: 1 }, glitch: { value: 0 }, vig: { value: .5 }, shad: { value: V3(-.004, .0, .016) }, high: { value: V3(.012, .004, -.01) } });
export const POST = PF.uniforms;
function blit(m, target) { quad.material = m; R.setRenderTarget(target); R.render(quadScene, quadCam); }

// ------------------------------------------------------------------ wet ground (planar mirror)
const reflM = new THREE.Matrix4(), rcam = new THREE.PerspectiveCamera();
export function ground(mode, o = {}) {
  const m = new THREE.ShaderMaterial({ defines: { MODE: mode }, uniforms: { ...U, refl: { value: null }, reflM: { value: reflM }, wet: { value: o.wet ?? 1 }, rip: { value: o.ripple ?? 1 }, c1: { value: V3(...lin(o.c1 || '#1a1c22')) }, c2: { value: V3(...lin(o.c2 || '#2c2e36')) }, c3: { value: V3(...lin(o.c3 || '#d9a93a')) } },
    vertexShader: 'varying vec3 vW; varying vec4 vR; uniform mat4 reflM; void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vR=reflM*w;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: COMMON + `varying vec3 vW; varying vec4 vR; uniform sampler2D refl; uniform float wet,rip; uniform vec3 c1,c2,c3;
void main(){ if(uClip>.5) discard; vec3 D=vW-cameraPosition; float d=length(D); vec3 V=-D/d; vec2 p=vW.xy; vec3 b=c1; float pud=smoothstep(.42,.6,fbm(p*.11+3.)); float ro=mix(1.,.12,pud); vec3 E=vec3(0.); float lw=fwidth(p.x)+fwidth(p.y);
#if MODE==1
 // street along y: road |x|<10.5, kerbs, paved walks, lane dashes, zebra crossings
 float ax=abs(p.x); b=c1*(.7+.6*vn(p*3.)); if(ax>10.5){ vec2 t=p/2.6; vec2 f=fract(t); b=c2*(.8+.35*h2(floor(t)))*(1.-.5*(1.-smoothstep(0.,.05+lw*.3,min(f.x,f.y)))); b=mix(b,c2*1.7,step(ax,11.1)); }
 else { float y=mod(p.y,9.); b=mix(b,vec3(.62,.5,.2)*.55,step(ax,.18)*step(y,5.)*.9); float zy=mod(p.y+6.,72.); if(zy<6.) b=mix(b,vec3(.55),step(.5,fract(p.x/2.1))*.8*(.6+.4*vn(p*4.))); }
#elif MODE==2
 // grand square: ring paving
 float r=length(p); float a=atan(p.y,p.x); vec2 t=vec2(r/3.,a*24./6.2832); vec2 f=fract(t); b=mix(c1,c2,h2(floor(t)))*(1.-.45*(1.-smoothstep(0.,.05,min(f.x,min(f.y,1.-f.y)*r*.1)))); float g=smoothstep(.35,.15,abs(r-13.))+smoothstep(.35,.15,abs(r-25.)); b=mix(b,c3*.5,g);
#elif MODE==3
 // polished marble with veins and metal inlay
 vec2 t=p/5.; vec2 f=fract(t); float v=fbm(p*.5+fbm(p*.9)*2.5); float ve=smoothstep(.035,.0,abs(v-.47)); b=c1*(.7+.7*v)+c2*ve; ro=.05; pud=1.; float g=1.-smoothstep(.012,.02+lw*.12,min(min(f.x,1.-f.x),min(f.y,1.-f.y))); b=mix(b,c3,g*.9);
#elif MODE==4
 // cracked alley
 vec2 t=p/3.4; vec2 f=fract(t); float cr=smoothstep(.03,.0,abs(fbm(p*.6)-.5)); b=mix(c1,c2,fbm(p*.4))*(.75+.4*h2(floor(t)))*(1.-.4*(1.-smoothstep(0.,.04,min(f.x,f.y))))*(1.-.6*cr); pud=smoothstep(.40,.52,fbm(p*.16+9.)); ro=mix(.9,.06,pud);
#elif MODE==5
 // dark tiles
 vec2 t=p/2.; vec2 f=fract(t); b=mix(c1,c2,mod(floor(t.x)+floor(t.y),2.))*(1.-.5*(1.-smoothstep(0.,.03+lw*.2,min(f.x,f.y)))); ro=.22; pud=.75;
#elif MODE==6
 // open water
 float wv=fbm(p*.045+uTime*.10)+.5*fbm(p*.16-uTime*.16); b=mix(c1,c2,wv*.9); ro=.35; pud=1.; E+=c3*pow(clamp(wv-.72,0.,1.),2.)*1.2;
#elif MODE==7
 // cobbles
 vec2 t=p/vec2(1.5,1.1); t.x+=.5*mod(floor(t.y),2.); vec2 f=fract(t); float e_=min(min(f.x,1.-f.x)*1.3,min(f.y,1.-f.y)); b=mix(c1,c2,h2(floor(t)))*(.62+.5*smoothstep(0.,.16+lw*.4,e_))*(.8+.4*fbm(p*.2)); ro=.5; pud=smoothstep(.55,.7,fbm(p*.09+3.))*.7;
#endif
 vec2 nz=(vec2(vn(p*2.6+uTime*2.2),vn(p*2.6+31.-uTime*2.))-.5)*rip*mix(.35,1.,pud); float dd=clamp(d*.02,.15,1.); vec2 q=vR.xy/vR.w; q+=nz*vec2(.012,.03)/dd*.5; float bl=(.004+.030*ro)/max(dd,.35)*.6; 
 vec3 rf=texture2D(refl,q).rgb*.28; rf+=texture2D(refl,q+vec2(0.,bl)).rgb*.2+texture2D(refl,q-vec2(0.,bl)).rgb*.2; rf+=texture2D(refl,q+vec2(bl*.18,bl*2.1)).rgb*.16+texture2D(refl,q-vec2(bl*.18,bl*2.1)).rgb*.16;
 float fr=pow(1.-max(V.z,0.),2.2); float k=wet*mix(.10,.85,fr)*mix(.42,1.,pud); vec3 S; vec3 N=normalize(vec3(nz*.25,1.)); vec3 L=lights(vW,N,V,.5*pud,S); vec3 c=b*L*(1.-.35*pud*wet)+S*.35+rf*k; float fg=fogAmt(vW,d); c=mix(c,fogColor(-V),fg)+E; gl_FragColor=vec4(c,1.);} ` });
  const g = new THREE.PlaneGeometry(o.size || 1600, o.size || 1600); const me = new THREE.Mesh(g, m); W.scene.add(me); W.ground = me; me.userData.m = m; return me;
}

// ------------------------------------------------------------------ sky
export function sky(o = {}) {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...U, hor: { value: V3(...lin(o.horizon || '#4a3346')) }, zen: { value: V3(...lin(o.zenith || '#0b0f1e')) }, cl: { value: V3(...lin(o.cloud || '#2c3148')) } },
    vertexShader: 'varying vec3 d; void main(){d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*900.,1.); gl_Position=p.xyww;}',
    fragmentShader: COMMON + `varying vec3 d; uniform vec3 hor,zen,cl; void main(){vec3 n=normalize(d); vec3 c=mix(hor,zen,smoothstep(-.02,.42,n.z)); vec2 p=n.xy/(max(n.z,0.)+.16); float k=fbm(p*1.1+uTime*.05); float k2=fbm(p*2.6-uTime*.07+k); float cc=smoothstep(.36,.72,k*.6+k2*.45); c=mix(c,cl*(.45+1.1*k2),cc*smoothstep(-.02,.12,n.z)); c*=1.+uFlash*(1.5+7.*smoothstep(.35,.7,k2)); c+=uFlash*vec3(.05,.06,.11)*(1.+k*3.); c=mix(c,fogColor(n),1.-smoothstep(-.05,.20,n.z)); gl_FragColor=vec4(c,1.);} ` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), m); s.frustumCulled = false; s.renderOrder = -10; W.scene.add(s); return s;
}

// ------------------------------------------------------------------ glows, cones, rain
const corner = new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]);
let haloMesh = null; const HMAX = 700;
export const halo = (p, color, size, k = 1) => { const h = { p: V3(...p), c: V3(...(typeof color === 'string' ? lin(color) : color)), s: size, k }; W.halos.push(h); return h; };
function buildHalos() { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(corner, 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('ip', new THREE.InstancedBufferAttribute(new Float32Array(HMAX * 4), 4)); g.setAttribute('ic', new THREE.InstancedBufferAttribute(new Float32Array(HMAX * 3), 3));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...U }, vertexShader: 'attribute vec4 ip; attribute vec3 ic; varying vec2 v; varying vec3 c; varying float z; uniform float uFogD,uClip; void main(){v=position.xy;c=ic;vec4 p=viewMatrix*vec4(ip.xyz,1.);float d=length(p.xyz);c*=exp(-d*uFogD*.55); p.xy+=position.xy*ip.w; p.xyz-=normalize(p.xyz)*min(ip.w*.5,.8); z=ip.z; gl_Position=projectionMatrix*p; if(uClip>.5&&ip.z<0.) gl_Position=vec4(9.);}', fragmentShader: 'varying vec2 v; varying vec3 c; void main(){float r=length(v);if(r>1.)discard;float a=pow(1.-r,2.6)*.75+.9*exp(-r*r*70.);gl_FragColor=vec4(c*a,1.);}' });
  haloMesh = new THREE.Mesh(g, m); haloMesh.frustumCulled = false; haloMesh.renderOrder = 20; W.scene.add(haloMesh); }
function syncHalos() { const n = Math.min(HMAX, W.halos.length), a = haloMesh.geometry.attributes; for (let i = 0; i < n; i++) { const h = W.halos[i]; a.ip.setXYZW(i, h.p.x, h.p.y, h.p.z, h.s); a.ic.setXYZ(i, h.c.x * h.k, h.c.y * h.k, h.c.z * h.k); } a.ip.needsUpdate = a.ic.needsUpdate = true; haloMesh.geometry.instanceCount = n; }
// soft light beam from the origin along -z (rotate the returned object)
export function beam(color, len, r, k = .25, r0 = .15) { const g = new THREE.CylinderGeometry(r0, r, len, 28, 1, true); g.translate(0, -len / 2, 0); g.rotateX(Math.PI / 2);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...U, c: { value: V3(...lin(color)) }, k: { value: k }, L: { value: len } }, vertexShader: 'varying float h; varying vec3 n,w; uniform float L; void main(){h=clamp(-position.z/L,0.,1.);n=normalize(mat3(modelMatrix)*normal);vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}', fragmentShader: NOISE + 'varying float h; varying vec3 n,w; uniform vec3 c; uniform float k,uTime; void main(){vec3 V=normalize(cameraPosition-w);float a=pow(abs(dot(normalize(n),V)),1.8)*pow(1.-h,1.3)*smoothstep(0.,.04,h);a*=.7+.6*vn(w.xy*.3+w.z*.2+uTime*.5);gl_FragColor=vec4(c*a*k,1.);}' });
  const o = new THREE.Mesh(g, m); o.renderOrder = 15; o.frustumCulled = false; return o; }
let rainM = null;
export function rain(o = {}) { const N = o.n || 5200, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(corner, 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const r = rng(5), a = new Float32Array(N * 4); for (let i = 0; i < N * 4; i++) a[i] = r(); g.setAttribute('ir', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = N;
  const u = { ...U, org: { value: V3(0, 0, 0) }, box: { value: V3(...(o.box || [40, 40, 30])) }, lim: { value: new THREE.Vector4(...(o.lim || [-9999, 9999, -9999, 9999])) }, k: { value: o.k ?? .5 }, wind: { value: V3(o.wind ?? 3.5, 0, -58) } };
  rainM = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: u, vertexShader: 'attribute vec4 ir; uniform vec3 org,box,wind; uniform vec4 lim; uniform float uTime,uFlash; varying float a; varying vec2 v; void main(){v=position.xy;vec3 p=mod(ir.xyz*box+wind*uTime*(.85+.3*ir.w)-org+box*.5,box)+org-box*.5; vec3 dir=normalize(wind); vec3 e=cameraPosition-p; float d=length(e); vec3 s=normalize(cross(dir,e)); float L=.55+.75*ir.w; vec3 q=p+dir*position.y*L+s*position.x*(.010+d*.00075); a=smoothstep(1.2,4.,d)*(1.-smoothstep(box.x*.36,box.x*.5,d))*(.35+.65*ir.w); if(p.z<0.||p.x<lim.x||p.x>lim.y||p.y<lim.z||p.y>lim.w) a=0.; gl_Position=a>0.?projectionMatrix*viewMatrix*vec4(q,1.):vec4(9.);}', fragmentShader: 'varying float a; varying vec2 v; uniform float k,uFlash; void main(){float s=(1.-abs(v.x))*(1.-v.y*v.y); gl_FragColor=vec4(vec3(.50,.62,.85)*a*s*k*(1.+uFlash*4.),1.);}' }));
  rainM.frustumCulled = false; rainM.renderOrder = 30; W.scene.add(rainM);
  if (o.splash !== false) { const M = 1100, g2 = new THREE.InstancedBufferGeometry(); g2.setAttribute('position', new THREE.BufferAttribute(corner, 3)); g2.setIndex([0, 1, 2, 0, 2, 3]); const b = new Float32Array(M * 4); for (let i = 0; i < M * 4; i++) b[i] = r(); g2.setAttribute('ir', new THREE.InstancedBufferAttribute(b, 4)); g2.instanceCount = M;
    const s = new THREE.Mesh(g2, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: u, vertexShader: 'attribute vec4 ir; uniform vec3 org; uniform vec4 lim; uniform float uTime; varying float l; varying vec2 v; float h(float n){return fract(sin(n)*43758.5453);} void main(){v=position.xy;float t=uTime*2.6+ir.w*7.; float c=floor(t); l=fract(t); vec2 p=vec2(h(ir.x*91.+c*3.7),h(ir.y*57.+c*5.3))*44.-22.+floor(org.xy); float s=.05+.42*l; bool cut=p.x<lim.x||p.x>lim.y||p.y<lim.z||p.y>lim.w; gl_Position=cut?vec4(9.):projectionMatrix*viewMatrix*vec4(p+position.xy*s,.05,1.);}', fragmentShader: 'varying float l; varying vec2 v; uniform float k; void main(){float r=length(v);float a=smoothstep(.55,.85,r)*smoothstep(1.,.85,r)*(1.-l)*(1.-l);gl_FragColor=vec4(vec3(.5,.6,.8)*a*.9*k,1.);}' })); s.frustumCulled = false; s.renderOrder = 12; W.scene.add(s); }
  return rainM; }
// drifting fog bank cards / cloud puffs
export function puffs(list, color = '#39405c', k = .5) { const n = list.length, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(corner, 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const a = new Float32Array(n * 4); list.forEach((q, i) => a.set(q, i * 4)); g.setAttribute('ip', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, c: { value: V3(...lin(color)) }, k: { value: k } }, vertexShader: 'attribute vec4 ip; varying vec2 v; varying float s,d; uniform float uTime; void main(){v=position.xy;s=fract(ip.x*.317+ip.y*.713+ip.z*.11)*50.;vec4 p=viewMatrix*vec4(ip.xyz+vec3(uTime*1.5,0.,0.),1.);d=-p.z;p.xy+=position.xy*ip.w*vec2(1.,.62);gl_Position=projectionMatrix*p;}', fragmentShader: NOISE + 'varying vec2 v; varying float s,d; uniform vec3 c; uniform float k,uTime,uFlash; void main(){float r=length(v);if(r>1.)discard;float n=fbm(v*2.1+s+uTime*.06);float a=smoothstep(1.,.15,r+.65*(n-.35))*k*smoothstep(2.,22.,d);float hi=fbm(v*3.+s*2.+vec2(0.,.4));gl_FragColor=vec4(c*(.55+1.1*hi+v.y*.25)*(1.+uFlash*(4.+8.*hi)),a);}' })); m.frustumCulled = false; m.renderOrder = 25; W.scene.add(m); return m; }
// jagged lightning bolt (hidden until its flash)
export function bolt(x, y, z0, z1, seed = 1, w = 1) { const r = rng(seed * 977), B = new Batch(); const seg = (ax, ay, az, bz, w0, dep) => { let px = ax, py = ay, pz = az; const n = Math.max(4, Math.round((az - bz) / 11)); for (let i = 0; i < n; i++) { const nx = px + r(-1, 1) * 9, ny = py, nz = pz - (az - bz) / n, ww = w0 * (1 - i / n * .5); B.quad([px - ww, py, pz], [px + ww, py, pz], [nx + ww * .9, ny, nz], [nx - ww * .9, ny, nz], [.75, .85, 1.], [26, 0, 0, 0]); if (dep < 2 && r() < .32) seg(nx, ny, nz, nz - r(18, 45), ww * .45, dep + 1); px = nx; py = ny; pz = nz; } }; seg(x, y, z1, z0, w, 0); const m = B.mesh(W.scene); m.visible = false; m.frustumCulled = false; return m; }

// ------------------------------------------------------------------ canvas screens
const screenVS = 'varying vec2 v; varying vec3 w,n; void main(){v=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*p;}';
export function screen(x, y, z, w, h, o = {}) { // centre x,y,z; faces +y unless yaw; o.draw(ctx,W,H,t) every frame when o.live
  const cw = o.px || 512, ch = Math.round(cw * h / w), cv = document.createElement('canvas'); cv.width = cw; cv.height = ch; const ctx = cv.getContext('2d'); const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.NoColorSpace; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.anisotropy = 4;
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...U, t: { value: tx }, k: { value: o.k ?? 1.5 }, led: { value: o.led ?? 1 }, px: { value: new THREE.Vector2(cw / 3, ch / 3) } }, vertexShader: screenVS, fragmentShader: COMMON + 'varying vec2 v; varying vec3 w,n; uniform sampler2D t; uniform float k,led; uniform vec2 px; void main(){if(uClip>.5&&w.z<.02)discard;vec3 c=pow(texture2D(t,v).rgb,vec3(2.2));vec2 f=abs(fract(v*px)-.5);float fw=fwidth(v.x*px.x);c*=mix(1.,1.-.45*smoothstep(.3,.5,max(f.x,f.y)),led*(1.-smoothstep(.2,.6,fw)));c*=1.+.06*led*sin(v.y*px.y*.6-uTime*9.);float d=distance(w,cameraPosition);float g=fogAmt(w,d);gl_FragColor=vec4(c*k*(1.-g*.6)+fogColor(normalize(w-cameraPosition))*g*.6,1.);}' });
  const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.rotation.order = 'ZXY'; me.rotation.set(Math.PI / 2, 0, Math.PI + (o.yaw || 0) * Math.PI / 180); me.rotation.set(0, 0, 0); // plane faces +z -> make it stand up facing +y
  const q = new THREE.Matrix4().makeBasis(V3(-1, 0, 0), V3(0, 0, 1), V3(0, 1, 0)); const yq = new THREE.Matrix4().makeRotationZ((o.yaw || 0) * Math.PI / 180); me.matrixAutoUpdate = false; me.matrix.copy(yq).multiply(q).setPosition(x, y, z); (o.parent || W.scene).add(me);
  const s = { me, m, ctx, cv, tx, live: o.live, draw: o.draw, W: cw, H: ch, drawn: false }; s.tick = t => { if (s.draw && (s.live || !s.drawn)) { ctx.save(); s.draw(ctx, cw, ch, t); ctx.restore(); tx.needsUpdate = true; s.drawn = true; } }; W.ticks.push(t => s.tick(t)); return s; }

// ------------------------------------------------------------------ avatars
const conv = p => [p[0], -p[2], p[1]]; const TL = new THREE.TextureLoader(), TX = {}, AV = {};
export const tex = async url => TX[url] || (TX[url] = await new Promise((ok, no) => TL.load(url, t => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; ok(t); }, undefined, no)));
const FACES = {}; export async function faces(names) { for (const n of names) if (n && !FACES[n]) FACES[n] = await tex('/assets/generated/faces/' + n + '.png').catch(() => null); }
function ameshGeo(g) { const o = new THREE.BufferGeometry(), v = [], n = [], u = []; g.verts.forEach(p => v.push(...conv(p))); g.normals.forEach(p => n.push(...conv(p))); g.uvs.forEach(p => u.push(p[0], 1 - p[1])); o.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); o.setIndex(g.faces.flat()); return o; }
async function loadAv(name) { if (AV[name]) return AV[name]; const base = '/assets/avatars_classic/' + name + '/'; const d = await (await fetch(base + 'avatar.json')).json(); const a = { d, geo: {}, acc: [], body: await tex(base + 'body.png'), face: await tex(base + d.parts.Head.texture) }; for (const k in d.parts) a.geo[k] = ameshGeo(d.parts[k]); a.bodyMat = uber({ map: a.body, actor: 1 }); for (const c of d.accessories) { const t = c.texture ? await tex(base + c.texture) : null; a.acc.push({ part: c.part, geo: ameshGeo(c), mat: t ? uber({ map: t, actor: 1, two: 1, cut: 1, tint: c.tint.map(q => Math.pow(q, 2.2)) }) : uber({ actor: 1, two: 1, flat: 1, tint: c.tint.map(q => Math.pow(q, 2.2)) }) }); } return AV[name] = a; }
export async function rig(name, scale = 1) { const a = await loadAv(name), d = a.d, root = new THREE.Group(), joints = {}, parts = {}; const order = Object.keys(d.parts).sort((p, q) => (d.parts[p].parent !== null) - (d.parts[q].parent !== null)); const headMat = uber({ map: a.face, face: 1, actor: 1, tint: d.parts.Head.color.map(q => Math.pow(q, 2.2)) });
  for (const k of order) { const p = d.parts[k], j = new THREE.Group(), tx = p.texture || ''; const me = new THREE.Mesh(a.geo[k], tx === 'body.png' ? a.bodyMat : headMat); if (tx.startsWith('limb_')) me.material = uber({ map: await tex('/assets/avatars_classic/' + name + '/' + tx), actor: 1 }); me.castShadow = true;
    if (p.parent === null) { root.add(j); const c = conv(p.center); j.position.set(c[0], c[1], c[2] + 3); j.add(me); } else { parts[p.parent].add(j); const c = conv(p.pivot), e = conv(p.center); j.position.set(...c); j.add(me); me.position.set(e[0] - c[0], e[1] - c[1], e[2] - c[2]); } joints[k] = j; parts[k] = me; }
  for (const c of a.acc) { const m = new THREE.Mesh(c.geo, c.mat); parts[c.part].add(m); }
  root.scale.setScalar(scale); const blob = null; W.scene.add(root); W.casters.push(root); const me = { root, joints, parts, headMat, own: a.face, name }; (W.people = W.people || []).push(me); return me; }
export function setFace(r, f) { r.headMat.uniforms.map.value = (f && FACES[f]) || r.own; }
export function poseRig(r, st, orders) { r.root.position.set(...st.loc); r.root.rotation.set(0, 0, st.yaw); r.root.visible = st.vis !== false; for (const k in st.joints) { const j = r.joints[k], e = st.joints[k]; j.rotation.set(e[0], e[1], e[2], (orders[k] || 'XYZ').split('').reverse().join('')); } setFace(r, st.face); }
// a photo of someone (canvas): used on billboards, files and photo walls
export async function portrait(name, o = {}) { const w = o.w || 384, h = o.h || 480, keep = W.scene.children.filter(c => c.visible); keep.forEach(c => c.visible = false); const n0 = W.casters.length, rs = []; const list = Array.isArray(name) ? name : [name];
  for (let i = 0; i < list.length; i++) { const r = await rig(list[i]); setFace(r, (o.faces || [])[i] || o.face); r.root.position.x = (i - (list.length - 1) / 2) * -2.7; r.root.rotation.z = (o.yaw || 0) * Math.PI / 180 + (list.length > 1 ? (i ? .22 : -.22) : 0); rs.push(r); }
  W.casters.length = n0; const c = new THREE.PerspectiveCamera(o.fov || 26, w / h, .1, 100); c.up.set(0, 0, 1); const tz = o.z ?? 4.15; c.position.set(0, o.dist || 8.5, tz + .15); c.lookAt(0, 0, tz); const s = { s: U.uSky.value.clone(), g: U.uGnd.value.clone(), k: U.uKeyCol.value.clone(), d: U.uKeyDir.value.clone(), f: U.uFogD.value, l: U.uFogLow.value, sh: U.uShadowK.value, a: U.uActGain.value };
  U.uSky.value.set(.5, .52, .6); U.uGnd.value.set(.2, .2, .25); U.uKeyCol.value.set(.9, .85, .78); U.uKeyDir.value.set(-.45, .7, .5).normalize(); U.uFogD.value = 0; U.uFogLow.value = 0; U.uShadowK.value = 0; U.uActGain.value = 1; const pl = U.uPC.value.map(q => q.clone()); U.uPC.value.forEach(q => q.set(0, 0, 0));
  const rt = new THREE.WebGLRenderTarget(w, h, { samples: 4 }); const bg = lin(o.bg || '#5b6478'); R.setClearColor(new THREE.Color(...bg), 1); R.setRenderTarget(rt); R.clear(); R.render(W.scene, c); const px = new Uint8Array(w * h * 4); R.readRenderTargetPixels(rt, 0, 0, w, h, px); R.setRenderTarget(null); R.setClearColor(0, 1); rt.dispose(); rs.forEach(r => W.scene.remove(r.root)); keep.forEach(q => q.visible = true); U.uSky.value.copy(s.s); U.uGnd.value.copy(s.g); U.uKeyCol.value.copy(s.k); U.uKeyDir.value.copy(s.d); U.uFogD.value = s.f; U.uFogLow.value = s.l; U.uShadowK.value = s.sh; U.uActGain.value = s.a; U.uPC.value.forEach((q, i) => q.copy(pl[i]));
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'), im = x.createImageData(w, h); for (let y = 0; y < h; y++) for (let i = 0; i < w; i++) { const a = (y * w + i) * 4, b = ((h - 1 - y) * w + i) * 4; for (let q = 0; q < 3; q++) im.data[a + q] = 255 * Math.pow(px[b + q] / 255, 1 / 2.2); im.data[a + 3] = 255; } x.putImageData(im, 0, 0); return cv; }

// ------------------------------------------------------------------ far crowd (thousands of simple block people)
export const overlap = (a, b, m = 0) => { const dx = b[0] - a[0], dy = b[1] - a[1]; if (Math.hypot(dx, dy) > 2.1 * ((a[4] || 1) + (b[4] || 1)) || Math.abs((a[3] || 0) - (b[3] || 0)) > 4) return false; const ax = q => [[Math.cos(q[2] || 0), Math.sin(q[2] || 0)], [-Math.sin(q[2] || 0), Math.cos(q[2] || 0)]], A = ax(a), C = ax(b); for (const n of [...A, ...C]) { const e = (X, s) => (2.0 * s - m) * Math.abs(X[0][0] * n[0] + X[0][1] * n[1]) + (.52 * s - m) * Math.abs(X[1][0] * n[0] + X[1][1] * n[1]); if (Math.abs(dx * n[0] + dy * n[1]) >= e(A, a[4] || 1) + e(C, b[4] || 1)) return false; } return true; };   // two people (x, y, yaw, z, scale) inside each other?
export function crowd(spots, o = {}) { if (W.tidy) { const cell = new Map(), k = (x, y) => Math.floor(x / 4.2) + ',' + Math.floor(y / 4.2); spots = spots.filter(p => { if ((W.folk || []).some(q => overlap(p, q))) return false; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const q of cell.get(k(p[0] + i * 4.2, p[1] + j * 4.2)) || []) if (overlap(p, q)) return false; const c = k(p[0], p[1]); cell.has(c) ? cell.get(c).push(p) : cell.set(c, [p]); return true; }); W.spots = (W.spots || []).concat(spots); } const B = new Batch(), part = []; const add = (id, ...a) => { const n0 = B.p.length / 3; B.box(...a); for (let i = n0; i < B.p.length / 3; i++) part.push(id); }; const w = [1, 1, 1]; add(1, -.5, 0, 0, .96, .96, 2, w); add(1, .5, 0, 0, .96, .96, 2, w); add(0, 0, 0, 2, 2, 1, 2, w); add(5, -1.5, 0, 2, .96, .96, 2, w); add(5, 1.5, 0, 2, .96, .96, 2, w); add(2, 0, 0, 4, 1.15, 1.15, 1.1, w); add(3, 0, -.08, 4.75, 1.3, 1.3, .55, w); add(3, 0, -.45, 4.2, 1.3, .55, .8, w); add(4, -.22, .58, 4.6, .13, .05, .24, w); add(4, .22, .58, 4.6, .13, .05, .24, w); add(4, 0, .58, 4.33, .5, .05, .08, w);
  const g0 = B.geo(), g = new THREE.InstancedBufferGeometry(); g.index = g0.index; for (const k of ['position', 'normal', 'uv']) g.setAttribute(k, g0.attributes[k]); g.setAttribute('part', new THREE.Float32BufferAttribute(part, 1)); const n = spots.length, r = rng(o.seed || 3), ip = new Float32Array(n * 4), a = new Float32Array(n * 3), b = new Float32Array(n * 3), c = new Float32Array(n * 3);
  const sh = ['#1c4fd0', '#c22533', '#1f8a4c', '#e2a325', '#6a35b8', '#e8e8ee', '#22242c', '#d9628f', '#2aa3b8', '#8a4a22', '#3a4460', '#b8b8c2'].map(q => lin(q).map(v => v * (o.mute ?? .62))), PAL = (o.pal || []).map(lin), pt = ['#1b1d26', '#2b3a5c', '#3c3c44', '#4a3526', '#15161c'].map(lin), dk = ['#12141c', '#1a1c28', '#20222e'].map(lin), sk = ['#F5CDB0', '#EAB892', '#C68A5E', '#8D5A3B', '#6B4430', '#F5CD30'].map(lin);
  spots.forEach((s, i) => { ip.set([s[0], s[1], s[3] || 0, s[2]], i * 4); a.set(PAL.length ? PAL[Math.floor(r() * PAL.length)] : o.dark ? dk[i % 3] : sh[Math.floor(r() * sh.length)], i * 3); b.set(pt[Math.floor(r() * pt.length)], i * 3); c.set(sk[Math.floor(r() * sk.length)], i * 3); }); g.setAttribute('iPos', new THREE.InstancedBufferAttribute(ip, 4)); g.setAttribute('iA', new THREE.InstancedBufferAttribute(a, 3)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(b, 3)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(c, 3)); g.instanceCount = n;
  const m = new THREE.Mesh(g, uber({ crowd: 1, actor: 1 })); m.material.uniforms.uCheer.value = o.cheer || 0; m.frustumCulled = false; W.scene.add(m); return m; }

// real characters standing in the front rows: [x, y, yaw, avatar, z]; o.cheer = arms up and bouncing
export async function people(list, o = {}) { for (let i = 0; i < list.length; i++) { const [x, y, a, n, z = 0] = list[i], r = await rig(n), ph = hash(i * 7.3 + x) * 6.28, ch = hash(i + 41) < (o.cheer || 0), J = r.joints; if (o.face) setFace(r, Array.isArray(o.face) ? o.face[i % o.face.length] : o.face);
  W.ticks.push(t => { const w = t * (ch ? 8 : 1.9) + ph; r.root.position.set(x, y, z + (ch ? Math.abs(Math.sin(w)) * .55 : 0)); r.root.rotation.z = a + Math.sin(t * .8 + ph) * .07; J.Head.rotation.set(o.up ? .22 : Math.sin(w * .5) * .05, 0, Math.sin(t * .9 + ph) * .14); const L = J['Left Arm'], Q = J['Right Arm']; if (ch) { L.rotation.x = 2.7 + Math.sin(w * 1.1) * .3; Q.rotation.x = 2.7 + Math.cos(w) * .3; } else { L.rotation.x = Math.sin(w) * .06; Q.rotation.x = -Math.sin(w) * .06; } }); } }
// ------------------------------------------------------------------ one frame
const shCam = new THREE.OrthographicCamera(-20, 20, 20, -20, 1, 120); shCam.up.set(0, 0, 1);
let lightPick = { cut: -1, idx: [] };
export function setEnv(e) { const s = (k, v) => v !== undefined && U[k].value.set(...(typeof v === 'string' ? lin(v) : v)); W.env = e; s('uSky', e.sky); s('uGnd', e.gnd); s('uRim', e.rim); s('uFogCol', e.fog); s('uFogTop', e.fogTop); if (e.key) U.uKeyCol.value.set(...e.key); W.fogD = U.uFogD.value = e.fogD ?? .008; U.uFogMax.value = e.fogMax ?? .95; U.uFogLow.value = e.fogLow ?? 0; U.uLit.value = e.lit ?? .42; U.uShadowK.value = e.shadow ?? .75; U.uActGain.value = e.act ?? 1; PF.uniforms.expo.value = e.expo ?? 1; PF.uniforms.bloom.value = e.bloom ?? .5; PF.uniforms.sat.value = e.sat ?? 1.12; PF.uniforms.soft.value = e.soft ?? 0; }
export function frame(fr, t, info) { // fr: baked frame (cam, actors); info: {cut key, flash, dof, fade, glitch}
  if (!haloMesh) buildHalos();
  const c = fr.cam, pos = V3(...c.pos), tg = V3(...c.target); U.uTime.value = t; U.uFlash.value = info.flash || 0; U.uFogD.value = W.fogD * (c.fog ?? 1);
  cam.up.set(0, 0, 1); cam.position.copy(pos); cam.lookAt(tg); if (c.roll) cam.rotateZ(c.roll * Math.PI / 180); cam.fov = c.fov; cam.aspect = RES[0] / RES[1]; cam.updateProjectionMatrix(); cam.projectionMatrix.elements[8] += 2 * c.sx * RES[1] / RES[0]; cam.projectionMatrix.elements[9] += 2 * c.sy; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(true);
  for (const f of W.ticks) f(t, fr);
  const D = pos.distanceTo(tg), fwd = tg.clone().sub(pos).setZ(0).normalize(), right = V3(fwd.y, -fwd.x, 0);
  // key light: from beside the camera (faces always readable) unless the set fixes it
  const e = W.env, az = (info.keyAz ?? e.keyAz ?? 38) * Math.PI / 180, el = (e.keyEl ?? 42) * Math.PI / 180; const kd = e.keyDir ? V3(...e.keyDir).normalize() : fwd.clone().multiplyScalar(-Math.cos(az)).add(right.clone().multiplyScalar(Math.sin(az))).multiplyScalar(Math.cos(el)).add(V3(0, 0, Math.sin(el))); U.uKeyDir.value.copy(kd);
  // the 10 strongest lights around the subject, chosen once per shot so nothing pops
  const key = info.cut; if (lightPick.cut !== key || info.moving) { const mid = tg.clone().lerp(pos, .25); lightPick = { cut: key, idx: W.lights.map((l, i) => [l.i * Math.max(l.c.x, l.c.y, l.c.z) / Math.pow(1 + l.p.distanceToSquared(mid) / (l.r * l.r), 2), i]).sort((a, b) => b[0] - a[0]).slice(0, NL).map(q => q[1]) }; }
  for (let i = 0; i < NL; i++) { const l = W.lights[lightPick.idx[i]]; if (l) { U.uPL.value[i].set(l.p.x, l.p.y, l.p.z, 1 / (l.r * l.r)); U.uPC.value[i].copy(l.c).multiplyScalar(l.i * l.on); } else U.uPC.value[i].set(0, 0, 0); }
  syncHalos(); if (rainM) { const o = pos.clone().add(tg.clone().sub(pos).normalize().multiplyScalar(13)); rainM.material.uniforms.org.value.set(o.x, o.y, Math.max(o.z, 9)); }
  // shadow map: avatars + anything marked as a caster
  if (U.uShadowK.value > .01) { const r = Math.min(26, Math.max(9, D * .9)); shCam.left = -r; shCam.right = r; shCam.top = r; shCam.bottom = -r; const ct = tg.clone(); ct.z = Math.min(ct.z, 6); shCam.position.copy(ct).add(kd.clone().multiplyScalar(60)); shCam.lookAt(ct); shCam.updateProjectionMatrix(); shCam.updateMatrixWorld(true); U.uShadowM.value.multiplyMatrices(shCam.projectionMatrix, shCam.matrixWorldInverse);
    const vis = W.scene.children.map(o => o.visible); W.scene.children.forEach(o => { if (!W.casters.includes(o)) o.visible = false; }); W.scene.overrideMaterial = depthMat; R.setClearColor(0xffffff, 1); R.setRenderTarget(rtSh); R.clear(); R.render(W.scene, shCam); W.scene.overrideMaterial = null; R.setClearColor(0, 1); W.scene.children.forEach((o, i) => o.visible = vis[i]); }
  // mirror pass
  if (W.ground && W.ground.visible && pos.z < (W.mirrorMax ?? 90)) { rcam.up.set(0, 0, -1); rcam.position.set(pos.x, pos.y, -pos.z); rcam.up.copy(V3(0, 1, 0).applyQuaternion(cam.quaternion)); rcam.up.z *= -1; const lk = V3(0, 0, -1).applyQuaternion(cam.quaternion); lk.z *= -1; rcam.lookAt(rcam.position.clone().add(lk)); rcam.updateMatrixWorld(true);
    // mirrored view is left/right flipped: sample it with its own projection
    rcam.projectionMatrix.copy(cam.projectionMatrix); rcam.projectionMatrix.elements[8] *= -1; rcam.projectionMatrixInverse.copy(rcam.projectionMatrix).invert(); reflM.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(rcam.projectionMatrix).multiply(rcam.matrixWorldInverse); W.ground.userData.m.uniforms.refl.value = null; W.ground.visible = false; U.uClip.value = 1; const rv = rainM && rainM.visible; if (rainM) rainM.visible = false; R.setRenderTarget(rtRefl); R.clear(); R.render(W.scene, rcam); if (rainM) rainM.visible = rv; U.uClip.value = 0; W.ground.visible = true; W.ground.userData.m.uniforms.refl.value = rtRefl.texture; }
  R.setRenderTarget(rtMain); R.clear(); R.render(W.scene, cam);
  const [w, h] = RES, set = (m, o) => { for (const k in o) m.uniforms[k].value = o[k]; }; const px = new THREE.Vector2(1 / w, 1 / h), g = (a, b, dx, dy) => { PG.uniforms.t.value = a.texture; PG.uniforms.d.value.set(dx, dy); blit(PG, b); };
  set(PB, { t: rtMain.texture, px }); PB.uniforms.th.value = e.bloomTh ?? .8; blit(PB, rtA); g(rtA, rtB, 4 / w, 0); g(rtB, rtA, 0, 4 / h); g(rtA, rtE, 6 / w, 0); g(rtE, rtF, 16 / w, 0); g(rtF, rtE, 0, 16 / h); g(rtE, rtF, 30 / w, 0); g(rtF, rtE, 0, 30 / h);
  const dk = info.dof ?? 0; if (dk > 0) { set(PC, { t: rtMain.texture, dz: rtMain.depthTexture, px, D }); blit(PC, rtC); const s = .6 + dk * 1.1; for (const m of [1, 1.7]) { g(rtC, rtD, 4 * s * m / w, 0); g(rtD, rtC, 0, 4 * s * m / h); } }
  set(PF, { t: rtMain.texture, b1: rtA.texture, b2: rtE.texture, df: rtC.texture, dz: rtMain.depthTexture, D, dofK: dk > 0 ? 1 : 0, time: t, flash: info.flash || 0, fade: info.fade ?? 1, glitch: info.glitch || 0 }); blit(PF, null);
  if (W.hud) for (const m of W.hud) if (m.on) { R.autoClear = false; quad.material = m.mat; R.setRenderTarget(null); R.render(quadScene, quadCam); R.autoClear = true; }   // lettering goes on last, crisp
}
