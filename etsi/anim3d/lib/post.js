// Post-traitement « dessin animé pro » (03/12), adapté du skill libre MIT de Mr omi (github.com/mromidev/claude-animated-shorts,
// vidéo « How to Make Viral Animated Shorts Using Claude ») : sa 1re version faisait « cheap », les 4 corrections qui ont
// changé le rendu sont ici, recalées sur NOTRE moteur (pièces de 3-8 m, persos 3D, rendu WebGL logiciel) :
//   1. ENCRE : vraies lignes noires calculées à l'écran (silhouettes + plis), presque noires sur le décor, prune sur les
//      persos, épaisseur qui diminue avec la distance. Remplace l'ancien OutlineEffect (contour fin bleu-violet).
//   2. FLOU D'OBJECTIF : arrière-plan flou sur les plans serrés (gros plan, plan taille, insert), mise au point sur les
//      yeux du perso principal ; plans larges nets.
//   3. ÉTALONNAGE : courbe douce sans noirs bouchés, ombres bleu-violet, hautes lumières chaudes, saturation des
//      tons moyens, léger vignettage (valeurs mesurées sur la référence, cf. references/reports/grade.md du skill).
//   4. PEINTURE : légère variation de teinte « peinte à la main » sur les surfaces du décor (plus de plastique uni).
// Ordre : scène (MSAA 4) -> normales + profondeur -> masque d'encre -> composition (encre puis flou puis étalonnage).
// Désactivable pour comparer : SPEC.post = false (ou window.POST = false).
import * as THREE from 'three';

const FS_VERT = /* glsl */`varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

// normales vues + drapeau perso (a = 1 décor, 0.5 personnage)
const NORMAL_VERT = /* glsl */`
#include <common>
varying vec3 vN; varying vec3 vV; varying vec2 vCut;
void main() {
  vCut = uv;
  #include <beginnormal_vertex>
  #include <defaultnormal_vertex>
  vN = transformedNormal;
  #include <begin_vertex>
  #include <project_vertex>
  vV = mvPosition.xyz;
}`;
const NORMAL_FRAG = /* glsl */`
uniform float isChar; uniform sampler2D tCut; uniform float cut;
varying vec3 vN; varying vec3 vV; varying vec2 vCut;
void main() {
  if (cut > 0.0 && texture2D(tCut, vCut).a < cut) discard;   // persos 2D : seule la silhouette dessinée compte
  vec3 n;
  if (dot(vN, vN) < 1e-8) n = normalize(cross(dFdx(vV), dFdy(vV)));
  else n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  gl_FragColor = vec4(n, isChar > 1.5 ? 0.3 : isChar > 0.5 ? 0.5 : 1.0);   // 1 décor, 0.5 perso 3D, 0.3 perso 2D
}`;

// masque d'encre (r = couverture, g = la ligne appartient à un perso)
const MASK_FRAG = /* glsl */`
#include <packing>
uniform sampler2D tNormal; uniform sampler2D tDepth;
uniform vec2 texel; uniform float cNear; uniform float cFar; uniform float p00; uniform float p11;
uniform float wNear; uniform float wFar; uniform float dNear; uniform float dFar; uniform float creaseScale;
uniform float depthLo; uniform float depthHi; uniform float cosLo; uniform float cosHi; uniform float concaveGain; uniform float pxScale;
varying vec2 vUv;
const vec2 STEP[4] = vec2[4](vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(1.0, 1.0), vec2(1.0, -1.0));
const float SLEN[4] = float[4](1.0, 1.0, 1.41421, 1.41421);
#define RMAX 5
float dist(vec2 uv) { return -perspectiveDepthToViewZ(textureLod(tDepth, uv, 0.0).x, cNear, cFar); }
vec3 viewPos(vec2 uv, float d) { vec2 n = uv * 2.0 - 1.0; return vec3(n.x * d / p00, n.y * d / p11, -d); }
float crease(vec3 n0, vec3 P0, float zc, vec2 uq, float zq) {
  vec4 nq = textureLod(tNormal, uq, 0.0);
  if (nq.a < 0.25 || abs(zq - zc) > zc * depthLo) return 0.0;
  float k = 1.0 - smoothstep(cosHi, cosLo, dot(n0, nq.xyz));
  if (dot(viewPos(uq, zq) - P0, n0) > 0.0) k *= concaveGain;
  return k;
}
void main() {
  vec4 nc = textureLod(tNormal, vUv, 0.0);
  if (nc.a < 0.25 || nc.a < 0.4) { gl_FragColor = vec4(0.0); return; }   // ciel, ou perso 2D (il a déjà son propre trait)
  float zc = dist(vUv);
  float t = clamp(log(zc / dNear) / log(dFar / dNear), 0.0, 1.0);
  float w = mix(wNear, wFar, t) * pxScale;
  float hc = 0.5 * w * creaseScale;
  float Wc = 1.0 / zc; vec3 n0 = nc.xyz; vec3 P0 = viewPos(vUv, zc);
  float eD = 0.0, eN = 0.0;
  for (int a = 0; a < 4; a++) {
    for (int r = 1; r <= RMAX; r++) {
      vec2 o = STEP[a] * texel * float(r);
      float d = (float(r) - 0.5) * SLEN[a];
      float cw = clamp(w + 0.5 - d, 0.0, 1.0);
      float ch = clamp(hc + 0.5 - d, 0.0, 1.0);
      if (cw <= 0.0 && ch <= 0.0) break;
      float z1 = dist(vUv - o), z2 = dist(vUv + o);
      float s = (1.0 / z1 + 1.0 / z2 - 2.0 * Wc) / Wc;
      eD = max(eD, smoothstep(depthLo, depthHi, -s) * cw);
      if (ch > 0.0) eN = max(eN, max(crease(n0, P0, zc, vUv - o, z1), crease(n0, P0, zc, vUv + o, z2)) * ch);
    }
  }
  gl_FragColor = vec4(max(eD, eN), nc.a < 0.75 ? 1.0 : 0.0, 0.0, 1.0);
}`;

// composition 1 : encre (espace affichage) -> inkRT
const INK_FRAG = /* glsl */`
uniform sampler2D tColor; uniform sampler2D tMask; uniform sampler2D tN; uniform vec2 texel;
uniform vec3 inkWorld; uniform vec3 inkChar; uniform float inkOn; uniform float toneOn; uniform float exposure;
varying vec2 vUv;
// ACES filmique (même ajustement que three.js) pour les décors réalistes (11/12)
vec3 RRTAndODTFit(vec3 v) { vec3 a = v * (v + 0.0245786) - 0.000090537; vec3 b = v * (0.983729 * v + 0.4329510) + 0.238081; return a / b; }
vec3 aces(vec3 color) {
  const mat3 IN = mat3(vec3(0.59719, 0.07600, 0.02840), vec3(0.35458, 0.90834, 0.13383), vec3(0.04823, 0.01566, 0.83777));
  const mat3 OUT = mat3(vec3(1.60475, -0.10208, -0.00327), vec3(-0.53108, 1.10813, -0.07276), vec3(-0.07367, -0.00605, 1.07602));
  color *= exposure / 0.6; color = IN * color; color = RRTAndODTFit(color); color = OUT * color; return clamp(color, 0.0, 1.0); }
vec3 enc(vec3 c) { c = clamp(c, 0.0, 1.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)); }
float m(float x, float y) { return texture2D(tMask, vUv + vec2(x, y) * texel).r; }
void main() {
  vec3 g0 = texture2D(tColor, vUv).rgb; float na = texture2D(tN, vUv).a; bool card = na > 0.25 && na < 0.75;   // les persos dessinés gardent leurs couleurs
  vec3 g = enc(toneOn > 0.5 && !card ? aces(g0) : g0);
  if (inkOn > 0.5) {
    float a = (4.0 * m(0.0, 0.0) + 2.0 * (m(1.0, 0.0) + m(-1.0, 0.0) + m(0.0, 1.0) + m(0.0, -1.0)) + m(1.0, 1.0) + m(-1.0, 1.0) + m(1.0, -1.0) + m(-1.0, -1.0)) / 16.0;
    float ch = max(texture2D(tMask, vUv).g, max(texture2D(tMask, vUv + vec2(texel.x, 0.0)).g, texture2D(tMask, vUv + vec2(0.0, texel.y)).g));
    g = mix(g, ch > 0.5 ? inkChar : inkWorld, a);
  }
  gl_FragColor = vec4(g, 1.0);
}`;

// composition 2 : flou d'objectif (porte sur l'image encrée) -> étalonnage -> écran
const COMP_FRAG = /* glsl */`
#include <packing>
uniform sampler2D tInk; uniform sampler2D tDepth; uniform sampler2D tN;
uniform vec2 texel; uniform float cNear; uniform float cFar;
uniform float focus; uniform float cInf; uniform float maxCoC; uniform float pxScale; uniform float fgChar;
uniform vec3 sat; uniform vec3 tintS; uniform vec3 tintH; uniform vec2 vig; uniform float lift; uniform float contrast; uniform float amount; uniform float gam; uniform float satMul; uniform vec2 lv; uniform float warm; uniform vec3 wb;
varying vec2 vUv;
#define GOLDEN 2.39996323
#define TAPS 28
float dist(vec2 uv) { return -perspectiveDepthToViewZ(textureLod(tDepth, uv, 0.0).x, cNear, cFar); }
bool isChar(vec2 uv) { float a = textureLod(tN, uv, 0.0).a; return a > 0.25 && a < 0.75; }
float coc(float d) { return clamp(cInf * pxScale * (1.0 - focus / max(d, 1e-3)), -maxCoC * pxScale, maxCoC * pxScale); }
void main() {
  vec3 c = texture2D(tInk, vUv).rgb;
  if (cInf > 0.25) {
    float d0 = dist(vUv); bool fg0 = fgChar > 0.5 && d0 < focus * 0.62; float R = (isChar(vUv) && !fg0) ? 0.0 : abs(coc(d0)) * (fg0 ? fgChar : 1.0);   // les personnages restent nets (Bryan 03/12), sauf en mode film un perso au PREMIER plan (amorce floue, comme TOI)
    if (R > 0.6) {
      vec3 acc = c; float ws = 1.0;
      for (int i = 0; i < TAPS; i++) {
        float rr = sqrt((float(i) + 0.5) / float(TAPS)) * R;
        float an = float(i) * GOLDEN;
        vec2 suv = vUv + vec2(cos(an), sin(an)) * rr * texel;
        if (isChar(suv) && !(fgChar > 0.5 && dist(suv) < focus * 0.62)) continue;   // le flou du fond ne bave pas sur les persos
        float ds = dist(suv); float rs = abs(coc(ds));
        if (ds > d0) rs = min(rs, R);
        float w = clamp(rs - rr + 0.5, 0.0, 1.0);
        acc += texture2D(tInk, suv).rgb * w; ws += w;
      }
      c = acc / ws;
    }
  }
  // étalonnage (affichage) : courbe douce relevée, saturation par zone, ombres froides / lumières chaudes, vignettage
  c = pow(max(c, vec3(0.0)), vec3(gam));   // 17/12 éclaircissement par plan (exposition auto, cible TOI) : tons moyens relevés, blancs gardés
  vec3 src = c;
  c = lift + (1.0 - lift) * c;
  c = mix(c, c * c * (3.0 - 2.0 * c), contrast);
  const vec3 W = vec3(0.2126, 0.7152, 0.0722);
  float y = dot(c, W);
  float wS = 1.0 - smoothstep(0.0, 0.55, y), wH = smoothstep(0.45, 1.0, y);
  float s = sat.y + (sat.x - sat.y) * wS + (sat.z - sat.y) * wH;
  c = vec3(y) + s * satMul * (c - vec3(y));   // 17/12 satMul : couleurs rendues après une forte exposition auto (murs carrelés délavés)
  bool chP = isChar(vUv);
  if (!chP) c += wS * tintS + wH * tintH;   // 17/12 la teinte d'ambiance du lieu colore le DÉCOR, jamais les persos (visages blancs comme TOI, pas cyan)
  vec2 p = vUv * 2.0 - 1.0;
  c *= 1.0 - vig.x * smoothstep(vig.y, 1.0, length(p) * 0.70710678);
  c = mix(src, c, amount);
  // 17/12 niveaux par plan (mesurés comme TOI : noirs vers 20/255, blancs à 254) : fini l'image laiteuse ; décor réchauffé (TOI R-B ≈ +35), jamais les persos
  if (!chP) c *= wb;   // balance des blancs du décor : blancs crème comme TOI (jamais bleutés/cyan) ; les persos gardent leurs vraies couleurs
  c = (c - vec3(lv.x)) / max(lv.y - lv.x, 0.2);
  if (warm > 0.0 && !chP) c *= vec3(1.0 + warm, 1.0 + 0.3 * warm, 1.0 - warm);
  gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

// flou (px à 1080 de large) selon le cadrage ; référence : gros plan 12-14, plan taille 10-12, larges nets
export const DOF = { wide: 0, medium: 18, over_shoulder: 18, closeup: 26, extreme: 30, insert: 24 };   // ×2 par rapport à sa ville : nos décors sont peu profonds

export function makePost(renderer, W, H) {
  const pxScale = Math.min(W, H) / 1080;
  const colorRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: +((window.SPEC || {}).post_msaa ?? 4) });
  const nRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter,
    depthTexture: new THREE.DepthTexture(W, H, THREE.UnsignedIntType) });
  const maskRT = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false });
  const texel = new THREE.Vector2(1 / W, 1 / H);
  const normalMat = new THREE.ShaderMaterial({ vertexShader: NORMAL_VERT, fragmentShader: NORMAL_FRAG, side: THREE.DoubleSide, uniforms: { isChar: { value: 0 }, tCut: { value: null }, cut: { value: 0 } } });
  normalMat.onBeforeRender = (_r, _s, _c, _g, obj) => {
    const m = Array.isArray(obj.material) ? obj.material[0] : obj.material, u = normalMat.uniforms;
    u.isChar.value = obj.userData.card ? 2 : obj.userData.char ? 1 : 0;
    const map = m && m.alphaTest > 0 ? m.map : null; u.tCut.value = map; u.cut.value = map ? m.alphaTest : 0;
    normalMat.uniformsNeedUpdate = true; };
  const fs = (frag, uniforms) => new THREE.ShaderMaterial({ vertexShader: FS_VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false });
  const deg = (a) => Math.cos(a * Math.PI / 180);
  const maskMat = fs(MASK_FRAG, {
    tNormal: { value: nRT.texture }, tDepth: { value: nRT.depthTexture }, texel: { value: texel },
    cNear: { value: 0.03 }, cFar: { value: 200 }, p00: { value: 1 }, p11: { value: 1 },
    // largeur des lignes en px à 1080 : 5,6 px à 1,5 m -> 3,2 px à 25 m (nos pièces sont 10 fois plus petites que sa ville)
    wNear: { value: 5.6 }, wFar: { value: 3.2 }, dNear: { value: 1.5 }, dFar: { value: 25 }, creaseScale: { value: 0.75 },
    depthLo: { value: 0.012 }, depthHi: { value: 0.035 }, cosLo: { value: deg(35) }, cosHi: { value: deg(50) }, concaveGain: { value: 0.6 }, pxScale: { value: pxScale },
  });
  const inkRT = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false });
  const inkMat = fs(INK_FRAG, { tColor: { value: colorRT.texture }, tMask: { value: maskRT.texture }, texel: { value: texel },
    inkWorld: { value: new THREE.Vector3(0.012, 0.012, 0.018) }, inkChar: { value: new THREE.Vector3(0.10, 0.06, 0.11) }, inkOn: { value: 1 }, toneOn: { value: 0 }, exposure: { value: 1 }, tN: { value: nRT.texture } });
  const compMat = fs(COMP_FRAG, {
    tInk: { value: inkRT.texture }, tDepth: { value: nRT.depthTexture }, tN: { value: nRT.texture }, texel: { value: texel },
    cNear: { value: 0.03 }, cFar: { value: 200 },
    focus: { value: 2 }, cInf: { value: 0 }, fgChar: { value: 0 }, maxCoC: { value: 26 }, pxScale: { value: pxScale },
    sat: { value: new THREE.Vector3(1.0, 1.16, 1.08) }, tintS: { value: new THREE.Vector3(-0.012, -0.008, 0.05) }, tintH: { value: new THREE.Vector3(0.022, 0.01, -0.018) },
    vig: { value: new THREE.Vector2(0.14, 0.42) }, lift: { value: 0.035 }, contrast: { value: 0.18 }, amount: { value: 1 }, gam: { value: 1 }, satMul: { value: 1 }, lv: { value: new THREE.Vector2(0, 1) }, warm: { value: 0 }, wb: { value: new THREE.Vector3(1, 1, 1) },
  });
  { const G = (window.SPEC || {}).grade;   // 12/12 étalonnage propre à une vidéo (TOI : plus chaud, un peu plus sombre)
    if (G) { const U = compMat.uniforms; for (const k of ['sat', 'tintS', 'tintH']) if (G[k]) U[k].value.set(...G[k]); for (const k of ['lift', 'contrast']) if (typeof G[k] === 'number') U[k].value = G[k];
      if (G.vig) U.vig.value.set(...G.vig); } }
  const fsScene = new THREE.Scene(), fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), maskMat); quad.frustumCulled = false; fsScene.add(quad);
  const hidden = [];

  function render(scene, camera, opt = {}) {
    // 1) image couleur (MSAA 4)
    renderer.setRenderTarget(colorRT); renderer.clear(); renderer.render(scene, camera);
    // 2) normales + profondeur, sans transparents ni particules (visage décalque, larmes, neige…)
    scene.traverse(o => {
      if (!o.visible) return;
      const m = o.material; const mm = Array.isArray(m) ? m[0] : m;
      if (!o.isMesh || (mm && (mm.transparent && (mm.opacity < 0.95 || mm.map)) ) || (mm && mm.depthWrite === false) || o.userData.noink) { if (o.isMesh || o.isPoints || o.isSprite || o.isLine) { o.visible = false; hidden.push(o); } }
    });
    const bg = scene.background, ov = scene.overrideMaterial, cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    scene.background = null; scene.overrideMaterial = normalMat; renderer.setClearColor(0x000000, 0);
    renderer.setRenderTarget(nRT); renderer.clear(); renderer.render(scene, camera);
    scene.background = bg; scene.overrideMaterial = ov; renderer.setClearColor(cc, ca);
    for (const o of hidden) o.visible = true; hidden.length = 0;
    // 3) masque d'encre
    const e = camera.projectionMatrix.elements;
    maskMat.uniforms.cNear.value = camera.near; maskMat.uniforms.cFar.value = camera.far; maskMat.uniforms.p00.value = e[0]; maskMat.uniforms.p11.value = e[5];
    quad.material = maskMat; renderer.setRenderTarget(maskRT); renderer.render(fsScene, fsCam);
    // 4) composition à l'écran
    const u = compMat.uniforms; u.cNear.value = camera.near; u.cFar.value = camera.far;
    inkMat.uniforms.inkOn.value = opt.ink === false ? 0 : 1; inkMat.uniforms.toneOn.value = opt.tone ? 1 : 0; inkMat.uniforms.exposure.value = opt.exposure ?? 1;
    quad.material = inkMat; renderer.setRenderTarget(inkRT); renderer.render(fsScene, fsCam);
    u.focus.value = opt.focus || 2; u.cInf.value = opt.cInf || 0; u.fgChar.value = opt.fgChar || 0; u.gam.value = opt.gamma || 1; u.satMul.value = opt.satMul || 1; u.lv.value.set(...(opt.levels || [0, 1])); u.warm.value = opt.warm || 0; u.wb.value.set(...(opt.wb || [1, 1, 1]));
    if (!u._base) u._base = { tintH: u.tintH.value.clone(), sat: u.sat.value.clone() };   // 13/12 étalonnage propre à un lieu (recette commune) : décalage de teinte / saturation
    u.tintH.value.copy(u._base.tintH); u.sat.value.copy(u._base.sat);
    if (opt.grade) { if (opt.grade.tintH) u.tintH.value.add(new THREE.Vector3(...opt.grade.tintH)); if (opt.grade.sat) u.sat.value.multiply(new THREE.Vector3(...opt.grade.sat)); }
    quad.material = compMat; renderer.setRenderTarget(null); renderer.render(fsScene, fsCam);
  }
  return { render, compMat, maskMat, inkMat };
}

/** Variation « peinte à la main » des surfaces du décor (bruit 3D en coordonnées monde, ±6 % + grain fin). */
export function paintify(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPaintPos;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n  vPaintPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vPaintPos;
float pHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float pNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(pHash(i), pHash(i + vec3(1,0,0)), f.x), mix(pHash(i + vec3(0,1,0)), pHash(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(pHash(i + vec3(0,0,1)), pHash(i + vec3(1,0,1)), f.x), mix(pHash(i + vec3(0,1,1)), pHash(i + vec3(1,1,1)), f.x), f.y), f.z); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
  { float pn = (pNoise(vPaintPos * 1.6) - 0.5) * 0.12 + (pNoise(vPaintPos * 9.0) - 0.5) * 0.05;
    diffuseColor.rgb *= 1.0 + pn; diffuseColor.rgb += vec3(-0.25, 0.0, 0.35) * pn * 0.25; }`);
  };
  mat.customProgramCacheKey = () => 'paint';
  return mat;
}
