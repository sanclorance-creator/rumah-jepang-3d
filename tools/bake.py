"""Siapkan data untuk bake.c, jalankan, lalu kemas lightmap -> aset/cahaya.bin"""
import sys, os, json, subprocess, numpy as np; sys.path.insert(0, os.path.dirname(__file__))
from materials import resolve
spp, low = int(sys.argv[1]) if len(sys.argv) > 1 else 256, int(sys.argv[2]) if len(sys.argv) > 2 else 48
MAT = resolve(); names = list(MAT); z = np.load('work/scene.npz'); w = json.load(open('work/world.json')); dr = {d['node']: np.array(d['slide']) * d['open0'] for d in w['doors']}
kind = dict(padat=0, kaca=1, lampu=1, washi=2, daun=3, air=4); TV, U, TM = [], [], []
for k, m in enumerate(w['meshes']):
    P = z[f'{k}_P'] + dr.get(m['node'], np.zeros(3)); Fc = z[f'{k}_F']; TV.append(P[Fc].reshape(-1, 9)); q = np.zeros((len(Fc), 7)); q[:, 0] = m['lm']; q[:, 1:] = z[f'{k}_V'][Fc].reshape(-1, 6); U.append(q); TM.append(np.full(len(Fc), names.index(m['mat'])))
TV, U, TM = np.concatenate(TV), np.concatenate(U), np.concatenate(TM); tp = np.concatenate([z['tp0'], z['tp1']]); tn = np.concatenate([z['tn0'], z['tn1']]); ti = np.concatenate([z['ti0'], z['ti1']]); ta = np.r_[np.zeros(len(z['ti0'])), np.ones(len(z['ti1']))]; tc = np.concatenate([z['tc0'], z['tc1']]); nc = len(z['chdim'])
st = np.zeros(nc, int); u, i = np.unique(tc, return_index=True); st[u] = i; dim = z['chdim']; ch = np.c_[z['chat'], st, dim[:, 1], dim[:, 0]]; tk = np.zeros(len(tc)); pair = -np.ones(len(tc), int)
for a, b in z['washi']:
    n = dim[a][0] * dim[a][1]; assert (dim[a] == dim[b]).all(); ia, ib = np.arange(st[a], st[a] + n), np.arange(st[b], st[b] + n); tk[ia] = tk[ib] = 1; pair[ia] = ib; pair[ib] = ia
def pantul(a): a = np.asarray(a, float); l = a @ [.3, .55, .15]; q = l + (a - l) * .48; return np.clip(q * (max(l, 1e-3) ** .80 / max(l, 1e-3)), 0, .90)
SUN = (-.45, -.70, .56); SC = (3.5, 3.0, 2.35); AW = [a[0] for a in w['atlas']]; AH = [a[1] for a in w['atlas']]
with open('work/bake.in', 'wb') as f:
    f.write(np.array([len(TV), len(names), len(w['lamps']), len(tp), nc, 0, 0, 0], np.int32).tobytes()); f.write(np.array([*SUN, *SC], np.float32).tobytes()); f.write(np.array(AW + AH, np.int32).tobytes()); f.write(TV.astype(np.float32).tobytes()); f.write(U.astype(np.float32).tobytes()); f.write(TM.astype(np.int32).tobytes()); f.write(np.array([pantul(MAT[n]['alb']) for n in names], np.float32).tobytes()); f.write(np.array([kind[MAT[n]['kind']] for n in names], np.int32).tobytes()); f.write(np.array(w['lamps'], np.float32).tobytes())
    f.write(tp.astype(np.float32).tobytes()); f.write(tn.astype(np.float32).tobytes()); f.write(ti.astype(np.int32).tobytes()); f.write(ta.astype(np.uint8).tobytes()); f.write(tk.astype(np.uint8).tobytes()); f.write(pair.astype(np.int32).tobytes()); f.write(ch.astype(np.int32).tobytes())
subprocess.run(['work/bake', 'work/bake.in', 'work/bake.out', str(spp), str(low)], check=True)
