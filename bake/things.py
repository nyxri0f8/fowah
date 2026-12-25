"""Flying cars (4.6 m, facing +Z) and the ship from "idea to launch" (31 m, standing up)."""
from sdf import *
P0, G, O, LIGHT, GLASS, STEEL, HEAD, TAIL = 0, 1, 2, 3, 4, 5, 7, 8
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
FAN = [(.80, 1.42), (.80, -1.50)]
def fans(p): d = 9e9; return mn(cyl(p, (.80, .5, 1.42), 1, .44, .5), cyl(p, (.80, .5, -1.50), 1, .44, .5))
def car(kind='coupe'):
    R = []; add = lambda mat, f, lo, hi, res=.02, keep=.10, mirror=True: R.append({'bone': 0, 'mat': mat, 'f': f, 'box': (lo, hi), 'res': res, 'keep': keep, **({'mirror': 1} if mirror else {})})
    van = kind == 'van'
    def hull(p):
        x, y, z = p; q = [x / (1 - .20 * sm(.6, 2.4, z) - .10 * sm(1.2, 2.4, -z)), y + .075 * np.maximum(z, 0) ** 1.5 * .5 - .03 * np.maximum(-z - .8, 0), z]
        d = box(q, (0, .66, 0), (.93, .20, 2.28), .15) * .8
        if van: d = su(d, box([x, y, z + .55 * (y - .9) * (z > 0)], (0, 1.12, -.28), (.88, .58, 1.86), .22) * .85, .12)
        else: d = su(d, cut(ell(p, (0, .82, -.62), (.66, .44, 1.45)), .6 - y), .10)
        d = smx(d, .47 - y, .04); d = mx(d, -mn(cyl([np.abs(x), y, z], (.80, .5, 1.42), 1, .455, .16), cyl([np.abs(x), y, z], (.80, .5, -1.50), 1, .455, .16)))
        return mx(d, -box([np.abs(x), y, z], (1.0, .70, -.30), (.10, .055, .75), .04))
    cab = (lambda p: ell([p[0], p[1], p[2] - .0], (0, .98, .62), (.80, .62, 1.05))) if van else (lambda p: ell(p, (0, .80, .02), (.71, .53, 1.22)))
    def body(p): x, y, z = p; d = hull(p); g = cab(p) - .012; return mx(d, -mx(g, .84 - y)) if not van else mx(d, -cut(box(p, (0, 1.28, 1.15), (.72, .26, .7), .08), k=.01))
    add(P0, body, (-.02, .4, -2.4), (1.05, 1.8 if van else 1.36, 2.4), .024, .042); 
    add(GLASS, (lambda p: mx(hull(p) + .03, box(p, (0, 1.28, 1.15), (.74, .28, .72), .08))) if van else (lambda p: cut(cab(p), .80 - p[1], k=.02)), (-.02, .78, -1.3), (.85, 1.8 if van else 1.4, 1.95), .026, .035)
    for z in (1.42, -1.50):
        add(G, (lambda z: lambda p: tube(p, (.80, .53, z), 1, .405, .042, .085, .02))(z), (.3, .4, z - .5), (1.3, .66, z + .5), .02, .035)
        add(STEEL, (lambda z: lambda p: mn(cyl(p, (.80, .56, z), 1, .10, .06, .02), mx(cyl(p, (.80, .55, z), 1, .37, .014), np.sin(np.arctan2(p[0] - .80, p[2] - z) * 6) * .05)))(z), (.38, .46, z - .42), (1.22, .64, z + .42), .016, .04)
        add(LIGHT, (lambda z: lambda p: tube(p, (.80, .455, z), 1, .36, .022, .012, .005))(z), (.38, .42, z - .42), (1.22, .49, z + .42), .014, .03)
    add(HEAD, lambda p: mx(np.abs(hull(p)) - .012, box(p, (.42, .585, 2.1), (.30, .018, .5), .01)), (.0, .52, 1.7), (.8, .66, 2.42), .014, .06)
    add(TAIL, lambda p: mx(np.abs(hull(p)) - .012, box(p, (0, .75, -2.2), (.74, .020, .4), .01)), (-.02, .70, -2.42), (.85, .81, -1.8), .014, .06)
    add(O, lambda p: mx(np.abs(hull(p) + .002) - .012, box(p, (1.0, .56, -.1), (.3, .014, 1.0), .006)), (.6, .52, -1.2), (1.05, .60, 1.0), .016, .14)
    return R
def coupe(): return car()
def van(): return car('van')

def rad(y): return 2.25 * np.clip(1 - (np.clip(y - 20, 0, 10.4) / 10.5) ** 2.1, 0, 1) ** .72 + .28 * sm(5, 1.5, y)
def brad(y): return .92 * np.clip(1 - (np.clip(y - 11.6, 0, 3.9) / 4) ** 2, 0, 1) ** .6
def ship():
    R = []; add = lambda mat, f, lo, hi, res=.085, keep=.12, mirror=False: R.append({'bone': 0, 'mat': mat, 'f': f, 'box': (lo, hi), 'res': res, 'keep': keep, **({'mirror': 1} if mirror else {})})
    def fus(p): x, y, z = p; r = L(x, z); return mx((r - rad(y)) * .75, 1.5 - y)
    glassr = lambda p: box(p, (0, 24.4 , 2.0), (1.15, .62, 1.6), .35)
    def hull(p): x, y, z = p; d = mx(fus(p), -glassr(p)); return mx(d, -(np.abs(y - 16.2) - .05 + 0 * x) * 1. - (.0) if False else -9e9 * np.ones_like(d))
    add(P0, hull, (-2.7, 1.3, -2.7), (2.7, 30.6, 2.7), .1, .10)
    add(GLASS, lambda p: mx(fus(p) + .08, glassr(p) - .03), (-1.3, 23.6, .4), (1.3, 25.2, 2.4), .05, .12)
    add(O, lambda p: mx(np.abs(fus(p) - .02) - .05, np.abs(p[1] - 18.7) - .42), (-2.5, 18.1, -2.5), (2.5, 19.3, 2.5), .06, .10)
    boost = lambda p: mx((L(p[0] - 3.12, p[2]) - brad(p[1])) * .8, 1.1 - p[1])
    add(P0, boost, (2.0, .9, -1.1), (4.2, 15.8, 1.1), .075, .10, True)
    add(O, lambda p: mx(np.abs(boost(p) - .015) - .04, np.abs(p[1] - 11.1) - .35), (2.0, 10.6, -1.1), (4.2, 11.6, 1.1), .05, .12, True)
    add(STEEL, lambda p: mn(box(p, (2.3, 9.6, 0), (.35, .28, .22), .06), box(p, (2.35, 3.4, 0), (.35, .34, .24), .06)), (1.8, 2.9, -.4), (2.8, 10.1, .4), .06, .12, True)
    def fin(p): x, y, z = p; z = np.abs(z); return mx(mx(box(p, (0, 4., 0), (.11, 3.9, 6), .08), z - 5.3 + .0 * y), mx(.82 * z + .57 * y - 6.6, mx(.85 - y + .42 * (z - 2), 1.6 - z)))
    add(P0, fin, (-.2, .3, -5.5), (.2, 8.2, 5.5), .06, .14)
    add(O, lambda p: mx(fin(p) - .02, 4.5 - np.abs(p[2])), (-.25, .3, -5.6), (.25, 5.2, 5.6), .06, .15)
    bell = lambda cx, cz, r, top: lambda p: np.maximum(np.abs(L(p[0] - cx, p[2] - cz) - (r * (.55 + .45 * np.sqrt(np.clip((top - p[1]) / top, 0, 1))))) - .055, np.abs(p[1] - top / 2) - top / 2)
    for cx, cz in ((0, 0), (1.25, 0), (-1.25, 0), (0, 1.25), (0, -1.25)): add(STEEL, bell(cx, cz, .66, 1.75), (cx - .8, -.1, cz - .8), (cx + .8, 1.9, cz + .8), .05, .10)
    add(STEEL, bell(3.12, 0, .72, 1.4), (2.3, -.1, -.85), (3.95, 1.5, .85), .05, .10, True)
    for cx, cz in ((0, 0), (1.25, 0), (-1.25, 0), (0, 1.25), (0, -1.25)): add(LIGHT, (lambda cx, cz: lambda p: cyl(p, (cx, .75, cz), 1, .48, .03))(cx, cz), (cx - .6, .6, cz - .6), (cx + .6, .9, cz + .6), .05, .2)
    add(LIGHT, lambda p: cyl(p, (3.12, .6, 0), 1, .5, .03), (2.5, .45, -.65), (3.75, .75, .65), .05, .2, True)
    def ports(p): d = 9e9; return np.minimum.reduce([mx(np.abs(fus(p) - .01) - .03, L(p[0], p[1] - y) - .2) for y in (15.2, 16.4, 21.0, 22.2)]) if True else d
    add(HEAD, lambda p: mx(ports(p), -p[2]), (-.4, 14.8, .5), (.4, 22.6, 2.6), .04, .14)
    return R
if __name__ == '__main__':
    import sys
    w = sys.argv[1:] or ['coupe', 'van', 'ship']
    for n in w: build('things', n, n, 34. if n == 'ship' else 2.6, ao_r=1.2 if n == 'ship' else .30)
