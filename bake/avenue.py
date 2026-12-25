"""2. The skyway: an avenue that repeats every 160 m, so the flight never ends"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
s = reset(); world('avenue', 1., fog=.0030, fall=.012, base=-10); standard(); foot = -14; PER = 160
street(1, 0, .11, 'x'); glow('red', '#ff2a10', 30); glow('shop', '#ffd0a0', 1.0, True); glow('orange', '#ff5a1c', 6); glow('violet', '#b06aff', 4); glow('cyan', '#7fc8ff', 4); glow('lamp', '#ffb469', 14); glow('beam', '#fff0d8', 8); glow('tail', '#ff2408', 6); glow('sign', '#ff4208', 2.4, True); glow('warmled', '#ffe2c0', 4, True)
def ad(name, seed, a, b):   # a big outdoor LED wall: charts and rows of light, seen through its pixel grid
    def f(n):
        uv = n.add('UVMap', uv_map='w'); x = n.add('SeparateXYZ', uv, out=None); u, v = x.outputs[0], x.outputs[1]; col = n.m('FLOOR', n.m('MULTIPLY', u, 14.)); hgt = n.add('TexWhiteNoise', inp={'W': n.m('ADD', col, seed)}, noise_dimensions='1D', out=0); bars = n.m('MULTIPLY', n.m('LESS_THAN', v, n.m('ADD', .15, n.m('MULTIPLY', hgt, .62))), n.m('LESS_THAN', n.m('FRACT', n.m('MULTIPLY', u, 14.)), .7)); wave = n.noise(n.add('VectorMath', uv, (2.4, .1, seed), operation='MULTIPLY_ADD', inp={1: (2.4, .1, 0), 2: (seed, seed, 0)}), 1.6, 2); ln = n.ss(n.m('ABSOLUTE', n.m('SUBTRACT', v, wave)), .018, .004); g = n.mix(v, lin(a), lin(b)); c = n.add('VectorMath', g, inp={3: n.m('ADD', .10, n.m('ADD', n.m('MULTIPLY', bars, .8), n.m('MULTIPLY', ln, 3.)))}, operation='SCALE'); return n.add('Emission', c, 2.4)
    MAT[name] = material(name, f, sample=True)
ad('ad1', 3., '#ff5a1c', '#ffb070'); ad('ad2', 8., '#3a7cff', '#8fe0ff'); ad('ad3', 5., '#9a4aff', '#ff8ac0')
KIND = [('glass', 24, 26, 96, .30, None), ('grid', 22, 24, 74, .34, None), ('fin', 26, 22, 118, .30, 'violet'), ('flat', 22, 26, 84, .42, None), ('ribbon', 26, 24, 66, .32, None), ('glass', 22, 22, 140, .28, 'orange'), ('grid', 26, 20, 92, .30, None), ('flat', 20, 24, 60, .44, None)]
T = [tower(40 + i * 3, w, d, h, st, p, 1.05, cr, foot=7) for i, (st, w, d, h, p, cr) in enumerate(KIND)]; r = rng(4); COPY = range(-4, 5)
def city(x, z, k, t, dy=0):
    for c in COPY: place(T[k], (x, foot + dy, z + c * PER), t, proxy=abs(c) <= 4)
order = [[0, 3, 5, 1, 6, 4], [2, 6, 1, 7, 0, 3]]
for si, sd in enumerate((-1, 1)):
    for i in range(6): city(sd * (27 + r.uniform(-.8, .8)), i * PER / 6 + 4 * si, order[si][i], (0 if sd < 0 else 1) * math.pi)
    for row in range(1, 6):
        for i in range(5): city(sd * (27 + row * 36 + r.uniform(-3, 3)), i * PER / 5 + r.uniform(-3, 3) + row * 7, r.integers(8), r.integers(4) * math.pi / 2)
g = Mesh(); Zs = lambda a: np.concatenate([np.asarray(a) + c * PER for c in range(-5, 6)]); g.quads('street', [[[-14.6, 0, 900], [14.6, 0, 900], [14.6, 0, -900], [-14.6, 0, -900]]]); g.quads('road', [[[-260, -.05, 900], [260, -.05, 900], [260, -.05, -900], [-260, -.05, -900]]])
for sd in (-1, 1): g.boxes('concrete', [sd * 12.3, .1, 0], [4.6, .24, 1800]); z = Zs(np.arange(0, PER, 20)); o = np.ones(len(z)); g.boxes('dark', np.stack([o * sd * 10.6, o * 4, z], 1), [.16, 8, .16]); g.boxes('dark', np.stack([o * sd * 9.6, o * 8, z], 1), [2.2, .12, .16]); g.boxes('lamp', np.stack([o * sd * 8.8, o * 7.9, z], 1), [1., .1, .4])
g.boxes('warmled', np.stack([0 * Zs(np.arange(0, PER, 8)), 0 * Zs(np.arange(0, PER, 8)) + .02, Zs(np.arange(0, PER, 8))], 1), [.16, .02, 3.2])
q = rng(2)
for off, m in ((-7.4, 'beam'), (-3.9, 'beam'), (3.9, 'tail'), (7.4, 'tail')):
    z = Zs(q.uniform(0, PER, 9)); o = np.ones(len(z)); g.boxes('black', np.stack([o * off, o * .75, z], 1), [1.8, 1.2, 4.2])
    for w in (-.7, .7): g.boxes(m, np.stack([o * (off + w), o * .75, z + (2.12 if m == 'beam' else 2.12)], 1), [.36, .16, .06])
# signs, screens and bridges
def board(x, y, z, w, h, turn, m):
    b = Mesh(); b.boxes('dark', [0, 0, -.35], [w + .5, h + .5, .6]); b.quads(m, [[[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]]); b.boxes('alu', [[-w * .3, 0, -1.2], [w * .3, 0, -1.2]], [.2, .2, 1.6]); b.box_proxy((0, 0, -.35), (w + .5, h + .5, .7)); b.bake('board')
    for c in COPY: place(b, (x, y, z + c * PER), turn)
board(-14.2, 22, 18, 13, 8, math.pi / 2, 'ad1'); board(14.2, 34, 60, 11, 16, -math.pi / 2, 'ad2'); board(-14.2, 41, 96, 10, 14, math.pi / 2, 'ad3'); board(14.2, 15, 128, 15, 7, -math.pi / 2, 'ad1')
for c in COPY: words('FOWAH', 'sign', (-13.4, 12, 66 + c * PER), 4.6, math.pi / 2, .3); words('FOWAH', 'sign', (13.6, 55, 20 + c * PER), 6, -math.pi / 2, .4)
b = Mesh(); volume(b, rng(8), 0, 0, 31, 5, 0, 5.2, 'glass', p=.8, power=.9); b.boxes('orange', [[0, -.1, 2.6], [0, -.1, -2.6]], [30, .1, .08]); b.bake('bridge'); [place(b, (0, 62, 40 + c * PER)) for c in COPY]
place(g.bake('ground'), (0, foot, 0), proxy=False); print('faces', sum(t.count for t in T), len(SHAPES))
AN = [[0, 20, z] for z in (0, 40, 80, 120)] + [[0, 46, 80]]; finish('avenue', AN, planes=[[0, foot, 0, 520, 1800]], env=[0, 20, 60], period=PER); a = sys.argv
if 'view' in a: view('avenue-v', (1.7, 21, 65), (-.6, 20, 40), 62, 1200, 675, 40); view('avenue-w', (0, 47, 80), (0, 44, 100), 60, 960, 540, 32)
if 'test' in a: [shoot(f'avenue{i}', A, 384 if f not in ('ny', 'py') else 192, 10, [f], .2) for i, A in enumerate(AN) for f in FACE]; shoot('avenue-env', [0, 20, 60], 64, 24, list(FACE))
if 'shoot' in a:
    for i, A in enumerate(AN):
        if str(i) in a: [shoot(f'avenue{i}', A, 1280, 40, [f]) for f in ('nz', 'pz', 'px', 'nx')]; shoot(f'avenue{i}', A, 640, 40, ['ny', 'py'])
    if 'env' in a: shoot('avenue-env', [0, 20, 60], 160, 96, list(FACE))
