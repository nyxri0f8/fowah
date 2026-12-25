// What the hunch turns into for each service, as clouds of points above the robot's hand (each roughly -1..1).
import { rand, small } from './base.js'
export const COUNT = 2200
const TAU = Math.PI * 2, r = rand(42)
const cloud = parts => {   // parts: [weight, () => [x, y, z]]
  const tot = parts.reduce((s, p) => s + p[0], 0), a = [], out = new Float32Array(COUNT * 3)
  parts.forEach(([w, f], i) => { const n = i === parts.length - 1 ? COUNT - a.length : Math.round(COUNT * w / tot); for (let k = 0; k < n; k++) a.push(f(k / n)) })
  for (let i = a.length - 1; i > 0; i--) { const j = r() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]] }   // mixed up, so a phone can draw only the first half
  a.forEach((p, i) => out.set([p[0], p[1], p[2] ?? (r() - .5) * .05], i * 3)); return out
}
const line = (x1, y1, x2, y2, z = 0, z2 = z, d = .012) => t => [x1 + (x2 - x1) * t + (r() - .5) * d, y1 + (y2 - y1) * t + (r() - .5) * d, z + (z2 - z) * t + (r() - .5) * .05]
const ring = (R, w = .02, cx = 0, cy = 0, z = 0) => t => { const q = R + (r() - .5) * w; return [cx + Math.cos(t * TAU) * q, cy + Math.sin(t * TAU) * q, z + (r() - .5) * .07] }
const poly = (pts, close = true) => { const s = pts.map((p, i) => [p, pts[(i + 1) % pts.length]]).slice(0, close ? undefined : -1), L = s.map(([a, b]) => Math.hypot(b[0] - a[0], b[1] - a[1], (b[2] ?? 0) - (a[2] ?? 0))), T = L.reduce((x, y) => x + y); return [T, t => { let d = t * T, i = 0; while (i < s.length - 1 && d > L[i]) d -= L[i++]; const k = d / L[i], [a, b] = s[i]; return [0, 1, 2].map(c => (a[c] ?? 0) + ((b[c] ?? 0) - (a[c] ?? 0)) * k + (r() - .5) * (c === 2 ? .05 : .014)) }] }
const box = (x, y, w, h, z = 0) => poly([[x, y, z], [x + w, y, z], [x + w, y + h, z], [x, y + h, z]])
const fillTri = (a, b, c) => () => { let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v } return [a[0] + (b[0] - a[0]) * u + (c[0] - a[0]) * v, a[1] + (b[1] - a[1]) * u + (c[1] - a[1]) * v, (r() - .5) * .08] }

// 1 consulting: a compass
const compass = () => cloud([[7, ring(.98, .03)], [4.5, ring(.8, .012)], [3, t => { const i = Math.floor(t * 24), a = i / 24 * TAU, q = i % 6 ? .84 + r() * .08 : .68 + r() * .24; return [Math.cos(a) * q, Math.sin(a) * q] }],
  [4.5, fillTri([-.13, -.02], [.13, .02], [.36, .62].map((v, i) => [.34, .6][i]))], [2.2, t => { const p = fillTri([-.13, -.02], [.13, .02], [-.34, -.6])(); return r() < .5 ? p : [p[0], p[1], p[2]] }], [.8, ring(.06, .03)]])
// 2 custom software: a cube being put together from smaller ones
const cubes = () => {
  const ay = .72, ax = .5, q = (x, y, z) => { const X = x * Math.cos(ay) + z * Math.sin(ay), Z = z * Math.cos(ay) - x * Math.sin(ay); return [X, y * Math.cos(ax) - Z * Math.sin(ax), y * Math.sin(ax) + Z * Math.cos(ax)] }, P = [], cube = (o, s) => { const c = (a, b, d) => q(o[0] + a * s, o[1] + b * s, o[2] + d * s); for (const [a, b] of [[[0, 0, 0], [1, 0, 0]], [[0, 0, 0], [0, 1, 0]], [[0, 0, 0], [0, 0, 1]], [[1, 1, 1], [0, 1, 1]], [[1, 1, 1], [1, 0, 1]], [[1, 1, 1], [1, 1, 0]], [[1, 0, 0], [1, 1, 0]], [[1, 0, 0], [1, 0, 1]], [[0, 1, 0], [1, 1, 0]], [[0, 1, 0], [0, 1, 1]], [[0, 0, 1], [1, 0, 1]], [[0, 0, 1], [0, 1, 1]]]) P.push(poly([c(...a), c(...b)], false)) }
  cube([-.52, -.62, -.52], .98); cube([-.02, .34, -.02], .5); cube([-.3, -.4, -.3], .5); return cloud(P)
}
// 3 web and mobile: a browser window with a phone in front
const screens = () => cloud([box(-.98, -.52, 1.5, 1.14, -.18), poly([[-.98, .42, -.18], [.52, .42, -.18]], false), [.16, ring(.025, .02, -.89, .52, -.18)], [.16, ring(.025, .02, -.79, .52, -.18)], [.16, ring(.025, .02, -.69, .52, -.18)], box(-.84, -.06, .52, .34, -.18), poly([[-.2, .26, -.18], [.1, .26, -.18]], false), poly([[-.2, .12, -.18], [.02, .12, -.18]], false), poly([[-.84, -.22, -.18], [.06, -.22, -.18]], false), poly([[-.84, -.36, -.18], [-.2, -.36, -.18]], false),
  ...[0, .02].map(d => box(.28 + d, -.8 + d, .62 - d * 2, 1.3 - d * 2, .25)), box(.36, .06, .46, .3, .25), poly([[.36, -.08, .25], [.82, -.08, .25]], false), poly([[.36, -.2, .25], [.68, -.2, .25]], false), box(.36, -.56, .46, .17, .25), [.5, t => [.5 + t * .18, -.71, .25]]])
// 4 automation: two gears that mesh
const gear = (cx, cy, R, n, off) => { const p = []; for (let i = 0; i < n; i++) for (const [a, q] of [[-.26, .84], [-.17, 1], [.17, 1], [.26, .84]]) { const t = (i + a) / n * TAU + off; p.push([cx + Math.cos(t) * R * q, cy + Math.sin(t) * R * q]) } return poly(p) }
const gears = () => cloud([gear(-.3, .2, .68, 12, 0), [1.7, ring(.24, .02, -.3, .2)], [1.6, ring(.42, .012, -.3, .2)], gear(.58, -.42, .44, 8, .2), [1, ring(.15, .02, .58, -.42)], gear(.56, .52, .26, 6, .3), [.5, ring(.08, .02, .56, .52)]])
// 5 integration: separate tools joined to one hub
const net = () => { const n = [...Array(6)].map((_, i) => { const a = i / 6 * TAU + .3; return [Math.cos(a) * .8, Math.sin(a) * .8, Math.sin(a * 2) * .14] }), ball = (p, R) => () => { const z = r() * 2 - 1, a = r() * TAU, s = Math.sqrt(1 - z * z); return [p[0] + Math.cos(a) * s * R, p[1] + Math.sin(a) * s * R, p[2] + z * R] }; return cloud([[3, ball([0, 0, 0], .22)], ...n.map((p, i) => [1.15, ball(p, i % 2 ? .13 : .16)]), ...n.map(p => poly([[0, 0, 0], p], false)), ...n.map((p, i) => { const b = n[(i + 1) % 6]; return [.35, t => p.map((v, c) => v + (b[c] - v) * t)] })]) }
// 6 security: a shield with a lock
const shield = () => { const out = (s, n = 40) => { const p = []; for (let i = 0; i <= n; i++) { const t = i / n; const y = .82 - t * 1.75, w = t < .45 ? .74 - .02 * t : .73 * Math.sqrt(Math.max(0, 1 - ((t - .45) / .55) ** 2 * .98)) ** 1.25; p.push([w * s, y * s + (1 - s) * .02]) } return [[0, .98 * s], ...p, ...p.slice(0, -1).reverse().map(([x, y]) => [-x, y])] }; const a = poly(out(1)), b = poly(out(.86)); return cloud([[a[0] * 1.5, a[1]], [b[0] * .7, b[1]], box(-.34, -.36, .68, .5), box(-.31, -.33, .62, .44), [1.1, t => { const a = Math.PI * t, q = .23 + (r() - .5) * .05; return [Math.cos(a) * q, .30 + Math.sin(a) * q] }], poly([[-.23, .14], [-.23, .30]], false), poly([[.23, .14], [.23, .30]], false), [.5, ring(.06, .04, 0, -.06)], [.35, fillTri([-.03, -.10], [.03, -.10], [0, -.25])]]) }
// 7 support: a wrench
const wrench = () => { const q = Math.SQRT1_2, turn = (x, y) => [(x - y) * q, (x + y) * q], out = k => { const R = .42 * k, w = .15 * k, p = [], arc = (cx, cy, rad, a, b, n) => { for (let i = 0; i <= n; i++) { const t = a + (b - a) * i / n; p.push(turn(cx + Math.cos(t) * rad, cy + Math.sin(t) * rad)) } }, m = Math.asin(.19 / .42), h = Math.asin(.15 / .42); arc(.62, 0, R, m, Math.PI - h, 18); arc(-.74, 0, .28 * k, Math.asin(Math.min(.99, w / (.28 * k))), 2 * Math.PI - Math.asin(Math.min(.99, w / (.28 * k))), 22); arc(.62, 0, R, Math.PI + h, 2 * Math.PI - m, 18); p.push(turn(.62 + .10, -.19), turn(.62 - .02, 0), turn(.62 + .10, .19)); return p }; const a = poly(out(1)), b = poly(out(.9)); return cloud([[a[0] * 1.4, a[1]], [b[0] * .5, b[1]], [.9, ring(.12, .02, -.74 * q, -.74 * q)], poly([turn(-.34, .05), turn(.08, .05)], false), poly([turn(-.34, -.05), turn(.08, -.05)], false)]) }
export const SHAPES = [compass(), cubes(), screens(), gears(), net(), shield(), wrench()]
