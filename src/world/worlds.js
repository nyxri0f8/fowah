// The six places. The surroundings are photos made by bake/ (photo.js); the robot, cars, ship, water and sparks are live.
// Each returns { scene, who, keys, update(b, time) } where b is the scroll position counted in beats of text.
import * as THREE from 'three'
import { air, land, water, mat, merge, M4, drift, mist, V3, C, rand, small, calm } from './base.js'
import { robot, J } from './robot.js'
import { photo } from './photo.js'
import { traffic, lights, deck, blob, ship, smoke, trail, boxG, cylG, ease } from './parts.js'
const lerp = (a, b, k) => a + (b - a) * k, wave = (t, s = 1, a = 1) => calm ? 0 : Math.sin(t * s) * a

/* ---------- 1. The landing pad: a wet rooftop above a night city ---------- */
export async function port(_, r3) {
  const A = air({ zen: '#04091a', mid: '#0d2144', hor: '#3a3f5c', gnd: '#0a0a14', sunC: '#bcd4ff', sunI: .62, sun: [-.62, .55, .5], amb: '#5f7fc4', ambI: .2, fog: .0016, fall: .01, base: -60, glow: 0 }), scene = new THREE.Scene()
  const lanes = [{ a: [-190, -4, -62], b: [190, 4, -78], n: 4, v: 15 }, { a: [200, 9, -112], b: [-200, 6, -96], n: 5, v: 18 }, { a: [24, -5, 150], b: [28, -2, -230], n: 4, v: 17 }, { a: [-28, -10, -230], b: [-28, -7, 160], n: 4, v: 15 }], far = [], fr = rand(8)
  for (let i = 0; i < 9; i++) { const z = -140 - i * 40, y = -52 + fr() * 62, s = i % 2 ? 1 : -1; far.push({ a: [-420 * s, y, z], b: [420 * s, y + 4, z - 20], n: 14, v: 24, gap: 1.2 }) }
  const [bg, who, cars] = await Promise.all([photo(A, 'port', r3), robot(A, { rim: '#ff9d6a', rimI: .45, wet: 1.5, holo: 1, lamp: '#ff7a35', lampI: 1 }), traffic(A, lanes)]), trails = lights(A, far, { len: 6, size: .8 })
  scene.add(bg, who, cars, trails, blob(.62, .85), drift(A, { count: 60, box: [12, 7, 12], wind: [.2, .25, .1], size: .012, color: '#ffb27a', color2: '#9cc4ff', alpha: .45 }))
  const rimC = who.u.uRim.value.clone(), lampC = who.u.uLampC.value.clone(), tail = trail(A), hunch = V3(), core = V3(), spot = V3(), full = who.dots.geometry.instanceCount, LAP = 9; let start = -1; scene.add(tail)
  /* the hunch: leaves the robot's core, circles its head, and every few seconds takes the shape of one of the services. h is seconds since the page opened */
  const holdAt = h => { const q = Math.max(0, h - 2.6) / LAP, k = q % 1; return ease(.44, .55, k) * (1 - ease(.92, 1, k)) }
  const place = (h, b, out) => {
    const c = W.cam, hw = c ? Math.tan(c.fov * Math.PI / 360) * 2.2 * c.aspect : 1, tall = hw < .75, rx = Math.min(.62, hw * .8), a = h * 1.9 + 1.2, k = holdAt(h)
    out.set(Math.sin(a) * rx, 1.665 + Math.sin(a * .5) * .035, Math.cos(a) * .42); if (tall) spot.set(0, 1.93, .05); else spot.set(Math.min(.70, hw * .64), 1.675, .05)
    return out.lerp(spot, k).lerp(core, Math.max(1 - ease(1.5, 2.6, h), ease(.16, .52, b)))
  }
  const W = { A, scene, who, photo: bg, grade: { warm: .01, vig: .3 },
    keys: [{ b: -.6, p: [-.2, 1.46, 2.15], l: [0, 1.46, 0], f: 30, s: [0, .13], ps: [0, .07] }, { b: 0, p: [.22, 1.46, 2.2], l: [0, 1.46, 0], f: 30, s: [0, .13], ps: [0, .07] }, { b: .5, p: [2.2, 2.1, 5.4], l: [0, 1.3, -4], f: 40, s: [0, 0], ps: [0, .1] },
      { b: 1, p: [2.35, 1.75, 3.3], l: [-1.0, 1.75, -5], f: 40, s: [-.30, 0], ps: [0, .28] }, { b: 1.5, p: [3.2, 1.6, -1.2], l: [0, 1.35, 0], f: 36, s: [.1, 0], ps: [0, .2] }, { b: 2, p: [.95, 1.5, -2.5], l: [0, 1.36, 0], f: 34, s: [.44, 0], ps: [0, .3] }, { b: 2.62, p: [.12, 1.40, -1.25], l: [0, 1.34, -.1], f: 28, s: [0, 0], ps: [0, 0] }, { b: 3.1, p: [0, 1.345, -.52], l: [0, 1.34, -.1], f: 22, s: [0, 0], ps: [0, 0] }],
    update(b, t) {   // the first screen is only the robot, drawn in letters on black; the city arrives as you scroll
      const g = W.glyph = 1 - ease(.12, .6, b), city = ease(.10, .34, b); bg.dim(city); cars.visible = trails.visible = city > .3; if (who.image) who.image.visible = city > .3; who.u.uRim.value.copy(rimC).multiplyScalar(1 + g * (small ? 9 : 5)); A.uSunC.value.set('#bcd4ff').multiplyScalar(1.7 + g * (small ? 2.2 : .6))
      const turn = ease(.35, 1, b), k = ease(1.2, 1.9, b), near = b < .7; if (t > 0 && start < 0) start = t; const h = calm ? 9 : start < 0 ? 0 : t - start, open = near ? holdAt(h) * (1 - ease(.1, .3, b)) : 0
      W.boot = calm ? 1 : Math.min(1, Math.max(0, h - .2) / 1.6); who.u.uEye.value = h < 1.5 ? 0 : h < 2 ? (Math.sin(h * 70) > .1 ? 1 : .1) : 1; who.rotation.y = turn * (Math.PI - .25) + ease(1.5, 2.1, b) * .25
      who.point(J.chest, who.portalAt, core); if (near) place(h, b, hunch); const alive = near ? ease(1.4, 1.9, h) * (1 - ease(.44, .6, b)) : 0, look = near ? alive * (1 - turn) : 0, p = W.ptr ?? { x: 0, y: 0 }
      who.free = near ? hunch : null; who.dots.position.copy(hunch); who.dots.geometry.instanceCount = near ? full : 240; who.hunch.gather.value = open; who.hunch.size.value = near ? lerp(.045, small ? .115 : .135, open) * lerp(.6, 1, alive) : .034; who.hunch.boost.value = near ? lerp(.22, 1, open) * alive : 1; who.hunch.spin.value = Math.sin(h * .9) * .5; if (near) who.hunch.show(Math.floor(Math.max(0, h - 2.6) / LAP) % 6)
      who.u.uLamp.value.copy(hunch); who.u.uLampC.value.copy(lampC).multiplyScalar(alive * lerp(.8, 2.2, open)); tail.visible = near && alive > .01; if (tail.visible) tail.follow((age, v) => place(h - age, b, v), alive * (1 - open))
      who.pose(b < 1.1 ? 'proud' : 'look', b < 1.1 ? 'look' : 'proud', b < 1.1 ? ease(.5, 1, b) : k, { head: [wave(t, .5, 2) + (1 - ease(1.2, 2.1, h)) * 26 * (1 - turn) - look * (hunch.y - 1.6) * 38 + p.y * 5 * look, wave(t, .37, 3) * (1 - turn) + look * (Math.max(-1, Math.min(1, hunch.x / .6)) * 27 + p.x * 8), 0] }, t) },
    after(c) { const v = W.spot ??= V3(); const k = W.glyph > .05 && who.free ? who.u.uLampC.value.r / Math.max(.001, lampC.r) : 0; v.copy(hunch).project(c); v.set(v.x * .5 + .5, v.y * .5 + .5, k > .02 ? Math.min(1, k) * lerp(.085, small ? .10 : .165, who.hunch.gather.value) : -1) } }
  return W
}

/* ---------- 2. The skyway: flying down an avenue. The street repeats every 160 m, so it slides along with the robot ---------- */
export async function skyway(_, r3) {
  const A = air({ zen: '#070b1e', mid: '#182650', hor: '#584664', gnd: '#120a22', sunC: '#ffd9c4', sunI: .55, sun: [.5, .62, .35], amb: '#8a78d6', ambI: .2, fog: .0030, fall: .012, base: -10, glow: 0 }), scene = new THREE.Scene()
  const lanes = [{ a: [-7, 6, 70], b: [-7, 30, -680], n: 13, v: 26 }, { a: [7, 14, -680], b: [7, 2, 70], n: 14, v: 21 }, { a: [-9.6, 27, -680], b: [-9.6, 22, 70], n: 9, v: 19 }, { a: [9.4, 36, 70], b: [9.4, 44, -680], n: 9, v: 24 }], sky2 = []
  for (const [x, y, s] of [[-4, 50, 1], [5, 55, -1], [-8, 0, 1], [8, -2, -1]]) sky2.push({ a: [x, y, 90 * s], b: [x, y + 3, -680 * s], n: 40, v: 25, gap: .8 })
  const [bg, who, cars] = await Promise.all([photo(A, 'avenue', r3), robot(A, { rim: '#ffb0a0', rimI: .5 }), traffic(A, lanes, { seed: 5 })]); scene.add(bg, who, cars, lights(A, sky2, { len: 5, size: .8 }), drift(A, { count: 260, box: [16, 10, 26], wind: [0, 0, 15], size: .018, color: '#ffd2b8', color2: '#c7b4ff', swirl: .15, alpha: .5 }))
  const P = bg.info.period, an = bg.anchors, at = V3(), Z = b => 24 - 74 * (b + .6), Y = b => 16 + 6 * ease(-.4, 3.6, b) + 26 * ease(4.0, 5.8, b), O = (b, off, look, f, s, ps) => ({ b, p: off, l: look, f, s, ps })
  const W = { A, scene, who, photo: bg, origin: at, grade: { warm: .01, vig: .34 },
    keys: [O(-.6, [0, 1.0, 7.2], [0, .6, -12], 42, [0, 0], [0, .1]), O(0, [1.7, .75, 5.2], [-.6, .9, -14], 42, [.36, 0], [0, .16]), O(.45, [-2.9, .8, 2.6], [-.1, .3, -4], 42, [-.24, 0], [0, .16]), O(.68, [-3.7, .7, -.6], [.1, .1, -.5], 40, [-.46, 0], [0, .18]), O(1, [-2.5, .5, -3.9], [.2, .15, 0], 38, [-.46, 0], [0, .2]), O(2, [-3.5, 1.5, 2.0], [1.2, -.2, -3], 42, [.16, 0], [0, .2]), O(3, [1.7, 3.6, 3.0], [-.5, -1.2, -2.6], 44, [-.32, 0], [0, .2]), O(4, [2.5, -1.0, -3.8], [-.1, .15, 0], 38, [.28, 0], [0, .2]), O(4.5, [3.9, .3, 1.5], [0, .1, -1.2], 42, [0, 0], [0, .16]), O(5, [-1.2, 1.0, 5.0], [2.2, 2.2, -12], 42, [-.34, 0], [0, .2]), O(5.5, [-3.7, 1.0, 1.3], [0, .15, -1.0], 42, [0, 0], [0, .2]), O(6, [-1.0, .75, -3.1], [0, .22, 0], 36, [.40, 0], [0, .24]), O(6.62, [-.1, .42, -1.3], [0, .33, -.1], 28, [0, 0], [0, 0]), O(7.1, [0, .34, -.6], [0, .33, -.1], 22, [0, 0], [0, 0])],
    update(b, t) {
      const up = ease(5.2, 6, b), sway = wave(t, .7, .16) * (1 - up); at.set(wave(t, .43, .5) * (1 - up), Y(b) + wave(t, 1.3, .07), Z(b)); who.position.set(at.x, at.y - 1, at.z); who.rotation.set(0, Math.PI, sway); at.x *= .35
      const arm = ease(1.4, 2, b) * (1 - ease(2.6, 3.2, b)); who.pose('fly', 'rise', up, { armR: [-150 * arm, 0, -4 * arm], head: [0, wave(t, .6, 7), 0], legL: [wave(t, 2.1, 2.5), 0, 0], legR: [wave(t + 1, 2.3, 2.5), 0, 0] }, t); who.uThrust.value = lerp(1, .55, up) },
    after(c) {   // blend the photos taken nearest to the camera
      const z = c.position.z, sh = Math.floor(z / P) * P, q = z - sh, hi = ease(26, 40, c.position.y); bg.u.uShift.value.z = sh
      for (let i = 0; i < 4; i++) { const base = an[i][2], k = Math.round((q - base) / P) * P + base; bg.u.uA.value[i].z = k; bg.u.uW.value[i] = Math.max(0, 1 - Math.abs(q - k) / 40) * (1 - hi) } const k = Math.round((q - an[4][2]) / P) * P + an[4][2]; bg.u.uA.value[4].z = k; bg.u.uW.value[4] = hi } }
  return W
}

/* ---------- 3. The workshop: the hunch takes shape above the robot's hand ---------- */
export async function studio(only, r3) {
  const A = air({ zen: '#04060c', mid: '#0b1020', hor: '#1c1520', gnd: '#030406', sunC: '#c4d8ff', sunI: .62, sun: [-.6, .72, .42], amb: '#3c5488', ambI: .2, fog: 0, glow: 0 }), scene = new THREE.Scene()
  const [bg, who] = await Promise.all([photo(A, 'studio', r3), robot(A, { rim: '#ffab7a', rimI: .5, spark: '#ff7a35', holo: 1, lamp: '#ff7a3a', lampI: .32, eye: .8, wet: .8 })]); scene.add(bg, who, blob(.62, .8)); who.pose('show')
  const H = who.point(J.handR, V3(-.2655, .80, 0), V3()).add(V3(.02, .29, .03)); who.free = H; who.dots.position.copy(H); who.u.uLamp.value.copy(H); who.hunch.gather.value = 1
  // the beam that carries it
  const beam = new THREE.Mesh(cylG(.17, .022, .27, 40, 1, true), mat(A, `varying vec3 vW,vN; varying float vT; void main(){ vT=uv.y; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normal; gl_Position=projectionMatrix*viewMatrix*w; }`, `varying vec3 vW,vN; varying float vT; void main(){ float nv=abs(dot(normalize(vN),normalize(cameraPosition-vW))); float a=pow(clamp(nv,0.,1.),1.5)*pow(max(1.-vT,0.),1.6)*(.75+.25*sin(vT*60.-uTime*6.)); gl_FragColor=vec4(vec3(1.,.42,.14)*a*.5,1.); }`, {}, { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); beam.position.copy(H).y -= .155; beam.renderOrder = 6; scene.add(beam)
  const rings = new THREE.Mesh(new THREE.PlaneGeometry(.52, .52).rotateX(-Math.PI / 2), mat(A, `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, `varying vec2 vUv; void main(){ vec2 p=vUv*2.-1.; float r=length(p), a=atan(p.y,p.x), w=fwidth(r)*1.2; float l=smoothstep(w,0.,abs(r-.92))*step(.3,fract(a*2.546+uTime*.05))+smoothstep(w,0.,abs(r-.8))*.5+step(abs(r-.86),.03)*step(.72,fract(a*11.46-uTime*.12))*.7; gl_FragColor=vec4(vec3(1.,.42,.14)*l*.8,1.); }`, {}, { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); rings.position.copy(H).y -= .2; rings.renderOrder = 6; scene.add(rings, drift(A, { count: 90, box: [5, 3.4, 5], wind: [.04, .06, .02], size: .009, color: '#ff9a5c', color2: '#8fb4ff', swirl: .3, alpha: .5 }))
  const orbit = (a, dist, y) => ({ p: [H.x + Math.sin(a) * dist, H.y + y, H.z + Math.cos(a) * dist], l: [H.x, H.y - .02, H.z] }), near = (b, a, d, y, s) => ({ b, ...orbit(a, d, y), f: 30, s: [s, 0], ps: [0, .36] })
  const W = { A, scene, who, photo: bg, black: true, grade: { warm: .01, vig: .4 },
    keys: [{ b: -.6, p: [.3, 1.5, 4.6], l: [0, 1.2, 0], f: 30, s: [0, 0], ps: [0, .05] }, { b: 0, p: [-.7, 1.55, 3.1], l: [-.05, 1.28, 0], f: 30, s: [.30, 0], ps: [0, .2] }, near(1, -.30, 1.42, .02, .34), near(2, .30, 1.25, .14, .40), near(3, -.10, 1.34, -.06, .34), near(4, .46, 1.28, .04, .40), near(5, -.36, 1.40, .10, .34), near(6, .16, 1.26, .05, .40), { b: 6.62, ...orbit(0, .85, 0), f: 28, s: [0, 0], ps: [0, 0] }, { b: 7.1, ...orbit(0, .5, 0), f: 22, s: [0, 0], ps: [0, 0] }],
    update(b, t) { const k = only ?? b - 1; who.hunch.show(Math.max(0, Math.round(k) + Math.max(-.5, Math.min(.5, (k - Math.round(k)) * 1.6)))); who.hunch.gather.value = only != null ? 1 : ease(.25, .8, b) * (1 - ease(6.5, 6.9, b)); const c = W.cam, face = c ? Math.atan2(c.position.x - H.x, c.position.z - H.z) : 0; who.hunch.spin.value = face + wave(t, .5, .32); who.pose('show', 'show', 0, { head: [0, wave(t, .4, 4), 0] }, t); rings.rotation.y = calm ? 0 : t * .2 } }
  W.focus = H
  if (only != null) W.keys = [{ ...near(-1, -.34, 1.4, .05, .38) }, near(0, -.34, 1.26, .04, .38), { ...near(1, .3, 1.5, .2, .38), ps: [0, .4] }]
  return W
}

/* ---------- 4. The shipyard: a ship goes from drawing to launch ---------- */
export async function yard(_, r3) {
  const A = air({ zen: '#061432', mid: '#1f4c7c', hor: '#d59a78', gnd: '#101c2a', sunC: '#ffd2ae', sunI: .75, sun: [-.72, .34, .42], amb: '#5f8fbe', ambI: .3, fog: .0016, fall: .03, glow: 0 }), scene = new THREE.Scene(), P = V3(6, 0, -40)
  const lanes = [{ a: [-160, 24, -96], b: [170, 30, -110], n: 5, v: 14 }, { a: [170, 13, -70], b: [-160, 10, -84], n: 5, v: 12 }], far = [], fr = rand(6); for (let i = 0; i < 6; i++) { const s = i % 2 ? 1 : -1, y = 30 + fr() * 50, z = -260 - i * 50; far.push({ a: [-380 * s, y, z], b: [380 * s, y, z], n: 14, v: 22, gap: 1.2 }) }
  const [bg, who, rocket, cars] = await Promise.all([photo(A, 'yard', r3), robot(A, { rim: '#ffc9a0', rimI: .4, wet: 1.3 }), ship(A), traffic(A, lanes, { seed: 8 })]); who.rotation.y = Math.PI; rocket.position.copy(P); rocket.rotation.y = .5
  // the launch tower: a steel lattice with walkways and lamps
  const T = [], beamT = (x, y, z, w, h, d, rx = 0, ry = 0, rz = 0) => T.push([boxG(w, h, d), M4(x, y, z, rx, ry, rz)]); for (const x of [-1.6, 1.6]) for (const z of [-1.6, 1.6]) beamT(x, 18, z, .28, 36, .28); beamT(0, 18, 0, .9, 36, .9)
  for (let i = 0; i < 18; i++) { const y = 1 + i * 2; for (const k of [-1.6, 1.6]) { beamT(0, y, k, 3.3, .16, .16); beamT(k, y, 0, .16, .16, 3.3); beamT(0, y + 1, k, .1, 3.7, .1, 0, 0, (i % 2 ? 1 : -1) * 1.0); beamT(k, y + 1, 0, .1, 3.7, .1, (i % 2 ? 1 : -1) * 1.0); beamT(0, y + .95, k * 1.02, 3.2, .04, .04) } if (i % 3 === 0) beamT(0, y, 0, 3.1, .06, 3.1) }
  for (const y of [9, 17, 25]) { beamT(-4.0, y, 0, 5, .18, 1.1); for (const s of [-.55, .55]) { beamT(-4.0, y + 1.1, s, 5, .05, .05); beamT(-4.0, y + .6, s, 5, .03, .03); for (let k = 0; k < 8; k++) beamT(-6.4 + k * .7, y + .55, s, .04, 1.1, .04) } beamT(-6.3, y, 0, .5, .9, 1.5) } beamT(0, 36.4, 0, 4, .5, 4); beamT(0, 41, 0, .14, 9, .14); for (let i = 0; i < 6; i++) beamT(1.9, 3 + i * 6, .8, .12, 6, .12)
  const tower = deck(A, merge(T), { base: [.13, .135, .145], shine: 1.2, frag: `alb*=.6+.8*nz(vec2(vL.x+vL.z,vL.y*.3)).r; alb=mix(alb,vec3(.42,.10,.015),step(.5,fract(vL.y/12.))*.8); glow+=vec3(1.,.86,.62)*step(.96,fract(vL.y/6.+.02))*step(max(abs(vL.x),abs(vL.z)),1.9)*step(1.5,max(abs(vL.x),abs(vL.z)))*2.6; glow+=vec3(1.,.12,.03)*step(44.6,vL.y)*(1.5+sin(uTime*3.))*2.;` }); tower.position.set(P.x + 8.4, 0, P.z - 1.5)
  const puffs = smoke(A, { at: [6, 0, -40], color: '#c9c4c0' }), warm = new THREE.Mesh(new THREE.PlaneGeometry(90, 90).rotateX(-Math.PI / 2), mat(A, `varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`, `varying vec3 vW; uniform float uHeatF; void main(){ float r=length(vW.xz-vec2(6.,-40.)); gl_FragColor=vec4(vec3(1.,.42,.12)*uHeatF*exp(-r*.085)*1.3*(.7+.6*nz(vW.xz*.05).r),1.); }`, { uHeatF: { value: 0 } }, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); warm.position.set(6, .02, -40); warm.renderOrder = -3; const under = blob(9, .9); under.position.set(6, .01, -40)
  scene.add(bg, who, rocket, blob(.62, .8), under, tower, warm, puffs, cars, lights(A, far, { len: 6, size: .9 }), drift(A, { count: 60, box: [12, 7, 12], wind: [.5, .06, .1], size: .014, color: '#ffd9b0', color2: '#bfe0ff', alpha: .4 }))
  const W = { A, scene, who, photo: bg, grade: { warm: .01, vig: .34 }, floor: () => .3,
    keys: [{ b: -.6, p: [-.6, 2.4, 9], l: [3, 9, -40], f: 42, s: [0, 0], ps: [0, 0] }, { b: 0, p: [-1.3, 1.25, 5.4], l: [2.4, 9.5, -40], f: 44, s: [.20, 0], ps: [-.1, .2] }, { b: 1, p: [-3, 3.4, -4], l: [5.6, 13.5, -40], f: 46, s: [.26, 0], ps: [0, .24] }, { b: 2, p: [-12, 6.6, -4], l: [5.6, 14.5, -40], f: 48, s: [.26, 0], ps: [0, .24] }, { b: 3, p: [13, 6.8, -5], l: [6.4, 14, -40], f: 49, s: [-.26, 0], ps: [0, .24] }, { b: 4, p: [-7, 2, -1], l: [6, 16, -40], f: 54, s: [.24, 0], ps: [0, .24] }, { b: 5, p: [1.2, 1.0, 3.0], l: [.3, 2.9, -6], f: 46, s: [-.24, 0], ps: [0, .06] }, { b: 5.62, p: [.12, 1.40, 1.3], l: [0, 1.34, .1], f: 28, s: [0, 0], ps: [0, 0] }, { b: 6.1, p: [0, 1.345, .55], l: [0, 1.34, .1], f: 22, s: [0, 0], ps: [0, 0] }],
    update(b, t) {
      const u = rocket.u, up = ease(4.02, 5.05, b), go = Math.max(0, (b - 4.02) / 1.03); u.uBuild.value = ease(1.55, 2.3, b) * .34 + ease(2.4, 3.55, b) * .66; u.uGhost.value = lerp(.35, 1, ease(-.3, .8, b)); u.uHeat.value = ease(3.8, 4.15, b); puffs.go.value = ease(3.85, 5, b); warm.material.uniforms.uHeatF.value = u.uHeat.value * (1 - ease(4.3, 4.9, b)); under.visible = u.uBuild.value > .02 && go < .15
      const k = Math.min(1.25, go); rocket.position.set(P.x - 5 * k * k, 52 * k * k, P.z - 62 * k * k); rocket.rotation.set(-.16 * up, .5, -.20 * up); const back = ease(5.12, 5.5, b); who.rotation.y = Math.PI * (1 + back); who.pose('look', 'point', ease(4.5, 5, b) * (1 - back), { head: [wave(t, .5, 2) + 14 * back, 0, 0] }, t) } }
  W.focusAt = b => b > .5 && b < 4.5 ? V3(P.x, 13 + Math.min(20, rocket.position.y), P.z) : null
  return W
}

/* ---------- 5. The ice moon: a small base under the northern lights ---------- */
export async function moon(_, r3) {
  const A = air({ zen: '#010511', mid: '#04182c', hor: '#0e3f4a', gnd: '#03101a', sunC: '#cfeeff', sunI: .34, sun: [.62, .42, .5], amb: '#1f5f70', ambI: .3, fog: .003, fall: .045, glow: 0 }), scene = new THREE.Scene()
  const shore = await land('moon', { size: 200, low: -1.0656, high: 26.9013, at: [0, 0, -30], focus: [0, -30], cells: 260, dense: .4, shape: (x, z, h) => { const k = h - .55 - 1.3 * ease(-6, 16, z); return k > 0 ? Math.min(k, 3 + (k - 3) * .30) * .8 : k } })
  const [bg, who, cars] = await Promise.all([photo(A, 'moon', r3, { live: 1, meshes: [shore] }), robot(A, { rim: '#7dffd0', rimI: .5 }), traffic(A, [{ a: [-120, 12, -56], b: [120, 16, -66], n: 3, v: 11 }, { a: [90, 22, -84], b: [-110, 18, -70], n: 3, v: 14 }], { seed: 4 })]); who.position.set(0, -.05, 0)
  const sea = water(A, { deep: '#01060a', rip: [[0, 0, .5]], calmness: .9, tint: '#e6fbff', dark: .1 }); scene.add(bg, who, cars, sea, mist(A, [[-34, 1.4, -30, 80, 4, .5], [34, 1.6, -34, 90, 4, .5]], { color: '#9fd8d2', alpha: .3 }), drift(A, { count: 160, box: [13, 7, 13], wind: [.25, -.22, .1], size: .016, color: '#dffcff', color2: '#9fe8d4', alpha: .5 }))
  return { A, scene, who, photo: bg, water: sea, grade: { warm: -.02, vig: .34 },
    keys: [{ b: -.6, p: [.6, 1.1, 9.5], l: [0, 6, -22], f: 44, s: [0, 0], ps: [0, 0] }, { b: 0, p: [-1.0, .95, 6.2], l: [.4, 4.4, -22], f: 42, s: [.24, 0], ps: [0, .1] }, { b: 1, p: [3.2, .8, 4.0], l: [-2.0, 2.5, -10], f: 40, s: [-.2, 0], ps: [0, .16] }, { b: 2, p: [-2.4, 1.5, 3.0], l: [1.6, 2.5, -8], f: 40, s: [.22, 0], ps: [0, .34] }, { b: 3, p: [1.1, 1.25, 3.1], l: [-.1, 1.75, -3], f: 40, s: [-.32, 0], ps: [0, .16] }, { b: 4, p: [-1.4, .8, 3.3], l: [.4, 2.7, -5], f: 42, s: [.26, 0], ps: [0, .14] }, { b: 4.6, p: [-.5, 1.8, 3.4], l: [.2, 8, -8], f: 46, s: [0, 0], ps: [0, 0] }, { b: 5.1, p: [0, 7, 3], l: [0, 24, -10], f: 52, s: [0, 0], ps: [0, 0] }],
    update(b, t) { const up = ease(3.9, 4.7, b); who.rotation.y = Math.PI + .12 - ease(1.2, 2, b) * .5 - ease(2.2, 2.9, b) * (Math.PI - .85) + ease(3.2, 3.9, b) * (Math.PI - .35); who.pose('stand', 'look', ease(-.4, .2, b) * (1 - ease(2.2, 2.9, b)) + ease(3.3, 4, b), { head: [0, wave(t, .45, 5), 0] }, t); who.position.y = -.05 + up * up * 5; who.uThrust.value = ease(3.85, 4.1, b) } }
}

/* ---------- 6. Orbit: a docking deck, with the sun coming up behind the world ---------- */
export async function orbit(_, r3) {
  const S = [.30, .155, -1], A = air({ zen: '#010208', mid: '#02050f', hor: '#050b1c', gnd: '#04060c', sunC: '#ffdcb6', sunI: 1.5, sun: S, amb: '#6f96d8', ambI: .3, fog: 0, glow: 0 }), scene = new THREE.Scene()
  const [bg, who, cars, far] = await Promise.all([photo(A, 'orbit', r3), robot(A, { rim: '#ffd2a0', rimI: .5, wet: .7, shade: S }), traffic(A, [{ a: [-90, -9, -70], b: [120, 6, -120], n: 3, v: 11 }, { a: [110, -4, -52], b: [-120, -14, -80], n: 3, v: 9 }], { seed: 11 }), ship(A)]); who.rotation.y = Math.PI + .12
  far.u.uBuild.value = 1; far.u.uHeat.value = .5; far.flame.scale.y = .5; far.rotation.set(0, 0, -1.25); far.position.set(-74, 47, -150); scene.add(bg, who, cars, far, blob(.62, .7), drift(A, { count: 60, box: [12, 7, 12], wind: [.05, .03, -.04], size: .010, color: '#ffd9a8', color2: '#a8c8ff', alpha: .4 }))
  return { A, scene, who, photo: bg, grade: { warm: .02, vig: .34 },
    keys: [{ b: -.6, p: [1.6, 4.2, 8.6], l: [0, .8, -12], f: 42, s: [0, 0], ps: [0, 0] }, { b: 0, p: [1.0, 1.75, 5.4], l: [.3, 1.55, -12], f: 40, s: [.26, 0], ps: [0, .4] }, { b: 1, p: [-2.2, 1.35, 4.2], l: [2.0, 1.5, -10], f: 42, s: [.34, 0], ps: [0, .3] }, { b: 2, p: [-1.0, 2.6, -1.2], l: [1.2, 2.9, -20], f: 44, s: [0, 0], ps: [0, 0] }],
    update(b, t) { far.position.x = -74 + (calm ? 0 : (t * 1.1) % 200); who.pose('stand', 'proud', ease(-.3, .3, b), { head: [wave(t, .5, 2), wave(t, .33, 7), 0] }, t) } }
}
export const WORLDS = { port, skyway, studio, yard, moon, orbit }
