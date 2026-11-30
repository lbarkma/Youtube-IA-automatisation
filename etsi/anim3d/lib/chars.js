// Personnages 3D « boule noire + gros yeux blancs » (style des vidéos TOI) : rôles, squelette simple, poses, visages.
// BIBLIOTHÈQUE : pour un nouveau personnage, ajouter une entrée dans ROLES (et son nom dans etsi/anim3d/library.json).
import { THREE, toon, charMat, basic, mesh, box, cyl, sph, cap, canvasTex, clamp, lerp, ease, noise } from './core.js';

const SKIN = '#17171f';
const OUTLINE_BLOCK = [0.08, 0.06, 0.1];   // contour sombre neutre (style cubes)
// hair : long | ponytail | bun | pigtails | short | curly | bald | none ; top : hoodie | jacket | shirt | cardigan | coat | suit | dress | tee
// acc : glasses, cap, hat, party_hat, beard, tie, badge, bow, headphones, crown, antenna
export const ROLES = {
  hero:     { top: 'hoodie', color: '#1f5bff', pants: '#22263a', shoes: '#f1f1f1', hair: 'none' },
  girl:     { top: 'jacket', color: '#1e6b5a', pants: '#2b2440', shoes: '#e64d4d', hair: 'long', hairColor: '#c9501a', girl: true, scarf: true },
  crush:    { alias: 'girl' },
  boy:      { top: 'tee', color: '#e0a21b', pants: '#2c3a5a', shoes: '#ffffff', hair: 'short', hairColor: '#3a2416' },
  friend:   { top: 'hoodie', color: '#d8433a', pants: '#2b2b33', shoes: '#ffffff', hair: 'none', acc: ['cap'], accColor: '#1c1c28' },
  best_friend: { alias: 'friend' },
  mom:      { top: 'cardigan', color: '#7b4bb3', pants: '#2b2b40', shoes: '#5a3a2a', hair: 'bun', hairColor: '#5a3218', girl: true },
  dad:      { top: 'shirt', color: '#4f7fb0', pants: '#3a3a44', shoes: '#3a2a1f', hair: 'short', hairColor: '#2a1d14', acc: ['glasses', 'beard'] },
  sister:   { top: 'tee', color: '#f07aa8', pants: '#3b4a8c', shoes: '#ffffff', hair: 'pigtails', hairColor: '#7a3b1a', girl: true, kid: true },
  brother:  { top: 'tee', color: '#f2c12e', pants: '#2f5d9c', shoes: '#e64d4d', hair: 'short', hairColor: '#2a1d14', kid: true },
  grandma:  { top: 'cardigan', color: '#c26a8a', pants: '#4a3a5a', shoes: '#3a2a2a', hair: 'bun', hairColor: '#e8e8ee', girl: true, acc: ['glasses'] },
  grandpa:  { top: 'cardigan', color: '#7a6a4a', pants: '#3a3a3a', shoes: '#2a1f18', hair: 'bald', hairColor: '#e8e8ee', acc: ['glasses', 'beard'], beardColor: '#e8e8ee' },
  teacher:  { top: 'jacket', color: '#8a5a3a', pants: '#3a3020', shoes: '#2a1f18', hair: 'short', hairColor: '#6a6a6a', acc: ['glasses'] },
  boss:     { top: 'suit', color: '#2b3040', pants: '#2b3040', shoes: '#111', hair: 'short', hairColor: '#1a1a1a', acc: ['tie'] },
  doctor:   { top: 'coat', color: '#f4f6f8', inner: '#5fb3c9', pants: '#5fb3c9', shoes: '#ffffff', hair: 'short', hairColor: '#3a2416', acc: ['badge'] },
  scientist:{ top: 'coat', color: '#f4f6f8', inner: '#4a4a5a', pants: '#3a3a4a', shoes: '#222', hair: 'curly', hairColor: '#d8d8d8', acc: ['glasses'] },
  police:   { top: 'shirt', color: '#2a3f7a', pants: '#1f2a4a', shoes: '#111', hair: 'short', hairColor: '#1a1a1a', acc: ['hat', 'badge'], hatColor: '#1f2a4a' },
  stranger: { top: 'hoodie', color: '#4a4a52', pants: '#2a2a2a', shoes: '#222', hair: 'none', hood: true },
  baby:     { top: 'tee', color: '#a8d8f0', pants: '#a8d8f0', shoes: '#ffffff', hair: 'none', baby: true },
  robot:    { top: 'tee', color: '#9aa6b8', pants: '#7a8698', shoes: '#5a6678', hair: 'none', skin: '#8f9bb0', acc: ['antenna'] },
  alien:    { top: 'tee', color: '#6a3fb0', pants: '#3a2a6a', shoes: '#222', hair: 'none', skin: '#3fae4a', acc: ['antenna'] },
  crowd:    { alias: 'stranger' },
  // Ajouts au fil des vidéos (bibliothèque) ↓
  cousin:   { top: 'hoodie', color: '#f08a24', pants: '#2b2b33', shoes: '#fff', hair: 'curly', hairColor: '#1a1a1a' },
  neighbor: { top: 'cardigan', color: '#4a8a5a', pants: '#3a3a44', shoes: '#3a2a1f', hair: 'short', hairColor: '#9a9aa0', acc: ['glasses'] },
  rival:    { top: 'jacket', color: '#1a1a24', pants: '#22263a', shoes: '#fff', hair: 'short', hairColor: '#e8c23a' },
  coach:    { top: 'jacket', color: '#c8302a', pants: '#1f2a4a', shoes: '#fff', hair: 'bald', hairColor: '#2a1d14', acc: ['cap'], accColor: '#c8302a' },
  waiter:   { top: 'shirt', color: '#f4f4f4', pants: '#1a1a1a', shoes: '#111', hair: 'short', hairColor: '#1a1a1a', acc: ['bow'] },
  driver:   { top: 'shirt', color: '#5a7a4a', pants: '#2b2b33', shoes: '#222', hair: 'short', hairColor: '#3a2416', acc: ['cap'], accColor: '#3a4a2a' },
  snowplow: { top: 'jacket', color: '#f08a24', pants: '#2b2b33', shoes: '#222', hair: 'none', acc: ['hat'], hatColor: '#d8433a' },
};
export function roleDef(role) {
  let r = ROLES[role] || ROLES.boy; let n = 0;   // rôle inconnu : passant neutre (listé « à ajouter »)
  while (r.alias && n++ < 4) r = ROLES[r.alias];
  return r;
}

// ------------------------------------------------------------------ visage (texture canvas sur une calotte de sphère)
function ell(g, x, y, rx, ry, rot = 0) { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); g.fill(); }
function drawFace(tex, e, girl, ink = '#fff', lidColor = '#121218') {
  const { g, c } = tex.userData; const w = c.width, h = c.height;
  g.clearRect(0, 0, w, h);
  const lx = (e.look || 0) * 46, ly = (e.lookY || 0) * 24;
  for (const s of [-1, 1]) {
    const cx = w / 2 + s * 92 + lx, cy = h * 0.47 + ly;
    const wide = e.eyes === 'wide' ? 1.25 : 1, ry = 40 * wide, rx = 60 * wide;
    if (e.eyes === 'happy') {                     // yeux fermés en arc ^ ^
      g.strokeStyle = ink; g.lineWidth = 16; g.lineCap = 'round';
      g.beginPath(); g.arc(cx, cy + 14, 40, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke();
    } else if (e.eyes === 'closed') {
      g.strokeStyle = ink; g.lineWidth = 14; g.lineCap = 'round';
      g.beginPath(); g.arc(cx, cy - 6, 40, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
    } else if (e.eyes === 'x') {
      g.strokeStyle = ink; g.lineWidth = 14; g.lineCap = 'round';
      g.beginPath(); g.moveTo(cx - 30, cy - 30); g.lineTo(cx + 30, cy + 30); g.moveTo(cx + 30, cy - 30); g.lineTo(cx - 30, cy + 30); g.stroke();
    } else if (e.eyes === 'heart') {
      g.fillStyle = '#ff5a8c';
      g.beginPath(); g.moveTo(cx, cy + 34); g.bezierCurveTo(cx - 70, cy - 10, cx - 30, cy - 60, cx, cy - 22); g.bezierCurveTo(cx + 30, cy - 60, cx + 70, cy - 10, cx, cy + 34); g.fill();
    } else {
      g.save(); g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); g.clip();
      g.fillStyle = '#ffffff'; g.fillRect(cx - 80, cy - 60, 160, 120);
      if (girl) { const px = cx + (e.look || 0) * 18, py = cy + 6; g.fillStyle = '#e0709f'; ell(g, px, py, 22, 26); g.fillStyle = '#fff'; ell(g, px + 7, py - 9, 7, 7); }   // pupilles centrées (avec reflet)
      if (e.pupil) { g.fillStyle = '#17171f'; ell(g, cx + (e.look || 0) * 14, cy + 4, 9, 11); }
      const lid = clamp(e.lid || 0);
      g.fillStyle = lidColor; g.fillRect(cx - 80, cy - 60, 160, 20 + lid * 90 - (wide - 1) * 60);
      g.restore();
      if (girl) { g.fillStyle = '#fff'; for (let k = 0; k < 3; k++) g.fillRect(cx + s * (44 + k * 6) - 3, cy - 38 + k * 10 - lid * 20, 14, 5); }
    }
    // sourcil
    g.fillStyle = ink; g.save(); g.translate(cx, cy - 78 - (e.eyes === 'wide' ? 18 : 0) + (e.browY || 0));
    g.rotate(-s * ((e.brow || 0) * 0.38)); g.beginPath(); g.roundRect(-56, -10, 112, 20, 10); g.fill(); g.restore();
    if (e.blush > 0) { g.fillStyle = `rgba(255,90,140,${0.6 * e.blush})`; ell(g, cx + s * 18, cy + 64, 46, 18); }
    if (e.tears > 0) { g.fillStyle = `rgba(120,200,255,${e.tears})`; g.fillRect(cx - 12, cy + 30, 24, 60 + e.tears * 30); }
  }
  // bouche
  g.strokeStyle = ink; g.fillStyle = ink; g.lineWidth = 12; g.lineCap = 'round';
  const mx = w / 2 + lx * 0.8, my = h * 0.80 + ly;
  const m = e.mouth || 'line';
  g.beginPath();
  if (m === 'o') ell(g, mx, my, 16, 20);
  else if (m === 'O') ell(g, mx, my + 4, 26, 32);
  else if (m === 'open') { g.moveTo(mx - 36, my - 10); g.quadraticCurveTo(mx, my + 46, mx + 36, my - 10); g.closePath(); g.fill(); }
  else if (m === 'smile') { g.arc(mx, my - 24, 36, 0.22 * Math.PI, 0.78 * Math.PI); g.stroke(); }
  else if (m === 'grin') { g.moveTo(mx - 44, my - 14); g.quadraticCurveTo(mx, my + 40, mx + 44, my - 14); g.closePath(); g.fill(); }
  else if (m === 'sad') { g.arc(mx, my + 26, 32, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke(); }
  else if (m === 'wave') { g.moveTo(mx - 40, my); for (let k = 0; k <= 8; k++) g.lineTo(mx - 40 + k * 10, my + (k % 2 ? -7 : 7)); g.stroke(); }
  else if (m === 'smirk') { g.moveTo(mx - 28, my + 4); g.quadraticCurveTo(mx + 10, my + 10, mx + 34, my - 12); g.stroke(); }
  else { g.moveTo(mx - 28, my); g.lineTo(mx + 28, my); g.stroke(); }
  tex.needsUpdate = true;
}

// ------------------------------------------------------------------ construction
function limb(parent, pos, len, r, mat, endMat, endR) {
  const p = new THREE.Group(); p.position.set(...pos); parent.add(p);
  mesh(cap(r, Math.max(0.01, len - 2 * r)), mat, p, [0, -len / 2, 0]);
  const end = new THREE.Group(); end.position.y = -len; p.add(end);
  if (endMat) mesh(sph(endR, 14, 10), endMat, end);
  return { p, end };
}

// couleur de haut citée par la narration (« un pull jaune ») : nom anglais/français ou #hex
const OUTFIT = { yellow: '#f2c12e', jaune: '#f2c12e', red: '#d8433a', rouge: '#d8433a', blue: '#2f6bd8', bleu: '#2f6bd8',
  green: '#3a9a4a', vert: '#3a9a4a', pink: '#f07aa8', rose: '#f07aa8', purple: '#7b4bb3', violet: '#7b4bb3',
  orange: '#f08a24', black: '#1c1c24', noir: '#1c1c24', white: '#f2f2f2', blanc: '#f2f2f2', grey: '#8a8a94', gray: '#8a8a94',
  gris: '#8a8a94', brown: '#7a4a2a', marron: '#7a4a2a', beige: '#d8c4a0' };
export function outfitColor(o) { o = (o || '').trim().toLowerCase(); return /^#[0-9a-f]{6}$/.test(o) ? o : OUTFIT[o.split(/\s+/)[0]]; }

export function makeChar(spec, idx) {
  if ((window.SPEC || {}).style === 'blocks') return makeBlockChar(spec, idx);
  const role = spec.role || 'stranger';
  const R = roleDef(role);
  const skinMat = charMat(R.skin || SKIN);
  const topMat = charMat(outfitColor(spec.outfit) || R.color), pantsMat = charMat(R.pants || '#22263a'), shoeMat = charMat(R.shoes || '#eee');
  const root = new THREE.Group(); root.name = 'char:' + role;
  const body = new THREE.Group(); root.add(body);       // pivot global (couché, chute…)
  const hips = new THREE.Group(); hips.position.y = 0.55; body.add(hips);
  const scale = R.baby ? 0.5 : R.kid ? 0.78 : 1;
  root.scale.setScalar(scale);

  // jambes : cuisse + tibia + chaussure
  const legs = [-1, 1].map(s => {
    const th = limb(hips, [s * 0.11, 0, 0], 0.27, 0.085, pantsMat);
    const sh = limb(th.end, [0, 0, 0], 0.27, 0.08, pantsMat);
    mesh(sph(0.1, 14, 10), shoeMat, sh.end, [0, -0.0, 0.05], [0, 0, 0], [1, 0.62, 1.55]);
    return { thigh: th.p, shin: sh.p };
  });
  // torse
  const torso = new THREE.Group(); hips.add(torso);
  const dress = R.top === 'dress';
  mesh(cap(0.24, 0.3, 8, 18), topMat, torso, [0, 0.27, 0], [0, 0, 0], [1.08, 1, 0.82]);
  if (R.top === 'coat') {
    mesh(cyl(0.25, 0.33, 0.42, 18), topMat, torso, [0, -0.05, 0]);
    mesh(box(0.16, 0.42, 0.02), charMat(R.inner || '#5fb3c9', { ov: false }), torso, [0, 0.3, 0.2]);
  }
  if (dress) mesh(cyl(0.22, 0.36, 0.38, 18), topMat, torso, [0, -0.08, 0]);
  if (R.top === 'hoodie') {
    mesh(new THREE.TorusGeometry(0.17, 0.06, 10, 22), topMat, torso, [0, 0.56, -0.01], [Math.PI / 2.3, 0, 0]);
    const cord = toon('#e9f2ff', { ov: false });
    for (const s of [-1, 1]) { mesh(cyl(0.012, 0.012, 0.2, 6), cord, torso, [s * 0.055, 0.44, 0.2]); mesh(sph(0.024, 8, 6), cord, torso, [s * 0.055, 0.34, 0.2]); }
    mesh(box(0.28, 0.12, 0.04, 0.02), charMat(R.color, { ov: false }), torso, [0, 0.16, 0.2]);
    if (R.hood) mesh(sph(0.46, 24, 16, ), topMat, torso, [0, 0.86, -0.06], [0, 0, 0], [1, 1.02, 1]);
  } else if (R.top === 'jacket' || R.top === 'suit' || R.top === 'cardigan') {
    mesh(box(0.02, 0.4, 0.02), toon(R.top === 'suit' ? '#f4f4f4' : '#c9a04a', { ov: false }), torso, [0, 0.28, 0.215]);
    if (R.top === 'suit') mesh(box(0.12, 0.28, 0.02), toon('#f4f4f4', { ov: false }), torso, [0, 0.38, 0.205]);
  } else if (R.top === 'shirt') {
    mesh(new THREE.TorusGeometry(0.13, 0.035, 8, 18), toon('#f4f4f4'), torso, [0, 0.55, 0.0], [Math.PI / 2.2, 0, 0]);
  }
  if (R.scarf) {
    const sc = charMat('#f4f1ea');
    mesh(new THREE.TorusGeometry(0.16, 0.065, 10, 22), sc, torso, [0, 0.55, 0.01], [Math.PI / 2.2, 0, 0]);
    for (let k = 0; k < 2; k++) mesh(new THREE.TorusGeometry(0.165, 0.02, 6, 22, Math.PI), toon('#d8433a', { ov: false }), torso, [0, 0.53 + k * 0.04, 0.02], [Math.PI / 2.2, 0, 0]);
  }
  for (const a of R.acc || []) {
    if (a === 'tie') mesh(box(0.06, 0.26, 0.02), toon('#c8302a'), torso, [0, 0.38, 0.215]);
    if (a === 'badge') mesh(box(0.07, 0.05, 0.01), toon('#e8c23a'), torso, [-0.12, 0.42, 0.21]);
    if (a === 'bow') mesh(box(0.12, 0.05, 0.03), toon('#1a1a1a'), torso, [0, 0.56, 0.17]);
  }
  // bras : bras + avant-bras + main
  const arms = [-1, 1].map(s => {
    const up = limb(torso, [s * 0.29, 0.5, 0], 0.22, 0.07, topMat);
    const fo = limb(up.end, [0, 0, 0], 0.2, 0.065, topMat, skinMat, 0.075);
    up.p.rotation.z = s * 0.12;
    return { up: up.p, fore: fo.p, hand: fo.end, s };
  });
  // tête
  const neck = new THREE.Group(); neck.position.y = 0.62; torso.add(neck);
  const head = new THREE.Group(); const HR = R.baby ? 0.46 : 0.4; head.position.y = HR * 0.88; head.scale.setScalar(HR); neck.add(head);
  mesh(sph(1, 48, 32), charMat(R.skin || SKIN, { ot: 0.011 / HR * 0.4 }), head);
  mesh(sph(0.22, 16, 12), basic('#ffffff', { transparent: true, opacity: 0.32, depthWrite: false }), head, [-0.42, 0.55, 0.62], [0, 0, 0.6], [1.3, 0.5, 0.3]);
  const faceTex = canvasTex(512, 384);
  const face = mesh(new THREE.SphereGeometry(1.012, 48, 32, Math.PI / 2 - 0.95, 1.9, Math.PI / 2 - 0.62, 1.3),
    basic('#ffffff', { map: faceTex, transparent: true, depthWrite: false }), head);
  face.renderOrder = 2;
  const hairMat = charMat(R.hairColor || '#3a2416');
  const H = R.hair;
  if (H === 'long' || H === 'ponytail' || H === 'pigtails' || H === 'bun' || H === 'short' || H === 'curly') {
    mesh(new THREE.SphereGeometry(1.07, 40, 24, 0, Math.PI * 2, 0, H === 'short' ? 1.05 : 1.2), hairMat, head, [0, 0.04, -0.07], [-0.35, 0, 0]);
  }
  if (H === 'long') {
    mesh(cap(0.55, 1.4, 8, 16), hairMat, head, [0, -0.9, -0.55], [0.15, 0, 0], [1.55, 1, 0.6]);
    for (const s of [-1, 1]) mesh(cap(0.2, 1.2, 6, 12), hairMat, head, [s * 0.9, -0.62, 0.05], [0, 0, s * 0.08]);
    for (const [x, rz] of [[-0.45, 0.5], [-0.15, 0.25], [0.2, -0.2]]) mesh(cap(0.13, 0.32, 6, 10), hairMat, head, [x, 0.8, 0.55], [0.7, 0, rz], [1, 1, 0.55]);
  } else if (H === 'ponytail') {
    mesh(cap(0.22, 0.9, 6, 12), hairMat, head, [0, -0.2, -1.05], [0.5, 0, 0]);
  } else if (H === 'pigtails') {
    for (const s of [-1, 1]) mesh(cap(0.2, 0.55, 6, 12), hairMat, head, [s * 1.0, -0.25, -0.2], [0, 0, s * 0.5]);
  } else if (H === 'bun') {
    mesh(sph(0.42, 20, 14), hairMat, head, [0, 1.0, -0.45]);
  } else if (H === 'curly') {
    for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2; mesh(sph(0.32, 12, 10), hairMat, head, [Math.cos(a) * 0.75, 0.75 + Math.sin(k * 1.7) * 0.08, Math.sin(a) * 0.75 - 0.15]); }
  } else if (H === 'bald') {
    for (const s of [-1, 1]) mesh(sph(0.32, 12, 10), hairMat, head, [s * 0.95, 0.0, -0.25], [0, 0, 0], [0.5, 0.9, 1]);
  }
  for (const a of R.acc || []) {
    if (a === 'glasses') { const gm = toon('#e8e8ee', { ov: false }); for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.27, 0.035, 8, 20), gm, head, [s * 0.36, 0.06, 0.95]); mesh(box(0.2, 0.04, 0.04), gm, head, [0, 0.08, 1.0]); }
    if (a === 'cap') { const cm = charMat(R.accColor || '#1c1c28'); mesh(new THREE.SphereGeometry(1.06, 32, 16, 0, Math.PI * 2, 0, 1.15), cm, head, [0, 0.08, 0], [-0.25, 0, 0]); mesh(cyl(0.7, 0.7, 0.06, 24), cm, head, [0, 0.62, 0.75], [0.35, 0, 0], [1, 1, 0.6]); }
    if (a === 'hat') { const hm = charMat(R.hatColor || '#1f2a4a'); mesh(cyl(0.75, 0.85, 0.5, 24), hm, head, [0, 0.95, 0]); mesh(cyl(1.15, 1.15, 0.07, 24), hm, head, [0, 0.72, 0.15]); }
    if (a === 'beard') mesh(new THREE.SphereGeometry(1.03, 32, 16, 0, Math.PI * 2, 2.1, 1.0), charMat(R.beardColor || R.hairColor || '#2a1d14'), head, [0, -0.02, 0.05]);
    if (a === 'antenna') { mesh(cyl(0.04, 0.04, 0.6), toon('#ccc'), head, [0, 1.25, 0]); mesh(sph(0.12), basic('#ff4a4a'), head, [0, 1.58, 0]); }
    if (a === 'party_hat') mesh(new THREE.ConeGeometry(0.3, 0.75, 20), charMat('#f0c23a'), head, [0.55, 1.05, 0.1], [0, 0, -0.5]);
  }
  if (spec.hat === 'party') mesh(new THREE.ConeGeometry(0.3, 0.75, 20), charMat('#f0c23a'), head, [0.55, 1.05, 0.1], [0, 0, -0.5]);

  return { root, body, hips, torso, neck, head, legs, arms, faceTex, R, role, idx, scale,
    seed: idx * 1.37 + (role.length * 0.31), girl: !!R.girl };
}


// ------------------------------------------------------------------ style « cubes » (SPEC.style = 'blocks')
// Personnages en blocs (tête cube, corps et membres rectangulaires, couleurs vives), notre propre design :
// pas d'avatar ni de logo d'un jeu existant. Même squelette que makeChar : toutes les poses marchent.
const BLOCK_SKINS = ['#f2c9a0', '#d9a273', '#a8693f', '#6e4428', '#f6d9b8', '#c68a5a'];
function blockLimb(parent, pos, len, w, mat, endMat) {
  const p = new THREE.Group(); p.position.set(...pos); parent.add(p);
  mesh(box(w, len, w, 0.015), mat, p, [0, -len / 2, 0]);
  const end = new THREE.Group(); end.position.y = -len; p.add(end);
  if (endMat) mesh(box(w * 0.92, w * 0.8, w * 0.92, 0.015), endMat, end, [0, w * 0.1, 0]);
  return { p, end };
}
function makeBlockChar(spec, idx) {
  const role = spec.role || 'stranger';
  const R = roleDef(role);
  const skinCol = R.skin && R.skin !== SKIN ? R.skin : BLOCK_SKINS[(idx * 7 + role.length * 3) % BLOCK_SKINS.length];
  const skinMat = charMat(skinCol, { oc: OUTLINE_BLOCK });
  const topMat = charMat(outfitColor(spec.outfit) || R.color, { oc: OUTLINE_BLOCK });
  const pantsMat = charMat(R.pants || '#22263a', { oc: OUTLINE_BLOCK }), shoeMat = charMat(R.shoes || '#eee', { oc: OUTLINE_BLOCK });
  const root = new THREE.Group(); root.name = 'char:' + role;
  const body = new THREE.Group(); root.add(body);
  const hips = new THREE.Group(); hips.position.y = 0.55; body.add(hips);
  const scale = R.baby ? 0.5 : R.kid ? 0.78 : 1;
  root.scale.setScalar(scale);
  const legs = [-1, 1].map(s => {
    const th = blockLimb(hips, [s * 0.1, 0, 0], 0.28, 0.17, pantsMat);
    const sh = blockLimb(th.end, [0, 0, 0], 0.26, 0.17, pantsMat);
    mesh(box(0.18, 0.08, 0.24, 0.015), shoeMat, sh.end, [0, -0.0, 0.03]);
    return { thigh: th.p, shin: sh.p };
  });
  const torso = new THREE.Group(); hips.add(torso);
  mesh(box(0.46, 0.6, 0.26, 0.02), topMat, torso, [0, 0.3, 0]);
  if (R.top === 'dress') mesh(box(0.52, 0.3, 0.32, 0.02), topMat, torso, [0, -0.05, 0]);
  if (R.top === 'coat') mesh(box(0.14, 0.5, 0.02), charMat(R.inner || '#5fb3c9', { ov: false }), torso, [0, 0.32, 0.135]);
  if (R.top === 'hoodie') mesh(box(0.3, 0.12, 0.02), charMat(R.color, { ov: false }), torso, [0, 0.14, 0.135]);
  if (R.top === 'jacket' || R.top === 'suit' || R.top === 'cardigan') mesh(box(0.03, 0.58, 0.02), toon(R.top === 'suit' ? '#f4f4f4' : '#c9a04a', { ov: false }), torso, [0, 0.3, 0.135]);
  if (R.top === 'tee') for (let k = 0; k < 3; k++) mesh(box(0.465, 0.04, 0.265), toon('#ffffff', { ov: false }), torso, [0, 0.12 + k * 0.16, 0]);   // marinière
  for (const a of R.acc || []) {
    if (a === 'tie') mesh(box(0.06, 0.28, 0.02), toon('#c8302a'), torso, [0, 0.4, 0.14]);
    if (a === 'badge') mesh(box(0.07, 0.05, 0.01), toon('#e8c23a'), torso, [-0.13, 0.45, 0.14]);
    if (a === 'bow') mesh(box(0.12, 0.05, 0.03), toon('#1a1a1a'), torso, [0, 0.58, 0.14]);
  }
  const arms = [-1, 1].map(s => {
    const up = blockLimb(torso, [s * 0.31, 0.56, 0], 0.26, 0.15, topMat);
    const fo = blockLimb(up.end, [0, 0, 0], 0.22, 0.15, skinMat, skinMat);
    up.p.rotation.z = s * 0.06;
    return { up: up.p, fore: fo.p, hand: fo.end, s };
  });
  const neck = new THREE.Group(); neck.position.y = 0.6; torso.add(neck);
  const head = new THREE.Group(); const HR = R.baby ? 0.3 : 0.25; head.position.y = HR; head.scale.setScalar(HR); neck.add(head);
  mesh(box(2, 2, 2, 0.12), skinMat, head);
  const faceTex = canvasTex(512, 384);
  const face = mesh(new THREE.PlaneGeometry(1.9, 1.42), basic('#ffffff', { map: faceTex, transparent: true, depthWrite: false }), head, [0, -0.12, 1.012]);
  face.renderOrder = 2;
  const hairMat = charMat(R.hairColor || '#3a2416', { oc: OUTLINE_BLOCK });
  const H = R.hair;
  if (H && H !== 'none' && H !== 'bald') {
    mesh(box(2.12, H === 'short' ? 0.5 : 0.62, 2.12, 0.08), hairMat, head, [0, 0.86, -0.02]);        // dessus
    mesh(box(2.12, 1.5, 0.4, 0.06), hairMat, head, [0, 0.2, -0.9]);                                   // arrière
    if (H === 'curly') for (let k = 0; k < 6; k++) mesh(box(0.5, 0.5, 0.5, 0.08), hairMat, head, [-0.8 + (k % 3) * 0.8, 1.2, -0.6 + Math.floor(k / 3) * 0.8]);
    if (H === 'long' || H === 'pigtails') for (const s2 of [-1, 1]) mesh(box(0.4, 1.9, 1.6, 0.06), hairMat, head, [s2 * 1.1, -0.3, -0.25]);
    if (H === 'ponytail') mesh(box(0.5, 1.3, 0.5, 0.08), hairMat, head, [0, -0.2, -1.3]);
    if (H === 'bun') mesh(box(0.8, 0.7, 0.8, 0.1), hairMat, head, [0, 1.35, -0.5]);
  }
  if (R.hood) mesh(box(2.3, 2.3, 2.2, 0.15), topMat, head, [0, 0.1, -0.15]);
  for (const a of R.acc || []) {
    if (a === 'glasses') { const gm = toon('#1c1c24', { ov: false }); for (const s2 of [-1, 1]) mesh(new THREE.TorusGeometry(0.24, 0.04, 6, 4), gm, head, [s2 * 0.4, 0.02, 1.04], [0, 0, Math.PI / 4]); }
    if (a === 'cap') { const cm = charMat(R.accColor || '#1c1c28', { oc: OUTLINE_BLOCK }); mesh(box(2.16, 0.5, 2.16, 0.06), cm, head, [0, 1.1, 0]); mesh(box(1.8, 0.1, 0.9), cm, head, [0, 0.9, 1.4]); }
    if (a === 'hat') { const hm = charMat(R.hatColor || '#1f2a4a', { oc: OUTLINE_BLOCK }); mesh(box(1.7, 1.3, 1.7), hm, head, [0, 1.65, 0]); mesh(box(2.6, 0.12, 2.6), hm, head, [0, 1.05, 0]); }
    if (a === 'beard') mesh(box(2.04, 0.7, 0.3, 0.05), charMat(R.beardColor || R.hairColor || '#2a1d14', { oc: OUTLINE_BLOCK }), head, [0, -0.7, 0.92]);
    if (a === 'antenna') { mesh(box(0.1, 0.7, 0.1), toon('#ccc'), head, [0, 1.35, 0]); mesh(box(0.3, 0.3, 0.3), basic('#ff4a4a'), head, [0, 1.75, 0]); }
    if (a === 'crown') mesh(box(1.6, 0.5, 1.6), charMat('#f0c23a'), head, [0, 1.3, 0]);
  }
  if (spec.hat === 'party') mesh(new THREE.ConeGeometry(0.4, 1.0, 4), charMat('#f0c23a'), head, [0.5, 1.4, 0.1], [0, 0, -0.4]);
  return { root, body, hips, torso, neck, head, legs, arms, faceTex, R, role, idx, scale,
    seed: idx * 1.37 + (role.length * 0.31), girl: !!R.girl, blocks: true, skinCol };
}

// ------------------------------------------------------------------ poses
// Chaque action donne : angles des membres + expression. t = temps absolu, u = avancement du plan (0..1).
const EXPR = {
  idle: { mouth: 'line', brow: 0, lid: 0.15 }, snap: { eyes: 'happy', mouth: 'grin', brow: -0.3 }, talk: { mouth: 'talk', brow: 0.1 }, sit_talk: { mouth: 'talk' },
  shock: { eyes: 'wide', mouth: 'O', brow: -0.6 }, scared: { eyes: 'wide', mouth: 'wave', brow: -0.9, sweat: 1 },
  laugh: { eyes: 'happy', mouth: 'grin', brow: -0.2 }, celebrate: { eyes: 'happy', mouth: 'grin' }, cheer: { eyes: 'happy', mouth: 'open' },
  cry: { eyes: 'closed', mouth: 'sad', brow: -0.9, tears: 0.9 }, sad: { mouth: 'sad', brow: -0.7, lid: 0.45, lookY: 0.6 },
  think: { mouth: 'smirk', brow: 0.3, look: 0.6, lookY: -0.6 }, angry: { mouth: 'wave', brow: 0.9, lid: 0.25 },
  love: { eyes: 'heart', mouth: 'smile', blush: 1 }, sleep: { eyes: 'closed', mouth: 'o' }, lie: { eyes: 'closed', mouth: 'line' },
  tired: { lid: 0.65, mouth: 'wave', brow: -0.4 }, facepalm: { eyes: 'closed', mouth: 'wave', brow: -0.6 }, shrug: { mouth: 'smirk', brow: -0.5 },
  wave: { mouth: 'smile', eyes: 'happy' }, point: { mouth: 'open', brow: 0.2 }, jump: { eyes: 'happy', mouth: 'grin' },
  dance: { eyes: 'happy', mouth: 'grin' }, eat: { mouth: 'chew', eyes: 'happy' }, drink: { mouth: 'o', lid: 0.3 },
  phone: { mouth: 'line', lookY: 0.6, lid: 0.3 }, read: { lookY: 0.7, lid: 0.35 }, write: { lookY: 0.8, lid: 0.4 },
  type: { lookY: 0.4, lid: 0.3, pupil: false }, play: { mouth: 'grin', brow: 0.4 }, sneak: { mouth: 'wave', look: 0.6, brow: 0.3 },
  run: { mouth: 'open', brow: 0.4 }, walk: { mouth: 'line' }, clap: { eyes: 'happy', mouth: 'grin' }, hug: { eyes: 'happy', mouth: 'smile', blush: 0.6 },
  push: { mouth: 'wave', brow: 0.8 }, look_around: { mouth: 'o' }, bow: { eyes: 'closed', mouth: 'smile' }, strong: { mouth: 'grin', brow: 0.6 },
  fall: { eyes: 'x', mouth: 'O' }, fly: { eyes: 'happy', mouth: 'open' }, float: { mouth: 'o' }, shrink: { eyes: 'wide', mouth: 'o' }, grow: { mouth: 'grin' },
  sit: { mouth: 'line', lid: 0.2 }, blush: { mouth: 'wave', blush: 1, look: -0.4, lookY: 0.4 }, nervous: { mouth: 'wave', brow: -0.6, sweat: 1, blush: 0.4 },
};
export const SITTING = new Set(['sit', 'sit_talk', 'write', 'type', 'play', 'eat_sit', 'drive']);

/** Applique la pose de l'action à l'instant t. Renvoie {mouth…} pour le visage et des infos (lying…). */
export function pose(ch, action, t, u, opts = {}) {
  const { legs, arms, hips, torso, neck, body } = ch;
  const k = t + ch.seed;
  // remise à zéro
  body.position.set(0, 0, 0); body.rotation.set(0, 0, 0); hips.position.y = 0.55; hips.rotation.set(0, 0, 0);
  torso.rotation.set(0, 0, 0); neck.rotation.set(0, 0, 0);
  for (const L of legs) { L.thigh.rotation.set(0, 0, 0); L.shin.rotation.set(0, 0, 0); }
  for (const A of arms) { A.up.rotation.set(0, 0, A.s * 0.12); A.fore.rotation.set(-0.15, 0, 0); }
  const breathe = Math.sin(k * 2.1) * 0.012;
  torso.rotation.x = breathe; neck.rotation.y = noise(k, 3) * 0.06; neck.rotation.x = noise(k, 5) * 0.03;
  const [L, Rr] = arms; // L = côté x<0 (bras droit du perso vu de face… on raisonne en côté écran)
  const sitting = SITTING.has(action) || opts.seated;
  if (sitting) {
    hips.position.y = opts.seatY ?? 0.47;
    for (const Lg of legs) { Lg.thigh.rotation.x = -1.45; Lg.shin.rotation.x = 1.45; }
  }
  const walkCycle = (speed, amp) => {
    const p = k * speed;
    legs[0].thigh.rotation.x = Math.sin(p) * amp; legs[1].thigh.rotation.x = -Math.sin(p) * amp;
    legs[0].shin.rotation.x = Math.max(0, -Math.sin(p)) * amp * 1.4; legs[1].shin.rotation.x = Math.max(0, Math.sin(p)) * amp * 1.4;
    L.up.rotation.x = -Math.sin(p) * amp * 0.8; Rr.up.rotation.x = Math.sin(p) * amp * 0.8;
    hips.position.y = 0.55 + Math.abs(Math.cos(p)) * 0.03;
  };
  const raise = (A, fwd, out, elbow) => { A.up.rotation.x = -fwd; A.up.rotation.z = A.s * out; A.fore.rotation.x = -elbow; };
  switch (action) {
    case 'walk': case 'sneak': walkCycle(action === 'sneak' ? 5 : 7, action === 'sneak' ? 0.35 : 0.5); if (action === 'sneak') { torso.rotation.x = 0.25; raise(L, 0.6, 0.3, 1.2); raise(Rr, 0.6, 0.3, 1.2); } break;
    case 'run': walkCycle(12, 0.9); torso.rotation.x = 0.25; L.fore.rotation.x = -1.4; Rr.fore.rotation.x = -1.4; break;
    case 'talk': case 'sit_talk': { const g = Math.sin(k * 3.1); raise(Rr, 0.6 + g * 0.25, 0.25, 1.1 + g * 0.2); neck.rotation.x += Math.sin(k * 6) * 0.04; break; }
    case 'wave': raise(Rr, 0.3, 2.5, 0.2); Rr.fore.rotation.z = Math.sin(k * 10) * 0.5; break;
    case 'snap': { const c = clamp(u * 5) < 1 ? ease(clamp(u * 5)) : 1; raise(Rr, 0.9 * c, 0.9 * c, 1.9 * c); Rr.fore.rotation.z = (u > 0.2 && u < 0.26) ? -0.25 : 0; neck.rotation.z = -0.08; break; }   // claquement de doigts, bras levé
    case 'point': raise(Rr, 1.5, 0.15, 0.05); break;
    case 'jump': { const j = Math.abs(Math.sin(k * 4)); body.position.y = j * 0.35; raise(L, 0.2, 2.6, 0.2); raise(Rr, 0.2, 2.6, 0.2); for (const Lg of legs) { Lg.thigh.rotation.x = -0.5 * (1 - j); Lg.shin.rotation.x = 1.0 * (1 - j); } break; }
    case 'celebrate': case 'cheer': { const b = Math.abs(Math.sin(k * 5)); body.position.y = b * 0.12; raise(L, 0.2, 2.7 + b * 0.2, 0.3); raise(Rr, 0.2, 2.7 + b * 0.2, 0.3); break; }
    case 'shock': { const p = ease(u * 4); body.rotation.x = -0.12 * p; raise(L, 0.6 * p, 0.9 * p, 1.6 * p); raise(Rr, 0.6 * p, 0.9 * p, 1.6 * p); body.position.y = Math.max(0, Math.sin(clamp(u * 6) * Math.PI)) * 0.08; break; }
    case 'scared': raise(L, 1.2, 0.4, 2.0); raise(Rr, 1.2, 0.4, 2.0); body.position.x = Math.sin(k * 40) * 0.008; torso.rotation.x = -0.1; break;
    case 'laugh': torso.rotation.x = -0.15 + Math.sin(k * 14) * 0.05; raise(L, 0.5, 0.3, 1.6); raise(Rr, 0.5, 0.3, 1.6); break;
    case 'cry': case 'sad': neck.rotation.x = 0.35; torso.rotation.x = 0.12; if (action === 'cry') { raise(L, 1.1, 0.2, 2.3); raise(Rr, 1.1, 0.2, 2.3); body.position.y = Math.sin(k * 12) * 0.006; } break;
    case 'think': raise(Rr, 0.9, 0.1, 2.4); raise(L, 0.5, -0.2, 1.6); neck.rotation.z = 0.12; break;
    case 'angry': raise(L, 0.1, 0.35, 0.5); raise(Rr, 0.1, 0.35, 0.5); torso.rotation.x = 0.12; body.position.x = Math.sin(k * 30) * 0.004; break;
    case 'love': raise(L, 1.0, -0.3, 2.0); raise(Rr, 1.0, -0.3, 2.0); neck.rotation.z = Math.sin(k * 2) * 0.12; break;
    case 'facepalm': raise(Rr, 1.4, -0.1, 2.3); neck.rotation.x = 0.3; break;
    case 'shrug': raise(L, 0.3, 0.9, 1.5); raise(Rr, 0.3, 0.9, 1.5); torso.position.y = 0.02; break;
    case 'clap': { const c = Math.abs(Math.sin(k * 12)); raise(L, 1.2, -0.3 + c * 0.25, 1.0); raise(Rr, 1.2, -0.3 + c * 0.25, 1.0); break; }
    case 'hug': raise(L, 1.4, 0.1, 0.8); raise(Rr, 1.4, 0.1, 0.8); break;
    case 'push': raise(L, 1.5, 0.15, 0.2); raise(Rr, 1.5, 0.15, 0.2); torso.rotation.x = 0.3; break;
    case 'look_around': neck.rotation.y = Math.sin(k * 2.2) * 0.8; break;
    case 'bow': torso.rotation.x = 0.7 * ease(u * 3); break;
    case 'strong': raise(L, 0.1, 1.6, 2.4); raise(Rr, 0.1, 1.6, 2.4); break;
    case 'dance': { body.position.y = Math.abs(Math.sin(k * 6)) * 0.08; torso.rotation.z = Math.sin(k * 6) * 0.15; raise(L, 0.3, 1.5 + Math.sin(k * 6) * 0.6, 1.2); raise(Rr, 0.3, 1.5 - Math.sin(k * 6) * 0.6, 1.2); break; }
    case 'phone': raise(Rr, 1.0, -0.15, 2.0); neck.rotation.x = 0.25; break;
    case 'read': raise(L, 0.9, -0.25, 1.3); raise(Rr, 0.9, -0.25, 1.3); neck.rotation.x = 0.3; break;
    case 'eat': case 'drink': { const b = (Math.sin(k * 4) + 1) / 2; raise(Rr, 0.8 + b * 0.4, -0.1, 1.6 + b * 0.8); break; }
    case 'type': case 'write': case 'play': raise(L, 1.0, 0.0, 0.8); raise(Rr, 1.0, 0.0, 0.8); L.fore.rotation.x += Math.sin(k * 15) * 0.05; neck.rotation.x = 0.2; break;
    case 'drive': raise(L, 1.1, 0.1, 0.5); raise(Rr, 1.1, 0.1, 0.5); break;
    case 'tired': neck.rotation.x = 0.25; torso.rotation.x = 0.15; for (const A of arms) A.up.rotation.z = A.s * 0.05; break;
    case 'sleep': case 'lie': body.rotation.x = -Math.PI / 2; body.position.set(0, opts.lieY ?? 0.2, opts.lieZ ?? -0.75); neck.rotation.set(0, 0.3, 0); break;
    case 'fall': body.rotation.z = Math.sin(k * 3) * 1.2; body.position.y = Math.max(0, 1.2 - u * 1.4); raise(L, 0.3, 2.2, 0.4); raise(Rr, 0.3, 2.2, 0.4); break;
    case 'fly': body.position.y = 0.6 + Math.sin(k * 2) * 0.1; raise(L, 0.2, 1.4, 0.1); raise(Rr, 0.2, 1.4, 0.1); for (const Lg of legs) Lg.thigh.rotation.x = 0.3; break;
    case 'float': body.position.y = 0.3 + Math.sin(k * 1.5) * 0.12; body.rotation.z = Math.sin(k) * 0.1; break;
    case 'shrink': body.scale.setScalar(lerp(1, 0.4, ease(u * 2))); break;
    case 'grow': body.scale.setScalar(lerp(1, 1.6, ease(u * 2))); break;
    default: break;
  }
  if (!['shrink', 'grow'].includes(action)) body.scale.setScalar(1);
  // expression
  const e = Object.assign({ look: 0, lookY: 0, lid: 0.12, brow: 0, mouth: 'line', blush: 0 }, EXPR[action] || EXPR.idle, opts.expr || {});
  if (e.mouth === 'talk') e.mouth = ['open', 'line', 'o', 'smile', 'open', 'line'][Math.floor(k * 9) % 6];
  if (e.mouth === 'chew') e.mouth = Math.floor(k * 6) % 2 ? 'line' : 'o';
  if (opts.speaking && ['line', 'smile', 'smirk'].includes(e.mouth)) e.mouth = ['open', 'line', 'o', 'smile'][Math.floor(k * 9) % 4];
  if (!e.eyes || e.eyes === 'normal' || e.eyes === 'wide') {    // clignement
    const p = (k * 1.0) % 3.3; if (p < 0.13) e.lid = Math.max(e.lid, Math.sin(p / 0.13 * Math.PI));
  }
  if (opts.look !== undefined) e.look = opts.look;
  if (ch.blocks) { if (e.pupil === undefined) e.pupil = true; drawFace(ch.faceTex, e, false, '#1c1c24', ch.skinCol); }
  else drawFace(ch.faceTex, e, ch.girl);
  return e;
}

/** Point du monde de la tête (pour la caméra / bulles). */
export function headPos(ch) { const v = new THREE.Vector3(); ch.head.getWorldPosition(v); return v; }
export function handOf(ch, side = 1) { return ch.arms[side > 0 ? 1 : 0].hand; }
