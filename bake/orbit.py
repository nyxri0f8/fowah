"""6. Orbit: a docking deck with the sun coming up behind the world"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
s = reset(); world('orbit', 1., fog=0); common(); S = np.array([.30, .155, -1.]); S /= np.linalg.norm(S); lamp('SUN', S * 100, (0, 0, 0), 5.5, .012, (1., .84, .66)); lamp('SUN', (-60, 50, 60), (0, 0, 0), .10, .1, (.6, .75, 1.))
def hull(n):   # white station panels: seams, slightly different tiles, rivets
    g = n.add('TexCoord', out=3); s_ = n.add('VectorMath', g, (.5, .5, .5), operation='MULTIPLY'); br = n.add('TexBrick', s_, (.62, .62, .62), (.50, .51, .53), (.05, .05, .055), out=0, inp={'Scale': 1.6, 'Mortar Size': .008}); c, a = dirt(n, (.9, .9, .9), .7, .8, False); return pbr(n, n.add('VectorMath', br, c, operation='MULTIPLY'), n.add('MapRange', a, .3, .7, .32, .55), .15, n.noise(g, 1.4, 3), .06, .03)
MAT['hull'] = material('hull', hull); MAT['foil'] = material('foil', lambda n: pbr(n, (.75, .42, .12), .25, 1., n.noise(n.add('TexCoord', out=3), 6., 6, .7), .9, .05)); glow('win', '#ffd2a0', 5, True); glow('winc', '#cfe4ff', 5, True)
def cells(n): uv = n.add('SeparateXYZ', n.add('TexCoord', out=3), out=None); e = lambda v, k, w: n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', v, k)), .5)), .5 - w); on = n.m('MULTIPLY', e(uv.outputs[0], .9, .03), e(uv.outputs[2], .9, .03)); return pbr(n, n.mix(on, (.35, .36, .38), (.010, .018, .055)), .16, .3)
MAT['cells'] = material('cells', cells)
def plate(n):
    g = n.add('NewGeometry'); s_ = n.add('SeparateXYZ', g, out=None); x, y = s_.outputs[0], s_.outputs[1]; b = n.noise(g, 3., 6, .65); j = lambda v, k, w: n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('DIVIDE', v, k), .5)), .5)), w / k); joint = n.m('MAXIMUM', j(x, 1.2, .006), j(y, 1.2, .006)); wear = n.ss(b, .33, .47); hz = n.m('MULTIPLY', n.m('LESS_THAN', n.m('FRACT', n.m('MULTIPLY', n.m('ADD', x, y), 2.2)), .5), n.m('MULTIPLY', n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', n.m('ABSOLUTE', x), 3.05)), .13), wear)); c = n.mix(n.ss(b, .3, .7), (.085, .09, .10), (.17, .175, .185)); c = n.mix(hz, c, (.75, .18, .02)); c = n.mix(joint, c, (.006, .006, .006)); return pbr(n, c, n.add('MapRange', b, .3, .7, .20, .46), .65, b, .10, .01)
MAT['plate'] = material('plate', plate); m = Mesh(); m.quads('plate', [[[-3.5, 0, 6.5], [3.5, 0, 6.5], [3.5, 0, -2.9], [-3.5, 0, -2.9]]]); m.boxes('hull', [[0, -.32, 1.8]], [7, .6, 9.4]); m.boxes('dark', [0, -.9, 1.8], [5.6, .6, 8]); m.box_proxy((0, -.33, 1.8), (7, .62, 9.4))
for x in (-3.42, 3.42): m.boxes('strip', [x, .02, 1.8], [.035, .03, 9.2])
m.boxes('strip', [0, .02, -2.82], [6.8, .03, .035])
for x in (-3.4, 3.4): m.boxes('hull', [x, .3, -2.75], [.16, .6, .16]); m.boxes('strip', [x, .55, -2.75], [.17, .05, .17])
truss(m, 'alu', 0, 0, .1, 0)
for i in range(16): z = 6.6 + i * 2.6; [bar(m, 'alu', (sx * 1.2, -1.2 + sy, z), (sx * 1.2, -1.2 + sy, z + 2.6), .12) for sx in (-1, 1) for sy in (0, 1.8)]; bar(m, 'alu', (-1.2, -1.2, z), (1.2, .6, z), .08); bar(m, 'alu', (1.2, -1.2, z), (1.2, .6, z + 2.6), .08); bar(m, 'alu', (-1.2, -1.2, z), (-1.2, .6, z + 2.6), .08)
place(m.bake('deck'))
# the station: two great rings of modules round a hub, solar wings, docked ships
def ring(R, r_, N, windows=True):
    q = Mesh(); a = np.linspace(0, 2 * np.pi, N + 1); sec = np.linspace(0, 2 * np.pi, 17); A, K = np.meshgrid(a, sec); rr = R + np.cos(K) * r_; P = np.stack([np.cos(A) * rr, np.sin(A) * rr, np.sin(K) * r_ * 1.15], -1); q.quads('hull', np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3)); rnd = rng(int(R))
    for i in range(N):
        t = (i + .5) * 2 * np.pi / N; u = np.array([math.cos(t), math.sin(t), 0]); v = np.array([-math.sin(t), math.cos(t), 0]); w = 2 * np.pi * R / N
        for sd in (-1, 1):
            for lv in (-.45, 0., .45):
                if windows and rnd.random() < .72: c = u * (R + lv * r_) + np.array([0, 0, sd * r_ * 1.15 * math.sqrt(1 - lv * lv) * 1.012]); h = v * w * .34; k = u * r_ * .10; q.quads('win' if rnd.random() < .75 else 'winc', [[c - h - k, c + h - k, c + h + k, c - h + k]])
        if i % 4 == 0: c = u * R; k = r_ * 1.14; [bar(q, 'dark', c + u * math.cos(b) * k + np.array([0, 0, math.sin(b) * k * 1.13]), c + u * math.cos(b + .4) * k + np.array([0, 0, math.sin(b + .4) * k * 1.13]), r_ * .13) for b in np.arange(0, 6.28, .3927)]
        if i % 6 == 2: c = u * (R + r_ * 1.2); q.cyl('foil' if i % 12 == 2 else 'hull', c, r_ * .32, r_ * .9, 16)
    return q
q = ring(42, 3.0, 132); q2 = ring(29, 1.5, 96); [q.q.setdefault(k, []).extend(v) for k, v in q2.q.items()]
for i in range(6):
    t = i * math.pi / 3; u = np.array([math.cos(t), math.sin(t), 0]); [bar(q, 'hull' if o == 0 else 'alu', u * 5 + np.array([0, 0, o]), u * 40 + np.array([0, 0, o]), 1.5 if o == 0 else .25) for o in (0, 1.5, -1.5)]; [q.boxes('win', u * d + np.array([0, 0, .8]), [.5, .5, .1]) for d in np.arange(8, 38, 2.2)]
q.cyl('hull', (0, 0, 0), 5.2, 14, 40, axis=2); q.cyl('foil', (0, 0, 9), 3, 5, 32, axis=2); q.cyl('dark', (0, 0, 13), 3.6, 3, 32, 2.2, axis=2); q.cyl('hull', (0, 0, -12), 2.4, 12, 28, axis=2); [q.boxes('win', [math.cos(a) * 5.22, math.sin(a) * 5.22, z], [.5, .5, .7]) for a in np.arange(0, 6.28, .26) for z in (-3, 0, 3)]
for sx in (-1, 1):
    bar(q, 'alu', (0, 0, -22), (sx * 74, 0, -22), .9)
    for i in range(6): x = sx * (18 + i * 10); q.boxes('cells', [[x, 11, -22], [x, -11, -22]], [8.8, 19, .15]); bar(q, 'alu', (x, -21, -22), (x, 21, -22), .3)
q.bake('station'); o = place(q, (0, 0, 0), proxy=False); rot = lambda X, Y, Z: Matrix.Rotation(X, 4, 'X') @ Matrix.Rotation(Y, 4, 'Y') @ Matrix.Rotation(Z, 4, 'Z'); C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); o.matrix_world = Matrix.Translation(Vector(B(np.array([176, 96, -172.])))) @ C @ rot(-.30, -.58, .2) @ C.inverted()
A = [.3, 1.75, 3.2]; finish('orbit', [A], planes=[[0, 0, 1.8, 7, 9.4]], env=[0, 1.3, 0]); a = sys.argv
if 'view' in a: view('orbit-v', (1.0, 1.75, 5.4), (.3, 1.55, -12), 66, 1000, 562, 40); view('orbit-w', (0, 2, 2), (64, 40, -150), 40, 800, 450, 32)
if 'shoot' in a: [shoot('orbit', A, 2048, 64, [f]) for f in ('nz', 'px')]; shoot('orbit', A, 2048, 32, ['nx']); shoot('orbit', A, 1024, 32, ['pz', 'ny', 'py']); shoot('orbit-env', [0, 1.3, 0], 160, 96, list(FACE))
