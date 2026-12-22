"""Semua tekstur rumah dibuat prosedural di sini (tanpa foto / aset orang lain)."""
import numpy as np, cv2, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else 'work/tex'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

def noise(w, h, fx, fy, beta=1.8, seed=None, lo=0.0):
    """Noise tileable; fx,fy = frekuensi khas (siklus per tile) tiap sumbu."""
    r = np.random.default_rng(seed if seed is not None else rng.integers(1 << 30))
    s = np.fft.rfft2(r.standard_normal((h, w)).astype(np.float32))
    ky = np.fft.fftfreq(h)[:, None] * h / fy
    kx = np.fft.rfftfreq(w)[None, :] * w / fx
    k = np.sqrt(kx * kx + ky * ky)
    amp = np.where(k > lo, 1 / (1 + k ** (beta * 1.0)) , 0); amp[0, 0] = 0
    n = np.fft.irfft2(s * amp, s=(h, w)); n -= n.mean()
    return (n / (n.std() + 1e-9)).astype(np.float32)

def lerp(a, b, t): return a + (b - a) * t
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def col(c): return np.array(c, np.float32)[None, None]
def mix(a, b, t): return a + (b - a) * t[..., None]
def save(name, rgb, q=90):
    im = (np.clip(rgb, 0, 1) * 255 + rng.uniform(-.5, .5, rgb.shape)).clip(0, 255).round().astype(np.uint8)
    if im.shape[2] == 4: cv2.imwrite(f'{OUT}/{name}.png', im[..., [2, 1, 0, 3]])
    else: cv2.imwrite(f'{OUT}/{name}.jpg', im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
def normal(name, h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(name + '_n', n * .5 + .5, 92)

def worley(n, w, h, seed, aspect=1.0):
    """jarak ke titik terdekat & kedua, tileable (n sel per sisi)."""
    r = np.random.default_rng(seed); ny = max(1, int(round(n * h / w * aspect)))
    jx, jy = r.random((ny, n)), r.random((ny, n)); idv = r.random((ny, n))
    X, Y = np.meshgrid((np.arange(w) + .5) / w * n, (np.arange(h) + .5) / h * ny)
    cx, cy = np.floor(X).astype(int), np.floor(Y).astype(int)
    d1 = np.full((h, w), 9., np.float32); d2 = d1.copy(); ident = np.zeros((h, w), np.float32)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            gx, gy = cx + ox, cy + oy
            px = gx + jx[gy % ny, gx % n]; py = gy + jy[gy % ny, gx % n]
            d = np.sqrt((X - px) ** 2 + (Y - py) ** 2).astype(np.float32)
            m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); ident = np.where(m, idv[gy % ny, gx % n], ident)
            d1 = np.where(m, d, d1)
    return d1, d2, ident

# ---------- kayu (serat sepanjang sumbu X; 2.0 m x 1.0 m)
W, H = 2048, 1024
n = noise(W, H, .8, 6, 3.4, 1); warp = noise(W, H, 4, 26, 2.2, 2)
f = n * 2.7 + warp * .05
ring = f - np.floor(f); late = ss(.35, .93, ring) * (1 - ss(.93, 1., ring))
fib = noise(W, H, 14, 420, 1.2, 3); fib2 = noise(W, H, 5, 120, 1.5, 4); big = noise(W, H, 1.2, 3, 2, 5)
pores = ss(1.7, 2.6, noise(W, H, 22, 500, 1.0, 6))
late = cv2.GaussianBlur(late.astype(np.float32), (0, 0), 1.6); t = np.clip(.20 + .33 * late + .11 * fib + .10 * fib2 + .08 * big, 0, 1)
wood = mix(col([.84, .70, .53]), col([.60, .43, .275]), t); wood = wood * (1 - .22 * pores[..., None])
save('wood', wood); normal('wood', -.55 * late + .35 * fib - 1.2 * pores, .16)

# ---------- papan cedar bakar (yakisugi), 1 m x 1 m, serat vertikal nanti lewat UV
S = 1024
n = noise(S, S, 1.6, 9, 2.4, 21); f = n * 3 + noise(S, S, 5, 40, 1.8, 22) * .1; ring = f - np.floor(f)
crack = np.abs(noise(S, S, 26, 14, 1.7, 23)); cr = 1 - ss(.0, .16, crack)
fib = noise(S, S, 10, 260, 1.1, 24)
h = .7 * ss(.2, .9, ring) - .9 * cr + .18 * fib
t = np.clip(.42 + .28 * ss(.2, .9, ring) - .38 * cr + .10 * fib, 0, 1)
save('yakisugi', mix(col([.045, .042, .043]), col([.215, .195, .185]), t)); normal('yakisugi', h, .9)

# ---------- plester (shikkui / juraku), netral supaya bisa diwarnai material, 2 m
n1, n2, n3 = noise(S, S, 5, 5, 1.7, 31), noise(S, S, 60, 60, 1.3, 32), noise(S, S, 14, 9, 1.8, 33)
straw = ss(2.35, 3.0, noise(S, S, 60, 170, 1.4, 34))
v = .915 + .006 * n1 + .010 * n2 + .006 * n3 - .035 * straw
save('plaster', np.dstack([v, v * .994, v * .982])); normal('plaster', .35 * n3 + .24 * n2 - .4 * straw, .50)

# ---------- tatami: anyaman igusa, 0.455 m x 0.455 m
S = 1024
X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S)
weft = 116; warpn = 30
row = Y * weft; ri = np.floor(row); rf = row - ri
bulge = np.sqrt(np.clip(1 - (2 * rf - 1) ** 2, 0, 1))
wv = X * warpn + (ri % 2) * .5; seam = np.abs((wv - np.floor(wv)) - .5) * 2
ribs = .5 + .5 * np.cos(X * warpn * 2 * np.pi)
rowtone = np.random.default_rng(5).normal(0, 1, weft + 1)[ri.astype(int)]
strand = noise(S, S, 9, 240, 1.2, 41)
h = bulge * .8 * (.55 + .45 * seam) + .25 * ribs
t = np.clip(.62 + .16 * (bulge - .7) + .07 * rowtone + .07 * strand + .12 * (seam - .5) + .05 * noise(S, S, 2, 2, 2, 42), 0, 1)
save('tatami', mix(col([.50, .47, .27]), col([.83, .795, .565]), t)); normal('tatami', h, 1.0)

# ---------- washi / kertas shoji
S = 512
fibr = sum(ss(1.9, 3.2, np.abs(noise(S, S, a, b, 1.5, 50 + i))) for i, (a, b) in enumerate([(9, 60), (60, 9), (28, 34)]))
v = .945 + .016 * noise(S, S, 7, 7, 1.7, 55) + .035 * fibr
save('washi', np.dstack([v, v * .985, v * .945]))

# ---------- granit
S = 1024
a, b, c = noise(S, S, 5, 5, 1.8, 61), noise(S, S, 120, 120, 1.0, 62), noise(S, S, 34, 34, 1.6, 63)
sp = ss(1.3, 2.2, noise(S, S, 150, 150, 1.2, 64)); sl = ss(1.5, 2.4, noise(S, S, 130, 130, 1.2, 65))
v = .53 + .05 * a + .05 * b + .055 * c
g = np.dstack([v * 1.01, v, v * .97]); g = mix(g, col([.16, .16, .165]), sp * .75); g = mix(g, col([.86, .85, .82]), sl * .5)
moss = ss(.5, 1.7, a * .6 + c * .5)[..., None]; g = g * (1 - moss * .35) + np.array([.25, .29, .14]) * moss * .35
save('stone', g); normal('stone', .8 * c + .5 * b + .8 * a, .55)

# ---------- ubin batu gelap (genkan & ofuro) 0.9 m, 3x3 / nat
d = 3; gx, gy = (X * d) % 1, (Y * d) % 1
S = 1024
gr = np.maximum(ss(.0, .022, np.minimum(np.minimum(gx, 1 - gx), np.minimum(gy, 1 - gy))), 0)
tid = (np.floor(X * d) + np.floor(Y * d) * d).astype(int); tone = np.random.default_rng(3).normal(0, .022, d * d)[tid]
cl = noise(S, S, 9, 26, 1.8, 71); fi = noise(S, S, 70, 70, 1.2, 72)
v = .235 + tone + .022 * cl + .013 * fi
sl = np.dstack([v * .97, v, v * 1.03]); sl = mix(col([.36, .355, .34]) * np.ones_like(sl), sl, gr)
save('slate', sl); normal('slate', gr * 3 + .32 * cl + .15 * fi, .5)

# ---------- tataki / lantai tanah genkan & fondasi
v = .60 + .028 * noise(S, S, 4, 4, 1.8, 81) + .03 * noise(S, S, 90, 90, 1.1, 82); peb = ss(1.5, 2.3, noise(S, S, 60, 60, 1.9, 83))
g = np.dstack([v * 1.02, v, v * .94]); g = mix(g, col([.42, .40, .37]), peb * .6)
save('tataki', g); normal('tataki', noise(S, S, 90, 90, 1.1, 82) * .5 + peb * 1.5, .4)

# ---------- kerikil putih (karesansui) 1 m
d1, d2, idv = worley(64, S, S, 91); dd, _, id2 = worley(110, S, S, 92)
hgt = np.sqrt(np.clip(1 - (d1 / .72) ** 2, 0, 1)); edge = ss(.02, .22, d2 - d1)
v = (.50 + .30 * idv) * (.35 + .65 * edge) * (.75 + .25 * hgt)
g = np.dstack([v * 1.02, v, v * .955]); save('gravel', g * 1.12); normal('gravel', hgt * edge, 3.0)

# ---------- tanah lumut & humus di bawah rumput, 2 m
a, b, c = noise(S, S, 5, 5, 1.7, 101), noise(S, S, 110, 110, 1.1, 102), noise(S, S, 28, 28, 1.6, 103)
t = np.clip(.5 + .2 * a + .15 * c, 0, 1)
g = mix(col([.150, .175, .065]), col([.27, .33, .115]), t) * (1 + .20 * b[..., None])
save('ground', g); normal('ground', b + c, .8)
g = mix(col([.17, .22, .05]), col([.37, .43, .12]), np.clip(.5 + .22 * c + .16 * b, 0, 1)); save('moss', g)

# ---------- kain (linen) 0.25 m
S = 512; X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); N = 64
wa = np.abs(np.sin(np.pi * X * N)); we = np.abs(np.sin(np.pi * Y * N)); ck = ((np.floor(X * N) + np.floor(Y * N)) % 2)
h = np.where(ck > 0, wa * (.6 + .4 * we), we * (.6 + .4 * wa))
v = .60 + .30 * h + .05 * noise(S, S, 4, 90, 1.3, 111) + .05 * noise(S, S, 90, 4, 1.3, 112)
save('fabric', np.dstack([v, v * .995, v * .985])); normal('fabric', h, 1.6)

# ---------- genteng tanah liat, bintik halus
v = .80 + .05 * noise(S, S, 5, 5, 1.7, 121) + .04 * noise(S, S, 60, 60, 1.2, 122) - .22 * ss(1.6, 2.8, noise(S, S, 12, 12, 1.8, 123))
save('tile', np.dstack([v, v, v * 1.01])); normal('tile', noise(S, S, 60, 60, 1.2, 122), .25)

# ---------- kulit pohon
n = noise(S, S, 40, 7, 1.7, 131); c = np.abs(noise(S, S, 22, 5, 1.8, 132)); v = .40 + .09 * n - .22 * (1 - ss(0, .35, c))
save('bark', np.dstack([v, v * .87, v * .74])); normal('bark', n * .6 + 2 * ss(0, .35, c), .9)

# ---------- daun ber-alpha
def leaf_poly(kind, r):
    if kind == 'maple':
        P = []; lob = [(-118, .42), (-72, .74), (-34, .92), (0, 1.0), (34, .92), (72, .74), (118, .42)]
        for i, (a, L) in enumerate(lob):
            a = np.radians(a); w = .17
            for s, l in ((-w, .55), (-w * .55, .8), (0, 1), (w * .55, .8), (w, .55)):
                P.append((np.sin(a + s * (1.0)) * L * l, np.cos(a + s) * L * l))
            if i < 6:
                m = np.radians((lob[i][0] + lob[i + 1][0]) / 2); P.append((np.sin(m) * .24, np.cos(m) * .24))
        P += [(.03, -.05), (.015, -.45), (-.015, -.45), (-.03, -.05)]
        return np.array(P) * r
    t = np.linspace(0, 1, 14); wd = {'oval': .30, 'bamboo': .085}[kind]
    e = np.sin(np.pi * t ** .8) * wd
    return np.concatenate([np.c_[e, t * 1.6 - .6], np.c_[-e[::-1], t[::-1] * 1.6 - .6]]) * r

def leaves(name, kind, cols, count, r, S=1024, spread=.40, seed=1, droop=False):
    q = np.random.default_rng(seed); ssz = S * 2
    img = np.zeros((ssz, ssz, 3), np.float32) + np.mean(cols, 0); al = np.zeros((ssz, ssz), np.uint8); base = img.copy()
    # ranting
    for _ in range(9):
        a = q.uniform(0, 2 * np.pi); p = np.array([.5, .5]); pts = [p.copy()]
        for k in range(7):
            a += q.normal(0, .25); p = p + np.array([np.cos(a), np.sin(a)]) * spread / 7; pts.append(p.copy())
        pl = (np.array(pts) * ssz).astype(np.int32)
        cv2.polylines(img, [pl], False, (.20, .13, .08), 6, cv2.LINE_AA); cv2.polylines(al, [pl], False, 255, 6)
    for i in range(count):
        rad = spread * np.sqrt(q.random()) * 1.02; a = q.uniform(0, 2 * np.pi)
        c = np.array([.5 + rad * np.cos(a), .5 + rad * np.sin(a)]) * ssz
        rot = q.normal(0, .45) + np.pi if droop else a + np.pi / 2 * 0 + q.normal(0, .8)
        P = leaf_poly(kind, r * ssz * q.uniform(.75, 1.15)); sq = q.uniform(.55, 1)
        P = P * [sq, 1]; R = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]]); P2 = P @ R.T + c
        cc = np.array(cols[q.integers(len(cols))]) * q.uniform(.72, 1.18) * lerp(.62, 1.05, i / count)
        cv2.fillPoly(img, [np.round(P2 * 16).astype(np.int32)], cc.tolist(), cv2.LINE_AA, 4)
        cv2.fillPoly(al, [np.round(P2 * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        ends = [(0, 1.)] if kind != 'maple' else [(np.sin(np.radians(z)) * l, np.cos(np.radians(z)) * l) for z, l in ((-72, .7), (-34, .85), (0, .95), (34, .85), (72, .7))]
        for e in ends:
            q1 = np.array(e) * r * ssz * .85 * [sq, 1] @ R.T + c
            cv2.line(img, tuple(c.astype(int).tolist()), tuple(q1.astype(int).tolist()), (cc * 1.22).tolist(), 2, cv2.LINE_AA)
    # sebar warna ke luar tepi supaya mipmap tidak bergaris gelap
    m = al > 0; fill = img * m[..., None]; w = m.astype(np.float32)
    for k in (9, 41, 161):
        bf = cv2.blur(fill, (k, k)); bw = cv2.blur(w, (k, k)); z = (~m) & (bw > 1e-3)
        fill[z] = (bf[z] / bw[z][:, None]); w[z] = 1; m = m | z
    fill[~m] = np.mean(cols, 0)
    save(name, np.dstack([cv2.resize(fill, (S, S), interpolation=cv2.INTER_AREA), cv2.resize(al, (S, S), interpolation=cv2.INTER_AREA) / 255.]))
leaves('leaf_maple', 'maple', [[.78, .13, .06], [.88, .27, .08], [.66, .07, .06], [.93, .42, .12]], 210, .062, seed=3)
leaves('leaf_green', 'oval', [[.23, .37, .10], [.31, .47, .13], [.18, .31, .10], [.41, .52, .17]], 640, .040, seed=4, spread=.455)
leaves('leaf_bamboo', 'bamboo', [[.33, .48, .13], [.42, .55, .18], [.25, .39, .11], [.52, .56, .22]], 150, .13, seed=5, droop=True)
leaves('leaf_shrub', 'oval', [[.31, .48, .15], [.39, .57, .18], [.25, .41, .13], [.48, .62, .22]], 700, .029, seed=6, spread=.46)
leaves('leaf_far', 'oval', [[.23, .37, .10], [.31, .46, .13], [.17, .30, .10], [.40, .50, .17]], 1300, .024, seed=7, spread=.47)

# ---------- karya kertas: gulungan (kakejiku), lukisan fusuma, noren — atlas 1024
def ink():
    S = 1024; A = np.ones((S, S, 3), np.float32) * np.array([.935, .905, .835]); n = noise(S, S, 6, 6, 1.7, 151); A *= (1 + .015 * n)[..., None]
    q = np.random.default_rng(8)
    def wash(poly_y, x0, x1, dark, tone=(.17, .18, .20)):
        nonlocal A
        x = np.arange(x0, x1); 
        for i, xx in enumerate(x):
            y = int(poly_y[i]); L = 230
            fade = np.exp(-np.linspace(0, 3.6, L)) * dark; yy = np.arange(y, min(S, y + L)); f = fade[:len(yy), None] * (1 + .25 * n[yy, xx][:, None])
            A[yy, xx] = A[yy, xx] * (1 - f) + np.array(tone) * f
    # kiri 0..420: gulungan gunung berkabut + matahari
    w = 400
    def ridge(base, amp, seed, w): 
        z = noise(1024, 4, 3, 1, 1.7, seed)[0][:w]; return base + amp * z
    wash(ridge(330, 42, 1, w), 0, w, .42); wash(ridge(520, 38, 2, w), 0, w, .62); wash(ridge(730, 30, 3, w), 0, w, .85)
    cv2.circle(A, (285, 190), 46, (.74, .20, .13), -1, cv2.LINE_AA)
    for bx, by in ((120, 250), (150, 262), (96, 270)):
        cv2.polylines(A, [np.array([[bx - 13, by - 6], [bx - 5, by - 1], [bx, by + 3], [bx + 5, by - 1], [bx + 13, by - 7]])], False, (.16, .16, .18), 2, cv2.LINE_AA)
    cv2.rectangle(A, (344, 930), (374, 966), (.70, .16, .11), -1)
    # kanan 424..1024: lukisan fusuma, siluet pegunungan emas-pudar
    A[:, 424:] = np.array([.90, .865, .775]) * (1 + .012 * n[:, 424:, None])
    w = 600
    wash(ridge(560, 50, 5, w), 424, 1024, .20, (.42, .47, .45)); wash(ridge(700, 44, 6, w), 424, 1024, .34, (.33, .40, .39)); wash(ridge(850, 34, 7, w), 424, 1024, .5, (.24, .31, .31))
    cv2.circle(A, (860, 330), 74, (.80, .66, .40), -1, cv2.LINE_AA)
    save('art', A, 93)
ink()
print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT))})
im = [cv2.resize(cv2.imread(f'{OUT}/{f}'), (300, 300)) for f in sorted(os.listdir(OUT)) if '_n' not in f]
while len(im) % 6: im.append(im[0] * 0)
cv2.imwrite('work/tex_sheet.jpg', np.vstack([np.hstack(im[i:i + 6]) for i in range(0, len(im), 6)]))
# ---------- riak air (normal), tileable
def riak():
    S = 512; h = noise(S, S, 5, 5, 2.6, 201) + .45 * noise(S, S, 13, 13, 2.8, 202) + .18 * noise(S, S, 34, 34, 2.8, 203)
    k = 5.0; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); save('riak', n * .5 + .5, 93)
riak()
