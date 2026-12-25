"""Bigger real things the places share: masts, trusses, domes, arms, ships"""
from kit import *
def bar(m, mat, a, b, t):   # a square tube from a to b
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); c = [a + (sx * u + sy * v) * t / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e = [p + d * L for p in c]; m.quads(mat, [[c[i], c[(i + 1) % 4], e[(i + 1) % 4], e[i]] for i in range(4)] + [[c[3], c[2], c[1], c[0]], e])
def truss(m, mat, x, z, w, h, t=.16, step=3., y0=0.):
    for sx in (-1, 1):
        for sz in (-1, 1): bar(m, mat, (x + sx * w / 2, y0, z + sz * w / 2), (x + sx * w / 2, y0 + h, z + sz * w / 2), t)
    for i in range(int(h / step)):
        y, y2 = y0 + i * step, y0 + (i + 1) * step; f = 1 if i % 2 else -1
        for s in (-1, 1): bar(m, mat, (x - w / 2, y2, z + s * w / 2), (x + w / 2, y2, z + s * w / 2), t * .7); bar(m, mat, (x + s * w / 2, y2, z - w / 2), (x + s * w / 2, y2, z + w / 2), t * .7); bar(m, mat, (x - f * w / 2, y, z + s * w / 2), (x + f * w / 2, y2, z + s * w / 2), t * .6); bar(m, mat, (x + s * w / 2, y, z - f * w / 2), (x + s * w / 2, y2, z + f * w / 2), t * .6)
def sphere(m, mat, c, r, n=40, lo=-90, hi=90, sy=1.):
    a = np.linspace(0, 2 * np.pi, n + 1); t = np.radians(np.linspace(lo, hi, max(3, int(n * (hi - lo) / 360)) + 1)); A, T = np.meshgrid(a, t); P = np.stack([np.cos(A) * np.cos(T) * r + c[0], np.sin(T) * r * sy + c[1], np.sin(A) * np.cos(T) * r + c[2]], -1); q = np.stack([P[:-1, 1:], P[:-1, :-1], P[1:, :-1], P[1:, 1:]], 2).reshape(-1, 4, 3); m.quads(mat, q)
def dome(m, c, r, ribs=16, rings=5):   # glass over warm rooms, white frame
    sphere(m, 'domeglass', c, r, 48, 0, 90); sphere(m, 'floorglow', (c[0], c[1] + .05, c[2]), r * .93, 40, -1, 3)
    P = lambda a, t, k=1.004: (c[0] + math.cos(a) * math.cos(t) * r * k, c[1] + math.sin(t) * r * k, c[2] + math.sin(a) * math.cos(t) * r * k)
    for i in range(ribs):
        for j in range(12): a = i * 2 * math.pi / ribs; bar(m, 'white', P(a, j / 12 * math.pi / 2), P(a, (j + 1) / 12 * math.pi / 2), r * .022)
    for j in range(1, rings):
        for i in range(48): t = j / rings * math.pi / 2; bar(m, 'white', P(i * math.pi / 24, t), P((i + 1) * math.pi / 24, t), r * .016)
    m.cyl('white', (c[0], c[1] + r * .03, c[2]), r * 1.05, r * .1, 48); r_ = rng(int(r * 100)); 
    for _ in range(9): a, q = r_.uniform(0, 6.28), r_.uniform(.1, .7) * r; h = r_.uniform(.12, .42) * r; m.boxes('plants' if r_.random() < .55 else 'white', [c[0] + math.cos(a) * q, c[1] + h / 2, c[2] + math.sin(a) * q], [r * .16, h, r * .16])
def dish(m, c, r, yaw, tilt=.7):
    d = np.array([math.cos(yaw) * math.cos(tilt), math.sin(tilt), math.sin(yaw) * math.cos(tilt)]); u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, d); a = np.linspace(0, 2 * np.pi, 41); k = np.linspace(0, 1, 9); A, K = np.meshgrid(a, k); P = np.array(c) + (np.cos(A) * K)[..., None] * u * r + (np.sin(A) * K)[..., None] * v * r + (K ** 2 * .34)[..., None] * d * r; q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 4, 3); m.quads('white', q); f = np.array(c) + d * r * .8
    for i in range(3): t = i * 2.094; bar(m, 'alu', np.array(c) + (math.cos(t) * u + math.sin(t) * v) * r * .9 + d * r * .28, f, r * .03)
    m.boxes('dark', f, r * .12); bar(m, 'white', (c[0], 0, c[2]), c, r * .16)
def common():
    standard(); MAT['domeglass'] = material('domeglass', lambda n: n.add('MixShader', n.m('ADD', n.m('MULTIPLY', n.add('Fresnel', 1.5), .85), .03), n.add('BsdfTransparent', (.86, .93, .95)), n.add('BsdfGlossy', (.9, .95, 1.), .02))); MAT['plants'] = material('plants', lambda n: pbr(n, n.mix(n.noise(n.add('NewGeometry'), 5., 4), (.02, .06, .015), (.10, .16, .04)), .7)); glow('floorglow', '#ffb066', .9, True); glow('red', '#ff2a10', 26); glow('sign', '#ff4208', 2.4, True); glow('strip', '#ff5a1c', 8, True); glow('cool', '#cfe4ff', 7, True); glow('warm', '#ffc98a', 6, True); glow('orange', '#ff5a1c', 7); glow('shop', '#ffc890', 1.2); glow('cyan', '#8fd0ff', 4)
def lamp(kind, at, to, power, size=1., col=(1, 1, 1), spot=60):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = col; o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = B(np.array(at, float)); v = Vector(B(np.array(to, float) - np.array(at, float))); o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = .6
    return o
