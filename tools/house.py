"""Denah, struktur, atap, pintu. Dijalankan lewat build.py"""
import numpy as np
from geo import Scene, A3, rng
S = Scene()
F = .50; LT = F + 1.90; CE = F + 2.45; WT = 4.15; PR = .45; EN = .45
X0, X1, X2, X3, X4 = 0., 5.58, 8.08, 14.28, 18.6      # sumbu dinding barat->timur
Y0, Y1, Y2, Y3 = 0., 3.76, 4.90, 8.60                  # selatan->utara
DK, ML, LG = 'kayu_tua', 'kayu_lantai', 'kayu_muda'
roofz = lambda y: WT + PR * min(y - Y0, Y3 - y)

def surf(mat, p00, p10, p11, p01, res=.1, flip=False, uv=None):
    p00, p10, p11, p01 = map(lambda q: np.asarray(q, float), (p00, p10, p11, p01))
    na = max(1, int(np.ceil(max(np.linalg.norm(p10 - p00), np.linalg.norm(p11 - p01)) / res))); nb = max(1, int(np.ceil(max(np.linalg.norm(p01 - p00), np.linalg.norm(p11 - p10)) / res)))
    a, b = np.linspace(0, 1, na + 1)[None, :, None], np.linspace(0, 1, nb + 1)[:, None, None]
    S.grid(mat, (1 - a) * (1 - b) * p00 + a * (1 - b) * p10 + a * b * p11 + (1 - a) * b * p01, flip=flip, UV=uv)

# ---------------------------------------------------------------- dinding
def wall(p0, p1, left, right, z0, z1, op=(), t=.10, ext=None, zc=1.38, frame=True, base=None):
    p0, p1 = A3(*p0, 0), A3(*p1, 0); L = np.linalg.norm(p1 - p0); ang = np.degrees(np.arctan2(p1[1] - p0[1], p1[0] - p0[0]))
    with S.at(*p0, rot=ang):
        us = sorted({0., L, *[o[0] for o in op], *[o[1] for o in op]})
        for u0, u1 in zip(us, us[1:]):
            if u1 - u0 < 1e-4: continue
            hs = sorted([(o[2], o[3], o[4]) for o in op if o[0] <= u0 + 1e-6 and o[1] >= u1 - 1e-6]); segs = []; z = z0
            for a, b, k in hs:
                if a > z + 1e-4: segs.append((z, a))
                z = max(z, b)
            if z < z1 - 1e-4: segs.append((z, z1))
            if not any(k == 'pintu' for *_, k in hs): S.solid(u0, -t / 2, z0, u1, t / 2, min(z1, 3.2))
            for a, b in segs:
                for side, mat in ((1, left), (-1, right)):
                    if mat is None: continue
                    isx = ext == ('L' if side > 0 else 'R'); at = S.into(atlas=1 if isx else 0)
                    with at:
                        cuts = [(a, b, False)] if not isx or zc is None else [q for q in ((a, min(b, zc), True), (max(a, zc), b, False)) if q[1] - q[0] > 1e-4]
                        for c0, c1, cl in cuts:
                            y = side * t / 2; ox = u0 if side < 0 else u1; e = A3(-side, 0, 0)
                            if cl:
                                with S.frame(A3(ox, y + side * .018, c0), e, A3(0, 0, 1), A3(0, side, 0)): S.boards('yakisugi', 0, 0, u1 - u0, c1 - c0, .165, along='y', ln=3, gap=.006, var=.10, stagger=False)
                                if abs(c1 - zc) < 1e-3: S.box(DK, u0, side * (t / 2), zc - .02, u1, side * (t / 2 + .05), zc + .035, b=.004)
                            else: S.quad(mat, A3(ox, y, c0), e * (u1 - u0), A3(0, 0, c1 - c0), A3(0, side, 0), uv0=(u0 * -side + p0[0] + p0[1], c0))
        if frame:
            for u0, u1, a, b, k in op:
                w, dp = .045, t / 2 + .022
                S.box(DK, u0 - w, -dp, b, u1 + w, dp, b + .06, b=.004); S.box(DK, u0 - w, -dp, a - (.0 if k == 'pintu' else .05), u0, dp, b, b=.004); S.box(DK, u1, -dp, a - (.0 if k == 'pintu' else .05), u1 + w, dp, b, b=.004)
                S.box(DK, u0, -dp, a - .05, u1, dp, a + (.006 if k == 'pintu' else 0), b=.003)
def post(x, y, z0=F - .06, z1=CE, s=.125, solid=False, mat=DK): S.cbox(mat, x, y, z0, s, s, z1 - z0, b=.008, solid=solid, grain='z')

# ---------------------------------------------------------------- daun pintu (lokal: u 0..w, z 0..h, tebal di y)
def leaf(w, h, style, side=1):
    """side = arah y tempat kisi-kisi kayu (sisi dalam ruangan)."""
    t = .015
    def fr(sw, top, bot, mat=DK, th=t):
        S.box(mat, 0, -th, 0, sw, th, h, b=.003); S.box(mat, w - sw, -th, 0, w, th, h, b=.003); S.box(mat, sw, -th, h - top, w - sw, th, h, b=.003); S.box(mat, sw, -th, 0, w - sw, th, bot, b=.003)
    if style in ('shoji', 'yukimi'):
        sw = .036; kb = .30 if style == 'shoji' else .06; lo = kb if style == 'shoji' else .62
        fr(sw, .045, .05, LG if False else 'kayu_kisi')
        if style == 'shoji':
            S.box('kayu_kisi', sw, -.006, .05, w - sw, .006, kb - .03, grain='x'); S.box('kayu_kisi', sw, -t, kb - .03, w - sw, t, kb, b=.002)
        else:
            S.quad('kaca', A3(sw, 0, .05), A3(w - 2 * sw, 0, 0), A3(0, 0, lo - .08), ch=(-1, 2, 2, A3(0, 0, 0), A3(1, 0, 0), A3(0, 0, 1))); S.box('kayu_kisi', sw, -t, lo - .03, w - sw, t, lo, b=.002)
        y = -side * .003
        o, U, V = A3(sw, y, lo), A3(w - 2 * sw, 0, 0), A3(0, 0, h - .045 - lo)
        S.quad('washi', o, U, V, A3(0, -1, 0), d=.03); S.quad('washi', o + A3(0, .0015, 0), U, V, A3(0, 1, 0), d=.03)
        nx = 3 if w < 1.0 else 4; nz = max(3, int(round((h - .045 - lo) / .21))); ya, yb = sorted((y, side * .012)); yo = y + (.0015 if side < 0 else 0) - side * .0006
        for i in range(1, nx): u = sw + (w - 2 * sw) * i / nx; S.quad('washi', A3(u - .005, yo, lo), A3(.010, 0, 0), A3(0, 0, h - .045 - lo), A3(0, -side, 0), d=.06, col=(.80, .79, .77))
        for j in range(1, nz): z = lo + (h - .045 - lo) * j / nz; S.quad('washi', A3(sw, yo, z - .005), A3(w - 2 * sw, 0, 0), A3(0, 0, .010), A3(0, -side, 0), d=.06, col=(.80, .79, .77))
        for i in range(1, nx): u = sw + (w - 2 * sw) * i / nx; S.box('kayu_kisi', u - .004, ya, lo, u + .004, yb, h - .045, skip='-z+z' + ('-y' if side > 0 else '+y'), d=.06)
        for j in range(1, nz): z = lo + (h - .045 - lo) * j / nz; S.box('kayu_kisi', sw, ya, z - .004, w - sw, yb, z + .004, skip='-x+x' + ('-y' if side > 0 else '+y'), d=.06)
    elif style == 'kaca':
        fr(.05, .055, .10); S.box(DK, .05, -.01, .80, w - .05, .01, .825, b=.002)
        S.quad('kaca', A3(.05, 0, .10), A3(w - .1, 0, 0), A3(0, 0, h - .155), ch=(-1, 2, 2, A3(0, 0, 0), A3(1, 0, 0), A3(0, 0, 1)))
        S.box('logam_hitam', .018, -.02, .92, .032, .02, 1.10, b=.003)
    elif style == 'fusuma':
        fr(.022, .025, .025, 'lak_hitam', .013); off = {1: 0, 2: .29}
        for sd in (-1, 1): 
            u = (.42, .70) if leaf.k % 2 == 0 else (.70, .98)
            S.quad('seni', A3(.022 if sd < 0 else w - .022, sd * .009, .025), A3((w - .044) * -sd, 0, 0), A3(0, 0, h - .05), A3(0, sd, 0), uvrect=(u[0] if sd < 0 else u[1], .985, u[1] if sd < 0 else u[0], .03))
            hx = w - .10 if leaf.k % 2 == 0 else .10
            S.cyl('kuningan', A3(hx, sd * .009, .92), A3(hx, sd * .0125, .92), .032, seg=16); S.cyl('lak_hitam', A3(hx, sd * .012, .92), A3(hx, sd * .0135, .92), .023, seg=16)
        leaf.k += 1
    elif style == 'bilah':        # pintu bilah kayu
        S.box('kayu_kisi', 0, -.012, 0, w, .012, h, b=.003, grain='z')
        n = int(w / .052)
        for i in range(n + 1):
            u = .006 + (w - .012 - .022) * i / n
            for sd in (-1, 1): ya, yb = sorted((sd * .012, sd * .021)); S.box('kayu_kisi', u, ya, .02, u + .022, yb, h - .02, skip='-z+z' + ('-y' if sd > 0 else '+y'), d=.08)
        for sd in (-1, 1): ya, yb = sorted((sd * .021, sd * .034)); S.box('logam_hitam', w - .075, ya, .84, w - .060, yb, 1.12, b=.003); S.box('logam_hitam', .06, ya, .84, .075, yb, 1.12, b=.003)
    elif style == 'koshi':        # pintu masuk berkisi rapat
        fr(.055, .07, .12); S.box(DK, .055, -.013, .62, w - .055, .013, .66, b=.002); S.box(DK, .055, -.008, .12, w - .055, .008, .62, grain='z')
        S.quad('kaca_buram', A3(.055, .002, .66), A3(w - .11, 0, 0), A3(0, 0, h - .73), A3(0, -1, 0)); S.quad('kaca_buram', A3(.055, .004, .66), A3(w - .11, 0, 0), A3(0, 0, h - .73), A3(0, 1, 0))
        n = int((w - .11) / .042)
        for i in range(1, n): u = .055 + (w - .11) * i / n; S.box(DK, u - .007, -.014, .66, u + .007, .001, h - .07, skip='-z+z+y', d=.08)
        S.box('logam_hitam', w - .040, -.03, 1.0, w - .022, -.015, 1.2, b=.003); S.box('logam_hitam', w - .040, .015, 1.0, w - .022, .03, 1.2, b=.003)
    elif style == 'kaca_mandi':
        fr(.035, .04, .06); S.quad('kaca_buram', A3(.035, 0, .06), A3(w - .07, 0, 0), A3(0, 0, h - .10), A3(0, -1, 0)); S.quad('kaca_buram', A3(.035, .002, .06), A3(w - .07, 0, 0), A3(0, 0, h - .10), A3(0, 1, 0)); S.box('kuningan', .012, -.03, .9, .024, .03, 1.15, b=.003)
leaf.k = 0
def slide(id, label, x, y, rot, w, h, style, sl, open0=0, tr=0., z=F, side=1, fixed=False):
    """satu daun pintu geser; tr = offset rel, sl = geseran (m) sepanjang u."""
    with S.at(x, y, z, rot):
        if fixed:
            with S.at(0, tr, 0), S.into(node='Pintu tetap'): leaf(w, h, style, side); S.solid(0, -.02, 0, w, .02, h)
        else:
            with S.door(id, (sl, 0, 0), open0, label) as k:
                with S.at(0, tr, 0): leaf(w, h, style, side); S.solid(0, -.02, 0, w, .02, h, door=k)

# ---------------------------------------------------------------- atap
def prof(t): return np.where(t < .3, .036 * np.sin(np.pi * np.clip(t / .3, 0, 1)), -.013 * np.sin(np.pi * np.clip((t - .3) / .7, 0, 1)))
def tiles(o, ex, ey, vlen, iv, tw=.27, e=.235, caps=True, wide=60):
    ex, ey = np.asarray(ex, float), np.asarray(ey, float); ez = np.cross(ex, ey); ts = np.array([0, .10, .2, .3, .53, .77, 1.])
    with S.frame(o, ex, ey, ez):
        n = int(np.ceil(vlen / e))
        for k in range(n):
            v0, v1 = k * e, min((k + 1) * e + .015, vlen)
            for u0, u1 in iv(min((v0 + v1) / 2, vlen)):
                i0, i1 = int(np.floor(u0 / tw + 1e-6)), int(np.ceil(u1 / tw - 1e-6)); idx = np.arange(i0, i1); m = len(idx)
                if m < 1: continue
                U = np.clip((idx[:, None] + ts[None]) * tw, u0, u1); T = U / tw - idx[:, None]; H = prof(T); dH = np.gradient(prof(np.linspace(0, 1, 101)), .01 * tw); dh = np.interp(T, np.linspace(0, 1, 101), dH)
                P = np.stack([np.stack([U, np.full_like(U, v1), H], 2), np.stack([U, np.full_like(U, v0), H + .030], 2), np.stack([U, np.full_like(U, v0), H * .3 - .012], 2)], 1)     # (m,3,7,3)
                nn = np.stack([-dh, np.full_like(dh, -.12), np.ones_like(dh)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); lip = np.zeros_like(nn); lip[..., 1] = -1
                P = np.concatenate([P, P[:, 1:2]], 1); N = np.stack([nn, nn, lip, lip], 1)      # baris: belakang, depan, bawah(lip), depan(lip)
                r = rng.random((m, 2)) * 5; UV = P[..., :2] + r[:, None, None]; tone = np.clip(rng.normal(.80, .075, m), .55, 1)[:, None] * np.clip(rng.normal(1, .02, (m, 3)), .9, 1.08); C = np.clip(np.broadcast_to(tone[:, None, None], P.shape), 0, 1)
                q = np.arange(6); f1 = np.concatenate([np.c_[7 + q, 8 + q, 1 + q], np.c_[7 + q, 1 + q, q]]); f2 = np.concatenate([np.c_[14 + q, 15 + q, 22 + q], np.c_[14 + q, 22 + q, 21 + q]]); f = np.concatenate([f1, f2]); FF = (f[None] + 28 * np.arange(m)[:, None, None]).reshape(-1, 3)
                A = max(2, m + 1); ua = np.linspace(u0, u1, A); cp = np.stack([np.stack([ua, np.full(A, v), np.full(A, .055)], 1) for v in (v0 - .01, min(v0 + e, vlen))]); c = S.chart(cp, np.broadcast_to(A3(0, 0, 1), cp.shape))
                Lm = np.stack([(P[..., 0] - u0) / max(1e-6, u1 - u0) * (A - 1), (P[..., 1] > v0 + 1e-6).astype(float)], -1)
                S.add('genteng', P.reshape(-1, 3), N.reshape(-1, 3), UV.reshape(-1, 2), FF, c, Lm.reshape(-1, 2), C.reshape(-1, 3))
                if k == 0 and caps:
                    for i in idx:
                        u = (i + .15) * tw
                        if u0 + .03 < u < u1 - .03: S.cyl('genteng', A3(u, -.022, .012), A3(u, .02, .012), .047, seg=10, col=(.8, .8, .8))
def ridge(p0, p1, layers=3, w=.27, cap=.082, oni=(1, 1)):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d); d /= L; ey = np.cross([0, 0, 1], d); ey /= np.linalg.norm(ey); ez = np.cross(d, ey)
    with S.frame(p0, d, ey, ez):
        z = -.05
        for i in range(layers): ww = w - .035 * i; S.box('genteng', 0, -ww / 2, z, L, ww / 2, z + .05, b=.008, col=(.72, .72, .72), d=.12); z += .048
        n = max(1, int(round(L / .30))); 
        for i in range(n):
            a, b = L * i / n, L * (i + 1) / n; v = np.clip(rng.normal(.80, .06), .6, 1); S.cyl('genteng', A3(a, 0, z), A3(b + .012, 0, z), cap, cap * .93, seg=12, cap=True, col=(v, v, v))
        for e, on in ((0, oni[0]), (L, oni[1])):
            if on: 
                sg = -1 if e == 0 else 1; S.box('genteng', e - .03, -w * .62, -.12, e + .03, w * .62, z + .03, b=.012, col=(.7, .7, .7)); S.cyl('genteng', A3(e + sg * .02, 0, z + .03), A3(e + sg * .055, 0, z + .03), .135, seg=20, col=(.75, .75, .75)); S.cyl('genteng', A3(e + sg * .055, 0, z + .03), A3(e + sg * .072, 0, z + .03), .075, seg=16, col=(.6, .6, .6))
                for s2 in (-1, 1): S.cyl('genteng', A3(e - .03, s2 * w * .55, .0), A3(e + .03, s2 * w * .55, .0), .075, seg=14, col=(.7, .7, .7))
def underside(o, ex, ey, vlen, iv, raf=.45, rh=.075, rw=.05, mat='kayu_langit', skipraf=False, n=7, brk=()):
    ex, ey = np.asarray(ex, float), np.asarray(ey, float); ez = np.cross(ex, ey)
    with S.frame(o, ex, ey, ez):
        vs = np.array(sorted({*np.linspace(0, vlen, n + 1), *brk})); vs = vs[np.r_[True, np.diff(vs) > 1e-3]]
        for a, b in zip(vs, vs[1:]):
            for (u0, u1), (w0, w1) in zip(iv(a + 1e-4), iv(b - 1e-4)): surf(mat, (u0, a, 0), (u1, a, 0), (w1, b, 0), (w0, b, 0), res=.22, flip=True)
        if skipraf: return
        ff = np.linspace(0, vlen, 60); us = [i for v in (0, vlen / 2, vlen - 1e-3) for q in iv(v) for i in q]
        for i in range(int(np.ceil(min(us) / raf)), int(np.floor(max(us) / raf)) + 1):
            u = i * raf; ok = [any(q0 + rw / 2 < u < q1 - rw / 2 for q0, q1 in iv(v)) for v in ff]; st = None
            for j, g in enumerate(ok + [False]):
                if g and st is None: st = j
                if not g and st is not None:
                    if j - st > 3: S.box('kayu_kasau', u - rw / 2, ff[st], -rh, u + rw / 2, ff[min(j - 1, 59)], -.001, skip='+z', d=.15)
                    st = None

def roof_main():
    sl = np.hypot(1, PR); OV, OG = .85, .75; vl = (Y3 / 2 + OV) * sl; W = X4 + 2 * OG; TH = .10
    with S.into(node='Atap', atlas=1):
        c, s = 1 / sl, PR / sl
        # selatan
        oS = A3(-OG, -OV, WT - OV * PR); ivS = lambda v: [(0, W)]
        # utara (u berjalan ke barat); taman dalam membuat takik
        oN = A3(X4 + OG, Y3 + OV, WT - OV * PR); n0, n1 = X4 + OG - (X2 - .38), X4 + OG - (X1 + .38); vn = (Y3 + OV - (Y2 + .55)) * sl
        k0, k1, q0, q1 = X4 + OG - SKY[1], X4 + OG - SKY[0], (Y3 + OV - SKY[3]) * sl, (Y3 + OV - SKY[2]) * sl      # jendela atap dapur
        ivN = lambda v: ([(0, k0), (k1, n0), (n1, W)] if q0 < v < q1 else [(0, n0), (n1, W)]) if v < vn else ([(0, k0), (k1, W)] if q0 < v < q1 else [(0, W)])
        for o, ex, ey, iv in ((oS, (1, 0, 0), (0, c, s), ivS), (oN, (-1, 0, 0), (0, -c, s), ivN)):
            ez = np.cross(ex, ey); tiles(o + ez * TH, ex, ey, vl - .06, iv); underside(o, ex, ey, vl, iv, n=10 if iv is ivS else 9, brk=() if iv is ivS else (vn, q0, q1))
            with S.frame(o, ex, ey, ez):
                for a, b in iv(0): S.box(DK, a, -.03, -.09, b, .0, TH + .0, b=.004)
        with S.frame(oN, (-1, 0, 0), (0, -c, s), np.cross((-1, 0, 0), (0, -c, s))):
            S.box(DK, n0 - .0, 0, -.09, n0 + .03, vn, TH + .03, b=.004); S.box(DK, n1 - .03, 0, -.09, n1, vn, TH + .03, b=.004); S.box(DK, n0, vn - .03, -.09, n1, vn, TH + .03, b=.004)
            for a in ((k0 - .05, q0 - .05, k0 + .02, q1 + .05), (k1 - .02, q0 - .05, k1 + .05, q1 + .05), (k0, q0 - .05, k1, q0 + .02), (k0, q1 - .02, k1, q1 + .05)): S.box('logam_hitam', a[0], a[1], -.02, a[2], a[3], TH + .09, b=.004)
            S.quad('kaca', A3(k0, q0, TH + .07), A3(k1 - k0, 0, 0), A3(0, q1 - q0, 0), ch=(-1, 2, 2, A3(0, 0, 0), A3(1, 0, 0), A3(0, 1, 0)))
            for i in range(int(vn / .3)):
                for u in (n0 - .03, n1 + .03): S.cyl('genteng', A3(u, i * .3, TH + .05), A3(u, i * .3 + .31, TH + .035), .058, seg=10, col=(.78, .78, .78))
        zr = WT + PR * Y3 / 2 + TH * sl; ridge((-OG - .05, Y3 / 2, zr), (X4 + OG + .05, Y3 / 2, zr), layers=5, w=.36, cap=.095)
        for x, sg in ((-OG, -1), (X4 + OG, 1)):
            for y0, d in ((-OV, 1), (Y3 + OV, -1)):
                p0 = A3(x, y0, WT - OV * PR); p1 = A3(x, Y3 / 2, WT + PR * Y3 / 2)
                S.beam(DK, p0 + A3(sg * .02, 0, .02), p1 + A3(sg * .02, 0, .02), .045, .24, b=.006, ext=.02)
                n = 18; q0, q1 = p0 + A3(-sg * .03, 0, TH + .05), p1 + A3(-sg * .03, 0, TH + .05)
                for i in range(n): a, b = q0 + (q1 - q0) * i / n, q0 + (q1 - q0) * (i + 1.04) / n; S.cyl('genteng', a + A3(0, 0, .012), b, .066, seg=10, col=(.78, .78, .78))
            S.box(DK, x + sg * .03 - .02, Y3 / 2 - .11, WT + PR * Y3 / 2 - .52, x + sg * .03 + .02, Y3 / 2 + .11, WT + PR * Y3 / 2 - .08, b=.01)  # gegyo
            S.cyl(DK, A3(x + sg * .02, Y3 / 2, WT + PR * Y3 / 2 - .34), A3(x + sg * .065, Y3 / 2, WT + PR * Y3 / 2 - .34), .06, seg=6)
SKY = (10.45, 12.95, 5.72, 6.78)
PO, PP, PZ = 1.70, .28, 3.25
GX, GW, GP, GE = (X1 + X2) / 2, 1.72, .45, 2.83      # atap serambi masuk: pusat, setengah lebar, kemiringan, tinggi tepi
def roof_pent():
    sl = np.hypot(1, PP); vl = PO * sl; c, s = 1 / sl, PP / sl; TH = .075; W = X4 + 2 * PO; ze = PZ - PO * PP
    gz = lambda dx: GE + GP * (GW - dx)     # tinggi atap serambi
    def ivS(v):
        a, b = v * c, W - v * c; y = -PO + v * c; z = PZ + PP * y; h = GW - (z - GE) / GP; h = np.clip(h, 0, GW); return [(a, GX + PO - h), (GX + PO + h, b)]
    ivE = lambda v: [(v * c, Y3 + 2 * PO - v * c)]
    ivNA = lambda v: [(v * c, X4 + PO - (X2 - .35))]; ivNB = lambda v: [(X4 + PO - (X1 + .35), W - v * c)]
    with S.into(node='Atap', atlas=1):
        for o, ex, ey, iv in ((A3(-PO, -PO, ze), (1, 0, 0), (0, c, s), ivS), (A3(X4 + PO, -PO, ze), (0, 1, 0), (-c, 0, s), ivE), (A3(-PO, Y3 + PO, ze), (0, -1, 0), (c, 0, s), ivE),
                              (A3(X4 + PO, Y3 + PO, ze), (-1, 0, 0), (0, -c, s), lambda v: ivNA(v) + ivNB(v))):
            ez = np.cross(ex, ey); tiles(o + ez * TH, ex, ey, vl, iv); underside(o, ex, ey, vl, iv, n=5)
            with S.frame(o, ex, ey, ez):
                for a, b in iv(0): S.box(DK, a, -.025, -.05, b, .0, TH, b=.003)
        dz = TH * sl + .05
        for cx, cy, sx, sy in ((X0, Y0, -1, -1), (X4, Y0, 1, -1), (X0, Y3, -1, 1), (X4, Y3, 1, 1)): ridge((cx + sx * (PO + .02), cy + sy * (PO + .02), ze + dz), (cx, cy, PZ + dz), layers=2, w=.22, cap=.07, oni=(1, 0))
        for p, q in (((X0, -.09), (X4, -.09)), ((X0, Y3 + .09), (X1 + .35, Y3 + .09)), ((X2 - .35, Y3 + .09), (X4, Y3 + .09)), ((X0 - .09, 0), (X0 - .09, Y3)), ((X4 + .09, 0), (X4 + .09, Y3))):   # talang genteng sepanjang dinding
            if p[1] == q[1] == -.09: segs = [((X0, -.09), (GX - .85, -.09)), ((GX + .85, -.09), (X4, -.09))]
            else: segs = [(p, q)]
            for a, b in segs: S.beam('genteng', (*a, PZ + .115), (*b, PZ + .115), .16, .10, b=.02, col=(.74, .74, .74), d=.12)
        # atap serambi masuk (gable menghadap selatan)
        sl2 = np.hypot(1, GP); c2, s2 = 1 / sl2, GP / sl2; vl2 = GW * sl2; yF = -3.0
        def back(x_from_eave):  # batas belakang mengikuti lembah dg atap keliling / dinding
            z = GE + GP * x_from_eave; return min(-.05, max(-PO, (z - PZ) / PP))
        for sg in (-1, 1):
            o = A3(GX + sg * GW, yF if sg > 0 else 0, GE); ex = (0, sg, 0); ey = (-sg * c2, 0, s2); ez = np.cross(ex, ey)
            iv = (lambda v: [(0, back(v * c2) - yF)]) if sg > 0 else (lambda v: [(-back(v * c2), -yF)])
            tiles(o + ez * TH, ex, ey, vl2 - .04, iv); underside(o, ex, ey, vl2, iv, raf=.36, n=6)
            with S.frame(o, ex, ey, ez): a, b = iv(0)[0]; S.box(DK, a, -.025, -.05, b, 0, TH, b=.003)
            p0, p1 = A3(GX + sg * (GW + .03), yF - .01, GE), A3(GX, yF - .01, GE + GP * GW); S.beam(DK, p0, p1, .045, .20, b=.006, ext=.01)
            q0, q1 = p0 + A3(0, .05, TH + .05), p1 + A3(0, .05, TH + .05)
            for i in range(7): S.cyl('genteng', q0 + (q1 - q0) * i / 7 + A3(0, 0, .01), q0 + (q1 - q0) * (i + 1.05) / 7, .06, seg=10, col=(.78, .78, .78))
        zr = GE + GP * GW + TH * sl2; ridge((GX, yF - .03, zr), (GX, -.06, zr), layers=3, w=.27, cap=.08, oni=(1, 0))

def ext_gables():
    """segitiga pelana timur & barat + dinding dalam yang menerus sampai atap di ruang keluarga."""
    H = Y3 / 2; zt = lambda y: roofz(y) + .02
    def tri(x, side, zb, mat, atlas, ys=((0, H), (H, Y3))):
        with S.into(atlas=atlas):
            for a, b in ys: surf(mat, (x, a, zb), (x, b, zb), (x, b, zt(b)), (x, a, zt(a)), res=.10 if atlas == 0 else .16, flip=side < 0)
    tri(X0 - .05, -1, PZ, 'plester_putih', 1); tri(X4 + .05, 1, PZ, 'plester_putih', 1)
    tri(X2 + .05, 1, CE + .05, 'plester', 0); tri(X3 - .05, -1, CE + .05, 'plester', 0)
    with S.into(atlas=1):
        for x, sg in ((X0 - .05, -1), (X4 + .05, 1)):       # rangka kayu di pelana
            for z in (3.95, 4.75, 5.4):
                y = max(.0, (z - WT) / PR); S.box(DK, x, y, z - .05, x + sg * .035, Y3 - y, z + .05, b=.004)
            for y in (1.2, 2.75, 4.3, 5.85, 7.4): S.box(DK, x, y - .05, PZ, x + sg * .03, y + .05, zt(y), b=.004)
            S.box(DK, x + sg * .03, H - .42, 4.80, x + sg * .05, H + .42, 5.35, b=.004)
            for i in range(11): S.box('kayu_kisi', x + sg * .05, H - .38 + .072 * i, 4.84, x + sg * .075, H - .355 + .072 * i, 5.31, b=0)

def structure():
    # ---- pondasi & kolong
    with S.into(atlas=1):
        for a, b in (((X0, 0), (X1, 0)), ((X2, 0), (X4, 0))): S.box('fondasi', a[0], .02, -.05, b[0], .10, F - .06)
        S.box('fondasi', X0 - .05, 0, -.05, X0 + .05, Y3, F - .06); S.box('fondasi', X4 - .05, 0, -.05, X4 + .05, Y3, F - .06)
        S.box('fondasi', X0, Y3 - .05, -.05, X1, Y3 + .05, F - .06); S.box('fondasi', X2, Y3 - .05, -.05, X4, Y3 + .05, F - .06)
        S.box('fondasi', X1, Y2 - .05, -.05, X2, Y2 + .05, F - .06); S.box('fondasi', X1 - .05, Y2, -.05, X1 + .05, Y3, F - .06); S.box('fondasi', X2 - .05, Y2, -.05, X2 + .05, Y3, F - .06)
    w = wall; P, J, W_ = 'plester', 'juraku', 'plester_putih'
    z0, z1 = F - .06, WT
    # ---- luar: selatan
    w((X0, 0), (X1, 0), J, W_, z0, z1, [(1.10, 5.46, F, LT, 'pintu')], ext='R')
    w((X1, 0), (X2, 0), P, W_, .15, z1, [(.30, 2.20, .20, LT, 'pintu')], ext='R')
    w((X2, 0), (X3, 0), P, W_, z0, z1, [(.32, 5.92, F, F + 2.05, 'pintu')] + [(.40 + 1.38 * i, 1.62 + 1.38 * i, 3.50, 3.98, 'win') for i in range(4)], ext='R')
    w((X3, 0), (X4, 0), 'plester_sage', W_, z0, z1, [(.56, 3.76, F, LT, 'pintu')], ext='R')
    # utara (arah timur->barat supaya 'kanan' = luar)
    w((X4, Y3), (X3, Y3), 'ubin_mandi', W_, z0, z1, [(2.75, 3.75, F + 1.25, F + 1.85, 'win')], ext='R')
    w((X3, Y3), (X2, Y3), P, W_, z0, z1, [(1.55, 4.75, F + 1.02, F + 1.72, 'win')], ext='R')
    w((X1, Y3), (X0, Y3), P, W_, z0, z1, [(2.10, 4.20, F + .82, LT, 'win')], ext='R')
    # barat (utara->selatan)
    w((X0, Y3), (X0, Y2), P, W_, z0, PZ, [(.95, 2.75, F + .72, LT, 'win')], ext='R')
    w((X0, Y1), (X0, 0), J, W_, z0, PZ, [(.35, 1.55, F + .12, F + .56, 'win')], ext='R')
    round_window()
    # timur (selatan->utara)
    w((X4, 0), (X4, 4.40), 'plester_sage', W_, z0, PZ, [(1.35, 3.05, F + .55, F + 1.75, 'win')], ext='R')
    w((X4, 4.40), (X4, 5.50), P, W_, z0, PZ, [], ext='R')
    w((X4, 5.50), (X4, Y3), 'ubin_mandi', W_, z0, PZ, [(.85, 2.85, F + .72, F + 1.80, 'win')], ext='R')
    # taman dalam
    w((X2, Y2), (X1, Y2), P, W_, z0, z1, [(.14, 2.36, F, LT, 'pintu')], ext='R')
    w((X1, Y2), (X1, Y3), P, W_, z0, z1, [(.55, 1.35, F + 1.25, F + 1.80, 'win')], ext='R')
    w((X2, Y3), (X2, Y2), P, W_, z0, z1, [(.60, 2.95, F + .30, LT, 'win')], ext='R')
    # ---- dalam
    w((X0, Y1), (X1, Y1), P, J, z0, CE + .05)
    w((X1, 0), (X1, Y1), J, P, z0, CE + .05, [(1.86, 3.60, F, LT, 'pintu')])
    w((X2, 0), (X2, Y1), P, P, z0, CE + .05)
    w((X2, Y1), (X2, Y2), P, P, z0, CE + .05, [(.08, 1.06, F, LT, 'pintu')])
    w((X0, Y2), (X1, Y2), P, P, z0, CE + .05, [(2.55, 3.45, F, LT, 'pintu'), (4.42, 5.22, F, LT, 'pintu')])
    w((4.20, Y2), (4.20, Y3), P, P, z0, CE + .05, [(2.12, 3.62, F, LT, 'pintu')])
    w((4.20, 6.92), (X1, 6.92), P, 'ubin_mandi', z0, CE + .05)
    w((X3, 0), (X3, Y3), P, P, z0, CE + .05, [(4.50, 5.42, F, LT, 'pintu')], )
    w((X3, 4.40), (X4, 4.40), P, 'plester_sage', z0, CE + .05, [(.32, 1.22, F, LT, 'pintu'), (2.24, 4.16, F, LT, 'pintu')])
    w((X3, 5.50), (X4, 5.50), P, P, z0, CE + .05, [(1.08, 1.98, F, LT, 'pintu')])
    w((16.40, 4.40), (16.40, 5.50), P, P, z0, CE + .05)
    w((16.40, 5.50), (16.40, Y3), P, 'ubin_mandi', z0, CE + .05, [(.45, 1.33, F, F + 1.95, 'pintu')])
    # ---- tiang
    for x in (X0, X1, X2, X3, X4):
        for y in (Y0, Y3): post(x, y, .0 if y in (Y0, Y3) else F, WT)
    for x, y in ((X0, Y1), (X0, Y2), (X1, Y1), (X1, Y2), (X2, Y1), (X2, Y2), (X3, 4.4), (X3, 5.5), (X4, 4.4), (X4, 5.5), (16.4, 5.5), (16.4, 4.4), (4.2, Y2), (4.2, 6.92), (X1, 6.92), (X2, 6.75), (X3, 2.2), (X3, 7.1), (X2, 1.9)): post(x, y, z1=CE + .02)
    for x in (2.8, 11.18, 16.5): post(x, 0, .0, WT) if x == 11.18 and False else None
    # ---- balok lingkar luar & nageshi
    with S.into(atlas=1):
        for a, b in (((X0, -.05), (X4, -.05)),): S.box(DK, a[0], -.075, PZ - .22, b[0], -.045, PZ - .06, b=.004)
        S.box(DK, X0, Y3 + .045, PZ - .22, X1, Y3 + .075, PZ - .06, b=.004); S.box(DK, X2, Y3 + .045, PZ - .22, X4, Y3 + .075, PZ - .06, b=.004)
        S.box(DK, X0 - .075, 0, PZ - .22, X0 - .045, Y3, PZ - .06, b=.004); S.box(DK, X4 + .045, 0, PZ - .22, X4 + .075, Y3, PZ - .06, b=.004)
def round_window():
    """jendela bundar (marumado) di ujung lorong barat."""
    cy, cz, r = (Y1 + Y2) / 2, F + 1.38, .40; a = np.linspace(0, 2 * np.pi, 49); sx, sz = np.cos(a), np.sin(a)
    for side, atl, mat in ((1, 0, 'plester'), (-1, 1, 'plester_putih')):
        zb, zt = F - .06, (CE + .05 if side > 0 else PZ); y0, y1 = Y1, Y2; x = X0 + side * .05
        k = np.minimum(np.where(sx > 1e-9, (y1 - cy) / np.maximum(sx, 1e-9), np.where(sx < -1e-9, (y0 - cy) / np.minimum(sx, -1e-9), 1e9)), np.where(sz > 1e-9, (zt - cz) / np.maximum(sz, 1e-9), np.where(sz < -1e-9, (zb - cz) / np.minimum(sz, -1e-9), 1e9)))
        t = np.linspace(0, 1, 14)[:, None]; rr = r + (k[None] - r) * t; P = np.stack([np.full(rr.shape, x), cy + rr * sx, cz + rr * sz], 2)
        with S.into(atlas=atl): S.grid(mat, P, UV=np.dstack([P[..., 1], P[..., 2]]), N=np.broadcast_to(A3(side, 0, 0), P.shape), flip=side > 0)
    P = np.stack([np.stack([np.full(49, X0 + d), cy + rr_ * sx, cz + rr_ * sz], 1) for d, rr_ in ((-.085, r + .035), (-.085, r - .012), (.085, r - .012), (.085, r + .035))]); 
    N = np.zeros_like(P); N[0, :, 0] = -1; N[1, :, 1] = -sx; N[1, :, 2] = -sz; N[2] = N[1]; N[3, :, 0] = 1; S.grid(DK, P, N=N); P2 = P[[3, 0]]; N2 = np.zeros_like(P2); N2[..., 1] = sx; N2[..., 2] = sz; S.grid(DK, P2, N=N2)
    for i in range(-3, 4):
        h = np.sqrt(max(0, r * r - (i * .1) ** 2)); S.box('kayu_kisi', -.03, cy + i * .1 - .006, cz - h, -.014, cy + i * .1 + .006, cz + h, d=.06)
        if abs(i) < 3: S.box('kayu_kisi', -.014, cy - np.sqrt(r * r - (i * .13) ** 2), cz + i * .13 - .006, .002, cy + np.sqrt(r * r - (i * .13) ** 2), cz + i * .13 + .006, d=.06)
    t = np.linspace(0, 1, 6)[:, None]
    for sd in (1, -1): P = np.stack([np.full((6, 49), -.034 + (.0 if sd > 0 else -.002)), cy + r * t * sx, cz + r * t * sz], 2); S.grid('washi', P, UV=np.dstack([P[..., 1], P[..., 2]]), N=np.broadcast_to(A3(sd, 0, 0), P.shape), flip=sd < 0)
    S.solid(X0 - .05, Y1, F, X0 + .05, Y2, 3)

def floors():
    Z = A3(0, 0, 1)
    fl = lambda x0, y0, x1, y1, z=F: S.floor(x0, y0, x1, y1, z)
    # lorong, ruang keluarga, kamar, dll — papan kayu
    for x0, y0, x1, y1, al in ((X1 + .05, 1.55, X2 - .05, Y1 + .05, 'x'), (X0 + .05, Y1 + .05, X2 - .0, Y2 - .05, 'x'), (X2 + .0, .05, X3 - .05, Y3 - .05, 'x'), (X3 - .05, .05, X4 - .05, 4.35, 'x'), (X3 - .05, 4.35, X4 - .05, 5.55, 'x'), (4.25, Y2 + .05, X1 - .05, 6.87, 'y'), (X3 + .05, 5.55, 16.35, Y3 - .05, 'y'), (4.2, 6.97, X1 - .05, Y3 - .05, 'y')):
        S.boards(ML, x0, y0, x1, y1, .125, along=al, z=F, var=.11)
    fl(X0, Y1, X2, Y2); fl(X1, 1.55, X2, Y1 + .1); fl(X2 - .1, 0, X3 + .1, Y3); fl(X3, 0, X4, Y3 - .0); fl(X0, 0, X1 + .1, Y1); fl(X0, Y2 - .1, X1, Y3)
    # genkan
    S.quad('ubin_batu', A3(X1 + .05, .05, .20), A3(2.4, 0, 0), A3(0, 1.5, 0)); fl(X1, -.12, X2, 1.56, .20)
    for xa, xb in ((X1 - .02, X1 + .062), (X2 - .062, X2 + .02)): S.box('ubin_batu', xa, .05, .10, xb, 1.52, .56, b=.004, d=.03)
    S.box('ubin_batu', X1 + .05, .03, .10, X2 - .05, .062, .24, d=.03)
    S.box(DK, X1 + .05, 1.50, .20, X2 - .05, 1.60, F + .004, b=.012); S.box('kayu_meja', X1 + .25, 1.12, .20, 7.42, 1.48, .345, b=.012); fl(X1 + .25, 1.12, 7.42, 1.5, .345)
    with S.into(atlas=1):
        S.box('batu', X1 - .02, -2.55, -.1, X2 + .02, -.05, .155, b=.02, d=.08); S.box('batu', X1 + .32, -3.0, -.1, X2 - .32, -2.55, .08, b=.02, d=.08); fl(X1 - .02, -2.55, X2 + .02, .02, .155); fl(X1 + .3, -3.0, X2 - .3, -2.5, .08)
    # tatami: zashiki 10 lembar, kamar kedua 8 lembar
    def mat(x, y, w, d):
        z = F + .004; bw = .028; along = w > d
        S.quad('gelap', A3(x, y, z - .003), A3(w, 0, 0), A3(0, d, 0)); ch = S.share(A3(x, y, z), A3(w, 0, 0), A3(0, d, 0), Z, .035); g = .0015; x += g; y += g; w -= 2 * g; d -= 2 * g; tn = rng.normal(.95, .025); r = rng.random(2)
        if along: S.quad('tatami', A3(x, y + bw, z), A3(w, 0, 0), A3(0, d - 2 * bw, 0), uv0=r, uvswap=True, ch=ch, col=(tn, tn, tn)); [S.quad('heri', A3(x, yy, z + .0008), A3(w, 0, 0), A3(0, bw, 0), ch=ch) for yy in (y, y + d - bw)]
        else: S.quad('tatami', A3(x + bw, y, z), A3(w - 2 * bw, 0, 0), A3(0, d, 0), uv0=r, ch=ch, col=(tn, tn, tn)); [S.quad('heri', A3(xx, y, z + .0008), A3(bw, 0, 0), A3(0, d, 0), ch=ch) for xx in (x, x + w - bw)]
    k, ox, oy = .91, .98, .06
    for a, b, c, d in ((0, 0, 1, 2), (0, 2, 1, 4), (1, 0, 3, 1), (1, 1, 2, 3), (2, 1, 3, 3), (1, 3, 3, 4), (3, 0, 4, 2), (3, 2, 4, 4), (4, 0, 5, 2), (4, 2, 5, 4)): mat(ox + a * k, oy + b * k, (c - a) * k, (d - b) * k)
    k2 = 3.60 / 4; ox, oy = .55, 4.95
    for a, b, c, d in ((0, 0, 2, 1), (2, 0, 4, 1), (0, 1, 1, 3), (1, 1, 3, 2), (1, 2, 3, 3), (3, 1, 4, 3), (0, 3, 2, 4), (2, 3, 4, 4)): mat(ox + a * k2, oy + b * k2, (c - a) * k2, (d - b) * k2)
    S.boards(ML, .05, 4.95, .55, 8.55, .125, along='y', z=F + .004)
    S.quad('ubin_batu', A3(16.45, 5.55, F - .02), A3(2.1, 0, 0), A3(0, 3.0, 0))
    # ---- engawa
    with S.into(node='Engawa', atlas=1):
        for x0, x1 in ((-.12, X1 - .28), (X2 + .28, X4 + .12)):
            S.boards('kayu_engawa', x0, -1.28, x1, -.06, .152, along='x', ln=2.7, z=EN, var=.10, d=.05); S.box(DK, x0, -1.32, EN - .20, x1, -1.28, EN + .002, b=.006); S.box(DK, x0 - .03, -1.32, EN - .16, x0, -.05, EN + .002, b=.004); S.box(DK, x1, -1.32, EN - .16, x1 + .03, -.05, EN + .002, b=.004); fl(x0 - .03, -1.33, x1 + .03, .06, EN)
            S.quad('gelap', A3(x0, -.35, 0), A3(x1 - x0, 0, 0), A3(0, 0, EN - .06), A3(0, -1, 0), d=.2)
        for x in (.0, 2.65, 5.24, 8.42, 10.5, 12.5, 14.5, 16.6, 18.6):
            S.cbox('kayu_engawa', x, -1.20, .06, .12, .12, 2.66, b=.008, solid=True, grain='z', d=.06); S.lathe('batu', [[.0, .11], [.10, .11], [.15, .09], [.17, .03], [.17, -.1]][::-1], 14, x, -1.2)
        for x0, x1 in ((-.9, X1 - .15), (X2 + .15, X4 + .9)): S.box(DK, x0, -1.27, 2.68, x1, -1.13, 2.84, b=.008, d=.06)
        for x in (3.3, 11.2, 16.6): S.pillow('batu', x, -1.72, -.12, 1.0 if x != 11.2 else 1.5, .46, .36, e=.5, e2=.35, seg=24, rows=8); fl(x - .5, -1.95, x + .5, -1.5, .22)
        for x in (X1 + .02, X2 - .02): S.cbox(DK, x, -2.62, .15, .15, .15, 2.60, b=.01, solid=True, grain='z'); S.box('batu', x - .14, -2.76, .10, x + .14, -2.48, .20, b=.02)
        S.box(DK, X1 - .35, -2.70, 2.74, X2 + .35, -2.54, 2.92, b=.01)
        for x in (X1 + .02, X2 - .02): S.box(DK, x - .06, -2.95, 2.72, x + .06, -.05, 2.84, b=.008)
        S.surfgab = None; H = GE + GP * GW
        surf('plester_putih', (GX - 1.35, -2.63, 2.92), (GX + 1.35, -2.63, 2.92), (GX, -2.63, H - .1), (GX, -2.63, H - .1), res=.12); surf('plester_putih', (GX - 1.35, -2.61, 2.92), (GX + 1.35, -2.61, 2.92), (GX, -2.61, H - .1), (GX, -2.61, H - .1), res=.12, flip=True); S.box(DK, GX - .05, -2.66, 2.92, GX + .05, -2.58, H - .02, b=.004)

def ceilings():
    def cl(x0, y0, x1, y1, z=CE, al='x', bat=.455, mat='kayu_langit'):
        with S.into(node='Plafon'):
            with S.frame(A3(x0, y1, z), (1, 0, 0), (0, -1, 0), (0, 0, -1)): S.boards(mat, 0, 0, x1 - x0, y1 - y0, .455, along=al, ln=9, gap=.004, var=.05, stagger=False, d=.05)
            if bat:
                L = x1 - x0 if al == 'y' else y1 - y0; n = int(L / bat)
                for i in range(1, n + 1):
                    q = L * i / (n + 1)
                    if al == 'y': S.box(DK, x0 + q - .014, y0, z - .03, x0 + q + .014, y1, z, skip='+z')
                    else: S.box(DK, x0, y0 + q - .014, z - .03, x1, y0 + q + .014, z, skip='+z')
            for a in ((x0, y0, x1, y0 + .035), (x0, y1 - .035, x1, y1), (x0, y0, x0 + .035, y1), (x1 - .035, y0, x1, y1)): S.box(DK, a[0], a[1], z - .045, a[2], a[3], z, skip='+z')
            S.nolm, o = True, S.nolm; S.quad('gelap', A3(x0 - .1, y0 - .1, z + .03), A3(x1 - x0 + .2, 0, 0), A3(0, y1 - y0 + .2, 0)); S.nolm = o
    cl(.98, .05, X1 - .05, Y1 - .05, al='y'); cl(.05, .05, .92, Y1 - .05, z=CE - .12, bat=0)
    cl(X1 + .05, .05, X2 - .05, Y1 - .05); cl(X0 + .05, Y1 + .05, X2 - .05, Y2 - .05, al='y', bat=.9)
    cl(.05, Y2 + .05, 4.15, Y3 - .05); cl(4.25, Y2 + .05, X1 - .05, 6.87, bat=0); cl(4.25, 6.97, X1 - .05, Y3 - .05, bat=0)
    cl(X3 + .05, .05, X4 - .05, 4.35, al='y'); cl(X3 + .05, 4.45, 16.35, 5.45, al='y', bat=.9); cl(16.45, 4.45, X4 - .05, 5.45, bat=0); cl(X3 + .05, 5.55, 16.35, Y3 - .05); cl(16.45, 5.55, X4 - .05, Y3 - .05, bat=.3)
    # balok penutup di sambungan dua plafon (tanpa petak lightmap, jadi tidak mengubah tata letak atlas)
    for nd, b_ in (('Ruang Tamu', (.915, .05, CE - .165, .985, Y1 - .05, CE)), ('Genkan', (X1 + .05, Y1 - .052, CE - .11, X2 - .05, Y1 + .052, CE))):
        with S.into(node=nd, nolm=True): S.box(DK, *b_, b=.006)
    # ruang keluarga: langit-langit miring terbuka
    with S.into(node='Plafon'):
        x0, x1 = X2 + .05, X3 - .05; H = Y3 / 2; d = .13; z = lambda y: roofz(y) - d
        def lereng(mat, zf, xa, xb, ya, yb, hole=None, res=.12):
            for (p, q, r_, s_) in ([(xa, xb, ya, yb)] if not hole else [(xa, hole[0], ya, yb), (hole[1], xb, ya, yb), (hole[0], hole[1], ya, hole[2]), (hole[0], hole[1], hole[3], yb)]): surf(mat, (p, r_, zf(r_)), (q, r_, zf(r_)), (q, s_, zf(s_)), (p, s_, zf(s_)), res=res, flip=True)
        lereng('kayu_langit', z, x0, x1, .05, H); lereng('kayu_langit', z, x0, x1, H, Y3 - .05, SKY)
        zt = lambda y: roofz(y) + .12; a_, b_, c_, d_ = SKY; e = .02       # selubung cahaya jendela atap
        for p0, p1, nn in (((a_, c_), (a_, d_), 1), ((b_, d_), (b_, c_), -1)): S.grid('kayu_langit', np.array([[(p0[0], p0[1], z(p0[1]) - e), (p1[0], p1[1], z(p1[1]) - e)], [(p0[0], p0[1], zt(p0[1])), (p1[0], p1[1], zt(p1[1]))]]), N=np.broadcast_to(A3(nn, 0, 0), (2, 2, 3)))
        for y_, nn in ((c_, 1), (d_, -1)): surf('kayu_langit', (a_, y_, z(y_) - e), (b_, y_, z(y_) - e), (b_, y_, zt(y_)), (a_, y_, zt(y_)), res=.2, flip=nn > 0)
        for p, q in (((a_, c_), (b_, c_)), ((a_, d_), (b_, d_)), ((a_, c_), (a_, d_)), ((b_, c_), (b_, d_))): S.beam(DK, (*p, z(p[1]) - .012), (*q, z(q[1]) - .012), .05, .035, d=.05)
        for i in range(8):
            x = x0 + .06 + (x1 - x0 - .12) * i / 7
            S.beam(DK, (x, .03, z(.03) - .055), (x, H, z(H) - .055), .075, .11, d=.05); S.beam(DK, (x, Y3 - .03, z(Y3 - .03) - .055), (x, H, z(H) - .055), .075, .11, d=.05)
        S.box(DK, x0, H - .09, z(H) - .32, x1, H + .09, z(H) - .10, b=.012)
        for y in (2.15, 6.45): S.box(DK, x0, y - .07, z(y) - .27, x1, y + .07, z(y) - .11, b=.01)
        for y in (.09, Y3 - .09): S.box(DK, x0, y - .05, 3.98, x1, y + .05, 4.12, b=.008)
        S.nolm, o = True, S.nolm; lereng('gelap', lambda y: roofz(y) - .04, x0 - .1, x1 + .1, 0, H, res=9); lereng('gelap', lambda y: roofz(y) - .04, x0 - .1, x1 + .1, H, Y3, SKY, res=9); S.nolm = o
    # rangka: balok kayu bulat melengkung + soko utama
    with S.into(node='Rangka'):
        px, py = 11.18, 4.95
        for x, bow in ((9.62, .10), (px, .13), (12.74, .10)):
            t = np.linspace(0, 1, 15); y = .06 + t * (Y3 - .12); pts = np.c_[x + .03 * np.sin(t * 7 + x), y, 3.30 + bow * np.sin(np.pi * t)]; S.tube('kayu_tua', pts, .125 + .012 * np.sin(t * 9 + x), seg=14)
            for yy in (2.15, 4.3, 6.45): S.cbox(DK, x, yy, 3.38, .11, .11, z(yy) - .2 - 3.38, b=.008, grain='z')
        S.box(DK, X2 + .05, py - .08, 3.02, X3 - .05, py + .08, 3.24, b=.012); S.cbox(DK, px, py, F, .22, .22, 2.72, b=.014, solid=True, grain='z', d=.04)
        for sx in (-1, 1): S.beam(DK, (px + sx * .08, py, 2.55), (px + sx * .55, py, 3.05), .09, .09)

def doors():
    h = LT - F; Ls = 4.36 / 4 + .012
    x = X0 + 1.10                                       # zashiki <-> engawa
    for i, (sl, op) in enumerate(((0, 0), (-1.03, 1), (1.03, 1), (0, 0))):
        slide(f'shoji ruang tamu {i+1}', 'Shoji ruang tamu', x + i * 4.36 / 4 - (.0 if i == 0 else .006), 0, 0, Ls, h, 'shoji', sl or (1.03 if i == 0 else -1.03), op, tr=(.022 if i in (1, 2) else -.022))
    for i, sl in enumerate((.88, -.88)): slide(f'fusuma ruang tamu {i+1}', 'Fusuma ruang tamu', X1, 1.86 + i * .86, 90, .88, h, 'fusuma', sl, 1 if i == 0 else 0, tr=.018 if i == 0 else -.018)
    for i, sl in enumerate((.92, -.92)): slide(f'masuk {i+1}', 'Pintu masuk', X1 + .30 + i * .94, 0, 0, .96, LT - .20, 'koshi', sl, 0, tr=-.022 if i == 0 else .022, z=.20)
    for i, (sl, op) in enumerate(((1.36, 0), (-1.36, 1), (1.36, 1), (-1.36, 0))): slide(f'kaca ruang keluarga {i+1}', 'Pintu kaca ruang keluarga', X2 + .32 + i * 1.40 - (.0 if i == 0 else .01), 0, 0, 1.415, 2.05, 'kaca', sl, op, tr=(.024 if i in (1, 2) else -.024))
    for i, (sl, op) in enumerate(((.78, 0), (-.78, 0), (.78, 1), (-.78, 0))): slide(f'shoji kamar utama {i+1}', 'Shoji kamar utama', X3 + .56 + i * .80 - (0 if i == 0 else .005), 0, 0, .81, h, 'yukimi', sl, op, tr=(.022 if i in (1, 2) else -.022))
    for i, sl in enumerate((1.09, -1.09)): slide(f'taman dalam {i+1}', 'Pintu kaca taman dalam', X1 + .14 + i * 1.10, Y2, 0, 1.12, h, 'kaca', sl, 0, tr=-.024 if i == 0 else .024)
    slide('lorong', 'Pintu ke ruang keluarga', X2 + .112, Y1 + .06, 90, 1.02, h, 'kaca', -1.0, 1)
    slide('kamar kedua', 'Pintu kamar kedua', 2.53, Y2 - .112, 0, .94, h, 'bilah', -.92, 0); slide('toilet', 'Pintu toilet', 4.40, Y2 - .112, 0, .84, h, 'bilah', -.80, 0)
    slide('lorong timur', 'Pintu ke kamar utama', X3 - .112, 4.48, 90, .96, h, 'bilah', -.94, 1)
    slide('kamar utama', 'Pintu kamar utama', X3 + .30, 4.40 - .112, 0, .94, h, 'bilah', .93, 0); slide('ruang cuci', 'Pintu ruang cuci', X3 + 1.06, 5.50 + .112, 0, .94, h, 'bilah', -.92, 0)
    slide('kamar mandi', 'Pintu kamar mandi', 16.40 - .112, 5.93, 90, .92, F + 1.95 - F, 'kaca_mandi', .90, 1)
    for i, sl in enumerate((.94, -.94)): slide(f'lemari kamar utama {i+1}', 'Lemari kamar utama', X3 + 2.24 + i * .95, 4.40, 0, .97, h, 'fusuma', sl, 0, tr=.018 if i == 0 else -.018)
    for i, sl in enumerate((.73, -.73)): slide(f'lemari kamar kedua {i+1}', 'Lemari futon', 4.20, 7.02 + i * .74, 90, .76, h, 'fusuma', sl, 1 if i == 1 else 0, tr=.018 if i == 0 else -.018)
    # jendela
    def win(x, y, rot, w, h, z, kind, n=2):
        with S.into(node='Jendela'), S.at(x, y, z, rot):
            if kind == 'shoji':
                for i in range(n):
                    with S.at(i * w / n, .02 if i % 2 else -.012, 0): leaf(w / n + .01, h, 'shoji_win')
            sw = .03; S.quad('kaca', A3(0, -.03, 0), A3(w, 0, 0), A3(0, 0, h), ch=(-1, 2, 2, A3(0, 0, 0), A3(1, 0, 0), A3(0, 0, 1)))
            if kind != 'kaca0':
                for i in range(n + 1): u = np.clip(i * w / n, sw / 2, w - sw / 2); S.box(DK, u - sw / 2, -.045, 0, u + sw / 2, -.015, h, b=.002)
                S.box(DK, 0, -.045, 0, w, -.015, sw, b=.002); S.box(DK, 0, -.045, h - sw, w, -.015, h, b=.002)
            if kind == 'kisi':
                m = int(w / .07)
                for i in range(1, m): u = w * i / m; S.box('kayu_kisi', u - .009, -.085, 0, u + .009, -.06, h, d=.08)
    def shoji_leaf(w, h):
        sw = .028
        for a in ((0, 0, sw, h), (w - sw, 0, w, h), (sw, 0, w - sw, .035), (sw, h - .035, w - sw, h)): S.box('kayu_kisi', a[0], -.012, a[1], a[2], .012, a[3], b=.002)
        o, U, V = A3(sw, -.003, .035), A3(w - 2 * sw, 0, 0), A3(0, 0, h - .07); S.quad('washi', o, U, V, A3(0, -1, 0), d=.03); S.quad('washi', o + A3(0, .0015, 0), U, V, A3(0, 1, 0), d=.03)
        for i in range(1, 3): u = sw + (w - 2 * sw) * i / 3; S.box('kayu_kisi', u - .004, -.002, .035, u + .004, .010, h - .035, skip='-z+z-y', d=.06)
        nz = max(2, round(h / .22))
        for j in range(1, nz): z = .035 + (h - .07) * j / nz; S.box('kayu_kisi', sw, -.002, z - .004, w - sw, .010, z + .004, skip='-x+x-y', d=.06)
    global leaf; old = leaf; leaf = lambda w, h, st, side=1: shoji_leaf(w, h) if st == 'shoji_win' else old(w, h, st, side)
    win(X0, Y3 - 2.75, 90, 1.80, 1.18, F + .72, 'kaca') if False else None
    with S.at(X0, Y3, 0, -90): win(.95, 0, 0, 1.80, 1.18, F + .72, 'shoji'); 
    with S.at(X0, Y1, 0, -90): win(.35, 0, 0, 1.20, .44, F + .12, 'shoji')
    with S.at(X1, Y3, 0, 180): win(2.10, 0, 0, 2.10, 1.08, F + .82, 'kaca', 2)
    with S.at(X3, Y3, 0, 180): win(1.55, 0, 0, 3.20, .70, F + 1.02, 'kaca', 3)
    with S.at(X4, Y3, 0, 180): win(2.75, 0, 0, 1.0, .60, F + 1.25, 'kisi', 1)
    with S.at(X4, 0, 0, 90): win(1.35, 0, 0, 1.70, 1.20, F + .55, 'shoji'); win(6.35, 0, 0, 2.0, 1.08, F + .72, 'kaca', 1)
    with S.at(X1, Y2, 0, 90): win(.55, 0, 0, .80, .55, F + 1.25, 'kisi', 1)
    with S.at(X2, Y3, 0, -90): win(.60, 0, 0, 2.35, h - .30, F + .30, 'kaca', 2)
    for i in range(4): win(X2 + .40 + 1.38 * i, 0, 0, 1.22, .48, 3.50, 'kaca', 1)

def build():
    structure(); ext_gables(); floors(); ceilings(); doors(); roof_main(); roof_pent()
