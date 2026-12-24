"""Small modelling kit for Zoo Breakout, run inside Blender.

Everything is written in game space: x right, y up, z forward, feet at y = 0.
Soft shapes are signed distance fields blended together and meshed with OpenVDB.
Hard shapes are bevelled bmesh parts. Each asset gets one baked texture
(painted colour x ambient occlusion) and is exported with named joint nodes.
"""
import bpy, bmesh, math, os, tempfile
import numpy as np
import openvdb as vdb
from mathutils import Matrix, Vector

TMP = tempfile.mkdtemp(prefix='zoo_')
V = lambda *a: np.array(a, dtype=float)


def rgb(h):
    if not isinstance(h, str): return np.asarray(h, float)
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def rotm(r):
    if r is None: return np.eye(3)
    x, y, z = (math.radians(a) for a in r)
    return np.array((Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X')))


# ---------------------------------------------------------------- fields
class F:
    def __init__(s, fn, lo, hi): s.fn, s.lo, s.hi = fn, np.array(lo, float), np.array(hi, float)
    def __call__(s, p): return s.fn(p)


def ell(c, r, rot=None):
    c, r, R = V(*c), V(*r), rotm(rot)
    def fn(p):
        q = (p - c) @ R
        k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-9, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
    m = np.abs(R) @ r
    return F(fn, c - m, c + m)


def cap(a, b, ra, rb=None):
    a, b = V(*a), V(*b); rb = ra if rb is None else rb; ba = b - a; L = max(ba @ ba, 1e-9)
    def fn(p):
        h = np.clip((p - a) @ ba / L, 0, 1)
        return np.linalg.norm(p - a - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)
    m = max(ra, rb)
    return F(fn, np.minimum(a, b) - m, np.maximum(a, b) + m)


def rbox(c, h, r=.03, rot=None):
    c, h, R = V(*c), V(*h), rotm(rot)
    def fn(p):
        q = np.abs((p - c) @ R) - (h - r)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    m = np.abs(R) @ h
    return F(fn, c - m, c + m)


def chain(pts, rs, k=.03):
    return su(k, *[cap(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)])


def su(k, *fs):
    def fn(p):
        d = fs[0](p)
        for f in fs[1:]:
            e = f(p); h = np.maximum(k - np.abs(d - e), 0) / k if k > 0 else 0
            d = np.minimum(d, e) - h * h * k * .25
        return d
    return F(fn, np.min([f.lo for f in fs], 0) - k * .3, np.max([f.hi for f in fs], 0) + k * .3)


def sub(a, b, k=.02):
    def fn(p):
        d, e = a(p), -b(p); h = np.maximum(k - np.abs(d - e), 0) / k
        return np.maximum(d, e) + h * h * k * .25
    return F(fn, a.lo, a.hi)


def isect(a, b): return F(lambda p: np.maximum(a(p), b(p)), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))


def sym(f):
    m = V(-1, 1, 1)
    hi = np.maximum(f.hi, f.lo * m); lo = np.minimum(f.lo, f.hi * m)
    return F(lambda p: np.minimum(f(p), f(p * m)), lo, hi)


def warp(f, amp, freq, seed=0, oct=2):
    return F(lambda p: f(p) + amp * (fbm(p * freq, seed, oct) - .5) * 2, f.lo - amp, f.hi + amp)


def half(axis, v, sign=1):
    """Region where sign * coord < sign * v."""
    i = 'xyz'.index(axis)
    return F(lambda p: sign * (p[:, i] - v), V(-9, -9, -9), V(9, 9, 9))


# ---------------------------------------------------------------- noise
def _h(i, s):
    n = (i[:, 0] * 73856093) ^ (i[:, 1] * 19349663) ^ (i[:, 2] * 83492791) ^ (s * 2654435)
    n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


def noise(p, s=0):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                r = r + w * _h(i + np.array([dx, dy, dz]), s)
    return r


def fbm(p, s=0, oct=3):
    r, a, t = 0, 1, 0
    for o in range(oct): r = r + a * noise(p * 2 ** o, s + o); t += a; a *= .5
    return r / t


# ---------------------------------------------------------------- paint
def paint(base, *layers, grain=.05, gf=(14, 6, 14)):
    """layers: (colour, field, soft edge, wobble, wobble frequency)"""
    b = rgb(base)
    def fn(p):
        c = np.repeat(b[None], len(p), 0)
        for l in layers:
            col, f = rgb(l[0]), l[1]; soft = l[2] if len(l) > 2 else .012
            d = f(p)
            if len(l) > 3: d = d + (fbm(p * (l[4] if len(l) > 4 else 16), 5, 2) - .5) * 2 * l[3]
            m = np.clip(.5 - d / (2 * soft), 0, 1)[:, None]
            c = c * (1 - m) + col * m
        if grain: c = c * (1 + (fbm(p * V(*gf), 9, 2)[:, None] - .5) * 2 * grain)
        return c
    return fn


def as_paint(c): return c if callable(c) else paint(c, grain=0)


def planks(base, dark, axis='x', w=.3, seed=0, along='y', var=.12):
    """Wood boards: seams every w along `axis`, grain running along `along`."""
    i, j = 'xyz'.index(axis), 'xyz'.index(along); B, D = rgb(base), rgb(dark)
    def fn(p):
        u = p[:, i] / w; n = np.floor(u); f = np.abs(u - n - .5) * 2
        q = p * 26; q[:, j] = p[:, j] * 2.4
        g = fbm(q + n[:, None] * 7.3, seed, 3)
        t = _h(np.stack([n, n * 0, n * 0], 1).astype(np.int64), seed + 3)
        c = B * (1 + (t[:, None] - .5) * 2 * var) * (1 - .3 * np.clip((g[:, None] - .52) * 5, 0, 1))
        m = np.clip((f - .92) / .06, 0, 1)[:, None]
        return c * (1 - m) + D * m
    return fn


def wood(base, axis='y', seed=0, amt=.28):
    j = 'xyz'.index(axis); B = rgb(base)
    def fn(p):
        q = p * 22; q[:, j] = p[:, j] * 2.2
        g = fbm(q, seed, 3)[:, None]
        return B * (1.05 - amt * np.clip((g - .5) * 4, 0, 1))
    return fn


# ---------------------------------------------------------------- meshes
def grad(f, p, e=.004):
    g = np.stack([f(p + V(*(e if i == j else 0 for j in range(3)))) - f(p - V(*(e if i == j else 0 for j in range(3)))) for i in range(3)], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def field_mesh(f, tris, res=90, vox=None):
    size = f.hi - f.lo; vox = vox or max(size.max() / res, .006)
    lo = f.lo - vox * 3; n = np.ceil((size + vox * 6) / vox).astype(int)
    g = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * vox for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
    d = np.concatenate([f(c) for c in np.array_split(g, max(1, len(g) // 300000))]).reshape(n)
    grid = vdb.FloatGrid(1.0); grid.copyFromArray(np.ascontiguousarray(d.astype(np.float32)))
    P, Q = grid.convertToQuads(0.0)
    P = P * vox + lo
    me = bpy.data.meshes.new('t'); me.from_pydata(P.tolist(), [], Q.tolist())
    ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob)
    if tris and len(Q) * 2 > tris:
        m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (len(Q) * 2); m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(em); bmesh.ops.triangulate(bm, faces=bm.faces)
    vs = np.array([v.co[:] for v in bm.verts]); ts = np.array([[v.index for v in fc.verts] for fc in bm.faces])
    bm.free(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    N = grad(f, vs, vox * .6)
    a, b, c = vs[ts[:, 0]], vs[ts[:, 1]], vs[ts[:, 2]]
    flip = (np.cross(b - a, c - a) * N[ts].sum(1)).sum(1) < 0
    ts[flip] = ts[flip][:, ::-1]
    return vs, ts, N[ts]


def _finish(bm, angle=62):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _raw(bm, angle)


def _raw(bm, angle=62):
    bm.verts.index_update(); bm.normal_update()
    vs = np.array([v.co[:] for v in bm.verts]); ts, ns = [], []; lim = math.cos(math.radians(angle))
    area = {f.index: f.calc_area() for f in bm.faces}
    for f in bm.faces:
        ln = []
        for v in f.verts:
            n = Vector((0, 0, 0))
            for g in v.link_faces:
                if g.normal.dot(f.normal) >= lim: n += g.normal * area[g.index]
            ln.append(n.normalized() if n.length > 1e-12 else f.normal)
        for i in range(1, len(f.verts) - 1):
            ts.append([f.verts[k].index for k in (0, i, i + 1)]); ns.append([ln[k][:] for k in (0, i, i + 1)])
    bm.free(); return vs, np.array(ts), np.array(ns)


def _place(bm, c, rot): bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix(rotm(rot).tolist()).to_4x4(), verts=bm.verts)


def boxm(c, size, bevel=.03, rot=None, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .45), segments=seg, affect='EDGES', profile=.5)
    bm.faces.index_update(); _place(bm, c, rot); return _finish(bm)


def lathe(profile, c=(0, 0, 0), seg=16, rot=None, sx=1, sz=1, angle=50):
    """profile: list of (radius, y) from bottom to top."""
    bm = bmesh.new(); rings = []
    for r, y in profile:
        rings.append([bm.verts.new((0, y, 0))] if r < 1e-5 else [bm.verts.new((r * sx * math.cos(a), y, r * sz * math.sin(a))) for a in (i * math.tau / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            u = []; [u.append(v) for v in q if v not in u]
            if len(u) > 2: bm.faces.new(u)
    for r in (rings[0], rings[-1]):
        if len(r) > 1: bm.faces.new(r)
    bm.faces.index_update(); _place(bm, c, rot); return _finish(bm, angle)


def cylm(a, b, ra, rb=None, seg=12, bevel=.015):
    a, b = Vector(a), Vector(b); rb = ra if rb is None else rb; L = (b - a).length
    e = min(bevel, L * .4, ra * .5, rb * .5)
    prof = [(ra - e, 0), (ra, e), (rb, L - e), (rb - e, L)] if e > 0 else [(ra, 0), (rb, L)]
    v, t, n = lathe(prof, seg=seg); R = np.array(Vector((0, 1, 0)).rotation_difference((b - a).normalized()).to_matrix())
    return v @ R.T + np.array(a), t, n @ R.T


def ellm(c, r, rot=None, seg=14, rings=8):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts); bm.faces.index_update(); _place(bm, c, rot); return _finish(bm, 180)


def tube(pts, r, seg=6, closed=False, taper=False):
    pts = [Vector(p) for p in pts]; n = len(pts); bm = bmesh.new(); rings = []; up = None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i else p; b = pts[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized(); s = t.cross(up)
        rr = r[i] if isinstance(r, (list, tuple)) else r * (math.sin(math.pi * (i + .6) / (n + .2)) if taper else 1)
        rings.append([bm.verts.new(p + (up * math.cos(k * math.tau / seg) + s * math.sin(k * math.tau / seg)) * rr) for k in range(seg)])
    m = n if closed else n - 1
    for i in range(m):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if not closed: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bm.faces.index_update(); return _finish(bm, 80)


def leaves(pts, nrm, size, seed=0, droop=.25, blend=.75, wide=.55):
    """Folded leaf cards sitting on a surface. Normals follow the surface so the foliage shades softly."""
    rng = np.random.default_rng(seed); vs, ts, ns = [], [], []
    for p, n in zip(pts, nrm):
        d = n + rng.normal(0, .55, 3) + V(0, -droop, 0); d /= np.linalg.norm(d)
        s = np.cross(d, n + rng.normal(0, .3, 3)); s /= max(np.linalg.norm(s), 1e-6); u = np.cross(s, d)
        L = size * rng.uniform(.7, 1.3); w = L * wide; o = p - d * L * .25; b = len(vs)
        vs += [o, o + d * L * .45 + s * w * .5 + u * L * .06, o + d * L, o + d * L * .45 - s * w * .5 + u * L * .06]
        m = n * blend + u * np.sign(u @ n) * (1 - blend); m /= np.linalg.norm(m)
        for t in ((0, 1, 2), (0, 2, 3)): ts.append([b + k for k in t]); ns.append([m] * 3)
    return np.array(vs), np.array(ts), np.array(ns)


def prism(poly, z0, z1, bevel=.02, c=(0, 0, 0), rot=None):
    """Extrude an outline drawn in x, y along z."""
    bm = bmesh.new(); a = [bm.verts.new((x, y, z0)) for x, y in poly]; b = [bm.verts.new((x, y, z1)) for x, y in poly]; n = len(poly)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.faces.index_update(); _place(bm, c, rot); return _finish(bm, 40)


def scatter_on(mesh, n, seed=0, ymin=-9):
    v, t, N = mesh; rng = np.random.default_rng(seed); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); ar[(a[:, 1] + b[:, 1] + c[:, 1]) / 3 < ymin] = 0
    i = rng.choice(len(t), n, p=ar / ar.sum()); w = rng.dirichlet((1, 1, 1), n)
    P = (v[t[i]] * w[:, :, None]).sum(1); M = (N[i] * w[:, :, None]).sum(1)
    return P, M / np.linalg.norm(M, axis=1, keepdims=True)


def march(f, x, y, z0=6, dirz=-1):
    p = V(x, y, z0)
    for _ in range(160): p[2] += dirz * float(f(p[None])[0]) * .6
    return p, grad(f, p[None])[0]


def orient(n):
    """Rotation (degrees) whose local z faces n."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(n).normalized()).to_matrix().to_euler('XYZ')
    return [math.degrees(a) for a in q]


# ---------------------------------------------------------------- assets
class Asset:
    def __init__(s, name, tex=512, ground=True, ao=.62, ao_dist=None, grade=.12):
        s.name, s.tex, s.ground, s.ao, s.ao_dist, s.grade = name, tex, ground, ao, ao_dist, grade
        s.nodes, s.pieces = {'root': (None, V(0, 0, 0))}, []

    def node(s, name, pivot=(0, 0, 0), parent='root'): s.nodes[name] = (parent, V(*pivot)); return name

    def add(s, node, mesh, color, uv=1): s.pieces.append((node, mesh, as_paint(color), uv)); return mesh

    def field(s, node, f, color, tris=600, res=90, vox=None): return s.add(node, field_mesh(f, tris, res, vox), color)

    def build(s, coll):
        vs, ts, ns, ids, base = [], [], [], [], 0
        for k, (_, (v, t, n), _, _) in enumerate(s.pieces):
            vs.append(v); ts.append(t + base); ns.append(n); ids += [k] * len(t); base += len(v)
        vs, ts, ns, ids = np.concatenate(vs), np.concatenate(ts), np.concatenate(ns), np.array(ids)
        tob = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)
        me = bpy.data.meshes.new('bake'); me.from_pydata(tob(vs).tolist(), [], ts.tolist())
        me.normals_split_custom_set(tob(ns).reshape(-1, 3).tolist())
        at = me.attributes.new('pid', 'FLOAT', 'FACE'); at.data.foreach_set('value', ids.astype(np.float32))
        ob = bpy.data.objects.new('bake', me); bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=2.5 / s.tex, area_weight=.3)
        bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.empty(len(ts) * 6, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
        size = (vs.max(0) - vs.min(0)).max(); gp = None
        if s.ground:
            pm = bpy.data.meshes.new('g'); q = size * 3
            pm.from_pydata([(-q, -q, vs[:, 1].min() - .002), (q, -q, vs[:, 1].min() - .002), (q, q, vs[:, 1].min() - .002), (-q, q, vs[:, 1].min() - .002)], [], [(0, 1, 2, 3)])
            gp = bpy.data.objects.new('g', pm); bpy.context.scene.collection.objects.link(gp)
        pos, pid, ao = bake(ob, s.tex, s.ao_dist or size * .22)
        P = pos[:, [0, 2, 1]] * V(1, 1, -1); idx = np.rint(pid[:, 0]).astype(int)
        col = np.zeros((len(P), 3))
        for k, (_, _, fn, _) in enumerate(s.pieces):
            m = idx == k
            if m.any(): col[m] = fn(P[m].astype(float))
        a = np.clip(ao[:, 0], 0, 1)[:, None] ** .8
        tint = V(.55, .5, .62)                                  # shadows lean cool instead of going grey
        shade = 1 - s.ao * (1 - a) * (1 - tint)*1.55
        h = np.clip((P[:, 1:2] - vs[:, 1].min()) / max(np.ptp(vs[:, 1]), 1e-6), 0, 1)
        col = np.clip(col * shade * (1 - s.grade / 2 + s.grade * h), 0, 1)
        img = bpy.data.images.new(s.name + '_tex', s.tex, s.tex); px = np.ones((s.tex * s.tex, 4), np.float32); px[:, :3] = col
        img.pixels.foreach_set(px.ravel()); img.filepath_raw = f'{TMP}/{s.name}.png'; img.file_format = 'PNG'; img.save()
        mat = bpy.data.materials.new(s.name); mat.use_nodes = True; nt = mat.node_tree
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img
        nt.links.new(ti.outputs[0], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
        obs = {}
        for nm, (par, piv) in s.nodes.items():
            full = s.name if nm == 'root' else f'{s.name}_{nm}'
            sel = np.isin(ids, [k for k, pc in enumerate(s.pieces) if pc[0] == nm])
            if sel.any():
                t = ts[sel]; used, inv = np.unique(t, return_inverse=True)
                m = bpy.data.meshes.new(full); m.from_pydata(tob(vs[used] - piv).tolist(), [], inv.reshape(-1, 3).tolist())
                m.normals_split_custom_set(tob(ns[sel]).reshape(-1, 3).tolist())
                m.uv_layers.new(name='UV').data.foreach_set('uv', uv[sel].ravel()); m.materials.append(mat)
            else: m = None
            o = bpy.data.objects.new(full, m); coll.objects.link(o); obs[nm] = o
            pp = s.nodes[par][1] if par else V(0, 0, 0); o.location = tob(piv - pp).tolist()
            if par: o.parent = obs[par]
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        if gp: bpy.data.objects.remove(gp)
        print(f'ASSET {s.name}: {len(ts)} tris, {s.tex}px', flush=True)


_bm = {}
def _bake_mats():
    if _bm: return _bm
    for kind in ('pos', 'pid', 'ao'):
        m = bpy.data.materials.new('bake_' + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0], out.inputs[0])
        if kind == 'pos': src = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
        elif kind == 'pid': a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'pid'; src = a.outputs['Fac']
        else:
            a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.name = 'ao'; a.samples = 16; src = a.outputs['AO']
        nt.links.new(src, em.inputs[0]); ti = nt.nodes.new('ShaderNodeTexImage'); ti.name = 'target'; _bm[kind] = m
    return _bm


def bake(ob, res, dist):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; out = []
    sc.render.bake.margin = 6; sc.render.bake.use_clear = True; sc.render.bake.margin_type = 'EXTEND'
    for kind, m in _bake_mats().items():
        img = bpy.data.images.new('b', res, res, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
        ob.data.materials.clear(); ob.data.materials.append(m)
        t = m.node_tree.nodes['target']; t.image = img; m.node_tree.nodes.active = t
        if kind == 'ao': m.node_tree.nodes['ao'].inputs['Distance'].default_value = dist
        sc.cycles.samples = 12 if kind == 'ao' else 1
        bpy.ops.object.bake(type='EMIT')
        px = np.empty(res * res * 4, np.float32); img.pixels.foreach_get(px); out.append(px.reshape(-1, 4)[:, :3].astype(float))
        t.image = None; bpy.data.images.remove(img)
    return out


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'                                    # small bakes: compiling GPU kernels costs more than it saves
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('ZOO_THREADS', 4))
    _bm.clear()


def export(assets, path, blend=None):
    reset(); coll = bpy.data.collections.new('assets'); bpy.context.scene.collection.children.link(coll)
    for a in assets: a.build(coll)
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_image_format='JPEG',
                              export_jpeg_quality=86, export_animations=False, export_skins=False, export_morph=False)
    print('WROTE', path, os.path.getsize(path) // 1024, 'KB', flush=True)
