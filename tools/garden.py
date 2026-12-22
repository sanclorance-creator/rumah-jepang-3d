"""Taman: tanah berbukit, kolam, kerikil, batu, lentera, pohon, bambu, pagar, gerbang."""
import numpy as np
from geo import A3, rng
from house import S, F, X0, X1, X2, X3, X4, Y0, Y1, Y2, Y3, DK, surf, tiles, underside, ridge
from interior import card, lampu
GX0, GX1, GY0, GY1 = -7., 26., -15., 13.5            # batas kebun
PC = (13.7, -7.3)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pond_r(th): return 1 + .16 * np.sin(2 * th + .6) + .10 * np.sin(3 * th + 2.1) + .05 * np.sin(5 * th)
def pond_d(x, y):
    """<1 di dalam kolam."""
    dx, dy = (x - PC[0]) / 3.3, (y - PC[1]) / 2.05; return np.hypot(dx, dy) / pond_r(np.arctan2(dy, dx))
KX0, KX1, KY0, KY1 = -5.2, 4.9, -7.0, -2.25          # hamparan kerikil
def height(x, y):
    g = lambda cx, cy, h, r, k=1.: h * np.exp(-(((x - cx) / r) ** 2 + ((y - cy) * k / r) ** 2))
    h = g(21.8, -9.5, 1.15, 3.1) + g(18.2, -12.6, .70, 2.6) + g(-4.6, -11.6, .85, 2.7) + g(.6, -12.7, .35, 2.2) + g(23.4, -3.4, .45, 2.2) + g(10.4, -13.2, .40, 2.4)
    h = h + .035 * np.sin(x * .9 + y * .5) * np.sin(y * .8 - x * .3)
    house = np.maximum(np.maximum(-2.2 - x, x - 20.9), np.maximum(-3.2 - y, y - 10.6)); h = h * ss(.0, 2.4, house)
    kar = np.maximum(np.maximum(KX0 - x, x - KX1), np.maximum(KY0 - y, y - KY1)); h = h * ss(.1, 1.3, kar)
    h = h * ss(.5, 1.6, np.abs(x - path_x(y))) if True else h
    d = pond_d(x, y); h = h * ss(1.0, 1.5, d) - .62 * (1 - ss(.80, 1.04, d)); return h
def path_x(y): return 6.83 + .75 * np.sin((np.asarray(y) + 3.0) * .62) * ss(-3.2, -5.2, y)
def path_pts():
    P = []; y = -3.35
    while y > -13.6: P.append((float(path_x(y)), y)); y -= .68
    Q = [(7.35, -5.6), (8.05, -5.25), (8.75, -4.75), (9.45, -4.2), (10.1, -3.6), (10.7, -3.0), (11.15, -2.4)]        # cabang ke engawa ruang keluarga
    R = [(9.75, -4.75), (10.5, -4.9), (11.25, -4.85), (12.0, -4.7), (12.45, -4.6)]                                   # cabang ke jembatan
    T = [(12.6, -10.05), (13.1, -10.6), (13.8, -11.0), (14.6, -11.2)]
    V = [(3.3, -2.6)]
    return P, Q, R + T, V
def rock(x, y, z, sx, sy, sz, seed, rot=0, mat='batu', seg=22, rows=13, solid=True, amp=.16):
    q = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, seg + 1); b = np.linspace(-np.pi / 2, np.pi / 2, rows)[:, None]; n = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b) * np.ones_like(a)], 2); r = np.ones(n.shape[:2])
    for i in range(16): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); k = q.uniform(.55, .95); t = n @ d; r = np.minimum(r, np.where(t > k, k / np.maximum(t, 1e-3), 9))
    for i in range(6): d = q.normal(0, 1, 3) * (1.5 + i); r += amp * .35 / (1 + i) * np.sin(n @ d + q.uniform(0, 6))
    r[:, -1] = r[:, 0]; r[0] = r[0].mean(); r[-1] = r[-1].mean(); P = n * r[..., None] * [sx, sy, sz]
    with S.at(x, y, z, rot): ru = np.repeat((np.linspace(0, 1, seg + 1) * 2 * np.pi * (sx + sy) / 2)[None], rows, 0); rv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; S.grid(mat, P, wrap=True, UV=np.dstack([ru + seed % 7, np.repeat(rv[:, None], seg + 1, 1)]))
    if solid: S.solid(x - sx * .8, y - sy * .8, z - .5, x + sx * .8, y + sy * .8, z + sz) if rot == 0 else S.solid(x - min(sx, sy) * .8, y - min(sx, sy) * .8, z - .5, x + min(sx, sy) * .8, y + min(sx, sy) * .8, z + sz)
def lantern(x, y, s=1., z=None):
    z = float(height(x, y)) if z is None else z; L = lambda pr, seg=6: S.lathe('batu', np.array(pr) * s, seg, x, y, z)
    L([[.30, -.1], [.30, .10], [.25, .15], [.12, .17]]); L([[.095, .16], [.085, .45], [.115, .47], [.115, .51], [.085, .53], [.095, .84]], 16); L([[.10, .82], [.24, .92], [.25, .98], [.16, .985]])
    for k in range(6): a = np.pi / 3 * k + np.pi / 6 * 0; S.cbox('batu', x + .135 * s * np.cos(a), y + .135 * s * np.sin(a), z + .98 * s, .06 * s, .06 * s, .24 * s, b=.006)
    S.lathe('lampu', np.array([[.105, .985], [.105, 1.215]]) * s, 6, x, y, z); L([[.17, 1.21], [.33, 1.235], [.345, 1.26], [.30, 1.29], [.14, 1.40], [.07, 1.42], [.075, 1.46], [.10, 1.50], [.075, 1.57], [0, 1.62]]); S.solid(x - .2, y - .2, z - 1, x + .2, y + .2, z + 1.5); lampu(x, y, z + 1.1 * s, .10, .55)
def tree(x, y, h, spread, seed, leaf, nleaf, size, z=None, trunk=.13, lean=(.15, .05), flat=.42, bark='kulit', solid=True, depth=4, node=None, batas=None):
    q = np.random.default_rng(seed); z = float(height(x, y)) if z is None else z; tips = []
    def grow(p, d, L, r, k):
        n = 6; pts = [p]; dd = d.copy()
        for i in range(n): dd = dd + q.normal(0, .13, 3) + A3(0, 0, .03 if k < 2 else .015); dd /= np.linalg.norm(dd); pts.append(pts[-1] + dd * L / n)
        pts = np.array(pts); S.tube(bark, pts, np.linspace(r, r * .62, n + 1), max(5, 10 - 2 * k)); 
        if k >= 2: tips.extend([pts[j] for j in range(2, n + 1)])
        if k >= depth: return
        m = (3, 3, 3, 2)[min(k, 3)]; a0 = q.uniform(0, 6.28)
        for i in range(m):
            a = a0 + 2 * np.pi * i / m + q.uniform(-.4, .4); side = np.cross(dd, [np.cos(a), np.sin(a), .3]); side /= np.linalg.norm(side); nd = dd * (.62 if k else .55) + side * (.85 if k else .75); nd[2] = nd[2] * (.75 if k else 1) + (.10 if k else .3); nd /= np.linalg.norm(nd)
            grow(pts[-1 - (i > 0 and k > 0)], nd, L * q.uniform(.62, .80) * (spread if k == 0 else 1), r * .60, k + 1)
    grow(A3(x, y, z - .1), A3(*lean, 1) / np.linalg.norm([*lean, 1]), h * .40, trunk, 0); tips = np.array(tips); S.solid(x - trunk, y - trunk, z - .5, x + trunk, y + trunk, z + 2) if solid else None
    nm = S.node
    for i in range(nleaf):
        p = tips[q.integers(len(tips))] + q.normal(0, 1, 3) * [.17, .17, .09]; n = q.normal(0, 1, 3) * [flat, flat, 1]; n[2] = abs(n[2]) + .25; n /= np.linalg.norm(n); a = np.cross(n, q.normal(0, 1, 3)); a /= np.linalg.norm(a); b = np.cross(n, a); s = size * q.uniform(.7, 1.2)
        P = np.array([p + (-a - b) * s / 2, p + (a - b) * s / 2, p + (a + b) * s / 2, p + (-a + b) * s / 2]); c = tips.mean(0); nn = (p - c) / [1, 1, .6]; nn = nn / (np.linalg.norm(nn) + .3) + n * .5 + A3(0, 0, .4); nn /= np.linalg.norm(nn); v = q.uniform(.78, 1)
        if batas:      # digeser ke dalam supaya daun tidak menembus dinding dan pagar
            for ax, lo, hi in ((0, batas[0], batas[2]), (1, batas[1], batas[3] if P[:, 2].min() < batas[4] else 99.)): P[:, ax] += max(0, lo - P[:, ax].min()) - max(0, P[:, ax].max() - hi)
        S.add(leaf, P, np.tile(nn, (4, 1)), [[0, 1], [1, 1], [1, 0], [0, 0]], [[0, 1, 2], [0, 2, 3]], -1, np.zeros((4, 2)), (v, v, v))
def shrub(x, y, r, h, seed, mat='daun_semak', z=None, solid=True, core=True):
    q = np.random.default_rng(seed); z = float(height(x, y)) if z is None else z
    if core: rock(x, y, z + h * .35, r * .80, r * .80, h * .52, seed, mat='inti_semak', seg=16, rows=9, solid=False, amp=.10)
    for i in range(int(150 * r * r / .3) + 34):
        u = q.normal(0, 1, 3); u[2] = abs(u[2]) * 1.0 + .02; u /= np.linalg.norm(u); p = A3(x, y, z + h * .30) + u * [r * .86, r * .86, h * .62]; n = u + q.normal(0, .35, 3); n /= np.linalg.norm(n); a = np.cross(n, q.normal(0, 1, 3)); a /= np.linalg.norm(a); b = np.cross(n, a); s = q.uniform(.26, .40) * min(1.2, .55 + r)
        P = np.array([p + (-a - b) * s / 2, p + (a - b) * s / 2, p + (a + b) * s / 2, p + (-a + b) * s / 2]); v = (.70 + .30 * u[2]) * q.uniform(.85, 1); S.add(mat, P, np.tile(u, (4, 1)), [[0, 1], [1, 1], [1, 0], [0, 0]], [[0, 1, 2], [0, 2, 3]], -1, np.zeros((4, 2)), (v, v, v))
    if solid: S.solid(x - r * .72, y - r * .72, z - .5, x + r * .72, y + r * .72, z + h)
def bamboo(x0, y0, x1, y1, n, seed, h=(4.2, 6.4)):
    q = np.random.default_rng(seed); P = []
    for _ in range(4000):
        p = q.uniform([x0, y0], [x1, y1])
        if all(np.hypot(*(p - o)) > .24 for o in P): P.append(p)
        if len(P) >= n: break
    for x, y in P:
        z = float(height(x, y)); H = q.uniform(*h); r = q.uniform(.022, .038); a = q.uniform(0, 6.28); L = q.uniform(.02, .09); m = int(H / .32); t = np.linspace(0, 1, m * 2 + 1); pts = np.c_[x + np.cos(a) * L * H * t ** 2, y + np.sin(a) * L * H * t ** 2, z + H * t]; rr = r * (1 - .72 * t); rr[::2] *= 1.13; c = q.uniform(.8, 1); S.tube('bambu', pts, rr, 7, col=(c * q.uniform(.85, 1), c, c * .9)); S.solid(x - .05, y - .05, z - .5, x + .05, y + .05, z + 2)
        for i in range(int(q.integers(11, 17))):
            k = q.uniform(.38, 1.); p = A3(np.interp(k, t, pts[:, 0]), np.interp(k, t, pts[:, 1]), np.interp(k, t, pts[:, 2])); b = q.uniform(0, 6.28); d = A3(np.cos(b), np.sin(b), .15); s = q.uniform(.55, .95) * (1.15 - .4 * k); up = A3(0, 0, 1); side = np.cross(d, up); side = side / np.linalg.norm(side) * np.cos(.5) + up * q.uniform(-.5, .5); side /= np.linalg.norm(side); o = p - d * .02; dv = A3(d[0], d[1], -q.uniform(.15, .7)); dv /= np.linalg.norm(dv)
            Q = np.array([o - side * s / 2, o + side * s / 2, o + side * s / 2 + dv * s, o - side * s / 2 + dv * s]); nn = np.cross(side, dv); nn = nn * np.sign(nn[2] + 1e-6) + A3(0, 0, .6) + d * .4; nn /= np.linalg.norm(nn); v = q.uniform(.75, 1); S.add('daun_bambu', Q, np.tile(nn, (4, 1)), [[0, .12], [1, .12], [1, .95], [0, .95]], [[0, 1, 2], [0, 2, 3]], -1, np.zeros((4, 2)), (v, v, v))
def terrain():
    st = .25; xs, ys = np.arange(GX0 - 1, GX1 + 1 + st / 2, st), np.arange(GY0 - 1, GY1 + 1 + st / 2, st); X, Y = np.meshgrid(xs, ys); Z = height(X, Y); P = np.dstack([X, Y, Z])
    d = .10; xa, ya = np.linspace(xs[0], xs[-1], int((xs[-1] - xs[0]) / d) + 1), np.linspace(ys[0], ys[-1], int((ys[-1] - ys[0]) / d) + 1); XA, YA = np.meshgrid(xa, ya); ZA = height(XA, YA); gy, gx = np.gradient(ZA, d); N = np.dstack([-gx, -gy, np.ones_like(gx)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    S.node = 'Tanah'; ZC = ZA + .02; ins = (XA > X0) & (XA < X4) & (YA > 0) & (YA < Y3) & ~((XA > X1) & (XA < X2) & (YA > Y2)); c = S.chart(np.dstack([XA, YA, ZC]), N); gyy, gxx = np.gradient(Z, st); NN = np.dstack([-gxx, -gyy, np.ones_like(gxx)]); NN /= np.linalg.norm(NN, axis=2, keepdims=True); A, B = len(xs), len(ys)
    i = (np.arange(A - 1)[None] + np.arange(B - 1)[:, None] * A).ravel(); Fc = np.concatenate([np.c_[i, i + 1, i + A + 1], np.c_[i, i + A + 1, i + A]]); L = np.c_[(X.ravel() - xs[0]) / (xs[-1] - xs[0]) * (len(xa) - 1), (Y.ravel() - ys[0]) / (ys[-1] - ys[0]) * (len(ya) - 1)]
    S.terrain_chart = c; S.add('tanah', P.reshape(-1, 3), NN.reshape(-1, 3), P.reshape(-1, 3)[:, :2], Fc, c, L); return dict(x0=float(xs[0]), y0=float(ys[0]), st=st, nx=A, ny=B, z=Z)
def raked(path):
    """tekstur kerikil bergaris sapu mengikuti batu."""
    import cv2; W, H = 2048, 964; X, Y = np.meshgrid(np.linspace(KX0, KX1, W), np.linspace(KY1, KY0, H)); wl = .115; d = 1e9 * np.ones_like(X)
    for x, y, a, b in ISL: d = np.minimum(d, (np.hypot((x - X) / a, (y - Y) / b) - 1) * min(a, b))
    ring = ss(.62, .50, d); f = np.where(d < .56, d / wl, (Y - KY0) / wl); h = .5 + .5 * np.cos(2 * np.pi * f); q = np.random.default_rng(2); nz = cv2.GaussianBlur(q.random((H, W)).astype(np.float32), (0, 0), .9); nz = (nz - nz.mean()) / nz.std(); hh = h * 1.0 + nz * .16
    dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)); dy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0)); N = np.dstack([-dx * 1.7, dy * 1.7, np.ones_like(hh)]); N /= np.linalg.norm(N, axis=2, keepdims=True); v = .60 + .16 * h + .055 * nz; c = np.dstack([v * 1.02, v, v * .955])
    cv2.imwrite(path + '/raked.jpg', (np.clip(c, 0, 1) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); cv2.imwrite(path + '/raked_n.jpg', ((N * .5 + .5) * 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
ISL = [(-2.9, -4.3, 1.05, .78), (.75, -5.5, .72, .55), (3.4, -4.0, .55, .45)]
def karesansui():
    S.node = 'Taman Kerikil'; o = A3(KX0, KY0, .035); S.quad('kerikil_sapu', o, A3(KX1 - KX0, 0, 0), A3(0, KY1 - KY0, 0), uvrect=(0, 1, 1, 0), d=.07); S.floor(KX0, KY0, KX1, KY1, .035); q = np.random.default_rng(6)
    for a, b, n in (((KX0, KY0), (KX1, KY0), 26), ((KX1, KY0), (KX1, KY1), 12), ((KX1, KY1), (KX0, KY1), 26), ((KX0, KY1), (KX0, KY0), 12)):
        a, b = A3(*a, 0), A3(*b, 0); an = np.degrees(np.arctan2(*(b - a)[[1, 0]]))
        for i in range(n): 
            p = a + (b - a) * (i + .5) / n; l = np.linalg.norm(b - a) / n
            with S.at(*p, rot=an + q.normal(0, 1.5)): S.cbox('batu', 0, 0, -.1, l - .012, .13, .185 + q.uniform(-.01, .01), b=.022, d=.09)
    for (x, y, a, b), rs in zip(ISL, (((0, .1, .55, .42, .95, 1), (.55, -.15, .34, .30, .48, 2), (-.52, -.12, .40, .28, .34, 3)), ((0, .05, .40, .33, .55, 4), (-.36, -.1, .22, .2, .26, 5)), ((0, 0, .30, .26, .40, 7),))):
        t = np.linspace(0, 2 * np.pi, 37); k = np.linspace(1, 0, 8)[:, None]; w = 1 + .06 * np.sin(3 * t + x) + .04 * np.sin(5 * t); P = np.stack([x + a * k * w * np.cos(t), y + b * k * w * np.sin(t), .03 + .11 * (1 - k ** 2.4) * np.ones_like(t)], 2); S.grid('lumut', P, wrap=True, UV=P[..., :2])
        for dx, dy, sx, sy, sz, sd in rs: rock(x + dx, y + dy, .06, sx, sy, sz, sd + 40)
def pond():
    S.node = 'Kolam'; th = np.linspace(0, 2 * np.pi, 65); R = pond_r(th); q = np.random.default_rng(12)
    with S.into(node='Air Kolam'): k = np.linspace(1.06, 0, 6)[:, None]; P = np.stack([PC[0] + 3.3 * R * k * np.cos(th), PC[1] + 2.05 * R * k * np.sin(th), np.full((6, 65), -.13)], 2); S.grid('air', P, UV=P[..., :2], N=np.broadcast_to(A3(0, 0, 1), P.shape), wrap=True, lm=False)
    a = 0.
    while a < 2 * np.pi - .06:
        r = float(pond_r(a)); s = q.uniform(.17, .34); x, y = PC[0] + 3.3 * r * 1.03 * np.cos(a), PC[1] + 2.05 * r * 1.03 * np.sin(a)
        if not (abs(x - 12.6) < .55): rock(x + q.normal(0, .03), y + q.normal(0, .03), q.uniform(-.13, -.04), s, s * q.uniform(.7, 1), s * q.uniform(.55, .95), int(q.integers(1e6)), rot=float(q.uniform(0, 360)), seg=14, rows=9)
        else: S.solid(x - .2, y - .2, -1, x + .2, y + .2, -.2)
        a += (s * 1.72) / np.hypot(3.3 * r * np.sin(a), 2.05 * r * np.cos(a))
    for x, y, sx, sy, sz, sd in ((16.75, -6.1, .55, .45, .85, 81), (17.2, -6.7, .38, .34, .45, 82), (10.6, -8.9, .50, .38, .50, 83), (14.9, -9.5, .42, .36, .62, 84)): rock(x, y, float(height(x, y)) + .05, sx, sy, sz, sd)
    # jembatan papan
    S.node = 'Jembatan'
    for i, (y0, y1, dx) in enumerate(((-6.75, -4.72, 0), (-8.35, -6.62, .34), (-9.95, -8.22, 0))):
        x = 12.6 + dx
        for j in (-1, 0, 1): S.box('kayu_engawa', x + j * .20 - .097, y0, .10, x + j * .20 + .097, y1, .155, b=.008, grain='y', d=.06)
        for y in (y0 + .12, y1 - .12): S.box(DK, x - .36, y - .05, .02, x + .36, y + .05, .10, b=.006); [S.cyl(DK, A3(x + s * .27, y, -.7), A3(x + s * .27, y, .14), .045, seg=10) for s in (-1, 1)]
        S.floor(x - .32, y0, x + .32, y1, .155)
    # penghalang tak terlihat supaya tidak masuk kolam
    for t in np.linspace(0, 2 * np.pi, 60, endpoint=False):
        for k in (.94, .80): x, y = PC[0] + 3.3 * float(pond_r(t)) * k * np.cos(t), PC[1] + 2.05 * float(pond_r(t)) * k * np.sin(t); S.colliders.append([x, y, .16, .16, 0., -2., .12]) 
    # ikan koi
    for i in range(7):
        with S.into(node=f'Koi {i+1}', nolm=True), S.at(PC[0] + 1.2 * np.cos(i * .9), PC[1] + .7 * np.sin(i * .9), -.22, i * 50):
            L = .40 + .06 * (i % 3); t = np.linspace(0, 1, 15); w = .062 * np.sin(np.pi * np.clip(t * .93 + .06, 0, 1)) ** .75 * (1 - .35 * t); an = np.linspace(2 * np.pi, 0, 11); P = np.stack([np.stack([np.full(11, L * (.5 - tt)), ww * np.cos(an), ww * 1.12 * np.sin(an)], 1) for tt, ww in zip(t, np.maximum(w, .004))]); q2 = np.random.default_rng(i + 3); base = np.array([(1, .96, .90), (1, .97, .93), (.95, .45, .10), (1, .95, .9), (.10, .10, .12), (1, .80, .30), (1, .96, .92)][i]); spot = np.array([(.92, .22, .05), (.90, .28, .06), (1, .9, .8), (.88, .16, .06), (.92, .40, .10), (1, .92, .8), (.15, .14, .16)][i]); g = np.sin(t[:, None] * q2.uniform(8, 14) + q2.uniform(0, 6)) + .8 * np.sin(an * 2 + q2.uniform(0, 6)) + .5 * np.sin(an - 1.57); C = np.where((g > .35)[..., None] & (np.sin(an) > -.2)[None, :, None], spot, base); S.grid('koi', P, wrap=True, col=C, lm=False)
            for poly in ([(-.42 * L, 0, 0), (-.68 * L, .055, .01), (-.60 * L, 0, 0), (-.68 * L, -.055, .01)], [(.20 * L, .045, -.01), (.10 * L, .13, -.02), (.03 * L, .05, -.01), (.10 * L, .045, -.01)], [(.20 * L, -.045, -.01), (.10 * L, -.13, -.02), (.03 * L, -.05, -.01), (.10 * L, -.045, -.01)]): S.add('koi', poly, np.tile([0, 0, 1.], (4, 1)), np.zeros((4, 2)), [[0, 1, 2], [0, 2, 3]], -1, np.zeros((4, 2)), base * .97)
def paths():
    S.node = 'Batu Pijak'; q = np.random.default_rng(15); A_, B_, C_, V_ = path_pts()
    for i, (x, y) in enumerate(A_ + B_ + C_ + V_):
        big = i < len(A_); r = q.uniform(.33, .42) if big else q.uniform(.25, .33); a = np.linspace(0, 2 * np.pi, 23); w = 1 + .10 * np.sin(2 * a + q.uniform(0, 6)) + .06 * np.sin(3 * a + q.uniform(0, 6)) + .03 * np.sin(5 * a + q.uniform(0, 6)); w[-1] = w[0]; z = float(height(x, y)); sx = q.uniform(1.0, 1.25)
        P = np.stack([np.stack([x + r * sx * k * w * np.cos(a), y + r * k * w * np.sin(a), np.full(23, z + zz)], 1) for k, zz in ((1.0, -.1), (1.0, .035), (.97, .056), (.90, .066), (.5, .070), (.0, .070))]); S.grid('batu', P, wrap=True, UV=P[..., :2] + q.random(2) * 5); S.floor(x - r * .8, y - r * .8, x + r * .8, y + r * .8, z + .068)
    # bak air tsukubai + pancuran bambu
    S.node = 'Tsukubai'; x, y = 5.05, -1.95 - .55; x, y = 4.05 + 1.2, -3.35
    S.lathe('batu', [[.0, .30], [.17, .31], [.185, .40], [.20, .43], [.30, .42], [.34, .36], [.33, .10], [.36, -.1]][::-1], 22, x, y); S.lathe('air_diam', [[.183, .385], [0, .385]], 22, x, y); S.solid(x - .32, y - .32, -.5, x + .32, y + .32, .5)
    S.cyl('bambu', A3(x - .44, y + .1, -.1), A3(x - .44, y + .1, .78), .032, seg=12, rows=4); S.cyl('bambu', A3(x - .52, y + .12, .73), A3(x - .06, y + .02, .60), .022, seg=12, rows=4); S.cyl('air_diam', A3(x - .055, y + .02, .59), A3(x - .045, y + .018, .385), .006, .004, seg=6, cap=False)
    [rock(x + a, y + b, 0, s, s * .8, s * .7, 90 + i) for i, (a, b, s) in enumerate(((.5, .15, .20), (.42, -.32, .16), (-.35, -.35, .18)))]
def fence():
    S.node = 'Pagar'
    def panel(p, q_, h=1.75):
        p, q_ = A3(*p, 0), A3(*q_, 0); L = np.linalg.norm(q_ - p); n = max(1, int(round(L / 2.0))); an = np.degrees(np.arctan2(*(q_ - p)[[1, 0]]))
        for i in range(n):
            a, b = p + (q_ - p) * i / n, p + (q_ - p) * (i + 1) / n; z = float(min(height(*a[:2]), height(*b[:2]))); l = L / n
            with S.at(a[0], a[1], z, an):
                S.cbox(DK, 0, 0, -.3, .11, .11, h + .38, b=.01, grain='z', d=.12); S.box(DK, 0, -.035, .10, l, .035, .19, b=.006, d=.12); S.box(DK, 0, -.035, h - .10, l, .035, h - .02, b=.006, d=.12); m = int(l / .115)
                for j in range(m): u = .06 + (l - .1) * j / m; v = rng.uniform(.78, 1); S.box('kayu_pagar', u, -.012, .14, u + (l - .1) / m - .008, .012, h - .06, grain='z', d=.16, col=(v, v, v), skip='-z+z')
                S.box(DK, -.02, -.13, h + .04, l + .02, .13, h + .075, b=.008, d=.12); S.solid(0, -.1, -2, l, .1, 3)
    gx = 6.83
    panel((GX0, GY1), (GX0, GY0)); panel((GX1, GY0), (GX1, GY1)); panel((GX1, GY1), (GX0, GY1))
    # selatan: tembok plester beratap genteng + gerbang
    S.node = 'Gerbang'
    for a, b in ((GX0, gx - 1.45), (gx + 1.45, GX1)):
        y = GY0; S.box('fondasi', a, y - .16, -.3, b, y + .16, .28, b=.01, d=.12); S.box('plester_putih', a, y - .11, .28, b, y + .11, 1.72, skip='-z+z', wuv=True, d=.10); S.box(DK, a, y - .125, .28, b, y + .125, .36, b=.004, d=.12); S.box(DK, a, y - .125, 1.62, b, y + .125, 1.74, b=.004, d=.12); S.solid(a, y - .16, -1, b, y + .16, 3); c = .92; s = .39
        for x in np.arange(a + .02, b, 2.2): S.box(DK, x - .05, y - .13, .28, x + .05, y + .13, 1.74, b=.005, d=.12)
        for sg in (-1, 1): ex = (1, 0, 0) if sg < 0 else (-1, 0, 0); o = A3(a if sg < 0 else b, y + sg * .42, 1.72); tiles(o + A3(0, 0, .04), ex, (0, -sg * c, s), .42 / c, lambda v, L=b - a: [(0, L)], e=.21); underside(o, ex, (0, -sg * c, s), .42 / c, lambda v, L=b - a: [(0, L)], skipraf=True, n=2)
        ridge((a, y, 1.72 + .42 * s / c + .06), (b, y, 1.72 + .42 * s / c + .06), layers=2, w=.20, cap=.065)
    y = GY0
    for sx in (-1, 1): S.cbox(DK, gx + sx * 1.25, y, -.1, .20, .20, 2.55, b=.014, solid=True, grain='z'); S.cbox(DK, gx + sx * 1.25, y + .85, -.1, .12, .12, 2.0, b=.01, solid=True, grain='z'); S.box(DK, gx + sx * 1.25 - .04, y, 1.75, gx + sx * 1.25 + .04, y + .85, 1.86, b=.006); S.cbox('batu', gx + sx * 1.25, y, -.1, .34, .34, .2, b=.02)
    S.box(DK, gx - 1.75, y - .09, 2.12, gx + 1.75, y + .09, 2.32, b=.012); S.box(DK, gx - 1.7, y - .07, 2.42, gx + 1.7, y + .07, 2.54, b=.01); c, s = .90, .435; HW = .95; L = 4.0
    for sg in (-1, 1): ex = (1, 0, 0) if sg < 0 else (-1, 0, 0); o = A3(gx - sg * -1 * L / 2 * (1 if sg > 0 else -1) if False else (gx - L / 2 if sg < 0 else gx + L / 2), y + sg * HW, 2.42); tiles(o + A3(0, 0, .07), ex, (0, -sg * c, s), HW / c, lambda v: [(0, L)]); underside(o, ex, (0, -sg * c, s), HW / c, lambda v: [(0, L)], raf=.33, n=3); S.box(DK, gx - L / 2, y + sg * HW - .02, 2.36, gx + L / 2, y + sg * HW + .02, 2.47, b=.003)
    zr = 2.42 + HW * s / c; ridge((gx - L / 2 - .03, y, zr + .08), (gx + L / 2 + .03, y, zr + .08), layers=3, w=.26, cap=.078)
    for sx in (-1, 1):
        for sg in (-1, 1): S.beam(DK, (gx + sx * L / 2, y + sg * HW, 2.42), (gx + sx * L / 2, y, zr), .04, .16)
        with S.at(gx + sx * 1.15, y, .04, 90 if sx < 0 else 90):       # daun gerbang terbuka ke dalam
            S.box(DK, .1, -.025, 0, 1.12, .025, 2.0, b=.006, grain='z'); [S.box(DK, .1, -.045, zz, 1.12, .045, zz + .09, b=.006) for zz in (.12, .95, 1.80)]; S.solid(.1, -.04, 0, 1.12, .04, 2)
    S.quad('batu', A3(gx - 1.3, y - .9, .02), A3(2.6, 0, 0), A3(0, 1.8, 0)); S.solid(gx - 1.4, y - .45, -1, gx + 1.4, y - .35, 3)
def courtyard():
    S.node = 'Taman Dalam'; x0, x1, y0, y1 = X1 + .05, X2 - .05, Y2 + .05, Y3 + .1; xs, ys = np.linspace(x0, x1, 18), np.linspace(y0, y1, 26); X, Y = np.meshgrid(xs, ys); Z = .16 + .12 * np.exp(-((X - 7.35) ** 2 + (Y - 7.3) ** 2) / .5) + .05 * np.sin(X * 3) * np.sin(Y * 2.3); S.grid('lumut', np.dstack([X, Y, Z]), UV=np.dstack([X, Y])); S.floor(x0, y0, x1, y1 - .15, .19)
    for x, y, r in ((6.45, 5.35, .24), (6.75, 5.95, .22), (6.5, 6.6, .23), (6.95, 7.05, .2)):
        a = np.linspace(0, 2 * np.pi, 19); w = 1 + .1 * np.sin(2 * a + x) + .05 * np.sin(3 * a); w[-1] = w[0]; S.grid('batu', np.stack([np.stack([x + r * 1.15 * k * w * np.cos(a), y + r * k * w * np.sin(a), np.full(19, zz)], 1) for k, zz in ((1., .1), (1., .225), (.95, .243), (.5, .25), (0, .25))]), wrap=True, UV=None); S.floor(x - r, y - r, x + r, y + r, .25)
    with S.into(atlas=1):
        for i in range(int((x1 - x0) / .06)): x = x0 + .03 + i * .06; v = rng.uniform(.75, 1); S.cyl('bambu_kering', A3(x, Y3 + .12, 0), A3(x, Y3 + .12, 2.45 + rng.uniform(-.02, .02)), .027, seg=8, col=(v, v, v * .97))
        [S.cyl('bambu_kering', A3(x0, Y3 + .08, z), A3(x1, Y3 + .08, z), .022, seg=8) for z in (.5, 1.3, 2.1)]; S.box(DK, x0, Y3 + .06, 2.42, x1, Y3 + .18, 2.50, b=.006); S.solid(x0, Y3, -1, x1, Y3 + .2, 3)
    tree(7.42, 7.35, 3.3, 1.0, 77, 'daun_momiji', 330, .42, z=.2, trunk=.052, lean=(-.22, -.18), depth=3, batas=(X1 + .10, Y2 + .10, X2 - .10, Y3 + .04, 2.60)); lantern(6.15, 7.75, .82, .14)
    for x, y, sx, sy, sz, sd in ((6.75, 7.9, .28, .22, .30, 201), (7.8, 6.5, .16, .15, .20, 202), (6.0, 6.35, .22, .18, .20, 203)): rock(x, y, .18, sx, sy, sz, sd)
    shrub(7.75, 8.2, .26, .42, 204, z=.16); shrub(5.95, 7.1, .20, .30, 205, z=.16)
def build():
    S.atlas = 1; t = terrain(); karesansui(); pond(); paths(); fence(); 
    with S.into(atlas=1): courtyard()
    S.node = 'Lentera'; lantern(9.1, -6.9); lantern(-4.2, -8.1, 1.1); lantern(17.6, -4.4, .9)
    S.node = 'Pohon'; tree(16.9, -8.3, 4.9, 1.05, 5, 'daun_momiji', 1900, .60, trunk=.16, lean=(-.30, .10)); tree(-3.6, -10.9, 5.2, 1.0, 11, 'daun_hijau', 1900, .64, trunk=.17, lean=(.2, .1)); tree(22.3, -11.8, 5.6, 1.0, 12, 'daun_hijau', 1900, .68, trunk=.18, lean=(-.15, .1)); tree(2.2, -12.2, 4.2, .95, 13, 'daun_momiji', 1150, .56, trunk=.12, lean=(.1, .25)); tree(23.2, -4.1, 4.4, 1., 15, 'daun_hijau', 1400, .60, trunk=.14, lean=(-.2, 0)); tree(-4.8, 6.0, 5.0, 1.0, 17, 'daun_hijau', 1500, .66, trunk=.15, lean=(-.1, .1))
    S.node = 'Bambu'; bamboo(20.9, 4.6, 23.2, 11.4, 58, 3); bamboo(8.6, 11.0, 18.5, 12.7, 52, 4); bamboo(-6.4, -1.6, -5.4, 3.4, 16, 8)
    S.node = 'Semak'; q = np.random.default_rng(9)
    for i, (x, y, r, h) in enumerate(((9.95, -7.7, .52, .62), (10.35, -6.55, .36, .42), (17.9, -5.6, .55, .60), (18.6, -6.6, .72, .80), (15.9, -10.6, .60, .62), (17.6, -10.2, .78, .85), (19.6, -8.6, .85, .85), (20.8, -11.3, .7, .75), (5.55, -7.55, .42, .46), (4.75, -8.0, .56, .60), (8.4, -8.6, .40, .42), (8.6, -12.9, .62, .66), (9.8, -13.3, .75, .82), (4.9, -13.2, .70, .74), (3.8, -13.7, .55, .58), (-1.4, -9.3, .62, .62), (-2.3, -9.9, .80, .82), (-5.6, -9.1, .7, .75), (-1.4, -.9, .46, .5), (-1.9, -1.7, .6, .62), (19.9, -.6, .55, .60), (20.6, .3, .7, .75), (19.7, 1.4, .45, .46), (-2.0, 2.2, .5, .55), (-2.2, 8.4, .62, .66), (-1.6, 9.8, .5, .52), (22.6, -7.2, .7, .7), (12.0, -12.8, .55, .55), (14.8, -13.2, .7, .75), (24.2, .8, .8, .85))): shrub(x, y, r, h, 300 + i)
    return t
