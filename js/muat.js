// Pemuat data: geometri (meshopt), lightmap siang/malam, tekstur, dan data dunia.
import * as THREE from 'three';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';

const DASAR = new URL('../aset/', import.meta.url).href;

async function unduh(nama, lapor) {
  const r = await fetch(DASAR + nama);
  if (!r.ok) throw new Error(`Gagal memuat ${nama} (${r.status})`);
  if (!r.body) { const b = new Uint8Array(await r.arrayBuffer()); lapor(b.length); return b; }
  const baca = r.body.getReader(), potong = []; let n = 0;
  for (;;) { const { done, value } = await baca.read(); if (done) break; potong.push(value); n += value.length; lapor(value.length); }
  const hasil = new Uint8Array(n); let o = 0; for (const p of potong) { hasil.set(p, o); o += p.length; } return hasil;
}
async function kempiskan(u8) {
  const s = new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

function bacaGeometri(buf) {
  const dv = new DataView(buf.buffer, buf.byteOffset); const n = dv.getUint32(4, true);
  const daftar = JSON.parse(new TextDecoder().decode(buf.subarray(8, 8 + n))); const dasar = 8 + n, S = 28; const hasil = [];
  for (const m of daftar) {
    const v = new Uint8Array(m.v * S); MeshoptDecoder.decodeVertexBuffer(v, m.v, S, buf.subarray(dasar + m.vb[0], dasar + m.vb[0] + m.vb[1]));
    const ind = new Uint32Array(m.t * 3); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(ind.buffer), ind.length, 4, buf.subarray(dasar + m.ib[0], dasar + m.ib[0] + m.ib[1]));
    const u16 = new Uint16Array(v.buffer), i8 = new Int8Array(v.buffer);
    const P = new Float32Array(m.v * 3), N = new Float32Array(m.v * 3), U = new Float32Array(m.v * 2), L = new Float32Array(m.v * 2), C = new Uint8Array(m.v * 4);
    const px = m.ps.map(a => a / 65535), ux = m.us.map(a => a / 65535);
    for (let i = 0; i < m.v; i++) {
      const o = i * 14, b = i * S;
      for (let k = 0; k < 3; k++) { P[i * 3 + k] = u16[o + k] * px[k] + m.pl[k]; N[i * 3 + k] = i8[b + 8 + k] / 127; }
      for (let k = 0; k < 2; k++) { U[i * 2 + k] = u16[o + 6 + k] * ux[k] + m.ul[k]; L[i * 2 + k] = u16[o + 8 + k] / 65535; }
      C[i * 4] = v[b + 20]; C[i * 4 + 1] = v[b + 21]; C[i * 4 + 2] = v[b + 22]; C[i * 4 + 3] = 255;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    if (m.lm >= 0) g.setAttribute('aLm', new THREE.BufferAttribute(L, 2));
    g.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); g.setIndex(new THREE.BufferAttribute(m.v < 65536 ? new Uint16Array(ind) : ind, 1)); g.computeBoundingSphere(); g.computeBoundingBox();
    hasil.push({ node: m.node, mat: m.mat, lm: m.lm, geo: g });
  }
  return hasil;
}

const jeda = () => new Promise(r => setTimeout(r));
async function bacaCahaya(u8) {
  const dv = new DataView(u8.buffer, u8.byteOffset), n = dv.getUint32(0, true), daftar = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + n)));
  let o = 4 + n; const lo = Math.log2(.0015), hi = Math.log2(12), T = new Float32Array(4096); for (let i = 0; i < 4096; i++) T[i] = 2 ** (lo + (hi - lo) * i / 4095); T[0] = 0;
  const hasil = {}; const H = THREE.DataUtils.toHalfFloat;
  const urai = (z, W, tinggi, mod, hiB) => {            // kebalikan prediktor MED
    const a = new Uint16Array(W * tinggi), m = mod - 1;
    for (let y = 0, i = 0; y < tinggi; y++) for (let x = 0; x < W; x++, i++) {
      const l = x ? a[i - 1] : 0, u = y ? a[i - W] : 0, c = x && y ? a[i - W - 1] : 0; const mn = l < u ? l : u, mx = l < u ? u : l; let p = l + u - c; p = p < mn ? mn : p > mx ? mx : p;
      const e = hiB ? z[i] | (hiB[i] << 8) : z[i]; const d = e & 1 ? -((e + 1) >> 1) : e >> 1; a[i] = (p + d) & m;
    } return a; };
  for (const h of daftar) {
    const z = await kempiskan(u8.subarray(o, o + h.len)); o += h.len; const k = h.w * h.h, pl = i => z.subarray(i * k, (i + 1) * k);
    const L = urai(pl(0), h.w, h.h, 4096, pl(1)), R = urai(pl(2), h.w, h.h, 256), B = urai(pl(3), h.w, h.h, 256), X = urai(pl(4), h.w, h.h, 128), Y = urai(pl(5), h.w, h.h, 128), Z = urai(pl(6), h.w, h.h, 128);
    const E = new Uint16Array(k * 4), D = new Uint8Array(k * 4), satu = H(1);
    for (let i = 0; i < k; i++) {
      const l = T[L[i]], r = l * R[i] / 85, b = l * B[i] / 85, g = Math.max(0, (l - .30 * r - .15 * b) / .55);
      E[i * 4] = H(r); E[i * 4 + 1] = H(g); E[i * 4 + 2] = H(b); E[i * 4 + 3] = satu; D[i * 4] = X[i] * 255 / 127; D[i * 4 + 1] = Y[i] * 255 / 127; D[i * 4 + 2] = Z[i] * 255 / 127; D[i * 4 + 3] = 255;
    }
    const te = new THREE.DataTexture(E, h.w, h.h, THREE.RGBAFormat, THREE.HalfFloatType), td = new THREE.DataTexture(D, h.w, h.h, THREE.RGBAFormat);
    for (const t of [te, td]) { t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; }
    (hasil[h.atlas] ??= [])[h.malam] = { E: te, D: td }; await jeda();
  }
  return hasil;
}

async function muatTekstur(dunia, lapor, maks, kecil) {
  const set = new Map(); for (const m of Object.values(dunia.mats)) if (m.tex) { set.set(m.tex, false); if (m.nrm) set.set(m.tex + '_n', true); } for (const n of dunia.tambahan) set.set(n, n === 'riak');
  const hasil = {};
  await Promise.all([...set].map(async ([n, norm]) => {
    const b = await unduh(`tekstur/${n}.webp`, lapor); const opsi = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let img = await createImageBitmap(new Blob([b], { type: 'image/webp' }), opsi); if (kecil && img.width > 512) try { const p = await createImageBitmap(img, { ...opsi, resizeWidth: img.width / 2, resizeHeight: img.height / 2, resizeQuality: 'high' }); img.close(); img = p; } catch { /* browser lama: pakai ukuran penuh */ }
    const t = new THREE.Texture(img); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = maks; if (!norm) t.colorSpace = THREE.SRGBColorSpace;
    if (n.startsWith('leaf')) t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; hasil[n] = t;
  }));
  return hasil;
}

export async function muatSemua(kemajuan, anisotropi, kecil = false) {
  await MeshoptDecoder.ready;
  const daftar = await (await fetch(DASAR + 'daftar.json')).json(); const total = daftar.total; let n = 0;
  const lapor = k => { n += k; kemajuan(Math.min(.94, n / total * .94)); };
  const [dj, g, c] = await Promise.all([unduh('dunia.json', lapor), unduh('rumah.bin', lapor), unduh('cahaya.bin', lapor), ]).then(async a => a);
  const dunia = JSON.parse(new TextDecoder().decode(dj)); const tekstur = await muatTekstur(dunia, lapor, anisotropi, kecil);
  kemajuan(.95); await jeda(); const mesh = bacaGeometri(await kempiskan(g)); kemajuan(.97); await jeda(); const cahaya = await bacaCahaya(c); kemajuan(.99);
  return { dunia, mesh, cahaya, tekstur };
}
