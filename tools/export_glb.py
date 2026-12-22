"""Model utuh -> model/rumah-jepang.glb (bisa dibuka di Blender, Windows 3D Viewer, Unity, Godot, dll)."""
import sys, os, json, struct, numpy as np, cv2; sys.path.insert(0, os.path.dirname(__file__))
from materials import resolve
import garden as G
MAT = resolve(); z = np.load('work/scene.npz'); w = json.load(open('work/world.json')); D = json.load(open('aset/dunia.json')); os.makedirs('model', exist_ok=True); toY = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
bin_, views, acc, imgs, texs, mats, meshes, nodes = bytearray(), [], [], [], [], [], [], []; mi, ti = {}, {}
def view(b, target=None):
    while len(bin_) % 4: bin_.append(0)
    views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(b), **({'target': target} if target else {})}); bin_.extend(b); return len(views) - 1
def accessor(a, ct, ty, target, norm=False, mm=False): acc.append({'bufferView': view(a.tobytes(), target), 'componentType': ct, 'count': len(a), 'type': ty, **({'normalized': True} if norm else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(acc) - 1
def tex(n):
    if n not in ti:
        p = f'work/tex/{n}.png' if os.path.exists(f'work/tex/{n}.png') else f'work/tex/{n}.jpg'; im = cv2.imread(p, cv2.IMREAD_UNCHANGED); m = (1024 if n not in ('wood', 'raked', 'raked_n') else 2048) // (2 if n.endswith('_n') and n not in ('wood_n', 'raked_n', 'tatami_n') else 1)
        if max(im.shape[:2]) > m or im.shape[2] == 4: s = min(1, (768 if im.shape[2] == 4 else m) / max(im.shape[:2])); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        b = cv2.imencode('.png', im, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1] if im.shape[2] == 4 else cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 82])[1]; imgs.append({'bufferView': view(b.tobytes()), 'mimeType': 'image/png' if im.shape[2] == 4 else 'image/jpeg', 'name': n}); texs.append({'source': len(imgs) - 1, 'sampler': 0}); ti[n] = len(texs) - 1
    return ti[n]
def lin(h): import materials; return materials.hexlin(h)
def material(n):
    if n in mi: return mi[n]
    m = MAT[n]; k = m['kind']; p = {'baseColorFactor': [round(float(v), 4) for v in m['fac']] + [m['alpha'] if k in ('kaca', 'air') else .85 if n == 'kaca_buram' else 1], 'roughnessFactor': m['rough'], 'metallicFactor': m['metal']}
    if m['tex']: p['baseColorTexture'] = {'index': tex(m['tex'])}
    o = {'name': n, 'pbrMetallicRoughness': p}
    if m['tex'] and os.path.exists(f"work/tex/{m['tex']}_n.jpg"): o['normalTexture'] = {'index': tex(m['tex'] + '_n'), 'scale': m['ns']}
    if k == 'daun': o.update(alphaMode='MASK', alphaCutoff=.42, doubleSided=True)
    if k in ('kaca', 'air') or n == 'kaca_buram': o.update(alphaMode='BLEND')
    if k == 'lampu': o['emissiveFactor'] = [round(float(v), 4) for v in lin(m['emis'])]; o['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': 1.5}}
    mats.append(o); mi[n] = len(mats) - 1; return mi[n]
by = {}
for k, m in enumerate(w['meshes']): by.setdefault(m['node'], {}).setdefault(m['mat'], []).append(k)
door = {d['node']: d for d in w['doors']}
for node, mm in by.items():
    prims = []
    for mat, ks in mm.items():
        P, N, U, C, F = [], [], [], [], []; o = 0
        for k in ks: p = z[f'{k}_P']; P.append(toY(p)); N.append(toY(z[f'{k}_N'])); U.append(z[f'{k}_U'] / np.array(MAT[mat]['tile'])); C.append(z[f'{k}_C']); F.append(z[f'{k}_F'] + o); o += len(p)
        P, N, U, C, F = map(np.concatenate, (P, N, U, C, F)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); C8 = np.full((len(P), 4), 255, np.uint8); C8[:, :3] = np.clip(C * 255, 0, 255).round()
        prims.append({'attributes': {'POSITION': accessor(P.astype(np.float32), 5126, 'VEC3', 34962, mm=True), 'NORMAL': accessor(N.astype(np.float32), 5126, 'VEC3', 34962), 'TEXCOORD_0': accessor(U.astype(np.float32), 5126, 'VEC2', 34962), 'COLOR_0': accessor(C8, 5121, 'VEC4', 34962, True)}, 'indices': accessor(F.astype(np.uint16 if len(P) < 65536 else np.uint32).ravel(), 5123 if len(P) < 65536 else 5125, 'SCALAR', 34963), 'material': material(mat)})
    meshes.append({'name': node, 'primitives': prims}); n = {'name': node, 'mesh': len(meshes) - 1}
    if node in door: s = np.array(door[node]['slide']) * door[node]['open0']; n['translation'] = [float(s[0]), float(s[2]), float(-s[1])]; n['extras'] = {'geser': [door[node]['slide'][0], door[node]['slide'][2], -door[node]['slide'][1]], 'terbuka': door[node]['open0']}
    nodes.append(n)
# ---- rumput asli (helai) sebagai mesh
q = np.random.default_rng(3); R, T = D['rumput'], w['terrain']; mk = np.array([int(c, 16) for c in R['m']], float).reshape(R['ny'], R['nx']) / 15; N_ = 260000; X = T['x0'] + q.random(N_) * (R['nx'] - 1) * R['d']; Y = T['y0'] + q.random(N_) * (R['ny'] - 1) * R['d']; d = mk[np.round((Y - T['y0']) / R['d']).astype(int), np.round((X - T['x0']) / R['d']).astype(int)]; ok = q.random(N_) < d * .40; X, Y, d = X[ok], Y[ok], d[ok]; Z = G.height(X, Y); n = len(X)
h = (.07 + .11 * q.random(n)) * (.6 + .4 * d); a = q.random(n) * 6.283; b = .2 + .55 * q.random(n); s = np.c_[np.cos(a), np.sin(a), 0 * a]; f = np.c_[-np.sin(a), np.cos(a), 0 * a]; o = np.c_[X, Y, Z - .008]; wd = (.006 + .012 * h / .1 * .5)[:, None]; up = np.array([0, 0, 1.]); t = [.0, .5, 1.]
P = np.stack([o - s * wd, o + s * wd, o + f * (b * h * .25)[:, None] + up * (h * .55)[:, None] - s * wd * .7, o + f * (b * h * .25)[:, None] + up * (h * .55)[:, None] + s * wd * .7, o + f * (b * h)[:, None] + up * (h * .93)[:, None]], 1).reshape(-1, 3); nn = f * -.35 + up; nn /= np.linalg.norm(nn, axis=1, keepdims=True); NN = np.repeat(nn, 5, 0); F = (np.array([[0, 1, 3], [0, 3, 2], [2, 3, 4]])[None] + 5 * np.arange(n)[:, None, None]).reshape(-1, 3); k = q.random(n)[:, None]; base = np.array([.150, .27, .062]) * (1 - k) + np.array([.34, .45, .11]) * k; C = np.stack([base * .6, base * .6, base, base, base * 1.25], 1).reshape(-1, 3); C = np.clip(C, 0, 1); C8 = np.full((len(P), 4), 255, np.uint8); C8[:, :3] = (C * 255).round()
mats.append({'name': 'rumput', 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'roughnessFactor': .7, 'metallicFactor': 0}, 'doubleSided': True}); meshes.append({'name': 'Rumput', 'primitives': [{'attributes': {'POSITION': accessor(toY(P).astype(np.float32), 5126, 'VEC3', 34962, mm=True), 'NORMAL': accessor(toY(NN).astype(np.float32), 5126, 'VEC3', 34962), 'COLOR_0': accessor(C8, 5121, 'VEC4', 34962, True)}, 'indices': accessor(F.astype(np.uint32).ravel(), 5125, 'SCALAR', 34963), 'material': len(mats) - 1}]}); nodes.append({'name': 'Rumput', 'mesh': len(meshes) - 1})
root = len(nodes); nodes.append({'name': 'Rumah Jepang', 'children': list(range(root))})
js = {'asset': {'version': '2.0', 'generator': 'rumah-jepang-3d tools/export_glb.py'}, 'extensionsUsed': ['KHR_materials_emissive_strength'], 'scene': 0, 'scenes': [{'name': 'Rumah Jepang', 'nodes': [root]}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'textures': texs, 'images': imgs, 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}], 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}
while len(bin_) % 4: bin_.append(0)
js['buffers'][0]['byteLength'] = len(bin_); j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); p = 'model/rumah-jepang.glb'; open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_)); print('glb', round(os.path.getsize(p) / 1e6, 1), 'MB', len(nodes), 'node', len(mats), 'material', 'rumput', n, 'helai')
