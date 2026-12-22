"""Isi rumah: semua perabot per ruangan."""
import numpy as np
from geo import A3, rng
import house as H
from house import S, F, CE, LT, X0, X1, X2, X3, X4, Y0, Y1, Y2, Y3, DK, surf
WARM = (1., .62, .33); MJ, LG = 'kayu_meja', 'kayu_muda'
SIANG = (1., .80, .58)
def lampu(x, y, z, r, p, c=WARM, s=0.): S.lamp(x, y, z, r, [p * k for k in c] + [s * k for k in SIANG])

# ---------------------------------------------------------------- benda-benda umum
def table(w, d, h, top=.036, leg=.05, mat=MJ, inset=.05, b=.01):
    S.cbox(mat, 0, 0, h - top, w, d, top, b=b)
    for sx in (-1, 1):
        for sy in (-1, 1): S.cbox(mat, sx * (w / 2 - inset - leg / 2), sy * (d / 2 - inset - leg / 2), 0, leg, leg, h - top, b=.006, grain='z', skip='-z+z')
    for sy in (-1, 1): S.cbox(mat, 0, sy * (d / 2 - inset - leg / 2), h - top - .07, w - 2 * inset - 2 * leg, .022, .07, skip='+z')
    for sx in (-1, 1): S.cbox(mat, sx * (w / 2 - inset - leg / 2), 0, h - top - .07, .022, d - 2 * inset - 2 * leg, .07, skip='+z')
def zabuton(x, y, rot, mat='kain_nila', s=.58):
    with S.at(x, y, F + .004, rot): S.pillow(mat, 0, 0, 0, s, s, .085, e=.22, e2=.30, seg=28, rows=8, puff=.45); S.lathe('kain_krem', [[.012, .082], [.010, .089], [0, .090]], 8)
def cup(x, y, z, r=.036, h=.062, mat='keramik'):
    S.lathe(mat, [[0, 0], [r * .62, 0], [r * .7, .006], [r * .95, h * .5], [r, h], [r * .92, h], [r * .85, h * .5], [r * .55, .012], [0, .010]], 16, x, y, z); S.lathe('teh', [[r * .86, h * .62], [0, h * .62]], 16, x, y, z)
def teapot(x, y, z, rot=0, mat='keramik_gelap'):
    with S.at(x, y, z, rot):
        S.lathe(mat, [[0, 0], [.045, 0], [.072, .025], [.080, .055], [.066, .088], [.036, .098], [.034, .104], [.012, .110], [.014, .124], [.006, .132], [0, .132]], 22)
        t = np.linspace(0, 1, 7); S.tube(mat, np.c_[.072 + .062 * t, 0 * t, .05 + .055 * t ** 1.5], .014 - .006 * t, 8)
        a = np.linspace(-.35, np.pi + .35, 14); S.tube('bambu_kering', np.c_[.058 * np.cos(a), 0 * a, .10 + .085 * np.sin(a)], .005, 6)
def vase(x, y, z, prof, mat, seg=22, s=1.): S.lathe(mat, np.array(prof) * s, seg, x, y, z)
BOT = [[0, 0], [.05, 0], [.075, .04], [.085, .10], [.070, .17], [.032, .23], [.026, .28], [.034, .30], [.027, .30], [.022, .27], [0, .26]]
MOON = [[0, 0], [.055, 0], [.10, .035], [.135, .10], [.135, .16], [.10, .225], [.055, .255], [.05, .27], [.043, .27], [.045, .25], [0, .24]]
BOWL = [[0, 0], [.035, 0], [.038, .012], [.075, .035], [.10, .075], [.096, .076], [.07, .04], [.03, .02], [0, .018]]
def branch(x, y, z, h, lean, mat='kulit', leaf=None, seed=1, n=5, size=.17):
    q = np.random.default_rng(seed); t = np.linspace(0, 1, 9); a = q.uniform(0, 6.28); pts = np.c_[x + lean[0] * t ** 1.4 * h + .02 * np.sin(t * 9 + a), y + lean[1] * t ** 1.4 * h + .02 * np.cos(t * 8 + a), z + h * t]; S.tube(mat, pts, .0065 * (1 - .7 * t) + .001, 6)
    if leaf:
        for i in range(n): p = pts[3 + int(q.integers(6))] + q.normal(0, .035, 3); card(leaf, p, size * q.uniform(.7, 1.2), q)
def card(mat, p, s, q, up=.35, rooted=False):
    n = q.normal(0, 1, 3); n[2] = abs(n[2]) * up + .2; n /= np.linalg.norm(n); a = np.cross(n, q.normal(0, 1, 3)); a /= np.linalg.norm(a); b = np.cross(n, a)
    P = np.array([p + (-a - b) * s / 2, p + (a - b) * s / 2, p + (a + b) * s / 2, p + (-a + b) * s / 2]); S.add(mat, P, np.tile(n, (4, 1)), [[0, 1], [1, 1], [1, 0], [0, 0]], [[0, 1, 2], [0, 2, 3]], -1, np.zeros((4, 2)))
def plant(x, y, z, h, seed, pot='keramik_gelap', r=.16, n=34, size=.34, mat='daun_hijau'):
    q = np.random.default_rng(seed); S.lathe(pot, np.array([[0, 0], [.68, 0], [.86, .5], [1, 1.35], [.93, 1.4], [.88, 1.3], [0, 1.25]]) * r, 24, x, y, z)
    for i in range(4):
        a = q.uniform(0, 6.28); l = q.uniform(.05, .22); t = np.linspace(0, 1, 7); S.tube('kulit', np.c_[x + np.cos(a) * l * t ** 1.5, y + np.sin(a) * l * t ** 1.5, z + r * 1.2 + h * q.uniform(.6, .9) * t], .012 * (1 - .6 * t), 6)
    for i in range(n): u = q.normal(0, 1, 3); u /= np.linalg.norm(u); card(mat, A3(x, y, z + r * 1.3 + h * .62) + u * A3(.26, .26, h * .38) * q.uniform(.5, 1), size * q.uniform(.7, 1.15), q)
def books(x0, x1, y, z, hmax=.24, dp=.17, seed=0, up='x'):
    q = np.random.default_rng(seed); x = x0; pal = [(.75, .72, .65), (.20, .27, .36), (.55, .30, .22), (.35, .42, .33), (.88, .84, .76), (.25, .23, .22), (.68, .55, .35)]
    while x < x1 - .02:
        w = q.uniform(.016, .042); h = hmax * q.uniform(.72, 1); 
        if x + w > x1: break
        S.box('buku', x, y, z, x + w - .001, y + dp * q.uniform(.8, 1), z + h, col=pal[q.integers(len(pal))], skip='-z', d=.05); x += w
def andon(x, y, z, s=.20, h=.46, p=.50, legs=True):
    """lampu lantai kertas berangka kayu."""
    for sx in (-1, 1):
        for sy in (-1, 1): S.cbox(DK, x + sx * s / 2, y + sy * s / 2, z, .014, .014, h, grain='z', skip='-z')
    for zz in (.06, h - .03): 
        for sy in (-1, 1): S.box(DK, x - s / 2, y + sy * s / 2 - .006, z + zz, x + s / 2, y + sy * s / 2 + .006, z + zz + .012); S.box(DK, x + sy * s / 2 - .006, y - s / 2, z + zz, x + sy * s / 2 + .006, y + s / 2, z + zz + .012)
    S.cbox('lampu', x, y, z + .072, s - .012, s - .012, h - .105, skip='-z', wuv=True); lampu(x, y, z + h / 2, .09, p)
def pendant(x, y, z, r, h, kind='bulat', p=1.1, top=CE, s=0.):
    L = 'lampu_siang' if s else 'lampu'
    S.cyl('logam_hitam', A3(x, y, z + h * .5), A3(x, y, top), .004, seg=6, cap=False); S.cyl('logam_hitam', A3(x, y, top - .02), A3(x, y, top), .045, seg=14)
    if kind == 'bulat':
        t = np.linspace(-np.pi / 2, np.pi / 2, 30); rr = r * np.cos(t) * (1 + .018 * np.cos(np.arange(30) * np.pi)); S.lathe(L, np.c_[np.maximum(rr, .03 * (np.abs(t) > 1.5)), np.sin(t) * h / 2 + z], 28, x, y)
    elif kind == 'kotak':
        w_ = r * 2
        for sx in (-1, 1):
            for sy in (-1, 1): S.cbox(MJ, x + sx * w_ / 2, y + sy * w_ / 2, z - h / 2, .02, .02, h, grain='z')
        for zz in (z - h / 2, z + h / 2 - .018):
            for sy in (-1, 0, 1): S.box(MJ, x - w_ / 2, y + sy * w_ / 2 - .008, zz, x + w_ / 2, y + sy * w_ / 2 + .008, zz + .018); S.box(MJ, x + sy * w_ / 2 - .008, y - w_ / 2, zz, x + sy * w_ / 2 + .008, y + w_ / 2, zz + .018)
        S.cbox(L, x, y, z - h / 2 + .02, w_ - .02, w_ - .02, h - .04, wuv=True)
    else:
        S.lathe('logam_hitam', [[r, z - h / 2], [r * .96, z - h / 2 + .01], [r * .72, z + h * .15], [r * .22, z + h / 2], [.0, z + h / 2 + .01]], 26, x, y); S.lathe('keramik', [[0, z + h * .40], [r * .20, z + h * .38], [r * .69, z + h * .12], [r * .94, z - h / 2 + .002]], 26, x, y); S.lathe(L, np.c_[.045 * np.cos(np.linspace(-1.57, 1.57, 8)), z - .02 + .045 * np.sin(np.linspace(-1.57, 1.57, 8))], 14, x, y)
    lampu(x, y, z if kind != 'corong' else z - h / 2 - .03, r * .6 if kind != 'corong' else .05, p, s=s)
def drawers(w, d, h, nx, nz, mat=MJ, z=.0, pull=True, face=None, gap=.006, skip=''):
    """bodi lemari; muka di -y lokal."""
    S.cbox(mat, 0, 0, z, w, d, h, b=.006, skip=skip)
    for i in range(nx):
        for j in range(nz):
            a, b = -w / 2 + .02 + (w - .04) * i / nx, -w / 2 + .02 + (w - .04) * (i + 1) / nx; c, e = z + .02 + (h - .04) * j / nz, z + .02 + (h - .04) * (j + 1) / nz
            S.box(face or mat, a + gap / 2, -d / 2 - .014, c + gap / 2, b - gap / 2, -d / 2 + .002, e - gap / 2, b=.003, grain='x', skip='+y')
            if pull: S.cbox('logam_hitam', (a + b) / 2, -d / 2 - .022, (c + e) / 2 + (e - c) * .28, min(.12, (b - a) * .4), .012, .008)

# ---------------------------------------------------------------- 1. genkan & lorong
def genkan():
    with S.into(node='Genkan'):
        with S.at(X2 - .05 - .19, .80, .20 + .16, -90): drawers(1.34, .36, .72, 3, 1, 'kayu_meja', pull=False); S.solid(-.68, -.2, -.16, .68, .2, .8); S.cbox('kayu_meja', 0, 0, .72, 1.38, .40, .03, b=.006); 
        for i in range(24):
            with S.at(X2 - .05 - .19, .80, .36, -90): S.box('kayu_kisi', -.64 + i * .0553, -.206, .03, -.622 + i * .0553, -.192, .69, d=.08)
        S.box('gelap', X2 - .38, .16, .20, X2 - .06, 1.44, .36)
        x, y, z = X2 - .24, 1.14, .36 + .75; vase(x, y, z, MOON, 'keramik'); [branch(x, y, z + .22, .50 + .1 * i, (q0, q1), leaf='daun_momiji', seed=20 + i, n=5, size=.15) for i, (q0, q1) in enumerate(((-.25, .35), (-.12, -.45), (-.3, .0)))]
        vase(X2 - .24, .36, z, BOWL, 'keramik_gelap', s=1.1); S.pillow('batu', X2 - .24, .66, z, .12, .09, .05, e=1, e2=1)
        for i, (dx, r) in enumerate(((0, 4), (.40, -5))):      # geta
            for s in (0, .115):
                with S.at(6.02 + dx + s, .52 + i * .1, .20, 90 + r):
                    S.pillow('kayu_meja', 0, 0, .035, .235, .092, .02, e=.4, e2=.3, seg=18, rows=5); [S.cbox('kayu_meja', q, 0, 0, .018, .085, .037) for q in (-.045, .05)]
                    for sy in (-1, 1): t = np.linspace(0, 1, 6); S.tube('kain_nila' if i else 'kain_merah', np.c_[.065 - .10 * t, sy * .036 * np.sin(t * 1.57), .056 + .032 * np.sin(np.pi * t)], .006, 6)
        S.lathe('keramik_gelap', [[0, 0], [.095, 0], [.105, .02], [.10, .45], [.105, .47], [.095, .47], [.09, .03], [0, .03]], 20, X1 + .20, .28, .20); [S.tube('kain_nila' if i else 'kain_krem', [(X1 + .20 + a, .28 + b, .24), (X1 + .20 - a * 2, .28 - b * 2, 1.02)], .016, 7) for i, (a, b) in enumerate(((.03, .02), (-.03, .03)))]; S.solid(X1 + .05, .15, .2, X1 + .32, .42, .8)
        S.quad('seni', A3(X2 - .055, 3.05, F + 1.0), A3(0, -.62, 0), A3(0, 0, .86), A3(-1, 0, 0), uvrect=(.70, .92, .98, .16)); S.box(DK, X2 - .075, 2.41, F + .98, X2 - .05, 3.07, F + 1.0); S.box(DK, X2 - .075, 2.41, F + 1.86, X2 - .05, 3.07, F + 1.88); S.box(DK, X2 - .075, 2.41, F + .98, X2 - .05, 2.43, F + 1.88); S.box(DK, X2 - .075, 3.05, F + .98, X2 - .05, 3.07, F + 1.88)
        S.box(MJ, X2 - .42, 2.05, F, X2 - .08, 3.35, F + .40, b=.008) if False else None
        with S.at(X2 - .27, 2.75, F, 90): table(1.15, .32, .40, mat=MJ, inset=.03); S.pillow('kain_krem', 0, 0, .40, 1.08, .30, .05, e=.2, e2=.3, seg=26, rows=6); S.solid(-.58, -.16, 0, .58, .16, .5)
        pendant(GXc, .85, 2.50, .17, .26, 'kotak', .75, s=.40); pendant(GXc, 2.75, 2.50, .19, .34, 'bulat', .8, s=.45)
        for x, y in ((1.0, 4.33), (3.4, 4.33)): pendant(x, y, CE - .10, .11, .13, 'kotak', .42, s=.40)
        with S.at(.20, 4.33, F, 0): S.cbox(MJ, .02, 0, 0, .26, .50, .42, b=.01); vase(.02, 0, .42, BOT, 'keramik_gelap'); branch(.02, 0, .68, .34, (.2, .3), leaf='daun_hijau', seed=5, n=5, size=.13); S.solid(-.12, -.26, 0, .16, .26, 1)
    with S.into(node='Noren'):       # tirai kain di pintu masuk
        for i in range(3):
            x0 = X1 + .33 + i * .625; u = np.linspace(0, 1, 15); v = np.linspace(0, 1, 9)[:, None]; P = np.stack([x0 + u * .60 + 0 * v, -.17 - .022 * np.sin(u * 9 + i) * (1 - v), 1.72 + .62 * v + 0 * u], 2)
            S.grid('noren', P, UV=np.dstack([P[..., 0], P[..., 2]])); S.grid('noren', P + A3(0, .003, 0), UV=np.dstack([P[..., 0], P[..., 2]]), flip=True)
            if i == 1:
                for r0, r1 in ((.095, .118), (.0, .05)): t = np.linspace(0, 2 * np.pi, 33); C = np.stack([np.stack([x0 + .30 + r * np.cos(t), np.full(33, -.200), 2.02 + r * np.sin(t)], 1) for r in (r0, r1)]); S.grid('kain_krem', C, N=np.broadcast_to(A3(0, -1, 0), C.shape))
        S.cyl('bambu_kering', A3(X1 + .22, -.17, 2.35), A3(X2 - .22, -.17, 2.35), .014, seg=10)
GXc = (X1 + X2) / 2

# ---------------------------------------------------------------- 2. ruang tamu (zashiki)
def zashiki():
    with S.into(node='Ruang Tamu'):
        # tokonoma
        S.box('kayu_toko', .05, .05, F, .96, 1.88, F + .12, b=.008); S.box(DK, .90, .05, F, .98, 1.88, F + .125, b=.008); S.solid(.05, .05, F, .98, 3.71, F + 2)
        S.tube('kayu_toko', [(.97, 1.93, F), (.965, 1.935, F + .8), (.975, 1.93, F + 1.7), (.97, 1.93, CE)], [.062, .058, .060, .057], 14)
        S.box(DK, .90, .05, 2.42, .99, 1.90, 2.54, b=.006); S.quad('juraku', A3(.945, .05, 2.54), A3(0, 1.85, 0), A3(0, 0, CE - 2.54), A3(1, 0, 0)); S.quad('juraku', A3(.905, .05, 2.54), A3(0, 1.85, 0), A3(0, 0, CE - 2.54), A3(-1, 0, 0))
        S.quad('juraku', A3(.05, 1.955, F), A3(.87, 0, 0), A3(0, 0, CE - F), A3(0, 1, 0)); S.quad('juraku', A3(.05, 1.905, F), A3(.87, 0, 0), A3(0, 0, CE - F), A3(0, -1, 0))
        y0 = .72; S.box('kain_sage', .053, y0, 1.03, .060, y0 + .56, 2.60, d=.03); S.quad('seni', A3(.0615, y0 + .07, 1.22), A3(0, .42, 0), A3(0, 0, 1.12), A3(1, 0, 0), uvrect=(.0, .965, .385, .02)); [S.cyl(DK, A3(.068, y0 - .03, z), A3(.068, y0 + .59, z), .013, seg=10) for z in (1.03, 2.60)]
        vase(.50, 1.42, F + .12, BOT, 'keramik_hijau', s=1.15); [branch(.50, 1.42, F + .42, h, l, leaf='daun_momiji', seed=s, n=n, size=.15) for h, l, s, n in ((.62, (.25, -.35), 31, 7), (.40, (.1, .45), 32, 5), (.30, (.55, .1), 33, 4))]
        S.lathe('keramik_gelap', [[0, 0], [.05, 0], [.055, .01], [.05, .06], [.044, .062], [.04, .015], [0, .012]], 18, .52, .42, F + .12); S.cbox(DK, .52, .42, F + .105, .20, .20, .017, b=.003)
        # chigaidana (rak bertingkat) & lemari
        S.box('kayu_toko', .05, 1.955, F - .02, .98, 3.71, F + .022, b=.004, grain='y')
        with S.at(.31, 2.83, F, 90): drawers(1.70, .50, .10, 1, 1, 'kayu_toko', pull=False)
        S.box('kayu_toko', .05, 1.98, F + 1.02, .42, 3.02, F + 1.05, b=.004); S.box('kayu_toko', .05, 2.70, F + 1.27, .42, 3.71, F + 1.30, b=.004); S.box('kayu_toko', .37, 2.74, F + 1.05, .39, 2.76, F + 1.27); S.box('kayu_toko', .37, 2.98, F + 1.05, .39, 3.0, F + 1.27); 
        with S.at(.25, 2.83, F + 1.98, 90): S.cbox('kayu_toko', 0, 0, 0, 1.72, .36, .40, b=.004); [S.box('washi_pintu', -.85 + .43 * i + .006, -.192, .02, -.42 + .43 * i - .006, -.18, .38, col=(1, .98, .93)) for i in range(4)]; [S.cyl('kuningan', A3(-.85 + .43 * i + (.37 if i % 2 == 0 else .06), -.192, .2), A3(-.85 + .43 * i + (.37 if i % 2 == 0 else .06), -.197, .2), .018, seg=12) for i in range(4)]
        vase(.24, 2.25, F + 1.05, MOON, 'keramik_biru', s=.62); vase(.24, 2.55, F + 1.05, BOWL, 'keramik_gelap', s=.8); cup(.22, 3.20, F + 1.30, .05, .07, 'keramik_hijau'); S.cbox('lak_merah', .24, 3.48, F + 1.30, .17, .24, .09, b=.006)
        # meja rendah + zabuton + teh
        cx, cy = 3.25, 1.88
        with S.at(cx, cy, F + .004): table(1.62, .92, .335, .042, .07, 'kayu_meja', .06); S.solid(-.81, -.46, 0, .81, .46, .7)
        for x, y, r in ((cx - .42, cy - .82, 2), (cx + .42, cy - .80, -3), (cx - .42, cy + .84, 1), (cx + .42, cy + .82, 4)): zabuton(x, y, r)
        z = F + .339; S.cbox('lak_merah', cx + .05, cy, z, .46, .30, .012, b=.004); S.cbox(DK, cx + .05, cy, z + .012, .43, .27, .002); teapot(cx - .04, cy + .02, z + .014, 25); [cup(cx + a, cy + b, z + (.014 if i < 2 else 0)) for i, (a, b) in enumerate(((.15, .06), (.17, -.06), (-.42, -.28), (.42, .28)))]
        vase(cx - .48, cy + .12, z, BOWL, 'keramik_hijau'); [S.pillow('kue', cx - .48 + a, cy + .12 + b, z + .035, .05, .05, .04, e=1, e2=1, seg=10, rows=6, col=c) for a, b, c in ((.02, .02, (1, .75, .78)), (-.03, .0, (.8, .9, .65)), (.01, -.035, (1, .95, .85)))]
        pendant(cx, cy, 2.36, .24, .30, 'kotak', 1.5); andon(5.22, .42, F + .004, .22, .56, .42); andon(.52, .17, F + .12, .13, .28, .16) if False else None
        # nageshi
        for a in ((.98, .05, 5.53, .085), (.98, 3.675, 5.53, 3.71)): S.box(DK, a[0], a[1], LT + .06, a[2], a[3], LT + .15, b=.004)
        S.box(DK, 5.495, .05, LT + .06, 5.53, 3.71, LT + .15, b=.004)

# ---------------------------------------------------------------- 3. ruang keluarga, makan, dapur
def cushion(x, y, z, mat, rot=0, tilt=70, s=.44):
    a = np.radians(tilt); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    with S.at(x, y, z, rot):
        with S.at(0, 0, 0, R=R): S.pillow(mat, 0, 0, -.06, s, s, .15, e=.35, e2=.45, seg=26, rows=10, puff=.55)
def sofa(w, d=.86, mat='kain_krem', chaise=None):
    S.cbox('kayu_meja', 0, 0, .10, w, d, .07, b=.01); [S.cbox('kayu_meja', sx * (w / 2 - .12), sy * (d / 2 - .1), 0, .06, .06, .10) for sx in (-1, 1) for sy in (-1, 1)]
    n = 3 if w > 2 else 2; sw = (w - .28) / n
    for i in range(n): S.pillow(mat, -w / 2 + .14 + sw * (i + .5), -.07, .165, sw - .008, d - .16, .20, e=.13, e2=.20, seg=28, rows=9, puff=.12); S.pillow(mat, -w / 2 + .14 + sw * (i + .5), d / 2 - .15, .34, sw - .012, .22, .40, e=.25, e2=.35, seg=24, rows=9, puff=.1)
    S.cbox('kayu_meja', 0, d / 2 - .025, .17, w, .05, .46, b=.01)
    for sx in (-1, 1): S.cbox('kayu_meja', sx * (w / 2 - .035), 0, .17, .07, d, .035, b=.008); S.cbox('kayu_meja', sx * (w / 2 - .035), 0, .52, .09, d - .04, .035, b=.01); [S.cbox('kayu_meja', sx * (w / 2 - .035), sy * (d / 2 - .06), .2, .05, .05, .33, b=.006) for sy in (-1, 1)]
def chair(x, y, rot, seat='kain_krem'):
    with S.at(x, y, F, rot):
        for sx in (-1, 1): S.beam(LG, (sx * .21, -.19, 0), (sx * .19, -.17, .43), .032, .032, b=.008); S.beam(LG, (sx * .21, .22, 0), (sx * .195, .20, .72), .032, .032, b=.008); S.beam(LG, (sx * .20, -.18, .22), (sx * .20, .21, .22), .02, .022)
        S.cbox(LG, 0, 0, .40, .44, .42, .03, b=.008); S.pillow(seat, 0, 0, .425, .42, .40, .05, e=.25, e2=.3, seg=22, rows=6)
        a = np.linspace(-.24, np.pi + .24, 18); S.tube(LG, np.c_[.225 * np.cos(a), .03 + .19 * np.sin(a), .70 + .03 * np.sin(a)], .015, 8); [S.beam(LG, (q, .215, .43), (q * .9, .215, .72), .012, .02) for q in (-.07, 0, .07)]
        S.solid(-.22, -.2, 0, .22, .23, .8)
def living():
    with S.into(node='Ruang Keluarga'):
        # karpet, sofa, meja kopi
        S.box('karpet', 9.15, .85, F, 12.55, 3.35, F + .012, b=.004); 
        with S.at(9.02 + .10, 2.05, F, 90): sofa(2.55); S.solid(-1.28, -.43, 0, 1.28, .43, .75); cushion(-.92, .10, .50, 'kain_nila', 6, 66); cushion(.88, .12, .50, 'kain_sage', -8, 64); cushion(.50, .10, .49, 'kain_terakota', 4, 66, .38)
        with S.at(10.95, 3.72, F, 0):   # kursi santai
            S.cbox('kayu_meja', 0, 0, .12, .74, .74, .05, b=.01); [S.cbox('kayu_meja', a * .33, b * .33, 0, .05, .05, .13) for a in (-1, 1) for b in (-1, 1)]; S.pillow('kain_abu', 0, -.03, .165, .72, .70, .20, e=.2, e2=.25, seg=28, rows=9, puff=.15); S.pillow('kain_abu', 0, .30, .33, .72, .20, .42, e=.3, e2=.4, seg=24, rows=9, puff=.15); S.solid(-.38, -.38, 0, .38, .4, .7)
        with S.at(10.72, 2.05, F + .012):   # meja kopi lempeng kayu
            a = np.linspace(0, 2 * np.pi, 41); r = 1 + .05 * np.sin(2 * a + 1) + .03 * np.sin(3 * a) + .018 * np.sin(5 * a + 2); X, Y = .40 * r * np.cos(a), .68 * r * np.sin(a)
            P = np.stack([np.stack([X * k, Y * k, np.full(41, z)], 1) for k, z in ((.0, .30), (.93, .30), (.985, .31), (1, .325), (.985, .345), (.95, .35), (.0, .35))]); S.grid('kayu_meja', P, UV=np.dstack([P[..., 1] + 3.3, P[..., 0] + .4]), wrap=True)
            for y in (-.38, .38): S.cbox(DK, 0, y, 0, .46, .05, .30, b=.008, grain='z')
            S.solid(-.38, -.62, 0, .38, .62, .7); teapot(-.05, .22, .35, 60); cup(.12, .34, .35); cup(.14, .08, .35); [S.cbox('buku', .02 + .01 * i, -.30, .35 + .022 * i, .19, .26, .021, col=c, b=.002) for i, c in enumerate(((.2, .27, .36), (.85, .80, .70), (.55, .30, .22)))]
        # rak TV di dinding timur
        with S.at(X3 - .05 - .20, 2.05, F, -90):
            drawers(2.6, .38, .30, 4, 1, 'kayu_meja', z=.10, pull=False); S.cbox('gelap', 0, .02, 0, 2.4, .3, .10); S.solid(-1.3, -.2, 0, 1.3, .2, .8); S.cbox('logam_hitam', 0, .06, .40, .5, .18, .012); S.cbox('logam_hitam', 0, .08, .41, .06, .03, .1); S.box('logam_hitam', -.72, .06, .49, .72, .095, 1.31, b=.006); S.quad('layar', A3(-.71, .0595, .50), A3(1.42, 0, 0), A3(0, 0, .80), A3(0, -1, 0)); vase(-1.05, 0, .40, MOON, 'keramik', s=.8); vase(1.0, .02, .40, BOT, 'keramik_biru', s=.95); vase(1.18, -.05, .40, BOWL, 'keramik_gelap', s=.7)
        for i in range(34): S.box('kayu_kisi', X3 - .052 - .022, .42 + i * .0985, F + .0, X3 - .05, .42 + i * .0985 + .034, F + 2.44, d=.06, skip='+x-z')
        # rak buku di dinding barat
        with S.at(X2 + .05 + .15, 1.18, F, 90):
            w, d, h = 1.7, .28, 1.95; [S.box('kayu_meja', a, -d / 2, 0, a + .026, d / 2, h, b=.004) for a in (-w / 2, -.013 - .2, w / 2 - .026)]; zs = (.04, .44, .82, 1.18, 1.54, h - .026)
            for z in zs: S.box('kayu_meja', -w / 2 + .02, -d / 2 + .005, z, w / 2 - .02, d / 2, z + .024, b=.003)
            S.quad('kayu_meja', A3(-w / 2, d / 2 - .004, 0), A3(w, 0, 0), A3(0, 0, h), A3(0, -1, 0)); S.solid(-w / 2, -d / 2, 0, w / 2, d / 2, h)
            for i, (a, b, z, sd) in enumerate(((-.82, -.35, .064, 1), (-.18, .5, .064, 2), (-.82, -.5, .464, 3), (.1, .8, .464, 4), (-.75, -.25, .844, 5), (-.15, .25, 1.204, 6), (.3, .8, 1.564, 7))): books(a, b, -.09, z, .27 if z < .5 else .24, seed=sd)
            vase(.62, -.02, .064, MOON, 'keramik_gelap', s=.85); vase(-.38, -.02, .464, BOWL, 'keramik_hijau'); vase(.0, -.02, .844, BOT, 'keramik'); vase(.45, -.02, .844, MOON, 'keramik_biru', s=.8); vase(-.6, 0, 1.204, MOON, 'keramik', s=.8); vase(.6, 0, 1.204, BOT, 'keramik_hijau', s=.85); S.cbox('bambu_kering', -.55, -.01, 1.564, .34, .22, .17, b=.012); vase(.03, 0, 1.564, BOWL, 'keramik', s=.9)
        plant(13.75, .48, F, 1.15, 3, 'keramik', .19, 46, .40); S.solid(13.55, .3, F, 13.95, .68, F + 1)
        # lampu lantai kertas
        S.cyl('logam_hitam', A3(8.55, 3.42, F), A3(8.55, 3.42, F + .02), .14, seg=20); S.cyl('logam_hitam', A3(8.55, 3.42, F), A3(8.55, 3.42, F + 1.2), .009, seg=8); t = np.linspace(-1.5, 1.5, 26); S.lathe('lampu', np.c_[.20 * np.cos(t) * (1 + .02 * np.cos(np.arange(26) * np.pi)), F + 1.35 + .25 * np.sin(t)], 26, 8.55, 3.42); lampu(8.55, 3.42, F + 1.35, .16, .85) if False else None
        lampu(8.55, 3.42, F + 1.35, .16, .85); S.solid(8.45, 3.3, F, 8.65, 3.52, F + 1)
        pendant(10.9, 2.15, 2.72, .36, .54, 'bulat', 2.3, top=H.roofz(2.15) - .30)
    with S.into(node='Ruang Makan'):
        cx, cy = 9.35, 6.40
        with S.at(cx, cy, F, 90): table(1.90, .88, .72, .045, .065, 'kayu_meja', .07, b=.014); S.solid(-.95, -.44, 0, .95, .44, .75)
        for y, x, r in ((cy - .48, cx - .62, 90), (cy + .48, cx - .62, 90), (cy - .48, cx + .62, -90), (cy + .48, cx + .62, -90)): chair(x, y, r, 'kain_nila' if x < cx else 'kain_krem')
        z = F + .72; S.quad('kain_sage', A3(cx - .16, cy - .95, z + .0015), A3(.32, 0, 0), A3(0, 1.9, 0)); vase(cx, cy, z, BOT, 'keramik', s=.9); [branch(cx, cy, z + .22, .3, l, leaf='daun_hijau', seed=s, n=5, size=.13) for l, s in (((.4, .2), 41), ((-.3, .4), 42), ((.0, -.5), 43))]
        for y in (cy - .48, cy + .48):
            for sx in (-1, 1): S.lathe('keramik_gelap', [[0, 0], [.07, 0], [.12, .014], [.118, .018], [.07, .006], [0, .006]], 24, cx + sx * .29, y, z); S.lathe('keramik', np.array(BOWL) * .62, 18, cx + sx * .29, y, z + .006); S.box('kayu_kisi', cx + sx * .13 - .003, y - .11, z + .003, cx + sx * .13 + .003, y + .11, z + .009, d=.05); S.box('kayu_kisi', cx + sx * .115 - .003, y - .11, z + .003, cx + sx * .115 + .003, y + .11, z + .009, d=.05)
        for y in (cy - .5, cy + .5): pendant(cx, y, F + 1.42, .19, .20, 'corong', .95, top=H.roofz(y) - .30, s=.34)
        plant(8.42, 5.12, F, .85, 9, 'keramik_gelap', .15, 26, .32, 'daun_hijau'); S.solid(8.28, 4.98, F, 8.56, 5.26, F + 1)
    with S.into(node='Dapur'):
        y1 = Y3 - .05; d = .62; h = .88
        with S.at((10.35 + 13.42) / 2, y1 - d / 2, F):       # meja dapur utara; muka di -y
            w = 13.42 - 10.35; S.cbox('gelap', 0, .04, 0, w, d - .1, .09); drawers(w, d - .02, h - .09 - .035, 5, 2, 'kayu_meja', z=.09, pull=True, skip='+z'); S.solid(-w / 2, -d / 2, 0, w / 2, d / 2, 2)
            t = h - .035; sx = -.45; sw, sd = .62, .38       # meja batu + lubang bak cuci
            for a in ((-w / 2, -d / 2 - .01, sx - sw / 2, d / 2), (sx + sw / 2, -d / 2 - .01, w / 2, d / 2), (sx - sw / 2, -d / 2 - .01, sx + sw / 2, -sd / 2 - .02), (sx - sw / 2, sd / 2 - .02, sx + sw / 2, d / 2)): S.box('batu_meja', a[0], a[1], t, a[2], a[3], h, b=.004, wuv=True)
            zz = h - .19; o = A3(sx - sw / 2, -sd / 2 - .02, zz); S.quad('baja', o, A3(sw, 0, 0), A3(0, sd, 0)); S.quad('baja', o, A3(0, sd, 0), A3(0, 0, .185), A3(1, 0, 0)); S.quad('baja', o + A3(sw, 0, 0), A3(0, sd, 0), A3(0, 0, .185), A3(-1, 0, 0)); S.quad('baja', o, A3(sw, 0, 0), A3(0, 0, .185), A3(0, 1, 0)); S.quad('baja', o + A3(0, sd, 0), A3(sw, 0, 0), A3(0, 0, .185), A3(0, -1, 0)); S.cyl('logam_hitam', o + A3(sw / 2, sd / 2, 0), o + A3(sw / 2, sd / 2, .004), .035, seg=16)
            a = np.linspace(0, np.pi, 12); S.tube('baja', np.r_[[[sx, .235, h]], np.c_[np.full(12, sx), .155 + .08 * np.cos(a), h + .24 + .08 * np.sin(a)], [[sx, .075, h + .17]]], .011, 10); S.cyl('baja', A3(sx, .235, h), A3(sx, .235, h + .03), .022, seg=14); S.cyl('baja', A3(sx + .05, .235, h + .05), A3(sx + .11, .235, h + .07), .007, seg=8)
            S.box('kaca_hitam', .62, -.24, h, 1.22, .22, h + .008, b=.003)       # kompor tanam
            for a_, b_ in ((.78, .0), (1.06, .0)): t_ = np.linspace(0, 2 * np.pi, 25); C = np.stack([np.stack([a_ + r * np.cos(t_), b_ + r * np.sin(t_), np.full(25, h + .0085)], 1) for r in (.085, .090)]); S.grid('keramik', C, N=np.broadcast_to(A3(0, 0, 1), C.shape))
            S.lathe('besi_tuang', [[0, 0], [.095, 0], [.115, .03], [.118, .10], [.125, .105], [.112, .11], [.112, .118], [.02, .135], [.02, .155], [0, .157]], 24, .78, 0, h + .009); [S.pillow('besi_tuang', .78 + s * .135, 0, h + .09, .045, .03, .018, e=.6, e2=.6, seg=10, rows=5) for s in (-1, 1)]
            S.box(LG, -1.28, -.12, h, -.92, .12, h + .022, b=.005); S.pillow('sayur', -1.12, -.02, h + .022, .16, .055, .05, e=1, e2=1, col=(.45, .62, .25)); S.pillow('sayur', -1.0, .05, h + .022, .07, .07, .065, e=1, e2=1, col=(.80, .22, .12)); S.pillow('sayur', -1.2, .06, h + .022, .07, .07, .065, e=1, e2=1, col=(.85, .45, .12))
            [S.lathe('keramik' if i % 2 else 'keramik_gelap', [[0, 0], [.04, 0], [.045, .02], [.045, .11], [.03, .13], [.032, .145], [0, .15]], 16, .22 + .11 * i, .20, h) for i in range(3)]
        for a, b in (((9.75, 13.42), None),):    # rak gantung terbuka di atas jendela
            S.box('kayu_meja', a[0], y1 - .27, F + 1.86, a[1], y1, F + 1.892, b=.005); [S.box(DK, x, y1 - .26, F + 1.80, x + .03, y1, F + 1.86) for x in (9.8, 11.5, 13.35)]
            q = np.random.default_rng(4); x = 9.9
            while x < 13.2: k = q.integers(4); vase(x, y1 - .14, F + 1.892, (BOWL, BOWL, MOON, BOT)[k], ('keramik', 'keramik_gelap', 'keramik_biru', 'keramik_hijau')[q.integers(4)], s=(.9, 1.1, .7, .65)[k]); x += q.uniform(.22, .42)
        with S.at((13.44 + X3 - .05) / 2, y1 - .35, F): w = X3 - .05 - 13.44; S.box('kulkas', -w / 2 + .01, -.35, .03, w / 2 - .01, .35, 1.80, b=.012); S.box('logam_hitam', -w / 2 + .01, -.353, .74, w / 2 - .01, -.349, .75); [S.box('logam_hitam', -w / 2 + .05, -.375, a, -w / 2 + .065, -.35, b, b=.003) for a, b in ((.42, .70), (.80, 1.15))]; S.solid(-w / 2, -.36, 0, w / 2, .36, 2)
        with S.at(12.25, 6.38, F, 180):     # meja pulau
            w, d = 2.05, .82; S.cbox('gelap', 0, 0, 0, w - .16, d - .16, .08); S.cbox('kayu_meja', 0, .08, .08, w - .06, d - .22, .775, b=.006); S.cbox('batu_meja', 0, 0, .855, w, d, .04, b=.006, wuv=True); S.solid(-w / 2, -d / 2, 0, w / 2, d / 2, 1)
            for i in range(30): u = -w / 2 + .05 + i * (w - .1) / 30; S.box('kayu_kisi', u, d / 2 - .035, .09, u + .036, d / 2 - .018, .85, d=.08, skip='-y')
            vase(-.55, .08, .895, BOWL, 'keramik', s=1.5); [S.pillow('sayur', -.55 + a, .08 + b, .945, .075, .075, .07, e=1, e2=1, seg=14, rows=8, col=(.90, .50, .10)) for a, b in ((.05, .02), (-.05, .03), (0, -.05), (.0, .0))]; teapot(.5, .05, .895, 200, 'besi_tuang'); S.box(LG, .15, -.16, .895, .42, .02, .915, b=.004)
        for x in (11.65, 12.25, 12.85):
            with S.at(x, 5.76, F): S.lathe(LG, [[0, .60], [.15, .60], [.165, .61], [.165, .635], [.15, .645], [0, .64]], 26); [S.beam(LG, (sx * .15, sy * .15, 0), (sx * .09, sy * .09, .605), .028, .028, b=.006) for sx in (-1, 1) for sy in (-1, 1)]; [S.beam(LG, (sx * .135, -.135, .2), (sx * .135, .135, .2), .018, .02) for sx in (-1, 1)]; [S.beam(LG, (-.135, sx * .135, .25), (.135, sx * .135, .25), .018, .02) for sx in (-1, 1)]; S.solid(-.16, -.16, 0, .16, .16, .7)
        for x in (11.7, 12.8): pendant(x, 6.38, F + 1.50, .14, .17, 'corong', .85, top=H.roofz(6.38) - .30, s=.30)
        lampu(11.2, y1 - .33, F + 1.80, .04, .30, s=.22); lampu(12.7, y1 - .33, F + 1.80, .04, .30, s=.22)

# ---------------------------------------------------------------- 4. kamar utama
def duvet(w, l, z, mat, seed, h=.09, drop=.12, v0=-1., v1=1., off=0., wo=0.):
    """selimut berlipat halus; v0..v1 = bagian panjang yang dipakai, off = ketebalan di atas selimut dasar (untuk throw)."""
    q = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, 52), np.linspace(v0, v1, max(8, int(48 * (v1 - v0) / 2)))); ph = q.uniform(0, 6, 9)
    wr = sum(np.sin(u * a + v * b + p) * c for a, b, p, c in ((3.1, 5.2, ph[0], .011), (-4.4, 2.6, ph[1], .010), (7.5, 1.5, ph[2], .006), (2.0, 9.5, ph[3], .006), (-8.2, 8.8, ph[4], .004), (13, -6, ph[5], .0025), (5, 17, ph[6], .002)))
    eu, ev = np.abs(u), np.abs(v); f = lambda e: np.clip((e - .84) / .16, 0, 1); s = np.maximum(f(eu), f(ev)); top = z + h * (1 - s ** 2.4) - drop * np.clip((np.maximum(eu, ev) - .93) / .07, 0, 1) ** 1.35 + wr * (1 - .6 * s)
    side = np.clip((eu - .86) / .14, 0, 1); endd = np.clip((ev - .86) / .14, 0, 1); lift = off * (1 - np.maximum(side, endd)); P = np.stack([u * (w / 2 + wo) + np.sign(u) * off * side + .006 * np.sin(v * 23 + ph[7]) * side, v * l / 2 + np.sign(v) * off * endd + .006 * np.sin(u * 19 + ph[8]) * endd, top + lift], 2); S.grid(mat, P, UV=np.dstack([P[..., 0], P[..., 1]]))
def bedroom():
    with S.into(node='Kamar Tidur Utama'):
        S.box('karpet', 15.3, .75, F, 17.5, 3.25, F + .012, b=.004)
        with S.at(X3 + .05 + 1.12, 1.98, F, 90):          # ranjang; kepala di dinding barat (y+ lokal)
            S.cbox('kayu_meja', 0, 0, .10, 2.02, 2.20, .13, b=.014); S.cbox('gelap', 0, 0, 0, 1.7, 1.95, .10); S.box('kayu_meja', -1.06, 1.04, .0, 1.06, 1.115, .86, b=.012)
            for i in range(20): S.box('kayu_kisi', -1.03 + i * .1045, 1.025, .26, -1.03 + i * .1045 + .06, 1.042, .82, d=.06, skip='+y')
            S.pillow('sprei', 0, .0, .22, 1.70, 2.02, .22, e=.10, e2=.14, seg=48, rows=10); 
            with S.at(0, -.30, 0): duvet(1.88, 1.50, .43, 'sprei_selimut', 3, drop=.17); duvet(1.88, 1.50, .43, 'kain_nila', 3, drop=.20, v0=-.72, v1=-.02, off=.014, wo=.004)
            for sx in (-1, 1): S.pillow('sprei', sx * .43, .73, .42, .66, .42, .16, e=.32, e2=.45, seg=26, rows=10, puff=.4); S.pillow('kain_sage', sx * .40, .53, .45, .48, .30, .14, e=.32, e2=.45, seg=24, rows=9, puff=.4)
            S.solid(-1.01, -1.1, 0, 1.01, 1.12, .7)
        for y, k in ((.62, 0), (3.34, 1)):
            with S.at(X3 + .05 + .23, y, F): S.cbox('kayu_meja', 0, 0, 0, .40, .40, .42, b=.01); S.box('kayu_kisi', .195, -.17, .23, .206, .17, .39, b=.003); S.solid(-.2, -.2, 0, .2, .2, .7); (cup(.08, -.1, .42, .035, .08, 'keramik') if k == 0 else S.cbox('buku', .02, -.06, .42, .14, .20, .025, col=(.2, .27, .36)))
            andon(X3 + .05 + .20, y + .05, F + .42, .15, .30, .42)
        with S.at(X4 - .05 - .22, 2.2, F, -90):       # meja rias rendah di bawah jendela
            drawers(1.75, .42, .40, 3, 1, 'kayu_meja', z=.10); S.cbox('gelap', 0, 0, 0, 1.6, .34, .1); S.solid(-.88, -.21, 0, .88, .21, .7); vase(-.62, 0, .50, MOON, 'keramik', s=.8); [branch(-.62, 0, .68, .34, l, leaf='daun_hijau', seed=s, n=5, size=.13) for l, s in (((.3, .1), 51), ((-.4, .0), 52))]; [S.cbox('buku', .55, -.02, .50 + .022 * i, .2, .26, .021, col=c, b=.002) for i, c in enumerate(((.55, .30, .22), (.85, .8, .7)))]
        plant(18.15, .48, F, 1.0, 14, 'keramik', .17, 36, .36); S.solid(18.0, .3, F, 18.35, .65, F + 1)
        with S.at(17.55, 3.62, F, 200):    # kursi baca
            [S.beam(LG, (sx * .27, -.27, 0), (sx * .27, -.24, .40), .035, .035, b=.008) for sx in (-1, 1)]; [S.beam(LG, (sx * .27, .28, 0), (sx * .27, .34, .78), .035, .035, b=.008) for sx in (-1, 1)]; [S.beam(LG, (sx * .27, -.29, .52), (sx * .27, .33, .54), .05, .025, b=.008) for sx in (-1, 1)]; [S.beam(LG, (sx * .27, -.245, .38), (sx * .27, -.245, .53), .03, .03) for sx in (-1, 1)]; S.cbox(LG, 0, 0, .25, .54, .56, .03, b=.006); S.pillow('kain_terakota', 0, -.01, .28, .52, .54, .12, e=.2, e2=.3, seg=26, rows=8, puff=.2)
            with S.at(0, .27, .55, 0): cushion(0, 0, .02, 'kain_terakota', 0, 78, .50)
            S.solid(-.3, -.3, 0, .3, .35, .8)
        S.quad('seni', A3(X3 + .056, 2.42, F + 1.12), A3(0, -.88, 0), A3(0, 0, .56), A3(1, 0, 0), uvrect=(.98, .92, .44, .60)) if False else None
        with S.at(X3 + .05, 1.98, F + 1.12, 90): S.box(DK, -.56, -.022, 0, .56, .0, .62, b=.004); S.quad('seni', A3(-.53, -.0235, .03), A3(1.06, 0, 0), A3(0, 0, .56), A3(0, -1, 0), uvrect=(.43, .90, .99, .58))
        pendant(16.35, 2.2, 2.52, .27, .40, 'bulat', 1.25)
        # lemari (di balik pintu fusuma)
        for z in (.0, 1.0, 1.75): S.box('kayu_muda', 16.46, 4.46, F + z, 18.54, 5.44, F + z + .025)
        for i in range(4): S.pillow('sprei' if i % 2 else 'kain_sage', 17.0, 4.95, F + 1.03 + .12 * i, .85, .7, .13, e=.2, e2=.35, seg=20, rows=6)
        S.cbox('bambu_kering', 18.0, 4.85, F + 1.03, .5, .4, .28, b=.01); S.cbox('bambu_kering', 17.9, 4.85, F + .03, .6, .5, .36, b=.01); S.solid(16.45, 4.47, F, 18.55, 5.45, F + 2)
    with S.into(node='Lorong Timur'):
        S.cbox(MJ, 16.18, 4.95, F, .30, .62, .75, b=.008); S.solid(16.03, 4.64, F, 16.33, 5.26, F + 1); vase(16.18, 4.95, F + .75, MOON, 'keramik_gelap'); [branch(16.18, 4.95, F + .97, .42, l, leaf='daun_momiji', seed=s, n=5, size=.14) for l, s in (((-.2, .35), 61), ((-.1, -.4), 62))]; pendant(15.3, 4.95, CE - .10, .11, .13, 'kotak', .42, s=.55)

# ---------------------------------------------------------------- 5. kamar kedua
def second():
    with S.into(node='Kamar Tidur Kedua'):
        z = F + .006
        with S.at(2.62, 7.28, z):       # futon; kepala di utara
            S.pillow('sprei', 0, 0, 0, 1.10, 2.05, .13, e=.12, e2=.2, seg=40, rows=8)
            with S.at(0, -.24, 0): duvet(1.22, 1.54, .125, 'kain_futon', 7, h=.08, drop=.10); duvet(1.22, 1.54, .125, 'sprei', 7, h=.08, drop=.10, v0=.62, v1=1., off=.010, wo=.003)
            S.pillow('sprei', 0, .78, .12, .56, .36, .12, e=.35, e2=.5, seg=24, rows=9, puff=.35); S.solid(-.55, -1.0, 0, .55, 1.02, .6)
        with S.at(.05 + .27, 6.75, F, 90):      # meja belajar rendah
            S.cbox('kayu_meja', 0, 0, .33, 1.70, .50, .035, b=.008); [S.cbox('kayu_meja', sx * .80, 0, 0, .04, .46, .33, b=.005, grain='z') for sx in (-1, 1)]; S.solid(-.85, -.25, 0, .85, .25, .8)
            S.box('baja', -.16, -.16, .365, .16, .06, .377, b=.003)
            with S.at(0, .06, .377, R=np.array([[1, 0, 0], [0, np.cos(1.88), -np.sin(1.88)], [0, np.sin(1.88), np.cos(1.88)]])): S.box('baja', -.16, 0, -.006, .16, .21, 0, b=.002); S.quad('layar', A3(-.15, .01, .0008), A3(.30, 0, 0), A3(0, .19, 0), A3(0, 0, 1))
            S.box('logam_hitam', -.145, -.15, .3775, .145, -.03, .3785); books(.35, .75, -.02, .365, .20, .14, 11); cup(-.40, -.05, .365, .04, .09, 'keramik_biru'); [S.tube(LG, [(-.40 + a, -.05 + b, .39), (-.40 + a * 2.6, -.05 + b * 2.6, .53)], .0035, 5) for a, b in ((.01, .005), (-.008, .01), (.002, -.012))]; S.cbox('buku', -.62, -.05, .365, .20, .27, .015, col=(.88, .84, .76))
            S.cyl('logam_hitam', A3(.26, .15, .365), A3(.26, .15, .38), .06, seg=16); S.tube('logam_hitam', [(.26, .15, .37), (.27, .15, .62), (.16, .06, .76)], .006, 6); S.lathe('logam_hitam', [[.075, 0], [.05, .06], [.0, .075]], 18, .15, .05, .70); lampu(.15, .05, .69, .03, .20)
        with S.at(.98, 6.75, F + .004, 90): S.pillow('kain_nila', 0, 0, 0, .50, .50, .07, e=.2, e2=.3, seg=24, rows=7, puff=.3); S.beam(LG, (-.2, -.24, .02), (-.2, -.38, .42), .03, .02); S.beam(LG, (.2, -.24, .02), (.2, -.38, .42), .03, .02); [S.beam(LG, (-.21, -.24 - .14 * k, .02 + .4 * k), (.21, -.24 - .14 * k, .02 + .4 * k), .02, .05, b=.005) for k in (.5, .75, .98)]
        andon(3.55, 8.26, F + .006, .20, .46, .50); pendant(2.35, 6.75, 2.46, .22, .26, 'kotak', 1.05)
        with S.at(3.35, 5.19, F, 180) if False else S.at(1.30, 5.10, F, 180):  # rak rendah
            drawers(1.0, .30, .62, 2, 2, 'kayu_meja'); S.solid(-.5, -.16, 0, .5, .16, .8); vase(-.3, 0, .62, BOT, 'keramik_hijau', s=.8); books(-.05, .4, -.07, .62, .2, .14, 12)
        for x0 in (4.27,):      # isi lemari futon
            S.box('kayu_muda', x0, 6.98, F + .85, X1 - .06, 8.54, F + .89); [S.pillow(m, 4.93, 8.0, F + zz, 1.0, .95, .17, e=.15, e2=.3, seg=26, rows=7) for m, zz in (('sprei', .02), ('kain_futon', .17), ('sprei', .32), ('kain_sage', .47), ('sprei', .90), ('kain_nila', 1.05))]; S.cbox('bambu_kering', 4.8, 7.3, F + .90, .5, .42, .30, b=.01); S.cbox('bambu_kering', 4.8, 7.3, F + .02, .55, .45, .40, b=.01)
        S.solid(4.25, 6.98, F, X1 - .05, 8.55, F + 2)

# ---------------------------------------------------------------- 6. toilet, ruang cuci, ofuro
def towel(x, y, z, w=.34, d=.24, n=3, cols=('sprei', 'kain_sage', 'kain_krem')): [S.pillow(cols[i % len(cols)], x, y, z + .062 * i, w, d, .066, e=.18, e2=.45, seg=20, rows=6) for i in range(n)]
def wet():
    with S.into(node='Toilet'):
        with S.at(4.905, 6.52, F, 0):
            S.lathe('keramik', [[0, 0], [.12, 0], [.115, .05], [.12, .16], [.165, .30], [.185, .385], [.17, .39], [.14, .37], [.10, .22], [0, .20]], 30, 0, -.10, 0, sy=1.32); S.lathe('keramik', [[.0, .425], [.15, .425], [.178, .415], [.186, .398], [.186, .388], [.0, .388]][::-1], 30, 0, -.10, 0, sy=1.32); S.box('keramik', -.19, .14, .0, .19, .34, .42, b=.03); S.box('keramik', -.20, .16, .42, .20, .34, .76, b=.03); S.box('logam_hitam', .195, -.14, .40, .235, .08, .425, b=.006); S.solid(-.2, -.4, 0, .2, .35, .8)
        for i in range(17): S.box('kayu_kisi', 4.27 + i * .0765, 6.855, F, 4.27 + i * .0765 + .045, 6.872, F + 1.2, d=.06, skip='-z+y')
        S.box(MJ, 4.25, 6.74, F + 1.20, X1 - .05, 6.87, F + 1.235, b=.004); vase(5.25, 6.80, F + 1.235, BOT, 'keramik_gelap', s=.5); branch(5.25, 6.80, F + 1.37, .22, (.1, -.2), leaf='daun_hijau', seed=71, n=4, size=.10); S.cyl('keramik', A3(4.42, 6.80, F + 1.235), A3(4.42, 6.80, F + 1.335), .05, seg=16)
        with S.at(5.36, 5.45, F): S.cbox(MJ, 0, 0, .62, .32, .70, .04, b=.006); S.lathe('keramik', np.array(BOWL) * 1.35, 24, 0, .06, .66); S.tube('kuningan', [(.10, .06, .66), (.10, .06, .86), (.02, .06, .88), (.01, .06, .84)], .009, 8); S.solid(-.16, -.35, .3, .16, .35, .9)
        S.cyl('kuningan', A3(4.27, 6.12, F + .75), A3(4.36, 6.12, F + .75), .006, seg=8); S.cyl('sprei', A3(4.33, 6.06, F + .72), A3(4.33, 6.18, F + .72), .052, seg=20); pendant(4.905, 5.85, CE - .12, .12, .16, 'bulat', .5, s=.55)
    with S.into(node='Ruang Cuci'):
        with S.at(X3 + .05 + .25, 7.42, F, 90):      # wastafel (muka -y lokal = timur)
            drawers(1.75, .48, .50, 3, 1, 'kayu_meja', z=.27); S.cbox('batu_meja', 0, 0, .77, 1.79, .51, .035, b=.005, wuv=True); S.solid(-.9, -.26, 0, .9, .26, 1); S.lathe('keramik', np.array([[0, 0], [.10, 0], [.15, .03], [.19, .12], [.183, .122], [.14, .035], [.08, .015], [0, .012]]), 30, -.05, -.02, .805); S.tube('kuningan', [(-.05, .19, .805), (-.05, .19, 1.06), (-.05, .06, 1.08), (-.05, .05, 1.04)], .010, 8)
            S.lathe('keramik_gelap', [[0, 0], [.035, 0], [.036, .11], [.012, .125], [.012, .15], [0, .15]], 16, .33, .1, .805); towel(.62, 0, .805, .30, .22, 3); vase(-.62, .06, .805, BOT, 'keramik_hijau', s=.7); branch(-.62, .06, .99, .26, (.2, -.1), leaf='daun_hijau', seed=72, n=5, size=.11)
            S.box(DK, -.80, .238, 1.02, .70, .252, 1.86, b=.004)
        S.rect_mirror = [X3 + .066, 7.42 - .05, F + 1.44, 1.44, .78]     # cermin asli dirender di penjelajah
        with S.into(node='Cermin'): S.quad('cermin', A3(X3 + .0645, 7.42 - .05 - .72, F + 1.05), A3(0, 1.44, 0), A3(0, 0, .78), A3(1, 0, 0), ch=(-1, 2, 2, A3(0, 0, 0), A3(0, 1, 0), A3(0, 0, 1)))
        with S.at(16.35 - .32, 8.55 - .33, F): S.box('keramik', -.30, -.31, .02, .30, .31, .86, b=.02); S.cyl('logam_hitam', A3(0, -.312, .44), A3(0, -.330, .44), .19, seg=32); S.cyl('kaca_hitam', A3(0, -.330, .44), A3(0, -.338, .44), .155, seg=32); S.box('logam_hitam', -.26, -.314, .74, .26, -.308, .83); S.solid(-.32, -.33, 0, .32, .33, 1); S.box(MJ, -.31, -.05, 1.25, .31, .31, 1.28, b=.004); towel(-.1, .13, 1.28, .34, .26, 4); S.cbox('bambu_kering', .02, 0, .86, .42, .34, .22, b=.012)
        pendant(X3 + .75, 7.35, 2.42, .15, .26, 'bulat', .75, s=.80); S.box('kain_abu', 14.95, 5.95, F, 15.75, 6.45, F + .014, b=.005)
    with S.into(node='Kamar Mandi'):
        z = F - .02; x0, x1, y0, y1 = 17.42, 18.53, 6.52, 8.53; h = .60
        for a in ((x0, y0, x0 + .055, y1), (x1 - .045, y0, x1, y1), (x0, y0, x1, y0 + .055), (x0, y1 - .055, x1, y1)): S.box('kayu_hinoki', a[0], a[1], z, a[2], a[3], z + h, b=.008, grain='y' if a[3] - a[1] > 1.2 else 'x', d=.04)
        for i in range(1, 5): S.box('gelap', x0 - .001, y0, z + h * i / 5 - .002, x0, y1, z + h * i / 5 + .002, skip='+x'); S.box('gelap', x0, y0 - .001, z + h * i / 5 - .002, x1, y0, z + h * i / 5 + .002, skip='+y')
        S.box('kayu_hinoki', x0 - .02, y0 - .02, z + h, x0 + .075, y1, z + h + .03, b=.008, grain='y'); S.box('kayu_hinoki', x0, y0 - .02, z + h, x1, y0 + .075, z + h + .03, b=.008); S.box('kayu_hinoki', x0, y1 - .075, z + h, x1, y1, z + h + .03, b=.008); S.box('kayu_hinoki', x1 - .06, y0, z + h, x1, y1, z + h + .03, b=.008, grain='y'); S.quad('kayu_hinoki', A3(x0, y0, z + .06), A3(x1 - x0, 0, 0), A3(0, y1 - y0, 0), uvswap=True)
        with S.into(node='Air Ofuro'): S.quad('air_ofuro', A3(x0 + .055, y0 + .055, z + h - .06), A3(x1 - x0 - .10, 0, 0), A3(0, y1 - y0 - .11, 0), ch=(-1, 2, 2, A3(0, 0, 0), A3(1, 0, 0), A3(0, 1, 0)))
        S.solid(x0, y0, F, x1, y1, F + 1.2)
        # panel hinoki di dinding atas
        for (a, b), zc, zd, fr_ in ((((16.45, Y3 - .05), (X4 - .05, Y3 - .05)), F + 1.15, CE, 'n'), (((16.45, 5.55), (X4 - .05, 5.55)), F + 1.15, CE, 's')):
            if fr_ == 'n':
                with S.frame(A3(X4 - .05, Y3 - .062, zc), (-1, 0, 0), (0, 0, 1), (0, -1, 0)): S.boards('kayu_hinoki', 0, 0, 2.10, zd - zc, .11, along='x', ln=9, gap=.004, var=.05)
            else:
                with S.frame(A3(16.45, 5.562, zc), (1, 0, 0), (0, 0, 1), (0, 1, 0)) if False else S.frame(A3(X4 - .05, 5.562, zc), (-1, 0, 0), (0, 0, 1), (0, 1, 0)): S.boards('kayu_hinoki', 0, 0, 2.10, zd - zc, .11, along='x', ln=9, gap=.004, var=.05)
        S.box(DK, 16.45, Y3 - .08, F + 1.12, X4 - .05, Y3 - .05, F + 1.15); S.box(DK, 16.45, 5.55, F + 1.12, X4 - .05, 5.58, F + 1.15)
        # pancuran, cermin kecil, dingklik, ember
        with S.at(17.62, 5.60, F, 180):
            S.box(MJ, -.45, -.12, .50, .45, .0, .535, b=.005); S.cyl('kuningan', A3(.30, -.02, .62), A3(.30, -.02, 1.75), .009, seg=8); S.cyl('kuningan', A3(.30, -.02, 1.72), A3(.30, -.10, 1.70), .008, seg=8); S.cyl('kuningan', A3(.30, -.10, 1.72), A3(.30, -.125, 1.66), .045, .05, seg=18); S.box('kuningan', .16, -.045, .66, .44, -.005, .70, b=.008); S.box('cermin_gelap', -.30, -.014, .72, .08, -.0, 1.16, b=.003)
            [S.lathe(('keramik', 'keramik_gelap', 'keramik')[i], [[0, 0], [.032, 0], [.033, .13], [.012, .145], [.012, .17], [0, .17]], 14, -.36 + .10 * i, -.06, .535) for i in range(3)]
        with S.at(17.66, 6.12, F - .02): S.cbox('kayu_hinoki', 0, 0, .25, .36, .24, .03, b=.006); [S.cbox('kayu_hinoki', s * .14, 0, 0, .03, .22, .25, b=.004, grain='z') for s in (-1, 1)]; S.solid(-.18, -.12, 0, .18, .12, .4)
        with S.at(17.28, 5.80, F - .02): S.lathe('kayu_hinoki', [[0, .015], [.115, .015], [.115, 0], [.125, 0], [.135, .17], [.124, .17], [.114, .02], [0, .02]], 24); [S.lathe('kuningan', [[.129 + .003 * k, .04 + .08 * k], [.132 + .003 * k, .052 + .08 * k]], 24) for k in (0, 1)]
        with S.at(17.45, 7.35, F + .62): S.box('kayu_hinoki', -.03, -.11, .0, .92, .11, .018, b=.004); towel(.2, 0, .018, .28, .18, 2, ('sprei', 'kain_nila')); cup(.62, .0, .018, .035, .06, 'keramik_gelap')
        plant(18.27, 5.88, F - .02, .75, 21, 'keramik_gelap', .14, 26, .30); S.solid(18.1, 5.7, F, 18.45, 6.05, F + 1)
        pendant(17.1, 7.1, 2.46, .16, .22, 'kotak', .8, s=.62)
# ---------------------------------------------------------------- 7. engawa: teh sore, furin, kucing
def kucing(x, y, z, rot):
    """kucing belang tidur melingkar."""
    with S.at(x, y, z, rot):
        n = 30; a = np.linspace(np.radians(-150), np.radians(118), n); t = np.linspace(0, 1, n); R = .118; rr = .078 + .022 * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) - .018 * t ** 3; P = []; b = np.linspace(0, 2 * np.pi, 21)
        for aa, r in zip(a, rr): c = A3(R * np.cos(aa), R * np.sin(aa), r * .88); o = A3(np.cos(aa), np.sin(aa), 0); P.append(c + np.outer(np.cos(b), o) * r + np.outer(np.sin(b), [0, 0, 1]) * r * .90)
        P = np.array(P); P = np.concatenate([P[:1] * 0 + P[0].mean(0), P, P[-1:] * 0 + P[-1].mean(0)]); f = np.sin(np.arange(n + 2)[:, None] * .55 + 1.1 * np.sin(b * 2)) + .7 * np.sin(b - 1.2) + .4 * np.sin(np.arange(n + 2)[:, None] * 1.3 + b * 3); C = np.where(f[..., None] > .55, (.86, .50, .22), np.where(f[..., None] < -1.15, (.20, .17, .16), (.96, .93, .88))); S.grid('kucing', P, col=C, wrap=True, flip=True)
        hx, hy = R * np.cos(a[-1]) - .062, R * np.sin(a[-1]) - .030; u = np.linspace(-np.pi, np.pi, 23); v = np.linspace(-np.pi / 2, np.pi / 2, 14)[:, None]; H = np.stack([hx + .062 * np.cos(v) * np.cos(u), hy + .056 * np.cos(v) * np.sin(u), .066 + .048 * np.sin(v) * np.ones_like(u)], 2); g = np.sin(u * 2 + .6) + .8 * np.sin(v * 3 + 1); S.grid('kucing', H, col=np.where(g[..., None] > .75, (.86, .50, .22), (.97, .94, .89)), wrap=True)
        for s, c in ((-1, (.86, .50, .22)), (1, (.22, .18, .17))): S.lathe('kucing', [[.021, .0], [.013, .020], [.0, .036]], 8, hx + .012, hy + s * .031, .098, col=c, sx=.6)
        S.lathe('kucing', [[.0, .0], [.012, .002], [.015, .010], [.010, .018], [0, .020]], 10, hx - .058, hy, .052, col=(.95, .90, .84)); S.pillow('kucing', hx - .0705, hy, .0635, .008, .010, .006, e=1, e2=1, seg=8, rows=5, col=(.80, .45, .42))
        t2 = np.linspace(0, 1, 16); an = np.radians(-150) - t2 * np.radians(165); rt = R + .070 - .015 * t2; S.tube('kucing', np.c_[rt * np.cos(an), rt * np.sin(an), .026 + .004 * np.sin(t2 * 6)], .023 * (1 - .45 * t2 ** 3), 9, col=(.86, .50, .22))
def serambi():
    with S.into(node='Engawa', atlas=1):
        z = H.EN
        for x, r in ((9.02, 3), (10.06, -4)):
            with S.at(x, -.66, z, r): S.pillow('kain_nila', 0, 0, 0, .54, .54, .075, e=.22, e2=.30, puff=.45)
        with S.at(9.54, -.62, z, 2): S.cbox('kayu_toko', 0, 0, 0, .34, .26, .022, b=.004); teapot(-.06, .02, .022, 150); cup(.09, .05, .022); cup(.08, -.06, .022, mat='keramik_hijau')
        with S.into(node='Kucing'): kucing(4.35, -.62, z + .001, 25)
        # furin (lonceng angin)
        x, y, zt = 11.55, -.98, 2.80; S.tube('kain_krem', [(x, y, zt), (x, y, zt - .16)], .0022, 5); S.lathe('keramik_biru', [[.044, 0], [.050, .020], [.047, .045], [.030, .070], [.0, .080]], 20, x, y, zt - .235); S.lathe('keramik', [[.0, .076], [.027, .067], [.043, .043], [.046, .020], [.041, .001]], 20, x, y, zt - .235); S.tube('kain_krem', [(x, y, zt - .16), (x, y, zt - .33)], .0016, 5); S.quad('seni', A3(x - .022, y - .010, zt - .52), A3(.044, .012, 0), A3(0, 0, .20), uvrect=(.05, .60, .15, .10)); S.quad('seni', A3(x + .022, y + .003, zt - .52), A3(-.044, -.012, 0), A3(0, 0, .20), uvrect=(.05, .60, .15, .10))
        for s in (0, .115):      # sandal di batu pijak
            with S.at(11.05 + s, -1.72, .236, 88): S.pillow('kayu_meja', 0, 0, .0, .24, .092, .022, e=.4, e2=.3); [S.tube('kain_merah', np.c_[.065 - .10 * np.linspace(0, 1, 6), q * .036 * np.sin(np.linspace(0, 1, 6) * 1.57), .022 + .032 * np.sin(np.pi * np.linspace(0, 1, 6))], .006, 6) for q in (-1, 1)]
def build(): genkan(); zashiki(); living(); bedroom(); second(); wet(); serambi()
