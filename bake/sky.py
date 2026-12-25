"""Skies as real light: one wide picture per place, bright values kept. python sky.py [port avenue yard mars orbit]"""
import numpy as np, os, sys, time
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True); W, H = 6144, 3072; F = np.float32
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda h: np.array([(lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)], F)
unit = lambda v: np.asarray(v, F) / np.linalg.norm(v)
_G = np.random.default_rng(3).normal(size=(32, 32, 32, 3)).astype(F); _G /= np.linalg.norm(_G, axis=-1, keepdims=True)
def gn(p):   # smooth 3D noise, about -.6 to .6
    i = np.floor(p).astype(np.int32); f = (p - i).astype(F); u = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): g = _G[(i[..., 0] + a) & 31, (i[..., 1] + b) & 31, (i[..., 2] + c) & 31]; d = g[..., 0] * (f[..., 0] - a) + g[..., 1] * (f[..., 1] - b) + g[..., 2] * (f[..., 2] - c); r = r + d * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
    return r
def fbm(p, n=5, k=.52, ridge=False):
    r, a, t = 0, 1, 0
    for i in range(n): v = gn(p * 2.03 ** i + i * 7.3); r = r + a * ((.35 - np.abs(v)) * 1.6 if ridge else v); t += a; a *= k
    return r / t * 1.5
def dirs(w=W, h=H, rows=slice(None)):
    u = (np.arange(w, dtype=F) + .5) / w; v = ((np.arange(h, dtype=F) + .5) / h)[rows]; ph = (.5 - u) * 2 * np.pi; th = (v - .5) * np.pi; c = np.cos(th)[:, None]; return np.stack([np.cos(ph) * c, np.repeat(np.sin(th)[:, None], w, 1), -np.sin(ph) * c], -1).astype(F)   # row 0 looks straight down
def rows(f, w=W, h=H, n=12): return np.concatenate([f(dirs(w, h, slice(i * h // n, (i + 1) * h // n))) for i in range(n)]).astype(F)
def up(a, k):   # smooth enlarge
    import cv2; return cv2.resize(a, (a.shape[1] * k, a.shape[0] * k), interpolation=cv2.INTER_CUBIC)
def base(d, zen, mid, hor, gnd, wide=.2):
    y = d[..., 1:2]; h = np.clip(y, 0, 1); c = lin(hor) + (lin(mid) - lin(hor)) * ss(0, wide, h); c = c + (lin(zen) - c) * ss(wide * .6, .7, h); return c + (lin(gnd) - c) * ss(0, .22, -y)
def stars(seed, n, power=1., band=None):
    r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    if band is not None: k = np.exp(-(d @ unit(band)) ** 2 * 18); d = d[r.random(n) < .25 + .75 * k]
    n = len(d); im = np.zeros((H, W, 3), F); u = .5 - np.arctan2(-d[:, 2], d[:, 0]) / 2 / np.pi; v = np.arcsin(d[:, 1]) / np.pi + .5; x, y = (u * W) % W, v * H; m = np.minimum(r.pareto(1.6, n) * .10 + .03, 5) * power; t = r.random(n)[:, None]; col = np.array([1., .80, .62]) * (1 - t) + np.array([.66, .80, 1.15]) * t; rad = np.where(m > .8, 2, 1)
    for dy in range(-2, 3):
        for dx in range(-2, 3): xi = np.floor(x).astype(int) + dx; yi = np.clip(np.floor(y).astype(int) + dy, 0, H - 1); q = ((xi + .5 - x) * np.cos((v - .5) * np.pi)) ** 2 + (yi + .5 - y) ** 2; np.add.at(im, (yi, xi % W), (col * (m * np.exp(-q * (1.9 / rad)))[:, None]).astype(F))
    return im
def patch(at, r):   # the part of the picture around one direction
    at = unit(at); th = np.arcsin(at[1]); ph = np.arctan2(-at[2], at[0]); a = np.arcsin(min(.99, r)); y0 = max(0, int(((th - a) / np.pi + .5) * H) - 2); y1 = min(H, int(((th + a) / np.pi + .5) * H) + 3); s = min(np.pi, a / max(.12, np.cos(abs(th) + a) if abs(th) + a < 1.5 else .12)); uc = .5 - ph / 2 / np.pi; xs = np.arange(int((uc - s / 2 / np.pi) * W) - 2, int((uc + s / 2 / np.pi) * W) + 3) % W; u = (xs + .5) / W; v = (np.arange(y0, y1) + .5) / H; p = (.5 - u) * 2 * np.pi; t = (v - .5) * np.pi; c = np.cos(t)[:, None]; return np.ix_(np.arange(y0, y1), xs), np.stack([np.cos(p) * c, np.repeat(np.sin(t)[:, None], len(xs), 1), -np.sin(p) * c], -1).astype(F)
def planet(im, at, r, axis, sun, pal, bright=1., gas=True, ring=None, veil=1., glow=.25, air='#9fc4ff', seed=1.):
    """a planet hanging in the sky. its night side shows the sky in front of it, as our moon does at dusk"""
    at, axis, sun = unit(at), unit(axis), unit(sun); R = r * (ring[1] if ring else 1.25) * 1.05; ix, d = patch(at, min(.95, R)); X = unit(np.cross([0, 1, 0], at)); Y = np.cross(at, X); front = (d @ at) > 0; p = np.stack([d @ X, d @ Y], -1) / np.maximum(d @ at, .05)[..., None] / r; q = (p ** 2).sum(-1); z = np.sqrt(np.maximum(1 - q, 0)); n = p[..., :1] * X + p[..., 1:] * Y - z[..., None] * at; aa = 1.5 / (r * W / 2 / np.pi); disc = ss(1 + aa, 1 - aa, np.sqrt(q)) * front
    lat = n @ axis; e1 = unit(np.cross(axis, [.3, .2, 1])); e2 = np.cross(axis, e1); m = np.stack([n @ e1, n @ e2, lat], -1); P = [lin(c) for c in pal]
    if gas:
        w1 = fbm(m * [2.2, 2.2, 7] + seed, 5); w2 = fbm(m * [5, 5, 22] + 5 + seed + w1[..., None] * .8, 5); l = lat + w1 * .045 + w2 * .018; b = sum(a * np.sin(l * k + o) for a, k, o in ((.5, 13, .3), (.35, 27, 1.7), (.25, 49, .4), (.16, 91, 2.2))) * .5 + .5 + w2 * .35; b = np.clip(b, 0, 1); c = P[0] + (P[1] - P[0]) * ss(.12, .55, b)[..., None]; c = c + (P[2] - c) * ss(.5, .95, b)[..., None]; c = c * (1 + .35 * w2[..., None]); st = ((m[..., 0] - .55) / .17) ** 2 + ((lat + .32) / .075) ** 2; c = c + (P[0] * 1.5 - c) * (ss(1.2, .4, st + w2 * 1.2) * .8)[..., None]
    else:
        h = fbm(m * 2.1 + seed, 7); rd = fbm(m * 5 + 3 + seed, 6, ridge=True); c = P[0] + (P[1] - P[0]) * ss(-.25, .2, h)[..., None]; c = c + (P[2] - c) * ss(.18, .5, h + rd * .25)[..., None]; c = c * (.75 + .5 * rd)[..., None]
        g = np.zeros_like(h)
        for i, (cx, cy) in enumerate(np.random.default_rng(int(seed * 10)).uniform(-.9, .9, (46, 2))): s = .02 + .13 * (i * .618 % 1) ** 3; cz = np.sqrt(max(0, 1 - min(1, cx * cx + cy * cy))); dd = np.linalg.norm(np.stack([p[..., 0] - cx, p[..., 1] - cy, z - cz], -1), axis=-1) / s; g += np.where(dd < 1.6, ss(.75, 1., dd) * ss(1.5, 1., dd) * .5 - ss(.95, .5, dd) * .28, 0)
        c = c * (1 + g)[..., None]
    nl = n @ sun; day = ss(-.06, .10, nl) * np.maximum(nl + .05, 0) ** .75; lit = c * day[..., None] * bright * (.62 + .38 * z[..., None] ** .5); rim = (1 - z) ** 3 * ss(-.25, .5, nl); lit = lit + lin(air) * (rim * glow)[..., None] * bright; sky = im[ix].copy(); o = sky * (1 - disc * (1 - veil) )[..., None] + lit * disc[..., None]
    halo = np.exp(-np.maximum(np.sqrt(q) - 1, 0) * 16) * (1 - disc) * front * ss(-.3, .8, (p[..., :1] * X + p[..., 1:] * Y) @ sun) * glow * .35 * bright; o = o + lin(air) * halo[..., None]
    if ring:
        t = -(at @ axis) / np.where(np.abs(d @ axis) < 1e-4, 1e-4, d @ axis); hp = d * ((at @ axis) / np.where(np.abs(d @ axis) < 1e-4, 1e-4, d @ axis))[..., None] - at; k = (hp ** 2).sum(-1) ** .5 / r; far = np.linalg.norm(d * ((at @ axis) / np.where(np.abs(d @ axis) < 1e-4, 1e-4, d @ axis))[..., None], axis=-1); rr = np.stack([k * 9, k * 0 + 2, k * 0], -1); prof = np.clip(.62 + fbm(rr, 5, .7) * 1.4, .06, 1) * ss(ring[0], ring[0] + .05, k) * ss(ring[1], ring[1] - .08, k) * (1 - .92 * np.exp(-((k - (ring[0] + ring[1]) / 2 - .12) / .022) ** 2)); behind = (far > 1) & (q < 1); sh = hp / r; along = sh @ sun; perp = np.linalg.norm(sh - along[..., None] * sun, axis=-1); shade = 1 - .94 * ss(1.02, .97, perp) * (along < 0); a = prof * .82 * front * (((d @ axis) * (at @ axis)) > 0) * ~behind; o = o * (1 - a * .55)[..., None] + (P[2] * .55 + P[1] * .35) * (a * shade * bright * .7)[..., None]
    im[ix] = o; return im
def clouds(im, seed, cover, light, dark, scale=1., thick=1., glow=None, top=.95, detail=6):
    """a layer of cloud over the whole sky. light: the side towards the light, dark: its belly"""
    w, h = W // 3, H // 3
    def f(d):
        y = np.maximum(d[..., 1], .001); q = d[..., [0, 2]] / (y + .11)[..., None] * scale; p = np.stack([q[..., 0], q[..., 1] * 1.25, np.full_like(y, seed)], -1); wv = fbm(p * .7 + 9, 3); a = fbm(p + wv[..., None] * .9, detail); b = fbm(p * 1.02 + .10 + wv[..., None] * .9, 4); k = ss(cover, cover + .34, a) * ss(.0, .06, d[..., 1]) * ss(1.2, top, d[..., 1]); s = np.clip(.5 + (a - b) * 2.4, 0, 1) * (1 - .5 * k); return np.stack([np.clip(k * thick, 0, 1), s], -1)
    m = up(np.concatenate([f(dirs(w, h, slice(i * h // 6, (i + 1) * h // 6))) for i in range(6)]).astype(F), 3); k, s = np.clip(m[..., :1], 0, 1), np.clip(m[..., 1:], 0, 1); c = lin(dark) + (lin(light) - lin(dark)) * s
    if glow is not None: c = c + glow(dirs())
    return im * (1 - k * .93) + c * k
def aurora(im, power, seed=0.):
    w, h = W // 4, H // 4
    def f(d):
        y = np.maximum(d[..., 1], .02); o = np.zeros(d.shape, F); N = 44
        for i in range(N):
            k = i / (N - 1); q = d[..., [0, 2]] / y[..., None] * (.55 + k * .95); p = np.stack([q[..., 0] * .13, q[..., 1] * .13, np.full_like(y, 1.7 + seed)], -1); wx = gn(p * 1.4 + 3) * 1.5 + gn(p * 3.3) * .7 + gn(p * 8.1 + 1) * .20; v = p[..., 1] * 1.05 + wx + p[..., 0] * .35; b = np.abs((v * .85 + .5) % 1 - .5) / .85; fold = np.exp(-(b / .017) ** 2) * 1.5 + .13 * np.exp(-(b / .085) ** 2); env = ss(-.18, .22, gn(p * 1.1 + 11)); ray = .5 + 1.25 * np.maximum(gn(np.stack([q[..., 0] * 3.2 + wx * 9, q[..., 1] * .5, np.full_like(y, 4.)], -1)) + .22, 0); c = np.array([.05, .95, .42], F) * (1 - ss(.12, .55, k)) + np.array([.04, .50, .62], F) * ss(.12, .5, k) * (1 - ss(.45, .95, k)) + np.array([.62, .10, .50], F) * ss(.42, .95, k); o += (fold * env * ray * np.exp(-k * 2.5) * (.2 + .8 * ss(0, .1, k)))[..., None] * c
        return o / N * (ss(.015, .16, d[..., 1]) * ss(1.25, .5, d[..., 1]))[..., None]
    return im + up(np.concatenate([f(dirs(w, h, slice(i * h // 8, (i + 1) * h // 8))) for i in range(8)]).astype(F), 4).clip(0) * power
def earth(im, sun, pc=(-.12, -1., -.62), R=.905):
    sun, pc = unit(sun), unit(pc)
    def f(args):
        d, c = args; b = d @ pc; perp2 = 1 - b * b; disc = R * R - perp2; hit = (b > 0) & (disc > 0); perp = np.sqrt(np.maximum(perp2, 0)); e = d - pc * b[..., None]; e /= np.maximum(np.linalg.norm(e, axis=-1, keepdims=True), 1e-5); sl = np.maximum(e @ unit(sun - pc * (sun @ pc)), 0); near = sl ** 22
        x = np.where(b > 0, np.maximum(perp - R, 0), 9.); c = c * (1 - np.exp(-x * 90) * .8)[..., None] + np.array([.10, .36, 1.]) * (np.exp(-x * 95) * (.16 + 1.5 * sl ** 3))[..., None] + np.array([1., .45, .16]) * (np.exp(-x * 150) * near * 2.4)[..., None]
        sd = d @ sun; c = c + np.array([1., .86, .68]) * (ss(.99953, .9998, sd) * 60 + np.maximum(sd, 0) ** 1400 * 3 + np.maximum(sd, 0) ** 120 * .10)[..., None]
        if hit.any():
            D = d[hit]; n = (D * (b[hit] - np.sqrt(disc[hit]))[:, None] - pc) / R; mu = np.maximum(-(n * D).sum(-1), 0); q = n * 2.6 + [3.1, 1.2, 5.]; wv = fbm(q * 1.3, 4); h = fbm(q + wv[:, None] * .5, 8); land = ss(.0, .035, h); cl = fbm(q * [2.2, 2.2, 2.2] + fbm(q * 2 + 4, 4)[:, None] * 1.3, 8); cl = ss(.05, .42, cl); cls = ss(.05, .42, fbm((q + sun * .015) * 2.2 + fbm(q * 2 + 4, 3)[:, None] * 1.3, 5)); nl = n @ sun; day = ss(-.10, .22, nl) * (.12 + np.maximum(nl, 0)); mt = fbm(q * 9, 5, ridge=True)
            alb = np.array([.006, .020, .052]) * (1 - land)[:, None] + (np.array([.055, .050, .034]) + np.array([.07, .045, .02]) * np.clip(mt, 0, 1)[:, None]) * land[:, None]; g = alb * (day * (1 - .6 * cls))[:, None] * 3.2 + np.array([.004, .008, .018]); g = g + (np.array([.80, .84, .92]) - g) * (cl * day)[:, None] * .95 + np.array([.010, .014, .024]) * cl[:, None]
            hv = unit(sun) - D; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); g += np.array([1., .62, .34]) * (np.maximum((n * hv).sum(-1), 0) ** 180 * (1 - land) * (1 - cl) * 1.6)[:, None]
            den = ss(.02, .34, fbm(q * 3.2 + 8, 5)) * land * ss(.32, .02, h); road = ss(.035, .0, np.abs(gn(q * 13))) + ss(.03, 0, np.abs(gn(q * 27 + 3))) * .7; sp = np.maximum(gn(q * 190) - .20, 0) * 6 + np.maximum(gn(q * 90 + 2) - .24, 0) * 5; core = ss(.30, .55, fbm(q * 9 + 1, 4) + den * .25); g += np.array([1., .58, .24]) * ((sp * den ** 1.3 * (.35 + road * 1.2) + core * den * .9) * ss(.04, -.12, nl) * (1 - cl * .82) * 1.15)[:, None]
            g = g * (1 - (1 - mu) ** 4 * .7)[:, None] + np.array([.09, .32, 1.]) * ((1 - mu) ** 5 * (.05 + 1.3 * sl[hit] ** 3) * .55)[:, None] + np.array([1., .42, .14]) * ((1 - mu) ** 9 * near[hit] * 2.2)[:, None]; c[hit] = g
        return c
    n = 24; return np.concatenate([f((dirs(W, H, slice(i * H // n, (i + 1) * H // n)), im[i * H // n:(i + 1) * H // n].astype(np.float64))) for i in range(n)]).astype(F)
def towns(d, col, k=9., p=.05): return np.array(col, F) * (np.exp(-np.maximum(d[..., 1], 0) * k) * p)[..., None]

def port():
    S = (-.62, .42, .55); im = rows(lambda d: base(d, '#04091a', '#0d2144', '#3a3f5c', '#0a0c14', .26) * .8 + towns(d, (1., .52, .28), 11, .085)); im += stars(1, 26000, .5) * ss(.05, .5, dirs()[..., 1:2]); im = planet(im, (.30, .235, -1), .165, (.42, .88, .30), S, ('#7a4a36', '#c99a78', '#f0dcc4'), .85, ring=(1.35, 2.2), air='#ffc49a', glow=.10); im = planet(im, (-.75, .42, .62), .034, (.1, 1, .1), S, ('#5a6068', '#8f959c', '#c8ccd0'), .55, gas=False, glow=.03)
    return clouds(im, 2.2, .10, '#39405e', '#141a2e', .62, .80, lambda d: towns(d, (1., .48, .24), 4.5, .055))
def avenue():
    S = (.5, .42, .35); im = rows(lambda d: base(d, '#070b1e', '#182650', '#584664', '#0c0b14', .30) * .75 + towns(d, (1., .42, .24), 9, .14)); im += stars(2, 16000, .35) * ss(.2, .6, dirs()[..., 1:2]); im = planet(im, (-.10, .36, -1), .15, (-.4, .9, .25), S, ('#5b4a6e', '#a58ab0', '#ecd2cc'), .75, ring=(1.4, 2.05), air='#ffb4a4', glow=.12, seed=4.); return clouds(im, 5.1, .02, '#6a4a60', '#201c36', .55, .85, lambda d: towns(d, (1., .40, .22), 4, .10))
def yard():
    S = (-.72, .10, -.62); im = rows(lambda d: base(d, '#061432', '#1f4c7c', '#d59a78', '#0c1118', .34) * .75 + np.array([1., .42, .16], F) * (np.maximum(d @ unit(S), 0) ** 7 * np.exp(-np.maximum(d[..., 1], 0) * 6) * .75)[..., None]); im += stars(3, 9000, .2) * ss(.45, .8, dirs()[..., 1:2]); im = planet(im, (-.62, .42, -1), .115, (.3, .9, .2), S, ('#4f7484', '#93b4bc', '#e6e2d6'), .50, air='#bfe0ff', glow=.10, seed=7.); return clouds(im, 8.3, .04, '#e08a5c', '#3a3c5a', .50, .82)
def mars():   # a clear afternoon over the red desert: deep blue above, dust and gold along the horizon
    S = unit((-.80, .44, .36)); sky = lambda d: base(d, '#1d3a68', '#7898c4', '#f3c79c', '#7a4326', .40) * .80 + np.array([1., .60, .36], F) * (np.exp(-np.maximum(d[..., 1], 0) * 13) * .14)[..., None]; q = rows(sky)
    im = planet(q.copy(), (.36, .30, -1), .20, (-.30, .92, .24), S, ('#8e7466', '#c9ae9a', '#efe2d2'), .80, gas=False, air='#cfdcff', glow=.05, seed=6., veil=.97); im = planet(im, (-.34, .50, -1), .036, (.1, 1, .1), S, ('#8f9298', '#c4c4c2', '#e8e4dc'), .75, gas=False, glow=.02, veil=.98, seed=2.)
    k = .22 + .60 * ss(.42, .04, dirs()[..., 1:2]); im = im * (1 - k) + np.maximum(q, im * .5) * k   # daylight in front of the moons
    im = im + rows(lambda d: np.array([1., .82, .60], F) * (np.maximum(d @ S, 0) ** 6 * .20 + np.maximum(d @ S, 0) ** 80 * .6)[..., None]); return clouds(im, 4.4, .16, '#fff0e0', '#d8bca8', .40, .50)
def orbit():
    S = (.30, .155, -1); b = unit((.5, .75, .45)); im = up(np.concatenate([(lambda d: (np.array([.30, .24, .22]) * (np.exp(-(d @ b) ** 2 * 20) * np.clip(.42 + fbm(d * 3.1 + 2, 7), 0, 1) ** 2 * (1 - .85 * ss(.05, .35, fbm(d * 4.4 + 9, 6, ridge=True) * np.exp(-(d @ b) ** 2 * 60))))[..., None] * .35 + .0006))(dirs(W // 2, H // 2, slice(i * H // 16, (i + 1) * H // 16))) for i in range(8)]).astype(F), 2); im += stars(6, 90000, .6) + stars(7, 260000, .28, b); return earth(im, S)
if __name__ == '__main__':
    import cv2
    for n in sys.argv[1:] or ['port', 'avenue', 'yard', 'mars', 'orbit']:
        t = time.time(); im = np.maximum(globals()[n](), 0).astype(F); np.save(f'{OUT}/sky-{n}.npy', im.astype(np.float16)); s = cv2.resize(im, (1024, 512), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(np.concatenate([s, s, s], 1), (0, 0), 14)[:, 1024:2048]; np.save(f'{OUT}/haze-{n}.npy', s.astype(np.float16)); a = np.clip(im[::-1] * 1.0, 0, None); a = np.clip(a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14), 0, 1) ** (1 / 2.2); cv2.imwrite(f'{OUT}/sky-{n}.jpg', cv2.resize((a * 255).astype(np.uint8)[..., ::-1], (1536, 768), interpolation=cv2.INTER_AREA)); print(n, f'{time.time() - t:.0f}s', flush=True)
