# Sculpts the mountains: shape, water erosion, sunlight and shade. Writes public/w/<name>-h.webp (height) and -m.avif / -n.avif.
# python bake/terrain.py [name ...]
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates as sample, zoom

N = 1024
OUT = 'public/w/'

def grad_noise(n, cells, seed):
    """Smooth gradient noise, n x n, `cells` features across."""
    r = np.random.default_rng(seed)
    g = r.uniform(0, 2 * np.pi, (cells + 2, cells + 2)); gx, gy = np.cos(g), np.sin(g)
    p = np.linspace(0, cells, n, endpoint=False); i = p.astype(int); f = p - i
    X, Y = np.meshgrid(f, f); I, J = np.meshgrid(i, i)
    d = lambda a, b: gx[J + b, I + a] * (X - a) + gy[J + b, I + a] * (Y - b)
    u, v = [t * t * t * (t * (t * 6 - 15) + 10) for t in (X, Y)]
    return ((d(0, 0) * (1 - u) + d(1, 0) * u) * (1 - v) + (d(0, 1) * (1 - u) + d(1, 1) * u) * v).astype(np.float32) * 1.5

def fbm(n, cells, octs, seed, gain=.5, ridge=False):
    o = np.zeros((n, n), np.float32); a = 1; t = 0
    for k in range(octs):
        x = grad_noise(n, cells * 2 ** k, seed + k * 17)
        o += a * ((1 - np.abs(x) * 1.7) if ridge else x); t += a; a *= gain
    return o / t

def erode(h, cell, drops=26000, rounds=14, steps=60, seed=1, k_e=.32, k_d=.22, cap=5., inertia=.06, soft=.8):
    """Rain: many drops at once run downhill, cutting where fast and dropping sand where slow."""
    n = h.shape[0]; r = np.random.default_rng(seed); flow = np.zeros_like(h); h = h.copy() / cell
    for _ in range(rounds):
        x, y = r.uniform(2, n - 3, (2, drops)); dx = np.zeros(drops); dy = dx.copy(); v = np.ones(drops); w = np.ones(drops); s = np.zeros(drops)
        for _ in range(steps):
            i, j = x.astype(int), y.astype(int); u, t = x - i, y - j
            a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
            gx = (b - a) * (1 - t) + (d - c) * t; gy = (c - a) * (1 - u) + (d - b) * u
            z = a * (1 - u) * (1 - t) + b * u * (1 - t) + c * (1 - u) * t + d * u * t
            dx = dx * inertia - gx * (1 - inertia); dy = dy * inertia - gy * (1 - inertia); L = np.hypot(dx, dy) + 1e-6; dx /= L; dy /= L
            X, Y = np.clip(x + dx, 2, n - 3), np.clip(y + dy, 2, n - 3)
            z2 = sample(h, [Y, X], order=1); dz = z2 - z
            room = np.maximum(-dz, .01) * v * w * cap
            up = dz > 0
            dep = np.where(up, np.minimum(dz, s), np.where(s > room, (s - room) * k_d, 0))
            cut = np.where(~up & (s <= room), np.minimum((room - s) * k_e, -dz * .9), 0)
            q = (dep - cut)
            for ii, jj, ww in ((i, j, (1 - u) * (1 - t)), (i + 1, j, u * (1 - t)), (i, j + 1, (1 - u) * t), (i + 1, j + 1, u * t)):
                np.add.at(h, (jj, ii), q * ww * .34); np.add.at(flow, (jj, ii), w * ww)
            s += cut - dep; v = np.sqrt(np.maximum(v * v - dz * 4, .05)).clip(0, 6); w *= .985; x, y = X, Y
        h = h * (1 - .12 * soft) + blur(h, .8) * .12 * soft
    return (h * cell).astype(np.float32), np.log1p(flow)

def sunlight(h, cell, az, el, soft=.05):
    """How much of the sun each point sees, 0-1, with soft edges. az: direction the sun is in (x, z)."""
    n = h.shape[0]; ax, az_ = np.array(az) / np.hypot(*az); H = zoom(h, .5, order=1); m = H.shape[0]; c = cell * 2
    J, I = np.mgrid[0:m, 0:m].astype(np.float32); worst = np.full_like(H, -9.)
    t = 1.5
    while t < m * .8:
        z = sample(H, [J + az_ * t, I + ax * t], order=1, mode='constant', cval=-1e3); worst = np.maximum(worst, (z - H) / (t * c)); t *= 1.045; t += .4
    s = np.clip((np.tan(el) - worst) / soft + .5, 0, 1); return blur(zoom(s, n / m, order=1)[:n, :n], .8)

def shade(h, cell):
    """Open sky each point sees, from 12 directions."""
    H = zoom(h, .5, order=1); m = H.shape[0]; J, I = np.mgrid[0:m, 0:m].astype(np.float32); o = np.zeros_like(H)
    for k in range(12):
        a = k * np.pi / 6; w = np.zeros_like(H)
        for t in (1.5, 3, 6, 11, 20, 36, 60): w = np.maximum(w, (sample(H, [J + np.sin(a) * t, I + np.cos(a) * t], order=1, mode='nearest') - H) / (t * cell * 2))
        o += 1 - np.sin(np.arctan(w))
    return zoom(o / 12, h.shape[0] / m, order=1)[:h.shape[0], :h.shape[0]]

def grid(size):
    p = (np.arange(N) / (N - 1) - .5) * size; return np.meshgrid(p, p)   # X right, Z down the image

def fuji():
    size = 220.; X, Z = grid(size); wob = fbm(N, 5, 4, 3) * 5
    r = np.hypot(X + wob * .5, (Z + fbm(N, 5, 4, 9) * 2.5)); th = np.arctan2(Z, X)
    H = 40.
    prof = H * 1.13 * np.exp(-r / 25.) - .35 + 2.2 * np.exp(-(r / 60) ** 2)
    rim = H * (.955 + .012 * np.cos(th * 2 + .6) + .012 * np.cos(th * 5 + 2)); top = np.minimum(prof, rim)
    top -= np.clip(1 - r / 3.0, 0, 1) ** 1 * 2.2
    # ribs run straight down from the crater
    ang = th / (2 * np.pi) * N; cut = np.zeros_like(top)
    for c, a, s in ((26, 1., 4), (58, .55, 5), (120, .3, 6)):
        n1 = grad_noise(N, c, s); cut += a * np.abs(sample(n1, [np.clip(r * 1.1 + 40, 0, N - 1), ang % (N - 1)], order=1, mode='wrap'))
    mid = np.clip((r - 2.5) / 8, 0, 1) * np.exp(-r / 42)
    h = top - (cut - .35) * 2.6 * mid + fbm(N, 6, 6, 21) * (1.2 + 3.2 * np.clip((r - 34) / 40, 0, 1)) + np.clip((r - 60) / 50, 0, 1) * fbm(N, 7, 6, 77, ridge=True) * 5
    h, f = erode(h, size / N, rounds=12, seed=5, k_e=.22, cap=3.4)
    return dict(h=h, flow=f, size=size, sun=((.93, .30), .27))

def pyramid(X, Z, x, z, H, k, sides, turn, sharp=1.):
    a = np.arctan2(Z - z, X - x) + turn; r = np.hypot(X - x, Z - z); s = 2 * np.pi / sides
    m = np.cos(((a % s) - s / 2)); return H - k * r * (sharp * m + (1 - sharp))   # sharp ridges at the corners

def everest():
    size = 240.; X, Z = grid(size)
    wx, wz = X + fbm(N, 4, 5, 2) * 13, Z + fbm(N, 4, 5, 31) * 13
    P = lambda *a: pyramid(wx, wz, *a)
    pk = [P(0, -34, 62, 1.62, 3, .35, .95), P(37, -44, 51, 1.5, 4, .2, .8), P(24, -18, 42, 1.75, 4, .9, .7), P(44, -12, 39, 1.6, 4, .5, .7), P(-40, -50, 41, 1.35, 4, .1, .8), P(-62, -24, 33, 1.3, 4, .7, .7), P(76, -46, 40, 1.4, 4, .3, .8), P(84, 4, 29, 1.2, 4, .6, .7), P(-86, -70, 39, 1.2, 4, .4, .7), P(-90, 12, 27, 1.1, 4, .2, .7)]
    h = np.full_like(X, 3.); k = 2.2
    for p in pk: h = np.logaddexp(h / k, p / k) * k
    up = np.clip(h / 40, 0, 1); rid = fbm(N, 7, 7, 13, .52, True)
    h = h + (rid - .62) * (10 + 9 * up) + fbm(N, 20, 5, 55) * 1.8
    # valley kept open towards the viewer, with a snow ridge to stand on
    val = np.clip((Z - 6) / 40, 0, 1) ** 1.2; h = h * (1 - .72 * val * np.exp(-(X / 60) ** 2))
    h, f = erode(h, size / N, rounds=18, seed=8, k_e=.4, cap=5.5)
    rx = (X - 1.5 - 3.5 * np.sin(Z * .055)); ridge = 13 - np.abs(rx) * (.32 + .1 * np.sin(Z * .2)) - np.clip(-(Z - 38), 0, 99) * .30 + fbm(N, 26, 4, 91) * .5
    m = np.clip((Z - 24) / 20, 0, 1); h = np.where(ridge > h, h * (1 - m) + ridge * m, h); h = h * .8 + blur(h, 1.6) * .2
    return dict(h=h, flow=f, size=size, sun=((-.92, .15), .34))

def iceland():
    size = 200.; X, Z = grid(size); wx, wz = X + fbm(N, 6, 5, 4) * 5, Z + fbm(N, 6, 5, 40) * 5
    # Kirkjufell: a steep church-spire hill with level bands of rock
    w2 = fbm(N, 9, 6, 66) * 7; x, z = wx + w2, (wz + 30 + w2); r = np.sqrt((x / 1.0) ** 2 + (z / 1.9) ** 2); lean = 1.08 - .17 * np.tanh(x / 5)
    k = 30 * np.exp(-(r * lean / 11.) ** 1.12) + 5.5 * np.exp(-((x - 9) ** 2 / 60 + z ** 2 / 200)) 
    kk = k + fbm(N, 7, 5, 15) * 5; band = (np.floor(kk / 2.6) + np.clip((kk / 2.6 % 1) * 2.4 - .8, 0, 1)) * 2.6 - (kk - k); k = np.where(k > 1.2, k * .62 + band * .38, k) + (fbm(N, 18, 6, 19, .55, True) - .6) * np.clip(k / 5, 0, 1) * 3.4
    far = np.clip((-Z - 44) / 34, 0, 1); rng = far * (6 + 22 * np.clip(fbm(N, 5, 7, 12, .5, True) - .28, 0, 1) ** 1.25 * 1.5) * (1 - .55 * np.exp(-(X / 38) ** 2))
    side = np.clip((np.abs(X) - 46) / 40, 0, 1) * np.clip((22 - Z) / 40, 0, 1) * (3 + 16 * np.clip(fbm(N, 6, 6, 70, .5, True) - .3, 0, 1))
    h = np.maximum(np.maximum(k, rng), side) + fbm(N, 14, 5, 8) * .8 - .7
    h, f = erode(h, size / N, rounds=11, seed=3, k_e=.34, cap=4.5, soft=.4)
    return dict(h=h, flow=f, size=size, sun=((.55, .7), .5))

def summit():
    size = 90.; X, Z = grid(size)
    r = np.hypot(X * .8, Z - 6); lip = 7.5 * np.exp(-(r / 13) ** 2.2) + 2.4 * np.exp(-((X + 17) ** 2 + (Z - 2) ** 2) / 46) * 2 + 2.6 * np.exp(-((X - 19) ** 2 + (Z - 8) ** 2) / 60) * 2
    rough = fbm(N, 9, 7, 5, .55, True) - .6
    h = lip - 5 + rough * (2.2 + 2.2 * np.clip(r / 14, 0, 1)); flat = np.exp(-((X / 4.2) ** 2 + ((Z - 6) / 3.6) ** 2)); h = h * (1 - flat) + (2.35 + rough * .35) * flat
    h, f = erode(h, size / N, rounds=7, seed=2, k_e=.3, cap=4.)
    return dict(h=h, flow=f, size=size, sun=((.12, -1), .16))

def bake(name):
    d = globals()[name](); h, size = d['h'], d['size']; cell = size / N
    gz, gx = np.gradient(h, cell); L = np.sqrt(gx ** 2 + gz ** 2 + 1); nx, ny, nz = -gx / L, 1 / L, -gz / L
    lo, hi = float(h.min()), float(h.max())
    f = d['flow']; f = np.clip((f - np.percentile(f, 20)) / (np.percentile(f, 99.6) - np.percentile(f, 20)), 0, 1)
    s = sunlight(h, cell, *d['sun']); a = np.clip(shade(h, cell), 0, 1) ** 1.3
    u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
    q = zoom(np.pad(h, ((0, 1), (0, 1)), 'edge'), 513 / 1025, order=1)[:513, :513]; q = ((q - lo) / (hi - lo) * 65535).clip(0, 65535).astype(np.uint16)
    Image.fromarray(np.dstack([q >> 8, q & 255, np.zeros_like(q)]).astype(np.uint8)).save(f'{OUT}{name}-h.webp', lossless=True, quality=100, method=6)
    Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(nz * .5 + .5), u8(f)])).save(f'{OUT}{name}-n.avif', quality=74, subsampling='4:4:4', speed=4)
    Image.fromarray(np.dstack([u8(s), u8(a), u8(blur(f, 2))])).save(f'{OUT}{name}-m.avif', quality=62, subsampling='4:4:4', speed=4)
    # quick look: lit from the sun, seen from above
    ax, az = np.array(d['sun'][0]) / np.hypot(*d['sun'][0]); e = d['sun'][1] + .25
    lit = np.clip(nx * ax * np.cos(e) + nz * az * np.cos(e) + ny * np.sin(e), 0, 1) * (.25 + .75 * s) + a * .3
    Image.fromarray(u8(lit * .8)).resize((640, 640)).save(f'bake/{name}.jpg')
    return f'{name}: size {size}, low {lo:.4f}, high {hi:.4f}'

if __name__ == '__main__':
    names = sys.argv[1:] or ['fuji', 'everest', 'iceland', 'summit']
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(bake, names): print(r, flush=True)
