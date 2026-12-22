// Réalisation : transforme le SPEC (mêmes plans AnimShot que le moteur 2D) en images 3D.
// window.render(t) dessine l'image à l'instant t. window.LIBRARY liste ce que le moteur sait dessiner.
import { OutlineEffect } from 'three/addons/effects/OutlineEffect.js';
import { THREE, clamp, lerp, ease, easeOut, easeBack, noise, hash, POST_ON } from './core.js';
import { makePost, DOF } from './post.js';
import { makeChar2d, pose2d, draw2d, DRAWN_HELD, drawnHeld } from './chars2d.js';
const G_COLHIDE = new Set();   // décor caché par la règle « caméra jamais dans un meuble » (rendu visible au plan suivant)
const LOOK_TOI = (window.SPEC || {}).look === 'toi';   // 09/12 style de la longue modèle TOI : figurants, caméra plus vivante, gros plans serrés
const STYLE2D = (window.SPEC || {}).char_style !== '3d'   // persos 2D dessinés par défaut (validé par Bryan le 03/12);   // persos 2D dessinés (03/12, essai style Mr omi)
import { makeChar, pose, headPos, SITTING, ROLES, isLying } from './chars.js';
import { makeProp, PROPS, PROP_ALIASES } from './props.js';
import { buildAct } from './props_act.js';
import { buildSet, SETS, SET_ALIASES } from './sets.js';
import { makeOverlay, drawOverlay } from './overlay.js';
import { REAL, preloadReal, sky as realSky } from './real.js';
import { NEEDS_REAL, updateBoard, boardPen } from './sets_real.js';

const SPEC = window.SPEC || { W: 1280, H: 720, duration: 3, shots: [{ start: 0, end: 3, bg: 'bedroom', chars: [{ role: 'hero', action: 'wave' }] }], words: [] };
const RW = window.RENDER_W || SPEC.W, RH = window.RENDER_H || SPEC.H;   // taille de rendu (peut être réduite puis agrandie par ffmpeg)

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(RW, RH); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.cssText = 'position:absolute;left:0;top:0';
document.body.appendChild(renderer.domElement);
if (REAL) {   // décors réalistes (11/12) : tonemapping filmique, ombres douces
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +((window.SPEC || {}).exposure ?? 1.0);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; }
const effect = new OutlineEffect(renderer, { defaultThickness: 0.004, defaultColor: [0.12, 0.08, 0.25] });
const overlay = makeOverlay(RW, RH);
const post = POST_ON() ? makePost(renderer, RW, RH) : null;   // encre + flou d'objectif + étalonnage (03/12, cf. post.js)
const mesh2 = (g, m) => new THREE.Mesh(g, m);
const SHADOW_MAT = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(25,18,30,0.6)'); gr.addColorStop(0.55, 'rgba(25,18,30,0.35)'); gr.addColorStop(1, 'rgba(25,18,30,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c);
  const m = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }); m.userData.outlineParameters = { visible: false }; return m; })();
const camera = new THREE.PerspectiveCamera(40, RW / RH, 0.03, 200);
for (const k of ['intersectObjects', 'intersectObject']) { const f = THREE.Raycaster.prototype[k]; THREE.Raycaster.prototype[k] = function (...a) { if (!this.camera) this.camera = camera; return f.apply(this, a); }; }   // 15/12 banc : décors de nuit (sprites) → tout rayon du moteur connaît la caméra
const scene = new THREE.Scene();
window.__scene = scene;   // debug (aperçus)
const hemi = new THREE.HemisphereLight('#dfe8ff', '#4a4560', 1.0); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff4e0', 1.2); sun.position.set(3, 6, 5); scene.add(sun);
const lamp = new THREE.PointLight('#ffd9a0', 0, 8, 1.5); scene.add(lamp);

// Ambiances (01/12, retour de Bryan : couleurs franches, contraste froid / chaud lisible sur un petit écran).
// hemiCol/groundCol teintent la lumière d'ambiance ; filter = étalonnage final.
const MOODS = {
  '':       { sky: '#9fd0ff', hemi: 1.05, sun: 1.25, sunCol: '#fff4e0', lamp: 0, bg: '#9fd0ff', filter: 'saturate(1.18) contrast(1.05)' },
  day:      { sky: '#9fd0ff', hemi: 1.1, sun: 1.35, sunCol: '#fff4e0', lamp: 0, filter: 'saturate(1.2) contrast(1.05)' },
  night:    { sky: '#101a48', hemi: 0.5, sun: 0.3, sunCol: '#7a98ff', lamp: 8, hemiCol: '#8aa4ff', groundCol: '#1a1a40', filter: 'saturate(1.25) contrast(1.08)' },
  lamp:     { sky: '#0c1028', hemi: 0.3, sun: 0.1, sunCol: '#8aa0ff', lamp: 14, filter: 'saturate(1.2) contrast(1.08)' },
  sunset:   { sky: '#f0907a', hemi: 0.8, sun: 1.2, sunCol: '#ffb070', lamp: 0, filter: 'saturate(1.25) contrast(1.05)' },
  flashback:{ sky: '#c8d8e8', hemi: 1.0, sun: 0.9, sunCol: '#fff4e0', lamp: 0, filter: 'saturate(0.35) sepia(0.35) brightness(1.08)' },
  dream:    { sky: '#e8c8ff', hemi: 1.1, sun: 1.0, sunCol: '#ffe0ff', lamp: 0, filter: 'saturate(1.2) brightness(1.1) blur(0.6px)' },
  danger:   { sky: '#3a0a0a', hemi: 0.6, sun: 0.8, sunCol: '#ff5a4a', lamp: 0, filter: 'saturate(1.3) contrast(1.1)' },
  // misère : bleu froid franc (plus de brun terne), la peau reste lisible
  gloomy:   { sky: '#5a6a8a', hemi: 1.2, sun: 1.1, sunCol: '#e8eeff', lamp: 0, hemiCol: '#d4def8', groundCol: '#4a5070', filter: 'saturate(1.22) contrast(1.08) brightness(1.06)' },
  morning:  { sky: '#cfe0f4', hemi: 1.3, sun: 1.25, sunCol: '#eef4ff', lamp: 0, hemiCol: '#e4ecff', filter: 'saturate(1.15) contrast(1.06) brightness(1.06)' },
  // tendresse : doré franc
  warm:     { sky: '#ffc880', hemi: 1.05, sun: 1.15, sunCol: '#ffd49a', lamp: 0.8, hemiCol: '#fff0d8', groundCol: '#6a4a30', filter: 'saturate(1.18) sepia(0.06) contrast(1.05) brightness(1.04)' },
  hope:     { sky: '#ffd8a0', hemi: 1.0, sun: 1.2, sunCol: '#ffe6b0', lamp: 0, filter: 'saturate(1.2) brightness(1.04)' },
  // forêt (03/12) : brouillard, crépuscule, orage (éclairs via fx lightning)
  fog:      { sky: '#c8d0d0', hemi: 1.15, sun: 0.7, sunCol: '#e8eef0', lamp: 0, hemiCol: '#e4ecec', groundCol: '#5a6a5a', fog: ['#c8d0d0', 4, 22], filter: 'saturate(0.95) contrast(1.02) brightness(1.04)' },
  dusk:     { sky: '#e89a6a', hemi: 0.85, sun: 1.0, sunCol: '#ffa060', lamp: 0, hemiCol: '#ffd0b0', groundCol: '#4a3a40', fog: ['#c88a7a', 12, 40], filter: 'saturate(1.2) contrast(1.06)' },
  storm:    { sky: '#1a2030', hemi: 0.55, sun: 0.35, sunCol: '#9ab0d8', lamp: 4, hemiCol: '#8a9ac8', groundCol: '#1a1a28', fog: ['#1a2030', 6, 26], filter: 'saturate(1.1) contrast(1.12) brightness(0.98)' },
  class_day:{ sky: '#bfe4ff', hemi: 1.15, sun: 1.0, sunCol: '#ffe8c0', lamp: 0, hemiCol: '#fff4e4', groundCol: '#8a7460', filter: 'saturate(1.18) contrast(1.06) brightness(1.03)' },   // classe en plein jour (TOI)
  frozen:   { sky: '#bfe6ff', hemi: 1.1, sun: 1.0, sunCol: '#e8f6ff', lamp: 0, filter: 'saturate(0.35) brightness(1.06) contrast(1.05)' },   // temps figé : seul le héros bouge
};

const DEFAULT_POS = [['center'], ['left', 'right'], ['left', 'center', 'right'], ['far_left', 'left', 'right', 'far_right']];
const shots = SPEC.shots || [];
// MOUVEMENT « pro » (09/12, modèle Ricks Clips) : SPEC.motion = 'pro', SPEC.beats = débuts des mots [[s, motClé]],
// SPEC.env = volume de la voix échantillonné à SPEC.env_fps. Caméra qui ne s'arrête jamais, jeu d'acteur à chaque mot.
const PRO = SPEC.motion === 'pro';
const BEATS = SPEC.beats || [];
function beatAt(t) {
  let lo = 0, hi = BEATS.length - 1; if (!BEATS.length || t < BEATS[0][0]) return { i: -1, k: 9, kw: false, s: -9 };
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (BEATS[mid][0] <= t) lo = mid; else hi = mid - 1; }
  return { i: lo, k: t - BEATS[lo][0], kw: !!BEATS[lo][1], s: BEATS[lo][0] };
}
const envAt = (t) => { const e = SPEC.env; if (!e) return 0; const f = t * (SPEC.env_fps || 30), i = Math.floor(f), a = e[Math.min(e.length - 1, Math.max(0, i))] || 0, b = e[Math.min(e.length - 1, i + 1)] || 0; return a + (b - a) * (f - i); };
const BG_USES = {};
shots.forEach((s, i) => { s._i = i; const b = s.bg || 'studio'; s._v = BG_USES[b] = (BG_USES[b] ?? -1) + 1; });
// 11/12 RACCORDS (Bryan : « chez lui aucun faux raccord ») : dans un même décor, chaque perso garde SA place pendant toute la
// scène et reste visible dans les plans où il n'est pas cité (action calme, dernier badge connu). Désactivable : SPEC.continuity=false.
const CONTINUITY = SPEC.continuity ?? !!SPEC.real;
if (CONTINUITY) {
  const cast = {};
  shots.forEach(s => { const C = cast[s.bg] = cast[s.bg] || {};
    (s.chars || []).forEach(c => { const k = C[c.role] = C[c.role] || { pos: c.pos }; if (c.moved && c.pos !== undefined) k.pos = c.pos; else if (c.pos !== undefined) c.pos = k.pos ?? c.pos; k.pos = k.pos ?? c.pos; });   // « moved » : le perso change de place (il se lève…) et la garde ensuite
  });
  const last = {};
  shots.forEach(s => { const C = cast[s.bg] || {}, L = last[s.bg] = last[s.bg] || {};
    (s.chars || []).forEach(c => { if (c.badge === undefined && L[c.role] && !c._cast) { c.badge = L[c.role].badge; if (c.badge_red === undefined) c.badge_red = L[c.role].badge_red; }   // garde son dernier badge d'un plan à l'autre
      if (c.badge !== undefined) L[c.role] = { badge: c.badge_to ?? c.badge, badge_red: c.badge_red }; });
    if (s.continuity === false || s.framing === 'insert') return;
    const have = new Set((s.chars || []).map(c => c.role)); s.chars = s.chars || [];
    for (const [role, v] of Object.entries(C)) if (!have.has(role)) s.chars.push({ role, action: 'idle', pos: v.pos, ...(L[role] || {}), _cast: true });
  });
}

// 14/12 Bryan : « la mère attrape la bouteille… et le plan suivant la bouteille disparaît ». OBJETS EN CONTINUITÉ :
// un objet tenu ("holding") reste dans la main du même perso aux plans suivants du même décor, jusqu'à ce qu'il le pose
// ("holding": null) ou qu'un autre perso prenne le même objet (passation). Désactivable : SPEC.carry_props = false.
if (SPEC.carry_props !== false) {
  const HOLD = {}, ACT_HOLD = new Set(['phone', 'read', 'drink', 'eat', 'play']);
  let lastBg = null;
  shots.forEach(s => { if ((s.bg || 'studio') !== lastBg) { for (const k of Object.keys(HOLD)) delete HOLD[k]; lastBg = s.bg || 'studio'; }   // 16/12 v2 : Mamie gardait la lettre trois jours plus tard, après l'avoir brûlée → un autre lieu = autre moment, les mains se vident
    const H = HOLD[s.bg || 'studio'] = HOLD[s.bg || 'studio'] || {}, chs = s.chars || [];
    for (const pr of s.props3d || []) if (pr.kind === 'act_burn' && /letter|lettre|envelope|paper|papier|courrier/i.test(String(pr.name || ''))) for (const r of Object.keys(H)) if (/letter|envelope|paper|lettre/i.test(H[r])) delete H[r];   // la lettre brûlée n'est plus dans aucune main
    chs.forEach(c => { if (!c.holding || /_back$/.test(c.holding)) return;
      for (const r of Object.keys(H)) if (r !== c.role && H[r] === c.holding) delete H[r]; });   // passation : l'ancien porteur n'a plus l'objet
    chs.forEach(c => { if (!c.role) return;
      if ('holding' in c) { if (c.holding && c.holding_until === undefined) H[c.role] = c.holding; else delete H[c.role]; }
      else if (H[c.role] && !ACT_HOLD.has(c.action)) { c.holding = H[c.role]; c._carried = true; } }); });
}

let setCache = { key: null }, built = null;
const missing = new Set();

function getSet(shot) {
  const name = shot.bg || 'studio';
  // un même décor garde sa variante pendant toute la vidéo (continuité, comme la voiture de la référence)
  const key = name;
  if (setCache.key !== key) {
    if (setCache.group) scene.remove(setCache.group);
    const { group, info } = buildSet(name, hash(name) % 2);
    if (info.missing) missing.add('decor:' + name);
    scene.add(group); setCache = { key, group, info };
    if (info.real) realSky(scene, info.hdri, { envIntensity: info.env ?? 0.6, background: true, bgIntensity: info.bgI ?? 1 }); else { scene.environment = null; }
  }
  return setCache;
}

function buildShot(shot) {
  if (built) { for (const o of built.objects) scene.remove(o); }
  const { info, group } = getSet(shot);
  const objects = [];
  const specs = (shot.chars || []).slice(0, 5);
  const n = specs.length;
  // positions : le héros conduit dans la voiture, sinon positions demandées ou réparties
  const defs = DEFAULT_POS[Math.min(n, 4) - 1] || [];
  const used = new Set();
  const chars = specs.map((c, i) => {
    if (!ROLES[c.role]) missing.add('perso:' + c.role);
    const ch = STYLE2D ? makeChar2d(c, i) : makeChar(c, i);
    let pos = c.pos && (c.pos !== 'center' || LOOK_TOI) || n === 1 ? (c.pos || 'center') : defs[i] || 'center';   // style TOI : « center » demandé = vraie place (le héros à son bureau)
    if (info.key === 'car') pos = c.role === 'hero' ? 'right' : (i === 0 || !used.has('left') ? 'left' : (used.has('far_left') ? 'far_right' : 'far_left'));
    if (used.has(pos)) pos = defs.find(p => !used.has(p)) || ['far_left', 'far_right', 'left', 'right', 'center'].find(p => !used.has(p)) || pos;
    used.add(pos);
    const [x, z] = (info.slots && info.slots[pos]) || [0, 0];
    ch.slot = pos; ch.base = new THREE.Vector3(x, 0, z);
    if (Array.isArray(c.xz)) ch.base.set(c.xz[0], 0, c.xz[1]);   // 12/12 place exacte (échange de la pièce : mains qui se touchent au-dessus du bureau)
    if (typeof c.y === 'number') ch.base.y = c.y;   // 13/12 perso en hauteur (échelle de la tour, toboggan)
    if (isLying(c.action) && info.bed) {   // couché : la position de base est sur le lit (caméra comprise)
      const ly = specs.filter(o => isLying(o.action)); const li = ly.indexOf(c);
      ch.base.set(info.bed[0] + (li - (ly.length - 1) / 2) * 0.62, 0, info.bed[2] + (info.bedZ ?? 0.55)); }
    if (info.charScale) { ch.scale *= info.charScale; ch.root.scale.setScalar(ch.scale); }
    if (ch.R && ch.R.tall) { ch.scale *= ch.R.tall; ch.root.scale.setScalar(ch.scale); }   // 12/12 Bryan : la prof (adulte) plus grande que les élèves (TOI)
    ch.seated = SITTING.has(c.action) || info.seated === true || (info.seated && info.seated[pos]);
    ch.action = c.action || 'idle'; ch.spec = c;
    ch.root.traverse(o => { o.userData.char = true; });   // encre prune des persos (post.js)
    if (post && !isLying(c.action)) { const b = mesh2(new THREE.CircleGeometry(0.42, 28), SHADOW_MAT); b.rotation.x = -Math.PI / 2; b.position.y = 0.012; b.userData.noink = true; ch.root.add(b); }   // ombre de contact sous les pieds (03/12)
    scene.add(ch.root); objects.push(ch.root);
    return ch;
  });
  // orientation : face caméra (+z), tournés les uns vers les autres
  chars.forEach((ch, i) => {
    let yaw = 0;
    const ft = ch.spec.face_to && chars.find(o => o !== ch && o.spec.role === ch.spec.face_to);
    if (typeof ch.spec.yaw_deg === 'number') yaw = ch.spec.yaw_deg * Math.PI / 180;
    else if (ft) yaw = Math.atan2(ft.base.x - ch.base.x, ft.base.z - ch.base.z);   // 11/12 se tourne vers un perso précis (on se passe un objet, on se parle)
    else if (info.faceOpp && info.faceOpp[ch.slot]) yaw = Math.PI;
    else if (info.desks && ch.seated && !ch.spec.facing) yaw = 0;   // 11/12 élèves assis à leur table : face au tableau (la caméra donne le 3/4)
    else if (n > 1 && ch.spec.facing !== 'front') {
      let others = chars.filter(o => o !== ch && !o.spec._cast); if (!others.length) others = chars.filter(o => o !== ch); const mx = others.reduce((a, o) => a + o.base.x, 0) / others.length;
      const side = Math.sign(mx - ch.base.x) || (i ? -1 : 1);
      yaw = side * (info.key === 'car' ? 0.35 : 0.55);
      if (ch.spec.facing === 'right') yaw = 0.6; if (ch.spec.facing === 'left') yaw = -0.6;
    } else if (ch.spec.facing === 'right') yaw = 0.7; else if (ch.spec.facing === 'left') yaw = -0.7;
    ch.yaw = yaw;
    // chaise / bureau pour les actions assises si le décor n'a pas de siège
    if (ch.seated && !info.seated && !(info.sofa && Math.abs(ch.base.x) < 1.2)) {
      const chair = makeProp('chair'); chair.position.set(ch.base.x, 0, ch.base.z - 0.05); chair.rotation.y = yaw;   /* dossier DERRIÈRE le perso */ scene.add(chair); objects.push(chair);
      ch.seatY = 0.47;
      const desk = { type: 'laptop', write: 'paper', play: 'controller' }[ch.action];
      if (desk && !info.desks) { const d = makeProp('desk'); d.position.set(ch.base.x + Math.sin(yaw) * 0.55, 0, ch.base.z + Math.cos(yaw) * 0.55); d.rotation.y = yaw; d.scale.set(0.6, 1, 0.8); scene.add(d); objects.push(d);
        if (ch.action !== 'play') { const it = makeProp(desk); it.position.set(d.position.x, 0.77, d.position.z); it.rotation.y = yaw + Math.PI; scene.add(it); objects.push(it); } }
    } else if (ch.seated && info.sofa && Math.abs(ch.base.x) < 1.2) { ch.base.z = info.sofa.z + 0.25; ch.seatY = info.sofa.y; }
    else ch.seatY = info.seatY ?? 0.47;
    // objet tenu en main
    const holdName = (ch.is2d && (/_back$/.test(ch.spec.holding || '') || drawnHeld(ch.spec.holding))) ? null : ch.spec.holding || ({ phone: 'phone', read: 'book', drink: 'cup', eat: 'sandwich', play: 'controller' })[ch.action];
    if (holdName) { const p = makeProp(holdName); p.scale.setScalar(holdName === 'book' ? 0.8 : 1); if (p.userData.missing) missing.add('objet:' + holdName); const hand = ch.arms[1].hand; p.position.set(0, -0.1, 0.03); p.rotation.x = ch.action === 'read' ? -1.1 : -0.3; hand.add(p); ch.held = p; }
  });
  // objets du plan
  const items = [];
  const focus = chars[clamp(shot.focus || 0, 0, Math.max(0, n - 1))];
  // vue subjective (09/12) : on voit par les yeux du perso « focus » (caché) ; les autres se placent devant lui, vers le fond
  // du décor (-z), face à la caméra, à ~1,3 m comme dans une vraie conversation
  if (shot.framing === 'pov' && focus) {
    focus.pov = true; focus.root.visible = false;
    if (!CONTINUITY) {
    const others = chars.filter(c => c !== focus), d = shot.pov_dist || 1.35;
    others.forEach((c, k) => { const off = (k - (others.length - 1) / 2) * 0.75;
      c.base.set(focus.base.x + off, 0, focus.base.z - d - Math.abs(off) * 0.25); c.yaw = -off * 0.25; c.seated = SITTING.has(c.action); });
    }
  }
  (shot.items || []).slice(0, 3).forEach((it, j) => {
    const name = it.name || 'gift';
    if (!PROPS[name] && !PROP_ALIASES[name]) missing.add('objet:' + name);
    const count = clamp(it.count || 1, 1, 6);
    for (let k = 0; k < count; k++) {
      const p = makeProp(name, it.label || ''); p.userData.place = it.place || 'ground'; p.userData.k = k; p.userData.j = j;
      const fb = focus ? focus.base : new THREE.Vector3(0, 0, 0);
      const off = (k - (count - 1) / 2) * 0.35;
      switch (p.userData.place) {
        case 'on_desk': case 'on_table': p.position.set(fb.x + 0.35 + off, info.surfaceY ?? 0.77, fb.z + 0.45); if (!info.surfaceY && !info.desks) { const d = makeProp('desk'); d.position.set(fb.x + 0.35, 0, fb.z + 0.5); d.scale.set(0.5, 1, 0.6); scene.add(d); objects.push(d); } break;
        case 'wall': p.position.set(off + (j - 1) * 0.8, 1.5, -(info.room?.d || 5) / 2 + 0.1); break;
        case 'behind': p.position.set(fb.x + 0.6 + off, 0, fb.z - 0.9); break;
        case 'hand': p.position.set(0, -0.02, 0.06); if (focus) focus.arms[0].hand.add(p); break;
        case 'above_head': case 'float': case 'pop': case 'big': case 'rise': case 'fall': case 'orbit': case 'fly_across': case 'fly_across_left': case 'drive_across':
          p.position.set(fb.x + off, 0, fb.z); break;
        default: p.position.set(fb.x + 0.45 + off, info.seated && info.key === 'car' ? 0.4 : 0, fb.z + 0.35);
      }
      if (p.userData.place !== 'hand') { scene.add(p); objects.push(p); }
      p.userData.base = p.position.clone(); items.push(p);
      { const sz = new THREE.Box3().setFromObject(p).getSize(new THREE.Vector3()); p.userData.flat = sz.y < 0.03 && Math.max(sz.x, sz.z) > 0.1; p.userData.slab = LOOK_TOI && !p.userData.flat && sz.y < 0.3 * Math.max(sz.x, sz.z); }
    }
  });
  // figurants (09/12, style TOI) : la classe est pleine d'élèves assis qui écrivent, chuchotent, rient (pas cadrés)
  const extras = [];
  const exList = Array.isArray(shot.extras_at) ? shot.extras_at : info.extras;   // 16/12 foule demandée par la scène
  if (STYLE2D && exList && shot.extras !== false && shot.extras !== 0) {
    const nE = Math.min(exList.length, shot.extras > 0 ? shot.extras : exList.length);
    const stand = !!info.extrasStand;   // gymnase, rue, marché : figurants debout
    const acts = shot.extras_action ? [shot.extras_action] : stand ? ['idle', 'talk', 'laugh', 'phone', 'idle', 'talk', 'think', 'smile'] : ['fidget', 'write', 'fidget', 'talk', 'fidget', 'laugh', 'fidget', 'read'];   // 12/12 TOI : les élèves assis s'occupent les mains
    exList.slice(0, nE).forEach(([x, z, y0, kind], i) => { if (info.cullables && chars.some(c => Math.hypot(c.base.x - x, c.base.z - z) < 0.3)) return;   // 13/12 avion : la place d'un perso du plan n'a pas de passager en double
     // 13/12 3e valeur = hauteur (nageur dans l'eau, élève dans les gradins), 4e = 'swim'
      const e = makeChar2d({ role: 'extra', extra: true, extraSeed: i + 1, swim: kind === 'swim' }, 40 + i); e.spec = { role: 'extra', extra: true };
      e.base = new THREE.Vector3(x, y0 || 0, z); if (kind === 'swim') { e.swimDraw = true; e.swim = { z0: z, amp: 2.2 + (i % 3) * 0.6, sp: 0.45 + (i % 4) * 0.08, ph: i * 1.7 }; e.action = 'swim';
        const sp = new THREE.Group(); for (let k = 0; k < 7; k++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.045 + (k % 3) * 0.015, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.85 })); m.userData.k = k; m.material.userData.outlineParameters = { visible: false }; sp.add(m); }
        sp.renderOrder = 1000; scene.add(sp); objects.push(sp); e.splash = sp; } e.root.position.copy(e.base); e.yaw = 0; e.seated = !stand; e.action = acts[(i * 3) % acts.length];
      e.root.traverse(o => { o.userData.char = true; });
      if (post) { const b = mesh2(new THREE.CircleGeometry(0.4, 24), SHADOW_MAT); b.rotation.x = -Math.PI / 2; b.position.y = 0.012; b.userData.noink = true; e.root.add(b); }
      scene.add(e.root); objects.push(e.root); extras.push(e);
    });
    if (stand && LOOK_TOI) extras.forEach((e, i) => { if (e.swim) return;   // 13/12 figurants debout : ils se parlent par petits groupes (tournés de 3/4 vers le voisin), au lieu de tous fixer la caméra
      let best = null, bd = 1.3; extras.forEach(o => { if (o === e) return; const d = Math.hypot(o.base.x - e.base.x, o.base.z - e.base.z); if (d < bd) { bd = d; best = o; } });
      if (!best) return; e.yaw = Math.max(-0.8, Math.min(0.8, 0.6 * Math.atan2(best.base.x - e.base.x, best.base.z - e.base.z)));   // jamais de dos e.root.rotation.y = e.yaw;
      if (e.action === 'idle') e.action = i % 2 ? 'talk' : 'laugh'; });
  }
  if (group && info.room && !info.outdoor) {   // 15/12 v6 : tête de Marco DANS la hotte → un perso debout n'est jamais dans ni sous un meuble : on l'avance vers la pièce
    scene.updateMatrixWorld(true); const up = new THREE.Vector3(0, 1, 0), rc = new THREE.Raycaster();
    const hits = (x, z, y1, y2, pts) => pts.some(([ox, oz]) => { rc.set(new THREE.Vector3(x + ox, y1, z + oz), up); rc.far = y2 - y1; return rc.intersectObject(group, true).some(h => h.object.isMesh && h.point.y < y2 && h.object.visible !== false && !(h.object.material && h.object.material.side === THREE.BackSide)); });
    const RB = [[0, 0], [0.18, 0], [-0.18, 0], [0, 0.18], [0, -0.18]], RH = [[0, 0], [0.32, 0], [-0.32, 0], [0, 0.32], [0, -0.32], [0.23, 0.23], [-0.23, 0.23], [0.23, -0.23], [-0.23, -0.23]];
    const over = (x, z, top) => hits(x, z, 0.08, 1.25, RB) || hits(x, z, 1.25, top, RH);   // 15/12 ni le corps DANS un meuble (comptoir, table), ni la tête sous une hotte / étagère
    const sides = new Map(); group.traverse(o => { if (o.isMesh && o.material && !Array.isArray(o.material) && o.material.side === THREE.FrontSide) { sides.set(o.material, o.material.side); o.material.side = THREE.DoubleSide; } });   // un rayon qui part DE L'INTÉRIEUR d'un meuble le touche aussi
    chars.forEach((c, i) => { if (c.seated || isLying(c.action || (c.spec && c.spec.action)) || (c.base.y || 0) > 0.05) return; const top = Math.min(2.6, 1.85 * (c.scale || 1));   // haut du crâne (jamais le plafond)
      if (!over(c.base.x, c.base.z, top)) return;
      const cand = []; for (let gx = -1.2; gx <= 1.2001; gx += 0.1) for (let gz = -1.2; gz <= 1.2001; gz += 0.1) { const d = Math.hypot(gx, gz); if (d > 0.05 && d <= 1.2001) cand.push([d - 0.15 * ((-c.base.x * gx - c.base.z * gz) / (Math.hypot(c.base.x, c.base.z) || 1)) / Math.max(d, 1e-3), gx, gz]); }   // la place libre la plus proche, dans TOUTES les directions (un peu plus volontiers vers la pièce)
      cand.sort((a, b) => a[0] - b[0]); let moved = false;
      for (const [, gx, gz] of cand) { const x = c.base.x + gx, z = c.base.z + gz; if (!over(x, z, top)) { moved = true; const dx = x - c.base.x, dz = z - c.base.z; c.base.set(x, c.base.y, z);
        if (c.root) { c.root.position.x += dx; c.root.position.z += dz; }
        if ((shot.focus ?? 0) === i && shot.framing !== 'insert') for (const k2 of ['cam_pos', 'cam_look']) if (shot[k2]) shot[k2] = [shot[k2][0] + dx, shot[k2][1], shot[k2][2] + dz];   // la caméra suit le sujet
        break; } }
      if (!moved) console.warn('DEFAUT', shot.start, 'perso dans un meuble sans place libre', c.spec && c.spec.role); });
    sides.forEach((v, m) => { m.side = v; }); }
  const acts = [], settleHide = new Set();
  const settle = (pr, obj) => {   // 15/12 Bryan : « ce ne doit pas être seulement les casseroles… des règles qui marchent en toute circonstance ».
    // RÈGLE GÉNÉRALE : tout objet posé par le moteur (objet d'un plan, objet montré, objet qui joue, objet tombé) repose sur une VRAIE surface LIBRE :
    // plan de travail, table, plaque, étagère basse… ou le sol. Jamais en l'air, jamais dans un meuble, jamais sur un autre objet, jamais au bord.
    // Sa taille réelle (boîte englobante) fixe la place qu'il lui faut ; les petits objets du décor qui gênent sont rangés pour ce plan seulement.
    if (!pr || pr.float || pr.owner || pr._settled || !group || !Array.isArray(pr.pos)) return; pr._settled = true;
    scene.updateMatrixWorld(true); const skipS = new Set(); for (const c of [...chars, ...extras]) c.root && c.root.traverse(o => skipS.add(o)); if (obj) obj.traverse(o => skipS.add(o));
    const [x0, y0, z0] = pr.pos, kind = String(pr.kind || ''), isAct = kind.startsWith('act_'), ground = y0 < 0.25 && !isAct;   // un objet qui JOUE (verser, renverser, brûler) cherche d'abord une table, même si on l'a demandé par terre
    let off = 0, rad = 0.16, hgt = 0.2;   // off : du bas de l'objet à son origine ; rad : rayon de la place qu'il occupe ; hgt : sa hauteur
    if (obj) { obj.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(obj), sz = bb.getSize(new THREE.Vector3()); if (isFinite(bb.min.y)) { off = obj.position.y - bb.min.y; rad = Math.min(0.32, Math.max(0.04, Math.max(sz.x, sz.z) / 2 + 0.02)); hgt = sz.y; } }
    else rad = { act_flip: 0.22, act_burn: 0.22, act_spill: 0.26, act_pour: 0.12, act_fall: 0.12, act_ring: 0.1, act_bottle: 0.1 }[kind] ?? 0.16;
    // place libre AU-DESSUS : rien (étagère, plateau d'un bureau, hotte) à moins de cette hauteur ; la crêpe monte de 55 cm, la fumée de 40
    const CLR = isAct ? ({ act_flip: 0.75, act_burn: 0.5, act_spill: 0.25, act_pour: 0.45, act_fall: 0.3, act_ring: 0.15, act_bottle: 0.4 }[kind] ?? 0.4) : Math.min(0.6, hgt + 0.12);
    const sides = new Map(); scene.traverse(o => { if (o.isMesh && o.material && !Array.isArray(o.material) && o.material.side === THREE.FrontSide && !skipS.has(o)) { sides.set(o.material, o.material.side); o.material.side = THREE.DoubleSide; } });   // un plateau vu de dessous compte aussi
    const rc = new THREE.Raycaster(), down = new THREE.Vector3(0, -1, 0), up = new THREE.Vector3(0, 1, 0), small = (o) => o.geometry && o.geometry.boundingSphere && o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) < 0.25;
    const solid = (h) => h.object.isMesh && h.object.visible !== false && !skipS.has(h.object) && !(h.object.material && h.object.material.side === THREE.BackSide);
    let from = y0 + 0.35, clr = CLR;
    const top = (x, z, ign, hit) => { rc.set(new THREE.Vector3(x, from, z), down); rc.far = from + 0.2;   // la 1re surface HORIZONTALE vue d'en haut (normale vers le haut ou le bas : décors en miroir)
      const h = rc.intersectObjects(scene.children, true).find(h => solid(h) && h.face && Math.abs(h.face.normal.clone().transformDirection(h.object.matrixWorld).y) > 0.5 && !(ign && small(h.object) && (hit && hit.add(h.object), true)));
      return h ? h.point.y : -9; };
    const above = (x, z, yy, ign, hit) => { rc.set(new THREE.Vector3(x, yy + 0.01, z), up); rc.far = clr; return rc.intersectObjects(scene.children, true).some(h => solid(h) && !(ign && small(h.object) && (hit && hit.add(h.object), true))); };
    const RING = []; for (const f of [0.35, 0.7, 1]) for (let k = 0; k < 12; k++) RING.push([Math.cos(k / 12 * Math.PI * 2) * rad * f, Math.sin(k / 12 * Math.PI * 2) * rad * f]);
    if (kind === 'act_flip') for (const dx of [0.34, 0.42, 0.5]) for (const dz of [-0.06, 0, 0.06]) RING.push([dx, dz]);   // le manche et la main
    if (kind === 'act_burn') for (const dx of [0.2, 0.28]) RING.push([dx, 0]);
    const UPS = [[0, 0], ...RING.slice(24).filter((_, k) => k % 3 === 0)];
    const ARM = kind === 'act_flip' ? [0.6, 0.72, 0.84, 0.96].flatMap(dx => [[dx, -0.07], [dx, 0.07]]) : [];   // le bras qui sort du cadre : rien au travers
    const flat = (x, z, yy, ign, hit) => RING.every(([dx, dz]) => Math.abs(top(x + dx, z + dz, ign, hit) - yy) < 0.012) && ARM.every(([dx, dz]) => top(x + dx, z + dz, ign, hit) - yy < 0.06)
      && UPS.every(([dx, dz]) => !above(x + dx, z + dz, yy, ign, hit));
    const ok = (yy, lo, hi) => yy > lo && yy < hi;
    // ordre de recherche : à la hauteur voulue ; puis une surface à hauteur de TABLE (plan de travail, bureau, comptoir), même un peu plus loin ;
    // puis (petit objet seulement, jamais une casserole) une surface basse (chaise, lit, banc) ; enfin le sol, à ciel ouvert (jamais sous une table).
    const held = kind === 'act_flip' || kind === 'act_pour';   // poêle / bouteille TENUE par une main : sans table à portée, elle reste dans la main (jamais par terre)
    const bands = ground ? [[-0.05, 0.12, 0.3, 1.2, 1.2]] : [...(y0 >= 0.25 ? [[y0 - 0.12, y0 + 0.12, y0 + 0.35, 1.2, CLR]] : []), [0.62, 1.25, 1.3, 2.5, CLR], ...(isAct ? [] : [[0.33, 0.62, 0.68, 1.2, CLR]]), ...(held ? [] : [[-0.05, 0.12, 0.3, 1.2, 1.2]])];
    let best = null;
    try {
      if (ground || y0 >= 0.25) { const [lo, hi, f, , c] = bands[0]; from = f; clr = c; const y1 = top(x0, z0); if (ok(y1, lo, hi) && Math.abs(y1 - (y0 - off)) < 0.06 && flat(x0, z0, y1)) { pr.pos = [x0, y1 + off + 0.002, z0]; return; } }   // déjà bien posé : on ne touche à rien
      for (const [lo, hi, f, R, c] of bands) { from = f; clr = c; const cand = SETTLE_CAND(R);
        for (const [, gx, gz] of cand) { const x = x0 + gx, z = z0 + gz, yy = top(x, z); if (ok(yy, lo, hi) && flat(x, z, yy)) { best = [x, yy, z]; break; } }
        if (!best) for (const [d, gx, gz] of cand) { if (d > Math.min(R, 1.6)) break; const x = x0 + gx, z = z0 + gz, yy = top(x, z, true); if (ok(yy, lo, hi) && flat(x, z, yy, true)) { const hit = new Set(); top(x, z, true, hit); flat(x, z, yy, true, hit); hit.forEach(o => settleHide.add(o)); best = [x, yy, z]; break; } }   // encombré : on range les petits objets
        if (best) break; }
    } finally { sides.forEach((v, m) => { m.side = v; }); }
    if (!best) { if (!held) console.warn('DEFAUT', shot.start, 'objet sans surface libre', kind); return; }
    const d = [best[0] - x0, best[1] + off + 0.002 - y0, best[2] - z0]; pr.pos = [best[0], best[1] + off + 0.002, best[2]];
    if (shot.framing === 'insert' && !pr._noCam) for (const k of ['cam_pos', 'cam_look']) if (shot[k]) shot[k] = shot[k].map((v, i) => v + d[i]);   // la caméra de l'insert suit l'objet
  };
  for (const pr of shot.props3d || []) {
    if (String(pr.kind || '').startsWith('act_')) settle(pr);   // 12/12 objets 3D posés pour un plan (TOI : trousse en vraie 3D dans les gros plans de mains)
    let m = null;
    if (pr.owner) { const oc = chars.find(c => c.spec.role === pr.owner); if (oc) { oc.armOff = [pr.arm === 'left', pr.arm !== 'left']; if (pr.mirror === undefined) { const cp = shot.cam_pos ? new THREE.Vector3(...shot.cam_pos) : new THREE.Vector3(0, 1.4, 5), cl = shot.cam_look ? new THREE.Vector3(...shot.cam_look) : new THREE.Vector3(0, 1, 0); const right = cl.sub(cp).cross(new THREE.Vector3(0, 1, 0)).normalize(); pr.mirror = oc.base.clone().sub(new THREE.Vector3(...pr.pos)).dot(right) < 0; } } }   // bras qui part du côté où est le perso   // 14/12 la main de l'objet est celle d'un perso du plan : on cache son bras dessiné (pas de 3e bras)
    if (String(pr.kind || '').startsWith('act_')) { const a = buildAct(pr, makeProp); if (a) { a.userData.real = true; scene.add(a); objects.push(a); acts.push(a); } continue; }   // 13/12 objets qui jouent (verser, renverser, tomber, vibrer)
    if (pr.kind === 'pouch') { const [L, Wd, Hh] = pr.size || [0.22, 0.11, 0.065], r = Wd / 2;
      m = new THREE.Mesh(new THREE.CapsuleGeometry(r, Math.max(0.01, L - Wd), 12, 32), new THREE.MeshStandardMaterial({ color: pr.color || '#5b3fc4', roughness: 0.62 }));
      m.rotation.set(0, 0, Math.PI / 2); m.scale.set(Hh / Wd, 1, 1); }   // capsule couchée, aplatie en hauteur
    else if (pr.kind === 'box') m = new THREE.Mesh(new THREE.BoxGeometry(...(pr.size || [0.2, 0.03, 0.28])), new THREE.MeshStandardMaterial({ color: pr.color || '#c8402e', roughness: 0.7 }));
    else if (pr.kind === 'cup') m = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.035, 0.1, 20), new THREE.MeshStandardMaterial({ color: pr.color || '#d8dce6', roughness: 0.4, metalness: 0.3 }));
    else if (pr.kind) { m = makeProp(pr.kind); if (m.userData.missing) { missing.add('objet:' + pr.kind); m = null; } else if (pr.scale) m.scale.setScalar(pr.scale); }   // 14/12 n'importe quel objet de la bibliothèque (gros plan « show »)
    if (!m) continue; m.position.set(...pr.pos); if (pr.rotY) m.rotation.y = pr.rotY; settle(pr, m); m.position.set(...pr.pos); if (pr.rotY) m.rotation.y = pr.rotY; m.castShadow = m.receiveShadow = true; m.userData.real = true; scene.add(m); objects.push(m); }
  const MOVING = new Set(['hand', 'wall', 'above_head', 'float', 'pop', 'big', 'rise', 'fall', 'orbit', 'fly_across', 'fly_across_left', 'drive_across']);
  for (const p of items) { if (MOVING.has(p.userData.place) || p.parent !== scene) continue;   // objets du plan posés (table, bureau, sol) : même règle
    const q = { pos: [p.position.x, p.position.y, p.position.z], kind: 'item', _noCam: true }; settle(q, p); p.position.set(...q.pos); p.userData.base = p.position.clone(); }
  let insT = null; { const p0 = (shot.props3d || []).find(p => Array.isArray(p.pos) && !p.owner) || (shot.props3d || [])[0];   // 15/12 ce que l'insert doit montrer
    if (p0 && Array.isArray(p0.pos)) insT = new THREE.Vector3(p0.pos[0], p0.pos[1] + (p0.kind === 'act_flip' ? 0.12 : p0.kind === 'act_juggle' ? 0.25 + 0.035 * (p0.n || 3) : 0.05), p0.pos[2]);
    else if (items[0]) insT = new THREE.Box3().setFromObject(items[0]).getCenter(new THREE.Vector3()); }
  built = { shot, chars, items, objects, info, focus, setGroup: group, extras, acts, settleHide, insT };
  return built;
}

// ------------------------------------------------------------------ caméra
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function clampCam(p, info) {
  if (!info.room || info.outdoor || (built && built.shot && built.shot.hide_wall != null)) return p;   // vue en coupe : la caméra est hors de la cabine
  const { w, d, h } = info.room; const m = info.key === 'car' ? 0.05 : 0.15;
  p.x = clamp(p.x, -w / 2 + m, w / 2 - m); p.z = clamp(p.z, -d / 2 + m, d / 2 - m + (info.key === 'car' ? 0.15 : 0)); p.y = clamp(p.y, 0.3, h - 0.1);
  return p;
}
const easeInOut = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
function cameraFor(B, t, u) {
  const { shot, chars, info, items } = B;
  const focus = B.focus; let framing = shot.framing || 'wide';
  if (PRO && framing === 'wide' && chars.length === 1 && !items.length) framing = 'medium';   // « pro » : un seul perso → on le filme de près (référence : perso ≈ 40 % de la hauteur)
  if (framing === 'insert' && !items.length && focus) framing = 'medium';   // objet tenu : plan taille, l'objet levé près du visage
  let pos, target, fov = 40;
  const hp = focus ? headPos(focus) : V(0, 1.4, 0);
  const yaw = focus ? focus.root.rotation.y : 0;
  const dir = V(Math.sin(yaw), 0, Math.cos(yaw));
  const side = V(Math.cos(yaw), 0, -Math.sin(yaw));
  const R = (hash((shot.cam_seed ?? shot._i) + ':' + framing) % 100) / 100 - 0.5;   // cam_seed : même placement que le plan d'avant (raccord dans l'axe)   // variation d'angle propre au plan
  const small = info.key === 'car';
  const lying = (c) => c && isLying(c.action);
  if (framing === 'pov' && focus) {   // vue subjective : caméra dans les yeux, regard vers les autres (ou vers le fond du décor)
    const eye = headPos(focus).add(V(0, 0.02, 0)); pos = eye;
    const others = chars.filter(c => c !== focus);
    const lookAt = shot.pov_look && chars.find(c => c.spec && c.spec.role === shot.pov_look);
    if (CONTINUITY && lookAt) { target = headPos(lookAt); target.y -= 0.1; }
    else if (CONTINUITY) target = eye.clone().add(V(0, -1.0, 3));   // assis à sa table : on regarde vers le tableau, sa table en bas de l'image
    else if (others.length) { target = others.map(c => headPos(c)).reduce((a, p) => a.add(p), V(0, 0, 0)).multiplyScalar(1 / others.length); target.y -= 0.12; }
    else if (items.length) { target = new THREE.Box3().setFromObject(items[0]).getCenter(V(0, 0, 0)); }
    else target = eye.clone().add(V(0, -0.25, -2));
    fov = 66;
  } else if (focus && lying(focus) && framing !== 'insert' && framing !== 'wide') {
    // personnage allongé : vue de dessus sur le visage (jamais depuis les pieds)
    // (adulte : tête plus grosse → caméra plus haute, presque à la verticale, front en haut de l'image)
    const up = ({ extreme: 0.75, closeup: 1.05, medium: 1.5, over_shoulder: 1.3 }[framing] || 1.3) * (focus.scale < 0.9 ? 1 : 1.55);
    target = hp.clone(); pos = hp.clone().add(V(R * 0.3, up, up * 0.2)); fov = 42;
  } else if (chars.some(lying) && (framing === 'wide' || !focus)) {
    const pts = chars.map(c => headPos(c)); const c = pts.reduce((a, p) => a.add(p), V(0, 0, 0)).multiplyScalar(1 / pts.length);
    target = c.clone().add(V(0, 0, 0.35)); pos = c.clone().add(V(R * 0.6, 2.3, 1.7)); fov = 55;
  } else if (small && focus && framing !== 'insert') {
    // intérieur de voiture : caméra toujours côté pare-brise (comme la référence), jamais derrière les têtes
    const sx = Math.sign(hp.x) || 1;
    if (framing === 'wide') { pos = V(R * 0.25, 1.32, 1.38); target = V(0, 1.0, 0.0); fov = 66; }
    else if (framing === 'medium') { pos = V(hp.x * 0.4 - sx * 0.15, hp.y + 0.05, 1.38); target = hp.clone().add(V(0, -0.18, 0)); fov = 50; }
    else if (framing === 'over_shoulder') { const o = chars.find(c => c !== focus); const oh = o ? headPos(o) : V(-hp.x, hp.y, hp.z);
      pos = V(oh.x * 0.8, oh.y + 0.1, Math.min(oh.z + 0.75, 1.4)); target = hp.clone(); fov = 58; }
    else if (framing === 'extreme') { pos = hp.clone().add(V(0, 0.02, 0.55)); target = hp.clone(); fov = 32; }
    else { pos = V(hp.x * 0.7, hp.y + 0.03, Math.min(hp.z + 1.0, 1.4)); target = hp.clone().add(V(0, -0.08, 0)); fov = 56; }
  } else if ((framing === 'wide' || !focus) && !(framing === 'insert' && items.length)) {
    const pts = chars.length ? chars.map(c => headPos(c)) : [V(0, 1.2, 0)];
    const c = pts.reduce((a, p) => a.add(p), V(0, 0, 0)).multiplyScalar(1 / pts.length);
    const spread = Math.max(1.2, ...pts.map(p => Math.abs(p.x - c.x) * 2 + 0.8));
    if (small) { pos = V(R * 0.3, 1.05, 1.25); target = V(c.x * 0.5, 0.85, c.z); fov = 68; }
    else if (LOOK_TOI) { const dist = Math.min(spread * 0.7 + 1.3, 3.4); pos = V(c.x + R * 1.3, c.y + 0.12, c.z + dist); target = V(c.x, c.y - 0.3, c.z - 0.5); fov = 58; }   // plan large TOI : caméra à hauteur d'élève, persos grands, la classe derrière
    else { const dist = spread * 1.25 + 1.6; pos = V(c.x + R * 1.6, c.y + 0.55, c.z + dist); target = V(c.x, c.y - 0.35, c.z); fov = 52; }
  } else if (framing === 'medium') {
    target = hp.clone().add(V(0, -0.35, 0)); pos = target.clone().add(dir.clone().multiplyScalar(small ? 1.0 : LOOK_TOI ? 2.25 : 2.7)).add(side.clone().multiplyScalar(typeof shot.side === 'number' ? shot.side : R * 0.9)).add(V(0, 0.15, 0)); fov = small ? 55 : 40;
  } else if (framing === 'closeup') {
    target = hp.clone().add(V(0, -0.05, 0)); target.y -= 0.12; pos = hp.clone().add(dir.clone().multiplyScalar(small ? 0.8 : LOOK_TOI ? 1.3 : 1.85)).add(side.clone().multiplyScalar(R * 0.7)).add(V(0, 0.08, 0)); fov = small ? 45 : 36;
  } else if (framing === 'extreme') {
    target = hp.clone().add(V(0, 0.02, 0)); pos = hp.clone().add(dir.clone().multiplyScalar(1.0)).add(V(0, 0.02, 0)); fov = 30;
  } else if (framing === 'over_shoulder') {
    const other = chars.find(c => c !== focus && !c.spec._cast) || chars.find(c => c !== focus);
    const facesOther = other && dir.dot(headPos(other).sub(hp).setY(0).normalize()) > 0.2;
    if (other && facesOther) { const oh = headPos(other); const away = oh.clone().sub(hp).setY(0).normalize(); const perp = V(-away.z, 0, away.x);
      if (perp.dot(dir) < 0) perp.negate();
      pos = oh.clone().add(away.multiplyScalar(0.9)).add(perp.multiplyScalar(0.75)).add(V(0, 0.2, 0)); target = hp.clone().add(V(0, -0.1, 0)); fov = 42; }
    else { target = hp.clone().add(V(0, -0.15, 0)); pos = hp.clone().add(dir.clone().multiplyScalar(2.0)).add(side.clone().multiplyScalar(0.5)).add(V(0, 0.1, 0)); fov = 38; }
  } else if (framing === 'insert') {
    // gros plan sur l'objet : distance selon sa taille (un chewing-gum ou un dinosaure restent bien cadrés)
    const it = items[0] || (focus && focus.held);
    let size = 0.25;
    if (it) { it.updateWorldMatrix(true, true); const bb = new THREE.Box3().setFromObject(it); const sz = bb.getSize(V(0, 0, 0)); size = Math.max(0.06, sz.x, sz.y, sz.z); target = bb.getCenter(V(0, 0, 0)); }
    else { target = new THREE.Vector3(); (focus ? focus.arms[1].hand : scene).getWorldPosition(target); }
    const dist = clamp(size * (size > 1 ? 1.6 : 2.6), 0.32, 8.0);   // une voiture ou un arbre reste entier dans le cadre
    const heldBy = focus && it && it === focus.held;
    const off = heldBy ? dir.clone().add(side.clone().multiplyScalar(R * 0.6)).add(V(0, 0.45, 0)) : V(R * 0.5, 0.55, 1);
    if (LOOK_TOI && it && it.userData.place === 'big') { off.set(R * 0.12, 0.08, 1); fov = 36; }   // style TOI : l'objet en face, plein cadre, la classe floue derrière
    pos = target.clone().add(off.normalize().multiplyScalar(heldBy ? Math.max(dist, 0.45) : dist)); fov = 40;
  } else { target = hp; pos = hp.clone().add(dir.multiplyScalar(1.5)); }
  // 11/12 angles de vue de la même salle (Bryan) : front = depuis le tableau face à la classe, back = du fond vers le tableau (élèves de dos),
  // window / door = de côté, three_left / three_right = 3/4, low = contre-plongée, high = plongée ; ou un angle en degrés
  if (shot.aim && framing !== 'pov') { const [ax, ay2, az] = shot.aim; target.add(V(ax, ay2, az)); pos.add(V(ax, ay2, az)); }   // 11/12 recadrage fin (calibrage TOI)
  if (shot.dist && framing !== 'pov') pos = target.clone().add(pos.clone().sub(target).multiplyScalar(shot.dist));
  if (shot.angle && framing !== 'pov') {
    const ANG = { front: [0, 0], board: [0, 0], back: [Math.PI, 0.3], window: [-1.25, 0.05], door: [1.25, 0.05], three_left: [-0.6, 0], three_right: [0.6, 0], low: [0, -0.5], high: [0, 0.9], table: [0, 0], top: [0, 2.2] };
    const [ay, dy] = ANG[shot.angle] || [(+shot.angle || 0) * Math.PI / 180, 0];
    const off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), ay); pos = target.clone().add(off); pos.y = Math.max(0.35, pos.y + dy);
    if (shot.angle === 'low') target.y += 0.12; if (shot.angle === 'high') target.y -= 0.1;
    if (shot.angle === 'table') { pos = target.clone().add(pos.clone().sub(target).multiplyScalar(0.78)); pos.y = Math.max(0.7, target.y - 0.2); target.y -= 0.02; }   // 13/12 à hauteur de table, on regarde les visages un peu d'en bas
    if (shot.angle === 'top') target.y -= 0.35;   // 13/12 grande plongée
  }
  // 11/12 calibrage : caméra posée à la main (cam_pos = position, cam_look = point visé, cam_fov), comme un vrai plan de TOI
  if (shot.cam_pos) { pos = V(...shot.cam_pos); if (shot.cam_look) target = V(...shot.cam_look); if (shot.cam_fov) fov = shot.cam_fov;
    if (focus && typeof shot.cam_head === 'number' && shot.cam_look) { const dy = Math.max(-0.4, Math.min(0.4, hp.y - shot.cam_head)); pos.y += dy; target.y += dy; } }   // 14/12 cadrage calé sur la VRAIE tête dessinée (taille, dos voûté) : jamais menton ou crâne coupé
  // personne ne bouche le sujet : si une tête est entre la caméra et le sujet (ou collée à l'objectif), on décale l'angle
  if (CONTINUITY && framing !== 'pov' && framing !== 'over_shoulder' && focus && !shot.cam_pos) {
    const all = [...chars, ...(B.extras || [])].filter(c => c !== focus && !c.pov && !(B.cull && B.cull.has(c)) && !(c.spec && (shot.hide || []).includes(c.spec.role)) && !(c.spec && c.spec._cast && LOOK_TOI));   // 12/12 un perso de décor qui gêne est écarté (cull) plutôt que de tourner la caméra   // 11/12 : pas l'état visible du plan d'avant (sinon la 1re image du plan a une autre caméra)
    const blocked = (p) => all.some(c => { const h = headPos(c), seg = target.clone().sub(p), L = seg.length(); seg.normalize();
      const k = h.clone().sub(p).dot(seg); if (k < 0.05 || k > L - 0.45) return false;
      const lat = h.clone().sub(p).sub(seg.clone().multiplyScalar(k)).length(); return lat < 0.3 * c.scale + 0.12 || p.distanceTo(h) < 0.75; });
    if (blocked(pos)) { const off0 = pos.clone().sub(target);
      for (const [a, dy] of [[0.3, 0.1], [-0.3, 0.1], [0.55, 0.2], [-0.55, 0.2], [0, 0.45], [0.8, 0.3], [-0.8, 0.3], [0, 0.8]]) {
        const p = target.clone().add(off0.clone().applyAxisAngle(V(0, 1, 0), a)); p.y += dy; if (!blocked(p)) { pos = p; break; } } }
  }
  // mouvements de caméra
  const cam = shot.camera || 'static';
  const k = ease(u);
  if (cam === 'locked') { /* 12/12 plan fixe (TOI : tableau filmé de face, sans travelling) */ }
  // 13/12 mouvements « film » (relevé plan par plan de TOI « toutes les langues ») : la caméra raconte, sur tout le plan
  else if (cam === 'crane_down' || cam === 'crane_up') {   // grue : vue d'en haut sur tout le lieu → descente jusqu'au sujet (ou l'inverse)
    const kk = easeInOut(cam === 'crane_down' ? u : 1 - u), off = pos.clone().sub(target), L = off.length();
    const up = shot.crane_h ?? 2.2, back = shot.crane_back ?? 2.4;
    const p0 = target.clone().add(off.clone().setY(0).normalize().multiplyScalar(L * back)).add(V(0, up, 0));
    const t0 = target.clone().add(V(0, -0.6, 0)).add(off.clone().setY(0).normalize().multiplyScalar(-1.2));
    pos = p0.lerp(pos, kk); target = t0.lerp(target, kk); fov = lerp(Math.max(fov, 52), fov, kk);
  } else if (cam === 'truck_left' || cam === 'truck_right') {   // travelling latéral : caméra ET visée glissent ensemble (parallaxe des avant-plans)
    const s = (cam === 'truck_left' ? -1 : 1) * (shot.truck ?? 0.9), d = side.clone().setY(0).normalize().multiplyScalar(s * lerp(-0.5, 0.5, easeInOut(u)));
    pos.add(d); target.add(d.multiplyScalar(0.85));
  } else if (cam === 'orbit_left' || cam === 'orbit_right') {   // arc autour du sujet (~50°)
    const a = (cam === 'orbit_left' ? 1 : -1) * lerp(-0.45, 0.45, easeInOut(u)) * (shot.orbit ?? 1); const off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), a); pos = target.clone().add(off);
  } else if (cam === 'push_far') {   // avancée franche : de 2,3 fois plus loin jusqu'au cadrage
    const off = pos.clone().sub(target), R = B.info && !B.info.outdoor && B.info.room;
    let f0 = shot.push ?? 1.9, lift = 0.75;
    if (R) { lift = Math.min(lift, Math.max(0, R.h - 1.0 - pos.y));   // 14/12 v3 : départ collé au plafond / dans la hotte → jamais à moins d'1 m du plafond
      for (; f0 > 1.05; f0 -= 0.1) { const q = target.clone().add(off.clone().multiplyScalar(f0)); if (Math.abs(q.x) < R.w / 2 - 0.9 && Math.abs(q.z) < R.d / 2 - 0.9) break; } }   // ni contre un mur du fond (meubles, hotte)
    pos = target.clone().add(off.multiplyScalar(lerp(f0, 1, easeInOut(u)))); pos.y += lerp(lift, 0, easeInOut(u));   // part d'au-dessus des têtes (jamais dans un perso)
  } else if (cam === 'path' && Array.isArray(shot.cam_path) && shot.cam_path.length > 1) {   // trajet posé à la main [{t, pos, look, fov}] (t de 0 à 1)
    const P = shot.cam_path; let i = 0; while (i < P.length - 2 && u > P[i + 1].t) i++;
    const a = P[i], b = P[i + 1], uu = clamp((u - a.t) / Math.max(1e-3, b.t - a.t)), kk = shot.path_ease === 'inout' ? easeInOut(uu) : 0.45 * uu + 0.55 * easeInOut(uu);   // 14/12 TOI : la caméra bouge dès la 1re image (pas de départ arrêté)
    pos = V(...a.pos).lerp(V(...b.pos), kk); target = V(...a.look).lerp(V(...b.look), kk); fov = lerp(a.fov ?? fov, b.fov ?? fov, kk);
  }
  else if (cam === 'zoom_in') fov *= lerp(1.12, 0.82, k); else if (cam === 'zoom_out') fov *= lerp(0.8, 1.12, k);
  else if (cam === 'pan_left' || cam === 'pan_right') { const a = (cam === 'pan_left' ? 1 : -1) * lerp(-0.18, 0.18, k); const off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), a); pos = target.clone().add(off); }
  else if (cam === 'tilt_up') target.y += lerp(-0.5, 0.2, k);
  else if (LOOK_TOI) { const A = CONTINUITY ? 0.45 : 1, off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), (R > 0 ? 1 : -1) * lerp(-0.13, 0.13, k) * A); pos = target.clone().add(off.multiplyScalar(lerp(1 + 0.14 * A, 1 - 0.12 * A, k))); pos.y += lerp(0.06, -0.04, k) * A; }   // 11/12 réaliste : glissé plus doux (mesuré sur TOI)   // style TOI : travelling plus ample, l'image bouge tout le temps
  else { const off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), (R > 0 ? 1 : -1) * lerp(-0.06, 0.06, k)); pos = target.clone().add(off.multiplyScalar(lerp(1.08, 0.93, k))); }   // travelling avant + léger arc : chaque plan bouge (01/12)
  if (PRO && framing !== 'insert') {
    // caméra qui ne s'arrête jamais : orbite autour du sujet + travelling, sens alterné d'un plan à l'autre ;
    // 1 plan serré sur 2 en contre-plongée (le perso domine l'image), comme la référence
    const sgn = shot._i % 2 ? 1 : -1, wideish = framing === 'wide';
    const off = pos.clone().sub(target); off.applyAxisAngle(V(0, 1, 0), sgn * lerp(-1, 1, u) * (wideish ? 0.3 : 0.42));
    off.multiplyScalar(lerp(1.02, 0.84, u));
    if (!wideish && shot._i % 2 === 0 && !lying(focus)) { const d = off.length(); off.y -= d * 0.28; target.y += 0.12; }
    pos = target.clone().add(off);
    if (!info.outdoor) pos.y = Math.max(pos.y, 1.0);   // contre-plongée, mais jamais sous le plateau d'une table (09/12)
  } else if (PRO) { const off = pos.clone().sub(target); pos = target.clone().add(off.multiplyScalar(lerp(1.15, 0.85, u))); }
  if (post) {   // arrivée du plan en « coup de caméra » qui se pose (ease-out ~8 images, mesuré sur la référence)
    const ts = t - shot.start, kk = 1 - easeOut(clamp(ts / 0.34));
    if (PRO) {   // arrivée en coup de fouet (0,3 s) + flou de vitesse ; et départ (0,22 s) qui file dans le même sens :
      // les deux mouvements s'enchaînent, la coupe se lit comme UN seul mouvement de caméra (référence : pas de coupe sèche)
      const dIn = shot._i % 2 ? 1 : -1, nxt = shots[shot._i + 1];
      const kw = shot._i > 0 ? 1 - easeOut(clamp(ts / 0.3)) : 0;
      const te = shot.end - t, ko = nxt && !nxt.big ? Math.pow(clamp(1 - te / 0.22), 2) : 0;
      const off = pos.clone().sub(target);
      if (kw > 0) pos.add(off.clone().multiplyScalar(0.25 * kw)).add(side.clone().multiplyScalar(dIn * 0.9 * kw));
      if (ko > 0) pos.add(off.clone().multiplyScalar(-0.12 * ko)).add(side.clone().multiplyScalar(dIn * 0.9 * ko));
      B.whip = Math.max(kw, ko); B.whipDir = ko > kw ? -dIn : dIn; }
    else if (kk > 0 && shot._i > 0 && cam !== 'locked') { const off = pos.clone().sub(target); pos.add(off.multiplyScalar(0.09 * kk)).add(side.clone().multiplyScalar(R * 0.12 * kk)); }
  }
  if (PRO) { const b = beatAt(t); if (b.i >= 0 && b.s >= shot.start) fov *= 1 - (b.kw ? 0.06 : 0.025) * Math.exp(-b.k * 9); }   // petit coup de zoom sur chaque mot (plus fort sur les mots-clés)
  const sh = cam === 'shake' ? 0.035 * Math.exp(-u * 3) : 0;
  const hh = framing === 'pov' ? 2.0 : PRO ? 2.2 : 1;   // vue subjective : caméra « à l'épaule » plus vivante (respiration, petits pas)
  const shk = shot.cam_shake ?? 1;   // 12/12 gros plan de mains : caméra à 25 cm, presque pas de tremblé
  pos.add(V(noise(t, 11) * (LOOK_TOI ? 0.03 : 0.012) * hh * shk + Math.sin(t * 47) * sh, noise(t, 17) * (LOOK_TOI ? 0.022 : 0.01) * hh * shk + Math.sin(t * 53) * sh + (framing === 'pov' ? Math.sin(t * 2.1) * 0.012 : 0), 0));
  const d0 = pos.distanceTo(target);
  clampCam(pos, info);
  { const d1 = pos.distanceTo(target); if (d1 > 0.05 && d1 < d0 * 0.97) fov = Math.min(95, 2 * Math.atan(Math.tan(fov * Math.PI / 360) * d0 / d1) * 180 / Math.PI); }   // caméra bloquée par un mur : on élargit le champ au lieu de coller la tête (01/12)
  // jamais de caméra à l'intérieur d'une tête
  for (const c of chars) { if (c.pov) continue; const h = headPos(c), r = 0.4 * c.scale + 0.12, d = pos.distanceTo(h);
    if (d < r) { const out = pos.clone().sub(h); if (out.lengthSq() < 1e-6) out.set(0, 0, 1); pos = h.clone().add(out.normalize().multiplyScalar(r)); } }
  if (RW < RH) {   // vertical 9:16 (Shorts) : champ élargi selon le cadrage pour garder les personnages entiers
    const k = SPEC.look === 'toi' && SPEC.short   // 14/12 Shorts du moteur des longues : cadrages plus serrés (le visage remplit l'écran du téléphone)
      ? ({ wide: 1.55, medium: 1.3, over_shoulder: 1.35, closeup: 1.25, extreme: 1.45, insert: 1.4 }[framing] || 1.3)
      : ({ wide: 1.7, medium: 1.6, over_shoulder: 1.6, closeup: 1.6, extreme: 1.75, insert: 1.5 }[framing] || 1.6);   // gros plan : on garde les épaules (moins de « grosse tête »)
    fov = Math.min(105, 2 * Math.atan(Math.tan(fov * Math.PI / 360) * k) * 180 / Math.PI);
  }
  camera.position.copy(pos); camera.lookAt(target); camera.fov = fov; camera.updateProjectionMatrix();
  if (post) {   // inclinaison légère (2-4°) sur les plans serrés ou dramatiques, comme la référence (rolls 4-5°)
    const drama = ['danger', 'gloomy', 'night'].includes(shot.mood || '') || cam === 'shake';
    const tight = ['closeup', 'extreme', 'over_shoulder'].includes(framing);
    if (drama || (tight && Math.abs(R) > 0.2)) camera.rotateZ((R >= 0 ? 1 : -1) * (drama ? 0.065 : 0.042) * (0.7 + 0.3 * ease(u)));
  }
}

// 14/12 familles de gestes pour le jeu automatique (debout / assis ; parole / écoute)
const POINTY = new Set(['point', 'hand_out', 'point_at']);   // gestes DIRIGÉS vers quelqu'un
const ACT_POOLS = { d_talk: ['talk', 'present', 'palms_low', 'point', 'shrug', 'talk', 'point_self', 'count'], d_listen: ['idle', 'hips', 'arms_crossed', 'clasp', 'fid_rub', 'fid_strings'],
  s_talk: ['sit_talk', 'talk', 'fid_tap', 'shrug', 'fid_chin'] };
const ACT_FACE = new Set(['talk', 'sit_talk', 'point', 'shrug', 'fid_chin', 'fid_rub']);   // gestes où la main droite passe près du visage
const HAND_FACE = new Set(['hair', 'fid_chin', 'fid_rub', 'think', 'facepalm', 'ear_tug', 'drink', 'phone']);
const ACT_FAM = {}; for (const a of ACT_POOLS.d_talk) ACT_FAM['d:' + a] = 'd_talk'; for (const a of ACT_POOLS.d_listen) ACT_FAM['d:' + a] = 'd_listen'; for (const a of ACT_POOLS.s_talk) ACT_FAM['s:' + a] = 's_talk';
// 14/12 IMAGE d'un objet de la bibliothèque, pour le dessiner dans la main d'un perso 2D (rendu une fois, hors écran, mis en cache)
const SPRITES = new Map();
window.__propSprite = {
  has: (n) => !!n && (n in PROPS || n in PROP_ALIASES),
  get(n) {
    if (SPRITES.has(n)) return SPRITES.get(n);
    let out = null;
    try {
      const obj = makeProp(n); if (obj.userData.missing) throw new Error('missing');
      const sc = new THREE.Scene(); sc.add(new THREE.AmbientLight(0xffffff, 1.6)); const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(1, 2, 3); sc.add(dl);
      const box = new THREE.Box3().setFromObject(obj), sz = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3());
      obj.position.sub(ctr); sc.add(obj);
      const r = Math.max(sz.x, sz.y, sz.z) * 0.62 || 0.1, cam = new THREE.OrthographicCamera(-r, r, r, -r, 0.01, 20); const flat = sz.y < 0.35 * Math.max(sz.x, sz.z); cam.position.set(0, flat ? 4.6 : r * 0.35, flat ? 1.9 : 5); cam.lookAt(0, 0, 0);   // objet plat (poêle, lettre) : vu de dessus en biais
      const N = 256, rt = new THREE.WebGLRenderTarget(N, N); const prevBg = sc.background; renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(sc, cam); renderer.setRenderTarget(null);
      const px = new Uint8Array(N * N * 4); renderer.readRenderTargetPixels(rt, 0, 0, N, N, px); rt.dispose(); void prevBg;
      const cv = document.createElement('canvas'); cv.width = cv.height = N; const cx = cv.getContext('2d'), im = cx.createImageData(N, N);
      for (let y = 0; y < N; y++) im.data.set(px.subarray((N - 1 - y) * N * 4, (N - y) * N * 4), y * N * 4); cx.putImageData(im, 0, 0);
      out = { img: cv, w: 2 * r, h: 2 * r };   // taille réelle (m) du carré de l'image
    } catch (e) { out = null; }
    SPRITES.set(n, out); return out;
  },
};

// ------------------------------------------------------------------ animation d'un plan
function animate(B, t) {
  updateBoard(t);
  const { shot, chars, items, info } = B;
  const dur = Math.max(0.3, shot.end - shot.start), tShot = t - shot.start, u = clamp(tShot / dur);
  chars.forEach((ch, i) => {
    let action = ch.action; const mv = ch.spec.move || '';
    if (Array.isArray(ch.spec.seq)) for (const [at, a] of ch.spec.seq) if (tShot >= at) action = a;   // 11/12 enchaînement de poses dans le plan [[t, action], …]
    // 14/12 Bryan « le moteur n'est pas au point » : chez TOI un perso ne tient JAMAIS une pose tout un plan (relevé image par image :
    // main sur la bouteille → main à la tempe → main tendue en 2 s). JEU AUTOMATIQUE : sans "seq" imposée, la pose de parole / d'écoute
    // change toutes les ~1 s (parole) ou ~1,7 s (écoute), dans la même famille de gestes. spec.still ou SPEC.acting === false pour couper.
    {   // 14/12 objet tenu (bouteille…) : jamais un geste qui amène la main au visage (la bouteille passait devant la tête de la mère)
      const held0 = ch.spec.holding || (ch.spec.hold && Object.values(ch.spec.hold).some(Boolean));
      if (held0 && HAND_FACE.has(action)) action = ch.seated ? 'fid_tap' : 'clasp'; }
    if (!ch.spec.seq && !ch.spec.still && !ch.spec.reach && !ch.spec.hold_seq && !ch.spec.path && SPEC.acting !== false && !ch.is3dExtra) {
      const fam = ACT_FAM[(ch.seated ? 's:' : 'd:') + action];
      if (fam) { const held = ch.spec.holding || (ch.spec.hold && Object.values(ch.spec.hold).some(Boolean));   // objet en main : jamais un geste qui le monte devant le visage
        let pool = held ? ACT_POOLS[fam].filter(a => !ACT_FACE.has(a)) : ACT_POOLS[fam];
        if (held && !ch.seated && ch.held) pool = ['present', 'coin_look', 'clasp', 'present'];   // 14/12 TOI : l'objet tenu JOUE (on le tend à l'autre, on le regarde, on le garde contre soi)
        const per = (fam.endsWith('talk') ? 2.1 : 3.0) + ((ch.seed || 0) * 0.37 % 1) * 0.6;   // 14/12 relevé image par image : TOI fait UN geste franc par ~3 s puis tient la pose ; nous en faisions 3-4 en 2 s (agité)
        const kb = Math.floor(tShot / per);
        if (kb > 0) { let j = Math.floor(Math.abs(Math.sin(kb * 91.7 + (ch.seed || 0) * 13.1)) * 1e4) % pool.length; if (pool[j] === ch._actPrev && kb !== ch._actK) j = (j + 1) % pool.length;
          if (kb !== ch._actK) { ch._actK = kb; ch._actPrev = pool[j]; } action = ch._actPrev; } else { ch._actK = 0; ch._actPrev = action; } } }
    let exprNow = null; if (Array.isArray(ch.spec.faces)) for (const [at, e] of ch.spec.faces) if (tShot >= at) exprNow = e;   // frise d'expressions [[t, expr], …]
    // 13/12 visage qui change de couleur pendant le plan (TOI : « rouge tomate », pâlir de peur) : flush [[t, 'red'|'pale'|'green'|'none', force 0-1], …], fondu 0,6 s
    ch.flushNow = null; if (Array.isArray(ch.spec.flush)) { let prev = { c: 'none', k: 0 }, cur = null, at0 = 0;
      for (const [at, c, kk] of ch.spec.flush) if (tShot >= at) { prev = cur || prev; cur = { c, k: kk ?? 0.8 }; at0 = at; }
      if (cur) { const f = clamp((tShot - at0) / 0.6); ch.flushNow = cur.c === 'none' ? (prev.c !== 'none' ? { c: prev.c, k: prev.k * (1 - f) } : null) : { c: cur.c, k: cur.k * f + (prev.c === cur.c ? prev.k * (1 - f) : 0) }; } }
    if (ch.noPoint && POINTY.has(action)) action = 'talk';   // 15/12 RÈGLE GÉNÉRALE : on ne montre jamais du doigt quelqu'un qui n'est pas dans l'image
    if (shot.framing === 'insert' && ch.held && !items.length && ['idle', 'talk', 'shrug', 'point'].includes(action)) action = 'phone';   // montrer l'objet tenu
    let p = ch.base.clone(); let yaw = ch.yaw;
    const W = info.small ? 1.2 : 3.2;
    if (mv === 'enter_left' || mv === 'enter_right') { const s = mv === 'enter_left' ? -1 : 1; const k = easeOut(clamp(tShot / Math.min(1.4, dur * 0.6))); p.x += s * W * (1 - k); if (k < 1) { action = 'walk'; yaw = -s * Math.PI / 2; } }
    if (mv === 'exit_left' || mv === 'exit_right') { const s = mv === 'exit_left' ? -1 : 1; const k = ease(clamp((u - 0.35) / 0.65)); p.x += s * W * k; if (k > 0) { action = 'walk'; yaw = s * Math.PI / 2; } }
    if (mv === 'cross') { p.x = lerp(-W, W, u); action = action === 'run' ? 'run' : 'walk'; yaw = Math.PI / 2; }
    if (mv === 'approach') { const k = ease(clamp(u / 0.7)); p.z += 0.8 * k; if (k < 1) action = 'walk'; }
    if (mv === 'drop_in') { const k = clamp(tShot / 0.5); p.y += (1 - easeBack(k)) * 2.5; }
    if (Array.isArray(ch.spec.path) && ch.spec.path.length) {   // 12/12 trajet [[t, [x, z]], …] : il MARCHE d'un point à l'autre (de profil), puis s'arrête face à sa cible
      const K = ch.spec.path; let q = K[0][1], mvg = null;
      for (let j = 0; j < K.length; j++) { if (tShot >= K[j][0]) q = K[j][1];
        if (j + 1 < K.length && tShot >= K[j][0] && tShot < K[j + 1][0]) { const k = (tShot - K[j][0]) / (K[j + 1][0] - K[j][0]), a0 = K[j][1], a1 = K[j + 1][1];
          q = [a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k]; if (Math.hypot(a1[0] - a0[0], a1[1] - a0[1]) > 0.05) mvg = Math.atan2(a1[0] - a0[0], a1[1] - a0[1]); } }
      p.x = q[0]; p.z = q[1]; if (mvg !== null) { action = 'walk'; yaw = mvg; }
      else if (typeof ch.spec.yaw_deg !== 'number') { const ft = ch.spec.face_to && chars.find(o => o !== ch && o.spec.role === ch.spec.face_to);
        if (ft) { const fp = ft.spec.path ? ft.root.position : ft.base; yaw = Math.atan2(fp.x - p.x, fp.z - p.z); } } }
    if (Array.isArray(ch.spec.y_path)) { const K = ch.spec.y_path; let v = K[0][1]; for (let j = 0; j < K.length; j++) { if (tShot >= K[j][0]) v = K[j][1]; if (j + 1 < K.length && tShot >= K[j][0] && tShot < K[j + 1][0]) v = K[j][1] + (K[j + 1][1] - K[j][1]) * (tShot - K[j][0]) / (K[j + 1][0] - K[j][0]); } p.y = v; }   // 13/12 monte / descend (échelle)
    if (Array.isArray(ch.spec.bend)) { const K = ch.spec.bend; let v = K[0][1]; for (let j = 0; j < K.length; j++) { if (tShot >= K[j][0]) v = K[j][1]; if (j + 1 < K.length && tShot >= K[j][0] && tShot < K[j + 1][0]) { const k = (tShot - K[j][0]) / (K[j + 1][0] - K[j][0]); v = K[j][1] + (K[j + 1][1] - K[j][1]) * k * k * (3 - 2 * k); } } ch.bendNow = v; }
    else ch.bendNow = typeof ch.spec.bend === 'number' ? ch.spec.bend : undefined;
    if (ch.spec.write_follow) {   // 12/12 Bryan : la prof se déplace avec le texte qu'elle écrit au tableau (TOI), sans téléporter
      const pw = boardPen(ch.spec.write_out ?? 0.45, ch.spec.write_dx ?? 0);
      if (pw) { const w0 = ch._wf; if (w0 && t >= w0.t && t - w0.t < 0.2) { const dt = t - w0.t, dx = pw.x - w0.x, dz = pw.z - w0.z, d = Math.hypot(dx, dz), kk = d > 1.8 * dt ? 1.8 * dt / d : 1; ch._wf = { x: w0.x + dx * kk, z: w0.z + dz * kk, t }; }
        else ch._wf = { x: pw.x, z: pw.z, t }; p.x = ch._wf.x; p.z = ch._wf.z; } }
    // 14/12 TOI : les persos ne restent pas plantés, ils se DÉPLACENT dans le cadre. Le sujet debout d'un plan de 2 s ou plus
    // fait un pas (jusqu'à 40 cm, 0,55 s, jambes qui marchent) vers celui à qui il parle, une fois sur deux environ. spec.still / SPEC.acting === false pour couper.
    if (ch === B.focus && !ch.seated && !ch.spec.path && !ch.spec.reach && !ch.spec.still && !ch.lying && SPEC.acting !== false && ch.spec.face_to && dur >= 2.0
        && !['wide', 'insert', 'pov', 'extreme'].includes(shot.framing)) {
      const ft = chars.find(o => o !== ch && o.spec.role === ch.spec.face_to), h = Math.abs(Math.sin((ch.seed || 0) * 17.3 + shot.start * 3.1)) * 1e4 % 1;
      if (ft && !ch.noPoint && ch.spec.step !== false && (h < 0.6 || ch.spec.step)) {   // 15/12 jamais un pas vers quelqu'un qui n'est pas dans l'image (le héros glissait devant le visage de Mamie)
        const fp = ft.base, dx = fp.x - p.x, dz = fp.z - p.z, dl = Math.hypot(dx, dz); let st = Math.min(0.25, dl - 0.8);
        { const nx = p.x + dx / dl * st, nz = p.z + dz / dl * st, cx = nx - camera.position.x, cz = nz - camera.position.z, cl = Math.hypot(cx, cz) || 1;   // 15/12 vu de la caméra, le pas ne colle JAMAIS sa tête à celle de l'autre (Mamie derrière le héros)
          if (Math.abs((fp.x - nx) * cz / cl - (fp.z - nz) * cx / cl) < 0.62 * Math.max(ch.scale || 1, ft.scale || 1)) st = 0; }
        if (st > 0.05) { const t0 = dur * (0.25 + 0.3 * h), q = clamp((tShot - t0) / 0.55), e = q * q * (3 - 2 * q);
          p.x += dx / dl * st * e; p.z += dz / dl * st * e; if (q > 0 && q < 1) action = 'walk'; } } }
    const frozen = shot.mood === 'frozen' && ch.spec.role !== 'hero' && !ch.spec.moving;   // temps figé : les autres restent en suspens
    if (frozen) { p = ch.base.clone(); yaw = ch.yaw; if (mv === 'cross') p.x = lerp(-W, W, 0.4); }
    // 14/12 TOI : le sujet d'un plan serré s'APPROCHE de nous / recule un peu pendant le plan (il se penche pour parler, se redresse).
    // Toutes les ~2 s un nouvel écart vers la caméra (0 à 15 cm debout, 7 cm assis), atteint en 0,4 s. spec.still ou SPEC.acting === false pour couper.
    if (!frozen && ch === B.focus && !ch.spec.holding && !ch.spec.path && !ch.spec.reach && !ch.spec.still && SPEC.acting !== false && ['medium', 'closeup', 'over_shoulder'].includes(shot.framing)) {
      const cp = shot.cam_pos ? new THREE.Vector3(...shot.cam_pos) : camera.position, dx = cp.x - p.x, dz = cp.z - p.z, dl = Math.hypot(dx, dz);
      if (dl > 0.6) { const sd = (ch.seed || 0) * 3.7, per = 2.0 + (sd % 1) * 0.6, k = Math.floor(tShot / per);
        const f = (j) => j <= 0 ? 0 : [0.6, 1, 0.25, 0.8, 0][Math.floor(Math.abs(Math.sin(j * 51.3 + sd)) * 1e4) % 5];
        const q = Math.min(1, (tShot - k * per) / 0.4), e = q * q * (3 - 2 * q), lean = (f(k - 1) + (f(k) - f(k - 1)) * e) * (ch.seated ? 0.07 : 0.15) * Math.min(1, dl / 2);
        p.x += dx / dl * lean; p.z += dz / dl * lean; } }
    ch.root.position.copy(p); ch.root.rotation.y = yaw;
    {   // 12/12 "reach": { arm, at: [x,y,z], w: [[t, poids]…] } (main qui rejoint un point) ; "hold_seq": [[t, {left, right}]] (qui tient la pièce, à l'image près)
      const RS = ch.spec.reach; if (RS) { const K = RS.w || [[0, 1]]; let w = K[0][1]; for (let j = 0; j < K.length; j++) { if (tShot >= K[j][0]) w = K[j][1]; if (j + 1 < K.length && tShot >= K[j][0] && tShot < K[j + 1][0]) { const q = (tShot - K[j][0]) / (K[j + 1][0] - K[j][0]); w = K[j][1] + (K[j + 1][1] - K[j][1]) * q * q * (3 - 2 * q); } }
        ch.reachNow = { i: RS.arm === 'left' ? 0 : 1, auto: RS.arm === 'auto', at: RS.at, w }; } else ch.reachNow = null;
      let hn = null; if (Array.isArray(ch.spec.hold_seq)) for (const [at, v] of ch.spec.hold_seq) if (tShot >= at) hn = v; ch.holdNow = hn;
      ch.tShot = tShot;
      ch._holdOff = (ch.spec.holding_from !== undefined && tShot < ch.spec.holding_from) || (ch.spec.holding_until !== undefined && tShot >= ch.spec.holding_until); }   // objet pris / lâché pendant le plan
    const speaking = !frozen && (action === 'talk' || action === 'sit_talk');
    // 12/12 lèvres calées sur la VRAIE voix : SPEC.speech[role] = { t0, fps, env: "0359…" } (ouverture 0-9 par image, tirée de l'audio)
    const SP = SPEC.speech && ch.spec.role && SPEC.speech[ch.spec.role]; let talkOpen;
    if (SP && !frozen) { const j = Math.floor((t - SP.t0) * SP.fps); talkOpen = j >= 0 && j < SP.env.length ? (+SP.env[j]) / 9 : 0; }
    ch._st = { act: action, expr: exprNow, talk: talkOpen ?? (speaking ? -1 : 0), flush: ch.flushNow, seated: !!ch.seated };   // 18/12 état lu par export_blender.js
    if (ch.is2d) pose2d(ch, action, frozen ? shot.start + 0.37 : t, { beat: PRO && !frozen ? beatAt(t) : null, env: PRO ? envAt(t) : 0, talkOpen, expr: exprNow, u: frozen ? 0.3 : u, shrinkTo: ch.spec.shrink_to, seated: ch.seated && !['walk', 'run'].includes(action),
      lieY: info.bed && (isLying(action) || Math.abs(ch.base.x - info.bed[0]) < 1) ? info.bed[1] : 0.12 }); else pose(ch, action, frozen ? shot.start + 0.37 : t, frozen ? 0.3 : u, { seated: ch.seated && !['walk', 'run'].includes(action), seatY: ch.seatY, speaking,
      lieY: info.bed && (isLying(action) || Math.abs(ch.base.x - info.bed[0]) < 1) ? info.bed[1] : 0.12, lieZ: info.bed ? -0.75 : 0.55 });
    if (isLying(action) && info.bed) {   // plusieurs personnes couchées : côte à côte sur le lit
      const ly = chars.filter(c => isLying(c.spec.action)); const li = ly.indexOf(ch);
      ch.root.position.set(info.bed[0] + (li - (ly.length - 1) / 2) * 0.62, 0, info.bed[2] + (info.bedZ ?? 0.55)); ch.root.rotation.y = 0; }
  });
  (B.extras || []).forEach((e, i) => {
    if (e.swim) {   // 13/12 le nageur avance le long de sa ligne (aller-retour lent, sans téléportation), monte et descend un peu, éclabousse quand une main entre dans l'eau
      const S2 = e.swim, q = Math.sin(t * S2.sp / S2.amp + S2.ph); e.swimDir = Math.cos(t * S2.sp / S2.amp + S2.ph) >= 0 ? 1 : -1; e.root.position.set(e.base.x, e.base.y + Math.sin(t * 5 + S2.ph) * 0.025, S2.z0 + q * S2.amp);
      const wy = info.waterY ?? (e.base.y + 0.95), ph = (t + i * 0.37) * 5.0 + e.seed;
      e.clipY = 975 - (wy - e.root.position.y) / (0.00216 * (e.root.scale.y || 1)) + 6;   // 13/12 ce qui est sous l'eau n'est pas dessiné (la carte a une profondeur constante, l'eau ne la cachait pas)
      e.splash.children.forEach(m => { const k = m.userData.k, side = k < 4 ? -1 : 1, arm = side < 0 ? ph : ph + Math.PI, a = (Math.sin(arm - 0.6) + 1) / 2;   // gerbe juste après l'entrée de la main
        const life = Math.max(0, -Math.sin(arm)) ** 0.7; m.visible = false; m.scale.setScalar(0.4 + life);   // 13/12 la mousse est dessinée avec le nageur
        m.position.set(e.root.position.x + side * (0.32 + (k % 4) * 0.06), wy + 0.04 + life * 0.12 * ((k % 3) + 1) / 2, e.root.position.z + 0.12 + (k % 2) * 0.08); m.material.opacity = 0.85 * life; }); }
    pose2d(e, e.action, t + i * 0.37, { u, seated: e.seated });
    if (e.swim) e.head.position.y = ((info.waterY ?? (e.base.y + 0.95)) + 0.12 - e.root.position.y) / (e.root.scale.y || 1); });   // badge juste au-dessus du bonnet
  { const fz = shot.mood === 'frozen'; const T = fz ? shot.start + 0.6 : t, TS = fz ? 0.6 : tShot, U = fz ? 0.35 : u;   // temps figé : objets en suspens
  for (const p of items) {
    const b = p.userData.base, k = p.userData.k, pl = p.userData.place;
    if (pl === 'above_head' || pl === 'float') p.position.set(b.x, 2.2 + Math.sin(T * 2 + k) * 0.06, b.z);
    else if (pl === 'pop' || pl === 'big') { const s = easeBack(clamp(TS * 3)) * (pl === 'big' ? 3 * (p.userData.bigScale || 1) : 2); p.scale.setScalar(s); p.position.set(b.x, (LOOK_TOI && pl === 'big' ? 1.35 : 1.1) - (pl === 'big' ? (p.userData.bigDrop || 0) : 0), b.z + 0.7); p.rotation.y = Math.sin(T * 1.5) * (p.userData.bigSwing ?? 0.4); if (p.userData.flat) p.rotation.x = LOOK_TOI ? 1.45 : 1.3; else if (p.userData.slab) p.rotation.x = 1.05; }   // objet plat (copie, lettre) redressé face caméra
    else if (pl === 'rise') p.position.set(b.x, lerp(0.2, 2.2, ease(U)), b.z + 0.4);
    else if (pl === 'fall') p.position.set(b.x, Math.max(0, 3 - TS * 4), b.z + 0.4);
    else if (pl === 'orbit') { const a = T * 2 + k * 2; p.position.set(b.x + Math.cos(a) * 0.7, 1.6, b.z + Math.sin(a) * 0.7); }
    else if (pl === 'fly_across' || pl === 'fly_across_left') { const s = pl === 'fly_across' ? 1 : -1; p.position.set(lerp(-4 * s, 4 * s, U), 1.8, b.z - 0.5); }
    else if (pl === 'drive_across') { p.position.set(lerp(-14, 14, U), 0, (info.outdoor ? -1.7 : b.z - 3)); p.rotation.y = 0; }
    if (p.userData.tick) p.userData.tick(T);   // objets animés (feu de camp, hélico…)
  }
  }
  for (const a of B.acts || []) a.userData.act(shot.mood === "frozen" ? 0.6 : tShot);
  return { u, tShot };
}

function applyMood(B, t) {
  if (B.info.real) {   // décor réaliste : sa propre lumière (soleil + HDRI) ; un peu d'ambiance pour les zones d'ombre
    hemi.intensity = B.info.hemi ?? 0.35; hemi.color.set('#f4f0ff'); hemi.groundColor.set('#6a6058'); sun.intensity = 0; lamp.intensity = 0;
    scene.fog = null; renderer.domElement.style.filter = (MOODS[B.shot.mood || ''] || {}).filter && B.shot.mood ? MOODS[B.shot.mood].filter : ''; return; }
  const shot = B.shot; const m = MOODS[shot.mood || B.info.mood || ''] || MOODS[''];
  for (const s of B.info.sky || []) s.color.set(m.sky);
  hemi.intensity = m.hemi; sun.intensity = m.sun; sun.color.set(m.sunCol);
  hemi.color.set(m.hemiCol || '#dfe8ff'); hemi.groundColor.set(m.groundCol || '#4a4560');
  scene.background = new THREE.Color(m.sky);
  scene.fog = m.fog ? new THREE.Fog(m.fog[0], m.fog[1], m.fog[2]) : (m === MOODS.night && B.info.outdoor ? new THREE.Fog('#101a48', 10, 34) : null);
  if (m.lamp) { const hp = B.focus ? headPos(B.focus) : V(0, 1.5, 0); lamp.position.set(hp.x + 0.6, hp.y + 0.8, hp.z + 0.8); lamp.intensity = m.lamp; } else lamp.intensity = 0;
  renderer.domElement.style.filter = m.filter || '';
}

const SETTLE_CACHE = {};
function SETTLE_CAND(R) {   // places autour du point voulu, de la plus proche à la plus lointaine (pas de 5 cm jusqu'à 1,2 m, puis 10 cm)
  if (SETTLE_CACHE[R]) return SETTLE_CACHE[R]; const out = [];
  for (let gx = -R; gx <= R + 1e-4; gx += 0.05) for (let gz = -R; gz <= R + 1e-4; gz += 0.05) { const d = Math.hypot(gx, gz); if (d > R + 1e-4) continue;
    if (d > 1.2 && (Math.round(gx / 0.05) % 2 || Math.round(gz / 0.05) % 2)) continue; out.push([d, gx, gz]); }
  out.sort((a, b) => a[0] - b[0]); return (SETTLE_CACHE[R] = out); }

function headTop(c) {   // 15/12 haut du crâne RÉEL (dessin 2D : cheveux, chignon, casquette), sinon estimation
  if (c.head2d && c.card) { c.card.updateWorldMatrix(true, false); return c.card.localToWorld(new THREE.Vector3(c.head2d.x, c.head2d.y + c.head2d.r * 1.45, 0)); }
  return headPos(c).add(new THREE.Vector3(0, 0.36 * (c.scale || 1), 0)); }
function headsTouch(c, f) {   // 15/12 deux têtes qui se touchent À L'ÉCRAN (même si l'une est loin derrière) : collées = illisible
  const t = Math.tan(camera.fov * Math.PI / 360), A = camera.aspect || 16 / 9, pf = headPos(f), pc = headPos(c), nf = pf.clone().project(camera), nc = pc.clone().project(camera);
  if (nf.z > 1 || nc.z > 1) return false;
  const rf = 0.32 * (f.scale || 1) / (pf.distanceTo(camera.position) * t), rc = 0.32 * (c.scale || 1) / (pc.distanceTo(camera.position) * t);   // 16/12 rayon MESURÉ d une tête dessinée ≈ 0,32 m (0,28 laissait passer deux têtes collées au resto U)
  return Math.hypot((nc.x - nf.x) * A, nc.y - nf.y) < (rf + rc) * 1.08; }
function headOverlap(c, f) {   // part du visage de f cachée à l'écran par la tête / le haut du corps de c (0 = rien, 1 = tout)
  const t = Math.tan(camera.fov * Math.PI / 360), A = camera.aspect || 16 / 9, pf = headPos(f), pc = headPos(c);
  const nf = pf.clone().project(camera), rf = 0.2 * (f.scale || 1) / (pf.distanceTo(camera.position) * t);
  let worst = 0; for (const [dy, rr] of [[0, 0.22], [-0.45, 0.26], [-0.8, 0.28]]) { const q = pc.clone().add(new THREE.Vector3(0, dy * (c.scale || 1), 0)), nq = q.clone().project(camera); if (nq.z > 1) continue;
    const rq = rr * (c.scale || 1) / (q.distanceTo(camera.position) * t), d = Math.hypot((nq.x - nf.x) * A, nq.y - nf.y);
    worst = Math.max(worst, Math.min(1, Math.max(0, (rf + rq - d) / (2 * rf)))); }
  return worst; }

function postCam() { camera.updateMatrixWorld(); postCam0(); camera.updateMatrixWorld(); }
function postCam0() {   // 15/12 toutes les règles qui CORRIGENT la caméra (secours, recul, cadre minimal, bord, crâne, plan large) : aussi appelées pendant le tri des persos, pour juger sur l'image FINALE
  if (built.insRot && built.insT) { const T = built.insT, R = built.insRot, fwd = new THREE.Vector3(); camera.getWorldDirection(fwd);   // insert : caméra tournée autour de l'objet (règle « l'insert voit son objet »)
    const L = camera.position.clone().add(fwd.multiplyScalar(camera.position.distanceTo(T))), rot = (p) => { const v = p.clone().sub(T).applyAxisAngle(new THREE.Vector3(0, 1, 0), R.a); v.x *= R.k; v.z *= R.k; return T.clone().add(v); };
    const P = rot(camera.position); P.y += R.dy; const Lr = rot(L); camera.position.copy(P); camera.lookAt(Lr); }
  if (built.colAlt) { camera.position.copy(built.colAlt.pos); camera.lookAt(built.colAlt.look); }   // 14/12 caméra jamais dans un meuble (appliqué après tous les calculs de caméra)
  else if (built.colPull && built.focus) { const hp = headPos(built.focus), Dn = camera.position.distanceTo(hp), fr = built.shot.framing, minD = fr === 'extreme' ? 0.8 : fr === 'closeup' ? 1.05 : 1.3;
    const f = Math.min(built.colPull, 1 - minD / Math.max(Dn, 1e-3)); if (f > 0) camera.position.lerp(hp, f); }   // jamais plus près que le cadrage voulu (v4 : visage géant à 12 s)
  if (built.focus && !built.focus.pov) {   // 15/12 v6 13 s (visage qui remplit l'écran) : un gros plan montre TOUJOURS la tête entière + le haut des épaules
    const fr = built.shot.framing, Hmin = { extreme: 0.8, closeup: 1.25, medium: 1.8, over_shoulder: 1.6, wide: 2.6 }[fr];
    if (Hmin) { const Dn = camera.position.distanceTo(headPos(built.focus)) * (built.focus.scale && built.focus.scale > 1 ? 1 / built.focus.scale ** 0.0 : 1), Hn = 2 * Dn * Math.tan(camera.fov * Math.PI / 360);
      if (Hn < Hmin) { const need = 2 * Math.atan(Hmin / (2 * Dn)) * 180 / Math.PI, cap = fr === 'wide' ? 72 : 62; camera.fov = Math.min(cap, need); camera.updateProjectionMatrix();
        if (need > cap) {   // même grand angle, trop près (caméra contre un meuble) : on RECULE la caméra si la place derrière est libre
          const hp = headPos(built.focus), back = camera.position.clone().sub(hp).normalize(), want = Hmin / (2 * Math.tan(cap * Math.PI / 360)) - Dn, rb = new THREE.Raycaster(camera.position.clone(), back, 0, want + 0.3);
          const sk = new Set(); for (const c of [...built.chars, ...(built.extras || [])]) c.root && c.root.traverse(o => sk.add(o));
          const h = rb.intersectObjects(scene.children, true).find(h => h.object.isMesh && h.object.visible !== false && !sk.has(h.object));
          const go = Math.max(0, Math.min(want, h ? h.distance - 0.3 : want)); if (go > 0.02) camera.position.addScaledVector(back, go);
          if (2 * camera.position.distanceTo(hp) * Math.tan(cap * Math.PI / 360) < Hmin * 0.95) {   // pas la place derrière : on cherche une autre place autour du sujet, à la bonne distance, vue dégagée
            const fov = 50, D = Hmin / (2 * Math.tan(fov * Math.PI / 360)), v0 = camera.position.clone().sub(hp); v0.y = 0; v0.normalize(); const rq = new THREE.Raycaster();
            for (const deg of [0, 20, -20, 40, -40, 60, -60, 80, -80]) { const v = v0.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), deg * Math.PI / 180), P = hp.clone().addScaledVector(v, D); P.y = hp.y + (fr === 'wide' ? 0.3 : 0.02);
              const clear = [0, -0.6].every(oy => { const f = hp.clone(); f.y += oy; const dir = P.clone().sub(f), L = dir.length(); rq.set(f, dir.normalize()); rq.near = 0.2; rq.far = L + 0.3;
                return !rq.intersectObjects(scene.children, true).some(h => h.object.isMesh && h.object.visible !== false && !sk.has(h.object) && !(h.object.material && h.object.material.side === THREE.BackSide)); });
              if (clear) { camera.position.copy(P); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(hp.clone().add(new THREE.Vector3(0, fr === 'wide' ? -0.5 : -0.12, 0))); break; } } } } } } }
  camera.updateMatrixWorld();
  if (built.focus && !built.focus.pov && built.shot.framing !== 'insert') {   // 15/12 le sujet n'est jamais coupé au bord du cadre (plan large, amorce retirée…)
    const hp = headPos(built.focus), nd = hp.clone().project(camera);
    if (Math.abs(nd.x) > 0.55 || nd.y > 0.75) { const fwd = new THREE.Vector3(); camera.getWorldDirection(fwd); const d = hp.distanceTo(camera.position), tg = camera.position.clone().add(fwd.multiplyScalar(d));
      tg.lerp(hp.clone().add(new THREE.Vector3(0, -0.35, 0)), 0.6); camera.lookAt(tg); } }
  if (built.focus && !built.focus.pov && !['insert', 'pov', 'extreme'].includes(built.shot.framing)) {   // 15/12 banc : le HAUT DU CRÂNE toujours dans l'image (on relève le regard, puis on élargit)
    // 16/12 geste à deux (poignée de main, check, câlin : mains qui se rejoignent) : le crâne du PARTENAIRE compte aussi (Gus et toi : ta tête était coupée, tu sortais du plan)
    const mates = [built.focus, ...built.chars.filter(c => c !== built.focus && !c.pov && c.spec && built.focus.spec && (c.spec.reach && built.focus.spec.reach || /^(hug|bise|elbow|highfive|handshake|give|take)/.test(String(c.spec.action || '')) && c.spec.face_to === built.focus.spec.role))];
    const tp = () => { camera.updateMatrixWorld(); return Math.max(...mates.map(c => { const q = headTop(c).project(camera); return q.z < 1 && Math.abs(q.x) < 1.05 ? q.y : -9; })); };
    // angle EXACT à relever (y écran = tan(a)/tan(fov/2)), borné à 0,45 rad, en gardant le visage dans l'image ; ensuite seulement on élargit
    let tilt = 0;
    for (let k = 0; k < 4 && tp() > 0.92 && tilt < 0.45; k++) {
      const t = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2), y = Math.min(tp(), 6);
      const da = Math.min(0.45 - tilt, Math.atan(y * t) - Math.atan(0.85 * t));
      if (da <= 0.002) break; camera.rotateX(da); tilt += da; }
    for (let k = 0; k < 12 && tp() > 0.92 && camera.fov < 72; k++) { camera.fov = Math.min(72, camera.fov * 1.06); camera.updateProjectionMatrix(); } }
  camera.updateMatrixWorld();
  if (built.shot.framing === 'wide') {   // 15/12 plan large : toutes les têtes visibles entières (on élargit l'objectif plutôt que couper un crâne)
    const vis = built.chars.filter(c => c.root.visible && !c.pov && !(built.cull && built.cull.has(c)));
    for (let k = 0; k < 8; k++) { const worst = Math.max(0, ...vis.map(c => { const q = headTop(c).project(camera); return q.z < 1 && Math.abs(q.x) < 1 ? q.y : 0; }));
      if (worst < 0.9 || camera.fov >= 72) break; camera.fov = Math.min(72, camera.fov * 1.08); camera.updateProjectionMatrix(); } }
}

function shotAt(t) {
  let lo = 0, hi = shots.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (shots[mid].start <= t) lo = mid; else hi = mid - 1; }
  return shots[lo];
}

// 17/12 EXPOSITION AUTOMATIQUE (règle générale, tous les décors, même nouveaux) : la longue « talent » était bien plus sombre que TOI
// (luminosité médiane 126/255 contre 193 ; ses images les plus claires sous les plus sombres de TOI). Pour chaque plan, on rend
// l'image du milieu, on mesure la luminosité (luminance moyenne, comme le contrôle qc_lieu) et on corrige l'exposition du plan
// (sh.exp) jusqu'à la cible TOI. Calculé UNE fois avant le rendu (auto_expo.js) et écrit dans le spec : toutes les machines
// rendent la même chose. SPEC.lum_target pour changer la cible ; sh.exp déjà présent = gardé.
// 17/12 Bryan (« comme TOI ») : chez TOI un plan serré n'est JAMAIS un perso devant un mur nu : dans un lieu public, du monde passe derrière.
// Règle générale : plan moyen / gros plan / amorce dans un lieu public (info.crowd, par défaut les décors à figurants debout) → des figurants
// sont posés DERRIÈRE le sujet, DANS le champ de la caméra : sol libre (pas dans un meuble), tête visible (pas derrière un mur), jamais collés
// à la tête du sujet à l'écran. Déterministe (aucun hasard) : même foule sur toutes les machines. Le script coupe la foule avec extras: 0 / crowd: false.
function crowdShot(B) {
  const sh = B.shot, info = B.info;
  if (!STYLE2D || !B.focus || B.focus.pov || !B.setGroup || !info.room) return;
  if (!['medium', 'closeup', 'over_shoulder'].includes(sh.framing)) return;
  if (sh.crowd === false || sh.extras === 0 || sh.extras === false || Array.isArray(sh.extras_at) || !(info.crowd ?? info.extrasStand) || SPEC.crowd === false) return;
  const want = sh.framing === 'closeup' ? 3 : 5, V = (x, y, z) => new THREE.Vector3(x, y, z);
  const { w, d } = info.room, rc = new THREE.Raycaster(), down = V(0, -1, 0);
  const T = [[sh.start + 0.001, 0], [(sh.start + sh.end) / 2, 0.5], [sh.end - 0.001, 1]], cams = [];
  for (const [tt, uu] of T) { animate(B, tt); cameraFor(B, tt, uu); postCam(); camera.updateMatrixWorld();
    const vis = [...B.chars, ...(B.extras || [])].filter(c => c !== B.focus && !c.pov && c.root.visible !== false && !(c.spec && (sh.hide || []).includes(c.spec.role)) && !(B.cull && B.cull.has(c))).map(c => { const h = headPos(c), q = h.clone().project(camera); q.r = 0.34 * (c.scale || 1) / Math.max(0.3, h.distanceTo(camera.position)) / Math.tan(camera.fov * Math.PI / 360); return q; }).filter(q => q.z < 1 && Math.abs(q.x) < 1.2 + q.r && Math.abs(q.y) < 1.2 + q.r);   // q.r = rayon de la tête à l'écran (hauteur)
    const fs = B.focus.scale || 1, t0 = Math.tan(camera.fov * Math.PI / 360), A0 = camera.aspect || 16 / 9;   // même mesure que la règle « figurant collé au sujet » (sinon il serait retiré ensuite)
    cams.push({ pos: camera.position.clone(), fwd: camera.getWorldDirection(V(0, 0, 0)), m: camera.matrixWorldInverse.clone(), p: camera.projectionMatrix.clone(), f: headPos(B.focus).project(camera), vis,
      top: headPos(B.focus).add(V(0, -0.3 * fs, 0)).project(camera), base: B.focus.root.position.clone().project(camera), crown: headTop(B.focus).project(camera).y,
      hw0: 0.45 * fs / (headPos(B.focus).distanceTo(camera.position) * t0) / A0, k: 1 / (t0 * A0), A0 }); }
  const c0 = cams[1], fwd = V(c0.fwd.x, 0, c0.fwd.z).normalize(), right = V(-fwd.z, 0, fwd.x), hp = headPos(B.focus);
  const dF = hp.clone().sub(c0.pos).dot(fwd), tanH = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * camera.aspect;
  const taken = [...B.chars, ...(B.extras || [])].map(c => [c.base.x, c.base.z]);
  const skipC = new Set(); for (const c of [...B.chars, ...(B.extras || [])]) c.root && c.root.traverse(o => skipC.add(o));
  const solid = h => h.object.isMesh && h.object.visible !== false && !skipC.has(h.object) && !h.object.userData.noink && !(h.object.material && h.object.material.transparent && h.object.material.opacity < 0.5);   // décor ET objets posés (piano, panneau), pas les persos
  const blockedFloor = (x, z) => [[0, 0], [0.22, 0], [-0.22, 0], [0, 0.22], [0, -0.22]].some(([ox, oz]) => { rc.set(V(x + ox, 2.3, z + oz), down); rc.far = 2.2;
    return rc.intersectObjects(scene.children, true).some(h => solid(h) && h.point.y > 0.06); });
  const proj = (v, c) => v.clone().applyMatrix4(c.m).applyMatrix4(c.p);
  const placed = [], why = window.__crowdWhy = {};
  const no = k => { why[k] = (why[k] || 0) + 1; };
  for (const back of [2.0, 3.0, 1.4, 4.2, 5.5]) for (const nx of [-0.6, 0.6, -0.4, 0.4, -0.78, 0.78, -0.2, 0.2, 0]) {
    if (placed.length >= want) break;
    const dd = dF + back, x = c0.pos.x + fwd.x * dd + right.x * nx * dd * tanH, z = c0.pos.z + fwd.z * dd + right.z * nx * dd * tanH;
    if (Math.abs(x) > w / 2 - 0.45 || Math.abs(z) > d / 2 - 0.45) { no('mur'); continue; }
    if ([...taken, ...placed].some(([qx, qz]) => Math.hypot(qx - x, qz - z) < 0.65)) { no('pris'); continue; }
    if (blockedFloor(x, z)) { no('meuble'); continue; }
    const head = V(x, 1.5, z); let ok = true;
    for (const c of cams) { const q = proj(head, c), body = proj(V(x, 0.9, z), c);
      if (q.z > 1 || Math.abs(q.x) > 0.92 || q.y < -0.6 || q.y > 0.8) { ok = false; no('hors'); break; }   // dans l'image, tête pas tout en bas
      if (Math.abs(q.x - c.top.x) < c.hw0 + 0.28 * c.k / head.distanceTo(c.pos) + 0.06 && q.y < Math.max(c.top.y + 0.05, c.crown + 0.05) + 0.12 && q.y > Math.min(c.base.y, -1.1) - 0.1) { ok = false; no('sujet'); break; }   // jamais derrière / contre la tête du sujet
      const rq = 0.34 / head.distanceTo(c.pos) * c.k * c.A0;   // rayon de sa tête à l'écran (hauteur)
      if (c.vis.some(v => Math.hypot((q.x - v.x) * c.A0, q.y - v.y) < v.r + rq + 0.06)) { ok = false; no('tete'); break; }   // aucune tête qui touche une autre tête à l'écran
      if (Math.abs(body.x) > 1.2) { ok = false; no('bord'); break; }
      const R2 = V(right.x, 0, right.z);
      if ([[0, 0], [0.14, 0], [-0.14, 0], [0, 0.14], [0, -0.16], [0, -0.45]].some(([ox, oy]) => { const pt = head.clone().addScaledVector(R2, ox); pt.y += oy; const dir = pt.sub(c.pos), L = dir.length(); rc.set(c.pos, dir.normalize()); rc.far = L - 0.25;
        return rc.intersectObjects(scene.children, true).some(solid); })) { ok = false; no('cache'); break; } }   // TOUT le visage ET le haut du buste visibles (pas une tête qui flotte au-dessus d'un piano, pas à moitié derrière un panneau)
    if (ok) placed.push([x, z]);
  }
  why.placed = placed.length; if (!placed.length) return;
  const acts = ['talk', 'phone', 'laugh', 'idle', 'talk', 'think'], n0 = (B.extras || []).length;
  placed.forEach(([x, z], k) => { const i = n0 + k;
    const e = makeChar2d({ role: 'extra', extra: true, extraSeed: 60 + i, }, 140 + i); e.spec = { role: 'extra', extra: true, crowd: true };
    e.base = V(x, 0, z); e.root.position.copy(e.base); e.seated = false; e.action = acts[k % acts.length]; e.crowd = true;
    const nb = placed.filter((_, j) => j !== k).sort((a, b) => Math.hypot(a[0] - x, a[1] - z) - Math.hypot(b[0] - x, b[1] - z))[0];
    const toCam = Math.atan2(c0.pos.x - x, c0.pos.z - z), toNb = nb && Math.hypot(nb[0] - x, nb[1] - z) < 1.6 ? Math.atan2(nb[0] - x, nb[1] - z) : toCam + (k % 2 ? 0.9 : -0.9);
    let dy = Math.atan2(Math.sin(toNb - toCam), Math.cos(toNb - toCam)); dy = Math.max(-0.8, Math.min(0.8, dy * 0.6));   // de 3/4, tournés vers le voisin (ils se parlent), jamais de dos
    e.yaw = toCam + dy; e.root.rotation.y = e.yaw;
    e.root.traverse(o => { o.userData.char = true; });
    if (post) { const b = mesh2(new THREE.CircleGeometry(0.4, 24), SHADOW_MAT); b.rotation.x = -Math.PI / 2; b.position.y = 0.012; b.userData.noink = true; e.root.add(b); }
    scene.add(e.root); B.objects.push(e.root); (B.extras = B.extras || []).push(e); });
  B.crowd = placed.length;
}
function frameLum() {
  const c = document.createElement('canvas'); c.width = 96; c.height = 54; const x = c.getContext('2d');
  x.drawImage(renderer.domElement, 0, 0, 96, 54); const d = x.getImageData(0, 0, 96, 54).data; let s = 0;
  for (let i = 0; i < d.length; i += 4) s += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2];
  return s / (d.length / 4) / 255;
}
// 17/12 PLANS VIDES : 20 % des images de « talent » étaient plus vides que TOI (mur nu, plafond derrière la tête). Part des cases
// 6×6 px (image 192×108) presque unies, comme le critère « empty » de qc_lieu (TOI : 90 % des images sous 0,53).
function frameSat() {   // saturation moyenne (max-min)/max, même mesure que qc_lieu « couleurs » (TOI : médiane 0,34, 90 % au-dessus de 0,22)
  const c = document.createElement('canvas'); c.width = 96; c.height = 54; const x = c.getContext('2d');
  x.drawImage(renderer.domElement, 0, 0, 96, 54); const d = x.getImageData(0, 0, 96, 54).data; let s = 0;
  for (let i = 0; i < d.length; i += 4) { const mx = Math.max(d[i], d[i + 1], d[i + 2]), mn = Math.min(d[i], d[i + 1], d[i + 2]); s += mx > 0 ? (mx - mn) / mx : 0; }
  return s / (d.length / 4);
}
function frameStats() {   // centiles de luminance (2 %, 98 %) et chaleur moyenne (R-B), sur l'image 3D finale
  const W = 192, H = 108, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.drawImage(renderer.domElement, 0, 0, W, H); const d = x.getImageData(0, 0, W, H).data, hist = new Array(256).fill(0); let rb = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) { const y = Math.round(0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]); hist[y]++; rb += d[i] - d[i + 2]; n++; }
  const pc = q => { let a = 0; for (let k = 0; k < 256; k++) { a += hist[k]; if (a >= q * n) return k / 255; } return 1; };
  const yHi = Math.min(pc(0.9), 200 / 255) * 255, h = [0, 0, 0]; let nh = 0;   // couleur moyenne des hautes lumières (10 % les plus claires, ou tout ce qui dépasse 200)
  for (let i = 0; i < d.length; i += 4) if (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2] >= yHi) { h[0] += d[i]; h[1] += d[i + 1]; h[2] += d[i + 2]; nh++; }
  return { p2: pc(0.02), p98: pc(0.98), warm: rb / n / 255, hi: h.map(v => v / Math.max(1, nh) / 255) };
}
function frameEmpty() {
  const W = 192, H = 108, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.drawImage(renderer.domElement, 0, 0, W, H); const d = x.getImageData(0, 0, W, H).data; let n = 0, e = 0;
  for (let cy = 0; cy < H; cy += 6) for (let cx = 0; cx < W; cx += 6) { let s = 0, s2 = 0;
    for (let y = cy; y < cy + 6; y++) for (let xx = cx; xx < cx + 6; xx++) { const i = (y * W + xx) * 4, l = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; s += l; s2 += l * l; }
    const m = s / 36; n++; if (Math.sqrt(Math.max(0, s2 / 36 - m * m)) < 4) e++; }
  return e / n;
}
// Plan serré trop vide : on tourne la caméra autour de la tête du sujet (±20°, ±40°) et on garde l'angle qui montre le plus de décor,
// seulement s'il ne déclenche aucun DEFAUT du moteur (tête coupée, visage caché…). Écrit dans sh.cam_pos : même résultat partout.
function fillShot(sh, tm) {
  if (!['medium', 'closeup'].includes(sh.framing) || !sh.cam_pos || sh.no_refill) return;
  window.render(tm); if (!built.focus) return; const E0 = frameEmpty(); if (E0 < 0.4) return;
  // 18/12 un recadrage ne fait JAMAIS sortir un perso du plan (la gare : l'héroïne restait seule, le héros avait disparu)
  const seen = () => { camera.updateMatrixWorld(); return built.chars.filter(c => !c.pov && c.root.visible !== false && !(built.cull && built.cull.has(c)) && (() => { const q = headPos(c).project(camera); return q.z < 1 && Math.abs(q.x) < 0.98 && Math.abs(q.y) < 0.98; })()).map(c => c.spec && c.spec.role); };
  const seen0 = seen();
  const h = headPos(built.focus), orig = sh.cam_pos.slice(); let best = null;
  const warn = console.warn; let bad = 0; console.warn = (...a) => { if (String(a[0]).startsWith('DEFAUT')) bad++; };
  try {
    // caméra plus basse (à hauteur des yeux du sujet) : moins de plafond nu en haut de l'image, plus de murs habillés
    const lowY = +Math.max(h.y + 0.1, orig[1] - 0.45).toFixed(3);
    for (const [deg, y] of [[0, lowY], [20, orig[1]], [-20, orig[1]], [20, lowY], [-20, lowY], [40, orig[1]], [-40, orig[1]]]) { const a = deg * Math.PI / 180, dx = orig[0] - h.x, dz = orig[2] - h.z;
      if (y >= orig[1] - 0.01 && deg === 0) continue;
      sh.cam_pos = [+(h.x + dx * Math.cos(a) + dz * Math.sin(a)).toFixed(3), y, +(h.z - dx * Math.sin(a) + dz * Math.cos(a)).toFixed(3)];
      bad = 0; buildShot(sh); window.render(tm); const E = frameEmpty(), s1 = seen();
      if (!bad && seen0.every(r => s1.includes(r)) && (!best || E < best[0])) best = [E, sh.cam_pos]; }
  } finally { console.warn = warn; }
  if (best && best[0] < E0 - 0.06) { sh.cam_pos = best[1]; sh.refill = [+E0.toFixed(2), +best[0].toFixed(2)]; } else sh.cam_pos = orig;
  buildShot(sh);
}

window.autoExposure = function (t0 = 0, t1 = Infinity) {
  const target = +(SPEC.lum_target ?? 0.70), out = [];   // mesuré sur la 3D seule ; 0,70 donne une image finale (bulles, étiquettes) à ~155/255 = TOI (médiane 159)
  for (const sh of shots) {
    if (sh.end <= t0 || sh.start >= t1 || sh.exp != null) continue;
    if (sh.framing === 'insert' && sh.insert2d) { sh.exp = 1; sh.gam = 1; continue; }
    const tm = (sh.start + sh.end) / 2; let e = 1, g = 1, L = 0;
    if (SPEC.refill !== false) fillShot(sh, tm);
    // d'abord l'exposition (jusqu'à ×4), puis, seulement s'il manque encore un peu, la courbe des tons moyens (gamma ≥ 0,8 : en dessous l'image devient laiteuse)
    for (let k = 0; k < 6; k++) { sh.exp = e; sh.gam = g; window.render(tm); L = frameLum(); if (!(L > 0.02)) break;
      const r = target / L; if (Math.abs(r - 1) < 0.025) break;
      if (r < 1 || e < 4) { const e2 = Math.min(4, Math.max(0.45, e * Math.pow(r, 1.7))); if (Math.abs(e2 - e) > 0.01) { e = e2; continue; } }
      g = Math.min(1.25, Math.max(0.8, g * Math.log(target) / Math.log(Math.min(0.97, L)))); }
    sh.exp = +e.toFixed(3); sh.gam = +g.toFixed(3);
    // 17/12 image laiteuse (noirs à 45-55/255, blancs à 240, gris neutre) quand TOI a des noirs à ~20, des blancs à 254 et un décor chaud :
    // niveaux par plan (noir mesuré → 0,07, blanc mesuré → 0,995), décor réchauffé jusqu'à R-B ≈ +0,12, puis luminance recalée par le gamma
    if (SPEC.levels !== false) { sh.lv = null; sh.warm = 0; sh.wb = null; window.render(tm); let st = frameStats();
      { const [r, gg, bb] = st.hi, T2 = SPEC.white_target || [1, 0.95, 0.87], y0 = 0.2126 * r + 0.7152 * gg + 0.0722 * bb, yT = 0.2126 * T2[0] + 0.7152 * T2[1] + 0.0722 * T2[2];
        if (y0 > 0.3) { sh.wb = [r, gg, bb].map((v, i) => +Math.max(0.8, Math.min(1.2, T2[i] / yT * y0 / Math.max(v, 0.05))).toFixed(3)); window.render(tm); st = frameStats(); } }   // blancs crème (TOI 248/229/206), jamais cyan
      const a = 0.07, b = 0.995, lo = Math.min(st.p2, 0.35), hi = Math.max(st.p98, lo + 0.3), k = (b - a) / (hi - lo);
      sh.lv = [+(lo - a / k).toFixed(4), +(lo - a / k + 1 / k).toFixed(4)];
      sh.warm = +Math.max(0, Math.min(0.1, (+(SPEC.warm_target ?? 0.12) - st.warm) * 0.8)).toFixed(3);
      for (let k2 = 0; k2 < 3; k2++) { window.render(tm); L = frameLum(); if (Math.abs(L - target) < 0.02 || !(L > 0.02)) break;
        g = Math.min(1.25, Math.max(0.8, g * Math.log(target) / Math.log(Math.min(0.97, L)))); sh.gam = +g.toFixed(3); } }
    // 17/12 une forte exposition délave les couleurs (cuisine carrelée, crêperie : blanc bleuté laiteux) : on rend la saturation jusqu'à celle de TOI
    { const tS = +(SPEC.sat_target ?? 0.30); let m = 1; sh.satm = 1; window.render(tm); let S = frameSat();
      for (let k = 0; k < 3 && S < tS - 0.01 && S > 0.01; k++) { m = Math.min(1.6, m * Math.pow(tS / S, 0.9)); sh.satm = m; window.render(tm); S = frameSat(); if (m >= 1.6) break; }
      sh.satm = +m.toFixed(3); }
    out.push([sh.start, sh.exp, sh.gam, +L.toFixed(3), sh.refill || null, sh.satm]);
  }
  return out;
};

window.render = function (t) {
  const shot = shotAt(t);
  if (!built || built.shot !== shot) buildShot(shot);
  const { u, tShot } = animate(built, t);
  applyMood(built, t);
  if (built.info.tick) built.info.tick(t);
  cameraFor(built, t, u);
  if (built.info.roofParts) { const vis = built.shot.roof !== false && !(built.shot.roof_until && t - built.shot.start < built.shot.roof_until); for (const o of built.info.roofParts()) o.visible = vis; for (const o of built.info.outsideParts()) o.visible = !vis; for (const o of built.info.skyPlanes) o.visible = vis; if (!vis) { if (scene.background) scene.userData.bg = scene.background; scene.background = null; } else if (!scene.background && scene.userData.bg) scene.background = scene.userData.bg; }   // 13/12 avion : plan d'ouverture « en coupe », vu d'au-dessus sans le toit (TOI)
  if (built.info.sideParts) { for (const k of ['-1', '1']) for (const o of built.info.sideParts[k]) if (!built.info.skyPlanes.includes(o) && !(built.info.roofParts().includes(o))) o.visible = true;
    if (built.shot.hide_wall != null) for (const o of built.info.sideParts[String(built.shot.hide_wall)]) o.visible = false; }   // 13/12 vue en coupe de côté (TOI : schéma de la cabine)
  if (built.info.cullables) {   // 13/12 avion : le dossier de la rangée devant (entre la caméra et le sujet, tout près de l'objectif) disparaît, comme chez TOI
    if (!built.setCull) { built.setCull = new Set(); const sh = built.shot, fwd = new THREE.Vector3(), lim = sh.set_cull ?? 1.05;
      if (lim > 0) for (const [tt, uu] of [[sh.start + 0.001, 0], [(sh.start + sh.end) / 2, 0.5], [sh.end - 0.001, 1]]) { animate(built, tt); cameraFor(built, tt, uu); camera.getWorldDirection(fwd);
        const fz = built.focus ? headPos(built.focus).sub(camera.position).dot(fwd) : 99;
        for (const o of built.info.cullables) { const q = o.userData.center.clone().sub(camera.position), z = q.dot(fwd); if (z > -0.4 && z < Math.min(lim, fz - 0.2) && q.length() < lim + 0.6) built.setCull.add(o); } }
      for (const o of built.info.cullables) o.visible = !built.setCull.has(o);
      built.seatHide = (built.extras || []).filter(e => [...built.setCull].some(o => Math.abs(o.position.x - e.base.x) < 0.12 && Math.abs(o.position.z - e.base.z) < 0.2));
      animate(built, t); cameraFor(built, t, u); } }
  {   // 14/12 Bryan (v3, 1:07 plan gris) : la caméra ne doit JAMAIS être dans un meuble / derrière un décor (hotte, étagère, mur).
    // Une fois par plan : rayons du sujet vers la caméra (début, milieu, fin) ; tout élément du DÉCOR touché avant la caméra est caché pour ce plan.
    const sh = built.shot;
    if (!built.colHide) { built.colHide = new Set(built.settleHide || []);
      const tgt = built.focus ? null : (sh.cam_look ? new THREE.Vector3(...sh.cam_look) : null), rc = new THREE.Raycaster(), skip = new Set();
      for (const c of [...built.chars, ...(built.extras || [])]) c.root && c.root.traverse(o => skip.add(o));
      for (const a of (built.acts || [])) a.traverse(o => skip.add(o));
      const sides = new Map(); scene.traverse(o => { if (o.isMesh && o.material && !Array.isArray(o.material) && o.material.side !== THREE.DoubleSide) { sides.set(o.material, o.material.side); o.material.side = THREE.DoubleSide; } });   // caméra DANS une hotte ouverte : on touche aussi les faces vues de l'intérieur
      if (sh.framing !== 'insert' && sh.framing !== 'pov' && (built.focus || tgt)) for (const [tt, uu] of [[sh.start + 0.001, 0], [(sh.start + sh.end) / 2, 0.5], [sh.end - 0.001, 1]]) { animate(built, tt); cameraFor(built, tt, uu);
        const from = built.focus ? headPos(built.focus) : tgt.clone(), dir = camera.position.clone().sub(from), D = dir.length(); if (D < 0.4) continue;
        rc.set(from, dir.normalize()); rc.far = D - 0.05;
        { const rb = new THREE.Raycaster(camera.position.clone(), from.clone().sub(camera.position).normalize(), 0, Math.min(1.2, D - 0.5));   // objectif collé à un meuble (hotte, étagère) : on avance la caméra
          const hb = rb.intersectObjects(scene.children, true).find(h => h.object.isMesh && !skip.has(h.object) && h.object.geometry && h.object.geometry.boundingSphere && h.object.geometry.boundingSphere.radius * Math.max(h.object.scale.x, h.object.scale.y, h.object.scale.z) > 0.6);   // un gros meuble (hotte, étagère), pas une chaise au bord du cadre
          if (hb && built.focus) built.colPull = Math.max(built.colPull || 0, (hb.distance + 0.35) / D); }
        for (const h of rc.intersectObjects(scene.children, true)) { const o = h.object; if (!o.isMesh || skip.has(o) || h.distance < 0.25 || o.userData.noColHide) continue;
          const fromCam = D - h.distance, f = (fromCam + 0.2) / D; 
          if (built.focus && D * (1 - f) >= 1.0) { built.colPull = Math.max(built.colPull || 0, f); continue; }   // la caméra AVANCE devant le meuble (vers le sujet)
          if (built.focus && o.geometry && o.geometry.boundingSphere && o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) > 1.5) built.colBlocked = true;   // un grand décor (cloison, vitre, hotte) entre la caméra et le sujet
          if (o.geometry && o.geometry.boundingSphere && o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) > 6) { if (built.focus) built.colBlocked = true; continue; }   // jamais cacher le sol / un grand mur entier : caméra de secours
          built.colHide.add(o); }
        if (built.focus) for (const dy of [0.3, -0.6]) {   // 15/12 v5 : aussi le HAUT de la tête (hotte qui coupe le crâne) et le BUSTE (comptoir devant une contre-plongée)
          const f2 = from.clone(); f2.y += dy; const d2 = camera.position.clone().sub(f2), D2 = d2.length(); if (D2 < 0.5) continue;
          const r2 = new THREE.Raycaster(f2, d2.normalize(), 0.25, D2 - 0.05);
          for (const h of r2.intersectObjects(scene.children, true)) { const o = h.object; if (!o.isMesh || skip.has(o) || o.userData.noColHide || !o.geometry || !o.geometry.boundingSphere) continue;
            const R = o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z);
            if (R > 0.6) { built.colBlocked = true; break; }
            if (R <= 6) built.colHide.add(o); } }
        // 16/12 RÈGLE GÉNÉRALE : rien de fin (fil de lampe, tige, câble) ni de petit devant un VISAGE, même décalé du centre :
        // rayons depuis tout le visage (centre, côtés, front, menton) de chaque perso visible vers la caméra → l'objet fin est caché
        { const rgt = new THREE.Vector3(), upv = new THREE.Vector3(); camera.getWorldDirection(rgt); rgt.cross(camera.up).normalize(); upv.copy(camera.up);
          const thin = (o) => { const g = o.geometry; if (!g) return false; if (!g.boundingBox) g.computeBoundingBox(); const e = g.boundingBox.getSize(new THREE.Vector3()); e.multiply(o.getWorldScale(new THREE.Vector3())); const R = g.boundingSphere ? g.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) : 9; return R <= 0.6 || (Math.min(e.x, e.y, e.z) < 0.06 && R <= 3); };
          for (const ch of built.chars) { if (ch.pov || ch.root.visible === false) continue; const hc = headPos(ch), sc = ch.scale || 1;
            for (const [ox, oy] of [[0, 0], [0.17, 0], [-0.17, 0], [0, 0.14], [0, -0.14], [0.12, 0.1], [-0.12, -0.1]]) { const f3 = hc.clone().addScaledVector(rgt, ox * sc).addScaledVector(upv, oy * sc), d3 = camera.position.clone().sub(f3), D3 = d3.length(); if (D3 < 0.5) continue;
              const r3 = new THREE.Raycaster(f3, d3.normalize(), 0.12, D3 - 0.05);
              for (const h of r3.intersectObjects(scene.children, true)) { const o = h.object; if (!o.isMesh || skip.has(o) || o.userData.noColHide || o.visible === false) continue; if (thin(o)) built.colHide.add(o); } } } } }
      if (sh.framing === 'insert' && built.insT) {   // 15/12 RÈGLE GÉNÉRALE : un insert VOIT TOUJOURS son objet (jamais un bureau, un panier, une chaise ou un figurant devant)
        const T = built.insT, skipI = new Set(skip); for (const o of [...(built.objects || []), ...(built.items || [])]) o.traverse && o.traverse(m => { if (!m.userData.char) skipI.add(m); });
        for (const ch of [...built.chars, ...(built.extras || [])]) ch.root && ch.root.traverse(m => skipI.add(m));
        const RR = (o) => o.geometry && o.geometry.boundingSphere ? o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) : 9;
        const look = (P, hideSet) => { let blocked = false; for (const oy of [0, 0.1]) { const f = T.clone(); f.y += oy; const dir = P.clone().sub(f), D = dir.length(); rc.set(f, dir.normalize()); rc.near = 0.03; rc.far = D - 0.02;
            for (const h of rc.intersectObjects(scene.children, true)) { const o = h.object; if (!o.isMesh || skipI.has(o) || o.visible === false || (o.material && (o.material.side === THREE.BackSide || (o.material.transparent && (o.material.opacity ?? 1) < 0.6)))) continue;   // 16/12 faisceau de projecteur, vitre : on voit à travers
              if (RR(o) <= 0.6 && !o.userData.noColHide) hideSet.add(o); else { blocked = true; break; } } if (blocked) break; } rc.near = 0; return !blocked; };
        const cullI = new Set(), fwd = new THREE.Vector3(); let blocked = false;
        for (const [tt, uu] of [[sh.start + 0.001, 0], [(sh.start + sh.end) / 2, 0.5], [sh.end - 0.001, 1]]) { animate(built, tt); cameraFor(built, tt, uu); camera.getWorldDirection(fwd);
          const tmp = new Set(); if (!look(camera.position.clone(), tmp)) blocked = true; else tmp.forEach(o => built.colHide.add(o));
          const dT = T.distanceTo(camera.position);
          for (const ch of [...built.chars, ...(built.extras || [])]) { if (ch.pov || (sh.props3d || []).some(p => p.owner && ch.spec && p.owner === ch.spec.role)) continue;   // un perso devant l'objet est écarté (jamais un visage géant dans un insert)
            for (const hy of [0.25, 0.85, 1.45]) { const q = ch.root.position.clone().add(new THREE.Vector3(0, hy * (ch.scale || 1), 0)), z = q.clone().sub(camera.position).dot(fwd), nd = q.clone().project(camera);
              if (z > -0.3 && z < dT + 1.0 && (Math.abs(nd.x) < 1.3 && Math.abs(nd.y) < 1.3 || q.distanceTo(camera.position) < 0.7)) { cullI.add(ch); break; } }
            if (!cullI.has(ch) && ch.root.visible) {   // 15/12 banc : jamais un corps SANS TÊTE dans l'image (jambes ou buste d'un perso dont la tête sort du cadre)
              const sc = ch.scale || 1, ht = headTop(ch), hc = ht.clone().add(new THREE.Vector3(0, -0.22 * sc, 0)).project(camera);
              const inF = (hy) => { const q = ch.root.position.clone().add(new THREE.Vector3(0, hy * sc, 0)); if (q.clone().sub(camera.position).dot(fwd) < 0.05) return false; const n = q.project(camera); return Math.abs(n.x) < 1 && Math.abs(n.y) < 1; };
              if ((inF(0.3) || inF(0.85)) && (hc.y > 0.9 || Math.abs(hc.x) > 1.02)) cullI.add(ch); } } }
        if (blocked) {   // décor trop gros pour être caché : on TOURNE la caméra autour de l'objet (même distance, même mouvement) jusqu'à le voir
          animate(built, (sh.start + sh.end) / 2); cameraFor(built, (sh.start + sh.end) / 2, 0.5); const v0 = camera.position.clone().sub(T);
          for (const k of [1, 0.8]) for (const dy of [0, 0.25, 0.5]) for (const deg of [25, -25, 50, -50, 75, -75, 100, -100, 130, -130, 180]) { if (built.insRot) break;
            const v = v0.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), deg * Math.PI / 180); v.x *= k; v.z *= k; const P = T.clone().add(v); P.y += dy; const tmp = new Set();
            if (look(P, tmp)) { built.insRot = { a: deg * Math.PI / 180, k, dy }; tmp.forEach(o => built.colHide.add(o)); (built.acts || []).forEach(a => { if (a.userData.faceCam) a.rotation.y += deg * Math.PI / 180; }); } }
          if (!built.insRot) console.warn('DEFAUT', sh.start, 'insert : objet caché par le décor', (sh.props3d || [])[0] && sh.props3d[0].kind); }
        if (cullI.size) { built.cull = built.cull || new Set(); cullI.forEach(c => built.cull.add(c)); } }
      sides.forEach((v, m) => { m.side = v; });
      animate(built, t); cameraFor(built, t, u); }
    if (built.colBlocked && built.focus && built.colAlt === undefined) {   // caméra de secours : de 3/4 face, du côté de celui à qui il parle, à 1,5 m
      built.colAlt = null; const hp = headPos(built.focus), ft = built.focus.spec && built.focus.spec.face_to, other = built.chars.find(c => c.spec && c.spec.role === ft);
      let d = other ? other.root.position.clone().sub(built.focus.root.position) : new THREE.Vector3(0, 0, 1); d.y = 0; if (d.lengthSq() < 1e-4) d.set(0, 0, 1); d.normalize();
      const rc = new THREE.Raycaster(), skip2 = new Set(); for (const c of [...built.chars, ...(built.extras || [])]) c.root && c.root.traverse(o => skip2.add(o));
      const cands = [], c0 = camera.position.clone();
      const mateC = built.focus.spec && built.focus.spec.reach && built.chars.find(c => c !== built.focus && c.spec && c.spec.reach && c.root.visible);
      if (mateC) {   // 16/12 poignée de main dont la caméra est bouchée (grillage du stade) : la caméra de secours cadre LES DEUX, de profil (Sacha disparaissait)
        const a = built.focus.root.position, b = mateC.root.position, mid = a.clone().add(b).multiplyScalar(0.5), ax = b.clone().sub(a); ax.y = 0; ax.normalize();
        const perp = new THREE.Vector3(-ax.z, 0, ax.x), heads = [headPos(built.focus), headPos(mateC)], look = mid.clone(); look.y = Math.max(...heads.map(h => h.y)) - 0.42;
        pair: for (const D of [2.3, 1.9, 2.8]) for (const sg of [1, -1]) for (const dy of [0.0, -0.25, 0.2]) { const pp = mid.clone().addScaledVector(perp, sg * D); pp.y = look.y + 0.3 + dy;
          const clear = heads.every(h => [0, -0.6].every(oy => { const f = h.clone(); f.y += oy; const dir = pp.clone().sub(f), D2 = dir.length(); rc.set(f, dir.normalize()); rc.far = D2;
            return !rc.intersectObjects(scene.children, true).some(x => x.object.isMesh && !skip2.has(x.object) && x.distance > 0.2 && !(x.object.material && x.object.material.side === THREE.BackSide)); }));
          if (clear) { built.colAlt = { pos: pp, look }; built.colHide.clear(); break pair; } }
        if (built.colAlt) cands.length = 0; }
      if (!built.colAlt) for (const dy of [-0.3, -0.55, -0.8]) { const pp = c0.clone(); pp.y = Math.max(1.0, c0.y + dy); cands.push(pp); }   // 15/12 d'abord : la même caméra, plus bas (sous la hotte), qui regarde la tête
      if (!built.colAlt) for (const [side, dy] of [[1, 0.05], [-1, 0.05], [1, -0.3], [-1, -0.3], [1, -0.55], [-1, -0.55]]) { const pp = hp.clone().add(d.clone().multiplyScalar(1.35)).add(new THREE.Vector3(-d.z, 0, d.x).multiplyScalar(0.75 * side)); pp.y = hp.y + dy; cands.push(pp); }   // plus bas si une hotte / étagère passe à hauteur de tête
      for (const pp of cands) {
        const clear = [0, 0.3, -0.6].every(oy => { const f = hp.clone(); f.y += oy; const dir = pp.clone().sub(f), D2 = dir.length(); rc.set(f, dir.normalize()); rc.far = D2;   // tête, haut du crâne et buste dégagés
          return !rc.intersectObjects(scene.children, true).some(h => h.object.isMesh && !skip2.has(h.object) && h.distance > 0.2 && !(h.object.material && h.object.material.side === THREE.BackSide)); });
        if (clear) { built.colAlt = { pos: pp, look: hp.clone().add(new THREE.Vector3(0, -0.12, 0)) }; built.colHide.clear(); break; } } }

    G_COLHIDE.forEach(o => { if (!built.colHide.has(o)) { o.visible = true; G_COLHIDE.delete(o); } });
    built.colHide.forEach(o => { o.visible = false; G_COLHIDE.add(o); }); }
  if (CONTINUITY) {   // 11/12 calibrage TOI : pas de grosse tête floue collée à l'objectif ; shot.hide = rôles hors champ voulu
    // décidé UNE fois pour tout le plan (début et fin du mouvement de caméra) : personne n'apparaît ni ne disparaît en plein plan.
    // Seuls les figurants et les persos ajoutés par la continuité peuvent être écartés, jamais les persos cités dans le plan.
    const sh = built.shot, fr = sh.framing || 'wide', hide = sh.hide || [];
    if (!built.cullDone) { built.cullDone = true; built.cull = built.cull || new Set(); const fwd = new THREE.Vector3();
      if (fr !== 'pov') for (const [tt, uu] of [[sh.start + 0.001, 0], [(sh.start + sh.end) / 2, 0.5], [sh.end - 0.001, 1]]) { animate(built, tt); cameraFor(built, tt, uu); postCam(); camera.getWorldDirection(fwd);
        for (const c of [...built.chars, ...(built.extras || [])]) { if (c.pov || c === built.focus) continue;
          if (fr !== 'over_shoulder' && !(sh.props3d || []).some(p => p.owner && c.spec && p.owner === c.spec.role)) {   // 15/12 banc, RÈGLE GÉNÉRALE : jamais un corps SANS TÊTE dans l'image (buste ou jambes dans le cadre, tête dehors) → hors du plan
            const sc = c.scale || 1, hc = headTop(c).add(new THREE.Vector3(0, -0.22 * sc, 0)).project(camera);
            const inB = (hy) => { const q = c.root.position.clone().add(new THREE.Vector3(0, hy * sc, 0)); if (q.clone().sub(camera.position).dot(fwd) < 0.05) return false; const n = q.project(camera); return Math.abs(n.x) < 1 && Math.abs(n.y) < 1; };
            if ((inB(0.3) || inB(0.85)) && (hc.y > 0.95 || Math.abs(hc.x) > 1.02)) built.cull.add(c); }
          if (fr === 'insert') continue;
          if (fr !== 'over_shoulder' && built.focus && c.root.visible) {   // 15/12 RÈGLE GÉNÉRALE : jamais un visage à moitié caché derrière un autre perso (Mamie derrière le facteur)
            const dC = headPos(c).distanceTo(camera.position), fto = built.focus.spec && built.focus.spec.face_to;
            for (const o of [...built.chars, ...(built.extras || [])]) { if (o === c || o.pov || !o.root.visible || built.cull.has(o)) continue;
              if (headPos(o).distanceTo(camera.position) < dC - 0.15 && headOverlap(o, c) > 0.3) { if (c.spec && c.spec.role === fto && o !== built.focus) built.cull.add(o); else built.cull.add(c); break; } } }
        if (built.focus && ['closeup', 'extreme', 'medium', 'over_shoulder', 'wide'].includes(fr)) {   // (y compris l'amorce d'un plan par-dessus l'épaule)   // 15/12 Bryan « plus aucun défaut » : jamais une tête coupée au bord du cadre ni une grosse tête floue
            const hp = headPos(c), dC = hp.distanceTo(camera.position), dF = headPos(built.focus).distanceTo(camera.position), nd = hp.clone().project(camera);
            const inF = nd.z < 1 && Math.abs(nd.x) < 2.2 && Math.abs(nd.y) < 2.2, cut = Math.abs(nd.x) > 0.6 || Math.abs(nd.y) > 0.7;
            const mate = !!(c.spec && built.focus.spec && c.spec.reach && built.focus.spec.reach);   // 16/12 les deux mains qui se serrent : jamais l'un des deux retiré du plan (la caméra s'adapte)
            if (inF && !mate && (fr === 'over_shoulder' ? (dC < 1.25 || dC < dF * 0.8 || cut) : fr === 'wide' ? (dC < dF * 0.95 && cut) : (dC < dF * 0.75 || cut))) built.cull.add(c);
            if (inF && (['closeup', 'extreme', 'medium', 'wide'].includes(fr) || fr === 'over_shoulder' && !(c.spec && built.focus.spec && c.spec.role === built.focus.spec.face_to)) && (c.scale || 1) / dC > (fr === 'wide' ? 1.8 : 1.1) * (built.focus.scale || 1) / dF && !(Math.abs(nd.x) > 1.05 || Math.abs(nd.y) > 1.05)) built.cull.add(c);   // 15/12 banc : jamais une tête PLUS GROSSE que celle du sujet dans un plan serré (voisin de table en amorce)
            if (inF && !mate && !c.spec?.back && fr !== 'over_shoulder' && Math.abs(nd.x) < 1.0 && nd.y < 1.0 && headTop(c).project(camera).y > 0.98) built.cull.add(c);   // 15/12 un autre perso au crâne coupé par le haut du cadre : hors du plan
            // 16/12 geste à deux (ils se touchent exprès) : seulement un VRAI geste entre ces deux-là (« look_hand », « hand_mouth » n'en sont pas)
            const duo = (x, y) => { const m = String((x.spec && x.spec.action) || '').match(/^(give|take|hug|bise|highfive|elbow|handshake|kiss|pass)\b(?::(\w+))?/); return !!m && (!m[2] || (y.spec && m[2] === y.spec.role)); };
            const touch = duo(c, built.focus) || duo(built.focus, c) || mate;
            if (inF && fr !== 'wide' && c.spec && c.spec.extra && dC < dF + 3.0) {   // 16/12 un figurant collé au sujet (tête contre son buste ou sa tête) dans un plan serré : hors du plan
              const fs = built.focus.scale || 1, t0 = Math.tan(camera.fov * Math.PI / 360), A0 = camera.aspect || 16 / 9, nc = headPos(c).project(camera);
              const top = headPos(built.focus).add(new THREE.Vector3(0, -0.3 * fs, 0)).project(camera), base = built.focus.root.position.clone().project(camera);
              const hw = 0.45 * fs / (headPos(built.focus).distanceTo(camera.position) * t0) / A0 + 0.28 * (c.scale || 1) / (dC * t0) / A0;
              // 17/12 jusqu'au HAUT de sa tête (et pas seulement son buste) : figurante collée à la tête de Monsieur Gus, visage sous sa main levée
              const crown = headTop(built.focus).project(camera).y;
              if (Math.abs(nc.x - top.x) < hw && nc.y < Math.max(top.y + 0.05, crown + 0.05) && nc.y > Math.min(base.y, -1.1) - 0.1) built.cull.add(c); }
            if (inF && !touch && (fr === 'wide' ? dC < dF + 0.3 && headOverlap(c, built.focus) > 0.15 : dC < dF + 3.0 && (headOverlap(c, built.focus) > 0.02 || headsTouch(c, built.focus)))) built.cull.add(c); }   // 15/12 deux têtes qui se touchent / se cachent dans un plan serré : jamais (l'autre sort du plan)   // 15/12 sa tête (ou son corps, plus près) MASQUE celle du sujet : jamais
          if (!(c.spec && (c.spec._cast || c.spec.extra))) continue;
          const z = headPos(c).sub(camera.position).dot(fwd); if (z > -0.2 && z < (sh.near_cull ?? 1.15)) built.cull.add(c);
          if (built.focus && fr !== 'wide' && fr !== 'over_shoulder') {   // 12/12 mise en scène auto : un perso de décor ENTRE la caméra et le sujet est écarté (jamais un dos plein cadre)
            const fp = headPos(built.focus).sub(camera.position), fz = fp.dot(fwd), hp = headPos(c).sub(camera.position);
            const ax = fp.clone().normalize(), bp = c.root.position.clone().add(new THREE.Vector3(0, 0.85 * (c.scale || 1), 0)).sub(camera.position);   // tête ET buste (un adulte debout cache avec son corps)
            for (const q of [hp, bp]) { const zq = q.dot(fwd); if (zq > 0 && zq < fz - 0.25) { const lat = q.clone().sub(ax.clone().multiplyScalar(q.dot(ax))).length(); if (lat < 0.45 * (c.scale || 1)) built.cull.add(c);
              if (zq < fz - 0.5) { const nd = q.clone().add(camera.position).project(camera); if (Math.abs(nd.x) < 0.95 && Math.abs(nd.y) < 1.1) built.cull.add(c); } } } }
 } }   // persos de la mise en scène auto : bien plus près que le sujet ET dans le cadre → écartés
      animate(built, t); cameraFor(built, t, u); }
    if (!built.crowdDone) { built.crowdDone = true; crowdShot(built); animate(built, t); cameraFor(built, t, u); }   // 17/12 du monde derrière le sujet (lieu public), une fois les persos écartés connus
    for (const c of [...built.chars, ...(built.extras || [])]) { if (c.pov) continue; c.root.visible = !(c.spec && hide.includes(c.spec.role)) && !built.cull.has(c); }
    { const tm = (sh.start + sh.end) / 2; animate(built, tm); cameraFor(built, tm, 0.5); postCam();   // 15/12 geste dirigé (montrer du doigt, tendre la main) : sa cible doit être DANS l'image, sinon un geste neutre
      const inFrame = o => o && o.root.visible && !built.cull.has(o) && !(o.spec && hide.includes(o.spec.role)) && (() => { const q = headPos(o).project(camera); return q.z < 1 && Math.abs(q.x) < 0.95 && Math.abs(q.y) < 0.95; })();
      for (const c of built.chars) { const ft = c.spec && c.spec.face_to;   // sans cible désignée : il faut au moins un autre perso dans l'image (sinon il montre le vide)
        const tg = ft ? [built.chars.find(x => x !== c && x.spec && x.spec.role === ft)] : built.chars.filter(x => x !== c && !x.pov);
        c.noPoint = !tg.some(inFrame); c._armLast = c._armFrom = null; c._armKey = undefined; c._lastT = undefined; }   // pas de transition de bras héritée des essais de cadrage
      animate(built, t); cameraFor(built, t, u); } }
  postCam();
  camera.updateMatrixWorld();
  if (!built.lastHide && built.focus && !built.focus.pov && !['insert', 'pov'].includes(built.shot.framing) && built.colHide) { built.lastHide = true;   // 15/12 dernier contrôle sur la caméra FINALE : un meuble devant le visage est retiré du plan
    const rq = new THREE.Raycaster(), sk = new Set(), hp = headPos(built.focus); for (const c of [...built.chars, ...(built.extras || [])]) c.root && c.root.traverse(o => sk.add(o));
    for (const oy of [0, 0.2]) { const f = hp.clone(); f.y += oy * (built.focus.scale || 1); const dir = camera.position.clone().sub(f), D = dir.length(); rq.set(f, dir.normalize()); rq.near = 0.15; rq.far = D - 0.05;
      for (const h of rq.intersectObjects(scene.children, true)) { const o = h.object; if (!o.isMesh || o.visible === false || sk.has(o) || o.userData.noColHide || !o.geometry || !o.geometry.boundingSphere) continue;
        if (o.geometry.boundingSphere.radius * Math.max(o.scale.x, o.scale.y, o.scale.z) <= 1.5) { o.visible = false; built.colHide.add(o); G_COLHIDE.add(o); } } } }
  camera.updateMatrixWorld();
  if (!built.qc) { built.qc = true; const sh = built.shot;   // 15/12 CONTRÔLE AUTOMATIQUE (banc_moteur.py) : le moteur signale lui-même ce qu'un spectateur verrait de travers
    if (built.focus && !built.focus.pov && sh.framing !== 'insert' && sh.framing !== 'pov') { const hp = headPos(built.focus), nd = hp.clone().project(camera), top = headTop(built.focus).project(camera);
      if (nd.z > 1 || Math.abs(nd.x) > 0.8 || Math.abs(nd.y) > 0.85) console.warn('DEFAUT', sh.start, 'sujet hors du cadre', sh.framing, nd.x.toFixed(2), nd.y.toFixed(2), nd.z.toFixed(3), built.focus.spec.role);
      { const rq = new THREE.Raycaster(), sk = new Set(); for (const c of [...built.chars, ...(built.extras || [])]) c.root && c.root.traverse(o => sk.add(o));   // un décor entre le visage et l'objectif ?
        const hid = [0, 0.2].filter(oy => { const f = hp.clone(); f.y += oy * (built.focus.scale || 1); const dir = camera.position.clone().sub(f), D = dir.length(); rq.set(f, dir.normalize()); rq.near = 0.15; rq.far = D - 0.05;
          return rq.intersectObjects(scene.children, true).some(h => h.object.isMesh && h.object.visible !== false && !sk.has(h.object) && !h.object.userData.noColHide && !(h.object.material && (h.object.material.side === THREE.BackSide || h.object.material.transparent && h.object.material.opacity < 0.5))); });
        if (hid.length) console.warn('DEFAUT', sh.start, 'visage caché par le décor', sh.framing); }
      for (const c of [...built.chars, ...(built.extras || [])]) if (c !== built.focus && !c.pov && c.root.visible && !(built.cull && built.cull.has(c)) && (sh.framing === 'wide' ? headPos(c).distanceTo(camera.position) < hp.distanceTo(camera.position) + 0.3 && headOverlap(c, built.focus) > 0.15 : headPos(c).distanceTo(camera.position) < hp.distanceTo(camera.position) + 1.0 && headOverlap(c, built.focus) > 0.02)) { console.warn('DEFAUT', sh.start, 'visage du sujet touché / masqué par un perso', sh.framing, c.spec && c.spec.role, headOverlap(c, built.focus).toFixed(2)); break; }
      else if (top.y > 0.99 && sh.framing !== 'extreme') console.warn('DEFAUT', sh.start, 'haut de la tête coupé', sh.framing);
      const Hmin = { extreme: 0.8, closeup: 1.25, medium: 1.8, over_shoulder: 1.6 }[sh.framing]; if (Hmin && 2 * camera.position.distanceTo(hp) * Math.tan(camera.fov * Math.PI / 360) < Hmin * 0.9) console.warn('DEFAUT', sh.start, 'cadrage trop serré', sh.framing);
      if (built.colBlocked && !built.colAlt) console.warn('DEFAUT', sh.start, 'sujet caché par le décor', sh.framing);
      if (built.cull && built.cull.has(built.focus)) console.warn('DEFAUT', sh.start, 'sujet retiré du plan', sh.framing); }
    if (sh.framing !== 'over_shoulder' && sh.framing !== 'pov') { const fwd = new THREE.Vector3(); camera.getWorldDirection(fwd);   // jamais un corps SANS TÊTE dans l'image
      for (const c of [...built.chars, ...(built.extras || [])]) { if (c === built.focus || c.pov || !c.root.visible || (built.cull && built.cull.has(c)) || (sh.props3d || []).some(p => p.owner && c.spec && p.owner === c.spec.role)) continue;
        const sc = c.scale || 1, hc = headTop(c).add(new THREE.Vector3(0, -0.22 * sc, 0)).project(camera);
        const inF = (hy) => { const q = c.root.position.clone().add(new THREE.Vector3(0, hy * sc, 0)); if (q.clone().sub(camera.position).dot(fwd) < 0.05) return false; const n = q.project(camera); return Math.abs(n.x) < 0.95 && Math.abs(n.y) < 0.95; };
        if ((inF(0.3) || inF(0.85)) && (hc.y > 1.0 || Math.abs(hc.x) > 1.05)) { console.warn('DEFAUT', sh.start, 'corps sans tête dans l image', sh.framing, c.spec && c.spec.role); break; } } } }
  if (built.seatHide) for (const e of built.seatHide) e.root.visible = false;   // passager dont le siège a été retiré (trop près de l'objectif)
  if (STYLE2D) { const m = MOODS[built.shot.mood || built.info.mood || ''] || MOODS['']; const tint = new THREE.Color('#ffffff').lerp(new THREE.Color(m.hemiCol || '#ffffff'), 0.35);
    const fd = SPEC.film && built.focus && built.shot.framing !== 'insert' && built.shot.framing !== 'wide' ? camera.position.distanceTo(headPos(built.focus)) : 0;
    for (const c of [...built.chars, ...(built.extras || [])]) { if (!c.is2d) continue; c.noBack = c === built.focus;   // 13/12 mode film : perso bien plus près que le sujet = amorce floue
      const d = fd && c !== built.focus ? camera.position.distanceTo(headPos(c)) : 99; c.fgBlur = d < fd * (built.shot.framing === 'over_shoulder' ? 0.85 : 0.62) ? Math.min(12, Math.max(built.shot.framing === 'over_shoulder' ? 7 : 0, (fd / d - 1) * 5)) : 0;
      if (!c.fgBlur && d < fd * 1.15 && ['closeup', 'extreme', 'medium'].includes(built.shot.framing) && Math.abs(headPos(built.focus).project(camera).y) < 0.95) { const nd = headPos(c).project(camera); if (Math.abs(nd.x) > 0.62 && Math.abs(nd.x) < 1.4) c.fgBlur = 5; }
      // 14/12 tête d'un autre perso coupée au BORD d'un plan serré = amorce floue (jamais une tête nette à moitié dans le cadre)
      draw2d(c, camera, tint); } }
  if (post) {
    // mise au point sur les yeux du perso principal (ou sur l'objet en insert) ; flou selon le cadrage
    let fr = built.shot.framing || 'wide'; let focusD = 3;
    if (fr === 'insert' && built.insT) focusD = camera.position.distanceTo(built.insT);   // 15/12 net SUR l'objet de l'insert (la casserole était floue)
    else if (fr === 'insert' && built.items.length) { const bb = new THREE.Box3().setFromObject(built.items[0]); focusD = camera.position.distanceTo(bb.getCenter(V(0, 0, 0))); }
    else if (fr === 'pov') { const o = built.chars.find(c => !c.pov); focusD = o ? camera.position.distanceTo(headPos(o)) : 2.5; fr = o ? 'medium' : 'wide'; }
    else if (built.focus) focusD = camera.position.distanceTo(headPos(built.focus));
    else fr = 'wide';
    if (built.shot.focus_d) { focusD = built.shot.focus_d; fr = built.shot.dof || fr; }
    if (fr === 'insert' && !built.items.length && built.focus) fr = 'medium';
    if (built.chars.some(c => isLying(c.action)) && fr !== 'insert') fr = 'wide';   // vue de dessus : tout net
    post.render(scene, camera, { ink: !built.info.real, tone: !!built.info.real, exposure: +(SPEC.exposure ?? 1) * (built.info.exposure ?? 1) * (built.shot.exp ?? 1), gamma: built.shot.gam ?? 1, satMul: built.shot.satm ?? 1, levels: built.shot.lv, warm: built.shot.warm ?? 0, wb: built.shot.wb, grade: built.info.grade, focus: Math.max(0.2, focusD), cInf: (built.info.small ? Math.min(DOF[fr] || 0, 6) : (DOF[fr] || 0)) * (built.info.real ? 0.4 * +(SPEC.dof_mul ?? 0.25) : 1),   /* 17/12 netteté de TOI : talent avait 2 images sur 3 plus floues que TOI (qc_lieu « sharp ») */ fgChar: SPEC.film && fr !== 'insert' ? (built.shot.fg_blur ?? 2.5) : 0 });   // 12/12 Bryan : chez TOI les tables du fond restent presque nettes
  } else effect.render(scene, camera);
  let focusScreen = null; const headsBy = {};   // 14/12 tête de chaque perso à l'écran : la bulle vise CELUI QUI PARLE (bubble.who), pas le perso « focus »
  for (const c of built.chars) { if (!c.spec || !c.spec.role || c.pov) continue; let hp = headPos(c), tp = hp.clone().add(V(0, 0.4 * c.scale, 0));
    if (c.head2d && c.card) { c.card.updateWorldMatrix(true, false); hp = c.card.localToWorld(V(c.head2d.x, c.head2d.y, 0)); tp = c.card.localToWorld(V(c.head2d.x, c.head2d.y + c.head2d.r, 0)); }
    const a = hp.clone().project(camera), b = tp.clone().project(camera);
    if (a.z < 1) headsBy[c.spec.role] = [(a.x + 1) / 2 * RW, (1 - a.y) / 2 * RH, Math.abs((b.y - a.y) / 2 * RH)]; }
  if (built.focus && !built.focus.pov) {
    const hp = headPos(built.focus); const top = hp.clone().add(V(0, 0.4 * built.focus.scale, 0));
    const a = hp.clone().project(camera), b = top.clone().project(camera);
    if (a.z < 1) focusScreen = [(a.x + 1) / 2 * RW, (1 - a.y) / 2 * RH, Math.abs((b.y - a.y) / 2 * RH)];
  }
  // badges au-dessus des têtes (11/12, comme TOI : la règle du concept chiffrée sur chaque perso, ex. souffles restants)
  const badges = [], heads = [];
  for (const ch of [...built.chars, ...(built.extras || [])]) { if (ch.pov || ch.root.visible === false || built.shot.framing === 'insert') continue;
    const hp = headPos(ch), s0 = hp.clone().project(camera), a = hp.clone().add(V(0, 0.30 * ch.scale, 0)).project(camera);
    if (s0.z > 1) continue;   // derrière la caméra : ne cache rien
    heads.push({ ch, x: (s0.x + 1) / 2 * RW, y: (1 - s0.y) / 2 * RH, r: Math.abs((a.y - s0.y) / 2 * RH), d: camera.position.distanceTo(hp), a }); }
  const FOC = built.chars[built.shot.focus || 0];
  for (const hd of heads) { const ch = hd.ch, a = hd.a; const eb = SPEC.film ? (Array.isArray(SPEC.extras_badges) ? SPEC.extras_badges : false) : (built.shot.extras_badges ?? SPEC.extras_badges), ei = (built.extras || []).indexOf(ch);
    if (SPEC.film && built.shot.framing !== 'wide' && ch !== FOC && !(ch.spec && ch.spec.badge_to !== undefined) && !(ch.spec && ch.spec.extra && eb)) continue;   // 21/12 sauf la foule notée (« la NOTE » : tout le couloir porte un chiffre)   // 13/12 « film » : un seul sujet par plan, badge seulement sur lui (ou sur qui voit son compteur changer)
    const b = ch.spec && (ch.spec.badge ?? (built.shot.badges || {})[ch.spec.role] ?? (ch.spec.extra && eb ? (Array.isArray(eb) ? eb[ei % eb.length] : String(Math.round(300 + ((ei * 7919 + 13) % 997) * 1.2)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ')) : undefined)); if (b === undefined || b === null) continue;
    const bx = (a.x + 1) / 2 * RW, by = (1 - a.y) / 2 * RH;
    // caché par un perso plus proche (tête ou corps) : pas de badge, comme chez TOI
    if (heads.some(o => o !== hd && o.d < hd.d - 0.2 && ((Math.hypot(o.x - bx, o.y - by) < o.r * 1.25) || (Math.abs(o.x - bx) < o.r * 1.5 && by > o.y)))) continue;
    const bt = ch.spec.badge_to, bat = ch.spec.badge_at ?? 0.5, rk = bt !== undefined ? clamp((tShot - bat) / 0.35) : 1;
    if (a.z < 1 && a.x > -1.2 && a.x < 1.2) badges.push({ x: bx, y: by, d: hd.d, size: hd.r, text: bt !== undefined && rk > 0 ? String(bt) : String(b), roll: bt !== undefined && rk > 0 && rk < 1 ? { from: String(b), to: String(bt), k: rk } : null, icon: ch.spec.badge_icon || built.shot.badge_icon || SPEC.badge_icon || 'breath', W: RW, H: RH, red: !!(ch.spec.badge_red), bad: !!(ch.spec.badge_bad), delta: bt !== undefined && tShot < bat ? undefined : ch.spec.badge_delta, k: bt !== undefined ? clamp((tShot - bat) / 1.1) : Math.min(1, tShot / 0.9) }); }
  badges.sort((p, q) => q.d - p.d);
  const labels = [];   // 14/12 étiquette « talent copié » : posée au-dessus de la main droite du perso (sinon de la tête)
  // 16/12 l'étiquette ne va jamais sur un plan d'insert (gros plan dessiné : la main n'est plus celle du perso) et ne couvre jamais un visage
  for (const c of built.chars) { const LB = c.spec && c.spec.label; if (!LB || LB.off || c.pov || c.root.visible === false || built.shot.framing === 'insert') continue;
    // 15/12 : une étiquette qui dit ce que la voix « voit » sur quelqu'un (icône œil, ou over:'head') va AU-DESSUS DE LA TÊTE :
    // près de la main elle tombait sur les sous-titres du Short (« Crush : 10 ans » sur « en premier, »).
    const overHead = LB.over === 'head' || LB.icon === 'eye';
    let wp = null; const hd = !overHead && c.arms && c.arms[1] && c.arms[1].hand; if (hd) { wp = new THREE.Vector3(); hd.getWorldPosition(wp); }
    if (!wp || built.shot.framing === 'wide') wp = (headsBy[c.spec.role] ? null : headPos(c));
    let sx, sy; if (wp) { const q = wp.project(camera); if (q.z > 1) continue; sx = (q.x + 1) / 2 * RW; sy = (1 - q.y) / 2 * RH; } else { const H0 = headsBy[c.spec.role]; sx = H0[0]; sy = H0[1] - H0[2] * 1.2; }
    if (overHead && (sx < -0.02 * RW || sx > 1.02 * RW || sy > RH)) continue;   // 16/12 perso hors champ : son étiquette ne vient pas se poser sur un autre (« Vidéo : 3 M de vues » de Théo sur Lina)
    const gauge = LB.t1 != null && LB.t0 != null ? 1 - (t - LB.t0) / Math.max(0.1, LB.t1 - LB.t0) : 1;
    labels.push({ ...LB, x: sx, y: sy, W: RW, H: RH, gauge, faces: heads.filter(o => o.ch.root.visible !== false).map(o => [o.x, o.y, o.r * 1.15]), own: headsBy[c.spec.role] || null }); }
  let oshot = built.info.interior && shot.fx ? { ...shot, fx: shot.fx.filter(f => f !== 'snow' && f !== 'rain') } : shot;
  let beat = null;
  if (PRO) {
    if (built.whip > 0.05) renderer.domElement.style.filter += ` blur(${(built.whip * 7 * RW / 720).toFixed(1)}px)`;
    // effets cartoon accrochés au perso cadré selon son émotion (sueur, traits de choc, vapeur), + traînées de vitesse à l'arrivée du plan
    const fa = built.focus ? (built.focus.spec.action || '') : ''; const auto = [];
    if (/scared|cower|tremble|shield|back_away|nervous/.test(fa)) auto.push('sweat', 'tremble');
    if (/shock|surprised/.test(fa)) auto.push('shock_rays');
    if (/angry|fist|give_cold/.test(fa)) auto.push('steam_head');
    if (built.whip > 0.05) auto.push('whip');
    beat = beatAt(t);
    oshot = { ...oshot, fx: [...new Set([...(oshot.fx || []), ...auto])], whip: built.whip || 0, whipDir: built.whipDir || 1 };
  }
  drawOverlay(overlay, { labels, badges, beat, shot: oshot, u, t, tShot, spec: { ...SPEC, W: RW, H: RH }, focusScreen, speakers: headsBy, focusRole: built.focus && built.focus.spec && built.focus.spec.role,
    pov: built.focus && built.focus.pov ? { jacket: built.focus.o?.dress || built.focus.o?.jacket, skin: (SPEC.real || SPEC.all_white) ? '#ffffff' : built.focus.o?.skin, pose: built.shot.pov_hands || built.focus.action } : null });
  return true;
};
window.__state = () => ({ built, camera, scene, headPos, overlay: overlay.c });   // 18/12 export vers Blender (export_blender.js)
window.LIBRARY = { sets: Object.keys(SETS), set_aliases: Object.keys(SET_ALIASES), props: Object.keys(PROPS), prop_aliases: Object.keys(PROP_ALIASES), roles: Object.keys(ROLES) };
window.MISSING = missing;
// 13/12 texte japonais (bulles de traduction, étiquettes) : on charge les morceaux de police qui contiennent ces caractères
const JA_TXT = () => { const t = JSON.stringify(SPEC); return 'あいうえおかきくけこアイウエオ日本語' + (t.match(/[\u3000-\u9fff\uff00-\uffef]/g) || []).join(''); };
Promise.all([document.fonts.load('40px Caveat'), document.fonts.load('bold 40px Caveat'), document.fonts.load('700 40px "Noto Sans JP"', JA_TXT()), document.fonts.load('400 40px "Noto Sans JP"', JA_TXT())]).catch(() => {}).then(() => REAL ? preloadReal(SPEC, NEEDS_REAL) : null).catch(e => console.warn(e)).then(() => { window.ready = true; });   // écriture manuscrite (tableau, feuilles) avant la 1re image
