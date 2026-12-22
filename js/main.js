// Rumah Jepang — penjelajah 3D. Titik masuk: menyusun adegan, putaran gambar, dan antarmuka.
import * as THREE from 'three';
import { OrbitControls } from '../vendor/OrbitControls.js';
import { muatSemua } from './muat.js';
import { U, buatMaterial, buatKaca, buatAir, hanyaSisiDepan } from './material.js';
import { buatLangit, buatJauh, MATAHARI } from './langit.js';
import { buatRumput, buatDaunGugur, buatDaunMelayang, buatUap } from './rumput.js';
import { Pasca, Pantulan } from './pasca.js';
import { Dunia, Pemain } from './gerak.js';
import { Suara } from './suara.js';
import { RUANG, TUR, cariRuang } from './ruang.js';
import { UI } from './ui.js';

const param = new URLSearchParams(location.search), UJI = param.has('uji'); const F = .5, HP = matchMedia('(pointer: coarse)').matches;
const kanvas = document.getElementById('kanvas');
const ui = new UI();
let r; try { r = new THREE.WebGLRenderer({ canvas: kanvas, antialias: false, powerPreference: 'high-performance', stencil: false }); } catch { ui.gagal('Browser ini tidak bisa menjalankan WebGL 2. Coba buka di Chrome, Edge, atau Firefox terbaru.'); throw new Error('WebGL tidak tersedia'); }
r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false; r.autoClear = true; r.info.autoReset = false;
const scene = new THREE.Scene(), kam = new THREE.PerspectiveCamera(66, 1, .05, 900); kam.rotation.order = 'YXZ';
const grup = {}; for (const n of ['rumah', 'atap', 'taman', 'pintu', 'jauh']) { grup[n] = new THREE.Group(); grup[n].name = n; scene.add(grup[n]); }
const sun = new THREE.DirectionalLight(new THREE.Color().setRGB(3.5, 3.0, 2.35, THREE.LinearSRGBColorSpace), 1); scene.add(sun, sun.target); U.uSun.value.copy(MATAHARI);
const S = { malam: 0, tujuMalam: 0, mode: 'jalan', atap: 0, tujuAtap: 0, mutu: null, waktu: 0, tur: null, mulai: false };
let data, dunia, pemain, rumput, daunGugur, pasca, pantul, orbit, suara, probes = {}, matProbe = [], kaca = [], air = {}, cermin, lantai = [], lampu = [], klip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 9), pintuObj = [], penanda, koi = [], dekatPintu = -1, uap, kucing;

const MUTU = { tinggi: { dpr: 1.6, bayang: 4096, sampel: 4, rumput: 1, pantul: true, probe: 128 }, sedang: { dpr: 1.15, bayang: 4096, sampel: 4, rumput: .6, pantul: true, probe: 96 }, ringan: { dpr: 1, bayang: 2048, sampel: 2, rumput: .32, pantul: false, probe: 48 } };
const NODE_ATAP = new Set(['Atap', 'Plafon', 'Rangka']), NODE_TAMAN = new Set(['Tanah', 'Taman Kerikil', 'Kolam', 'Air Kolam', 'Jembatan', 'Batu Pijak', 'Tsukubai', 'Pagar', 'Gerbang', 'Lentera', 'Pohon', 'Bambu', 'Semak']);
const PROBE = { hall: [6.8, 2.6, 1.5], tamu: [3.1, 1.6, 1.5], lorong: [3.0, 4.33, 1.6], kedua: [2.2, 6.4, 1.5], toilet: [4.9, 5.7, 1.6], keluarga: [10.9, 2.7, 1.6], dapur: [11.6, 5.4, 1.7], utama: [16.7, 2.6, 1.5], timur: [15.3, 4.95, 1.6], cuci: [15.6, 6.8, 1.6], mandi: [17.0, 6.9, 1.5], luar: [9.4, -5.4, 1.9], dalam: [6.8, 6.2, 1.2] };
const NODE_PROBE = { Genkan: 'hall', Noren: 'luar', 'Ruang Tamu': 'tamu', 'Ruang Keluarga': 'keluarga', 'Ruang Makan': 'dapur', Dapur: 'dapur', 'Kamar Tidur Utama': 'utama', 'Lorong Timur': 'timur', 'Kamar Tidur Kedua': 'kedua', Toilet: 'toilet', 'Ruang Cuci': 'cuci', 'Kamar Mandi': 'mandi', Cermin: 'cuci', 'Air Ofuro': 'mandi', 'Taman Dalam': 'dalam', Rangka: 'keluarga' };
const RUANG_PROBE = { genkan: 'hall', tamu: 'tamu', lorong: 'lorong', dalam: 'dalam', kedua: 'kedua', toilet: 'toilet', keluarga: 'keluarga', makan: 'dapur', dapur: 'dapur', utama: 'utama', timur: 'timur', cuci: 'cuci', mandi: 'mandi', engawa: 'luar', taman: 'luar' };
const lum = a => a[0] * .3 + a[1] * .55 + a[2] * .15;

function pilihMutu() { const s = param.get('mutu') ?? ambilSimpan('mutu'); if (MUTU[s]) return s; if (HP) { MUTU.ringan.dpr = 1.5; return 'ringan'; } const g = r.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'), n = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; return /swiftshader|llvmpipe|basic render/i.test(n) ? 'ringan' : /intel|uhd|iris|adreno|mali|powervr/i.test(n) && !/arc/i.test(n) ? 'sedang' : 'tinggi'; }
function ambilSimpan(k) { try { return localStorage.getItem('rumah-' + k); } catch { return null; } }
function simpan(k, v) { try { localStorage.setItem('rumah-' + k, v); } catch { /* mode privat */ } }

async function mulai() {
  data = await muatSemua(ui.kemajuan.bind(ui), Math.min(HP ? 2 : 8, r.capabilities.getMaxAnisotropy()), HP); const d = data.dunia; S.mutu = pilihMutu();
  // env sementara: langit saja, sampai probe ruangan selesai difoto
  const langit = buatLangit(); scene.add(langit); const pm = new THREE.PMREMGenerator(r), sk = new THREE.Scene(); U.uCakram.value = 0; sk.add(buatLangit()); const awal = pm.fromScene(sk, 0, .1, 300).texture; U.uCakram.value = 1;
  const T = d.terrain, luarRef = [1.55, .085], ambLuar = d.amb['Tanah'] ?? [1.2, 1.3, 1.4, .06, .07, .1]; const ambDaun = [1.25, 1.35, 1.35, .055, .065, .10];
  const klipMat = [];
  for (const m of data.mesh) {
    const def = d.mats[m.mat], pintuKe = d.doors.findIndex(p => p.node === m.node); let mt; const pr = pintuKe >= 0 || m.node === 'Pintu tetap' ? probeTerdekat(m.geo) : NODE_PROBE[m.node] ?? (['Rumah', 'Plafon', 'Jendela'].includes(m.node) && m.lm === 0 ? 'keluarga' : 'luar'); const ruangan = pr !== 'luar' && pr !== 'dalam' || pintuKe >= 0;
    if (m.mat === 'kaca') { mt = buatKaca(); kaca.push(mt); }
    else if (m.mat === 'cermin') { mt = buatCermin(); }
    else if (def.kind === 'air') { const k = m.mat === 'air'; mt = buatAir(data.tekstur, k ? { planar: true, warna: '#1b3a2e', dalam: .58, riak: .085, skala: .30 } : m.mat === 'air_ofuro' ? { warna: '#5f978c', dalam: .30, riak: .030, skala: .8 } : { warna: '#7d938d', dalam: .5, riak: .05, skala: 1.2 }); air[m.mat] ??= []; air[m.mat].push({ mt, pr }); }
    else {
      const amb = d.amb[m.node], inti = m.mat === 'inti_semak', tanaman = inti || def.kind === 'daun'; const o = { lm: inti ? -1 : m.lm, cahaya: data.cahaya, tekstur: data.tekstur, env: awal, dalam: ruangan, pantul: true, tutup: !HP, occMin: ruangan ? .22 : 0, ref: ruangan && amb ? [Math.max(.02, lum(amb)), Math.max(.01, lum(amb.slice(3)))] : luarRef, amb: tanaman ? (ruangan && amb ? amb.map(v => v * 1.15) : ambDaun.map(v => v * (pr === 'dalam' ? inti ? .14 : m.mat === 'daun_semak' ? .30 : .52 : inti ? .42 : 1))) : amb ?? ambLuar };
      mt = buatMaterial(m.mat, def, o); matProbe.push({ mt, pr });
      if (m.mat === 'kayu_lantai' || m.node === 'Rumah' || m.node === 'Jendela' || m.node === 'Pintu tetap' || m.node === 'Kamar Mandi') klipMat.push(mt); if (def.kind === 'lampu') lampu.push(mt);
    }
    const o = new THREE.Mesh(m.geo, mt); o.name = `${m.node} · ${m.mat}`; o.userData = { node: m.node, mat: m.mat }; const bening = m.mat === 'kaca' || def.kind === 'air'; o.castShadow = !(bening || def.kind === 'lampu' || ['tanah', 'koi', 'kerikil_sapu', 'cermin', 'heri', 'tatami'].includes(m.mat)); o.receiveShadow = !bening; if (o.castShadow && def.kind !== 'daun') mt.shadowSide = THREE.DoubleSide; if (bening) o.renderOrder = def.kind === 'air' ? 3 : 5;
    if (m.node === 'Kucing') kucing = o; if (m.mat === 'kayu_lantai') lantai.push(o); if (m.mat === 'cermin') cermin = o;
    if (pintuKe >= 0) { const g = pintuObj[pintuKe] ??= new THREE.Group(); if (!g.parent) { g.name = m.node; g.userData.pintu = pintuKe; grup.pintu.add(g); } g.add(o); }
    else if (m.node.startsWith('Koi')) { let k = koi.find(q => q.nama === m.node); if (!k) { k = { nama: m.node, g: new THREE.Group() }; koi.push(k); grup.taman.add(k.g); } siapkanKoi(k, o); }
    else (NODE_ATAP.has(m.node) ? grup.atap : NODE_TAMAN.has(m.node) ? grup.taman : grup.rumah).add(o);
  }
  S.klipMat = klipMat; ui.kemajuan(.995); await new Promise(q => setTimeout(q));
  rumput = buatRumput(d, data.cahaya); grup.taman.add(rumput.grup); daunGugur = buatDaunGugur(rumput.tinggi, data.tekstur, ambLuar); grup.taman.add(daunGugur, buatDaunMelayang(daunGugur.geometry)); uap = buatUap(); grup.rumah.add(uap); grup.jauh.add(buatJauh(data.tekstur));
  dunia = new Dunia(d, rumput.tinggi); pemain = new Pemain(kam, dunia, kanvas, document); suara = new Suara(); pasca = new Pasca(r); pantul = new Pantulan(r, .5);
  pemain.onPintu = k => bukaPintu(k, true); pemain.onLangkah = () => suara.langkah(jenisLantai()); pemain.onKlik = klik; pemain.onKunci = v => { ui.kunci(v); if (v) { pemain.jalur = null; ui.pesan('Tekan Esc kalau mau pakai menu di atas', 4500); } else if (S.mode === 'jalan' && !S.tur) ui.pesan('Klik lantai untuk pergi ke sana. Klik dua kali untuk kunci mouse lagi', 5500); };
  aturBayangan(); aturPintu(0); penanda = buatPenanda(); scene.add(penanda); orbit = new OrbitControls(kam, kanvas); orbit.enabled = false; orbit.enableDamping = true; orbit.maxPolarAngle = 1.5; orbit.minDistance = 4; orbit.maxDistance = 46; orbit.enablePan = true; orbit.screenSpacePanning = false;
  terapkanMutu(S.mutu); ukur(); addEventListener('resize', ukur); r.shadowMap.needsUpdate = true;
  if (param.get('probe') !== '0') { ui.kemajuan(.998); await new Promise(q => setTimeout(q, 30)); fotoProbe(pm); } else { for (const k of kaca) k.uniforms.tEnv.value = null; }
  pasangUI(); pemain.taruh(6.85, -12.9, -2, 2); ui.siap(); if (param.get('masuk') !== null) masuk(true); if (!UJI) r.setAnimationLoop(putar); else gambar(.016);
  window.rumah = api;
}
function probeTerdekat(geo) { const c = geo.boundingBox.getCenter(new THREE.Vector3()), x = c.x, y = -c.z; const q = cariRuang(x, y), k = RUANG_PROBE[q.id]; if (k !== 'luar') return k; let b = 'luar', bd = 1.6; for (const [n, p] of Object.entries(PROBE)) { if (n === 'luar') continue; const rr = RUANG.find(z => RUANG_PROBE[z.id] === n); const dx = Math.max(rr.k[0] - x, 0, x - rr.k[2]), dy = Math.max(rr.k[1] - y, 0, y - rr.k[3]), e = Math.hypot(dx, dy); if (e < bd) { bd = e; b = n; } } return b; }

// ---------------------------------------------------------------- probe pantulan tiap ruangan
function fotoProbe(pm) {
  const uk = +(param.get('probe') ?? 0) || MUTU[S.mutu].probe, lama = { m: U.uMix.value, s: sun.intensity }; const ps = HP ? ['luar', 'keluarga', 'tamu', 'utama', 'mandi'] : Object.keys(PROBE); r.shadowMap.needsUpdate = true; const sem = [rumput.grup, penanda, uap, ...lantaiCermin()]; sem.forEach(o => o && (o.visible = false)); U.uPantulOn.value = 0; U.uCakram.value = 0; hanyaSisiDepan(true);
  for (const n of ps) { probes[n] = []; for (const t of [0, 1]) { const rt = new THREE.WebGLCubeRenderTarget(n === 'luar' ? uk * 2 : uk, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); const c = new THREE.CubeCamera(.08, 600, rt), [x, y, z] = PROBE[n]; c.position.set(x, z + (n === 'luar' ? 0 : F * .4), -y); setelWaktu(t); c.update(r, scene); probes[n][t] = { cube: rt.texture, env: pm.fromCubemap(rt.texture).texture }; } }
  hanyaSisiDepan(false); sem.forEach(o => o && (o.visible = true)); U.uCakram.value = 1; setelWaktu(lama.m); S.probeWaktu = -1; tukarProbe(true);
}
const lantaiCermin = () => [cermin].filter(Boolean);
function tukarProbe(paksa) { const t = S.malam > .5 ? 1 : 0; if (t === S.probeWaktu && !paksa) return; S.probeWaktu = t; if (!probes.luar) return; for (const { mt, pr } of matProbe) { const p = probes[pr] ?? probes.luar; mt.envMap = p[t].env; } for (const k in air) for (const a of air[k]) a.mt.uniforms.tEnv.value = (probes[a.pr] ?? probes.luar)[t].cube; }
function setelWaktu(m) { U.uMix.value = m; U.uSunI.value = 1 - m; sun.intensity = Math.max(0, 1 - m * 1.15) ** 1.5; sun.visible = true; for (const l of lampu) l.emissiveIntensity = l.name === 'lampu_siang' ? 1.15 + m * m * 1.15 : m * m * 2.3; const E = [1.35, 1.45, 1.45], N = [.06, .075, .11]; if (air.air) for (const a of air.air) a.mt.uniforms.uE.value.setRGB(...E.map((v, i) => v * (1 - m) + N[i] * m), THREE.LinearSRGBColorSpace); const o = data.dunia.amb['Kamar Mandi'], g = data.dunia.amb['Tsukubai'] ?? o; for (const [n, q] of [['air_ofuro', o], ['air_diam', g]]) if (air[n] && q) for (const a of air[n]) a.mt.uniforms.uE.value.setRGB(...[0, 1, 2].map(i => q[i] * (1 - m) + q[i + 3] * m), THREE.LinearSRGBColorSpace); const w = 1 - Math.abs(2 * m - 1) ** .5 * 1; for (const { mt } of matProbe) mt.envMapIntensity = (mt.userData.eI ??= mt.envMapIntensity) * (m > .02 && m < .98 ? 1 - w : 1); }

// ---------------------------------------------------------------- matahari
function aturBayangan() {
  const L = sun.shadow, c = L.camera, t = new THREE.Vector3(9.5, 1.5, .8); sun.target.position.copy(t); sun.position.copy(t).addScaledVector(MATAHARI, 40); sun.updateMatrixWorld(); sun.target.updateMatrixWorld(); const M = new THREE.Matrix4().lookAt(sun.position, t, new THREE.Vector3(0, 1, 0)).setPosition(sun.position).invert(); let a = [9e9, 9e9, 9e9], b = [-9e9, -9e9, -9e9]; const p = new THREE.Vector3();
  for (const x of [-7.4, 26.4]) for (const y of [-.7, 6.3]) for (const z of [-13.9, 15.6]) { p.set(x, y, z).applyMatrix4(M).toArray().forEach((v, i) => { a[i] = Math.min(a[i], v); b[i] = Math.max(b[i], v); }); } c.left = a[0]; c.right = b[0]; c.bottom = a[1]; c.top = b[1]; c.near = Math.max(.5, -b[2] - 6); c.far = -a[2] + 2; c.updateProjectionMatrix(); sun.castShadow = true; L.bias = -.00025; L.normalBias = .018; L.radius = 1.6;
}
// ---------------------------------------------------------------- pintu
function aturPintu(dt) { let gerak = false; dunia.pintu.forEach((p, i) => { const g = pintuObj[i]; if (!g) return; if (p.t !== p.tuju) { const v = dt / .62; p.t = p.t < p.tuju ? Math.min(p.tuju, p.t + v) : Math.max(p.tuju, p.t - v); gerak = true; } const e = p.t * p.t * (3 - 2 * p.t), a = p.open0 ? 1 - (1 - e) : e; g.position.set(p.slide[0] * a, p.slide[2], -p.slide[1] * a); }); if (gerak) r.shadowMap.needsUpdate = true; return gerak; }
function bukaPintu(k, menabrak = false) { if (menabrak) { k = dunia.pilihPintu(k, pemain.x, pemain.y); if (k < 0) return; dunia.buka(k, 1); } else dunia.buka(k, dunia.pintu[k].tuju ? 0 : 1); suara.pintu(.6); }
const ray = new THREE.Raycaster(), kotak = new THREE.Box3();
function pintuDiArah(nx, ny) { ray.setFromCamera(new THREE.Vector2(nx, ny), kam); let b = -1, bd = 3.1; const h = new THREE.Vector3(); pintuObj.forEach((g, i) => { if (!g) return; kotak.makeEmpty(); for (const o of g.children) kotak.union(o.geometry.boundingBox); kotak.translate(g.position); if (ray.ray.intersectBox(kotak, h)) { const d = h.distanceTo(kam.position); if (d < bd && !terhalang(h, i)) { bd = d; b = i; } } }); return b; }
function terhalang(h, k) { const a = kam.position, n = Math.ceil(a.distanceTo(h) / .06); for (let i = 1; i < n; i++) { const t = i / n, x = a.x + (h.x - a.x) * t, y = -(a.z + (h.z - a.z) * t), z = a.y + (h.y - a.y) * t; for (const j of dunia.kisi.get(Math.floor(x) + ',' + Math.floor(y)) ?? []) { const c = dunia.kol[j]; if (c[7] !== undefined || z < c[5] || z > c[6]) continue; const dx = x - c[0], dy = y - c[1], ca = Math.cos(c[4]), sa = Math.sin(c[4]); if (Math.abs(dx * ca + dy * sa) < c[2] - .02 && Math.abs(-dx * sa + dy * ca) < c[3] - .02) return true; } } return false; }
function klik(nx, ny, tipe) {
  if (S.mode !== 'jalan' || !S.mulai) return; if (S.tur) { hentikanTur(); return; } const k = pintuDiArah(nx, ny); if (k >= 0) { bukaPintu(k); return; } if (pemain.terkunci) return;
  ray.setFromCamera(new THREE.Vector2(nx, ny), kam); const o = ray.ray.origin, d = ray.ray.direction; let best = null; for (let s = .3; s < 16; s += .07) { const x = o.x + d.x * s, y = -(o.z + d.z * s), z = o.y + d.y * s; if (z <= dunia.dasar(x, y, pemain.kaki)) { best = [x, y]; break; } const q = { x, y }; let kena = false; for (const j of dunia.kisi.get(Math.floor(x) + ',' + Math.floor(y)) ?? []) { const c = dunia.kol[j]; if (c[7] !== undefined || z < c[5] || z > c[6]) continue; const dx = x - c[0], dy = y - c[1], ca = Math.cos(c[4]), sa = Math.sin(c[4]); if (Math.abs(dx * ca + dy * sa) < c[2] && Math.abs(-dx * sa + dy * ca) < c[3]) { kena = true; break; } } if (kena) { best = [x - d.x * .35, y + d.z * .35]; break; } }
  if (best && pemain.pergi(...best, () => { penanda.visible = false; }, 2.1)) { const P = pemain.jalur.P.at(-1); penanda.position.set(P[0], dunia.dasar(...P) + .02, -P[1]); penanda.visible = true; }
}
function buatPenanda() { const m = new THREE.Mesh(new THREE.RingGeometry(.13, .17, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .85, depthWrite: false })); m.visible = false; m.renderOrder = 8; return m; }
function jenisLantai() { const { x, y } = pemain, q = cariRuang(x, y).id; if (q === 'taman') return pemain.kaki > .05 && dunia.kisiL.get(Math.floor(x) + ',' + Math.floor(y))?.length ? 'batu' : 'rumput'; if (q === 'dalam') return 'rumput'; if (q === 'tamu' || q === 'kedua') return 'tatami'; if (q === 'mandi' || (q === 'genkan' && y < 1.55)) return 'batu'; return 'kayu'; }

// ---------------------------------------------------------------- koi & cermin
function siapkanKoi(k, o) { o.castShadow = false; const i = koi.length; k.g.add(o); k.f = i * 1.7; k.rad = [1.25 + (i % 3) * .42, .72 + (i % 4) * .17]; k.v = .16 + .03 * (i % 3); if (!k.o) { const c = o.geometry.boundingBox.getCenter(new THREE.Vector3()); k.c = c; k.o = o; const b0 = data.dunia; const a = (i - 1) * 50 * Math.PI / 180; o.geometry.translate(-c.x, 0, -c.z); o.geometry.rotateY(-a); }
  o.material.onBeforeCompile = (f => s => { f(s); s.uniforms.uTime = U.uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <project_vertex>', `transformed.z += sin( uTime * 5.2 + position.x * 9. + ${k.f.toFixed(1)} ) * .022 * smoothstep( .12, -.28, position.x );\n#include <project_vertex>`); })(o.material.onBeforeCompile); o.material.customProgramCacheKey = () => 'koi' + k.f; }
function gerakKoi(t) { for (const k of koi) { const a = t * k.v + k.f * 2, x = 13.7 + Math.cos(a) * k.rad[0] + Math.sin(a * 2.3 + k.f) * .22, y = -7.35 + Math.sin(a) * k.rad[1] + Math.cos(a * 1.7) * .12, e = .02, x2 = 13.7 + Math.cos(a + e) * k.rad[0] + Math.sin((a + e) * 2.3 + k.f) * .22, y2 = -7.35 + Math.sin(a + e) * k.rad[1] + Math.cos((a + e) * 1.7) * .12; k.g.position.set(x, -.02 - .05 * Math.sin(t * .3 + k.f), -y); k.g.rotation.y = Math.atan2(y2 - y, x2 - x); } }
function buatCermin() { return new THREE.ShaderMaterial({ uniforms: { t: { value: null }, M: { value: new THREE.Matrix4() }, on: { value: 0 } }, vertexShader: 'uniform mat4 M; varying vec4 p; void main(){ vec4 w = modelMatrix * vec4( position, 1. ); p = M * w; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: 'uniform sampler2D t; uniform float on; varying vec4 p; void main(){ gl_FragColor = vec4( on > .5 ? textureLod( t, p.xy / p.w, 0. ).rgb * .9 : vec3( .05 ), 1. ); }' }); }

// ---------------------------------------------------------------- mutu & ukuran
function terapkanMutu(m) { S.mutu = m; const q = MUTU[m]; S.dpr = Math.min(devicePixelRatio || 1, q.dpr); S.skala = 1; if (sun.shadow.mapSize.x !== q.bayang) { sun.shadow.mapSize.set(q.bayang, q.bayang); sun.shadow.map?.dispose(); sun.shadow.map = null; } r.shadowMap.needsUpdate = true; ui.mutu(m); ukur(); }
function ukur() { const w = innerWidth, h = innerHeight; kam.aspect = w / h; kam.fov = w / h < 1 ? 78 : 66; kam.updateProjectionMatrix(); r.setPixelRatio(S.dpr * S.skala); r.setSize(w, h, false); const s = r.getDrawingBufferSize(new THREE.Vector2()); pasca?.ukuran(s.x, s.y, MUTU[S.mutu].sampel); pantul?.ukuran(s.x, s.y); }
let fps = 60, tHitung = 0; function jagaKecepatan(dt) { fps += (1 / Math.max(dt, .001) - fps) * .04; if ((tHitung += dt) < 2.5) return; tHitung = 0; const s = S.skala; if (fps < 34 && s > .55) S.skala = Math.max(.55, s - .12); else if (fps > 57 && s < 1) S.skala = Math.min(1, s + .06); if (s !== S.skala) ukur(); }

// ---------------------------------------------------------------- satu bingkai
function simulasi(dt) {
  S.waktu += dt; U.uTime.value = S.waktu; r.info.reset(); if (S.malam !== S.tujuMalam) { const v = dt / 2.2; S.malam = S.malam < S.tujuMalam ? Math.min(S.tujuMalam, S.malam + v) : Math.max(S.tujuMalam, S.malam - v); setelWaktu(S.malam * S.malam * (3 - 2 * S.malam)); tukarProbe(); }
  aturPintu(dt); if (S.atap !== S.tujuAtap) { S.atap += Math.sign(S.tujuAtap - S.atap) * Math.min(dt / 1.3, Math.abs(S.tujuAtap - S.atap)); aturAtap(); }
  if (S.mode === 'jalan') { pemain.langkahkan(dt); if (S.tur) S.tur.maju(dt); } else if (S.mode !== 'uji') { gerakOrbit(dt); if (!S.terbang) orbit.update(); } if (!S.mulai && S.mode === 'jalan') { kam.rotation.y += .055 * Math.sin(S.waktu * .13); kam.rotation.x += .018 * Math.sin(S.waktu * .09); kam.position.y += .10; } kam.updateMatrixWorld(); gerakKoi(S.waktu);
}
function gambar(dt) {
  simulasi(dt);
  const x = kam.position.x, y = -kam.position.z, q = S.mode === 'jalan' || S.mode === 'uji' ? cariRuang(x, y) : null, dalam = !!q && !['taman', 'engawa'].includes(q.id); rumput.grup.userData.perbarui(kam.position, MUTU[S.mutu].rumput); rumput.grup.userData.uni.uOrang.value.set(S.mode === 'jalan' ? pemain.x : 0, S.mode === 'jalan' ? pemain.kaki : -99, -pemain.y);
  if (kucing) { const s = 1 + .016 * Math.sin(S.waktu * 1.7); kucing.scale.y = s; kucing.position.y = .451 * (1 - s); }
  uap.visible = !!q && ['mandi', 'cuci'].includes(q.id);
  // kaca memantulkan ruangan tempat kita berdiri
  if (probes.luar) { const p = probes[q ? RUANG_PROBE[q.id] : 'luar'] ?? probes.luar, c = p[S.probeWaktu]?.cube; for (const k of kaca) k.uniforms.tEnv.value = c; }
  // satu pantulan planar per bingkai: cermin > lantai > kolam
  let p = ''; U.uPantulOn.value = 0; U.tPantul.value = null; if (air.air) for (const a of air.air) a.mt.uniforms.uAirOn.value = 0; if (cermin) cermin.material.uniforms.on.value = 0;
  if (MUTU[S.mutu].pantul && r.shadowMap && q) {
    const sem = [rumput.grup, penanda, ...lantai, ...(cermin ? [cermin] : []), ...grup.taman.children.filter(o => o.userData.mat === 'air')]; const up = new THREE.Vector3(0, 1, 0);
    const skala = q.id === 'cuci' ? 1 : .5; if (pantul.skala !== skala) { pantul.skala = skala; pantul.ukuran(pasca.w, pasca.h); }
    if (q.id === 'cuci' && cermin && pantul.render(scene, kam, new THREE.Vector3(14.345, 1.9, -7.37), new THREE.Vector3(1, 0, 0), [cermin, rumput.grup, penanda])) { p = 'cermin'; const u = cermin.material.uniforms; u.t.value = pantul.rt.texture; u.M.value.copy(pantul.M); u.on.value = 1; }
    else if (dalam && !['dalam', 'mandi', 'tamu', 'kedua'].includes(q.id) || q.id === 'tamu' && pemain.x > 4.2) { if (pantul.render(scene, kam, new THREE.Vector3(0, F + .0015, 0), up, sem)) { p = 'lantai'; U.tPantul.value = pantul.rt.texture; U.uPantulM.value.copy(pantul.M); U.uPantulOn.value = 1; } }
    else if (!dalam && Math.hypot(x - 13.7, y + 7.3) < 17) { if (pantul.render(scene, kam, new THREE.Vector3(0, -.13, 0), up, sem)) { p = 'kolam'; U.tPantul.value = pantul.rt.texture; for (const a of air.air) { a.mt.uniforms.uAirOn.value = 1; a.mt.uniforms.uAirM.value.copy(pantul.M); } } }
  }
  S.pantulan = p; if (penanda.visible) { const s = 1 + .12 * Math.sin(S.waktu * 5); penanda.scale.set(s, 1, s); if (!pemain.jalur) penanda.visible = false; }
  const u = pasca.mAkhir.uniforms; u.uMix.value = S.malam; const g = S.malam; u.uKunci.value = dalam ? .50 - .19 * g : .47 - .22 * g; u.uMaks.value = dalam ? 18 : 2.2 + 5.4 * g; pasca.kuatBloom = .018 + .020 * g; pasca.render(scene, kam, dt, S.waktu);
  if (S.mulai && S.mode === 'jalan') { ui.posisi(pemain.x, pemain.y, pemain.yaw, q); suara.perbarui(S.waktu, dt, { dalam, kolam: Math.hypot(x - 13.7, y + 7.3), malam: S.malam }); if ((S.cek = (S.cek ?? 0) + dt) > .12) { S.cek = 0; const k = pemain.terkunci || !HP ? pintuDiArah(pemain.terkunci ? 0 : S.mx ?? 0, pemain.terkunci ? 0 : S.my ?? 0) : -1; if (k !== dekatPintu) { dekatPintu = k; ui.petunjuk(k >= 0 && !S.tur ? `${pemain.terkunci ? 'Klik atau E' : 'Klik'} untuk ${dunia.pintu[k].tuju ? 'tutup' : 'buka'} ${dunia.pintu[k].label.toLowerCase()}` : ''); } kanvas.style.cursor = pemain.terkunci ? 'none' : k >= 0 ? 'pointer' : 'grab'; } }
  else if (S.mode !== 'jalan') ui.label(kam, S.mode === 'atap');
}
let tl = 0; function putar(t) { const dt = Math.min(.05, (t - tl) / 1000 || .016); tl = t; if (document.hidden) return; gambar(dt); jagaKecepatan(dt); }

// ---------------------------------------------------------------- mode pandang
function aturAtap() { const a = S.atap, e = a * a * (3 - 2 * a); grup.atap.position.y = e * 7.5; grup.atap.visible = a < .995; U.uTerang.value = 1 + 3.2 * e; klip.constant = 7.2 - (7.2 - 2.93) * Math.min(1, e * 1.05); const perlu = a > 0; if (perlu !== S.klipOn) { S.klipOn = perlu; r.localClippingEnabled = perlu; for (const m of S.klipMat) { m.clippingPlanes = perlu ? [klip] : null; m.needsUpdate = true; } } r.shadowMap.needsUpdate = true; }
const PANDANG = { luar: { p: [13.2, 8.2, 24.5], t: [9.3, 1.3, .6] }, atap: { p: [9.3, 19.5, 11.5], t: [9.3, .3, -4.0] } };
function modeKe(m) { if (m === S.mode) m = 'jalan'; hentikanTur(); const dari = S.mode; S.mode = m; S.tujuAtap = m === 'atap' ? 1 : 0; document.exitPointerLock?.(); ui.mode(m); pasca.baru = false; if (m === 'jalan') { orbit.enabled = false; pemain.aktif = S.mulai; kam.near = .05; kam.updateProjectionMatrix(); pemain.taruh(pemain.x, pemain.y); ui.label(null); }
  else { pemain.aktif = false; const q = PANDANG[m]; S.terbang = { t: 0, p0: kam.position.clone(), q0: dari === 'jalan' ? kam.position.clone().add(new THREE.Vector3(0, 0, -4).applyQuaternion(kam.quaternion)) : orbit.target.clone(), p1: new THREE.Vector3(...q.p), q1: new THREE.Vector3(...q.t) }; if (kam.aspect < 1) S.terbang.p1.sub(S.terbang.q1).multiplyScalar(1.55).add(S.terbang.q1); orbit.enabled = false; kam.near = .2; kam.updateProjectionMatrix(); } }
function gerakOrbit(dt) { const T = S.terbang; if (!T) return; T.t = Math.min(1, T.t + dt / 1.9); const e = T.t < .5 ? 4 * T.t ** 3 : 1 - (-2 * T.t + 2) ** 3 / 2; kam.position.lerpVectors(T.p0, T.p1, e); kam.position.y += Math.sin(e * Math.PI) * 2.5; orbit.target.lerpVectors(T.q0, T.q1, e); kam.lookAt(orbit.target); if (T.t >= 1) { S.terbang = null; orbit.enabled = true; } }
function keRuang(id) { const q = RUANG.find(z => z.id === id); if (!q) return; hentikanTur(); ui.tirai(() => { if (S.mode !== 'jalan') modeKe('jalan'); S.atap = S.tujuAtap = 0; aturAtap(); pemain.taruh(...q.t); pasca.baru = true; }); }
function masuk(langsung) { S.mulai = true; pemain.aktif = true; ui.masuk(); if (!HP && !langsung && !UJI) pemain.kunci(); }

// ---------------------------------------------------------------- tur otomatis
function mulaiTur() {
  if (S.mode !== 'jalan') modeKe('jalan'); let i = 0, tahap = 'jalan', k = 0, tm = 0; const T = { berhenti: false, maju(dt) { if (tahap !== 'lihat') return; const s = TUR[i], l = s.lihat[k]; pemain.sasaran = [l[0] * Math.PI / 180, l[1] * Math.PI / 180]; tm += dt; if (tm > l[2]) { tm = 0; if (++k >= s.lihat.length) { pemain.sasaran = null; i++; jalan(); } } } };
  const jalan = () => { if (S.tur !== T) return; if (i >= TUR.length) { hentikanTur(); return; } tahap = 'jalan'; const s = TUR[i]; if (!pemain.pergi(s.x, s.y, () => { if (S.tur !== T) return; tahap = 'lihat'; k = 0; tm = 0; ui.keterangan(RUANG.find(q => q.id === s.r)); }, 1.45)) { i++; jalan(); } }; S.tur = T; ui.tur(true); jalan(); }
function hentikanTur() { if (!S.tur) return; S.tur = null; pemain.jalur = null; pemain.sasaran = null; ui.tur(false); ui.keterangan(null); }

function pasangUI() {
  ui.pasang({ masuk: () => masuk(false), denah: () => {}, ke: keRuang, tur: () => S.tur ? hentikanTur() : mulaiTur(), luar: () => modeKe('luar'), atap: () => modeKe('atap'), malam: () => { S.tujuMalam = S.tujuMalam ? 0 : 1; ui.malam(!!S.tujuMalam); }, suara: v => { suara.setel(v); simpan('suara', v ? 1 : 0); }, mutu: () => { const L = ['tinggi', 'sedang', 'ringan'], m = L[(L.indexOf(S.mutu) + 1) % 3]; simpan('mutu', m); terapkanMutu(m); }, joy: (x, y) => { pemain.joy.x = x; pemain.joy.y = y; if (S.tur && Math.hypot(x, y) > .1) hentikanTur(); }, kunci: () => { if (!HP) pemain.kunci(); } });
  kanvas.addEventListener('dblclick', () => { if (S.mulai && S.mode === 'jalan' && !HP && !pemain.terkunci && !S.tur) pemain.kunci(); });
  addEventListener('pointermove', e => { S.mx = e.clientX / innerWidth * 2 - 1; S.my = 1 - e.clientY / innerHeight * 2; });
  addEventListener('keydown', e => { if (!S.mulai || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return; if (S.tur && ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) hentikanTur(); if (e.code === 'KeyE' && S.mode === 'jalan') { const k = pintuDiArah(pemain.terkunci ? 0 : S.mx ?? 0, pemain.terkunci ? 0 : S.my ?? 0); if (k >= 0) bukaPintu(k); } const a = { KeyM: 'denah', KeyT: 'tur', KeyO: 'luar', KeyR: 'atap', KeyN: 'malam' }[e.code]; if (a) ui.tekan(a); });
}
const api = { S, U, get kam() { return kam; }, get pemain() { return pemain; }, get dunia() { return dunia; }, r, scene, grup, get pasca() { return pasca; }, RUANG, TUR, simulasi, gambar, ukur, terapkanMutu, bukaPintu, modeKe, get rumput() { return rumput; }, get probes() { return probes; },
  foto(o) { if (o.malam !== undefined) { S.malam = S.tujuMalam = o.malam; setelWaktu(o.malam); tukarProbe(true); } if (o.atap !== undefined) { S.atap = S.tujuAtap = o.atap; aturAtap(); } for (const [k, v] of Object.entries(o.pintu ?? {})) { dunia.pintu[k].t = dunia.pintu[k].tuju = v; } aturPintu(0); r.shadowMap.needsUpdate = true; if (o.kam) { S.mode = 'uji'; kam.position.set(o.kam[0], o.kam[2], -o.kam[1]); kam.lookAt(o.lihat[0], o.lihat[2], -o.lihat[1]); if (o.fov) { kam.fov = o.fov; kam.updateProjectionMatrix(); } } else if (o.ruang) { S.mode = 'jalan'; const q = RUANG.find(z => z.id === o.ruang); pemain.taruh(...(o.t ?? q.t)); } pasca.baru = true; if (o.waktu) S.waktu = o.waktu; gambar(.016); return { x: pemain.x, y: pemain.y, z: pemain.kaki, info: { ...r.info.render }, pantul: S.pantulan }; } };
mulai().catch(e => { console.error(e); ui.gagal(e.message); });
