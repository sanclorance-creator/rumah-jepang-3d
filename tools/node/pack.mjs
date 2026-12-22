// Kompres geometri (meshoptimizer) -> aset/rumah.bin
import fs from 'fs'; import zlib from 'zlib'; import { MeshoptEncoder as E } from 'meshoptimizer';
await E.ready; const R = process.argv[2] || '../..'; const raw = fs.readFileSync(`${R}/work/web_raw.bin`), idx = JSON.parse(fs.readFileSync(`${R}/work/web_raw.json`)); const out = [], head = []; let off = 0;
const push = b => { const pad = (4 - (b.length % 4)) % 4; out.push(Buffer.from(b)); if (pad) out.push(Buffer.alloc(pad)); const r = [off, b.length]; off += b.length + pad; return r; };
for (const m of idx) {
  const get = (k, T) => { const [o, l] = m.b[k]; return new T(raw.buffer.slice(raw.byteOffset + o, raw.byteOffset + o + l)); };
  const p = get('p', Float32Array), n = get('n', Float32Array), u = get('u', Float32Array), v = get('v', Float32Array), c = get('c', Uint8Array), ind = get('i', Uint32Array); const nv = m.v;
  const rng = (a, s) => { const lo = Array(s).fill(1e9), hi = Array(s).fill(-1e9); for (let i = 0; i < a.length; i++) { const k = i % s; if (a[i] < lo[k]) lo[k] = a[i]; if (a[i] > hi[k]) hi[k] = a[i]; } return [lo, hi.map((h, k) => Math.max(h - lo[k], 1e-6))]; };
  const [pl, ps] = rng(p, 3), [ul, us] = rng(u, 2); const S = 28, buf = new ArrayBuffer(nv * S), d = new DataView(buf), q = (x, l, s) => Math.max(0, Math.min(65535, Math.round((x - l) / s * 65535)));
  for (let i = 0; i < nv; i++) { const o = i * S; for (let k = 0; k < 3; k++) { d.setUint16(o + k * 2, q(p[i * 3 + k], pl[k], ps[k]), true); d.setInt8(o + 8 + k, Math.round(Math.max(-1, Math.min(1, n[i * 3 + k])) * 127)); } for (let k = 0; k < 2; k++) { d.setUint16(o + 12 + k * 2, q(u[i * 2 + k], ul[k], us[k]), true); d.setUint16(o + 16 + k * 2, q(v[i * 2 + k], 0, 1), true); } for (let k = 0; k < 4; k++) d.setUint8(o + 20 + k, c[i * 4 + k]); }
  const vb = new Uint8Array(buf); const [remap, uniq] = E.reorderMesh(ind, true, true); const vb2 = new Uint8Array(uniq * S); for (let i = 0; i < nv; i++) { const t = remap[i]; if (t !== 0xffffffff) vb2.set(vb.subarray(i * S, i * S + S), t * S); }
  head.push({ node: m.node, mat: m.mat, lm: m.lm, v: uniq, t: m.t, pl, ps, ul, us, vb: push(E.encodeVertexBuffer(vb2, uniq, S)), ib: push(E.encodeIndexBuffer(new Uint8Array(ind.buffer), ind.length, 4)) });
}
const j = Buffer.from(JSON.stringify(head)); const jp = Buffer.concat([j, Buffer.alloc((4 - j.length % 4) % 4, 32)]); const h = Buffer.alloc(8); h.writeUInt32LE(0x48414d52, 0); h.writeUInt32LE(jp.length, 4); const z = zlib.deflateSync(Buffer.concat([h, jp, ...out]), { level: 9 }); fs.writeFileSync(`${R}/aset/rumah.bin`, z); console.log('rumah.bin', (z.length / 1e6).toFixed(2), 'MB', head.length, 'mesh');
