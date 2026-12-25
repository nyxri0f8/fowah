// Draws whichever place the scroll is in, and melts one into the next.
import * as THREE from 'three'
import { small, calm, tick, V3 } from './base.js'
import { WORLDS } from './worlds.js'

// the letters the hero is drawn with, from faint to bright
const INK = ' .:-+<>/01FOWAH#', sheet = () => { const n = INK.length, w = 32, h = 56, c = document.createElement('canvas'); c.width = w * n; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, h); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = "600 42px 'Martian Mono Variable', ui-monospace, Consolas, monospace"; [...INK].forEach((k, i) => { x.save(); x.beginPath(); x.rect(i * w, 0, w, h); x.clip(); x.translate(i * w + w / 2, h / 2 + 2); x.scale(.98, 1); x.fillText(k, 0, 0); x.restore() }); const t = new THREE.CanvasTexture(c); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; return t }

const FULL = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`
export class Engine {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false })
    r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.autoClear = true; r.setClearColor(0, 1)
    const rt = (s = 0, depth = false) => new THREE.WebGLRenderTarget(4, 4, { format: THREE.RGBFormat, type: THREE.UnsignedInt101111Type, samples: s, depthBuffer: depth })   // half the memory traffic of the usual kind, which is what holds shared graphics back
    const set = n => ({ A: rt(n, true), B: rt(n, true), mix: rt(), blur: [0, 1, 2].map(() => [rt(), rt()]) })
    this.sets = [set(small ? 4 : 2), set(4)]; Object.assign(this, this.sets[0])   // one for moving, one, sharper, for standing still
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.stage = new THREE.Scene(); this.stage.add(this.quad)
    const M = (f, u) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), vertexShader: FULL, fragmentShader: f, depthTest: false, depthWrite: false })
    // join: 0 = through the six-sided core, 1 = along contour lines, 2 = up through cloud
    this.join = M(`varying vec2 vUv; uniform sampler2D tA,tB; uniform float uMix,uKind,uAsp,uTime; uniform vec2 uAt;
      vec2 h2(vec2 p){ p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))); return fract(sin(p)*43758.5453)*2.-1.; }
      float gn(vec2 p){ vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f); return mix(mix(dot(h2(i),f),dot(h2(i+vec2(1,0)),f-vec2(1,0)),u.x),mix(dot(h2(i+vec2(0,1)),f-vec2(0,1)),dot(h2(i+vec2(1,1)),f-vec2(1,1)),u.x),u.y); }
      float fb(vec2 p){ return gn(p)+.5*gn(p*2.1+4.)+.25*gn(p*4.3+9.); }
      void main(){ vec2 p=(vUv-uAt)*vec2(uAsp,1.); float m=uMix; vec3 c;
        if(uKind<.5){ vec2 hp=abs(p); float hexd=max(hp.x*.866+hp.y*.5,hp.y), d=mix(hexd,length(p),.12), far=length(max(uAt,1.-uAt)*vec2(uAsp,1.))+.12; float R=.02+far*pow(m,1.7); float k=d/R; vec2 dir=p/max(d,1e-4);
          vec2 ub=uAt+(vUv-uAt)*mix(1.,.62+.38*pow(clamp(k,0.,1.),3.),smoothstep(1.,.55,m)); vec3 b=texture2D(tB,ub).rgb; float push=smoothstep(R+.16,R,d)*.05*(1.-m); vec3 a=vec3(texture2D(tA,vUv-dir*push/vec2(uAsp,1.)*1.2).r,texture2D(tA,vUv-dir*push/vec2(uAsp,1.)).g,texture2D(tA,vUv-dir*push/vec2(uAsp,1.)*.8).b);
          float w=max(fwidth(d),.0012); float in1=smoothstep(R+w,R-w,d); c=mix(a,b,in1*smoothstep(0.,.10,m)); float live=smoothstep(0.,.08,m)*smoothstep(1.,.8,m); float rim=exp(-abs(d-R)*70.)*.9+smoothstep(.10,.0,R-d)*in1*.28; c+=vec3(1.,.42,.14)*rim*live;
          float rr=(d-R)*16.; float ln=1.-smoothstep(.0,fwidth(rr)*1.6,abs(fract(rr)-.5)-.0); c+=vec3(1.,.42,.14)*ln*step(R,d)*exp(-(d-R)*5.5)*.55*live; }
        else if(uKind<1.5){ float f=fb(vUv*vec2(uAsp,1.)*2.2)*.5+.5+(vUv.y-.5)*.35; float t=mix(-.25,1.35,m); float in1=smoothstep(t+.012,t-.012,f); c=mix(texture2D(tA,vUv).rgb,texture2D(tB,vUv).rgb,in1); float q=(f-t)*26.; float ln=1.-smoothstep(0.,fwidth(q)*1.5,abs(fract(q)-.5)); c+=vec3(1.,.42,.14)*(ln*exp(-abs(f-t)*11.)*.8+exp(-abs(f-t)*60.)*.9)*smoothstep(0.,.1,m)*smoothstep(1.,.9,m); }
        else { float e=1.-m; float f=fb(vec2(vUv.x*uAsp*1.3,vUv.y*1.1-m*1.6)+uTime*.02); float up=vUv.y-mix(1.45,-.45,m)+f*.28; float cloud=smoothstep(-.42,.05,up)*smoothstep(.62,.12,up); float in1=smoothstep(.0,.2,up); vec3 cc=mix(vec3(.42,.27,.17),vec3(.05,.12,.30),smoothstep(.2,.7,m))*(.10+1.5*pow(clamp(f*.45+.5+.55*fb(vec2(vUv.x*uAsp*3.1+f*.6,vUv.y*2.6-m*3.2)-uTime*.03),0.,1.4),2.)); c=mix(texture2D(tA,vUv).rgb,texture2D(tB,vUv).rgb,in1); c=mix(c,cc,cloud*.97); }
        gl_FragColor=vec4(c,1.); }`, { tA: null, tB: null, uMix: 0, uKind: 0, uAsp: 1, uTime: 0, uAt: new THREE.Vector2(.5, .5) })
    this.down = M(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float uCut; void main(){ vec3 c=(texture2D(t,vUv+px*vec2(-.5,-.5)).rgb+texture2D(t,vUv+px*vec2(.5,-.5)).rgb+texture2D(t,vUv+px*vec2(-.5,.5)).rgb+texture2D(t,vUv+px*vec2(.5,.5)).rgb)*.25; c=min(c,vec3(12.)); float l=max(c.r,max(c.g,c.b)); if(uCut>0.) c*=smoothstep(uCut,uCut+.8,l); gl_FragColor=vec4(c,1.); }`, { t: null, px: new THREE.Vector2(), uCut: 0 })
    this.gauss = M(`varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,vUv).rgb*.227; c+=(texture2D(t,vUv+d*1.3846).rgb+texture2D(t,vUv-d*1.3846).rgb)*.3162; c+=(texture2D(t,vUv+d*3.2308).rgb+texture2D(t,vUv-d*3.2308).rgb)*.0703; gl_FragColor=vec4(c,1.); }`, { t: null, d: new THREE.Vector2() })
    this.last = M(`varying vec2 vUv; uniform sampler2D t,b0,b1,b2; uniform sampler2D tInk; uniform vec2 uRes,uCell,uPt; uniform vec2 uPx; uniform vec4 uDark; uniform float uGlyph,uBoot; uniform vec3 uSpot; uniform float uTime,uAsp,uVig,uWarm,uFade,uRush,uExp;
      vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
      float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      void main(){ vec2 q=vUv-.5; float r=dot(q,q); vec2 s=q*r*(.0012+uRush*.02); vec3 c=vec3(texture2D(t,vUv+s).r,texture2D(t,vUv).g,texture2D(t,vUv-s).b); { vec2 e=uPx; vec3 n=texture2D(t,vUv+vec2(e.x,0.)).rgb,m=texture2D(t,vUv-vec2(e.x,0.)).rgb,o=texture2D(t,vUv+vec2(0.,e.y)).rgb,k=texture2D(t,vUv-vec2(0.,e.y)).rgb; vec3 z=c/(1.+c), av=(n/(1.+n)+m/(1.+m)+o/(1.+o)+k/(1.+k))*.25; z=clamp(z+clamp((z-av)*.75,-.05,.05),0.,.985); c=z/(1.-z); } c+=texture2D(b0,vUv).rgb*.36+texture2D(b1,vUv).rgb*.22+texture2D(b2,vUv).rgb*.24;
        c*=vec3(1.+uWarm,1.,1.-uWarm); c*=1.-uVig*smoothstep(.12,.62,r*1.5); c=aces(c*uExp); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.08);
        if(uGlyph>.001){ vec2 px=vUv*uRes, id=floor(px/uCell), u=(id+.5)*uCell/uRes, o=uCell/uRes*.25; vec3 s=(texture2D(t,u+o).rgb+texture2D(t,u-o).rgb+texture2D(t,u+vec2(o.x,-o.y)).rgb+texture2D(t,u+vec2(-o.x,o.y)).rgb)*.25; s=pow(aces(s*1.25),vec3(1./2.2)); float L=dot(s,vec3(.3,.59,.11)), hot=smoothstep(.22,.55,(s.r-s.b)/max(s.r,.02))*smoothstep(.16,.4,s.r); float n=h(id+.5), tw=h(id+floor(uTime*(1.5+n*3.))); float v=clamp((L-.17)*1.42+(tw-.5)*.06,0.,.999); float k=floor(v*16.); vec2 f=fract(px/uCell); float a=texture2D(tInk,vec2((k+f.x)/16.,f.y)).r; vec3 g=mix(vec3(.80,.85,.93)*(.22+.85*v),vec3(1.,.34,.08)*(.45+.75*v),hot)*a;
          if(uBoot<.999){ float bt=uBoot*1.55-u.y*1.1-n*.3; float ink=texture2D(tInk,vec2((floor(3.+tw*12.)+f.x)/16.,f.y)).r; g=g*step(0.,bt)+vec3(1.,.34,.08)*ink*exp(-max(bt,0.)*16.)*step(0.,bt)*step(.35,n)*.75; }
          float lens=1.-smoothstep(.10,.17,length((u-uPt)*vec2(uAsp,1.))+(n-.5)*.03); float on=max(step(uGlyph*1.12-.06+(u.y-.5)*-.10,n),step(.5,lens)*step(.0,uPt.x)); on=max(on,step(length((u-uSpot.xy)*vec2(uAsp,1.))+(n-.5)*.035,uSpot.z)); float edge=smoothstep(.10,.0,abs(uGlyph*1.12-.06-n))*step(uGlyph,.985); c=mix(g+vec3(1.,.34,.08)*edge*a*.6,c,on); l=mix(l*.2,l,on); }  // the dark behind the words: x from the left, y from the right, z from below (narrow screens), w nearly all of it (long lists on short phones)
        { float x=vUv.x, y=1.-vUv.y, dk=0.; dk=max(dk,uDark.x*mix(.88,.72,min(x/.32,1.))*(1.-smoothstep(.30,.68,x))); dk=max(dk,uDark.y*mix(.88,.74,min((1.-x)/.4,1.))*(1.-smoothstep(.36,.72,1.-x))); dk=max(dk,uDark.z*(.84*smoothstep(.28,.54,y)+.13*smoothstep(.54,.66,y))); dk=max(dk,uDark.w*mix(.4,.96,smoothstep(0.,.42,y))); dk=max(dk,.34*smoothstep(.16,.0,y)); c=mix(c,vec3(.016,.024,.047),dk); }
        c+=(h(gl_FragCoord.xy+fract(uTime)*97.)-.5)*.022*(1.-l*.5); gl_FragColor=vec4(c*uFade,1.); }`, { t: null, b0: null, b1: null, b2: null, uTime: 0, uAsp: 1, uVig: .3, uWarm: 0, uFade: 0, uRush: 0, uExp: .9, tInk: null, uRes: new THREE.Vector2(), uCell: new THREE.Vector2(8, 14), uPt: new THREE.Vector2(-1, -1), uGlyph: 0, uBoot: 1, uPx: new THREE.Vector2(), uDark: new THREE.Vector4(), uSpot: new THREE.Vector3(0, 0, -1) }); document.fonts.load("600 42px 'Martian Mono Variable'", 'FOWAH01').catch(() => {}).then(() => { this.last.uniforms.tInk.value = sheet() })
    this.worlds = {}; this.ptr = { x: 0, y: 0, tx: 0, ty: 0 }; this.q = this.qs = 1; this.still = 0; this.shown = 0
    addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { this.ptr.tx = e.clientX / innerWidth * 2 - 1; this.ptr.ty = e.clientY / innerHeight * 2 - 1; this.ptr.on = true } }, { passive: true })
    this.size()
  }
  load(name, arg) { return this.worlds[name] ??= { wait: WORLDS[name](arg, this.r).then(async w => { if (this.keep?.includes(name) ?? true) await w.photo.want(true); if (!this.shown && !this.first) { this.first = name; w.photo.feed(true) } w.cam = new THREE.PerspectiveCamera(35, 1, .05, 1200); w.scene.updateMatrixWorld(true); const keep = this.r.getRenderTarget(); this.r.setRenderTarget(this.A); await this.r.compileAsync(w.scene, w.cam).catch(() => {}); this.r.setRenderTarget(keep); w.name = name; w.ptr = this.ptr; await this.warm(w); this.worlds[name] = w; return w }).catch(e => { delete this.worlds[name]; throw e }) } }
  // draw it once out of sight, one object at a time, so nothing has to be prepared while someone scrolls
  async warm(w) {
    const t = this.B, k = w.keys[1].b, rest = () => this.shown ? new Promise(r => setTimeout(r, 24)) : null; w.update(k, 0); this.pose(w, k, 0); w.after?.(w.cam); w.scene.updateMatrixWorld()
    const parts = []; for (const c of w.scene.children) c.isMesh || !c.children.length ? parts.push(c) : parts.push(...c.children)
    for (const c of parts) { const keep = this.r.getRenderTarget(); this.r.setRenderTarget(t); this.r.render(c, w.cam); this.r.setRenderTarget(keep); await rest() }
    if (w.water) { const keep = this.r.getRenderTarget(); w.water.mirror(this.r, new THREE.Scene(), w.cam, 8, 8); this.r.setRenderTarget(keep) }
  }
  // time a few frames before the curtain opens and pick the sharpness this machine can hold
  tune(name) { const w = this.worlds[name], gl = this.r.getContext(), go = () => { this.draw(w, 1, this.A, 0); this.r.setRenderTarget(this.blur[2][0]); gl.finish() }; for (let i = 0; i < 3; i++) go(); const t = performance.now(); for (let i = 0; i < 5; i++) go(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, new Float32Array(4)); const ms = (performance.now() - t) / 5; this.ms = ms; const k = Math.sqrt(1 / Math.max(ms, 1)); this.q = Math.max(.75, Math.min(1, k * Math.sqrt(12))); this.qs = Math.max(.9, Math.min(1, k * Math.sqrt(26))); this.size() }
  // play every kind of change between places once behind the curtain
  rehearse(a, b) { for (const kind of [0, 1, 2]) for (const mix of [.3, .6]) this.frame({ a, ab: 2.3, b, bb: -.3, mix, kind }, 0, 1); for (let i = 0; i < 2; i++) { this.still = 1; this.was = 2.3; this.frame({ a, ab: 2.3, mix: 0, kind: 0 }, 0, 1) } this.still = 0; this.last.uniforms.uFade.value = 0; this.shown = 0; this.r.getContext().finish() }
  ready(name) { const w = this.worlds[name]; return !!w?.scene && w.photo.here() }
  // only the places next to the scroll keep their pictures in memory
  near(list) { this.keep = list; return Promise.all(Object.keys(this.worlds).filter(k => this.worlds[k].scene).map(k => this.worlds[k].photo.want(list.includes(k)))) }
  size() {
    const w = innerWidth, h = this.r.domElement.clientHeight || innerHeight, cap = small ? 1.7 : 1.5, D = Math.min(devicePixelRatio, small ? 2 : cap), FW = w * D | 0, FH = h * D | 0, fit = (t, q) => { const d = Math.min(devicePixelRatio, cap) * q, W = Math.max(2, w * d | 0), H = Math.max(2, h * d | 0); if (t.W === W && t.H === H) return; t.W = W; t.H = H; for (const x of [t.A, t.B, t.mix]) x.setSize(W, H); t.blur.forEach((b, i) => b.forEach(x => x.setSize(Math.max(2, W >> i + 2), Math.max(2, H >> i + 2)))) }
    if (this.FW !== FW || this.FH !== FH) { this.FW = FW; this.FH = FH; this.r.setPixelRatio(1); this.r.setSize(FW, FH, false); const u = this.last.uniforms; u.uRes.value.set(FW, FH); const cw = Math.round((w < 700 ? 5 : Math.max(6, Math.min(9, w / 240))) * D); u.uCell.value.set(cw, Math.round(cw * 1.7)) }
    this.asp = w / h; fit(this.sets[0], this.q); fit(this.sets[1], this.qs); Object.assign(this, this.sets[0])
  }
  pose(w, b, time) {
    const K = w.keys, hold = calm ? 0 : .28, bb = b - Math.sin(b * Math.PI * 2) / (Math.PI * 2) * hold; let i = 0; while (i < K.length - 2 && K[i + 1].b < bb) i++
    const k0 = K[Math.max(0, i - 1)], k1 = K[i], k2 = K[i + 1], k3 = K[Math.min(K.length - 1, i + 2)], u = Math.min(1, Math.max(0, (bb - k1.b) / (k2.b - k1.b))), u2 = u * u, u3 = u2 * u
    const cr = (a, b, c, d) => { const s = (k2.b - k1.b), m1 = k0 === k1 ? (c - b) : (c - a) / (k2.b - k0.b) * s, m2 = k3 === k2 ? (c - b) : (d - b) / (k3.b - k1.b) * s; return (2 * u3 - 3 * u2 + 1) * b + (u3 - 2 * u2 + u) * m1 * .85 + (-2 * u3 + 3 * u2) * c + (u3 - u2) * m2 * .85 }
    const g = (f, n) => [...Array(n)].map((_, j) => cr(k0[f][j], k1[f][j], k2[f][j], k3[f][j])), c = w.cam, p = g('p', 3), l = g('l', 3), tall = Math.min(1, Math.max(0, (1.15 - this.asp) / .45)), sl = g('s', 2), sp = g('ps', 2); let sx = sl[0] * (1 - tall) * Math.min(1, this.asp / 1.6) + sp[0] * tall, sy = sl[1] * (1 - tall) + sp[1] * tall
    if (w.origin) { const o = w.origin; for (const q of [p, l]) { q[0] += o.x; q[1] += o.y; q[2] += o.z } }
    const dist = Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]), sway = calm ? 0 : Math.min(1, dist / 6)
    c.position.set(p[0] + (Math.sin(time * .23) * .05 + this.ptr.x * .22) * sway, p[1] + (Math.sin(time * .31) * .035 - this.ptr.y * .09) * sway, p[2]); if (w.floor) c.position.y = Math.max(c.position.y, w.floor(c.position.x, c.position.z)); if (w.water) c.position.y = Math.max(c.position.y, .22)
    c.lookAt(l[0], l[1], l[2]); const f0 = cr(k0.f, k1.f, k2.f, k3.f), wide = this.asp < 1.5 ? 1 + (1.5 / this.asp - 1) * (w.black ? .52 : .34) : 1; c.fov = Math.atan(Math.tan(f0 * Math.PI / 360) * wide) * 360 / Math.PI; c.aspect = this.asp; c.updateProjectionMatrix()
    if (tall && w.who) {   // on a phone the robot (or the ship) stands in the middle, above the words
      c.updateMatrixWorld(); const v = w.head ??= new THREE.Vector3(); v.copy(w.focusAt?.(b) ?? w.focus ?? w.who.focus); v.project(c); const x = Math.abs(v.x)
      if (v.z < 1 && x < 2.8) { const k = tall * Math.min(1, (2.8 - x) / .9), up = v.y + sp[1]; sx += (-v.x - sp[0]) * k; sy += (Math.min(.62, Math.max(.24, up)) - up) * k * Math.min(1, Math.max(0, sp[1] / .1)) }
    }
    c.projectionMatrix.elements[8] -= sx; c.projectionMatrix.elements[9] -= sy; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld()
  }
  draw(w, b, rt, time) { if (w.photo.feed(true)) this.r.setRenderTarget(null); w.update(b, time); this.pose(w, b, time); w.after?.(w.cam); w.scene.updateMatrixWorld(); if (w.water) w.water.mirror(this.r, w.scene, w.cam, this.W, this.H); this.r.setRenderTarget(rt); this.r.clear(); this.r.render(w.scene, w.cam) }
  pass(m, rt) { this.quad.material = m; this.r.setRenderTarget(rt); this.r.render(this.stage, this.cam) }
  /* state: { a, ab, b, bb, mix, kind } */
  frame(s, time, dt) {
    tick(time); for (const k in this.worlds) { const w = this.worlds[k]; if (w.scene && k !== s.a && k !== s.b && w.photo.feed()) break }
    const P = this.ptr, e = 1 - Math.exp(-dt * 3); P.x += (P.tx - P.x) * e; P.y += (P.ty - P.y) * e
    const wa = this.worlds[s.a], wb = s.b && this.worlds[s.b]; if (!this.ready(s.a)) { this.shown = 0; return false }
    this.still = Math.abs(s.ab - (this.was ?? 0)) < 2e-4 && !(s.mix > .001) ? this.still + dt : 0; this.was = s.ab; Object.assign(this, this.sets[this.still > .16 && this.qs > this.q + .03 ? 1 : 0])
    this.draw(wa, s.ab, this.A, time); let src = this.A, g = wa.grade
    if (s.mix > .001 && wb && this.ready(s.b)) { this.draw(wb, s.bb, this.B, time); const u = this.join.uniforms; u.tA.value = this.A.texture; u.tB.value = this.B.texture; u.uMix.value = s.mix; u.uKind.value = s.kind; u.uAsp.value = this.asp; u.uTime.value = time; const v = this.v ??= V3(); if (s.kind === 0) { v.copy(wa.who.portal).project(wa.cam); u.uAt.value.set(v.x * .5 + .5, v.y * .5 + .5) } this.pass(this.join, this.mix); src = this.mix; g = { warm: wa.grade.warm + (wb.grade.warm - wa.grade.warm) * s.mix, vig: wa.grade.vig + (wb.grade.vig - wa.grade.vig) * s.mix } }
    let prev = src; const D = this.down.uniforms, G = this.gauss.uniforms
    this.blur.forEach(([x, y], i) => { D.t.value = prev.texture; D.px.value.set((i ? 1 : 2) / prev.width, (i ? 1 : 2) / prev.height); D.uCut.value = i ? 0 : .8; this.pass(this.down, x); G.t.value = x.texture; G.d.value.set(1 / x.width, 0); this.pass(this.gauss, y); G.t.value = y.texture; G.d.value.set(0, 1 / x.height); this.pass(this.gauss, x); prev = x })
    const dk = this.last.uniforms.uDark.value, narrow = innerWidth <= 900, short = narrow && innerHeight <= 740, ez = 1 - Math.exp(-dt * 6), on = k => k ? 1 : 0, side = s.dark?.[0], long = short && s.dark?.[1], dkTo = [on(!narrow && side === 'l'), on(!narrow && side === 'r'), on(narrow && side && !long), on(long)];['x', 'y', 'z', 'w'].forEach((k, i) => { dk[k] += (dkTo[i] - dk[k]) * ez })
    const u = this.last.uniforms; u.t.value = src.texture; u.uPx.value.set(1 / src.width, 1 / src.height); this.blur.forEach((b, i) => u['b' + i].value = b[0].texture); u.uGlyph.value = (wa.glyph ?? 0) * (1 - Math.min(1, s.mix * 4)); if (P.on) { P.gx = (P.gx ?? P.tx) + (P.tx - (P.gx ?? P.tx)) * Math.min(1, dt * 9); P.gy = (P.gy ?? P.ty) + (P.ty - (P.gy ?? P.ty)) * Math.min(1, dt * 9); u.uPt.value.set(P.gx * .5 + .5, .5 - P.gy * .5) } u.uBoot.value = wa.boot ?? 1; if (wa.spot && s.mix < .01) u.uSpot.value.copy(wa.spot); else u.uSpot.value.z = -1; u.uTime.value = calm ? 0 : time; u.uAsp.value = this.asp; u.uVig.value = g.vig; u.uWarm.value = g.warm; u.uRush.value = Math.sin(Math.PI * s.mix); this.shown = Math.min(1, this.shown + dt / 1.1); u.uFade.value = this.shown; this.pass(this.last, null)
    // keep it smooth: draw fewer pixels on slower machines
    // two pictures: one for moving (q), one for standing still (qs). Each learns its size from real frames, and only changes while nothing moves
    if (dt < .2 && s.mix === 0) { const L = this.still > .4 ? (this.rest ??= { t: 0, n: 0 }) : this.still === 0 ? (this.busy ??= { t: 0, n: 0 }) : null; if (L) { L.t += dt; L.n++ }
      if (this.still > .5) { const a = this.rest, b = this.busy, step = (o, k, min, slow, fast) => { const f = o.t / o.n; o.t = o.n = 0; let v = this[k]; if (f > slow) { o.cap = v - .05; v = Math.max(min, v * Math.max(.8, Math.sqrt(slow / f))) } else if (f < fast) v = Math.min(o.cap ?? 1, 1, v + .1); if (Math.abs(v - this[k]) > .02) { this[k] = v; this.size() } }
        if (a?.n > 45) step(a, 'qs', .8, 1 / 30, 1 / 40); if (b?.n > 60) step(b, 'q', .62, 1 / 42, 1 / 54) } }
    return true
  }
}
