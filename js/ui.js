// Antarmuka: layar pembuka, noren (tirai) sebagai menu, denah, petunjuk, dan tongkat kendali HP.
import * as THREE from 'three';
import { RUANG } from './ruang.js';

const $ = i => document.getElementById(i), NS = 'http://www.w3.org/2000/svg';
const DINDING = 'M0 0H5.58V3.76H0ZM0 3.76H8.08M0 4.9H5.58M0 0V8.6H5.58V4.9M4.2 4.9V8.6M4.2 6.92H5.58M8.08 0V3.76M8.08 4.9V8.6H18.6V0H8.08M14.28 0V8.6M14.28 4.4H18.6M14.28 5.5H18.6M16.4 4.4V8.6';
const TATAMI = 'M1.89 0V3.76M4.67 0V3.76M.98 1.88H1.89M4.67 1.88H5.58M1.89 .97H3.76M1.89 2.79H3.76M2.8 .97V2.79M3.76 0V3.76M3.76 1.88H4.67M.98 0V3.76M.55 5.85H4.2M2.35 4.95V5.85M1.45 5.85V7.65M1.45 6.75H3.25M3.25 5.85V7.65M.55 7.65H4.2M2.35 7.65V8.55M.55 4.9V8.6';
const BUKA = [[1.1, 0, 5.46, 0], [5.58, 1.86, 5.58, 3.6], [5.88, 0, 7.78, 0], [8.4, 0, 14, 0], [14.84, 0, 18.04, 0], [8.08, 3.84, 8.08, 4.82], [2.55, 4.9, 3.45, 4.9], [4.42, 4.9, 5.22, 4.9], [5.72, 4.9, 7.94, 4.9], [14.28, 4.5, 14.28, 5.42], [14.6, 4.4, 15.5, 4.4], [15.36, 5.5, 16.26, 5.5], [16.4, 5.95, 16.4, 6.83]];
const LBL = { genkan: [6.83, 1.9], tamu: [3.2, 1.9], lorong: [3.2, 4.33], dalam: [6.83, 6.8], kedua: [2.2, 6.75], toilet: [4.89, 5.9], keluarga: [11.2, 2.1], makan: [9.35, 6.6], dapur: [12.45, 6.6], utama: [16.4, 2.2], timur: [15.34, 4.95], cuci: [15.34, 7.1], mandi: [17.5, 7.1], engawa: [9.3, -.68], taman: [9.3, -2.5] };

function denah(besar) {
  const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', besar ? '-1.1 -9.7 20.8 13.4' : '-.5 -9.05 19.6 10.85'); const el = (n, a, p = s) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); p.append(e); return e; }; const g = el('g', { transform: 'scale(1 -1)' });
  for (const q of RUANG) { if (q.id === 'taman' && !besar) continue; const k = q.id === 'taman' ? [-.8, -3.45, 19.4, -1.55] : q.k, a = el('g', { class: 'r', 'data-id': q.id }, g); el('rect', { x: k[0], y: k[1], width: k[2] - k[0], height: k[3] - k[1], rx: q.id === 'taman' ? .3 : 0 }, a); if (besar) { a.setAttribute('tabindex', 0); a.setAttribute('role', 'button'); a.setAttribute('aria-label', 'Ke ' + q.nama); } }
  el('path', { d: TATAMI, class: 'tt' }, g); el('path', { d: DINDING, class: 'dd', pathLength: 1 }, g); for (const b of BUKA) el('path', { d: `M${b[0]} ${b[1]}L${b[2]} ${b[3]}`, class: 'bk' }, g);
  if (besar) for (const q of RUANG) { const [x, y] = LBL[q.id], kecil = ['toilet', 'timur', 'lorong'].includes(q.id); const kata = { toilet: ['Toilet'], timur: ['Lorong'], dalam: ['Taman', 'dalam'], cuci: ['Ruang', 'cuci'], mandi: ['Kamar', 'mandi'], makan: ['Ruang', 'makan'], kedua: ['Kamar', 'kedua'], tamu: ['Ruang', 'tamu'], keluarga: ['Ruang keluarga'], utama: ['Kamar utama'] }[q.id] ?? [q.nama]; kata.forEach((t, i) => { const e = el('text', { x, y: -y + .17 + (i - (kata.length - 1) / 2) * .58, class: kecil ? 'kc' : '' }); e.textContent = t; }); }
  const p = el('g', { class: 'aku' }); el('path', { d: 'M0 -.62L.40 .42L0 .20L-.40 .42Z' }, p); s.aku = p; return s;
}

export class UI {
  constructor() { this.muatS = denah(false); $('muat-denah').append(this.muatS); this.mini = denah(false); $('mini').append(this.mini); this.besar = denah(true); $('denah-isi').append(this.besar); this.garis = this.muatS.querySelector('.dd'); this.garis.style.strokeDasharray = 1; this.garis.style.strokeDashoffset = 1; this.lbl = []; this.id = null; }
  kemajuan(p) { this.garis.style.strokeDashoffset = 1 - p; $('persen').textContent = Math.round(p * 100) + '%'; $('bilah').style.transform = `scaleX(${p})`; $('bilah').parentElement.setAttribute('aria-valuenow', Math.round(p * 100)); }
  gagal(m) { document.body.classList.add('gagal'); $('status').textContent = m; }
  siap() { this.kemajuan(1); document.body.classList.add('siap'); $('masuk').disabled = false; $('masuk').focus({ preventScroll: true }); }
  masuk() { document.body.classList.add('mulai'); $('pembuka').inert = true; $('kanvas').focus?.(); }
  pasang(h) {
    this.h = h; const klik = (i, f) => $(i).addEventListener('click', f); klik('masuk', () => { h.suara($('suara-awal').checked); this._suara($('suara-awal').checked); h.masuk(); });
    this.aksi = { denah: () => this._denah(), tur: h.tur, luar: h.luar, atap: h.atap, malam: h.malam, suara: () => { this._suara(!this.bunyi); h.suara(this.bunyi); } }; for (const k in this.aksi) klik('n-' + k, e => { this.aksi[k](); e.currentTarget.blur(); }); klik('mutu', h.mutu); klik('denah-tutup', () => this._denah(false)); $('denah').addEventListener('click', e => { if (e.target === $('denah')) this._denah(false); });
    const ke = e => { const g = e.target.closest?.('.r'); if (g) { this._denah(false); h.ke(g.dataset.id); } }; this.besar.addEventListener('click', ke); this.besar.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); ke(e); } }); klik('mini', () => this._denah()); addEventListener('keydown', e => { if (e.key === 'Escape') this._denah(false); });
    // tongkat kendali
    const j = $('joy'), b = $('joy-b'); let id = null; const set = e => { const q = j.getBoundingClientRect(), R = q.width / 2; let x = (e.clientX - q.left - R) / (R * .72), y = (e.clientY - q.top - R) / (R * .72); const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } b.style.transform = `translate(${x * R * .55}px,${y * R * .55}px)`; h.joy(x, -y); }; j.addEventListener('pointerdown', e => { id = e.pointerId; j.setPointerCapture(id); set(e); e.preventDefault(); }); j.addEventListener('pointermove', e => e.pointerId === id && set(e)); for (const t of ['pointerup', 'pointercancel']) j.addEventListener(t, e => { if (e.pointerId === id) { id = null; b.style.transform = ''; h.joy(0, 0); } });
  }
  tekan(a) { this.aksi[a]?.(); }
  _denah(v = $('denah').hidden) { $('denah').hidden = !v; this._on('denah', v); if (v) { document.exitPointerLock?.(); this.besar.querySelector(`.r[data-id="${this.id}"]`)?.focus({ preventScroll: true }); } }
  _on(k, v) { const e = $('n-' + k); e.classList.toggle('on', v); e.setAttribute('aria-pressed', v); }
  _suara(v) { this.bunyi = v; this._on('suara', v); }
  mode(m) { this._on('luar', m === 'luar'); this._on('atap', m === 'atap'); document.body.classList.toggle('orbit', m !== 'jalan'); }
  malam(v) { this._on('malam', v); $('n-malam').querySelector('span').textContent = v ? 'Siang' : 'Malam'; }
  tur(v) { this._on('tur', v); document.body.classList.toggle('tur', v); }
  mutu(m) { $('mutu').textContent = 'Gambar: ' + { tinggi: 'tinggi', sedang: 'sedang', ringan: 'ringan' }[m]; }
  kunci(v) { document.body.classList.toggle('kunci', v); }
  petunjuk(t) { const e = $('petunjuk'); if (t) { e.textContent = t; clearTimeout(this._tp); this._tp = 0; } else if (this._tp) return; e.classList.toggle('ada', !!t); }
  pesan(t, ms) { const e = $('petunjuk'); e.textContent = t; e.classList.add('ada'); clearTimeout(this._tp); this._tp = setTimeout(() => { this._tp = 0; e.classList.remove('ada'); }, ms); }
  keterangan(q) { const e = $('ket'); if (q) { e.replaceChildren(Object.assign(document.createElement('b'), { textContent: q.nama }), document.createTextNode(q.ket)); } e.classList.toggle('ada', !!q); }
  posisi(x, y, yaw, q) {
    if (q && q.id !== this.id) { this.id = q.id; $('nama').textContent = q.nama; $('jp').textContent = q.jp; for (const s of [this.mini, this.besar]) for (const g of s.querySelectorAll('.r')) g.classList.toggle('sini', g.dataset.id === q.id); }
    const t = -yaw * 180 / Math.PI; this.mini.aku.setAttribute('transform', `translate(${Math.max(-.1, Math.min(18.7, x))} ${-Math.max(-1.4, Math.min(8.7, y))}) rotate(${t})`); if (!$('denah').hidden) this.besar.aku.setAttribute('transform', `translate(${Math.max(-.7, Math.min(19.3, x))} ${-Math.max(-3.2, Math.min(9.2, y))}) rotate(${t})`);
  }
  tirai(f) { const t = $('tirai'); t.classList.add('tutup'); setTimeout(() => { f(); setTimeout(() => t.classList.remove('tutup'), 90); }, 260); }
  label(kam, tampil) {
    const w = $('label'); if (!kam || !tampil) { w.hidden = true; return; } if (!this.lbl.length) for (const q of RUANG) { if (q.id === 'taman') continue; const b = document.createElement('button'); b.textContent = q.nama; b.addEventListener('click', () => this.h.ke(q.id)); w.append(b); this.lbl.push([b, new THREE.Vector3(LBL[q.id][0], q.id === 'engawa' ? .8 : 1.5, -LBL[q.id][1])]); } w.hidden = false; const v = new THREE.Vector3(); for (const [b, p] of this.lbl) { v.copy(p).project(kam); const ada = v.z < 1 && Math.abs(v.x) < .96 && Math.abs(v.y) < .92; b.style.visibility = ada ? '' : 'hidden'; if (ada) b.style.transform = `translate(-50%,-50%) translate(${(v.x * .5 + .5) * innerWidth}px,${(.5 - v.y * .5) * innerHeight}px)`; }
  }
}
