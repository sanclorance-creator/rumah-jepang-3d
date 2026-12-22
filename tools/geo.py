"""Pustaka geometri kecil: tiap permukaan punya UV tekstur (meter) + 'chart' lightmap sendiri.
Koordinat dunia: X timur, Y utara, Z atas (meter)."""
import numpy as np
from contextlib import contextmanager
rng = np.random.default_rng(20261222)
A3 = lambda *a: np.array(a, np.float64)

class Scene:
    def __init__(s):
        s.keys = {}; s.charts = []; s.colliders = []; s.floors = []; s.doors = []; s.lamps = []
        s.node = 'Rumah'; s.atlas = 0; s.R = np.eye(3); s.t = np.zeros(3); s.bakeoff = np.zeros(3)
        s.tint = (1., 1., 1.); s.tris = 0; s.pasangan = []; s._wq = None; s.dens = {0: .020, 1: .040}; s.nolm = False
    # ---- konteks
    @contextmanager
    def at(s, x=0, y=0, z=0, rot=0, R=None):
        R0, t0 = s.R, s.t; a = np.radians(rot); c, d = np.cos(a), np.sin(a)
        r = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]) if R is None else np.asarray(R, float)
        s.t = R0 @ A3(x, y, z) + t0; s.R = R0 @ r
        try: yield s
        finally: s.R, s.t = R0, t0
    @contextmanager
    def frame(s, o, ex, ey, ez):
        with s.at(*o, R=np.column_stack([ex, ey, ez])): yield s
    @contextmanager
    def into(s, node=None, atlas=None, tint=None, nolm=None):
        old = s.node, s.atlas, s.tint, s.nolm
        if node is not None: s.node = node
        if atlas is not None: s.atlas = atlas
        if tint is not None: s.tint = tint
        if nolm is not None: s.nolm = nolm
        try: yield s
        finally: s.node, s.atlas, s.tint, s.nolm = old
    # ---- dasar
    def chart(s, P, N):
        """P,N: (B,A,3) posisi & normal tiap texel (lokal)."""
        if s.nolm: return -1
        P = P @ s.R.T + s.t + s.bakeoff; N = N @ s.R.T
        s.charts.append((s.atlas, P.astype(np.float32), N.astype(np.float32))); return len(s.charts) - 1
    def planar(s, o, U, V, N, d=None):
        d = d or s.dens[s.atlas]; lu, lv = np.linalg.norm(U), np.linalg.norm(V)
        A, B = max(2, int(np.ceil(lu / d)) + 1), max(2, int(np.ceil(lv / d)) + 1)
        a = np.linspace(0, 1, A)[None, :, None]; b = np.linspace(0, 1, B)[:, None, None]
        P = o + a * U + b * V; c = s.chart(P, np.broadcast_to(N, P.shape))
        return c, A, B
    def add(s, mat, P, N, UV, F, c, L, col=None):
        P = np.asarray(P, float) @ s.R.T + s.t; N = np.asarray(N, float) @ s.R.T
        k = (s.node, mat, s.atlas if c is not None and np.max(c) >= 0 else -1)
        F = np.asarray(F, np.int32); fa, fb, fc = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]      # samakan arah muka dg normal
        bad = np.einsum('ij,ij->i', np.cross(fb - fa, fc - fa), N[F[:, 0]] + N[F[:, 1]] + N[F[:, 2]]) < 0
        if bad.any(): F = F.copy(); F[bad] = F[bad][:, ::-1]
        n = len(P); C = np.empty((n, 3), np.float32); C[:] = s.tint if col is None else col
        s.keys.setdefault(k, []).append((P.astype(np.float32), N.astype(np.float32), np.asarray(UV, np.float32), C,
            np.asarray(F, np.int32), np.broadcast_to(np.asarray(c, np.int32), (n,)).copy(), np.asarray(L, np.float32)))
        s.tris += len(F)
    # ---- persegi datar
    def quad(s, mat, o, U, V, N=None, uv0=(0, 0), uvswap=False, d=None, ch=None, col=None, uvrect=None):
        o, U, V = map(lambda q: np.asarray(q, float), (o, U, V))
        if N is None: N = np.cross(U, V)
        N = np.asarray(N, float) / np.linalg.norm(N); lu, lv = np.linalg.norm(U), np.linalg.norm(V)
        P = np.array([o, o + U, o + U + V, o + V])
        uv = np.array([[0, 0], [lu, 0], [lu, lv], [0, lv]]) if uvrect is None else np.array([[uvrect[0], uvrect[1]], [uvrect[2], uvrect[1]], [uvrect[2], uvrect[3]], [uvrect[0], uvrect[3]]], float)
        if uvswap: uv = uv[:, ::-1]
        uv = uv + uv0
        F = [[0, 1, 2], [0, 2, 3]] if np.dot(np.cross(U, V), N) > 0 else [[0, 2, 1], [0, 3, 2]]
        if ch is None:
            c, A, B = s.planar(o, U, V, N, d); L = [[0, 0], [A - 1, 0], [A - 1, B - 1], [0, B - 1]]
        else:
            c, A, B, co, cu, cv = ch; q = P - co
            L = np.c_[(q @ cu) / (cu @ cu) * (A - 1), (q @ cv) / (cv @ cv) * (B - 1)]
        s.add(mat, P, np.tile(N, (4, 1)), uv, F, c, L, col)
        if mat in ('washi', 'kaca_buram') and ch is None and col is None and c >= 0: s._pasang(c)
    def _pasang(s, c):      # dua muka kertas dibuat berurutan: catat sebagai pasangan tembus cahaya
        if s._wq is None: s._wq = c
        else: assert s.charts[s._wq][1].shape == s.charts[c][1].shape; s.pasangan.append((s._wq, c)); s._wq = None
    def share(s, o, U, V, N, d=None):
        o, U, V = map(lambda q: np.asarray(q, float), (o, U, V))
        c, A, B = s.planar(o, U, V, np.asarray(N, float), d); return (c, A, B, o, U, V)
    # ---- balok (dengan tepi tumpul)
    def box(s, mat, x0, y0, z0, x1, y1, z1, b=0., skip='', grain=None, d=None, col=None, solid=False, wuv=False):
        lo, hi = A3(min(x0, x1), min(y0, y1), min(z0, z1)), A3(max(x0, x1), max(y0, y1), max(z0, z1)); sz = hi - lo
        b = min(b, sz.min() * .45); g = int(np.argmax(sz)) if grain is None else 'xyz'.index(grain)
        r = np.zeros(3) if wuv else rng.random(3) * 7; faces = {}; names = {'-x': (0, -1), '+x': (0, 1), '-y': (1, -1), '+y': (1, 1), '-z': (2, -1), '+z': (2, 1)}
        sk = [names[skip[i:i + 2]] for i in range(0, len(skip), 2)]
        Ps, Ns, Us, Fs, Cs, Ls = [], [], [], [], [], []; nv = 0
        for ax in range(3):
            p, q = (ax + 1) % 3, (ax + 2) % 3
            for sg in (-1, 1):
                if (ax, sg) in sk: continue
                N = np.zeros(3); N[ax] = sg; o = lo.copy(); o[ax] = hi[ax] if sg > 0 else lo[ax]
                U = np.zeros(3); U[p] = sz[p]; V = np.zeros(3); V[q] = sz[q]
                c, A, B = s.planar(o, U, V, N, d); faces[(ax, sg)] = (c, A, B)
                pc = np.array([[lo[p] + b, lo[q] + b], [hi[p] - b, lo[q] + b], [hi[p] - b, hi[q] - b], [lo[p] + b, hi[q] - b]])
                P = np.empty((4, 3)); P[:, ax] = o[ax]; P[:, p] = pc[:, 0]; P[:, q] = pc[:, 1]
                a = (p, q) if g == p else (q, p) if g == q else (p, q)
                Ps.append(P); Ns.append(np.tile(N, (4, 1))); Us.append(np.c_[P[:, a[0]] + r[a[0]], P[:, a[1]] + r[a[1]]])
                F = np.array([[0, 1, 2], [0, 2, 3]]) if sg > 0 else np.array([[0, 2, 1], [0, 3, 2]])
                Fs.append(F + nv); Cs.append(np.full(4, c)); nv += 4
                Ls.append(np.c_[(P[:, p] - lo[p]) / sz[p] * (A - 1), (P[:, q] - lo[q]) / sz[q] * (B - 1)])
        if b > 0:
            for a1 in range(3):
                a2 = (a1 + 1) % 3; e = (a1 + 2) % 3
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        f1, f2 = (a1, s1), (a2, s2); ref = f1 if f1 in faces else f2
                        if ref not in faces: continue
                        P = np.empty((4, 3)); N = np.zeros((4, 3))
                        w1 = hi[a1] if s1 > 0 else lo[a1]; w2 = hi[a2] if s2 > 0 else lo[a2]
                        P[0, a1] = P[1, a1] = w1; P[0, a2] = P[1, a2] = w2 - s2 * b; P[2, a2] = P[3, a2] = w2; P[2, a1] = P[3, a1] = w1 - s1 * b
                        P[0, e] = P[3, e] = lo[e] + b; P[1, e] = P[2, e] = hi[e] - b; N[:2, a1] = s1; N[2:, a2] = s2
                        out = np.zeros(3); out[a1] = s1; out[a2] = s2
                        F = np.array([[0, 1, 2], [0, 2, 3]]) if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), out) > 0 else np.array([[0, 2, 1], [0, 3, 2]])
                        c, A, B = faces[ref]; ax = ref[0]; p, q = (ax + 1) % 3, (ax + 2) % 3
                        uv = np.c_[P[:, e] + r[e], P[:, a1] + r[a1]] if g == e else np.c_[P[:, g] + r[g], P[:, e] + r[e]]
                        Ps.append(P); Ns.append(N); Us.append(uv); Fs.append(F + nv); Cs.append(np.full(4, c)); nv += 4
                        Ls.append(np.c_[(P[:, p] - lo[p]) / sz[p] * (A - 1), (P[:, q] - lo[q]) / sz[q] * (B - 1)])
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz_ in (-1, 1):
                        sgn = (sx, sy, sz_); av = [(i, sgn[i]) for i in range(3) if (i, sgn[i]) in faces]
                        if not av: continue
                        cor = np.array([hi[i] if sgn[i] > 0 else lo[i] for i in range(3)]); P = np.tile(cor - np.array(sgn) * b, (3, 1)); N = np.zeros((3, 3))
                        for i in range(3): P[i, i] = cor[i]; N[i, i] = sgn[i]
                        F = np.array([[0, 1, 2]]) if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), sgn) > 0 else np.array([[0, 2, 1]])
                        c, A, B = faces[av[0]]; ax = av[0][0]; p, q = (ax + 1) % 3, (ax + 2) % 3
                        Ps.append(P); Ns.append(N); Us.append(np.c_[P[:, g] + r[g], P[:, (g + 1) % 3] + r[(g + 1) % 3]]); Fs.append(F + nv); Cs.append(np.full(3, c)); nv += 3
                        Ls.append(np.c_[(P[:, p] - lo[p]) / sz[p] * (A - 1), (P[:, q] - lo[q]) / sz[q] * (B - 1)])
        s.add(mat, np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Us), np.concatenate(Fs), np.concatenate(Cs), np.concatenate(Ls), col)
        if solid: s.solid(*lo, *hi)
    def cbox(s, mat, cx, cy, z0, w, dp, h, **k): s.box(mat, cx - w / 2, cy - dp / 2, z0, cx + w / 2, cy + dp / 2, z0 + h, **k)
    def beam(s, mat, p0, p1, w, h, up=(0, 0, 1), b=.006, ext=0, **k):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); ex = p1 - p0; L = np.linalg.norm(ex); ex /= L
        if abs(ex @ np.asarray(up, float)) > .999: up = (0, 1, 0)
        ey = np.cross(up, ex); ey /= np.linalg.norm(ey); ez = np.cross(ex, ey)
        with s.frame(p0, ex, ey, ez): s.box(mat, -ext, -w / 2, -h / 2, L + ext, w / 2, h / 2, b=b, **k)
    def solid(s, x0, y0, z0, x1, y1, z1, door=None):
        c = s.R @ A3((x0 + x1) / 2, (y0 + y1) / 2, 0) + s.t; ang = np.arctan2(s.R[1, 0], s.R[0, 0])
        s.colliders.append([*c[:2], abs(x1 - x0) / 2, abs(y1 - y0) / 2, ang, z0 + s.t[2], z1 + s.t[2]] + ([door] if door is not None else []))
    def floor(s, x0, y0, x1, y1, z):
        a = s.R @ A3(x0, y0, z) + s.t; b = s.R @ A3(x1, y1, z) + s.t
        s.floors.append([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), a[2]])
    # ---- grid melengkung (1 texel lightmap per simpul)
    def grid(s, mat, P, UV=None, N=None, wrap=False, flip=False, col=None, lm=True, uvs=(1, 1)):
        P = np.asarray(P, float); B, A = P.shape[:2]
        if N is None:
            if wrap:
                Q = P[:, :-1]; du = np.roll(Q, -1, 1) - np.roll(Q, 1, 1); du = np.concatenate([du, du[:, :1]], 1)
            else: du = np.gradient(P, axis=1)
            N = np.cross(du, np.gradient(P, axis=0)); l = np.linalg.norm(N, axis=2, keepdims=True); bad = l[..., 0] < 1e-9
            N = N / np.maximum(l, 1e-9)
            if bad.any():
                for j in np.where(bad.any(1))[0]:
                    jj = 1 if j == 0 else B - 2 if j == B - 1 else j; m = N[jj].mean(0); N[j][bad[j]] = m / (np.linalg.norm(m) + 1e-9)
            if flip: N = -N
        if UV is None:
            lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[B // 2], axis=0), axis=1))]); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, A // 3], axis=0), axis=1))])
            UV = np.dstack(np.meshgrid(lu * uvs[0], lv * uvs[1]))
        i = np.arange(A - 1)[None] + np.arange(B - 1)[:, None] * A; i = i.ravel()
        F = np.concatenate([np.c_[i, i + 1, i + A + 1], np.c_[i, i + A + 1, i + A]]); 
        if flip: F = F[:, ::-1]
        a, b, c = (P.reshape(-1, 3)[F[:, k]] for k in range(3)); F = F[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10]
        c = s.chart(P, N) if lm else -1; L = np.dstack(np.meshgrid(np.arange(A), np.arange(B))).reshape(-1, 2)
        if mat == 'washi' and c >= 0: s._pasang(c)
        if col is not None and np.ndim(col) == 3: col = np.asarray(col).reshape(-1, 3)
        s.add(mat, P.reshape(-1, 3), N.reshape(-1, 3), np.asarray(UV).reshape(-1, 2), F, c, L, col)
    def lathe(s, mat, prof, seg=20, cx=0, cy=0, z=0, col=None, sx=1, sy=1, uvs=(1, 1)):
        prof = np.asarray(prof, float); a = np.linspace(0, 2 * np.pi, seg + 1)
        P = np.stack([cx + prof[:, :1] * np.cos(a) * sx, cy + prof[:, :1] * np.sin(a) * sy, z + np.repeat(prof[:, 1:2], seg + 1, 1)], 2); s.grid(mat, P, wrap=True, col=col, uvs=uvs)
    def cyl(s, mat, p0, p1, r0, r1=None, seg=12, cap=True, col=None, rows=2):
        r1 = r0 if r1 is None else r1; p0, p1 = np.asarray(p0, float), np.asarray(p1, float); ez = p1 - p0; L = np.linalg.norm(ez); ez /= L
        ex = np.cross(ez, [0, 0, 1] if abs(ez[2]) < .9 else [1, 0, 0]); ex /= np.linalg.norm(ex); ey = np.cross(ez, ex)
        with s.frame(p0, ex, ey, ez):
            t = np.linspace(0, 1, rows); s.lathe(mat, np.c_[r0 + (r1 - r0) * t, L * t], seg, col=col)
            if cap: s.lathe(mat, [[0, L], [r1, L]][::-1], seg, col=col); s.lathe(mat, [[0, 0], [r0, 0]], seg, col=col)
    def tube(s, mat, pts, rad, seg=8, col=None, uvs=(1, 1), lm=True):
        pts = np.asarray(pts, float); n = len(pts); rad = np.broadcast_to(rad, (n,)); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        up = A3(0, 0, 1) if abs(T[0][2]) < .9 else A3(1, 0, 0); X = np.cross(T[0], up); X /= np.linalg.norm(X); P = []; a = np.linspace(0, 2 * np.pi, seg + 1)
        for i in range(n):
            X = X - T[i] * (X @ T[i]); X /= np.linalg.norm(X); Y = np.cross(T[i], X); P.append(pts[i] + rad[i] * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y))
        s.grid(mat, np.array(P), wrap=True, col=col, uvs=uvs, lm=lm)
    def pillow(s, mat, cx, cy, z, w, dp, h, e=.42, e2=.55, seg=20, rows=10, col=None, puff=0., uvs=(1, 1), res=.055):
        """bantal / alas duduk: kotak bersudut bulat dengan grid rata (atau elipsoid bila e>=.6)."""
        if e >= .6:
            a = np.linspace(-np.pi, np.pi, seg + 1); b = np.linspace(-np.pi / 2, np.pi / 2, rows + 1)[:, None]; f = lambda x, p: np.sign(x) * np.abs(x) ** p
            x = f(np.cos(b), e2) * f(np.cos(a), e); y = f(np.cos(b), e2) * f(np.sin(a), e); zz = f(np.sin(b), .8) * np.ones_like(a)
            P = np.stack([cx + x * w / 2, cy + y * dp / 2, z + h / 2 + zz * h / 2], 2); s.grid(mat, P, UV=np.dstack([P[..., 0], P[..., 1]]), wrap=True, col=col); return
        H = np.array([w, dp, h]) / 2; r = min(H.min() * .98, h * (.5 if h < .2 else .34) + .002); rk = min(H[0], H[1]) * (.16 + e * .55); I = H - r
        def f(q):       # q: titik di kubus [-H,H] -> permukaan bulat + normal
            c = np.clip(q, -I, I); d = q - c; l = np.linalg.norm(d, axis=-1, keepdims=True); n = d / np.maximum(l, 1e-9); p = c + n * r
            u, v = p[..., 0] / H[0], p[..., 1] / H[1]; k2 = max(0., rk - r) / min(H[0], H[1])        # sudut denah dibuat lebih lembut
            co = np.clip(np.abs(u) - (1 - 2.2 * k2), 0, None) * np.clip(np.abs(v) - (1 - 2.2 * k2), 0, None) / max(1e-6, (2.2 * k2) ** 2); p[..., 0] *= 1 - .10 * co; p[..., 1] *= 1 - .10 * co
            u, v = np.clip(p[..., 0] / H[0], -1, 1), np.clip(p[..., 1] / H[1], -1, 1); g_ = ((1 - u ** 2) * (1 - v ** 2)); pf = puff * .55 * h; bz = np.sign(n[..., 2]) * np.abs(n[..., 2]) ** .5
            p[..., 2] += bz * pf * (g_ ** .8 - .55); gx, gy = pf * .8 * np.maximum(g_, 1e-3) ** -.2 * (-2 * u / H[0]) * (1 - v ** 2), pf * .8 * np.maximum(g_, 1e-3) ** -.2 * (-2 * v / H[1]) * (1 - u ** 2); t = np.abs(n[..., 2]); n = n.copy(); n[..., 0] -= gx * t; n[..., 1] -= gy * t; return p, n / np.linalg.norm(n, axis=-1, keepdims=True)
        def sm(a, m):   # titik grid: rapat di sudut bulat, rata di tengah
            i, hh = I[a], H[a]; t = np.sin(np.linspace(0, np.pi / 2, 4)) * r; mid = np.linspace(-i, i, m + 1); return np.concatenate([-(i + r * np.tan(np.linspace(np.pi / 4, 0, 4))[:-1]), mid, i + r * np.tan(np.linspace(0, np.pi / 4, 4))[1:]])
        for ax in range(3):
            p_, q_ = (ax + 1) % 3, (ax + 2) % 3; A, B = sm(p_, max(1, int(round(2 * I[p_] / res)))), sm(q_, max(1, int(round(2 * I[q_] / res))))
            for sg in (-1, 1):
                if ax == 2 and sg < 0 and h > .12 and puff == 0: continue
                Q = np.empty((len(B), len(A), 3)); Q[..., ax] = sg * (I[ax] + r); Q[..., p_] = A[None]; Q[..., q_] = B[:, None]; P, N = f(Q); P = P + [cx, cy, z + H[2]]
                uv = np.dstack([P[..., p_], P[..., q_]]) if ax == 2 else np.dstack([P[..., 1 - ax], P[..., 2]]); s.grid(mat, P, UV=uv, N=N, col=col)
    # ---- papan berjajar di bidang lokal XY (normal +Z), satu chart bersama
    def boards(s, mat, x0, y0, x1, y1, w, along='x', ln=1.82, gap=.0025, var=.10, base='gelap', d=None, stagger=True, z=0):
        U, V = A3(x1 - x0, 0, 0), A3(0, y1 - y0, 0); ch = s.share(A3(x0, y0, z), U, V, A3(0, 0, 1), d)
        if base: s.quad(base, A3(x0, y0, z - .003), U, V, A3(0, 0, 1), ch=ch)
        a0, a1, b0, b1 = (x0, x1, y0, y1) if along == 'x' else (y0, y1, x0, x1)
        nb = max(1, int(round((b1 - b0) / w))); w = (b1 - b0) / nb
        for i in range(nb):
            p = a0 - (rng.random() * ln if stagger else 0)
            while p < a1 - 1e-6:
                q0, q1 = max(p, a0), min(p + ln, a1); p += ln
                if q1 - q0 < .01: continue
                r = rng.random(2) * 9; v = 1 + rng.normal(0, var); c = np.clip(np.array([v, v * (1 + rng.normal(0, .015)), v * (1 + rng.normal(0, .025))]), .5, 1.0 if var < .12 else 1.0)
                g0, g1 = b0 + i * w + gap / 2, b0 + (i + 1) * w - gap / 2
                if along == 'x': s.quad(mat, A3(q0 + gap / 2, g0, z), A3(q1 - q0 - gap, 0, 0), A3(0, g1 - g0, 0), A3(0, 0, 1), uv0=r, ch=ch, col=c * np.array(s.tint))
                else: s.quad(mat, A3(g0, q0 + gap / 2, z), A3(g1 - g0, 0, 0), A3(0, q1 - q0 - gap, 0), A3(0, 0, 1), uv0=r, uvswap=True, ch=ch, col=c * np.array(s.tint))
    def lamp(s, x, y, z, r, rgb): p = s.R @ A3(x, y, z) + s.t; s.lamps.append([*p, r, *rgb])
    # ---- pintu geser
    @contextmanager
    def door(s, id, slide, open0, label):
        """bangun panel pada posisi tertutup; slide = vektor geser (lokal) saat terbuka penuh."""
        sv = s.R @ A3(*slide); old = s.node, s.bakeoff; s.node = 'Pintu ' + id; s.bakeoff = sv * open0
        s.doors.append(dict(id=id, node=s.node, slide=[round(float(v), 4) for v in sv], open0=open0, label=label))
        try: yield len(s.doors) - 1
        finally: s.node, s.bakeoff = old
