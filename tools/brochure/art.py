# The eight pictures of the brochure, modelled in Blender. blender -b -P art.py -- <outdir> <scale 0..1> 1 2 3 ...
# Saves three passes per page (light, shape, colour number); engrave.py turns them into prints.
# The page is 10 units wide and 14.145 high, seen straight from the front: x right, y up, z towards you.
import bpy, sys, math, os, random
from math import pi, sin, cos
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'engrave', 'model.py'), encoding='utf8').read().split('def mat(name,build)')[0]
exec(compile(src, 'model.py', 'exec'))   # the modelling helpers: box, cyl, tor, ball, lathe, tube, rod, rocket, satellite ...
out, scale, *names = sys.argv[sys.argv.index('--') + 1:]
IDS = {'cream': .1, 'orange': .25, 'pink': .4, 'green': .55, 'gold': .7, 'dark': .85, 'glow': 1.}
W, H = 10., 14.145


def grp(fn, at=(0, 0, 0), rot=(0, 0, 0), k=1., face=None):
    """build something on its own, then turn, scale and move it"""
    old = set(S.objects); fn(); C.view_layer.update(); M = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4()
    if face is not None:
        q = V(face).normalized().to_track_quat('Z', 'Y'); M = M @ q.inverted().to_matrix().to_4x4()
    M = M @ Matrix.Scale(k, 4)
    for o in [o for o in S.objects if o not in old]: o.matrix_world = M @ o.matrix_world


from mathutils import Euler


def spin(p, m, a0=0, a1=2 * pi, n=96, tex=None):
    """turn an outline (radius, height) round the upright axis"""
    full = abs(a1 - a0) > 6.28; k = n if full else n + 1; v = [(r * sin(a0 + (a1 - a0) * i / n), y, r * cos(a0 + (a1 - a0) * i / n)) for r, y in p for i in range(k)]
    f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(p) - 1) for i in range(n if full else n)]
    o = mesh(v, f, m); o['tex'] = tex or ''; return o


def globe(r, m, at=(0, 0, 0), tex='', sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=128, ring_count=64, location=at); o = C.object; o.scale = sc; o['m'] = m; o['tex'] = tex
    for p in o.data.polygons: p.use_smooth = True
    return o


def flat(r0, r1, m, t=.03, n=128, a0=0, a1=2 * pi):   # a flat ring lying on the floor
    return spin([(r0, -t), (r1, -t), (r1, t), (r0, t), (r0, -t)], m, a0, a1, n)


def star(x, y, r, m='orange', z=-3): prism([(r * (1 if i % 2 == 0 else .16) * cos(i * pi / 4 + pi / 2), r * (1 if i % 2 == 0 else .16) * sin(i * pi / 4 + pi / 2)) for i in range(8)], .02, m, 0, (x, y, z))


def ringed(r, m='cream', rm='orange', tilt=(.42, 0, -.38), tex='band', rings=((1.45, 1.72, 0), (1.80, 2.02, 1), (2.08, 2.2, 0))):
    def f():
        globe(r, m, tex=tex)
        for a, b, k in rings: flat(a * r, b * r, 'dark' if k else rm, .012 * r)
    return lambda at, k=1: grp(f, at, tilt, k)


# ---------- 1. the cover: a planet growing inside a light bulb ----------
def p1():
    def bulb():
        prof = [(.0, 3.05), (.55, 3.0), (1.1, 2.82), (1.65, 2.48), (2.1, 2.0), (2.38, 1.42), (2.5, .8), (2.42, .15), (2.16, -.5), (1.78, -1.08), (1.42, -1.6), (1.2, -2.1), (1.12, -2.55), (1.1, -2.8)]
        def smooth(P, k=6):
            o = []
            for i in range(len(P) - 1):
                a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
                for j in range(k): t = j / k; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
            return o + [P[-1]]
        P = smooth(prof); spin(P, 'orange', pi / 2, 3 * pi / 2)   # only the far half of the glass, so you can look in
        L = [(-r * 1.0, y, 0) for r, y in P[::3]]; tube(L, .045, 'cream'); tube([(-x, y, z) for x, y, z in L], .045, 'cream')
        for a, y0, y1, w in ((-.98, .3, 2.3, .075), (-.80, 1.5, 2.4, .035), (.95, -1.0, .1, .04)):   # light on the front of the glass
            q = [(r * sin(a) * .985, y, r * cos(a) * .985) for r, y in P if y0 < y < y1]; tube(q[::2], w, 'cream')
        spin([(1.1, -2.72), (1.2, -2.8), (1.2, -3.0), (1.1, -3.08)], 'cream')
        for i in range(5): y = -3.2 - .27 * i; spin([(1.0, y + .12), (1.13, y + .05), (1.13, y - .05), (1.0, y - .13), (.98, y - .15)], 'cream' if i % 2 == 0 else 'gold')
        spin([(1.0, -4.45), (.92, -4.62), (.55, -4.85), (.5, -4.88)], 'dark'); spin([(.5, -4.86), (.46, -5.02), (.0, -5.1)], 'cream')
        # two wires hold a planet
        for s in (-1, 1): tube([(.28 * s, -2.8, 0), (.30 * s, -2.0, 0), (.42 * s, -1.3, .1), (.55 * s, -.75, .2), (.42 * s, -.35, .1)], .045, 'dark')
        spin([(.42, -2.7), (.36, -2.2), (.2, -1.95), (0, -1.9)], 'cream')
        ringed(1.02, 'cream', 'orange', (.38, 0, -.36), 'crater', ((1.42, 1.60, 0), (1.66, 1.72, 1), (1.78, 1.98, 0)))((0, .72, .2))
        for x, y, r in ((-1.25, 1.75, .10), (1.35, 1.7, .07), (1.5, -.15, .09), (-1.45, -.2, .06), (-.55, 2.3, .06), (.5, 2.45, .09)): globe(r, 'cream', (x, y, .3), 'crater')
    grp(bulb, (0, -.12, 0), (.10, 0, .16), .95)
    ringed(.62, 'orange', 'cream', (.5, 0, .5), 'band')((3.75, 2.55, -1.5)); globe(.42, 'cream', (-3.95, -.55, -1), 'crater'); globe(.20, 'orange', (3.6, -2.6, 0), 'crater'); globe(.13, 'cream', (-3.4, 3.1, 0))
    for x, y, r in ((-3.9, 2.1, .34), (-3.35, 1.55, .15), (4.1, .55, .30), (3.7, -.05, .13), (-4.1, -3.4, .24), (4.0, -4.2, .30)): star(x, y, r, 'cream' if r < .2 else 'orange')


# ---------- 2. the hunch: a planet cut open, with the idea burning inside ----------
def p2():
    def cut():
        R = [3.6, 3.12, 2.45, 1.7, .95]; m = ['dark', 'cream', 'orange', 'cream', 'glow']; a0, a1 = -.62, 1.02   # the slice taken out, seen from the front
        def shell(r, lat0, lat1, b0, b1, mm, tex=''):
            n, k = 128, 48; v = [(r * cos(lat0 + (lat1 - lat0) * j / k) * sin(b0 + (b1 - b0) * i / n), r * sin(lat0 + (lat1 - lat0) * j / k), r * cos(lat0 + (lat1 - lat0) * j / k) * cos(b0 + (b1 - b0) * i / n)) for j in range(k + 1) for i in range(n + 1)]
            o = mesh(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], mm); o['tex'] = tex
        shell(R[0], -pi / 2, -.32, 0, 2 * pi, 'cream', 'crater'); shell(R[0], -.32, pi / 2, a1, 2 * pi + a0, 'cream', 'crater')
        y0 = R[0] * sin(-.32)
        for i in range(4):
            ro, ri = R[i], R[i + 1]
            for a in (a0, a1):   # the two upright walls
                n = 60; t0 = lambda r: math.asin(max(-1, min(1, y0 / r))); P = []
                for j in range(n + 1): P += [(ro, t0(ro) + (pi / 2 - t0(ro)) * j / n), (ri, max(-pi / 2, t0(ri)) + (pi / 2 - max(-pi / 2, t0(ri))) * j / n)]
                e = .0; mesh([(r * cos(t) * sin(a), r * sin(t), r * cos(t) * cos(a)) for r, t in P], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], m[i])
            q = lambda r: math.sqrt(max(0, r * r - y0 * y0)); n = 60   # the floor of the slice
            mesh([(rr * sin(a0 + (a1 - a0) * j / n), y0, rr * cos(a0 + (a1 - a0) * j / n)) for j in range(n + 1) for rr in (q(ro), q(ri))], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], m[i])
        globe(R[4], 'glow', (0, 0, 0))
    grp(cut, (1.35, -3.55, 0), (.42, -.12, -.10), 1.12)
    flatring = lambda: [flat(a, b, mm, .02) for a, b, mm in ((4.75, 4.86, 'cream'), (5.0, 5.03, 'cream'), (5.25, 5.5, 'dark'))]
    grp(flatring, (1.35, -3.55, 0), (.34, 0, .30), 1.)
    globe(.42, 'cream', (-3.7, -2.0, 1.5), 'crater'); globe(.17, 'dark', (-2.75, -1.35, 1.));
    for x, y, r in ((-4.1, -4.3, .30), (-3.55, -4.95, .14), (4.3, .75, .24)): star(x, y, r, 'cream')


def cable_end(kind):
    if kind == 'plug':
        lathe([(0, -.9), (.2, -.9), (.24, -.85), (.26, -.5), (.5, -.3), (.58, -.2), (.58, .3), (.54, .36), (0, .36)], 'dark'); cyl(.62, .12, (0, 0, .33), 'cream')
        for k in (-1, 1): box((.17, .09, .55), (.24 * k, 0, .66), 'cream', .03)
    else:
        lathe([(0, -.9), (.2, -.9), (.24, -.85), (.26, -.5), (.5, -.34), (.62, -.2), (.62, .34), (.56, .4), (0, .4)], 'dark'); cyl(.66, .12, (0, 0, .34), 'cream'); cyl(.5, .05, (0, 0, .41), 'dark', bev=0)
    for i in range(5): tor(.25, .035, (0, 0, -.95 - .1 * i), 'cream')


# ---------- 3. friction: a cable tied in knots round a planet ----------
def p3():
    P = [(-3.75, 3.0, 0), (-4.5, 2.35, .2), (-4.2, 1.35, .3), (-2.9, 1.1, .6)]
    for i in range(1, 70): t = i / 70; a = -2.35 + t * 2 * pi * 3.15; r = 1.55 + .62 * sin(a * 1.62 + .6); P.append((r * 1.52 * cos(a) + (t - .5) * 1.0, 2.25 + r * .80 * sin(a), 1.05 * sin(a * 2.42 + .4)))
    P += [(2.9, 3.6, .5), (4.2, 3.5, .3), (4.5, 2.6, .1), (3.9, 1.75, 0)]
    tube(P, .15, 'orange'); globe(.92, 'dark', (.0, 2.2, .1), 'crater')
    grp(lambda: cable_end('plug'), (-3.05, 3.62, 0), (0, pi / 2, .72), .84); grp(lambda: cable_end('socket'), (3.2, 1.12, 0), (0, -pi / 2, .72), .84)
    for x, y, r in ((-1.9, 4.2, .24), (-1.5, 4.55, .10), (2.2, .35, .22), (-3.4, .35, .14), (4.4, 4.35, .16)): star(x, y, r, 'dark')


# ---------- 4. what we do: a clockwork of seven planets, one for each service ----------
def p4():
    def orrery():
        T = [(1.55, .35, .26, 'cream', 'crater'), (2.05, 2.55, .30, 'orange', 'band'), (2.6, 4.25, .34, 'cream', 'band'), (3.15, 5.62, .36, 'orange', 'crater'), (3.7, 1.35, .42, 'cream', 'ring'), (4.25, 3.35, .33, 'orange', 'crater'), (4.72, 4.85, .46, 'orange', 'ring')]
        spin([(.0, 1.55), (.12, 1.5), (.12, .3), (.3, .2), (.34, .05), (.2, -.1), (.2, -.9), (.42, -1.05), (.46, -1.3), (.26, -1.5), (.26, -2.2), (.6, -2.5), (1.2, -2.7), (1.75, -2.8), (1.85, -2.95), (1.85, -3.15), (0, -3.15)], 'cream')
        for i in range(24): a = i * pi / 12; box((.05, .10, .16), (1.86 * sin(a), -3.05, 1.86 * cos(a)), 'dark', .01, (0, a, 0))
        globe(.98, 'glow', (0, 1.0, 0))
        for i, (R, a, r, m, tex) in enumerate(T):
            y = .05 - .10 * i; tor(R, .022, (0, .0, 0), 'cream', (pi / 2, 0, 0)); x, z = R * sin(a), R * cos(a)
            rod((0, y - .35, 0), (x, y - .35, z), .035, 'gold'); rod((x, y - .35, z), (x, .62, z), .03, 'cream'); cyl(.11, .10, (x, y - .35, z), 'gold', (pi / 2, 0, 0)); cyl(.30 + .03 * i, .06, (0, y - .35, 0), 'gold' if i % 2 else 'orange', (pi / 2, 0, 0))
            g = (x, .62 + r, z)
            if tex == 'ring': ringed(r, m, 'cream' if m == 'orange' else 'orange', (.35, 0, -.35), 'band', ((1.45, 1.75, 0), (1.85, 2.0, 0)))(g)
            else: globe(r, m, g, tex)
    grp(orrery, (0, 2.25, 0), (.50, .0, .0), .86)
    for x, y, r in ((-3.7, 4.35, .20), (3.9, 4.5, .24), (-4.3, .55, .16), (4.2, .3, .20)): star(x, y, r, 'orange' if r > .18 else 'cream', -6)


# ---------- 5. security: a padlock like a fortress, watched over from orbit ----------
def p5():
    def lock():
        box((3.7, 3.1, 1.3), (0, 0, 0), 'cream', .28); box((3.3, 2.7, .1), (0, 0, .64), 'cream', .14)
        for s in (-1, 1): cyl(.36, 1.9, (1.12 * s, 2.2, 0), 'dark', (pi / 2, 0, 0), .02); cyl(.50, .22, (1.12 * s, 1.62, 0), 'cream', (pi / 2, 0, 0), .05)
        n = 60; v = []; f = []
        for i in range(n + 1):
            a = pi * i / n
            for j in range(32): b = 2 * pi * j / 32; rr = 1.12 + .36 * cos(b); v.append((rr * cos(a), 3.1 + rr * sin(a), .36 * sin(b)))
        mesh(v, [(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(n) for j in range(32)], 'dark')
        cyl(.98, .16, (0, .08, .72), 'dark', bev=.04); cyl(.84, .16, (0, .08, .76), 'orange', bev=.03); cyl(.36, .10, (0, .30, .83), 'glow', bev=0); prism([(-.15, 0), (.15, 0), (.30, -.72), (-.30, -.72)], .10, 'glow', 0, (0, .25, .85))
        for x in (-1.6, 1.6):
            for y in (-1.3, 1.3): cyl(.10, .08, (x, y, .72), 'dark', bev=.02)
        for i in range(5):   # little windows, someone is always in
            for x in (-1.36, 1.36): box((.20, .20, .05), (x, -.9 + .45 * i, .71), 'glow' if (i * 3 + (x > 0)) % 4 else 'dark', .01)
    grp(lock, (0, -.42, 0), (.12, -.38, .05), .98)
    globe(5.6, 'dark', (0, -7.55, -.6), 'crater')
    for i in range(11): a = -.62 + i * .124; h = .22 + .30 * ((i * 7) % 5) / 4; r = 5.6; box((.24, h, .24), (r * sin(a), -7.55 + r * cos(a) + h / 2 - .06, .35), 'cream' if i % 3 else 'orange', .02, (0, 0, -a)); [box((.15, .035, .02), (r * sin(a) + sin(a) * q, -7.55 + r * cos(a) + cos(a) * q, .48), 'dark', 0, (0, 0, -a)) for q in [.10 + .085 * j for j in range(int((h - .1) / .085))]]
    grp(lambda: [flat(3.42, 3.47, 'cream', .012, 128, .72, 2 * pi - .72), flat(4.05, 4.07, 'cream', .012, 128, .60, 2 * pi - .60)], (0, .1, 0), (.36, 0, .22), 1.)
    grp(satellite, (-3.55, 1.05, 1.9), (0, 0, .5), .47, (-.6, -1.4, .5)); grp(satellite, (3.5, 2.75, -1.), (0, 0, -.35), .42, (-.6, -1.4, .5)); grp(satellite, (3.35, -1.05, 2.4), (0, 0, .2), .36, (-.5, -1.4, .7))
    for x, y, r in ((-3.7, 3.55, .26), (-3.2, 4.05, .11), (4.15, .9, .16), (-4.25, -.9, .18)): star(x, y, r, 'cream')


# ---------- 6. from idea to launch ----------
def p6():
    grp(rocket, (2.95, 2.55, 0), (0, 0, -.06), .98, (0, -1, .12)); random.seed(4)
    for i in range(130):
        t = random.random() ** .8; y = -.30 - t * 6.7; w = .22 + 1.35 * t ** 1.3; a = random.uniform(-1, 1); r = (.20 + .62 * t) * random.uniform(.6, 1.05); globe(r, 'cream', (2.75 + a * w + .12 * sin(y * 1.3), y, random.uniform(-.8, .5) * w - .4 * abs(a)), 'puff')
    globe(.34, 'orange', (4.3, 4.55, -2), 'crater'); ringed(.36, 'dark', 'orange', (.5, 0, .4), 'band')((3.0, 6.05, -2))
    for x, y, r in ((1.35, 2.6, .22), (4.45, 3.1, .24), (4.4, .9, .12), (1.2, 1.0, .11)): star(x, y, r, 'dark')


# ---------- 7. what counts as a win: a planet whose rings are a target ----------
def p7():
    def aim():
        globe(1.0, 'cream', tex='crater')
        for a, b, m in ((1.32, 1.72, 'orange'), (1.80, 2.18, 'cream'), (2.26, 2.72, 'orange'), (2.80, 3.10, 'cream'), (3.18, 3.62, 'orange'), (3.74, 3.80, 'cream')): flat(a, b, m, .03)
    grp(aim, (.55, 1.95, 0), (1.02, 0, .30), .98)
    def arrow():
        rod((0, 0, 0), (0, 4.3, 0), .075, 'cream', 0); rod((0, -.12, 0), (0, .3, 0), .13, 'dark')
        for i in range(3):
            o = prism([(.05, 3.05), (.62, 3.5), (.62, 4.55), (.05, 4.15)], .05, 'orange' if i else 'cream', .01, (0, 0, 0), (0, i * 2 * pi / 3 + .4, 0))
        cyl(.10, .18, (0, 4.35, 0), 'dark', (pi / 2, 0, 0))
    grp(arrow, (.62, 2.25, .92), (.62, 0, -.78), .92)
    for x, y, r in ((-3.7, 4.35, .30), (-3.2, 3.75, .13), (4.3, -.6, .20), (-3.9, -.5, .16)): star(x, y, r, 'orange' if r > .18 else 'cream', -6)
    globe(.28, 'cream', (-3.85, 1.2, 1), 'crater')


# ---------- 8. contact: a telephone afloat ----------
def p8():
    def phone():   # built side-on, with the dial turned onto its slope
        prof = [(-1.55, -1.0), (1.75, -1.0), (1.75, -.62), (.45, 1.0), (-.95, 1.0), (-1.55, .55)]; prism(prof, 3.3, 'cream', .05)
        for s in (-1, 1): box((.66, .74, .30), (-.35, 1.28, .92 * s), 'cream', .07); box((.22, .42, .34), (.02, 1.52, .92 * s), 'dark', .05)
        for x in (-1.1, 1.35):
            for z in (-1.2, 1.2): cyl(.20, .2, (x, -1.08, z), 'dark', (pi / 2, 0, 0), .04)
        n = V((1.62, 1.30, 0)).normalized(); up = V((-1.30, 1.62, 0)).normalized(); M = Matrix(((0, up.x, n.x, 1.10), (0, up.y, n.y, .19), (-1, 0, 0, 0), (0, 0, 0, 1)))
        before = set(S.objects); cyl(1.04, .14, (0, 0, .04), 'dark', bev=.04); cyl(.98, .16, (0, 0, .07), 'orange', bev=.03); cyl(.38, .2, (0, 0, .10), 'cream', bev=.04)
        for i in range(10): a = .75 + i * .50; cyl(.135, .06, (.69 * cos(a), .69 * sin(a), .14), 'dark', bev=0)
        box((.12, .42, .12), (.74, -.52, .20), 'cream', .03, (0, 0, .95)); C.view_layer.update()
        for o in [o for o in S.objects if o not in before]: o.matrix_world = M @ o.matrix_world
    grp(phone, (.45, .15, 0), (.34, -1.02, .04), 1.10)
    def hand():
        tube([(-1.75, -.18, 0), (-1.5, .25, 0), (-.8, .52, 0), (0, .60, 0), (.8, .52, 0), (1.5, .25, 0), (1.75, -.18, 0)], .27, 'orange')
        for s in (-1, 1): lathe([(0, .3), (.3, .3), (.5, .1), (.60, -.18), (.60, -.34), (.52, -.40), (0, -.40)], 'orange', (1.72 * s, -.18, 0), (-pi / 2, 0, 0)); cyl(.50, .06, (1.72 * s, -.60, 0), 'cream', (pi / 2, 0, 0), .01)
        for s in (-1, 1): [cyl(.045, .03, (1.72 * s + .2 * cos(q) * (q > 0), -.64, .2 * sin(q)), 'dark', (pi / 2, 0, 0), 0) for q in (0, .9, 1.95, 3.0, 4.05, 5.1)]
    grp(hand, (.55, 4.15, .6), (.45, .22, .22), 1.12)
    path = [(-1.35, 3.0, .6), (-2.6, 2.4, .8), (-3.65, 3.1, .5), (-4.0, 1.9, .2), (-3.6, .3, .3), (-2.7, -.75, .4), (-1.55, -.75, .3)]; n = 1500; Q = []
    def at(u):
        u *= len(path) - 1; i = min(len(path) - 2, int(u)); t = u - i; a, b, c, d = [V(path[max(0, min(len(path) - 1, i + k))]) for k in (-1, 0, 1, 2)]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    for i in range(n):
        u = i / (n - 1); p = at(u); d = (at(min(1, u + .004)) - at(max(0, u - .004))).normalized(); e = d.cross(V((0, 0, 1))).normalized(); g = d.cross(e); a = u * 2 * pi * 46; r = .20 * min(1, u * 14, (1 - u) * 14); Q.append(tuple(p + e * cos(a) * r + g * sin(a) * r))
    tube(Q, .055, 'dark')
    ringed(.40, 'cream', 'dark', (.45, 0, .5), 'band')((3.95, 2.35, -2)); globe(.18, 'dark', (-3.1, 4.55, -1))
    for x, y, r in ((3.9, 5.1, .28), (3.45, 4.7, .12), (-1.9, 5.1, .20), (3.95, -.9, .18), (-4.2, 4.0, .12)): star(x, y, r, 'cream', -6)


# ---------- rendering ----------
def shader(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(build(t), o.inputs[0]); return m
def emit(t, col=None, sock=None):
    e = t.nodes.new('ShaderNodeEmission')
    if sock: t.links.new(sock, e.inputs[0])
    else: e.inputs[0].default_value = (*col, 1)
    return e.outputs[0]
def rough(t, tex):   # bumps that give each surface something to draw
    g = t.nodes.new('ShaderNodeTexCoord').outputs['Object']; b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .9
    if tex == 'crater':
        r = None
        for sc, k in ((1.6, 1.), (3.4, .55), (7.5, .28)):
            v = t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; t.links.new(g, v.inputs['Vector']); q = t.nodes.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHERSTEP'; q.inputs[1].default_value = .22; q.inputs[2].default_value = .36; q.inputs[4].default_value = k; t.links.new(v.outputs['Distance'], q.inputs[0])
            if r is None: r = q.outputs[0]
            else: a = t.nodes.new('ShaderNodeMath'); t.links.new(r, a.inputs[0]); t.links.new(q.outputs[0], a.inputs[1]); r = a.outputs[0]
        b.inputs['Distance'].default_value = .16; t.links.new(r, b.inputs['Height'])
    elif tex == 'puff':
        v = t.nodes.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = 2.4; v.inputs['Detail'].default_value = 3; t.links.new(g, v.inputs['Vector']); b.inputs['Distance'].default_value = .10; t.links.new(v.outputs[0], b.inputs['Height'])
    elif tex == 'band':
        v = t.nodes.new('ShaderNodeTexWave'); v.bands_direction = 'Y' if False else 'Z'; v.inputs['Scale'].default_value = 1.1; v.inputs['Distortion'].default_value = 2.6; v.inputs['Detail Scale'].default_value = .8; t.links.new(g, v.inputs['Vector']); b.inputs['Distance'].default_value = .14; t.links.new(v.outputs[1], b.inputs['Height'])
    else: return None
    return b.outputs[0]
def clay(t, tex):
    d = t.nodes.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value = (.8, .8, .8, 1); d.inputs['Roughness'].default_value = .42; n = rough(t, tex)
    if n: t.links.new(n, d.inputs['Normal'])
    return d.outputs[0]
def nrm(t, tex):
    g = t.nodes.new('ShaderNodeNewGeometry').outputs['Normal']; a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5); t.links.new(g, a.inputs[0]); return emit(t, sock=a.outputs[0])


PAGES = {'1': p1, '2': p2, '3': p3, '4': p4, '5': p5, '6': p6, '7': p7, '8': p8}; k = float(scale)
for nm in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = bpy.context
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.threads_mode = 'AUTO'; S.render.resolution_x = round(2126 * k); S.render.resolution_y = round(2126 * k * H / W); S.render.film_transparent = True; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.cycles.max_bounces = 3
    PAGES[nm](); obs = [o for o in S.objects if o.type == 'MESH' and o.get('m')]
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = H; cam.location = (0, 0, 40); cam.data.clip_end = 100
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.17, .17, .17, 1)
    for dr, e, a in (((-1, 1.05, .95), 3.6, .10), ((1.4, -.3, .2), .55, .5)):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = a; o = bpy.data.objects.new('s', l); S.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V(dr).to_track_quat('Z', 'Y')
    def go(tag, samples, assign, view):
        for i, o in enumerate(obs): o.data.materials.clear(); o.data.materials.append(assign(i, o))
        S.view_settings.view_transform = view; S.cycles.samples = samples; S.cycles.use_denoising = samples > 8; S.render.filepath = os.path.join(out, f'{nm}-{tag}.png'); bpy.ops.render.render(write_still=True)
    cl = {x: shader('c' + x, lambda t, x=x: clay(t, x)) for x in ('', 'crater', 'band', 'puff')}; lit = shader('lit', lambda t: emit(t, (1, 1, 1))); n = shader('n', lambda t: nrm(t, ''))
    S.render.resolution_percentage = 60; go('shade', 28, lambda i, o: lit if o['m'] == 'glow' else cl[o.get('tex', '') or ''], 'Standard'); S.render.resolution_percentage = 100; go('norm', 2, lambda i, o: n, 'Raw')
    go('id', 1, lambda i, o: shader('i', lambda t: emit(t, (IDS[o['m']], ((i * 37) % 97) / 97, ((i * 61) % 89) / 89))), 'Raw'); print('DONE', nm, flush=True)
