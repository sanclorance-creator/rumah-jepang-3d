// Gerak pemain: tabrakan dinding & perabot, naik-turun lantai, pintu geser, dan pencari jalan (A*).
import * as THREE from 'three';

const NAIK = .52, TINGGI = 1.52, R = .20;
export class Dunia {
  constructor(d, tinggiTanah) { this.kol = d.colliders; this.lantai = d.floors; this.pintu = d.doors.map(p => ({ ...p, t: p.open0, tuju: p.open0 })); this.tanah = tinggiTanah; this._kisi(); this._pasangan(); }
  _pasangan() {   // dua daun yang saling menumpuk: membuka satu berarti menutup pasangannya
    const P = this.pusat = this.pintu.map((_, k) => { const c = this.kol.find(q => q[7] === k); return c ? [c[0], c[1]] : null; }); this.sela = [];
    this.pintu.forEach((p, i) => { p.pasangan = -1; this.pintu.forEach((q, j) => { if (i === j || !P[i] || !P[j] || p.label !== q.label) return; const dx = P[i][0] + p.slide[0] - P[j][0], dy = P[i][1] + p.slide[1] - P[j][1]; if (Math.hypot(dx, dy) < .3 && p.slide[0] * q.slide[0] + p.slide[1] * q.slide[1] < 0) p.pasangan = j; if (i < j && Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < 1.55) this.sela.push([(P[i][0] + P[j][0]) / 2, (P[i][1] + P[j][1]) / 2]); }); });
  }
  /** pintu yang harus dibuka supaya titik (x,y) bisa dilewati; -1 bila tak perlu */
  pilihPintu(k, x, y) { const p = this.pintu[k], m = p.pasangan; if (m < 0) return p.tuju ? -1 : k; const d = i => Math.hypot(this.pusat[i][0] - x, this.pusat[i][1] - y), i = d(k) <= d(m) ? k : m; return this.pintu[i].tuju ? -1 : i; }
  buka(k, v = 1) { const p = this.pintu[k]; p.tuju = v; if (v && p.pasangan >= 0) this.pintu[p.pasangan].tuju = 0; }
  _kisi() {   // kisi 1 m supaya pencarian tabrakan murah
    this.kisi = new Map(); this.kol.forEach((c, i) => { const p = c[7] !== undefined ? this.pintu[c[7]] : null, r = Math.hypot(c[2], c[3]) + .3 + (p ? Math.hypot(...p.slide) : 0); for (let x = Math.floor(c[0] - r); x <= c[0] + r; x++) for (let y = Math.floor(c[1] - r); y <= c[1] + r; y++) { const k = x + ',' + y; (this.kisi.get(k) ?? this.kisi.set(k, []).get(k)).push(i); } });
    this.kisiL = new Map(); this.lantai.forEach((f, i) => { for (let x = Math.floor(f[0]); x <= f[2]; x++) for (let y = Math.floor(f[1]); y <= f[3]; y++) { const k = x + ',' + y; (this.kisiL.get(k) ?? this.kisiL.set(k, []).get(k)).push(i); } });
  }
  dasar(x, y, kaki = 99) { let z = this.tanah(x, y); for (const i of this.kisiL.get(Math.floor(x) + ',' + Math.floor(y)) ?? []) { const f = this.lantai[i]; if (x >= f[0] && x <= f[2] && y >= f[1] && y <= f[3] && f[4] <= kaki + NAIK && f[4] > z) z = f[4]; } return z; }
  /** dorong keluar dari kolider; kembalikan indeks pintu yang tersentuh */
  dorong(p, kaki, r = R, abaikanPintu = false) {
    let kena = -1; const L = this.kisi.get(Math.floor(p.x) + ',' + Math.floor(p.y)); if (!L) return kena;
    for (let it = 0; it < 3; it++) for (const i of L) { const c = this.kol[i]; if (c[6] <= kaki + .30 || c[5] >= kaki + 1.5) continue; let cx = c[0], cy = c[1]; const k = c[7];
      if (k !== undefined) { if (abaikanPintu) continue; const q = this.pintu[k]; cx += q.slide[0] * q.t; cy += q.slide[1] * q.t; }
      const ca = Math.cos(c[4]), sa = Math.sin(c[4]), dx = p.x - cx, dy = p.y - cy; const lx = dx * ca + dy * sa, ly = -dx * sa + dy * ca; const qx = Math.max(-c[2], Math.min(c[2], lx)), qy = Math.max(-c[3], Math.min(c[3], ly)); let ex = lx - qx, ey = ly - qy; const d2 = ex * ex + ey * ey; if (d2 >= r * r) continue;
      let ox, oy; if (d2 > 1e-10) { const d = Math.sqrt(d2), s = (r - d) / d; ox = ex * s; oy = ey * s; } else { const a = c[2] - Math.abs(lx), b = c[3] - Math.abs(ly); if (a < b) { ox = (Math.sign(lx) || 1) * (a + r); oy = 0; } else { ox = 0; oy = (Math.sign(ly) || 1) * (b + r); } }
      p.x += ox * ca - oy * sa; p.y += ox * sa + oy * ca; if (k !== undefined) kena = k; }
    return kena;
  }
  bebas(x, y, kaki, r = R) { const p = { x, y }; this.dorong(p, kaki, r, true); return Math.abs(p.x - x) + Math.abs(p.y - y) < 1e-4; }
  // ---- pencari jalan
  siapkanJalan() {
    const s = .14, x0 = -7, y0 = -14.5, nx = Math.ceil(33 / s), ny = Math.ceil(28 / s), z = new Float32Array(nx * ny).fill(NaN);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = x0 + i * s, y = y0 + j * s, d = this.dasar(x, y); if (this.bebas(x, y, d, .235) && !this.sela.some(s => Math.hypot(s[0] - x, s[1] - y) < .27)) z[j * nx + i] = d; }
    // jauhkan jalur dari dinding: biaya tambahan di sel yang bertetangga dengan rintangan
    const b = new Float32Array(nx * ny); for (let j = 2; j < ny - 2; j++) for (let i = 2; i < nx - 2; i++) { let n = 0; for (let q = -2; q <= 2; q++) for (let p = -2; p <= 2; p++) if (Number.isNaN(z[(j + q) * nx + i + p])) n++; b[j * nx + i] = n * .055; }
    this.jalan = { s, x0, y0, nx, ny, z, b };
  }
  sel(x, y) { const J = this.jalan; let i = Math.round((x - J.x0) / J.s), j = Math.round((y - J.y0) / J.s), best = -1, bd = 1e9; for (let q = -8; q <= 8; q++) for (let p = -8; p <= 8; p++) { const a = i + p, b = j + q; if (a < 0 || b < 0 || a >= J.nx || b >= J.ny) continue; const k = b * J.nx + a; if (Number.isNaN(J.z[k])) continue; const d = p * p + q * q; if (d < bd) { bd = d; best = k; } } return best; }
  /** rute halus dari (x,y) ke (x,y); null bila tak terjangkau */
  rute(ax, ay, bx, by) {
    const J = this.jalan ?? (this.siapkanJalan(), this.jalan), A = this.sel(ax, ay), B = this.sel(bx, by); if (A < 0 || B < 0) return null; const { nx, ny, z, b, s } = J, N = nx * ny, g = new Float32Array(N).fill(Infinity), dari = new Int32Array(N).fill(-1), tutup = new Uint8Array(N); const heap = [], f = new Float32Array(N); const hx = B % nx, hy = B / nx | 0; const est = k => Math.hypot(k % nx - hx, (k / nx | 0) - hy);
    const naik = i => { const v = heap[i]; while (i) { const p = (i - 1) >> 1; if (f[heap[p]] <= f[v]) break; heap[i] = heap[p]; i = p; } heap[i] = v; }, turun = i => { const v = heap[i], n = heap.length; for (;;) { let c = i * 2 + 1; if (c >= n) break; if (c + 1 < n && f[heap[c + 1]] < f[heap[c]]) c++; if (f[heap[c]] >= f[v]) break; heap[i] = heap[c]; i = c; } heap[i] = v; };
    g[A] = 0; f[A] = est(A); heap.push(A); while (heap.length) { const k = heap[0], e = heap.pop(); if (heap.length) { heap[0] = e; turun(0); } if (tutup[k]) continue; tutup[k] = 1; if (k === B) break; const i = k % nx, j = k / nx | 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { if (!p && !q) continue; const a = i + p, c = j + q; if (a < 0 || c < 0 || a >= nx || c >= ny) continue; const m = c * nx + a; if (tutup[m] || Number.isNaN(z[m]) || Math.abs(z[m] - z[k]) > NAIK - .02) continue; if (p && q && (Number.isNaN(z[j * nx + a]) || Number.isNaN(z[c * nx + i]))) continue; const w = g[k] + Math.hypot(p, q) * (1 + b[m]) + Math.abs(z[m] - z[k]) * 2; if (w < g[m]) { g[m] = w; f[m] = w + est(m); dari[m] = k; heap.push(m); naik(heap.length - 1); } } }
    if (!tutup[B]) return null; const P = []; for (let k = B; k >= 0; k = dari[k]) P.push([J.x0 + k % nx * s, J.y0 + (k / nx | 0) * s]); P.reverse(); for (let it = 0; it < 6; it++) for (let i = 1; i < P.length - 1; i++) { const x = (P[i - 1][0] + P[i + 1][0]) / 2 * .5 + P[i][0] * .5, y = (P[i - 1][1] + P[i + 1][1]) / 2 * .5 + P[i][1] * .5; if (this.bebas(x, y, this.dasar(x, y), .22) && !this.sela.some(s => Math.hypot(s[0] - x, s[1] - y) < .27)) P[i] = [x, y]; } return P;
  }
}

export class Pemain {
  constructor(kam, dunia, el, dok) {
    Object.assign(this, { kam, dunia, el, yaw: 0, pitch: 0, x: 6.8, y: -12.6, kaki: 0, vx: 0, vy: 0, mata: TINGGI, aktif: false, jalur: null, tombol: new Set(), joy: { x: 0, y: 0 }, langkah: 0, terkunci: false, onKlik: null, onPintu: null, onLangkah: null });
    this.kaki = dunia.dasar(this.x, this.y); this._pasang(dok);
  }
  _pasang(dok) {
    const T = this.tombol, peta = { KeyW: 'maju', ArrowUp: 'maju', KeyS: 'mundur', ArrowDown: 'mundur', KeyA: 'kiri', ArrowLeft: 'kiri', KeyD: 'kanan', ArrowRight: 'kanan', ShiftLeft: 'lari', ShiftRight: 'lari' };
    addEventListener('keydown', e => { if (!this.aktif || e.ctrlKey || e.metaKey) return; if (peta[e.code]) { T.add(peta[e.code]); if (peta[e.code] !== 'lari') this.jalur = null; if (e.code.startsWith('Arrow')) e.preventDefault(); } });
    addEventListener('keyup', e => peta[e.code] && T.delete(peta[e.code])); addEventListener('blur', () => T.clear());
    let id = null, sx = 0, sy = 0, geser = 0, t0 = 0; const el = this.el;
    el.addEventListener('pointerdown', e => { if (!this.aktif) return; if (this.terkunci) { if (e.button === 0) this.onKlik?.(0, 0); return; } if (id !== null) return; id = e.pointerId; sx = e.clientX; sy = e.clientY; geser = 0; t0 = performance.now(); el.setPointerCapture?.(id); });
    el.addEventListener('pointermove', e => { if (!this.aktif || this.terkunci || e.pointerId !== id) return; const dx = e.clientX - sx, dy = e.clientY - sy; sx = e.clientX; sy = e.clientY; geser += Math.abs(dx) + Math.abs(dy); if (geser > 5) this.putar(dx * (e.pointerType === 'touch' ? .0048 : .0034), dy * (e.pointerType === 'touch' ? .0048 : .0034)); });
    const lepas = e => { if (e.pointerId !== id) return; id = null; if (this.aktif && geser < 7 && performance.now() - t0 < 450 && e.type === 'pointerup') { const b = el.getBoundingClientRect(); this.onKlik?.((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2, e.pointerType); } }; el.addEventListener('pointerup', lepas); el.addEventListener('pointercancel', lepas);
    dok.addEventListener('pointerlockchange', () => { this.terkunci = dok.pointerLockElement === el; this.onKunci?.(this.terkunci); });
    dok.addEventListener('mousemove', e => { if (this.terkunci && this.aktif && Math.abs(e.movementX) < 300) this.putar(-e.movementX * .0021, -e.movementY * .0021); });
  }
  kunci() { try { const p = this.el.requestPointerLock?.(); p?.catch?.(() => {}); } catch { /* bingkai tak mengizinkan: pakai seret */ } }
  putar(a, b) { this.yaw += a; this.pitch = Math.max(-1.35, Math.min(1.35, this.pitch + b)); this.sasaran = null; }
  taruh(x, y, arah, pitch = 0) { this.x = x; this.y = y; this.kaki = this.dunia.dasar(x, y); if (arah !== undefined) this.yaw = arah * Math.PI / 180; this.pitch = pitch * Math.PI / 180; this.jalur = null; this.vx = this.vy = 0; this.sasaran = null; this._kam(); }
  pergi(x, y, selesai, laju = 1.55) { const P = this.dunia.rute(this.x, this.y, x, y); if (!P) return false; this.jalur = { P, i: 0, selesai, laju }; return true; }
  langkahkan(dt) {
    const T = this.tombol; let mx = (T.has('kanan') ? 1 : 0) - (T.has('kiri') ? 1 : 0) + this.joy.x, my = (T.has('maju') ? 1 : 0) - (T.has('mundur') ? 1 : 0) + this.joy.y; const n = Math.hypot(mx, my); if (n > 1) { mx /= n; my /= n; } if (n > .05) this.jalur = null; let tx = 0, ty = 0; const laju = T.has('lari') ? 3.6 : 1.9;
    if (this.jalur) {
      const J = this.jalur, P = J.P; while (J.i < P.length - 1 && Math.hypot(P[J.i][0] - this.x, P[J.i][1] - this.y) < .22) J.i++; const q = P[Math.min(P.length - 1, J.i + 1)], dx = q[0] - this.x, dy = q[1] - this.y, d = Math.hypot(dx, dy); if (J.i >= P.length - 1 && d < .16) { const f = J.selesai; this.jalur = null; f?.(); }
      else { const v = J.laju * Math.min(1, d * 3 + .25); tx = dx / d * v; ty = dy / d * v; const L = P[Math.min(P.length - 1, J.i + 9)], a = Math.atan2(-(L[0] - this.x), L[1] - this.y); if (Math.hypot(L[0] - this.x, L[1] - this.y) > .45) this._arah(a, -.05, dt, 2.6); if (this._macet(dt)) { const f = J.selesai; this.jalur = null; f?.(); } }
    } else if (n > .05) { const s = Math.sin(this.yaw), c = Math.cos(this.yaw); tx = (mx * c - my * s) * laju; ty = (mx * s + my * c) * laju; }
    if (this.sasaran) { this._arah(this.sasaran[0], this.sasaran[1], dt, 2.2); }
    const k = 1 - Math.exp(-dt * 11); this.vx += (tx - this.vx) * k; this.vy += (ty - this.vy) * k; const v = Math.hypot(this.vx, this.vy); const m = Math.max(1, Math.ceil(v * dt / .08)); const x0 = this.x, y0 = this.y;
    for (let i = 0; i < m; i++) { const lx = this.x, ly = this.y; this.x += this.vx * dt / m; this.y += this.vy * dt / m; const p = { x: this.x, y: this.y }, kena = this.dunia.dorong(p, this.kaki); this.x = p.x; this.y = p.y; if (kena >= 0 && (n > .05 || this.jalur)) this.onPintu?.(kena); const z = this.dunia.dasar(this.x, this.y, this.kaki); if (z > this.kaki + NAIK) { this.x = lx; this.y = ly; } }
    const z = this.dunia.dasar(this.x, this.y, this.kaki); this.kaki += (z - this.kaki) * (1 - Math.exp(-dt * (z > this.kaki ? 13 : 10))); const g = Math.hypot(this.x - x0, this.y - y0); const l0 = this.langkah; this.langkah += g; if (Math.floor(l0 / .68) !== Math.floor(this.langkah / .68)) this.onLangkah?.(v); this.ayun = (this.ayun ?? 0) + ((v > .3 ? 1 : 0) - (this.ayun ?? 0)) * Math.min(1, dt * 6); this._kam();
  }
  _macet(dt) { const d = Math.hypot(this.x - (this._mx ?? 0), this.y - (this._my ?? 0)); if (d > .05) { this._mx = this.x; this._my = this.y; this._mt = 0; } else this._mt = (this._mt ?? 0) + dt; if (this._mt > 2.5) { this._mt = 0; return true; } return false; }
  _arah(a, p, dt, k) { let d = a - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); const e = 1 - Math.exp(-dt * k); this.yaw += d * e; this.pitch += (p - this.pitch) * e; }
  _kam() { const b = (this.ayun ?? 0) * Math.sin(this.langkah / .68 * Math.PI) * .012; this.kam.position.set(this.x, this.kaki + this.mata + b, -this.y); this.kam.rotation.set(this.pitch, this.yaw, 0, 'YXZ'); }
}
export const TINGGI_MATA = TINGGI;
