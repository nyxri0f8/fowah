"""renders -> small files for the site. python pack.py port avenue ...
name.json (shapes, camera points), name-<face>.avif at two sizes, name-env.avif (what the robot reflects, six levels of softness)"""
import numpy as np, cv2, json, os, sys, io
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); T = H + '/out/'; W = os.path.join(H, '..', 'public', 'w') + '/'
K, M = 40., 12.; enc = lambda a: np.log2(1 + np.clip(a, 0, M) * K) / np.log2(1 + M * K)   # keeps lamps bright and shadows smooth in 8 bits
FACE = {'px': ((1, 0, 0), (0, 1, 0)), 'nx': ((-1, 0, 0), (0, 1, 0)), 'py': ((0, 1, 0), (0, 0, -1)), 'ny': ((0, -1, 0), (0, 0, 1)), 'pz': ((0, 0, 1), (0, 1, 0)), 'nz': ((0, 0, -1), (0, 1, 0))}
def save(a, f, q):   # top row first
    im = Image.fromarray((enc(a) * 255 + .5).astype(np.uint8)); im.save(f, quality=q, speed=5, subsampling='4:2:0'); return os.path.getsize(f)
def lens(a, k):   # out of focus, the way a camera close to its subject sees a room
    r = max(1, round(a.shape[0] * .0075 * k)); y, x = np.mgrid[-r:r + 1, -r:r + 1]; d = (x * x + y * y <= r * r + r * .5).astype(np.float32); return cv2.filter2D(a, -1, d / d.sum(), borderType=cv2.BORDER_REPLICATE)
def env(n, wide):
    w, h = 256, 128; u = (np.arange(w) + .5) / w; v = (np.arange(h) + .5) / h; ph = u * 2 * np.pi; th = (.5 - v) * np.pi; d = np.stack([np.cos(ph)[None] * np.cos(th)[:, None], np.repeat(np.sin(th)[:, None], w, 1), np.sin(ph)[None] * np.cos(th)[:, None]], -1); o = np.zeros((h, w, 3), np.float32)
    for f, (F, U) in FACE.items():
        a = np.load(T + f'{n}-env-{f}.npy').astype(np.float32); F, U = np.array(F, float), np.array(U, float); R = np.cross(F, U); z = d @ F; m = z >= np.abs(d).max(-1) - 1e-6; x = (d @ R)[m] / z[m] / wide; y = (d @ U)[m] / z[m] / wide; s = a.shape[0]; o[m] = cv2.remap(a[::1], ((x * .5 + .5) * s - .5).astype(np.float32)[None], ((.5 - y * .5) * s - .5).astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0]
    sm = cv2.resize(o, (64, 32), interpolation=cv2.INTER_AREA); uu = (np.arange(64) + .5) / 64 * 2 * np.pi; tt = (.5 - (np.arange(32) + .5) / 32) * np.pi; ds = np.stack([np.cos(uu)[None] * np.cos(tt)[:, None], np.repeat(np.sin(tt)[:, None], 64, 1), np.sin(uu)[None] * np.cos(tt)[:, None]], -1).reshape(-1, 3); wt = np.repeat(np.cos(tt), 64); L = [o]
    for p in (220, 60, 16, 4, 1):   # softer and softer; the last is plain light from all around
        c = np.maximum(ds @ ds.T, 0) ** p * wt; c = (c @ sm.reshape(-1, 3)) / c.sum(1, keepdims=True); L.append(cv2.resize(np.concatenate([c.reshape(32, 64, 3)] * 3, 1).astype(np.float32), (w * 3, h), interpolation=cv2.INTER_CUBIC)[:, w:2 * w])
    Image.fromarray((enc(np.concatenate(L)) * 255 + .5).astype(np.uint8)).save(W + f'{n}-env.avif', quality=80, speed=4, subsampling='4:4:4')
for n in sys.argv[1:]:
    j = json.load(open(T + n + '.json')); tot = 0; A = len(j['anchors'])
    for i in range(A):
        for f in FACE:
            p = T + (f'{n}-{f}.npy' if A == 1 else f'{n}{i}-{f}.npy')
            if not os.path.exists(p): print('missing', p); continue
            a = np.load(p).astype(np.float32); a = lens(a, j['blur']) if j.get('blur') and f != 'ny' else a; tag = f'{n}-{f}' if A == 1 else f'{n}{i}-{f}'; tot += save(a, W + tag + '.avif', 80); save(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), W + tag + '-s.avif', 76); j.setdefault('size', {})[f] = a.shape[0]
    env(n, j['wide']); json.dump(j, open(W + n + '.json', 'w'), separators=(',', ':')); print(n, f'{tot / 1024:.0f} KB', 'json', os.path.getsize(W + n + '.json') // 1024, 'KB')
