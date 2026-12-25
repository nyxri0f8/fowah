"""1. The landing pad: a wet rooftop above a night city"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
s = reset(); world('port', 1., fog=.0017, fall=.010, base=-60); standard(); foot = -130; STEP = 56; street(STEP, .5, .22)
glow('red', '#ff2a10', 30); glow('shop', '#ffc890', 1.3); glow('orange', '#ff5a1c', 7); glow('cyan', '#8fd0ff', 4); glow('lamp', '#ffb469', 10); glow('beam', '#fff0d8', 8); glow('tail', '#ff2408', 6); glow('sign', '#ff4208', 2.4, True); glow('strip', '#ff5a1c', 9, True); glow('cool', '#cfe4ff', 5, True)
KIND = [('glass', 30, 30, 118, .30, None), ('grid', 26, 34, 84, .30, None), ('flat', 24, 28, 96, .38, None), ('ribbon', 34, 26, 72, .28, None), ('fin', 28, 28, 142, .28, 'orange'), ('glass', 40, 26, 96, .34, None), ('grid', 22, 22, 110, .34, None), ('fin', 24, 36, 104, .24, None), ('flat', 30, 20, 70, .42, None), ('glass', 24, 24, 168, .28, 'cyan')]
T = [tower(i + 1, w, d, h, st, p, 1.0, cr) for i, (st, w, d, h, p, cr) in enumerate(KIND)]; r = rng(5)
for gx in range(-13, 14):
    for gz in range(-19, 12):
        x, z = gx * STEP, gz * STEP; dist = math.hypot(x, z)
        if dist < 30: continue
        c = [1, 3, 8, 2] if dist < 90 or (abs(x) < 120 and -330 < z < 0) else list(range(10)); k = c[r.integers(len(c))]; far = 1 + (r.random() ** 3 * .9 if dist > 300 else 0); X, Z = x + r.uniform(-4, 4), z + r.uniform(-4, 4); o = place(T[k], (X, foot, Z), r.integers(4) * math.pi / 2, scale=1.)
        if far > 1.15: o.scale = (1.05, 1.05, far); [b.__setitem__(slice(1, 5, 3), [foot + (b[1] - foot) * far, b[4] * far]) for b in SHAPES[-len(T[k].proxy):]]
g = Mesh(); g.quads('street', [[[-1100, 0, 1100], [1100, 0, 1100], [1100, 0, -1100], [-1100, 0, -1100]]]); q = rng(9); line = np.arange(-20, 21)
for k in line:
    a = (k + .5) * STEP; n = 100; t = np.linspace(-1090, 1090, n)
    g.boxes('lamp', np.stack([np.full(n, a + 7), np.full(n, 8.), t], 1), [.9, .2, .5]); g.boxes('lamp', np.stack([t, np.full(n, 8.), np.full(n, a + 7)], 1), [.5, .2, .9])
    for off, m in ((-3.2, 'beam'), (-1.4, 'beam'), (1.4, 'tail'), (3.2, 'tail')):
        for w in (-.7, .7): n = 110; t = q.uniform(-1090, 1090, n); one = np.ones(n); g.boxes(m, np.stack([one * (a + off + w), one * .7, t], 1), [.32, .2, .5]); g.boxes(m, np.stack([t, one * .7, one * (a + off + w)], 1), [.5, .2, .32])
place(g.bake('ground'), (0, foot, 0), proxy=False)
words('FOWAH', 'sign', (-84, 6, -190), 18, .42, 1.2)
# our roof: wet concrete deck, painted hexagon, glass rail, light strips, vents
def deck(n):
    g_ = n.add('NewGeometry'); a = n.noise(g_, .55, 6, .6); b = n.noise(g_, 5., 6, .65); wet = n.ss(a, .44, .56); sx = n.add('SeparateXYZ', g_, out=None); j = lambda v: n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('DIVIDE', v, 2.4), .5)), .5)), .0032); joint = n.m('MAXIMUM', j(sx.outputs[0]), j(sx.outputs[1])); ax, ay = n.m('ABSOLUTE', sx.outputs[0]), n.m('ABSOLUTE', sx.outputs[1]); hx = n.m('MAXIMUM', n.m('ADD', n.m('MULTIPLY', ax, .866), n.m('MULTIPLY', ay, .5)), ay); wear = n.ss(b, .34, .50)
    ring = n.m('MULTIPLY', n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', hx, 4.55)), .11), wear); ring2 = n.m('MULTIPLY', n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', hx, 1.9)), .045), wear)
    c = n.mix(n.ss(b, .3, .72), (.060, .062, .066), (.125, .125, .125)); c = n.mix(n.m('MULTIPLY', wet, .62), c, (.022, .023, .026)); c = n.mix(ring, c, (.55, .56, .57)); c = n.mix(ring2, c, (.62, .13, .02)); c = n.mix(joint, c, (.008, .008, .008)); return pbr(n, c, n.add('MapRange', n.m('ADD', wet, n.m('MULTIPLY', n.m('SUBTRACT', b, .5), .35)), 0., 1., .55, .045), 0., n.m('MULTIPLY', b, n.m('SUBTRACT', 1., wet)), .22, .012)
MAT['deck'] = material('deck', deck, haze=False)
def rail(n): gl = n.add('BsdfGlossy', (.9, .95, 1.), .02); return n.add('MixShader', n.m('ADD', n.m('MULTIPLY', n.add('Fresnel', 1.45), .9), .02), n.add('BsdfTransparent', (.93, .97, .98)), gl)
MAT['rail'] = material('rail', rail, haze=False); R = 9.5; m = Mesh(); m.quads('deck', [[[-R, 0, R], [R, 0, R], [R, 0, -R], [-R, 0, -R]]])
for sx, sz, w, d in ((0, -1, 2 * R, .22), (0, 1, 2 * R, .22), (-1, 0, .22, 2 * R), (1, 0, .22, 2 * R)):
    x, z = sx * R, sz * R; m.boxes('concrete', [x, -.05, z], [w + .2, .42, d + .2]); m.boxes('strip', [x - sx * .23, .05, z - sz * .23], [w - .3 if sz else .03, .035, d - .3 if sx else .03]); L = np.arange(-R + .8, R, 1.6); P = np.stack([L if sz else np.full(len(L), x), np.full(len(L), .66), L if sx else np.full(len(L), z)], 1); m.boxes('alu', P, [.045, 1.0, .045]); m.boxes('alu', [x, 1.17, z], [w if sz else .06, .045, d if sx else .06]); m.quads('rail', [[[x - (w / 2 if sz else 0), .2, z - (d / 2 if sx else 0)], [x + (w / 2 if sz else 0), .2, z + (d / 2 if sx else 0)], [x + (w / 2 if sz else 0), 1.12, z + (d / 2 if sx else 0)], [x - (w / 2 if sz else 0), 1.12, z - (d / 2 if sx else 0)]]])
for a in range(6): t = a * math.pi / 3 + math.pi / 6; m.cyl('dark', (math.cos(t) * 5.35, .02, math.sin(t) * 5.35), .13, .05, 24); m.cyl('cool' if a % 2 else 'strip', (math.cos(t) * 5.35, .05, math.sin(t) * 5.35), .075, .02, 24)
def unit(x, z, w, h, d): m.boxes('alu', [x, h / 2 + .12, z], [w, h, d]); m.boxes('dark', [[x, .3 + k * .11, z + d / 2 + .012] for k in range(int((h - .3) / .11))], [w * .86, .045, .03]); m.boxes('dark', [[x + w / 2 + .012, .3 + k * .11, z] for k in range(int((h - .3) / .11))], [.03, .045, d * .8]); m.boxes('concrete', [x, .06, z], [w + .2, .12, d + .2]); m.cyl('black', (x, h + .16, z), min(w, d) * .36, .1, 28); m.box_proxy((x, h / 2 + .06, z), (w + .04, h + .14, d + .04))
unit(-7.4, -6.6, 2.2, 1.5, 1.5); unit(7.6, 6.9, 2.4, 1.7, 1.6); unit(-7.6, 6.2, 1.5, 1.2, 2.4); m.boxes('dark', [0, -66.2, 0], [2 * R - .3, 132, 2 * R - .3]); m.cyl('alu', (8.6, 2.6, -8.6), .05, 5, 10); m.boxes('red', [8.6, 5.15, -8.6], .12); place(m.bake('roof')); print('faces', sum(t.count for t in T), len(SHAPES))
s.collection.objects.link(o := bpy.data.objects.new('k', bpy.data.lights.new('k', 'AREA'))); o.data.energy = 150; o.data.size = 2.2; o.data.color = (.75, .86, 1.); o.location = B(np.array([-3.4, 5.2, 2.6])); o.rotation_euler = (math.radians(24), math.radians(-32), 0); o.visible_camera = False
A = [.6, 1.62, 1.4]; finish('port', [A], planes=[[0, 0, 0, 2 * R, 2 * R], [0, foot, 0, 2200, 2200]], env=[0, 1.3, 0])
a = sys.argv
if 'view' in a: view('port-v', (1.5, 1.75, 3.6), (-.35, 1.35, -5), 60, 1200, 675, 48); view('port-w', (.95, 1.5, -2.5), (0, 1.2, 0), 55, 960, 540, 32)
if 'shoot' in a: [shoot('port', A, 2048, 64, [f]) for f in ('nz', 'pz', 'px', 'nx')]; shoot('port', A, 1024, 64, ['ny', 'py']); shoot('port-env', [0, 1.3, 0], 160, 96, list(FACE))
