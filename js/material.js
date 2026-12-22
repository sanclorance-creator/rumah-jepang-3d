// Material: standar PBR three.js + lightmap siang/malam berarah, pantulan lantai, probe ruangan, daun tembus cahaya.
import * as THREE from 'three';

export const U = {      // uniform bersama
  uMix: { value: 0 }, uTime: { value: 0 }, uAngin: { value: 1 }, tPantul: { value: null }, uPantulOn: { value: 0 }, uPantulM: { value: new THREE.Matrix4() }, uSun: { value: new THREE.Vector3() }, uSunI: { value: 1 }, uCakram: { value: 1 }, uTerang: { value: 1 },
};
const BELAKANG = new URLSearchParams(location.search).has('belakang') ? 'vec3( 40., 0., 40. )' : 'vec3( 0. )';
const PARS = /* glsl */`
uniform float uMix, uTerang; uniform vec2 uRef, uDasar; uniform float uOccMin;
#ifdef LM
  uniform sampler2D uLmA, uLmB, uDrA, uDrB; centroid varying vec2 vLm;      // centroid: tepi papan tipis tidak mengambil cahaya dari petak lain
#else
  uniform vec3 uAmbA, uAmbB;
#endif
#ifdef PANTUL
  uniform sampler2D tPantul; uniform float uPantulOn; varying vec4 vPan;
#endif
vec3 keDunia( vec3 n ) { return normalize( ( vec4( n, 0. ) * viewMatrix ).xyz ); }
`;
const MAPS = /* glsl */`
{
  vec3 nW = keDunia( geometryNormal );
  #ifdef LM
    vec3 E = mix( texture2D( uLmA, vLm ).rgb, texture2D( uLmB, vLm ).rgb, uMix );
    #ifdef DALAM
      E *= mix( uTerang, 1., uMix );
    #endif
    #ifdef ARAH
      vec3 R = mix( texture2D( uDrA, vLm ).xyz, texture2D( uDrB, vLm ).xyz, uMix ) * 2. - 1.;
      float Rl = min( 1., length( R ) ), k = ( 1. - Rl ) * 1.5; vec3 gW = keDunia( nonPerturbedNormal );
      float ff = max( 0., dot( nW, R ) + k ) / max( .08, dot( gW, R ) + k ); vec3 E0 = E; E *= clamp( ff, 0., 1.9 );
      float wS = smoothstep( .72, .97, Rl );
      if ( wS > .001 ) {
        vec3 lW = R / max( 1e-3, Rl ), lV = normalize( ( viewMatrix * vec4( lW, 0. ) ).xyz ); float nl = saturate( dot( geometryNormal, lV ) );
        PhysicalMaterial m2 = material; m2.roughness = clamp( max( material.roughness, .20 + .5 * ( 1. - wS ) ), 0., 1. );
        reflectedLight.indirectSpecular += E0 / max( .28, dot( gW, lW ) ) * nl * BRDF_GGX( lV, geometryViewDir, geometryNormal, m2 ) * wS * .75;
      }
    #endif
  #else
    vec3 E = mix( uAmbA, uAmbB, uMix ) * ( .72 + .38 * nW.y );
  #endif
  { float dasar = mix( uDasar.x, uDasar.y, uMix ) * ( .8 + .25 * nW.y + .12 * nW.x ); E = sqrt( E * E + dasar * dasar ); }      // isi lemari tertutup dan ranting di balik daun tetap samar terlihat
  irradiance += E;
  #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
    float lum = dot( E, vec3( .3, .55, .15 ) ), occ = clamp( lum / max( 1e-4, mix( uRef.x, uRef.y, uMix ) ), uOccMin, 1.35 );
    vec3 ibl = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * occ;
    #ifdef PANTUL
      if ( uPantulOn > .001 ) {
        vec2 suv = vPan.xy / vPan.w + nW.xz * .035; float dd = clamp( length( vViewPosition ) * .012, .004, .05 ); vec3 pr = vec3( 0. ); float ws = 0.;
        for ( int i = -3; i <= 3; i ++ ) { float w = exp( -float( i * i ) * .16 ); pr += textureLod( tPantul, suv + vec2( 0., float( i ) * dd * .9 ), PANTUL ).rgb * w; ws += w; }
        ibl = mix( ibl, pr / ws * .62, uPantulOn );
      }
    #endif
    radiance += ibl;
  #endif
}
`;
const tertutup = [];
/** Kamera pantulan berada di balik lantai/dinding, jadi di sana sisi belakang tidak digambar. */
export function hanyaSisiDepan(ya) { for (const m of tertutup) m.side = ya ? THREE.FrontSide : THREE.DoubleSide; }

/** def: baris dari dunia.json; opsi: { lm, cahaya, tekstur, env, ref:[siang,malam], occMin, amb } */
export function buatMaterial(nama, def, o) {
  const f = def.fac, kind = def.kind, daun = kind === 'daun';
  const m = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(f[0], f[1], f[2], THREE.LinearSRGBColorSpace), roughness: def.rough, metalness: def.metal, vertexColors: true, envMap: o.env, envMapIntensity: 1 });
  m.name = nama; if (def.tex) m.map = o.tekstur[def.tex]; if (def.nrm) { m.normalMap = o.tekstur[def.tex + '_n']; m.normalScale.set(def.ns, -def.ns); }
  if (daun) { m.alphaTest = .42; m.alphaToCoverage = true; m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide; }
  if (def.dbl) m.side = THREE.DoubleSide;
  const tutup = o.tutup && !daun && !def.dbl; if (tutup) { m.side = THREE.DoubleSide; tertutup.push(m); }      // sisi dalam papan digambar gelap, supaya sambungan setipis rambut tidak tembus cahaya
  if (kind === 'lampu') { m.emissive = new THREE.Color(def.emis); m.emissiveMap = m.map; m.emissiveIntensity = 0; }
  if (kind === 'washi') m.envMapIntensity = .15; if (daun) m.envMapIntensity = .3;
  const pantul = nama === 'kayu_lantai' && o.pantul, arah = !!def.nrm || def.rough < .55;
  const uni = { uMix: U.uMix, uTerang: U.uTerang, uRef: { value: new THREE.Vector2(...o.ref) }, uOccMin: { value: o.occMin }, uDasar: { value: new THREE.Vector2(...(o.lm === 0 ? o.ref.map(v => v * .075) : nama === 'kulit' ? [.30, .014] : [0, 0])) } };
  if (o.lm >= 0) { const c = o.cahaya[o.lm]; Object.assign(uni, { uLmA: { value: c[0].E }, uLmB: { value: c[1].E }, uDrA: { value: c[0].D }, uDrB: { value: c[1].D } }); }
  else Object.assign(uni, { uAmbA: { value: new THREE.Color().setRGB(...o.amb.slice(0, 3), THREE.LinearSRGBColorSpace) }, uAmbB: { value: new THREE.Color().setRGB(...o.amb.slice(3, 6), THREE.LinearSRGBColorSpace) } });
  if (pantul) Object.assign(uni, { tPantul: U.tPantul, uPantulOn: U.uPantulOn, uPantulM: U.uPantulM });
  if (daun) Object.assign(uni, { uTime: U.uTime, uAngin: U.uAngin });
  const dalam = !!o.dalam, tri = nama === 'batu'; m.userData.uni = uni;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uni); let v = s.vertexShader, g = s.fragmentShader; const D = (o.lm >= 0 ? '#define LM\n' : '') + (arah ? '#define ARAH\n' : '') + (pantul ? '#define PANTUL 2.6\n' : '') + (tri ? '#define TRIP\n' : '') + (o.lm === 0 ? '#define DALAM\n' : '');
    v = D + v.replace('#include <uv_pars_vertex>', `#include <uv_pars_vertex>\n#ifdef LM\nattribute vec2 aLm; centroid varying vec2 vLm;\n#endif\n#ifdef PANTUL\nuniform mat4 uPantulM; varying vec4 vPan;\n#endif\n#ifdef TRIP\nvarying vec3 vTp, vTn;\n#endif\n${daun ? 'uniform float uTime, uAngin;' : ''}`)
      .replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef LM\nvLm = aLm;\n#endif')
      .replace('#include <project_vertex>', (daun ? /* glsl */`{ vec3 q = position; float a = ${dalam ? '.12' : '1.'} * uAngin; float g = sin( q.x * .35 + q.z * .28 + uTime * .7 ) * .5 + .5; transformed += a * ( .012 + .022 * g ) * vec3( sin( uTime * 1.9 + q.x * 3.1 + q.y * 2.3 ), .6 * sin( uTime * 2.6 + q.z * 4. ), cos( uTime * 2.1 + q.z * 2.7 + q.y * 1.7 ) ); }\n` : '') + '#include <project_vertex>\n#ifdef PANTUL\nvPan = uPantulM * modelMatrix * vec4( transformed, 1. );\n#endif\n#ifdef TRIP\nvTp = ( modelMatrix * vec4( transformed, 1. ) ).xyz; vTn = mat3( modelMatrix ) * objectNormal;\n#endif');
    g = D + g.replace('#include <common>', '#include <common>\n' + PARS + (tri ? 'varying vec3 vTp, vTn;' : '')).replace('#include <lights_fragment_maps>', MAPS);
    if (tri) g = g.replace('#include <map_fragment>', `vec3 tw = pow( abs( normalize( vTn ) ), vec3( 5. ) ); tw /= tw.x + tw.y + tw.z; vec2 tx = vTp.zy / 1.2, ty = vTp.xz / 1.2, tz = vTp.xy / 1.2; diffuseColor *= texture2D( map, tx ) * tw.x + texture2D( map, ty ) * tw.y + texture2D( map, tz ) * tw.z;`)
      .replace('#include <normal_fragment_maps>', `{ vec3 a = texture2D( normalMap, tx ).xyz * 2. - 1., b = texture2D( normalMap, ty ).xyz * 2. - 1., c = texture2D( normalMap, tz ).xyz * 2. - 1.; vec3 gn = normalize( vTn ), nw = normalize( vec3( 0., a.y, a.x ) * tw.x + vec3( b.x, 0., b.y ) * tw.y + vec3( c.xy, 0. ) * tw.z + gn * 1.15 ); normal = normalize( ( viewMatrix * vec4( nw, 0. ) ).xyz ); }`);
    if (tutup) g = g.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif ( ! gl_FrontFacing ) { gl_FragColor = vec4( ' + BELAKANG + ', 1. ); return; }');
    if (daun) {
      g = g.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize( vNormal ); vec3 nonPerturbedNormal = normal;');
      g = g.replace('#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dotNL = saturate( dot( geometryNormal, directLight.direction ) * .6 + .4 ) * .85 + .75 * pow( saturate( dot( - geometryViewDir, directLight.direction ) * .5 + .5 ), 6. );').replace('vec3 specularBRDF = BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'vec3 specularBRDF = vec3( 0. );'));
    }
    s.vertexShader = v; s.fragmentShader = g;
  };
  m.customProgramCacheKey = () => [o.lm >= 0, arah, pantul, daun, dalam, tri, o.lm === 0, tutup].join();
  return m;
}

/** Kaca: hampir bening, pantulannya menguat di sudut landai. */
export function buatKaca() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { tEnv: { value: null }, uK: { value: 1 } },
    vertexShader: `varying vec3 vN, vW; void main(){ vec4 w = modelMatrix * vec4( position, 1. ); vW = w.xyz; vN = normalize( mat3( modelMatrix ) * normal ); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform samplerCube tEnv; uniform float uK; varying vec3 vN, vW; void main(){ vec3 V = normalize( cameraPosition - vW ), N = normalize( vN ); if ( dot( N, V ) < 0. ) N = -N; float F = .045 + .955 * pow( 1. - clamp( dot( N, V ), 0., 1. ), 5. ); F = 1. - ( 1. - F ) * ( 1. - F ); vec3 r = textureLod( tEnv, reflect( -V, N ), 0. ).rgb * uK; gl_FragColor = vec4( mix( vec3( .02, .03, .025 ), r, clamp( F * 1.15, 0., 1. ) ), clamp( F + .03, 0., 1. ) ); }` });
}

/** Air kolam & ofuro. */
export function buatAir(tek, o = {}) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, defines: o.planar ? { PLANAR: 1 } : {}, uniforms: { tEnv: { value: null }, tRiak: { value: tek.riak }, tPantul: U.tPantul, uAirOn: { value: 0 }, uAirM: { value: new THREE.Matrix4() }, uTime: U.uTime, uSun: U.uSun, uSunI: U.uSunI, uBadan: { value: new THREE.Color(o.warna ?? '#1d3a30') }, uE: { value: new THREE.Color(1, 1, 1) }, uDalam: { value: o.dalam ?? .62 }, uRiakK: { value: o.riak ?? .10 }, uSkala: { value: o.skala ?? .32 } },
    vertexShader: `varying vec3 vW; varying vec4 vP; uniform mat4 uAirM; void main(){ vec4 w = modelMatrix * vec4( position, 1. ); vW = w.xyz; vP = uAirM * w; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: /* glsl */`uniform samplerCube tEnv; uniform sampler2D tRiak, tPantul; uniform float uTime, uSunI, uDalam, uRiakK, uSkala, uAirOn; uniform vec3 uSun, uBadan, uE; varying vec3 vW; varying vec4 vP;
    void main(){ vec2 p = vW.xz * uSkala; vec3 a = texture2D( tRiak, p + uTime * vec2( .011, .007 ) ).xyz * 2. - 1., b = texture2D( tRiak, p * 2.3 - uTime * vec2( .009, .016 ) ).xyz * 2. - 1.; vec2 n = ( a.xy + b.xy * .7 ) * uRiakK; vec3 N = normalize( vec3( n.x, 1., n.y ) ), V = normalize( cameraPosition - vW );
      float F = .02 + .98 * pow( 1. - clamp( dot( N, V ), 0., 1. ), 5. ); vec3 rd = reflect( -V, N ); rd.y = abs( rd.y ); vec3 r = textureLod( tEnv, rd, 0. ).rgb;
      #ifdef PLANAR
        if ( uAirOn > .5 ) { vec2 s = vP.xy / vP.w + n * .22; r = textureLod( tPantul, s, 0. ).rgb; }
      #endif
      float g = pow( max( 0., dot( rd, uSun ) ), 900. ) * 26. * uSunI; vec3 body = uBadan * uE; float al = mix( uDalam, 1., clamp( F * 1.1, 0., 1. ) ); gl_FragColor = vec4( mix( body, r, F ) + g * vec3( 1., .85, .65 ), al ); }` });
}
