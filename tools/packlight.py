"""work/bake.out -> aset/cahaya.bin : iradiansi (log-luma 12 bit + kroma) dan arah cahaya dominan (7 bit), prediktor + deflate"""
import json, zlib, struct, numpy as np, cv2, os
from scipy import ndimage as ndi
w = json.load(open('work/world.json')); f = np.fromfile('work/bake.out', np.float32); o = 0; os.makedirs('aset', exist_ok=True); head, blob = [], b''; KC = 12
def enc(E):
    L = np.maximum(E @ np.array([.30, .55, .15], np.float32), 1e-5); lo, hi = np.log2(.0015), np.log2(12.); q = np.clip((np.log2(L) - lo) / (hi - lo), 0, 1); q = np.round(q * 4095).astype(np.int32); cr = np.clip(np.round(E[..., 0] / L * 85), 0, 255).astype(np.uint8); cb = np.clip(np.round(E[..., 2] / L * 85), 0, 255).astype(np.uint8); return q, cr, cb
def pred(a, mod):      # selisih thd prediktor gradien (MED) lalu zigzag
    a = a.astype(np.int32); l = np.zeros_like(a); l[:, 1:] = a[:, :-1]; u = np.zeros_like(a); u[1:] = a[:-1]; ul = np.zeros_like(a); ul[1:, 1:] = a[:-1, :-1]; p = np.clip(l + u - ul, np.minimum(l, u), np.maximum(l, u)); d = (a - p) % mod; d = np.where(d >= mod // 2, d - mod, d); return np.where(d < 0, -2 * d - 1, 2 * d).astype(np.uint16)
def rapikan(E):          # cahaya lampu yang lolos lewat celah pintu selebar rambut jadi garis putus-putus di resolusi 2 cm: ganti dengan median sekitarnya
    z = np.load('work/scene.npz'); tc, ti, dim = z['tc0'], z['ti0'], z['chdim']; u, i = np.unique(tc, return_index=True); A = E.reshape(-1, KC); jml = 0
    for c, st in zip(u, i):
        if min(dim[c]) < 12: continue
        ix = ti[st:st + int(dim[c].prod())].reshape(dim[c]); q = A[ix].copy()
        for t in (0, 1):
            L = np.maximum(q[..., t * 3:t * 3 + 3] @ np.array([.30, .55, .15], np.float32), 0); M = ndi.median_filter(L, 9, mode='nearest'); b = L > 1.10 * M + 2e-4
            if not b.any(): continue
            b = ndi.binary_dilation(b, np.ones((3, 3))) & (L > 1.02 * M); jml += int(b.sum())
            for k in (*range(t * 3, t * 3 + 3), *range(6 + t * 3, 9 + t * 3)): q[..., k][b] = ndi.median_filter(q[..., k], 9, mode='nearest')[b]
        A[ix] = q
    print('bintik cahaya dirapikan:', jml, 'texel')
for at, (W, H) in enumerate(w['atlas']):
    E = f[o:o + W * H * KC].reshape(H, W, KC); o += W * H * KC
    if at == 0: rapikan(E)
    print('atlas', at, 'nan', int(np.isnan(E).sum()), 'siang maks', E[..., :3].max(), 'malam maks', E[..., 3:6].max())
    for t in (0, 1):
        q, cr, cb = enc(E[..., t * 3:t * 3 + 3]); z = pred(q, 4096); R = E[..., 6 + t * 3:9 + t * 3]; R = np.dstack([R[..., 0], R[..., 2], -R[..., 1]]); R = np.clip(np.round((R * .5 + .5) * 127), 0, 127).astype(np.uint8)
        planes = [(z & 255).astype(np.uint8), (z >> 8).astype(np.uint8), pred(cr, 256).astype(np.uint8), pred(cb, 256).astype(np.uint8)] + [pred(R[..., i], 128).astype(np.uint8) for i in range(3)]; c = zlib.compress(b''.join(p.tobytes() for p in planes), 9); head.append(dict(atlas=at, malam=t, w=W, h=H, len=len(c))); blob += c
        cv2.imwrite(f'work/lm_{at}_{t}.jpg', (np.clip((E[..., t * 3:t * 3 + 3] * 1.0), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1])
j = json.dumps(head).encode(); open('aset/cahaya.bin', 'wb').write(struct.pack('<I', len(j)) + j + blob); print('cahaya.bin', (len(blob)) / 1e6, 'MB', [h['len'] for h in head])
