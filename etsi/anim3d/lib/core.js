// Outils communs du moteur 3D : matériaux toon, géométries, textures dessinées, bruit, easing.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export { THREE, RoundedBoxGeometry };
import { paintify } from './post.js';
/** Rendu « pro » (encre, flou, étalonnage, peinture) actif sauf SPEC.post === false. */
export const POST_ON = () => (window.SPEC || {}).post !== false && window.POST !== false;
const PAINT = POST_ON;

// Textes dessinés dans la langue de la vidéo (SPEC.lang ; ancien SPEC sans lang = français)
export const tr = (fr, en) => ((window.SPEC || {}).lang === 'en' ? en : fr);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const easeBack = (t) => { t = clamp(t); const c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
export function noise(t, s) { return Math.sin(t * 1.7 + s) * 0.5 + Math.sin(t * 2.9 + s * 2.3) * 0.3 + Math.sin(t * 5.3 + s * 0.7) * 0.2; }
export function hash(str) { let h = 7; for (const c of String(str)) h = (h * 31 + c.charCodeAt(0)) % 100003; return h; }
export function rnd(seed) { let s = Math.abs(Math.floor(seed * 9973)) % 233280 + 1; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }

// Dégradé toon à 3 tons (ombre / mi-teinte / lumière)
const grad = new THREE.DataTexture(new Uint8Array([95, 95, 95, 255, 175, 175, 175, 255, 255, 255, 255, 255]), 3, 1);
grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;

export const OUTLINE_SET = [0.12, 0.08, 0.25];
export const OUTLINE_CHAR = [0.23, 0.17, 0.85];   // contour bleu-violet des personnages (comme la référence)

const matCache = new Map();
/** Matériau toon. opts : {ot (épaisseur contour), oc (couleur contour), ov (contour visible), map, emissive…} */
export function toon(color, opts = {}) {
  const { ot, oc, ov, cache = true, nopaint, ...rest } = opts;
  const key = cache && !rest.map ? `${color}|${ot}|${oc}|${ov}|${nopaint}|${JSON.stringify(rest)}` : null;
  if (key && matCache.has(key)) return matCache.get(key);
  const m = new THREE.MeshToonMaterial({ color, gradientMap: grad, ...rest });
  if (!nopaint && !rest.map && PAINT()) paintify(m);   // surfaces du décor « peintes » (03/12)
  m.userData.outlineParameters = { thickness: ot ?? 0.004, color: oc ?? OUTLINE_SET, visible: ov ?? true };
  if (key) matCache.set(key, m);
  return m;
}
export const charMat = (color, extra = {}) => toon(color, { ot: 0.011, oc: OUTLINE_CHAR, nopaint: true, ...extra });
export function basic(color, opts = {}) {
  const m = new THREE.MeshBasicMaterial({ color, ...opts });
  m.userData.outlineParameters = { visible: false }; return m;
}
export function glow(color, opts = {}) { return basic(color, { toneMapped: false, ...opts }); }

/** Ajoute un mesh. pos/rot/scl : tableaux [x,y,z]. */
export function mesh(geo, mat, parent, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1]) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...pos); m.rotation.set(...rot);
  if (typeof scl === 'number') m.scale.setScalar(scl); else m.scale.set(...scl);
  if (parent) parent.add(m); return m;
}
export const box = (w, h, d, r = 0) => r > 0 ? new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
export const cyl = (r1, r2, h, n = 20) => new THREE.CylinderGeometry(r1, r2, h, n);
export const sph = (r, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b);
export const cap = (r, l, a = 6, b = 14) => new THREE.CapsuleGeometry(r, l, a, b);

/** Texture dessinée sur un canvas 2D. draw(g, w, h). */
export function canvasTex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); if (draw) draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  t.userData = { c, g }; return t;
}
/** Panneau plat avec texte (affiche, écran, étiquette). */
export function textPanel(parent, text, w, h, { bg = '#f4efe2', fg = '#222', font = 'bold', size = 0.5, pos, rot, glowing = false } = {}) {
  const px = 256, cw = Math.round(px * w / Math.max(w, h) * 2), ch = Math.round(px * h / Math.max(w, h) * 2);
  const tex = canvasTex(cw, ch, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, cw, ch);
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    const lines = String(text).split('/').map(s => s.trim());
    let fs = Math.min(ch / (lines.length + 0.6), cw / Math.max(...lines.map(l => l.length || 1)) * 1.7) * size * 1.6;
    g.font = `${font} ${fs}px Montserrat, DejaVu Sans, sans-serif`;
    while (fs > 6 && Math.max(...lines.map(l => g.measureText(l).width)) > cw * 0.9) { fs *= 0.92; g.font = `${font} ${fs}px Montserrat, DejaVu Sans, sans-serif`; }   // le texte tient toujours en largeur
    lines.forEach((l, i) => g.fillText(l, cw / 2, ch / 2 + (i - (lines.length - 1) / 2) * fs * 1.15));
  });
  const mat = glowing ? glow('#ffffff', { map: tex }) : toon('#ffffff', { map: tex, cache: false, ov: false });
  return mesh(new THREE.PlaneGeometry(w, h), mat, parent, pos, rot);
}
/** Texture de bois / carrelage / moquette etc. */
export function patternTex(kind, c1, c2, rep = [4, 4]) {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = c1; g.fillRect(0, 0, w, h); g.fillStyle = c2; g.strokeStyle = c2;
    if (kind === 'checker') { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) if ((i + j) % 2) g.fillRect(i * 32, j * 32, 32, 32); }
    else if (kind === 'planks') { g.lineWidth = 4; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } for (let i = 0; i < 4; i++) { const x = (i * 97) % w; g.beginPath(); g.moveTo(x, i * 64); g.lineTo(x, i * 64 + 64); g.stroke(); } }
    else if (kind === 'tiles') { g.lineWidth = 5; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); } }
    else if (kind === 'stripes') { for (let i = 0; i < 8; i += 2) g.fillRect(i * 32, 0, 32, h); }
    else if (kind === 'brick') { g.lineWidth = 5; for (let j = 0; j < 8; j++) { g.beginPath(); g.moveTo(0, j * 32); g.lineTo(w, j * 32); g.stroke(); for (let i = 0; i < 4; i++) { const x = i * 64 + (j % 2) * 32; g.beginPath(); g.moveTo(x, j * 32); g.lineTo(x, j * 32 + 32); g.stroke(); } } }
    else if (kind === 'brushed') { for (let i = 0; i < 300; i++) { g.globalAlpha = Math.random() * 0.08; g.fillRect(0, Math.random() * h, w, 1); } g.globalAlpha = 1; }
    else if (kind === 'dots') { for (let i = 0; i < 60; i++) { g.beginPath(); g.arc((i * 53) % w, (i * 97) % h, 3, 0, 7); g.fill(); } }
  }, rep);
}
