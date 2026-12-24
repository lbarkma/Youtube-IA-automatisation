// Rendu « réaliste » des décors (11/12, pour égaler la chaîne TOI) : modèles, textures PBR et ciels HDRI CC0 de
// Poly Haven (téléchargés par .github/workflows/polyhaven.yml, dossier etsi/anim3d/ph/ ignoré par git), matériaux PBR,
// lumière d'environnement HDRI, ombres douces. Les persos restent des cartes 2D dessinées (comme TOI).
// Usage : SPEC.real = true. Les décors *_real (sets_real.js) appellent model()/pbr()/sky() de ce module ; tout est
// préchargé par preloadReal() avant la 1re image (window.ready attend).
import { THREE } from './core.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

export const REAL = !!((typeof window !== "undefined" && window.SPEC) || {}).real;
const PH = '/etsi/anim3d/ph';
const gltfCache = new Map(), texCache = new Map(), hdrCache = new Map();
let INDEX = { models: [], textures: [], hdris: [] };

/** Précharge tout ce dont les décors des plans ont besoin (liste déclarée par chaque décor : NEEDS[set]). */
export async function preloadReal(spec, NEEDS) {
  try { INDEX = await (await fetch(PH + '/index.json')).json(); } catch (e) { console.warn('ph/index.json absent'); }
  const sets = [...new Set((spec.shots || []).map(s => s.bg))];
  const need = { models: new Set(), textures: new Set(), hdris: new Set() };
  for (const s of sets) { const n = NEEDS[s]; if (!n) continue;
    for (const k of ['models', 'textures']) (n[k] === 'ALL' ? INDEX[k] : (n[k] || [])).forEach(x => need[k].add(x));
    if (n.hdris) need.hdris.add(firstHdri(n.hdris)); }
  const loader = new GLTFLoader();
  await Promise.all([
    ...[...need.models].filter(m => INDEX.models.includes(m)).map(m => new Promise(res => loader.load(`${PH}/models/${m}/${m}.gltf`, g => { gltfCache.set(m, g.scene); res(); }, undefined, e => { console.warn('gltf', m, e); res(); }))),
    ...[...need.textures].filter(t => INDEX.textures.includes(t)).map(t => loadPBR(t)),
    ...[...need.hdris].filter(h => INDEX.hdris.includes(h)).map(h => new Promise(res => new RGBELoader().load(`${PH}/hdri/${h}.hdr`, tx => { tx.mapping = THREE.EquirectangularReflectionMapping; hdrCache.set(h, tx); res(); }, undefined, () => res()))),
  ]);
}
async function loadPBR(t) {
  const L = new THREE.TextureLoader(), set = {};
  const one = (name, srgb) => new Promise(res => {
    const ext = ['jpg', 'png']; let i = 0;
    const tryNext = () => { if (i >= ext.length) return res(null); L.load(`${PH}/textures/${t}/${name}.${ext[i++]}`, tx => { if (srgb) tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 8; res(tx); }, undefined, tryNext); };
    tryNext(); });
  [set.map, set.normalMap, set.roughnessMap] = await Promise.all([one('diff', true), one('nor', false), one('rough', false)]);
  texCache.set(t, set);
}
export const hasModel = (m) => gltfCache.has(m);
export const hasTex = (t) => texCache.has(t);

/** Copie d'un modèle Poly Haven (ombres portées/reçues), posée au sol. opts : { pos, rotY, scale, h (hauteur voulue en m) } */
export function model(parent, name, { pos = [0, 0, 0], rotY = 0, scale = 1, h, tint } = {}) {
  const src = gltfCache.get(name); if (!src) return null;
  const o = src.clone(true);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; m.userData.real = true; m.material.userData.outlineParameters = { visible: false };
    if (tint) { m.material = m.material.clone(); m.material.color.multiply(new THREE.Color(tint)); } } });
  if (h) { const b = new THREE.Box3().setFromObject(o); const s = h / Math.max(1e-3, b.max.y - b.min.y); scale *= s; }
  o.scale.setScalar(scale); o.rotation.y = rotY; o.position.set(...pos);
  parent.add(o); return o;
}

/** Matériau PBR d'une texture Poly Haven, répétée tous les `tile` mètres sur une surface de w x h m. */
export function pbr(name, w, h, { tile = 2, tint = '#ffffff', rough = 1, nor = 1 } = {}) {
  const s = texCache.get(name);
  if (!s || !s.map) return new THREE.MeshStandardMaterial({ color: tint, roughness: 0.85 });
  const rep = (tx) => { if (!tx) return null; const c = tx.clone(); c.needsUpdate = true; c.repeat.set(w / tile, h / tile); return c; };
  const m = new THREE.MeshStandardMaterial({ map: rep(s.map), normalMap: rep(s.normalMap), roughnessMap: rep(s.roughnessMap), color: tint, roughness: rough });
  m.normalScale.set(nor, nor); m.userData.outlineParameters = { visible: false };
  return m;
}
export const plain = (color, rough = 0.8, metal = 0) => { const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal }); m.userData.outlineParameters = { visible: false }; return m; };

/** Plan (mur, sol) avec ombres. */
export function plane(parent, w, h, mat, pos, rot = [0, 0, 0]) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(...pos); m.rotation.set(...rot);
  m.receiveShadow = true; m.userData.real = true; parent.add(m); return m;
}
export function boxR(parent, w, h, d, mat, pos, rot = [0, 0, 0]) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(...pos); m.rotation.set(...rot);
  m.castShadow = m.receiveShadow = true; m.userData.real = true; parent.add(m); return m;
}

/** Mur percé de fenêtres (trous rectangulaires) : [{x, y, w, h}] en coordonnées du mur (x depuis le centre, y depuis le sol). */
export function wallWithHoles(parent, w, h, mat, holes, pos, rotY = 0) {
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.closePath();
  for (const o of holes) { const p = new THREE.Path(); p.moveTo(o.x - o.w / 2, o.y); p.lineTo(o.x - o.w / 2, o.y + o.h); p.lineTo(o.x + o.w / 2, o.y + o.h); p.lineTo(o.x + o.w / 2, o.y); p.closePath(); s.holes.push(p); }
  const geo = new THREE.ShapeGeometry(s);
  // UV en mètres (pour la répétition de texture)
  const uv = geo.attributes.uv, P = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (P.getX(i) + w / 2) / w, P.getY(i) / h);
  const m = new THREE.Mesh(geo, mat); m.position.set(...pos); m.rotation.y = rotY; m.receiveShadow = true; m.castShadow = true; m.userData.real = true; parent.add(m); return m;
}

/** Ciel HDRI : fond + éclairage d'environnement. */
export function sky(scene, name, { background = true, envIntensity = 1, bgIntensity = 1, blur = 0 } = {}) {
  const tx = hdrCache.get(name) || [...hdrCache.values()][0]; if (!tx) return false;
  scene.environment = tx; if (background) { scene.background = tx; scene.backgroundIntensity = bgIntensity; scene.backgroundBlurriness = blur; }
  scene.environmentIntensity = envIntensity;
  return true;
}
export function firstHdri(pref) { for (const p of pref) if (INDEX.hdris.includes(p)) return p; const k = INDEX.hdris.find(h => pref.some(p => h.includes(p))); return k || INDEX.hdris[0]; }
export function firstTex(pref) { for (const p of pref) if (INDEX.textures.includes(p)) return p; for (const p of pref) { const k = INDEX.textures.find(t => t.includes(p)); if (k) return k; } return null; }
export const realIndex = () => INDEX;
