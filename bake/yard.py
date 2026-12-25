"""4. The launch site at dusk"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
s = reset(); world('yard', 1., fog=.0008, fall=.030); common(); P = (6, 0, -40); street(1, 0, 0., 'x')
def apron(n):
    g = n.add('NewGeometry'); s_ = n.add('SeparateXYZ', g, out=None); x, y = s_.outputs[0], s_.outputs[1]; a = n.noise(g, .09, 6, .6); b = n.noise(g, 1.6, 6, .65); wet = n.ss(a, .47, .58); j = lambda v, k, w: n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('DIVIDE', v, k), .5)), .5)), w / k); joint = n.m('MAXIMUM', j(x, 6., .02), j(y, 6., .02)); dx = n.m('SUBTRACT', x, 6.); dy = n.m('SUBTRACT', y, 40.); r = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', dx, dx), n.m('MULTIPLY', dy, dy))); wear = n.ss(b, .32, .48); line = lambda v, c, w: n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', v, c)), w); scorch = n.ss(n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', b, .5), 9.)), 15., 5.); ax = n.m('ABSOLUTE', dx); road = n.m('MULTIPLY', line(ax, 4.2, .09), n.m('LESS_THAN', y, 22.))
        # painted: rings round the pad and a taxi line
    paint = n.m('MULTIPLY', n.m('MAXIMUM', n.m('MAXIMUM', line(r, 17., .16), road), n.m('MULTIPLY', line(ax, 0., .08), n.m('LESS_THAN', y, 20.))), wear); c = n.mix(n.ss(b, .3, .72), (.095, .092, .088), (.20, .195, .185)); c = n.mix(n.m('MULTIPLY', wet, .55), c, (.03, .031, .034)); c = n.mix(scorch, c, (.018, .017, .017)); c = n.mix(paint, c, (.70, .36, .05)); c = n.mix(joint, c, (.012, .012, .012)); return pbr(n, c, n.add('MapRange', n.m('ADD', wet, n.m('MULTIPLY', n.m('SUBTRACT', b, .5), .3)), 0., 1., .62, .05), 0., n.m('MULTIPLY', b, n.m('SUBTRACT', 1., wet)), .3, .02)
MAT['apron'] = material('apron', apron); MAT['land'] = material('land', lambda n: pbr(n, n.mix(n.noise(n.add('NewGeometry'), .02, 6), (.030, .032, .024), (.085, .072, .05)), .9)); MAT['clad'] = material('clad', lambda n: pbr(n, dirt(n, (.42, .43, .45), .78, .12)[0], .5, .2, n.add('TexWave', n.add('NewGeometry'), 1.6, 0., bands_direction='X'), .25, .05))
m = Mesh(); m.quads('apron', [[[-160, 0, 120], [170, 0, 120], [170, 0, -150], [-160, 0, -150]]]); m.quads('land', [[[-2400, -.3, 1800], [2400, -.3, 1800], [2400, -.3, -2600], [-2400, -.3, -2600]]])
# light strips set in the ground round the pad, masts with floodlights
for a in np.arange(0, 2 * np.pi, np.pi / 24): m.boxes('strip', [6 + math.cos(a) * 13.4, .03, -40 + math.sin(a) * 13.4], [.5, .05, .5])
for z in np.arange(-22, 60, 7): m.boxes('strip', [[1.2, .03, z], [10.8, .03, z]], [.16, .05, 1.1])
for x, z in ((-34, -22), (46, -22), (-30, -74), (44, -78)):
    truss(m, 'alu', x, z, 1.7, 33, .13, 2.75); m.boxes('dark', [x, 34, z], [5.4, 3, .4]); d = np.array([6 - x, -40 - z]); d = d / np.linalg.norm(d)
    for i in range(4):
        for k in range(2): m.boxes('cool', [x + (i - 1.5) * 1.2 + d[0] * .4, 33.4 + k * 1.3, z + d[1] * .6], [.85, .8, .3])
    lamp('SPOT', (x + d[0] * 2, 34, z + d[1] * 2), (6, 9, -40), 90000, 1.2, (.86, .93, 1.), 50); m.box_proxy((x, 34, z), (5.4, 3.2, .6))
# assembly hall, tanks, sheds, fence, trucks
def hall(x, z, w, h, d, door=True):
    m.boxes('clad', [x, h / 2, z], [w, h, d]); m.boxes('dark', [[x, h + .4, z]], [w + .6, .8, d + .6]); m.box_proxy((x, h / 2, z), (w, h + .8, d))
    if door:
        for i in range(2): X = x + (i - .5) * w * .42; m.boxes('dark', [X, h * .42, z + d / 2 + .1], [w * .3, h * .84, .3]); m.boxes('warm', [[X, h * .42 * k, z + d / 2 + .28] for k in np.linspace(.15, 1.85, 9)], [w * .28, .12, .05])
        m.boxes('orange', [x, h - 1.4, z + d / 2 + .2], [w * .9, .3, .1])
hall(-96, -190, 78, 74, 60); words('FOWAH', 'sign', (-96, 60, -158.5), 15, 0, .5); hall(-20, -215, 60, 24, 40); hall(112, -170, 84, 28, 50); hall(120, -60, 30, 11, 50, False); hall(-118, -70, 40, 13, 46, False)
for x, z, r_ in ((58, -112, 9), (82, -118, 9)):
    sphere(m, 'white', (x, r_ + 4, z), r_, 48); m.box_proxy((x, r_ + 4, z), (r_ * 1.5, r_ * 1.7, r_ * 1.5))
    for a in np.arange(0, 6.28, .785): bar(m, 'alu', (x + math.cos(a) * r_ * .8, 0, z + math.sin(a) * r_ * .8), (x + math.cos(a) * r_ * .95, r_ + 4, z + math.sin(a) * r_ * .95), .4)
for x in (-52, -44, -36): m.cyl('white', (x, 11, -124), 3.4, 22, 40); m.boxes('orange', [x, 22.3, -124], [1.2, .15, 1.2]); m.box_proxy((x, 11, -124), (5.4, 22, 5.4))
r = rng(3)
for i in range(16): x, z = r.uniform(-90, 100), r.uniform(-120, -66); w = r.uniform(2.4, 3); m.boxes('white', [x, 1.9, z], [r.uniform(6, 9), 2.6, w]); m.boxes('dark', [x, .5, z], [7, .5, w * .9]); m.boxes('beam' if 'beam' in MAT else 'warm', [x + 3, 1, z + w / 2], [.5, .3, .1])
for x in np.arange(-150, 165, 5.): m.boxes('alu', [x, 1.3, -148], [.09, 2.6, .09]); m.boxes('warm', [x, 2.65, -148], [.12, .1, .12]) if int(x) % 15 == 0 else None
place(m.bake('yard'))
KIND = [('glass', 30, 30, 118, .32, None), ('grid', 26, 34, 84, .32, None), ('ribbon', 34, 26, 72, .30, None), ('fin', 28, 28, 142, .30, 'orange'), ('flat', 30, 20, 70, .42, None), ('glass', 24, 24, 168, .30, 'cyan')]; T = [tower(i + 1, w, d, h, st, p, 1.2, cr) for i, (st, w, d, h, p, cr) in enumerate(KIND)]
for i in range(230): a = r.uniform(-1.25, 1.25); d = r.uniform(560, 1300); x, z = math.sin(a) * d, -math.cos(a) * d; k = r.integers(6); place(T[k], (x, -1, z), r.integers(4) * math.pi / 2, scale=float(.7 + 1.5 * r.random() ** 3 * math.exp(-((a - .25) / .5) ** 2)))
A = [0, 5.5, -4]; finish('yard', [A], planes=[[0, 0, 0, 2400, 2400]], env=[0, 1.3, 0]); a = sys.argv
if 'view' in a: view('yard-v', (-1.3, 1.25, 5.4), (2.4, 7, -40), 64, 1000, 562, 40); view('yard-w', (-22, 13, -6), (5.6, 13, -40), 66, 800, 450, 32)
if 'shoot' in a: [shoot('yard', A, 2048, 64, [f]) for f in ('nz', 'px', 'nx')]; shoot('yard', A, 1024, 48, ['pz', 'ny', 'py']); shoot('yard-env', [0, 1.3, 0], 160, 96, list(FACE))
