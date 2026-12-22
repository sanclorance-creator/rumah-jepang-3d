"""Rakit seluruh model -> work/scene.npz + work/world.json"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(__file__)); t0 = time.time()
import numpy as np, house, interior, garden
from house import S
house.build(); a = S.tris; print('rumah', a, len(S.charts), round(time.time() - t0, 1))
S.atlas = 0; interior.build(); b = S.tris; print('interior', b - a, len(S.charts), round(time.time() - t0, 1))
terr = garden.build(); garden.raked('work/tex'); print('taman', S.tris - b, len(S.charts), round(time.time() - t0, 1))
# ---- susun atlas (rak): chart diurutkan tinggi
SIZE = {0: (2048, 2048), 1: (2048, 1024)}; place = np.zeros((len(S.charts), 3), np.int32); used = {}
for at in (0, 1):
    W, Hh = SIZE[at]; ids = [i for i, c in enumerate(S.charts) if c[0] == at]; dim = {i: S.charts[i][1].shape[:2] for i in ids}     # (B,A)
    rot = {i: dim[i][0] > dim[i][1] for i in ids}; wh = {i: (max(dim[i]), min(dim[i])) for i in ids}; ids.sort(key=lambda i: (-wh[i][1], -wh[i][0])); x = y = rh = 0; free = []
    for i in ids:
        w, h = wh[i]; ok = False
        for k, (fx, fy, fw, fh) in enumerate(free):
            if w <= fw and h <= fh: place[i] = (fx, fy, rot[i]); free[k] = (fx + w, fy, fw - w, fh); ok = True; break
        if ok: continue
        if x + w > W: free.append((x, y, W - x, rh)); free = sorted([f for f in free if f[2] > 1], key=lambda f: f[2])[-60:]; x = 0; y += rh; rh = 0
        if rh == 0: rh = h
        assert w <= W, (w, h)
        place[i] = (x, y, rot[i]); x += w
    used[at] = y + rh; print('atlas', at, 'tinggi', y + rh, '/', Hh, 'texel', sum(a * b for a, b in wh.values())); 
H_ = {0: int(np.ceil(used[0] / 64) * 64), 1: int(np.ceil(used[1] / 64) * 64)}; WH = {0: (SIZE[0][0], H_[0]), 1: (SIZE[1][0], H_[1])}
# ---- texel utk baker
TP, TN, TI, TC = {0: [], 1: []}, {0: [], 1: []}, {0: [], 1: []}, {0: [], 1: []}
for i, (at, P, N) in enumerate(S.charts):
    B, A = P.shape[:2]; px, py, r = place[i]; ia, ib = np.meshgrid(np.arange(A), np.arange(B)); X, Y = (px + ib, py + ia) if r else (px + ia, py + ib); TP[at].append(P.reshape(-1, 3)); TN[at].append(N.reshape(-1, 3)); TI[at].append((Y * WH[at][0] + X).ravel()); TC[at].append(np.full(A * B, i))
meshes = []; out = {}
for k, ((node, mat, at), lst) in enumerate(sorted(S.keys.items())):
    P, N, UV, C = (np.concatenate([l[j] for l in lst]) for j in range(4)); off = np.cumsum([0] + [len(l[0]) for l in lst]); Fc = np.concatenate([l[4] + o for l, o in zip(lst, off)]); ci = np.concatenate([l[5] for l in lst]); L = np.concatenate([l[6] for l in lst])
    U1 = np.zeros((len(P), 2), np.float32)
    if at >= 0: g = ci >= 0; pl = place[np.maximum(ci, 0)]; W, Hh = WH[at]; lx = np.where(pl[:, 2] > 0, L[:, 1], L[:, 0]); ly = np.where(pl[:, 2] > 0, L[:, 0], L[:, 1]); U1[:, 0] = (pl[:, 0] + lx + .5) / W; U1[:, 1] = (pl[:, 1] + ly + .5) / Hh
    out.update({f'{k}_P': P, f'{k}_N': N, f'{k}_U': UV, f'{k}_V': U1, f'{k}_C': C, f'{k}_F': Fc}); meshes.append(dict(node=node, mat=mat, lm=at, v=len(P), t=len(Fc)))
for at in (0, 1): out.update({f'tp{at}': np.concatenate(TP[at]), f'tn{at}': np.concatenate(TN[at]), f'ti{at}': np.concatenate(TI[at]).astype(np.int32), f'tc{at}': np.concatenate(TC[at]).astype(np.int32)})
ws = S.pasangan; out['washi'] = np.array(ws, np.int32).reshape(-1, 2)
out['place'] = place; out['chdim'] = np.array([c[1].shape[:2] for c in S.charts], np.int32); out['chat'] = np.array([c[0] for c in S.charts], np.int32); np.savez('work/scene.npz', **out)
tc = S.terrain_chart; terr['z'] = [round(float(v), 3) for v in terr['z'].ravel()]; terr['lm'] = [int(v) for v in place[tc]] + [int(S.charts[tc][1].shape[1]), int(S.charts[tc][1].shape[0])]
json.dump(dict(meshes=meshes, atlas=[list(WH[0]), list(WH[1])], doors=S.doors, colliders=[[round(float(v), 3) for v in c] for c in S.colliders], floors=[[round(float(v), 3) for v in f] for f in S.floors], lamps=[[round(float(v), 4) for v in l] for l in S.lamps], terrain=terr, mirror=S.rect_mirror), open('work/world.json', 'w'))
print('total tri', S.tris, 'verteks', sum(m['v'] for m in meshes), 'mesh', len(meshes), 'pintu', len(S.doors), 'lampu', len(S.lamps), 'kolider', len(S.colliders), WH, round(time.time() - t0, 1), 's'); print(sorted({m['mat'] for m in meshes}))
