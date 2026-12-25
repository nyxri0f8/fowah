"""Runs inside Blender. Realistic pieces (towers, streets, props), path-traced "photos" in six directions, and the simple shapes the site projects them on.
Everything is written in the site's own axes: x right, y up, -z ahead."""
import bpy, numpy as np, os, sys, json, math, time
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, 'out'); os.makedirs(TMP, exist_ok=True)
rng = np.random.default_rng
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.use_adaptive_sampling = True; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 2; c.transparent_max_bounces = 6; c.volume_bounces = 0
    c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.caustics_reflective = c.caustics_refractive = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = False
    s.view_settings.view_transform = 'Raw' if 'Raw' in [i.name for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else s.view_settings.view_transform
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGB'; s.render.use_persistent_data = True; s.render.threads_mode = 'AUTO'; return s
lin = lambda h: tuple((lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))

# ---------- node helper: N(tree).add('ShaderNodeX', in0, in1, prop=...) ----------
class N:
    def __init__(s, t): s.t = t
    def add(s, kind, *a, out=0, **k):
        n = s.t.nodes.new('ShaderNode' + kind); inp = k.pop('inp', {})
        for p, v in k.items(): setattr(n, p, v)
        for i, v in list(enumerate(a)) + list(inp.items()):
            if v is None: continue
            t = n.inputs[i]
            if hasattr(v, 'is_output'): s.t.links.new(v, t)
            else:
                if t.type == 'RGBA' and len(v) == 3: v = (*v, 1)
                t.default_value = v
        return n if out is None else n.outputs[out]
    def m(s, op, *a, clamp=False): return s.add('Math', *a, operation=op, use_clamp=clamp)
    def mix(s, f, a, b): n = s.add('Mix', out=None, data_type='RGBA'); [s.link(v, n.inputs[i]) for i, v in ((0, f), (6, a), (7, b))]; return n.outputs[2]
    def link(s, v, t):
        if hasattr(v, 'is_output'): s.t.links.new(v, t)
        else: t.default_value = (*v, 1) if t.type == 'RGBA' and len(v) == 3 else v
    def noise(s, vec, scale, detail=4, rough=.55, out=0): return s.add('TexNoise', out=out, inp={'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough})
    def ss(s, x, a, b): n = s.add('MapRange', x, a, b, 0., 1., interpolation_type='SMOOTHSTEP'); return n
AIR = {}
def npimg(name, a):   # a float picture that lives only in memory
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([a.astype(np.float32), np.ones((h, w, 1), np.float32)], 2).ravel()); im.pack() if False else None; return im
def world(name, strength=1., fog=.0024, fall=.012, base=0.):
    """light and picture of the sky from sky.py, and the haze every material fades into"""
    AIR.update(fog=fog, fall=fall, base=base, haze=npimg('haze', np.load(f'{TMP}/haze-{name}.npy')), k=strength); a = np.load(f'{TMP}/sky-{name}.npy')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = N(t); e = n.add('TexEnvironment', out=None, image=npimg('sky', a)); t.links.new(n.add('Background', e.outputs[0], strength), n.add('OutputWorld', out=None).inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
def skycol(n, d):   # the blurred sky in this direction, never below the horizon
    s = n.add('SeparateXYZ', d, out=None); z = n.m('ADD', n.m('MULTIPLY', n.m('MAXIMUM', s.outputs[2], 0.), .6), .03); v = n.add('CombineXYZ', s.outputs[0], s.outputs[1], z); return n.add('VectorMath', n.add('TexEnvironment', v, image=AIR['haze']), inp={3: AIR['k']}, operation='SCALE')
def material(name, build, haze=True, sample=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = N(t); sh = build(n)
    if haze and AIR.get('fog'):   # haze as distance from the camera, thicker near the ground
        lp = n.add('LightPath', out=None); dist = n.add('CameraData', out=2); g = n.add('NewGeometry', out=None); z = n.add('SeparateXYZ', g.outputs[0], out=2); cz = n.add('SeparateXYZ', n.add('VectorMath', g.outputs[0], n.add('VectorMath', g.outputs[4], inp={3: dist}, operation='SCALE'), operation='ADD'), out=2)
        midh = n.m('MAXIMUM', n.m('SUBTRACT', n.m('MULTIPLY', n.m('ADD', z, cz), .5), AIR['base']), -16.); dens = n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', midh, -AIR['fall'])), AIR['fog'])
        f = n.m('SUBTRACT', 1., n.m('EXPONENT', n.m('MULTIPLY', n.m('MULTIPLY', dist, dens), -1.))); f = n.m('MULTIPLY', f, lp.outputs[0]); c = skycol(n, n.add('VectorMath', g.outputs[4], inp={3: -1.}, operation='SCALE'))
        sh = n.add('MixShader', f, sh, n.add('Emission', c, 1.))
    t.links.new(sh, n.add('OutputMaterial', out=None).inputs[0])
    try: m.cycles.emission_sampling = 'AUTO' if sample else 'NONE'
    except Exception: pass
    return m
MAT = {}
def pbr(n, col, rough=.5, metal=0., bump=None, k=.2, dist=.02, coat=0.):
    b = n.add('BsdfPrincipled', out=None); n.link(col, b.inputs['Base Color']); n.link(rough, b.inputs['Roughness']); n.link(metal, b.inputs['Metallic']); b.inputs['Coat Weight'].default_value = coat
    if bump is not None: b.inputs  and n.t.links.new(n.add('Bump', k, dist, inp={'Height': bump}), b.inputs['Normal'])
    return b.outputs[0]
def dirt(n, base, dark=.45, scale=.35, streak=True):
    p = n.add('NewGeometry'); a = n.noise(p, scale, 6, .62); q = n.add('VectorMath', p, (1.6, 1.6, .06), operation='MULTIPLY'); s = n.noise(q, 1.2, 4, .6); k = n.m('MULTIPLY', n.ss(a, .3, .72), n.ss(s, .28, .7)) if streak else n.ss(a, .3, .7)
    return n.mix(k, tuple(c * dark for c in base), base), a
def standard():
    """the materials all places share"""
    def concrete(n): c, a = dirt(n, (.20, .195, .19)); return pbr(n, c, .82, 0, n.noise(n.add('NewGeometry'), 9., 5), .35, .02)
    def dark(n): c, a = dirt(n, (.050, .054, .062), .5); return pbr(n, c, n.add('MapRange', a, .3, .7, .28, .55), .6)
    def alu(n): c, a = dirt(n, (.36, .375, .40), .62); return pbr(n, c, n.add('MapRange', a, .3, .7, .22, .48), .85)
    def white(n): c, a = dirt(n, (.52, .52, .51), .58); return pbr(n, c, .45, 0., n.noise(n.add('NewGeometry'), 3., 4), .08, .02)
    def black(n): return pbr(n, (.012, .013, .015), .5)
    def glass(n):
        uv = n.add('UVMap', uv_map='w'); s = n.add('SeparateXYZ', uv, out=None); u, v = s.outputs[0], s.outputs[1]; r = n.add('SeparateXYZ', n.add('UVMap', uv_map='r'), out=None); blind, seed = r.outputs[0], r.outputs[1]; lit = n.add('VertexColor', layer_name='lit')
        g = n.add('NewGeometry'); off = n.add('CombineXYZ', n.m('MULTIPLY', seed, 37.), n.m('MULTIPLY', seed, 91.), 0.); q = n.add('VectorMath', n.add('VectorMath', uv, (3.1, 2.2, 0.), operation='MULTIPLY'), off, operation='ADD')
        room = n.noise(q, 1.5, 3, .5); furn = n.ss(n.m('ADD', v, n.m('MULTIPLY', n.m('SUBTRACT', room, .5), .9)), .10, .42); ceil = n.m('ADD', .45, n.m('MULTIPLY', n.ss(v, .35, 1.), 1.1)); lamp = n.m('MULTIPLY', n.ss(n.noise(q, 2.7, 0, 0.), .62, .74), n.m('MULTIPLY', n.ss(v, .62, .82), 2.6))
        inside = n.m('ADD', n.m('MULTIPLY', n.m('MULTIPLY', ceil, n.m('ADD', .12, n.m('MULTIPLY', furn, .88))), n.m('ADD', .55, n.m('MULTIPLY', room, .8))), lamp); isb = n.m('GREATER_THAN', v, blind); slat = n.m('ADD', .55, n.m('MULTIPLY', n.m('SINE', n.m('MULTIPLY', v, 150.)), .07)); val = n.add('Mix', isb, None, inside, slat, data_type='FLOAT') if False else n.m('ADD', n.m('MULTIPLY', inside, n.m('SUBTRACT', 1., isb)), n.m('MULTIPLY', slat, isb))
        em = n.add('Emission', lit, val); wob = n.add('Bump', .05, .1, inp={'Height': n.noise(n.add('VectorMath', g, off, operation='ADD'), .55, 1, .4)}); gl = n.add('BsdfGlossy', (.75, .82, .90), .035, inp={'Normal': wob}); fr = n.add('Fresnel', 1.62, wob); base = n.add('AddShader', em, n.add('BsdfDiffuse', (.010, .012, .016)))
        return n.add('MixShader', n.m('ADD', n.m('MULTIPLY', fr, .9), .06, clamp=True), base, gl)
    def road(n):
        g = n.add('NewGeometry'); a = n.noise(g, .06, 5, .6); f = n.noise(g, 14., 3); wet = n.ss(a, .42, .60); c = n.mix(n.ss(n.noise(g, .5, 5), .35, .7), (.016, .017, .019), (.045, .045, .046)); r = n.add('MapRange', wet, 0., 1., .62, .10); return pbr(n, c, r, 0., f, .12, .01)
    for k, f in dict(concrete=concrete, dark=dark, alu=alu, white=white, black=black, glass=glass, road=road).items(): MAT[k] = material(k, f)
def street(step, off=0., power=.16, axis='xz'):
    """the ground of a city: wet asphalt, and pools of lamp light that also light the walls above"""
    def f(n):
        g = n.add('NewGeometry', out=None); p = g.outputs[0]; s = n.add('SeparateXYZ', p, out=None); near = lambda o: n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('DIVIDE', o, step), .5 + off)), .5)); d = n.m('MULTIPLY', n.m('MINIMUM', near(s.outputs[0]), near(s.outputs[1])), step) if axis == 'xz' else n.m('ABSOLUTE', s.outputs[0]); a = n.noise(p, .06, 5, .6); k = n.m('MULTIPLY', n.ss(d, 13., 3.), n.m('ADD', .45, n.m('MULTIPLY', n.noise(p, .035, 3), 1.1))); f = n.noise(p, 14., 3); wet = n.ss(a, .42, .60); c = n.mix(n.ss(n.noise(p, .5, 5), .35, .7), (.016, .017, .019), (.045, .045, .046))
        return n.add('AddShader', pbr(n, c, n.add('MapRange', wet, 0., 1., .62, .10), 0., f, .12, .01), n.add('Emission', lin('#ffa860'), n.m('MULTIPLY', k, power)))
    MAT['street'] = material('street', f, sample=True)
def glow(name, hexc, power, sample=False, haze=True): MAT[name] = material(name, lambda n: n.add('Emission', lin(hexc), power), haze, sample)

# ---------- geometry collected as quads ----------
B = lambda p: np.stack([np.asarray(p, float)[..., 0], -np.asarray(p, float)[..., 2], np.asarray(p, float)[..., 1]], -1)
class Mesh:
    def __init__(s): s.q = {}; s.proxy = []
    def quads(s, mat, P, uv=None, r=None, lit=None):   # P: n,4,3
        P = np.asarray(P, float).reshape(-1, 4, 3); n = len(P); s.q.setdefault(mat, []).append((P, np.broadcast_to(np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float) if uv is None else uv, (n, 4, 2)), np.zeros((n, 2)) if r is None else r, np.zeros((n, 3)) if lit is None else lit)); return s
    def boxes(s, mat, C, S):   # centres and full sizes, n,3
        C = np.asarray(C, float).reshape(-1, 3); S = np.broadcast_to(np.asarray(S, float), C.shape) / 2; V = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float); F = [[1, 0, 3, 2], [4, 5, 6, 7], [0, 4, 7, 3], [5, 1, 2, 6], [3, 7, 6, 2], [0, 1, 5, 4]]
        return s.quads(mat, (C[:, None, :] + V[None] * S[:, None, :])[:, F].reshape(-1, 4, 3))
    def cyl(s, mat, c, r, h, n=20, r2=None, axis=1):
        a = np.arange(n + 1) / n * 2 * np.pi; r2 = r if r2 is None else r2; ring = lambda rr, y: np.stack([np.cos(a) * rr, np.full(n + 1, y), np.sin(a) * rr], -1); lo, hi = ring(r, -h / 2), ring(r2, h / 2); Q = [np.stack([lo[1:], lo[:-1], hi[:-1], hi[1:]], 1)]
        for rr, y, f in ((r2, h / 2, 1), (r, -h / 2, -1)): g = ring(rr, y); o = np.broadcast_to([0, y, 0], g[1:].shape); m = (g[1:] + g[:-1]) / 2; Q.append(np.stack([g[1:], g[:-1], o, o], 1)[:, ::f]) if False else Q.append(np.stack([o, g[1:], m, g[:-1]], 1)[:, ::f])
        P = np.concatenate(Q); P = P[..., [[1, 0, 2], [0, 1, 2], [0, 2, 1]][axis]]; P = P if axis == 1 else P[:, ::-1]; return s.quads(mat, P + np.asarray(c, float))
    def box_proxy(s, c, z): s.proxy.append((*c, *z)); return s
    def bake(s, name):
        mats = list(s.q); P = np.concatenate([a[0] for m in mats for a in s.q[m]]); U = np.concatenate([a[1] for m in mats for a in s.q[m]]); R = np.concatenate([a[2] for m in mats for a in s.q[m]]); L = np.concatenate([a[3] for m in mats for a in s.q[m]]); I = np.concatenate([np.full(sum(len(a[0]) for a in s.q[m]), i) for i, m in enumerate(mats)]); n = len(P)
        me = bpy.data.meshes.new(name); me.vertices.add(n * 4); me.vertices.foreach_set('co', B(P.reshape(-1, 3)).ravel()); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 4); me.polygons.foreach_set('material_index', I.astype(np.int32))
        a = me.uv_layers.new(name='w'); a.data.foreach_set('uv', U.reshape(-1)); a = me.uv_layers.new(name='r'); a.data.foreach_set('uv', np.repeat(R, 4, 0).ravel()); c = me.color_attributes.new('lit', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.concatenate([np.repeat(L, 4, 0), np.ones((n * 4, 1))], 1).ravel())
        for m in mats: me.materials.append(MAT[m])
        me.update(calc_edges=True); me.validate(); s.mesh = me; s.count = n; return s
SHAPES = []   # every simple shape the site needs: ('box', centre, size, turn) in world axes
def place(m, at=(0, 0, 0), turn=0., proxy=True, scale=1.):
    o = bpy.data.objects.new(m.mesh.name, m.mesh); bpy.context.collection.objects.link(o); p = B(np.array(at, float)); o.matrix_world = Matrix.Translation(Vector(p)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(scale, 4)
    if proxy:
        c, s_ = math.cos(turn), math.sin(turn)
        for x, y, z, w, h, d in m.proxy: SHAPES.append([at[0] + (x * c + z * s_) * scale, at[1] + y * scale, at[2] + (-x * s_ + z * c) * scale, w * scale, h * scale, d * scale, turn])
    return o

# ---------- towers ----------
WARM = [(1., .56, .24), (1., .64, .34), (1., .74, .48), (1., .82, .62), (.92, .94, 1.), (.72, .86, 1.)]
def windows(r, nu, nv, p, power, office):
    """which rooms are lit, how bright and what colour: whole office floors, or single flats"""
    f = r.random(nv); on = np.where(f < (.22 if office else .0), .9, np.where(f < (.5 if office else 1.), p, p * .35)); lit = r.random((nv, nu)) < on[:, None]; ft = r.choice(6, nv, p=[.14, .22, .24, .2, .13, .07]) if office else None; t = np.where(r.random((nv, nu)) < .7, ft[:, None], r.integers(2, 6, (nv, nu))) if office else r.choice(6, (nv, nu), p=[.30, .30, .2, .10, .07, .03])
    b = .55 * np.exp(r.normal(0, .75, (nv, nu))) * power * lit; return np.array(WARM)[t] * b[..., None]
def facade(m, r, o, u, w, h, style, p=.34, power=1.1, fh=3.5):
    """one wall. o: lower left corner, u: direction along the wall; outward is u x up"""
    o, u = np.array(o, float), np.array(u, float); up = np.array([0, 1., 0]); nrm = np.cross(u, up); nv = max(1, round(h / fh)); fh = h / nv; bay = {'glass': 1.55, 'grid': 3.3, 'flat': 3.6, 'ribbon': 2.4, 'fin': 1.1}[style]; nu = max(1, round(w / bay)); bay = w / nu
    i, j = np.meshgrid(np.arange(nu), np.arange(nv)); i, j = i.ravel(), j.ravel(); sill, head, side, back = {'glass': (.42, .10, .045, .10), 'grid': (.95, .42, .42, .42), 'flat': (.12, .42, .10, .30), 'ribbon': (1.05, .55, .03, .22), 'fin': (.35, .12, .04, .16)}[style]
    P = lambda a, b, d: o + np.asarray(a)[..., None] * u + np.asarray(b)[..., None] * up + np.asarray(d)[..., None] * nrm
    def slab(mat, a0, a1, b0, b1, d0, d1):   # boxes along the wall
        a0, a1, b0, b1, d0, d1 = np.broadcast_arrays(*[np.asarray(v, float) for v in (a0, a1, b0, b1, d0, d1)]); c = P((a0 + a1) / 2, (b0 + b1) / 2, (d0 + d1) / 2).reshape(-1, 3); s = np.abs((a1 - a0)[..., None] * u) + np.abs((b1 - b0)[..., None] * up) + np.abs((d1 - d0)[..., None] * nrm); m.boxes(mat, c, s.reshape(-1, 3))
    a0, a1, b0, b1 = i * bay + side, (i + 1) * bay - side, j * fh + sill, (j + 1) * fh - head; Z = np.full(len(i), -back)
    lit = windows(r, nu, nv, p, power, style in ('glass', 'ribbon', 'fin')).reshape(-1, 3); bl = np.where(r.random(len(i)) < .38, r.uniform(.15, .95, len(i)), 2.); m.quads('glass', np.stack([P(a0, b0, Z), P(a1, b0, Z), P(a1, b1, Z), P(a0, b1, Z)], 1), r=np.stack([bl, r.random(len(i))], 1), lit=lit)
    J = np.arange(nv + 1) * fh; skin = {'glass': 'dark', 'grid': 'concrete', 'flat': 'white', 'ribbon': 'white', 'fin': 'dark'}[style]
    lo = np.maximum(J - head, 0); hi = np.minimum(J + sill, h); slab(skin, 0, w, lo, hi, -back - .02, .0 if style != 'glass' else .02); K = np.arange(nu + 1) * bay
    if style == 'glass': slab('alu', K - .035, K + .035, 0, h, -back, .09); slab('alu', 0, w, J - .05, J + .05, -back, .12)
    elif style == 'fin': slab('alu', K - .05, K + .05, 0, h, -back, .55)
    elif style == 'grid': slab('concrete', K - side, K + side, 0, h, -back, .10); slab('dark', (i + .5) * bay - .04, (i + .5) * bay + .04, b0, b1, -back, -back + .10); slab('dark', a0, a1, b0 + .55, b0 + .62, -back, -back + .09)
    elif style == 'ribbon': slab('dark', K - .04, K + .04, 0, h, -back, -.08)
    elif style == 'flat':
        slab('dark', (i + .5) * bay - .035, (i + .5) * bay + .035, b0, b1, -back, -back + .08); has = (i // 2 + j * 0) % 3 != 1; a, b = i[has], j[has]; slab('white', a * bay, (a + 1) * bay, b * fh - .16, b * fh + .04, 0, 1.45); slab('alu', a * bay, (a + 1) * bay, b * fh + 1.06, b * fh + 1.12, 1.38, 1.44); q = np.arange(9) / 9; slab('alu', (a[:, None] + q) * bay, (a[:, None] + q) * bay + .03, b[:, None] * fh + .04, b[:, None] * fh + 1.08, 1.39, 1.43); e = a % 2 == 0; slab('concrete', a[e] * bay - .07, a[e] * bay + .07, b[e] * fh, b[e] * fh + fh, 0, 1.4)
def volume(m, r, x, z, w, d, y0, y1, style, **k):
    h = y1 - y0
    for o, u, L in (((x - w / 2, y0, z + d / 2), (1, 0, 0), w), ((x + w / 2, y0, z + d / 2), (0, 0, -1), d), ((x + w / 2, y0, z - d / 2), (-1, 0, 0), w), ((x - w / 2, y0, z - d / 2), (0, 0, 1), d)): facade(m, r, o, u, L, h, style, **k)
    m.boxes('concrete', [[x, y1 - .1, z], [x, y0 + h / 2, z]], [[w, .4, d], [w - 1.2, h - .1, d - 1.2]]); c = .35; m.boxes('dark' if style in ('glass', 'fin') else 'concrete', [[x + sx * (w / 2 - c / 2), y0 + h / 2, z + sz * (d / 2 - c / 2)] for sx in (-1, 1) for sz in (-1, 1)], [c + .1, h, c + .1]); m.box_proxy((x, y0 + h / 2, z), (w + .1, h, d + .1))
def roof(m, r, x, z, w, d, y, lamp='red', mast=True):
    t = .3; m.boxes('concrete', [[x, y + .6, z + d / 2], [x, y + .6, z - d / 2], [x + w / 2, y + .6, z], [x - w / 2, y + .6, z]], [[w + t, 1.2, t], [w + t, 1.2, t], [t, 1.2, d], [t, 1.2, d]]); a, b = w * r.uniform(.3, .5), d * r.uniform(.3, .5); ph = r.uniform(3.5, 6.5); px, pz = x + r.uniform(-.1, .1) * w, z + r.uniform(-.1, .1) * d; m.boxes('dark', [px, y + ph / 2, pz], [a, ph, b]); m.boxes('alu', [[px, y + k, pz] for k in np.arange(.6, ph, .5)], [a + .12, .1, b + .12]); m.box_proxy((px, y + ph / 2, pz), (a, ph, b))
    n = 14; q = np.stack([x + r.uniform(-.42, .42, n) * w, np.full(n, y), z + r.uniform(-.42, .42, n) * d], 1); s = np.stack([r.uniform(1, 2.8, n), r.uniform(.8, 2., n), r.uniform(1, 2.4, n)], 1); q[:, 1] += s[:, 1] / 2; m.boxes('alu', q, s); q[:, 1] += s[:, 1] / 2 + .06; m.boxes('black', q, s * [.7, 0, .7] + [0, .1, 0])
    for _ in range(3): m.cyl('white', (x + r.uniform(-.35, .35) * w, y + 1.5, z + r.uniform(-.35, .35) * d), 1.1, 3, 18)
    if mast: H = r.uniform(9, 20); m.cyl('alu', (px, y + ph + H / 2, pz), .16, H, 8, .05); m.boxes('alu', [[px, y + ph + H * k, pz] for k in (.4, .55, .7)], [1.6, .08, .08]); m.boxes(lamp, [px, y + ph + H, pz], .35)
def tower(seed, w, d, h, style, p=.34, power=1.1, crown=None, mast=True, foot=6.):
    r = rng(seed); m = Mesh(); k = dict(p=p, power=power); m.boxes('concrete', [0, foot / 2, 0], [w * .92, foot, d * .92]); m.boxes('shop', [[0, foot * .45, d * .461], [0, foot * .45, -d * .461]], [w * .84, foot * .6, .05]); m.boxes('shop', [[w * .461, foot * .45, 0], [-w * .461, foot * .45, 0]], [.05, foot * .6, d * .84]); m.boxes('alu', [[x, foot / 2, s * d * .47] for x in np.linspace(-w * .44, w * .44, 7) for s in (-1, 1)], [.35, foot, .35]); m.box_proxy((0, foot / 2, 0), (w * .92, foot, d * .92))
    cuts = {'one': [(1, 0, 1)], 'step': [(1, 0, .62), (.78, .62, .87), (.52, .87, 1)], 'pair': None}[('one', 'step', 'one')[seed % 3]] if w > 20 else [(1, 0, 1)]
    for i, (s, a, b) in enumerate(cuts):
        y0, y1 = foot + (h - foot) * a, foot + (h - foot) * b; volume(m, r, 0, 0, w * s, d * s, y0, y1, style, **k)
        if i < len(cuts) - 1: m.boxes('concrete', [[0, y1 + .5, sg * d * s / 2] for sg in (-1, 1)] + [[sg * w * s / 2, y1 + .5, 0] for sg in (-1, 1)], [[w * s, 1, .25]] * 2 + [[.25, 1, d * s]] * 2)
    s = cuts[-1][0]; roof(m, r, 0, 0, w * s, d * s, h, mast=mast)
    if crown: m.boxes(crown, [[0, h + .9, sg * (d * s / 2 + .18)] for sg in (-1, 1)] + [[sg * (w * s / 2 + .18), h + .9, 0] for sg in (-1, 1)], [[w * s, .18, .06]] * 2 + [[.06, .18, d * s]] * 2)
    return m.bake(f't{seed}')

# ---------- photos ----------
WIDE = 1.012   # each face sees a little past 90 degrees so the seams never show
FACE = {'px': ((1, 0, 0), (0, 1, 0)), 'nx': ((-1, 0, 0), (0, 1, 0)), 'py': ((0, 1, 0), (0, 0, -1)), 'ny': ((0, -1, 0), (0, 0, 1)), 'pz': ((0, 0, 1), (0, 1, 0)), 'nz': ((0, 0, -1), (0, 1, 0))}
def save(name, jpg=False):
    import OpenImageIO as oi; f = os.path.join(TMP, name + '.exr'); bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True); a = np.nan_to_num(oi.ImageBuf(f).get_pixels(oi.FLOAT)[..., :3]); os.remove(f)
    if not jpg: return np.save(f.replace('.exr', '.npy'), a.astype(np.float16))
    a = np.clip(a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14), 0, 1) ** (1 / 2.2); o = oi.ImageBuf(oi.ImageSpec(a.shape[1], a.shape[0], 3, oi.UINT8)); o.set_pixels(oi.ROI(), a.astype(np.float32).copy()); o.write(f.replace('.exr', '.jpg'))
def words(text, mat, at, size, turn=0., depth=.25, font='C:/Windows/Fonts/ariblk.ttf'):
    c = bpy.data.curves.new('w', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(font, check_existing=True); c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = .94; o = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(o); o.matrix_world = Matrix.Translation(Vector(B(np.array(at, float)))) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'); c.materials.append(MAT[mat]); return o
def finish(name, anchors, planes=(), **k):
    json.dump(dict(anchors=anchors, wide=WIDE, boxes=[[round(float(v), 3) for v in b] for b in SHAPES], planes=planes, **k), open(f'{TMP}/{name}.json', 'w'))
def look(cam, at, f, up):
    f, u = Vector(B(f)), Vector(B(up)); r = f.cross(u); cam.matrix_world = Matrix((( *r, 0), (*u, 0), (*-f, 0), (0, 0, 0, 1))).transposed(); cam.matrix_world.translation = Vector(B(at))
def shoot(name, at, size, spp, faces='px nx ny pz nz'.split(), noise=.03, wide=1.0):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); s.collection.objects.link(cam); s.camera = cam; c.sensor_width = 36; c.lens = 18 / WIDE; c.clip_end = 6000; c.clip_start = .05; s.render.resolution_x = s.render.resolution_y = size; s.cycles.samples = spp; s.cycles.adaptive_threshold = noise
    for f in faces: look(cam, at, *FACE[f]); t = time.time(); save(f'{name}-{f}'); print(f'SHOT {name} {f} {time.time() - t:.0f}s', flush=True)
def view(name, at, to, fov, w, h, spp):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); s.collection.objects.link(cam); s.camera = cam; c.angle = math.radians(fov); c.clip_end = 6000; f = np.array(to, float) - at; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); look(cam, at, f, np.cross(r, f)); s.render.resolution_x, s.render.resolution_y = w, h; s.cycles.samples = spp; s.cycles.adaptive_threshold = .05; t = time.time(); save(name, True); print(f'VIEW {name} {time.time() - t:.0f}s', flush=True)
