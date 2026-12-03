// Personnages 2D dessinés posés dans le décor 3D (« cartes » tournées vers la caméra), comme les Shorts de Mr omi.
// Activé par SPEC.char_style = '2d'. Même interface que chars.js (root, head, arms[i].hand, scale) pour que director.js
// les place, les cadre et leur donne des objets sans rien changer d'autre. Le dessin est refait à chaque image
// (expression, clignement, marche, larmes…) avec toon2d.js, puis appliqué comme texture sur la carte.
import * as THREE from 'three';
import { Pen, bodyFront, INK, mix } from './toon2d.js';
import { ROLES } from './chars.js';

const SU = 0.00216;   // mètres par unité de dessin : 1000 unités = 2,16 m (semelles à y = 975)
const CARD = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();   // semelles à y = 0
const K = 1.0;        // résolution du dessin (600 × 1000 px)

// tenues : d'après ROLES (couleurs de la série), avec quelques détails dessinés en plus
const EXTRA = {
  ceo: { tie: '#a81e2e', shirt: '#f4f4f4', watch: true, slick: true },
  laid_off: { stubble: true, cardigan: true },
  lina: { bows: '#f2c12e', curls: true },
  assistant: { glasses: true, pearls: true, bun: true },
};
function outfitOf(role) {
  const R = ROLES[role] || ROLES.hero || {};
  const o = { jacket: R.color || '#3f6fb5', pants: R.pants || '#3b3f52', boots: R.shoes || '#4a3426', hat: 'hair', hair: R.hairColor || '#3a2416',
    skin: R.skinTone || '#f2caa8', build: R.kid ? 'kid' : 'adult' };
  if (R.girl && !R.kid) o.dress = null;
  return { o, x: EXTRA[role] || {}, R };
}

// action -> pose du dessin
function look(action, t, seed) {
  const a = action || 'idle', s = Math.sin(t * 2.1 + seed);
  const P = { mode: 'stand', expr: 'neutral', tilt: s * 0.8, headTilt: 0, look: 0, tears: 0, wave: undefined, phone: false };
  switch (a) {
    case 'talk': case 'sit_talk': P.expr = Math.sin(t * 15 + seed) > 0 ? 'talk' : 'neutral'; P.headTilt = Math.sin(t * 3) * 2; break;
    case 'walk': P.mode = 'stroll'; P.phase = (t * 1.7) % 1; break;
    case 'run': P.mode = 'march'; P.phase = (t * 2.6) % 1; P.expr = 'scared'; break;
    case 'cry': P.expr = Math.sin(t * 2.4 + seed) > 0.3 ? 'cry_open' : 'cry'; P.tears = 1; P.headTilt = -5 + Math.sin(t * 9) * 1.2; P.tilt = 2 + Math.sin(t * 9) * 0.8; break;
    case 'sad': P.expr = 'sad'; P.headTilt = 6; P.tilt = 2; break;
    case 'cower': case 'scared': P.expr = 'scared'; P.tilt = -4 + Math.sin(t * 22) * 0.6; P.headTilt = -3; break;
    case 'angry': P.expr = 'angry'; P.tilt = 3; P.headTilt = -2; break;
    case 'shock': case 'surprised': P.expr = 'shock'; P.tilt = -3; break;
    case 'tired': P.expr = 'tired'; P.headTilt = 7; P.tilt = 3; break;
    case 'think': P.expr = 'think'; P.look = 0.6; P.headTilt = 4; break;
    case 'phone': P.phone = true; P.wave = -0.35; P.expr = 'neutral'; P.look = 0.5; break;
    case 'happy': case 'laugh': P.expr = 'laugh'; break;
    case 'smile': P.expr = 'smile'; break;
    case 'wave': P.wave = 0.5 + 0.5 * Math.sin(t * 8); P.expr = 'grin'; break;
    default: break;
  }
  return P;
}
// clignement : toutes les 0,5-2,3 s, 4 images (mesures de la référence)
function blink(t, seed) {
  let tt = 0.3 + (seed % 7) * 0.13, k = 1;
  while (tt < t + 1) { const d = t - tt; if (d >= 0 && d < 0.13) return 1; tt += 0.5 + 1.8 * ((Math.sin(seed * 12.9 + k * 78.2) * 43758.5) % 1 + 1) % 1; k++; }
  return 0;
}

function drawExtras(o, x, P, t) {
  return {
    extra: (p, b) => {
      const { tcx, chin, u, HH } = b;
      if (x.shirt) {   // col de chemise blanche + cravate
        p.poly([[tcx - 13 * u, chin + 2 * u], [tcx + 13 * u, chin + 2 * u], [tcx, chin + 0.42 * HH]], x.shirt, 2.2 * u);
        p.poly([[tcx - 4 * u, chin + 5 * u], [tcx + 4 * u, chin + 5 * u], [tcx + 5 * u, chin + 0.36 * HH], [tcx, chin + 0.42 * HH], [tcx - 5 * u, chin + 0.36 * HH]], x.tie, 2 * u);
      }
      if (x.cardigan) for (let i = 0; i < 3; i++) p.dot(tcx + 9 * u, chin + 0.2 * HH + i * 0.16 * HH, 2.4 * u, '#d8d0c0');
      if (x.pearls) for (let i = 0; i < 9; i++) { const a = Math.PI * (0.15 + 0.7 * i / 8); p.dot(tcx + Math.cos(a) * 16 * u, chin + 3 * u + Math.sin(a) * 9 * u, 2.6 * u, '#fbf6ec'); }
    },
    extraHead: (p, b) => {
      const { hc, W, u, H, arms, facing } = b, fx = 300 + 7 * u * facing;
      if (x.stubble) for (let i = 0; i < 26; i++) { const a = Math.PI * (0.15 + 0.7 * ((i * 0.618) % 1)), r = 0.72 + 0.2 * ((i * 0.37) % 1); p.dot(fx + Math.cos(a) * H.a * r * 0.85, hc + Math.sin(a) * H.b * r * 0.95, 1.4 * u, mix(o.hair, INK, 0.3)); }
      if (x.bows) for (const s of [-1, 1]) { const bx = 300 + s * 0.86 * H.a, by = hc - 0.55 * H.b; p.poly([[bx, by], [bx - 14 * u, by - 10 * u], [bx - 14 * u, by + 10 * u]], x.bows, 2.4 * u); p.poly([[bx, by], [bx + 14 * u, by - 10 * u], [bx + 14 * u, by + 10 * u]], x.bows, 2.4 * u); p.ell(bx, by, 4.5 * u, 4.5 * u, x.bows, 2.2 * u); }
      if (x.curls) for (let i = 0; i < 9; i++) { const a = Math.PI * (1.08 + 0.84 * i / 8); p.ell(300 + Math.cos(a) * H.a * 1.0, hc + Math.sin(a) * H.b * 1.02, 13 * u, 12 * u, o.hair, 2.6 * u); }
      if (x.bun) p.ell(300, hc - H.b * 1.05, 22 * u, 18 * u, o.hair, 3 * u);
      if (x.glasses) for (const s of [-1, 1]) p.ell(fx + s * 13 * u, hc, 10 * u, 9 * u, null, 2.4 * u);
      if (P.tears) {   // deux rigoles de larmes qui coulent + gouttes qui tombent
        for (const s of [-1, 1]) {
          const ex = fx + s * 13 * u, y0 = hc + 6 * u, len = 0.55 * H.b + 0.1 * H.b * Math.sin(t * 6 + s);
          p.line([[ex, y0], [ex + s * 2 * u, y0 + len * 0.5], [ex + s * u, y0 + len]], '#7cc8ff', 4.5 * u, false);
          const k = (t * 1.6 + (s > 0 ? 0.5 : 0)) % 1; p.ell(ex + s * 2 * u, y0 + len + k * 40 * u, 3.4 * u, 4.6 * u, '#9fd8ff', 1.6 * u);
        }
      }
      if (P.phone && arms && arms[1]) { const [hx, hy] = arms[1].pts[2]; p.poly([[hx - 7 * u, hy - 26 * u], [hx + 7 * u, hy - 26 * u], [hx + 7 * u, hy + 2 * u], [hx - 7 * u, hy + 2 * u]], '#1a1a22', 2 * u); p.poly([[hx - 5 * u, hy - 23 * u], [hx + 5 * u, hy - 23 * u], [hx + 5 * u, hy - 2 * u], [hx - 5 * u, hy - 2 * u]], '#7ab8ff', 0); p.dot(hx, hy, 5.5 * u); }
    },
  };
}

export function makeChar2d(spec, idx) {
  const role = spec.role || 'hero';
  const { o, x, R } = outfitOf(role);
  const seed = 3 + idx * 7 + role.length * 13;
  const root = new THREE.Group(); root.name = 'char2d:' + role;
  const cv = document.createElement('canvas'); cv.width = 600 * K; cv.height = 1000 * K;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide });
  mat.userData.outlineParameters = { visible: false };
  const card = new THREE.Mesh(CARD, mat); card.userData.card = true; card.renderOrder = 1; root.add(card);
  // repères pour director.js : tête (cadrage) et mains (objets tenus)
  const kid = o.build === 'kid';
  const head = new THREE.Object3D(); head.position.set(0, kid ? 1.07 : 1.44, 0.02); root.add(head);
  const hand = (s) => { const h = new THREE.Object3D(); h.position.set(s * (kid ? 0.28 : 0.34), kid ? 0.62 : 0.86, 0.06); root.add(h); return { hand: h }; };
  return { is2d: true, root, body: card, card, head, arms: [hand(-1), hand(1)], R, role, idx, scale: 1, o, x, seed, cv, tex, mat, P: look('idle', 0, seed), t: 0 };
}

export function pose2d(ch, action, t) { ch.P = look(action, t, ch.seed); ch.t = t; if (ch.held) ch.held.visible = !ch.P.phone; }

/** Tourne la carte vers la caméra et redessine le perso (appelé après le placement de la caméra). */
export function draw2d(ch, camera, tint) {
  const wp = new THREE.Vector3(); ch.root.getWorldPosition(wp);
  const a = Math.atan2(camera.position.x - wp.x, camera.position.z - wp.z);
  ch.card.rotation.y = a - ch.root.rotation.y;
  let rel = ch.root.rotation.y - a; rel = Math.atan2(Math.sin(rel), Math.cos(rel));
  const facing = rel > 0.3 ? 1 : rel < -0.3 ? -1 : 0;
  const P = ch.P, g = ch.cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, ch.cv.width, ch.cv.height); g.setTransform(K, 0, 0, K, 0, 0);
  bodyFront(new Pen(g), ch.o, { phase: P.phase || 0, expr: P.expr, mode: P.mode, look: P.look * (facing || 1), blink: blink(ch.t, ch.seed), tilt: P.tilt, headTilt: P.headTilt,
    wave: P.wave, facing, seed: ch.seed, light: -2.2, ...drawExtras(ch.o, ch.x, P, ch.t) });
  ch.tex.needsUpdate = true;
  if (tint) ch.mat.color.copy(tint);
}
