"""3. The workshop where the hunch takes shape: dark, lit by long soft lamps, city through the glass"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
s = reset(); world('port', .9, fog=0); common(); r = rng(6); s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3
def floor(n): g = n.add('NewGeometry'); a = n.noise(g, .5, 6, .6); b = n.noise(g, 4., 6, .65); return pbr(n, n.mix(n.ss(b, .3, .7), (.030, .032, .036), (.065, .067, .072)), n.add('MapRange', a, .3, .7, .10, .30), 0., b, .05, .005)
MAT['floor'] = material('floor', floor); glow('soft', '#e6f0ff', 7, True); glow('led', '#58ffb0', 5); glow('ledo', '#ff6a26', 7)
def scr(name, a, b, seed):
    def f(n): u = n.add('SeparateXYZ', n.add('UVMap', uv_map='w'), out=None); x, y = u.outputs[0], u.outputs[1]; row = n.m('FLOOR', n.m('MULTIPLY', y, 26.)); w = n.add('TexWhiteNoise', inp={'W': n.m('ADD', row, seed)}, noise_dimensions='1D'); txt = n.m('MULTIPLY', n.m('MULTIPLY', n.m('LESS_THAN', x, n.m('ADD', .2, n.m('MULTIPLY', w, .6))), n.m('GREATER_THAN', x, .07)), n.m('LESS_THAN', n.m('FRACT', n.m('MULTIPLY', y, 26.)), .45)); return n.add('Emission', n.mix(txt, lin(a), lin(b)), 2.6)
    MAT[name] = material(name, f, haze=False, sample=True)
scr('scr1', '#0a1c34', '#9fd4ff', 1.); scr('scr2', '#2a0f06', '#ff9a5a', 5.)
X, Hh, Z0, Z1 = 9.5, 6.4, -13., 9.; m = Mesh(); m.quads('floor', [[[-X, 0, Z1], [X, 0, Z1], [X, 0, Z0], [-X, 0, Z0]]]); m.boxes('dark', [[0, Hh + .2, (Z0 + Z1) / 2]], [2 * X, .3, Z1 - Z0]); m.boxes('concrete', [[-X - .2, Hh / 2, (Z0 + Z1) / 2], [X + .2, Hh / 2, (Z0 + Z1) / 2]], [.4, Hh, Z1 - Z0]); m.boxes('concrete', [0, Hh / 2, Z1 + .2], [2 * X, Hh, .4])
for x in np.linspace(-X, X, 9): m.boxes('black', [x, Hh / 2, Z0], [.09, Hh, .16])
m.boxes('black', [[0, 2.6, Z0], [0, .08, Z0], [0, Hh - .1, Z0]], [2 * X, .09, .16]); m.quads('domeglass', [[[-X, 0, Z0], [X, 0, Z0], [X, Hh, Z0], [-X, Hh, Z0]]])
for x in (-5.4, -1.8, 1.8, 5.4): m.boxes('soft', [x, Hh - .45, -3.5], [.16, .05, 14]); m.boxes('black', [x, Hh - .38, -3.5], [.26, .1, 14.1])
for z in np.arange(-12, 9, 2.6): m.boxes('dark', [0, Hh - .08, z], [2 * X, .36, .14])
# racks of machines down the right wall, tool wall and benches on the left
for i in range(8):
    z = -11.4 + i * 1.25; m.boxes('black', [X - .55, 1.25, z], [1., 2.5, 1.1])
    for k in range(15): y = .25 + k * .15; m.boxes('dark', [X - 1.06, y, z], [.03, .11, .98]); n_ = r.integers(2, 6); m.boxes('led' if r.random() < .8 else 'ledo', np.stack([np.full(n_, X - 1.085), np.full(n_, y), z + r.uniform(-.42, .42, n_)], 1), [.012, .018, .03])
for i in range(3):
    z = -10.5 + i * 3.6; m.boxes('alu', [-X + 1.1, .92, z], [1.5, .06, 3.]); m.boxes('dark', [[-X + 1.1, .45, z - 1.35], [-X + 1.1, .45, z + 1.35]], [1.4, .9, .08]); m.boxes('dark', [-X + .3, 1.5, z], [.08, .1, 3])
    for k in range(3): c = np.array([-X + .72, 1.36, z - .95 + k * .95]); m.boxes('black', c, [.05, .56, .88]); m.quads('scr1' if (i + k) % 2 else 'scr2', [[c + [.03, -.25, .41], c + [.03, -.25, -.41], c + [.03, .25, -.41], c + [.03, .25, .41]]])
    q = 26; m.boxes('alu', np.stack([np.full(q, -X + .06), r.uniform(2., 3.4, q), z + r.uniform(-1.4, 1.4, q)], 1), np.stack([np.full(q, .06), r.uniform(.1, .5, q), r.uniform(.04, .12, q)], 1)); m.boxes('soft', [-X + .2, 3.62, z], [.05, .05, 2.8])
def arm(x, z, a, flip=1):   # an assembly robot arm at rest
    m.cyl('dark', (x, .18, z), .42, .36, 28); m.cyl('armor', (x, .55, z), .30, .5, 28); p = [np.array([x, .95, z])]; d = np.array([math.cos(a), 0, math.sin(a)]); p.append(p[0] + d * .5 * flip + [0, 1.25, 0]); p.append(p[1] + d * 1.15 + [0, .15, 0]); p.append(p[2] + d * .2 + [0, -.62, 0]); [bar(m, 'armor', p[i], p[i + 1], t) for i, t in ((0, .27), (1, .21), (2, .12))]; [sphere(m, 'dark', q_, t, 24) for q_, t in zip(p, (.24, .2, .15, .09))]; m.boxes('ledo', p[1] + [0, 0, .2], [.12, .03, .02])
MAT['armor'] = material('armor', lambda n: pbr(n, dirt(n, (.62, .11, .015), .6, 1.4)[0], .32, .1, coat=.6), haze=False); arm(3.9, -5.2, 2.3); arm(-4.2, -6.4, .5); arm(5.6, -8.8, 3.); m.cyl('dark', (.4, .12, -7.6), 1.9, .24, 48); m.cyl('ledo', (.4, .25, -7.6), 1.82, .015, 48); m.cyl('dark', (.4, .27, -7.6), 1.74, .03, 48)
place(m.bake('lab')); lamp('AREA', (-2.5, 4.8, 1.8), (0, 1.2, 0), 60, 1.6, (.72, .84, 1.)); lamp('AREA', (3.4, 3.4, -2.2), (0, 1.3, 0), 50, 1.2, (1., .58, .34))
g = Mesh(); foot = -46; KIND = [('glass', 30, 30, 118, .34, None), ('grid', 26, 34, 84, .34, None), ('ribbon', 34, 26, 72, .32, None), ('fin', 28, 28, 142, .32, 'orange'), ('flat', 30, 20, 70, .44, None)]; T = [tower(i + 1, w, d, h, st, p, .9, cr) for i, (st, w, d, h, p, cr) in enumerate(KIND)]
for i in range(-8, 9):
    for k in range(2, 11): place(T[r.integers(5)], (i * 46 + r.uniform(-6, 6), foot, -40 - k * 50), r.integers(4) * math.pi / 2, proxy=False)
SHAPES[:] = []; A = [-.05, 1.35, 1.35]; finish('studio', [A], planes=[[0, 0, (Z0 + Z1) / 2, 2 * X, Z1 - Z0]], env=[-.1, 1.3, .1], blur=1); a = sys.argv
if 'view' in a: view('studio-v', (-.7, 1.55, 3.1), (-.05, 1.28, 0), 52, 1000, 562, 48); view('studio-w', (0, 1.6, 3), (3, 1.4, -8), 80, 800, 450, 40)
if 'shoot' in a: [shoot('studio', A, 1536, 72, [f]) for f in ('nz', 'px', 'nx')]; shoot('studio', A, 768, 64, ['pz', 'ny', 'py']); shoot('studio-env', [-.1, 1.3, .1], 160, 128, list(FACE))
