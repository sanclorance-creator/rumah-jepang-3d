"""Data untuk penjelajah web: work/web_raw.bin/json (lalu pack.mjs), tekstur webp, dunia.json"""
import sys, os, json, numpy as np, cv2, glob; sys.path.insert(0, os.path.dirname(__file__))
from materials import resolve
MAT = resolve(); z = np.load('work/scene.npz'); w = json.load(open('work/world.json')); os.makedirs('aset/tekstur', exist_ok=True)
f = open('work/web_raw.bin', 'wb'); idx = []; off = 0; toY = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)
LM = np.fromfile('work/bake.out', np.float32) if os.path.exists('work/bake.out') else None; amb = {}
if LM is not None: n0 = w['atlas'][0][0] * w['atlas'][0][1] * 12; LMs = [LM[:n0].reshape(w['atlas'][0][1], w['atlas'][0][0], 12)[..., :6], LM[n0:].reshape(w['atlas'][1][1], w['atlas'][1][0], 12)[..., :6]]
for k, m in enumerate(w['meshes']):
    P, N, U, V, C, Fc = (z[f'{k}_{c}'] for c in 'PNUVCF'); U = U / np.array(MAT[m['mat']]['tile']); C8 = np.zeros((len(P), 4), np.uint8); C8[:, :3] = np.clip(C * 255, 0, 255).round(); C8[:, 3] = 255; r = {}
    for nm, a in (('p', toY(P).astype(np.float32)), ('n', toY(N).astype(np.float32)), ('u', U.astype(np.float32)), ('v', V.astype(np.float32)), ('c', C8), ('i', Fc.astype(np.uint32))): b = a.tobytes(); f.write(b); r[nm] = [off, len(b)]; off += len(b)
    idx.append({**m, 'b': r})
    if LM is not None and m['lm'] >= 0: H, W = LMs[m['lm']].shape[:2]; s = LMs[m['lm']][np.clip((V[:, 1] * H).astype(int), 0, H - 1), np.clip((V[:, 0] * W).astype(int), 0, W - 1)]; g = N[:, 2] > -.2; amb.setdefault(m['node'], []).append(s[g])
json.dump(idx, open('work/web_raw.json', 'w'))
for p in glob.glob('work/tex/*'):
    n, e = os.path.splitext(os.path.basename(p)); im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if max(im.shape[:2]) > 1024 and n not in ('raked', 'raked_n', 'wood', 'wood_n'): im = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)
    if n == 'tile' or n == 'tile_n': im = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'aset/tekstur/{n}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 84 if '_n' not in n else 80])
# peta kepadatan rumput 0.2 m
import garden as G, house; t = w['terrain']; d = .1; nx, ny = int((t['nx'] - 1) * t['st'] / d) + 1, int((t['ny'] - 1) * t['st'] / d) + 1; X, Y = np.meshgrid(t['x0'] + np.arange(nx) * d, t['y0'] + np.arange(ny) * d); g = np.ones_like(X)
def rect(x0, y0, x1, y1, m=.0): g[(X > x0 - m) & (X < x1 + m) & (Y > y0 - m) & (Y < y1 + m)] = 0
rect(-.35, -.2, 18.95, 8.95); rect(5.4, -3.1, 8.3, 0); rect(G.KX0, G.KY0, G.KX1, G.KY1, .10); rect(3.0, -2.0, 3.6, -1.45); rect(10.4, -2.0, 12.0, -1.45); rect(16.1, -2.0, 17.1, -1.45); g[G.pond_d(X, Y) < 1.13] = 0; rect(5.4, -15.6, 8.3, -14.0); g[(X < G.GX0 + .05) | (X > G.GX1 - .05) | (Y < G.GY0 + .2) | (Y > G.GY1 - .05)] = 0
for nd in ('Batu Pijak', 'Kolam', 'Jembatan', 'Tsukubai', 'Lentera', 'Gerbang'):
    for k, m in enumerate(w['meshes']):
        if m['node'] == nd and m['mat'] not in ('lampu',):
            P = z[f'{k}_P']; q = P[:, 2] < G.height(P[:, 0], P[:, 1]) + (.09 if nd == 'Batu Pijak' else .5); ix, iy = np.round((P[q, 0] - t['x0']) / d).astype(int), np.round((P[q, 1] - t['y0']) / d).astype(int); o = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
            mk = np.zeros((ny, nx), np.uint8); mk[iy[o], ix[o]] = 1
            if nd == 'Batu Pijak': mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            g[mk > 0] = 0
eave = (X > -1.5) & (X < 20.1) & (Y > -1.55) & (Y < 10.1); g[eave] *= .45
g = np.minimum(g, cv2.blur(g.astype(np.float32), (3, 3)) * 1.35).clip(0, 1); cv2.imwrite('work/grass_mask.png', (g[::-1] * 255).astype(np.uint8)); w['rumput'] = dict(nx=nx, ny=ny, d=d, m=''.join('0123456789abcdef'[int(v)] for v in (g.ravel() * 15).round()))
w['tambahan'] = ['leaf_far', 'riak']; w['mats'] = {n: {k: (np.round(v, 4).tolist() if isinstance(v, np.ndarray) else v) for k, v in m.items() if k in ('tex', 'fac', 'rough', 'metal', 'ns', 'kind', 'alpha', 'emis', 'dbl')} for n, m in MAT.items()}
for m in MAT: w['mats'][m]['nrm'] = bool(MAT[m]['tex'] and os.path.exists(f"work/tex/{MAT[m]['tex']}_n.jpg"))
w['amb'] = {n: [round(float(v), 4) for v in np.concatenate(l).mean(0)] for n, l in amb.items()}; w.pop('meshes'); json.dump(w, open('aset/dunia.json', 'w'), separators=(',', ':')); print('dunia', os.path.getsize('aset/dunia.json') // 1024, 'KB; tekstur', sum(os.path.getsize(p) for p in glob.glob('aset/tekstur/*')) // 1024, 'KB')
