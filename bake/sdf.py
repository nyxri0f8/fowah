"""Hard shapes from distance functions: build, mesh, thin out in Blender, then light and pack for the site."""
import numpy as np, os, json, subprocess, tempfile, sys
from concurrent.futures import ProcessPoolExecutor
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'public', 'w'); BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
L = lambda *v: np.sqrt(sum(a * a for a in v)); mx = np.maximum; mn = np.minimum
def ell(p, c, r):
    q = [(p[i] - c[i]) for i in range(3)]; a = L(*[q[i] / r[i] for i in range(3)]); b = L(*[q[i] / r[i] ** 2 for i in range(3)]); return a * (a - 1) / mx(b, 1e-6)
def box(p, c, b, r=0.):
    q = [np.abs(p[i] - c[i]) - b[i] + r for i in range(3)]; return L(*[mx(a, 0) for a in q]) + mn(mx(q[0], mx(q[1], q[2])), 0) - r
def cone(p, a, b, r1, r2):   # a rod with round ends
    a, b = np.array(a, float), np.array(b, float); d = b - a; h = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / d.dot(d), 0, 1); return L(*[p[i] - a[i] - d[i] * h for i in range(3)]) - (r1 + (r2 - r1) * h)
def cyl(p, c, ax, r, h, e=0.):
    o = [i for i in range(3) if i != ax]; a = L(p[o[0]] - c[o[0]], p[o[1]] - c[o[1]]) - r + e; b = np.abs(p[ax] - c[ax]) - h + e; return mn(mx(a, b), 0) + L(mx(a, 0), mx(b, 0)) - e
def tube(p, c, ax, r, w, h, e=0.):
    o = [i for i in range(3) if i != ax]; a = np.abs(L(p[o[0]] - c[o[0]], p[o[1]] - c[o[1]]) - r) - w + e; b = np.abs(p[ax] - c[ax]) - h + e; return mn(mx(a, b), 0) + L(mx(a, 0), mx(b, 0)) - e
def hexa(x, y): x = np.abs(x); y = np.abs(y); return mx(x * .8660254 + y * .5, y)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smx(a, b, k): return -su(-a, -b, k)
def cut(d, *planes, k=.006):   # keep what is inside every plane (negative side), with a small bevel
    for q in planes: d = smx(d, q, k)
    return d
def groove(d, plane, w, depth): return mx(d, mn(w - np.abs(plane), d + depth))   # a thin line scored into the surface
def groove(d, plane, w, depth): return mx(d, -mx(np.abs(plane) - w, -(d + depth)))

def _mesh(job):
    mod, model, i = job; sys.path.insert(0, HERE); P = getattr(__import__(mod), model)()[i]; f, (lo, hi), s = P['f'], P['box'], P['res']; lo, hi = np.array(lo, float), np.array(hi, float)
    n = np.ceil((hi - lo) / s).astype(int) + 1; g = [lo[a] + np.arange(n[a]) * s for a in range(3)]; p = np.meshgrid(*g, indexing='ij', sparse=False); d = f(p).astype('f4')
    d = np.pad(d, 1, constant_values=s); V, F, _, _ = marching_cubes(d, 0., spacing=(s, s, s)); V = V + lo - s
    for _ in range(2):   # pull every point exactly onto the surface
        q = [V[:, a] for a in range(3)]; v = f(q); e = s * .25; N = np.stack([f([q[b] + (e if b == a else 0) for b in range(3)]) - f([q[b] - (e if b == a else 0) for b in range(3)]) for a in range(3)], 1) / (2 * e); m = (N * N).sum(1); V = V - N * (np.clip(v, -s * .5, s * .5) / np.maximum(m, .3))[:, None]
    return V.astype('f4'), F[:, ::-1].astype('i4')

def build(mod, model, out, scale, ao_r=.09, pivots=None, extra=None):
    parts = getattr(__import__(mod), model)()
    with ProcessPoolExecutor(8) as ex: M = list(ex.map(_mesh, [(mod, model, i) for i in range(len(parts))]))
    tmp = tempfile.mkdtemp(); np.savez(tmp + '/a.npz', n=len(M), **{f'v{i}': m[0] for i, m in enumerate(M)}, **{f'f{i}': m[1] for i, m in enumerate(M)}, **{f'k{i}': np.array(P.get('keep', .12)) for i, P in enumerate(parts)})
    open(tmp + '/d.py', 'w').write('''import bpy,numpy as np,sys
t=sys.argv[-1]; a=np.load(t+'/a.npz'); o={}
for i in range(int(a['n'])):
    m=bpy.data.meshes.new('m'); V,F=a[f'v{i}'],a[f'f{i}']; m.from_pydata(V.tolist(),[],F.tolist()); b=bpy.data.objects.new('m',m); bpy.context.scene.collection.objects.link(b); d=b.modifiers.new('d','DECIMATE'); d.ratio=float(a[f'k{i}']); d.use_collapse_triangulate=True
    e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.empty(len(e.vertices)*3,'f4'); e.vertices.foreach_get('co',v); e.calc_loop_triangles(); f=np.empty(len(e.loop_triangles)*3,'i4'); e.loop_triangles.foreach_get('vertices',f); o[f'v{i}']=v.reshape(-1,3); o[f'f{i}']=f.reshape(-1,3); bpy.data.objects.remove(b)
np.savez(t+'/b.npz',**o)''')
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', tmp + '/d.py', '--', tmp], capture_output=True, text=True)
    if not os.path.exists(tmp + '/b.npz'): raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
    B = np.load(tmp + '/b.npz'); solid = [P for P in parts if P['mat'] not in (3, 7, 8)]
    def world(q):   # distance to the whole model, for soft shadows in the corners
        d = np.full(len(q[0]), 9e9)
        for P in solid:
            for s in ((1, -1) if P.get('mirror') else (1,)):
                lo, hi = P['box']; x = q[0] * s; near = (x > lo[0] - ao_r) & (x < hi[0] + ao_r) & (q[1] > lo[1] - ao_r) & (q[1] < hi[1] + ao_r) & (q[2] > lo[2] - ao_r) & (q[2] < hi[2] + ao_r)
                if near.any(): d[near] = np.minimum(d[near], P['f']([x[near], q[1][near], q[2][near]]))
        return d
    VV = []; NN = []; MM = []; II = []; base = 0
    for i, P in enumerate(parts):
        V, F = B[f'v{i}'].astype('f8'), B[f'f{i}']; q = [V[:, a] for a in range(3)]; e = P['res'] * .3
        N = np.stack([P['f']([q[b] + (e if b == a else 0) for b in range(3)]) - P['f']([q[b] - (e if b == a else 0) for b in range(3)]) for a in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        t = V[F]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); flip = (fn * N[F].sum(1)).sum(1).mean() < 0; F = F[:, ::-1] if flip else F
        occ = np.zeros(len(V))
        for k in range(1, 6): h = ao_r * k / 5; occ += (h - np.clip(world([q[a] + N[:, a] * h for a in range(3)]), 0, h)) / h * .62 ** (k - 1)
        ao = np.clip(1 - occ / 2.2, 0, 1)
        for s, bone in ([(1, P['bone']), (-1, P.get('bone2', P['bone']))] if P.get('mirror') else [(1, P['bone'])]):
            S = np.array([s, 1, 1]); VV.append(V * S); NN.append(N * S); MM.append(np.column_stack([ao * 255, np.full(len(V), P['mat']), np.full(len(V), bone), np.zeros(len(V))])); II.append((F if s > 0 else F[:, ::-1]) + base); base += len(V)
    V, N, M, I = map(np.concatenate, (VV, NN, MM, II)); wide = len(V) > 65535; pad = lambda b: b + b'\0' * (-len(b) % 4)
    ch = [pad(np.column_stack([np.round(V / scale * 32767), np.zeros(len(V))]).astype('<i2').tobytes()), pad(np.column_stack([np.round(N * 127), np.zeros(len(N))]).clip(-127, 127).astype('i1').tobytes()), pad(M.clip(0, 255).astype('u1').tobytes()), pad(I.astype('<u4' if wide else '<u2').tobytes())]
    open(f'{OUT}/{out}.bin', 'wb').write(b''.join(ch)); json.dump({'verts': len(V), 'index': int(I.size), 'wide': wide, 'scale': scale, 'at': [int(x) for x in np.cumsum([0] + [len(c) for c in ch])[:-1]], **(extra or {})}, open(f'{OUT}/{out}.json', 'w'))
    print(out, len(V), 'points', I.size // 3, 'triangles', sum(map(len, ch)) // 1024, 'KB', V.min(0).round(2), V.max(0).round(2))
