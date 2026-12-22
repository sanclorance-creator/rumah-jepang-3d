"""Tulis aset/daftar.json: total ukuran unduhan untuk bilah kemajuan."""
import os, json, glob
f = ['aset/dunia.json', 'aset/rumah.bin', 'aset/cahaya.bin']; d = json.load(open('aset/dunia.json')); t = {m['tex'] for m in d['mats'].values() if m['tex']} | {m['tex'] + '_n' for m in d['mats'].values() if m['tex'] and m['nrm']} | set(d['tambahan'])
f += [f'aset/tekstur/{n}.webp' for n in t]
for p in glob.glob('aset/tekstur/*.webp'):
    if p not in f: os.remove(p)
tot = sum(os.path.getsize(p) for p in f); json.dump(dict(total=tot), open('aset/daftar.json', 'w')); print('total unduhan', round(tot / 1e6, 1), 'MB')
