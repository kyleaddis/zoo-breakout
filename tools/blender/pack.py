"""blender -b -P pack.py -- out.glb part1.glb ...   Merges GLB parts, welds vertices and stores compact normals and UVs."""
import sys, json, struct
import numpy as np
out, *parts = sys.argv[sys.argv.index('--') + 1:]
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
G = dict(asset=dict(version='2.0', generator='zoo-breakout blender kit'), extensionsUsed=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], images=[], textures=[], materials=[], samplers=[dict(magFilter=9729, minFilter=9987)])
buf = bytearray()
def view(b, target=None, stride=None):
    while len(buf) % 4: buf.append(0)
    v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b)); buf.extend(b)
    if target: v['target'] = target
    if stride: v['byteStride'] = stride
    G['bufferViews'].append(v); return len(G['bufferViews']) - 1
def acc(**k): G['accessors'].append(k); return len(G['accessors']) - 1
tris = verts = 0
for path in parts:
    d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]
    def read(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = CT[a['componentType']]; c = NC[a['type']]
        return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    mb, nb, tb = len(G['meshes']), len(G['nodes']), len(G['materials'])
    for m in J.get('materials', []):
        im = J['images'][J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = J['bufferViews'][im['bufferView']]
        G['images'].append(dict(mimeType=im['mimeType'], bufferView=view(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])))
        G['textures'].append(dict(sampler=0, source=len(G['images']) - 1)); G['materials'].append(dict(name=m['name'], pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(G['textures']) - 1), metallicFactor=0)))
    for m in J.get('meshes', []):
        pr = []
        for p in m['primitives']:
            P = read(p['attributes']['POSITION']); N = read(p['attributes']['NORMAL']); U = read(p['attributes']['TEXCOORD_0']); I = read(p['indices']).ravel()
            r = np.zeros(len(P), np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('u', '<u2', 2)])); r['p'] = np.round(P, 4); r['n'][:, :3] = np.round(N * 127); r['u'] = np.round(np.clip(U, 0, 1) * 65535)
            q = np.zeros((len(P), 8), np.int64); q[:, :3] = np.round(P * 1e4); q[:, 3:6] = np.round(N * 14); q[:, 6:] = r['u'] // 16      # near-equal normals weld
            _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); r = r[first]; I = inv.ravel()[I].reshape(-1, 3)
            I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
            _, o = np.unique(I.ravel(), return_index=True); order = I.ravel()[np.sort(o)]; mp = np.zeros(len(r), np.int64); mp[order] = np.arange(len(order)); r = r[order]; I = mp[I].ravel()
            vb = view(r.tobytes(), 34962, 20); ib = view(I.astype('<u2' if len(r) < 65536 else '<u4').tobytes(), 34963); tris += len(I) // 3; verts += len(r)
            pr.append(dict(attributes=dict(POSITION=acc(bufferView=vb, componentType=5126, count=len(r), type='VEC3', min=r['p'].min(0).tolist(), max=r['p'].max(0).tolist()), NORMAL=acc(bufferView=vb, byteOffset=12, componentType=5120, normalized=True, count=len(r), type='VEC3'), TEXCOORD_0=acc(bufferView=vb, byteOffset=16, componentType=5123, normalized=True, count=len(r), type='VEC2')),
                           indices=acc(bufferView=ib, componentType=5123 if len(r) < 65536 else 5125, count=len(I), type='SCALAR'), material=p['material'] + tb))
        G['meshes'].append(dict(name=m['name'], primitives=pr))
    for k in J['nodes']:
        k = dict(k); k.pop('extras', None)
        if 'mesh' in k: k['mesh'] += mb
        if 'children' in k: k['children'] = [c + nb for c in k['children']]
        G['nodes'].append(k)
    G['scenes'][0]['nodes'] += [i + nb for i in J['scenes'][0]['nodes']]
while len(buf) % 4: buf.append(0)
G['buffers'] = [dict(byteLength=len(buf))]; j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + bytes(buf))
print(f'PACKED {out}: {(28 + len(j) + len(buf)) // 1024} KB, {tris} tris, {verts} verts, {len(G["images"])} textures')
