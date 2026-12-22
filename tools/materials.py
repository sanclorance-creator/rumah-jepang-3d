"""Tabel material: tekstur, ukuran tile (m), warna target sRGB, kasar, logam, kekuatan normal, sifat."""
import numpy as np, cv2
def M(tex=None, tile=(1, 1), color=None, rough=.8, metal=0., ns=1., kind='padat', alpha=1., emis=None, dbl=False): return dict(tex=tex, tile=tile if isinstance(tile, tuple) else (tile, tile), color=color, rough=rough, metal=metal, ns=ns, kind=kind, alpha=alpha, emis=emis, dbl=dbl)
W = (2., 1.)
MAT = dict(
 kayu_tua=M('wood', W, '#46311f', .60), kayu_lantai=M('wood', W, '#a27a55', .46, ns=.6), kayu_muda=M('wood', W, '#cfaa7c', .6), kayu_meja=M('wood', W, '#8f6444', .42, ns=.6), kayu_engawa=M('wood', W, '#94704f', .50), kayu_langit=M('wood', W, '#c8a981', .74), kayu_kasau=M('wood', W, '#7a5a40', .7), kayu_kisi=M('wood', W, '#94704f', .6), kayu_hinoki=M('wood', W, '#dcb98b', .55), kayu_pagar=M('wood', W, '#5d4b3d', .85), kayu_toko=M('wood', W, '#4f3121', .22, ns=.4),
 yakisugi=M('yakisugi', 1., None, .78), plester_putih=M('plaster', 2., '#ebe6da', .92), plester=M('plaster', 2., '#ebe4d5', .93), juraku=M('plaster', 2., '#c2ae8a', .95), plester_sage=M('plaster', 2., '#b9bca8', .93),
 tatami=M('tatami', .455, None, .82), heri=M('fabric', .25, '#2c382b', .85), washi=M('washi', .8, '#f7f2e6', .95, kind='washi'), washi_pintu=M('washi', .8, '#efe6d2', .9), kaca_buram=M(None, 1, '#dfe5df', .55, kind='washi'),
 genteng=M('tile', .5, '#585c62', .50, .08, ns=.6), batu=M('stone', 1.2, '#93908a', .88), fondasi=M('tataki', 1.6, '#97938a', .92), ubin_batu=M('slate', .9, None, .55, ns=.8), ubin_mandi=M('slate', .9, '#6f7877', .38, ns=.7), batu_meja=M('tataki', 1.6, '#e2ded4', .32, ns=.12), gelap=M(None, 1, '#0d0b0a', .95),
 lumut=M('moss', .7, None, .97), tanah=M('ground', 2., None, .97), kerikil_sapu=M('raked', 1., None, .95),
 kain_krem=M('fabric', .25, '#cbbda3', .93), kain_nila=M('fabric', .25, '#2d3d59', .93), kain_sage=M('fabric', .25, '#7e8a6b', .93), kain_terakota=M('fabric', .25, '#a85a3d', .93), kain_abu=M('fabric', .25, '#7b7770', .93), kain_merah=M('fabric', .25, '#8e2a22', .9), kain_futon=M('fabric', .15, '#48617f', .93), karpet=M('fabric', .5, '#b6a78d', .97), sprei=M('fabric', .13, '#ece7dc', .93, ns=.5), sprei_selimut=M('fabric', .15, '#d5cbb8', .93, ns=.7), noren=M('fabric', .25, '#25344f', .95, dbl=False),
 keramik=M(None, 1, '#e8e3d7', .22), keramik_gelap=M(None, 1, '#2d2a27', .32), keramik_biru=M(None, 1, '#4d6b86', .22), keramik_hijau=M(None, 1, '#8ba38b', .22), kulkas=M(None, 1, '#d5d1c7', .38), kue=M(None, 1, '#ffffff', .6), sayur=M(None, 1, '#ffffff', .45), buku=M(None, 1, '#ffffff', .8), koi=M(None, 1, '#ffffff', .3), teh=M(None, 1, '#7c7430', .1),
 kucing=M('fabric', .06, '#ffffff', 1., ns=.8),
 baja=M(None, 1, '#b9bbbd', .28, 1.), kuningan=M(None, 1, '#b8945c', .30, 1.), besi_tuang=M(None, 1, '#26262a', .5, .3), logam_hitam=M(None, 1, '#1e1d1c', .45, .3), lak_hitam=M(None, 1, '#17120f', .22), lak_merah=M(None, 1, '#7e2119', .20), layar=M(None, 1, '#0a0c0f', .12), kaca_hitam=M(None, 1, '#0d0d10', .08), cermin_gelap=M(None, 1, '#aab2b4', .08, 1.), cermin=M(None, 1, '#c9d0d0', .03, 1.),
 lampu=M('washi', .8, '#fff0d2', .9, kind='lampu', emis='#ffc983'), lampu_siang=M('washi', .8, '#fff0d2', .9, kind='lampu', emis='#ffd39a'), seni=M('art', 1., None, .85), kaca=M(None, 1, '#ffffff', .03, kind='kaca', alpha=.10), air=M(None, 1, '#21382f', .05, kind='air', alpha=.72), air_ofuro=M(None, 1, '#8fb3ab', .04, kind='air', alpha=.42), air_diam=M(None, 1, '#6d8580', .05, kind='air', alpha=.6),
 bambu=M(None, 1, '#8aa24f', .38), bambu_kering=M('wood', W, '#c4a66c', .5, ns=.4), kulit=M('bark', .6, '#6d5c4c', .95), inti_semak=M('moss', .5, '#3b5320', 1.), daun_momiji=M('leaf_maple', 1., None, .7, kind='daun', dbl=True), daun_hijau=M('leaf_green', 1., None, .6, kind='daun', dbl=True), daun_bambu=M('leaf_bamboo', 1., None, .6, kind='daun', dbl=True), daun_semak=M('leaf_shrub', 1., None, .6, kind='daun', dbl=True))
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def hexlin(h): return lin([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def resolve(texdir='work/tex'):
    import os; avg = {}
    for m in MAT.values():
        t = m['tex']
        if t and t not in avg:
            p = f'{texdir}/{t}.png' if os.path.exists(f'{texdir}/{t}.png') else f'{texdir}/{t}.jpg'; im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(float) / 255; l = lin(im[..., 2::-1])
            avg[t] = (l * im[..., 3:4]).sum((0, 1)) / im[..., 3].sum() if im.shape[2] == 4 else l.mean((0, 1)); m['_'] = 0
        a = avg.get(t, np.ones(3)); m['alb'] = hexlin(m['color']) if m['color'] else a; m['fac'] = np.clip(m['alb'] / a, 0, 1.6) if m['color'] else np.ones(3); m['fac'] = np.minimum(m['fac'], 1.)
    return MAT
