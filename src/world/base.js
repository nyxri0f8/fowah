// Shared pieces for every world: noise, sky, light, terrain, water, small props.
import * as THREE from 'three'
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z)
export const C = h => new THREE.Color(h)
export const small = matchMedia('(max-width: 820px), (pointer: coarse)').matches
export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
export const rand = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }

/* ---------- a 256 px tile of soft noise, four different ones in r g b a ---------- */
export const NOISE = (() => {
  const n = 256, d = new Uint8Array(n * n * 4), r = rand(7)
  for (let ch = 0; ch < 4; ch++) {
    const acc = new Float32Array(n * n); let amp = 1, tot = 0
    for (let cells = 8; cells <= 64; cells *= 2, amp *= .5) {
      const g = Float32Array.from({ length: cells * cells }, () => r() * Math.PI * 2), k = cells / n; tot += amp
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        const px = x * k, py = y * k, i = px | 0, j = py | 0, u = px - i, v = py - j, su = u * u * u * (u * (u * 6 - 15) + 10), sv = v * v * v * (v * (v * 6 - 15) + 10)
        const q = (a, b) => { const t = g[((j + b) % cells) * cells + (i + a) % cells]; return Math.cos(t) * (u - a) + Math.sin(t) * (v - b) }
        const a = q(0, 0), b = q(1, 0), c = q(0, 1), e = q(1, 1); acc[y * n + x] += amp * (a + (b - a) * su + (c - a) * sv + (a - b - c + e) * su * sv)
      }
    }
    for (let i = 0; i < n * n; i++) d[i * 4 + ch] = Math.max(0, Math.min(255, 127.5 + acc[i] / tot * 230))
  }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t
})()

/* ---------- shader pieces ---------- */
export const GLSL = /* glsl */`
uniform sampler2D uNoise, tEnv; uniform float uTime, uClip;
uniform vec3 uZen, uMid, uHor, uGnd, uSunC, uSun, uAmb; uniform float uGlow, uFog, uFogFall, uFogBase;
vec4 nz(vec2 p){ return texture2D(uNoise, p); }
vec3 bump(vec3 p, vec3 N, float h, float k){ vec3 a=dFdx(p), b=dFdy(p), r=cross(b,N), s=cross(N,a); float d=dot(a,r); return normalize(abs(d)*N-k*sign(d)*(dFdx(h)*r+dFdy(h)*s)+1e-9); }
float fb(vec2 p){ return nz(p).r*.55 + nz(p*2.13+.37).g*.28 + nz(p*4.31+.71).b*.17; }
/* what this place reflects, from sharp (0) to plain light from all around (5). made by bake/pack.py */
vec3 envL(vec3 d, float lv){ vec2 u=vec2(atan(d.z,d.x)*.1591549,.5-asin(clamp(d.y,-1.,1.))*.3183099); u.x=u.x<0.?u.x+1.:u.x; u.x=clamp(u.x,.002,.998); u.y=clamp(u.y,.004,.996); lv=clamp(lv,0.,5.); float a=floor(lv), f=lv-a; vec3 e=mix(texture2D(tEnv,vec2(u.x,(a+u.y)/6.)).rgb,texture2D(tEnv,vec2(u.x,(min(a+1.,5.)+u.y)/6.)).rgb,f); return (exp2(e*8.9098935)-1.)/40.; }
vec3 skyBase(vec3 d){ return envL(normalize(vec3(d.x,abs(d.y)+.04,d.z)),3.); }
vec3 haze(vec3 c, vec3 wp){
  vec3 r=wp-cameraPosition; float L=length(r); vec3 d=r/L; float mid=max((wp.y+cameraPosition.y)*.5-uFogBase,-16.);
  float f=1.-exp(-L*uFog*exp(-mid*uFogFall)); return mix(c, skyBase(normalize(vec3(d.x,max(d.y,.0)*.6+.015,d.z))), clamp(f,0.,1.));
}
`
const shared = { uNoise: { value: NOISE }, uTime: { value: 0 }, uClip: { value: -1e4 } }
export const tick = t => { shared.uTime.value = t }
export const setEnv = (A, t) => { A.tEnv.value = t }
export const setClip = v => { shared.uClip.value = v }
export function air(o) {   // colours of one world's sky and light, shared by everything in it
  return { ...shared, tEnv: { value: null }, uZen: { value: C(o.zen) }, uMid: { value: C(o.mid) }, uHor: { value: C(o.hor) }, uGnd: { value: C(o.gnd) }, uSunC: { value: C(o.sunC).multiplyScalar(o.sunI ?? 1) }, uSun: { value: V3(...o.sun).normalize() }, uAmb: { value: C(o.amb ?? o.mid).multiplyScalar(o.ambI ?? 1) }, uGlow: { value: o.glow ?? 1 }, uFog: { value: o.fog ?? .004 }, uFogFall: { value: o.fall ?? .03 }, uFogBase: { value: o.base ?? 0 } }
}
export const mat = (A, vert, frag, uniforms = {}, opt = {}) => new THREE.ShaderMaterial({ uniforms: { ...A, ...uniforms }, vertexShader: vert, fragmentShader: GLSL + frag, ...opt })

/* ---------- the shape of the moon's shore, from bake/terrain.py. Its picture comes from the photos ---------- */
export async function land(name, { size, low, high, at = [0, 0, 0], focus = [0, 0], dense = .3, cells = 420, shape }) {
  const bm = await createImageBitmap(await (await fetch(`/w/${name}-h.webp`)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), cv = document.createElement('canvas'); cv.width = cv.height = 513; const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(bm, 0, 0); const px = cx.getImageData(0, 0, 513, 513).data
  const H = new Float32Array(513 * 513); for (let i = 0; i < H.length; i++) H[i] = low + (px[i * 4] * 256 + px[i * 4 + 1]) / 65535 * (high - low)
  const raw = (x, z) => { const u = Math.min(511.999, Math.max(0, (x / size + .5) * 512)), v = Math.min(511.999, Math.max(0, (z / size + .5) * 512)), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * 513 + i; return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + 513] * (1 - a) + H[k + 514] * a) * b }
  const height = (x, z) => shape ? shape(x, z, raw(x, z)) : raw(x, z)
  const n = small ? Math.round(cells * .55) : cells, pos = new Float32Array((n + 1) ** 2 * 3), uv = new Float32Array((n + 1) ** 2 * 2), idx = new Uint32Array(n * n * 6), e = size / 2
  const place = (i, f) => { const u = i / n * 2 - 1, s = Math.abs(u); return f + (u < 0 ? -(e + f) : e - f) * (dense * s + (1 - dense) * s ** 3) }
  for (let j = 0, k = 0; j <= n; j++) for (let i = 0; i <= n; i++, k++) { const x = place(i, focus[0]), z = place(j, focus[1]); pos[k * 3] = x; pos[k * 3 + 1] = height(x, z); pos[k * 3 + 2] = z; uv[k * 2] = x / size + .5; uv[k * 2 + 1] = z / size + .5 }
  for (let j = 0, k = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; idx[k++] = a; idx[k++] = a + n + 1; idx[k++] = a + 1; idx[k++] = a + 1; idx[k++] = a + n + 1; idx[k++] = a + n + 2 }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1))
  return g.translate(...at)
}

/* ---------- still water that mirrors the world ---------- */
export function water(A, { deep = '#06131c', size = 700, rip = [], calmness = 1, tint = '#ffffff', dark = .25 }) {
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: small ? 0 : 2 }), vc = new THREE.PerspectiveCamera(), M = new THREE.Matrix4(), t = V3(), p = V3(), dir = V3()
  const rips = Array.from({ length: 5 }, (_, i) => new THREE.Vector3(...(rip[i] ?? [0, 0, 0])))
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size, 1, 1).rotateX(-Math.PI / 2), mat(A, /* glsl */`uniform mat4 uRM; varying vec4 vR; varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vR=uRM*w; gl_Position=projectionMatrix*viewMatrix*w; }`,
    /* glsl */`varying vec4 vR; varying vec3 vW; uniform sampler2D tR; uniform vec3 uDeep,uTint,uRip[5]; uniform float uCalm,uDark;
    void main(){ vec3 r=vW-cameraPosition; float L=length(r); vec3 V=-r/L; vec2 p=vW.xz;
      vec4 a=nz(p*.045+vec2(uTime*.006,uTime*.004)), b=nz(p*.19-vec2(uTime*.013,-uTime*.009)); vec2 g=((a.rg-.5)*.9+(b.gb-.5)*.6)*uCalm;
      float gust=smoothstep(.45,.75,nz(p*.006+uTime*.0012).r); g*=mix(.35,1.6,gust);
      for(int i=0;i<5;i++){ if(uRip[i].z>0.){ vec2 q=p-uRip[i].xy; float d=length(q)+.001; float w=sin(d*15.-uTime*2.6)*exp(-d*.75)*smoothstep(.05,.35,d); g+=q/d*w*uRip[i].z; } }
      vec2 uv=vR.xy/vR.w; float k=clamp(7./L,.05,1.); uv+=vec2(g.x,g.y*2.2)*.055*mix(k,1.,.35); uv.y-=abs(g.y)*.012;
      vec3 refl=texture2D(tR,clamp(uv,.001,.999)).rgb*uTint; float f=.30+.70*pow(1.-max(V.y,0.),3.);
      vec3 c=mix(uDeep,refl,f*(1.-uDark*(1.-f))); vec3 n=normalize(vec3(g.x*.35,1.,g.y*.35)); float s=pow(max(dot(reflect(-V,n),uSun),0.),500.); c+=uSunC*s*1.6;
      gl_FragColor=vec4(mix(c,skyBase(normalize(vec3(r.x,.6,r.z))),smoothstep(160.,340.,L)*.8),1.); }`,
    { tR: { value: rt.texture }, uRM: { value: M }, uDeep: { value: C(deep) }, uTint: { value: C(tint) }, uRip: { value: rips }, uCalm: { value: calmness }, uDark: { value: dark } }))
  m.frustumCulled = false
  m.mirror = (r, scene, cam, w, h) => {
    const s = small ? .4 : .6; w = Math.max(2, w * s | 0); h = Math.max(2, h * s | 0); if (rt.width !== w || rt.height !== h) rt.setSize(w, h)
    p.copy(cam.position); cam.getWorldDirection(dir); t.copy(p).add(dir); p.y *= -1; t.y *= -1; vc.position.copy(p); vc.up.set(0, 1, 0); vc.lookAt(t); vc.projectionMatrix.copy(cam.projectionMatrix); vc.projectionMatrix.elements[9] *= -1; vc.projectionMatrixInverse.copy(vc.projectionMatrix).invert(); vc.updateMatrixWorld()
    M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse)
    m.visible = false; setClip(-.01); r.setRenderTarget(rt); r.clear(); r.render(scene, vc); setClip(-1e4); m.visible = true
  }
  return m
}

export function merge(list) {   // [[geometry, matrix?]] into one
  let n = 0, k = 0; list = list.map(([g, m]) => { g = g.index ? g : (() => { const h = g.clone(); h.setIndex([...Array(g.attributes.position.count).keys()]); return h })(); if (m) { g = g.clone(); g.applyMatrix4(m) } n += g.attributes.position.count; k += g.index.count; return g })
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), I = new Uint32Array(k); let a = 0, b = 0
  for (const g of list) { P.set(g.attributes.position.array, a * 3); N.set(g.attributes.normal.array, a * 3); if (g.attributes.uv) U.set(g.attributes.uv.array, a * 2); for (let i = 0; i < g.index.count; i++) I[b++] = g.index.array[i] + a; a += g.attributes.position.count }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.BufferAttribute(U, 2)); o.setIndex(new THREE.BufferAttribute(I, 1)); return o
}
export const M4 = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V3(sx, sy, sz))

/* ---------- things drifting in the air: petals, snow, sparks. They wrap round the camera ---------- */
export function drift(A, { count, box = [16, 9, 16], wind = [.6, -.4, .2], size = .06, color = '#fff', color2 = color, petal = false, swirl = .5, alpha = .9 }) {
  if (small) count = count * .5 | 0
  const r = rand(count), g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv)
  g.setAttribute('seed', new THREE.InstancedBufferAttribute(Float32Array.from({ length: count * 4 }, r), 4)); g.instanceCount = count
  const m = new THREE.Mesh(g, mat(A, /* glsl */`attribute vec4 seed; uniform float uTime,uSize,uSwirl; uniform vec3 uBox,uWind; varying vec2 vUv; varying float vA,vS;
    void main(){ vUv=uv; vS=seed.w; float t=uTime*(.7+seed.w*.6); vec3 p=seed.xyz*uBox+uWind*t+vec3(sin(t*.9+seed.x*40.),cos(t*.7+seed.y*50.)*.4,cos(t*.8+seed.z*60.))*uSwirl; vec3 c=cameraPosition; p=mod(p-c+uBox*.5,uBox)-uBox*.5; float d=length(p/uBox)*2.; p+=c;
      vA=smoothstep(1.,.6,d)*smoothstep(.35,1.4,distance(p,c)); float s=uSize*(.5+seed.w);
      ${petal ? 'float a=t*2.+seed.x*6.,b=t*1.4+seed.y*6.; vec2 k=position.xy; vec3 o=vec3(k.x*cos(a)-k.y*sin(a)*cos(b),k.y*sin(b)+k.x*.3,k.x*sin(a)+k.y*cos(a)*cos(b)); vec4 v=viewMatrix*vec4(p+o*s,1.);' : 'vec4 v=viewMatrix*vec4(p,1.); v.xy+=position.xy*s;'} gl_Position=projectionMatrix*v; }`,
    /* glsl */`varying vec2 vUv; varying float vA,vS; uniform vec3 uA,uB; uniform float uAlpha; void main(){ vec2 p=vUv*2.-1.; ${petal ? 'float w=.62*(1.-p.y*.35); float a=smoothstep(1.,.86,length(vec2(p.x/w,p.y))); a*=1.-smoothstep(.0,.12,p.y-.82+abs(p.x)*-1.2+.1);' : 'float a=exp(-dot(p,p)*3.5)*smoothstep(1.,.7,length(p));'} a*=vA*uAlpha; if(a<.01) discard; vec3 c=mix(uA,uB,vS); ${petal ? 'c*=(uAmb*.9+uSunC*.55)*(.75+.25*p.y);' : ''} gl_FragColor=vec4(c,a); }`,
    { uSize: { value: size }, uSwirl: { value: swirl }, uBox: { value: V3(...box) }, uWind: { value: V3(...wind) }, uA: { value: C(color) }, uB: { value: C(color2) }, uAlpha: { value: alpha } }, { transparent: true, depthWrite: false, side: THREE.DoubleSide }))
  m.frustumCulled = false; m.renderOrder = 8; return m
}

/* ---------- soft sheets of mist ---------- */
export function mist(A, list, { color = '#fff', alpha = .6, speed = 1 } = {}) {   // list: [x, y, z, width, height, opacity]
  const g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv)
  g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.slice(0, 3))), 3)); g.setAttribute('dim', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.slice(3, 6))), 3)); g.instanceCount = list.length
  const m = new THREE.Mesh(g, mat(A, /* glsl */`attribute vec3 at,dim; varying vec2 vUv; varying vec3 vD,vW; void main(){ vUv=uv; vD=vec3(dim.z,at.x,at.z); vec3 r=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0])); vec3 p=at+r*position.x*dim.x+vec3(0.,position.y*dim.y,0.); vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    /* glsl */`varying vec2 vUv; varying vec3 vD,vW; uniform vec3 uCol; uniform float uAl,uSp; void main(){ vec2 p=vUv*2.-1.; float n=fb(vUv*vec2(.9,.4)+vD.yz*.017+vec2(uTime*.006*uSp,0.)); float a=smoothstep(1.,.15,length(p*vec2(1.,1.05)))*smoothstep(.32,.68,n)*vD.x*uAl; a*=smoothstep(1.5,7.,distance(vW,cameraPosition)); vec3 s=skyBase(normalize(vW-cameraPosition)); gl_FragColor=vec4(mix(uCol*(uAmb+uSunC*.25),s,.35),a); }`,
    { uCol: { value: C(color) }, uAl: { value: alpha }, uSp: { value: speed } }, { transparent: true, depthWrite: false }))
  m.frustumCulled = false; m.renderOrder = 5; return m
}
