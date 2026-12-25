# python engrave.py <passes dir> <out dir> [pages]   turns the Blender passes into full-page three-ink prints
# <out dir>/web gets a lighter copy of each for the PDF on the website
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
H = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
BLACK, ORANGE, CREAM = '08090e', 'ff5c1a', 'fbe6c2'
# material number -> highlight, base, shade hatch
ON = {
    'black': {.1: ('fffaf0', 'fbe2b0', 'f4571a'), .25: ('ffcf9c', 'ff5c1a', '9c2404'), .7: ('fff2d0', 'ffab5e', 'c23a0a'), .85: ('ff7a3a', '30120a', '08090e'), 1.: ('fff6e0', 'fff1cf', 'fff1cf')},
    'orange': {.1: ('fffaf0', 'fbe6c2', 'e0480f'), .25: ('ffe6c4', 'ff9a55', 'b9300a'), .7: ('fff2d0', 'ffbf7e', 'c23a0a'), .85: ('ff6a26', '15100f', '08090e'), 1.: ('fffaf0', 'fff6e0', 'fff6e0')},
    'cream': {.1: ('fffdf6', 'fff3dc', 'ee6a30'), .25: ('ffd2a4', 'ff5c1a', 'a82a06'), .7: ('fff2d0', 'ffb066', 'c23a0a'), .85: ('ff6a26', '17100e', '08090e'), 1.: ('fffaf0', 'fff6e0', 'fff6e0')},
}
ALIAS = {.4: .25, .55: .85}
# page -> paper, where the light comes from (x, y from the top, in page widths), what the sky does, calm boxes for the words (x0, y0, x1, y1)
PAGES = {
    '1': ('black', (.52, .76), 'rays', [(0, 0, 1, .36), (0, 1.19, 1, 1.42)]),
    '2': ('orange', (.66, 1.03), 'rays', [(0, 0, 1, .56)]),
    '3': ('cream', (.5, .48), 'dots', [(0, 0, 1, .20), (0, .74, 1, 1.42)]),
    '4': ('black', (.5, .37), 'rays', [(0, 0, 1, .19), (0, .84, 1, 1.42)]),
    '5': ('orange', (.5, .68), 'rays', [(0, 0, 1, .24), (0, 1.07, 1, 1.42)]),
    '6': ('cream', (.78, .45), 'dots', [(0, 0, .60, 1.42)]),
    '7': ('black', (.56, .50), 'rays', [(0, .86, 1, 1.42)]),
    '8': ('orange', (.55, .55), 'dots', [(0, 1.0, 1, 1.42), (0, 0, 1, .15)]),
}


SINK = {'5': (.98, 1.10)}   # the drawing sinks into solid black between these heights, so words can stand on it


def one(a):
    P, O, n = a; L = lambda t: np.asarray(Image.open(f'{P}/{n}-{t}.png').convert('RGBA')).astype(np.float32) / 255
    m, i = L('norm'), L('id'); al = m[..., 3]; h, w = al.shape; s = np.asarray(Image.open(f'{P}/{n}-shade.png').convert('RGBa').resize((w, h), Image.BICUBIC)).astype(np.float32) / 255; k = w / 2126; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    paper, (fx, fy), sky, calm = PAGES[n]; pal = ON[paper]; rng = np.random.default_rng(int(n) + 5); aa = lambda c, g=5.: np.clip(c * g + .5, 0, 1)
    def noise(sg, amp=1.):   # soft random field, made small and enlarged
        q = max(1, int(sg / 3)); g = nd.gaussian_filter(rng.standard_normal((h // q + 3, w // q + 3)).astype(np.float32), sg / q); g = nd.zoom(g, q, order=1)[:h, :w]; return g / np.abs(g).max() * amp
    # ---------- sky ----------
    bg = {'black': H(BLACK), 'orange': H(ORANGE), 'cream': H(CREAM)}[paper]; img = np.broadcast_to(bg, (h, w, 3)).copy(); quiet = np.ones((h, w), np.float32); X, Y = x / w, y / w
    for x0, y0, x1, y1 in calm: d = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)); quiet = np.minimum(quiet, np.clip(d / .10, 0, 1))
    dx, dy = X - fx, Y - fy; R = np.hypot(dx, dy); T = np.arctan2(dy, dx); cloud = noise(210 * k) * .5 + noise(95 * k) * .35 + noise(40 * k) * .2
    p = 15 * k; u, v = (x + y) / p, (x - y) / p; dot = np.hypot(u - np.round(u), v - np.round(v)) * 1.42   # 0 in the middle of a dot
    tint = {'black': ('ff5c1a', .80), 'orange': ('d23a06', .72), 'cream': ('ff8a4c', .62)}[paper]; f = np.clip(cloud * 1.5 + .30 - np.abs(R - .52) * .42, 0, 1) * tint[1]
    if sky == 'rays':
        N = 150; ray = np.abs(((T / 2 / np.pi * N) + .5) % 1 - .5) * 2; long = np.where((np.floor(T / 2 / np.pi * N + .5) % 3) == 0, 1., .55); fade = np.clip((R - .06) / .1, 0, 1) * np.clip(1 - R / (.95 * long), 0, 1)
        wide = R * w * 2 * np.pi / N; g = np.clip((fade * .62 - ray) * wide * .5 + .5, 0, 1) * (fade > .02) * quiet; col = H({'black': 'ff5c1a', 'orange': 'ffd9a8', 'cream': 'ff5c1a'}[paper]); img = img * (1 - g[..., None]) + col * g[..., None]; f = f * .72
    g = aa(f * quiet - dot, 3.2 / max(k, .5)) * (f * quiet > .04); img = img * (1 - g[..., None]) + H(tint[0]) * g[..., None]
    cnt = 340; sx, sy, sr = rng.uniform(0, w, cnt), rng.uniform(0, h, cnt), (rng.pareto(2.4, cnt) * .9 + 1.3).clip(0, 6) * k; col = H({'black': 'fff1cf', 'orange': 'fff1cf', 'cream': '17100e'}[paper])
    for a_, b_, r in zip(sx, sy, sr):   # small stars, none among the words
        if quiet[int(b_), int(a_)] < .6: continue
        q = int(r + 2); ys, xs = slice(max(0, int(b_) - q), int(b_) + q + 1), slice(max(0, int(a_) - q), int(a_) + q + 1); g = np.clip(r + .5 - np.hypot(x[ys, xs] - a_, y[ys, xs] - b_), 0, 1)[..., None]; img[ys, xs] = img[ys, xs] * (1 - g) + col * g
    # ---------- the drawing, with slightly unsteady hand-cut edges ----------
    ddx, ddy = noise(16 * k, 2.6 * k), noise(16 * k, 2.6 * k); warp = lambda q, o=1: nd.map_coordinates(q, [y + ddy, x + ddx], order=o, mode='nearest')
    t0 = warp(nd.gaussian_filter(s[..., :3].mean(2) / np.maximum(s[..., 3], .02), .9 * k)); nz = [warp(m[..., c]) for c in range(3)]; mask = warp(al); sol = al > .5; hue = np.where(sol, i[..., 0], 0); hue = nd.map_coordinates(hue, [y + ddy, x + ddx], order=0, mode='nearest')
    for q, r in ALIAS.items(): hue = np.where(np.abs(hue - q) < .05, r, hue)
    key = np.round(i[..., :3] * 255); e = np.zeros((h, w), np.float32)
    for ax in (0, 1):
        d = np.abs(np.diff(key, axis=ax, append=np.take(key, [-1], ax))).max(2) > 6; e = np.maximum(e, d & sol)
        c = np.sqrt(sum(np.diff(m[..., q], axis=ax, append=np.take(m[..., q], [-1], ax)) ** 2 for q in range(3))); e = np.maximum(e, (c > .16) & sol)
    line = warp(np.clip(2.1 * k + .5 - nd.distance_transform_edt(e < .5), 0, 1).astype(np.float32)); edge = nd.distance_transform_edt(sol).astype(np.float32); out = warp(np.clip(4.6 * k * (1 + noise(40 * k, .5)) - edge + .5, 0, 1) * sol)
    thick = np.clip((nd.maximum_filter(edge, size=int(25 * k)) - 5.5 * k) / (4 * k), 0, 1); line, out = line * thick, out * thick   # hair-thin things stay whole, without an outline
    v = t0[sol & (np.abs(i[..., 0] - 1.) > .04)]; lo, hi = np.percentile(v, [3, 97]); t = np.clip((t0 - lo) / (hi - lo), 0, 1); t = np.clip(t + noise(4 * k, .05) + noise(60 * k, .05), 0, 1)
    if n in SINK: t = t * np.clip((SINK[n][1] - Y) / (SINK[n][1] - SINK[n][0]), 0, 1) ** 1.2
    if n == '7': t = np.where(np.abs(hue - .25) < .06, np.minimum(t, .85), t)   # the target faces the light; keep its orange
    bend = ((nz[0] - .5) * 52 + (nz[1] - .5) * 34) * k; ln = lambda ang, p, b=1: np.abs(((x * np.cos(ang) + y * np.sin(ang) + bend * b) / (p * k)) % 1 - .5) * 2; pp = lambda p: (lambda u, q: np.hypot(u - np.round(u), q - np.round(q)) * 2)((x + y) / (p * k), (x - y) / (p * k))
    A, B, D = ln(.95, 10.5), ln(-.75, 10.5, -1), pp(12.5); hatch = np.maximum(aa(np.clip((.60 - t) * 2.1, 0, 1.05) - A), aa(np.clip((.28 - t) * 2.6, 0, 1) - B)); stip = aa(np.clip((.80 - t) * 1.5, 0, .62) - D) * (t > .38); deep = aa(np.clip((.20 - t) * 3.2, 0, .9) - A) * (t < .2); lite = np.maximum(aa(np.clip((t - .86) * 7, 0, 1.2) - ln(.95, 9)), aa(t - .955, 20))
    ink = H(BLACK); draw = np.zeros((h, w, 3), np.float32); draw[:] = ink
    for q, (a_, b_, c_) in pal.items():
        r = np.abs(hue - q) < .06
        if not r.any(): continue
        z = np.broadcast_to(H(b_), (h, w, 3)).copy()
        lay = ((aa(np.clip((1.02 - nz[2]) * 1.9, 0, .72) * (nz[2] > .52) - pp(12)), H('ff8a42')),) if q == 1. else ((aa(np.clip((t - .40) * 1.15, 0, .62) - pp(10.5)), H(a_)),) if q == .85 else ((lite, H(a_)), (np.maximum(hatch, stip * (1 if q == .1 else .8)), H(c_)), (deep, ink))
        for g, col in lay: g = np.asarray(g, np.float32)[..., None]; z = z * (1 - g) + col * g
        draw[r] = z[r]
    g = np.maximum(line, out)[..., None]; draw = draw * (1 - g) + ink * g
    if paper == 'black': rim = warp(np.clip(2.2 * k - np.abs(edge - 5.6 * k) + .5, 0, 1).astype(np.float32) * sol) * (np.abs(hue - .85) < .06); draw = draw * (1 - rim[..., None]) + H('ff5c1a') * rim[..., None]   # dark things on black get a thin lit edge
    a_ = np.clip((mask - .5) * 3 + .5, 0, 1)[..., None]; img = img * (1 - a_) + draw * a_
    # ---------- ink on paper ----------
    sp = nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 1.2 * max(k, .6)); hit = sp > np.percentile(sp, 99.80); img[hit] = img[hit] * .55 + bg * .45; img += (nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), .7) * 7 + noise(120 * k, 5))[..., None]
    Image.fromarray(img.clip(0, 255).astype('uint8')).save(f'{O}/{n}.jpg', quality=84, subsampling=0, dpi=(257, 257)); os.makedirs(f'{O}/web', exist_ok=True); Image.open(f'{O}/{n}.jpg').resize((1560, round(1560 * h / w)), Image.LANCZOS).save(f'{O}/web/{n}.jpg', quality=78); return n, w, h, os.path.getsize(f'{O}/{n}.jpg') // 1024


if __name__ == '__main__':
    P, O, *N = sys.argv[1:]; os.makedirs(O, exist_ok=True); N = N or [q for q in PAGES if os.path.exists(f'{P}/{q}-id.png')]
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(one, [(P, O, q) for q in N]): print(*r, flush=True)
