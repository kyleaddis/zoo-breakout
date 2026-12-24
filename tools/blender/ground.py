"""blender -b -P ground.py -- outdir [names]   Renders seamless ground textures by laying real blades and pebbles on a 4 m tile and looking straight down.
Colours are evened out to a light neutral average, so the game can tint each one."""
import sys, os, math
import numpy as np, bpy
out, *only = sys.argv[sys.argv.index('--') + 1:]; N, T = 768, 4.0; rng = np.random.default_rng(7)


def waves(x, y, lo, hi, n, seed):
    """Smooth noise that repeats exactly every tile."""
    r = np.random.default_rng(seed); s = 0
    for _ in range(n): a, b = r.integers(-hi, hi + 1, 2); a = a if abs(a) + abs(b) >= lo else lo; s = s + np.cos(math.tau * (a * x + b * y) / T + r.uniform(0, math.tau)) / math.sqrt(n / 2)
    return s


def save(name, px, contrast=1, mean=.87):
    m = px.reshape(-1, 3).mean(0); px = np.clip(mean * (1 + contrast * (px / m - 1)), 0, 1); im = bpy.data.images.new(name, N, N); a = np.ones((N, N, 4), np.float32); a[..., :3] = px; im.pixels.foreach_set(a.ravel())
    sc = bpy.context.scene; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 84; im.file_format = 'JPEG'; im.filepath_raw = os.path.abspath(f'{out}/ground_{name}.jpg'); im.save(quality=84); print('GROUND', name, os.path.getsize(im.filepath_raw) // 1024, 'KB', flush=True)


def render(vs, fs, cols, base, name, contrast):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; vs, fs, cols = np.concatenate(vs), np.concatenate(fs), np.concatenate(cols)
    g = np.linspace(-3, 3, 61); X, Y = np.meshgrid(g, g); gv = np.stack([X, Y, X * 0], -1).reshape(-1, 3); gf = np.array([(j * 61 + i, j * 61 + i + 1, j * 61 + i + 62) for j in range(60) for i in range(60)] + [(j * 61 + i, j * 61 + i + 62, j * 61 + i + 61) for j in range(60) for i in range(60)])
    gc = base(gv[:, 0], gv[:, 1]); fs = np.concatenate([gf, fs + len(gv)]); vs = np.concatenate([gv, vs]); cols = np.concatenate([gc, cols])
    me = bpy.data.meshes.new('t'); me.from_pydata(vs.tolist(), [], fs.tolist()); at = me.attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(fs), bool))
    ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, d, a = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'c'; nt.links.new(a.outputs['Color'], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); me.materials.append(m)
    L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.2; L.angle = .5; lo = bpy.data.objects.new('s', L); lo.rotation_euler = (.5, -.45, 0); sc.collection.objects.link(lo); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = T; co = bpy.data.objects.new('c', c); co.location = (0, 0, 5); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('ZOO_THREADS', 4)); sc.render.resolution_x = sc.render.resolution_y = N; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(bpy.app.tempdir, name + '.png'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); px = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(px); save(name, px.reshape(N, N, 4)[..., :3].astype(float), contrast)


def wrap(P, m=.3):
    """Repeat whatever sits near an edge on the far side, so the tile is seamless. Returns indices and offsets."""
    I, O = [], []
    for dx in (-T, 0, T):
        for dy in (-T, 0, T): k = np.where((np.abs(P[:, 0] + dx) < T / 2 + m) & (np.abs(P[:, 1] + dy) < T / 2 + m))[0]; I.append(k); O.append(np.tile([dx, dy, 0], (len(k), 1)))
    return np.concatenate(I), np.concatenate(O)


def blades(n, L, w, cols, z=.05):
    P = np.concatenate([rng.uniform(-2, 2, (n, 2)), np.zeros((n, 1))], 1); a = rng.uniform(0, math.tau, n); l = rng.uniform(*L, n); k = np.array(cols)[rng.integers(len(cols), size=n)] * rng.uniform(.85, 1.15, (n, 1)); k = k * (1 + .05 * waves(P[:, 0], P[:, 1], 2, 5, 12, 4))[:, None]; h = rng.uniform(.3, 1, n) * z
    I, O = wrap(P); P, a, l, k, h = P[I] + O, a[I], l[I], k[I], h[I]; d = np.stack([np.cos(a), np.sin(a), a * 0], 1); s = np.stack([-d[:, 1], d[:, 0], a * 0], 1) * w; up = np.array([0, 0, 1.]); M = P + d * l[:, None] * .5 + up * h[:, None]; E = P + d * l[:, None] + up * h[:, None] * .7
    v = np.stack([P - s * .6, P + s * .6, M + s, M - s, E], 1).reshape(-1, 3); b = np.arange(len(P))[:, None] * 5; f = np.concatenate([b + [0, 1, 2], b + [0, 2, 3], b + [3, 2, 4]]); c = np.repeat(k, 5, 0); c[0::5] *= .7; c[1::5] *= .7; return v, f, np.clip(c, 0, 1)


def pebbles(n, R, cols, flat=.45):
    P = np.concatenate([rng.uniform(-2, 2, (n, 2)), np.zeros((n, 1))], 1); r = R[0] + (R[1] - R[0]) * rng.random(n) ** 3; a = rng.uniform(0, math.tau, n); q = rng.uniform(.65, 1, n); k = np.array(cols)[rng.integers(len(cols), size=n)] * rng.uniform(.9, 1.1, (n, 1)); I, O = wrap(P); P, r, a, q, k = P[I] + O, r[I], a[I], q[I], k[I]; S = 10; vs = [np.tile([0, 0, flat], (len(P), 1))[:, None]]
    for u, z in ((.55, flat * .82), (.9, flat * .4), (1, -.1)): t = np.arange(S) * math.tau / S; vs.append(np.tile(np.stack([u * np.cos(t), u * np.sin(t), t * 0 + z], 1), (len(P), 1, 1)))
    v = np.concatenate(vs, 1) * r[:, None, None]; v[..., 1] *= q[:, None]; c, s = np.cos(a)[:, None], np.sin(a)[:, None]; v = np.stack([v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c, v[..., 2]], -1) + P[:, None]; F = [(0, 1 + i, 1 + (i + 1) % S) for i in range(S)]
    for j in (0, 1):
        for i in range(S): A, B = 1 + j * S + i, 1 + j * S + (i + 1) % S; F += [(A, A + S, B + S), (A, B + S, B)]
    return v.reshape(-1, 3), (np.arange(len(P))[:, None, None] * (1 + 3 * S) + np.array(F)[None]).reshape(-1, 3), np.clip(np.repeat(k, 1 + 3 * S, 0), 0, 1)


lin = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
def tint(c, amt, seed): return lambda x, y: np.clip(lin(c) * (1 + amt * waves(x, y, 1, 4, 10, seed))[:, None], 0, 1)
want = lambda n: not only or n in only
if want('grass'):
    a = blades(26000, (.07, .17), .011, [lin(c) for c in ('#7DB657', '#8CC463', '#6FA94C', '#9BCF6E')]); b = blades(2600, (.05, .08), .026, [lin('#9AD36C'), lin('#88C45C')], .07); render([a[0], b[0]], [a[1], b[1] + len(a[0])], [a[2], b[2]], tint('#5F9640', .04, 3), 'grass', .62)
if want('path'):
    a = pebbles(1500, (.012, .075), [lin(c) for c in ('#EBD3A4', '#DDBF8B', '#F3E1BC', '#CDAF80', '#E3C79C')]); render([a[0]], [a[1]], [a[2]], tint('#E2C491', .035, 6), 'path', .75)
if want('sand'):
    a = pebbles(420, (.008, .03), [lin('#D9BB86'), lin('#EBD3A4')]); b = blades(700, (.08, .22), .006, [lin('#EBCF82'), lin('#D9B765')], .02); render([a[0], b[0]], [a[1], b[1] + len(a[0])], [a[2], b[2]], tint('#DDBE88', .03, 9), 'sand', .7)
g = (np.arange(N) + .5) / N * T; X, Y = np.meshgrid(g, g)
if want('snow'):
    h = waves(X, Y, 3, 7, 60, 2) + .5 * waves(X, Y, 8, 16, 90, 5); s = np.clip(np.abs(h) * 1.6 - 1.1, -1.4, 1.6); px = np.stack([1 + .022 * s, 1 + .016 * s, 1 + .007 * s], -1); k = rng.random((N, N)) > .9988; px[k] *= 1.09; save('snow', px, 1, .955)
if want('water'):
    n = 46; P = rng.uniform(0, T, (n, 2)); D = np.full((3, N, N), 9.)                                 # ripples: thin bright lines where cells meet
    wx, wy = X + .09 * waves(X, Y, 2, 5, 8, 1), Y + .09 * waves(X, Y, 2, 5, 8, 8)
    for x, y in P:
        dx = np.abs(wx - x) % T; dy = np.abs(wy - y) % T; d = np.hypot(np.minimum(dx, T - dx), np.minimum(dy, T - dy) * 1.5); D = np.sort(np.concatenate([D, d[None]]), 0)[:3]
    e = np.clip(1 - (D[1] - D[0]) / .085, 0, 1) ** 1.6; px = .8 + .2 * e * (.65 + .35 * waves(X, Y, 1, 2, 4, 3)) + .008 * waves(X, Y, 1, 3, 6, 9); save('water', np.repeat(px[..., None], 3, 2), 1, .84)
