// Rumput: helai asli (instanced) yang ikut angin, menyibak saat dilewati, menerima bayangan & lightmap tanah.
import * as THREE from 'three';
import { U } from './material.js';

const acak = s => () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x6D2B79F5 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296);
export function buatRumput(dunia, cahaya, kepadatan = 330) {
  const { rumput: R, terrain: T } = dunia, SEL = 3; const grup = new THREE.Group(); grup.name = 'Rumput'; const rnd = acak(77);
  const tinggi = (x, y) => { const u = (x - T.x0) / T.st, v = (y - T.y0) / T.st, i = Math.min(T.nx - 2, Math.max(0, u | 0)), j = Math.min(T.ny - 2, Math.max(0, v | 0)), a = u - i, b = v - j, z = T.z, k = j * T.nx + i; return (z[k] * (1 - a) + z[k + 1] * a) * (1 - b) + (z[k + T.nx] * (1 - a) + z[k + T.nx + 1] * a) * b; };
  const padat = (x, y) => { const i = Math.round((x - R.x0) / R.d), j = Math.round((y - R.y0) / R.d); return i < 0 || j < 0 || i >= R.nx || j >= R.ny ? 0 : parseInt(R.m[j * R.nx + i], 16) / 15; };
  R.x0 = T.x0; R.y0 = T.y0;
  const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5; return s - Math.floor(s); }, ns = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b; };
  // helai: 4 ruas meruncing
  const dasar = new THREE.InstancedBufferGeometry(); const seg = 4, P = [], I = []; for (let i = 0; i < seg; i++) { const t = i / seg; P.push(-1, t, 0, 1, t, 0); } P.push(0, 1, 0); for (let i = 0; i < seg - 1; i++) { const k = i * 2; I.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } I.push((seg - 1) * 2, (seg - 1) * 2 + 1, seg * 2);
  const pos = new THREE.Float32BufferAttribute(P, 3);
  const [px, py, rot, , A, B] = [T.lm[0], T.lm[1], T.lm[2], 0, T.lm[3], T.lm[4]], [W, H] = dunia.atlas[1], lx = (T.nx - 1) * T.st, ly = (T.ny - 1) * T.st; const c1 = cahaya[1];
  const uni = { uTime: U.uTime, uMix: U.uMix, uAngin: U.uAngin, uOrang: { value: new THREE.Vector3(0, -99, 0) }, uLmA: { value: c1[0].E }, uLmB: { value: c1[1].E }, uLmO: { value: new THREE.Vector4((px + .5) / W, (py + .5) / H, 0, 0) }, uLmX: { value: rot ? new THREE.Vector4(0, (A - 1) / H, (B - 1) / W, 0) : new THREE.Vector4((A - 1) / W, 0, 0, (B - 1) / H) }, uKotak: { value: new THREE.Vector4(T.x0, T.y0, lx, ly) }, uLebar: { value: 1 } };
  const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); mat.name = 'rumput';
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, uni);
    s.vertexShader = s.vertexShader.replace('#include <common>', /* glsl */`#include <common>
      attribute vec3 aP; attribute vec4 aR; uniform float uTime, uAngin, uLebar; uniform vec3 uOrang; uniform sampler2D uLmA, uLmB; uniform float uMix; uniform vec4 uLmO, uLmX, uKotak; varying vec3 vE; varying float vT; varying vec3 vK;
      vec3 gN; vec3 gP;
      void helai(){ float t = position.y, a = aR.x, h = aR.y; vec2 sisi = vec2( cos( a ), sin( a ) ), muka = vec2( -sisi.y, sisi.x );
        float gst = sin( aP.x * .42 + aP.z * .31 - uTime * 1.25 ) * .5 + .5; gst *= gst; float w1 = sin( uTime * 2.3 + aP.x * 1.7 + aP.z * 1.1 + aR.w * 4. ), w2 = sin( uTime * 5.1 + aR.w * 30. ); vec2 ang = vec2( .85, -.45 ) * ( .10 + .42 * gst ) + vec2( w1, -w1 * .6 ) * .07 + w2 * .018; ang *= uAngin;
        vec2 dl = aP.xz - uOrang.xz; float dd = length( dl ), inj = smoothstep( .62, .12, dd ) * step( abs( aP.y - uOrang.y ), .5 ); vec2 bend = muka * aR.z + ang + dl / max( dd, .01 ) * inj * 1.5; float bl = length( bend ); float k = t * t;
        vec2 xz = bend * k * h; float y = h * t * ( 1. - .34 * min( 1.2, bl * bl ) * t ) * ( 1. - .35 * inj ); float dist = length( cameraPosition - aP ); float lb = ( .0030 + h * .0085 ) * ( 1. - t * t * .82 ) * uLebar * ( 1. + dist * .055 );
        gP = aP + vec3( xz.x + sisi.x * position.x * lb, y, xz.y + sisi.y * position.x * lb ); vec3 tg = normalize( vec3( bend.x * 2. * t * h, h, bend.y * 2. * t * h ) ); vec3 n = normalize( cross( tg, vec3( sisi.x, 0., sisi.y ) ) ); if ( n.y < 0. ) n = -n; n = normalize( n + vec3( sisi.x, 0., sisi.y ) * position.x * .5 ); gN = normalize( mix( n, vec3( 0., 1., 0. ), .55 ) ); }`)
      .replace('#include <beginnormal_vertex>', 'helai(); vec3 objectNormal = gN;').replace('#include <begin_vertex>', /* glsl */`vec3 transformed = gP; vT = position.y; vec2 q = ( vec2( aP.x, -aP.z ) - uKotak.xy ) / uKotak.zw; vec2 lu = uLmO.xy + vec2( uLmX.x * q.x + uLmX.z * q.y, uLmX.y * q.x + uLmX.w * q.y ); vE = mix( textureLod( uLmA, lu, 0. ).rgb, textureLod( uLmB, lu, 0. ).rgb, uMix );
        float v = aR.w; vec3 mud = vec3( .335, .455, .105 ), tua = vec3( .130, .245, .055 ), kr = vec3( .52, .47, .20 ); float zona = sin( aP.x * .7 + 1.3 ) * sin( aP.z * .55 ) * .5 + .5; vK = mix( tua, mud, clamp( v * .75 + zona * .35, 0., 1. ) ); vK = mix( vK, kr, step( .93, fract( v * 17.3 ) ) * .65 );`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vE; varying float vT; varying vec3 vK;').replace('#include <dithering_fragment>', 'gl_FragColor.a = 0.;').replace('#include <color_fragment>', 'diffuseColor.rgb = vK * mix( .62, 1.28, vT );')
      .replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize( vNormal ); vec3 nonPerturbedNormal = normal;')
      .replace('#include <lights_fragment_maps>', 'irradiance += vE * mix( .28, 1.12, smoothstep( 0., .75, vT ) );')
      .replace('#include <lights_lambert_pars_fragment>', THREE.ShaderChunk.lights_lambert_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dotNL = ( saturate( dot( geometryNormal, directLight.direction ) * .75 + .25 ) * .82 + 1.15 * vT * pow( saturate( dot( - geometryViewDir, directLight.direction ) * .5 + .5 ), 7. ) ) * mix( .35, 1.1, smoothstep( 0., .6, vT ) );'));
  };
  const sel = []; let total = 0;
  for (let cy = T.y0; cy < T.y0 + ly; cy += SEL) for (let cx = T.x0; cx < T.x0 + lx; cx += SEL) {
    const AP = [], AR = []; const n = kepadatan * SEL * SEL | 0; let zmin = 9, zmax = -9;
    for (let i = 0; i < n; i++) { const x = cx + rnd() * SEL, y = cy + rnd() * SEL, d = padat(x, y); if (rnd() > d) continue; const p = ns(x * .55, y * .55), p2 = ns(x * 1.9 + 9, y * 1.9), z = tinggi(x, y); let h = .055 + .085 * p + .05 * p2 * rnd() + .03 * rnd(); if (rnd() < .035) h *= 1.75; h *= .55 + .45 * d; AP.push(x, z - .008, -y); AR.push(rnd() * 6.283, h, .15 + rnd() * .55, rnd()); zmin = Math.min(zmin, z); zmax = Math.max(zmax, z); }
    const m = AP.length / 3; if (m < 6) continue; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', pos); g.setIndex(I); g.setAttribute('normal', pos); g.setAttribute('aP', new THREE.InstancedBufferAttribute(new Float32Array(AP), 3)); g.setAttribute('aR', new THREE.InstancedBufferAttribute(new Float32Array(AR), 4)); g.instanceCount = m;
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(cx + SEL / 2, (zmin + zmax) / 2, -(cy + SEL / 2)), SEL * .75 + .3); const o = new THREE.Mesh(g, mat); o.receiveShadow = true; o.matrixAutoUpdate = false; o.userData.n = m; grup.add(o); sel.push(o); total += m;
  }
  grup.userData = { uni, total, perbarui(kam, mutu) { for (const o of sel) { const c = o.geometry.boundingSphere.center, d = Math.max(0, Math.hypot(c.x - kam.x, c.z - kam.z) - 2.1 + Math.max(0, kam.y - 3) * .8); const f = d < 5 ? 1 : Math.max(.16, 1 - (d - 5) / 22); o.geometry.instanceCount = Math.max(4, o.userData.n * f * mutu | 0); } uni.uLebar.value = mutu < .7 ? 1.45 : 1; } };
  return { grup, tinggi };
}

/** Daun momiji gugur di rumput, batu, dan air. */
export function buatDaunGugur(tinggi, tek, amb) {
  const s = new THREE.Shape(), L = [[-118, .42], [-72, .74], [-34, .92], [0, 1], [34, .92], [72, .74], [118, .42]], p = (a, r) => [Math.sin(a * Math.PI / 180) * r, Math.cos(a * Math.PI / 180) * r]; s.moveTo(0, -.1);
  L.forEach(([a, r], i) => { s.lineTo(...p(a - 8, r * .55)); s.lineTo(...p(a, r)); s.lineTo(...p(a + 8, r * .55)); if (i < 6) s.lineTo(...p((a + L[i + 1][0]) / 2, .24)); }); s.lineTo(.02, -.1); s.lineTo(.015, -.5); s.lineTo(-.015, -.5);
  const g = new THREE.ShapeGeometry(s, 1).rotateX(-Math.PI / 2); const pos = g.attributes.position; for (let i = 0; i < pos.count; i++) pos.setY(i, .10 * (pos.getX(i) ** 2 + pos.getZ(i) ** 2)); g.computeVertexNormals();
  const N = 620, m = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, vertexColors: false, emissive: 0xffffff, emissiveIntensity: 0 }), N), r = acak(31), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color(); m.receiveShadow = true;
  const pusat = [[16.4, -8.1, 2.9], [16.4, -8.1, 2.0], [2.4, -11.8, 2.3], [7.4, 7.2, .9], [15.2, -7.6, 2.4]];
  for (let i = 0; i < N; i++) { const [cx, cy, R] = pusat[i % 5], a = r() * 6.283, d = R * Math.sqrt(r()) * 1.15, x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d; const kolam = Math.hypot((x - 13.7) / 3.3, (y + 7.3) / 2.05) < .95; let z = kolam ? -.122 : tinggi(x, y) + .012 + r() * .05; if (i % 5 === 3) z = .22 + r() * .03; e.set((r() - .5) * (kolam ? .1 : .7), r() * 6.28, (r() - .5) * (kolam ? .1 : .7)); q.setFromEuler(e); const k = .028 + r() * .022; M.compose(new THREE.Vector3(x, z, -y), q, new THREE.Vector3(k, k, k)); m.setMatrixAt(i, M); const t = r(); m.setColorAt(i, c.setRGB(.62 + .3 * t, .10 + .28 * t * t, .035 + .03 * t)); }
  m.material.onBeforeCompile = s2 => { s2.uniforms.uMix = U.uMix; s2.uniforms.uAA = { value: new THREE.Vector3(...amb.slice(0, 3)) }; s2.uniforms.uAB = { value: new THREE.Vector3(...amb.slice(3)) }; s2.fragmentShader = s2.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uMix; uniform vec3 uAA, uAB;').replace('#include <lights_fragment_maps>', 'irradiance += mix( uAA, uAB, uMix );'); };
  m.name = 'Daun gugur'; return m;
}

/** Daun momiji yang melayang jatuh pelan, dihitung seluruhnya di GPU. */
export function buatDaunMelayang(geo) {
  const N = 44, g = new THREE.InstancedBufferGeometry(); g.index = geo.index; g.attributes.position = geo.attributes.position; g.attributes.normal = geo.attributes.normal; const r = acak(9), A = new Float32Array(N * 4), pusat = [[16.4, -8.1, 2.6], [2.4, -11.8, 2.2], [7.3, 7.1, .8]]; for (let i = 0; i < N; i++) { const [x, y, R] = pusat[i % 11 === 0 ? 2 : i % 3 === 0 ? 1 : 0], a = r() * 6.283, d = R * Math.sqrt(r()); A.set([x + Math.cos(a) * d, -(y + Math.sin(a) * d), r(), i % 11 === 0 ? 2.6 : 3.9], i * 4); } g.setAttribute('a', new THREE.InstancedBufferAttribute(A, 4)); g.instanceCount = N;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTime: U.uTime, uMix: U.uMix }, vertexShader: `attribute vec4 a; uniform float uTime; varying float vl; varying float h; mat3 rx( float t ){ float c = cos( t ), s = sin( t ); return mat3( 1., 0., 0., 0., c, s, 0., -s, c ); } mat3 ry( float t ){ float c = cos( t ), s = sin( t ); return mat3( c, 0., -s, 0., 1., 0., s, 0., c ); }
    void main(){ float T = 9. + a.z * 7., f = fract( uTime / T + a.z * 7.31 ), t = uTime + a.z * 40.; vec3 c = vec3( a.x + sin( t * .8 ) * .35 + f * 1.1, a.w * ( 1. - f ) + .05, a.y + cos( t * .65 ) * .3 - f * .5 ); mat3 R = ry( t * 1.1 ) * rx( sin( t * 1.7 ) * 1.1 ); float s = .042 * smoothstep( 0., .04, f ) * smoothstep( 1., .97, f ); vec3 p = c + R * ( position * s ); vec3 n = R * vec3( 0., 1., 0. ); vl = abs( dot( n, normalize( vec3( -.45, .56, .7 ) ) ) ); h = a.z; gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. ); }`, fragmentShader: `uniform float uMix; varying float vl, h; void main(){ vec3 c = mix( vec3( .62, .07, .03 ), vec3( .85, .28, .05 ), h ); gl_FragColor = vec4( c * mix( .45 + 1.1 * vl, .05, uMix ), 1. ); }` })); m.frustumCulled = false; m.name = 'Daun melayang'; return m;
}
/** Uap tipis di atas ofuro. */
export function buatUap() {
  const g = new THREE.Group(); g.name = 'Uap'; const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uTime: U.uTime, uMix: U.uMix }, vertexShader: `uniform float uTime; varying vec2 u; varying float k, s; void main(){ vec3 o = ( modelMatrix * vec4( 0., 0., 0., 1. ) ).xyz; s = fract( o.x * 7.3 + o.z * 3.1 ); float f = fract( uTime * .055 + s ); k = sin( f * 3.1416 ); vec4 c = viewMatrix * vec4( o + vec3( sin( uTime * .3 + s * 20. ) * .08, f * .75, 0. ), 1. ); c.xy += position.xy * ( .35 + f * .55 ); u = uv; gl_Position = projectionMatrix * c; }`, fragmentShader: `uniform float uTime, uMix; varying vec2 u; varying float k, s; float h( vec2 p ){ return fract( sin( dot( p, vec2( 12.9, 78.2 ) ) ) * 43758.5 ); } float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f *= f * ( 3. - 2. * f ); return mix( mix( h( i ), h( i + vec2( 1, 0 ) ), f.x ), mix( h( i + vec2( 0, 1 ) ), h( i + 1. ), f.x ), f.y ); } void main(){ vec2 p = u * 2. - 1.; float a = smoothstep( 1., .1, length( p ) ) * ( .35 + .65 * n( u * 4. + vec2( s * 9., -uTime * .25 ) ) ) * k * .075; gl_FragColor = vec4( mix( vec3( .30 ), vec3( .42, .34, .25 ), uMix ), a ); }` });
  const q = new THREE.PlaneGeometry(1, 1); for (let i = 0; i < 9; i++) { const o = new THREE.Mesh(q, m); o.position.set(17.65 + (i % 3) * .32, 1.02, -(6.85 + (i / 3 | 0) * .62)); o.renderOrder = 6; o.frustumCulled = false; g.add(o); } return g;
}
