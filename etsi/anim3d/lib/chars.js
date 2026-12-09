// Personnages 3D « boule noire + gros yeux blancs » (style des vidéos TOI) : rôles, squelette simple, poses, visages.
// BIBLIOTHÈQUE : pour un nouveau personnage, ajouter une entrée dans ROLES (et son nom dans etsi/anim3d/library.json).
import { THREE, toon, charMat, basic, glow, mesh, box, cyl, sph, cap, canvasTex, clamp, lerp, ease, noise } from './core.js';

const SKIN = '#17171f';
// peau beige (choix de Bryan, 01/12) : SPEC.skin = 'beige' → peau claire par rôle (skinTone), traits du visage foncés
const BEIGE = () => (globalThis.SPEC || {}).skin === 'beige';
const LINE = () => (BEIGE() ? '#2a1a14' : '#ffffff');
const skinOf = (R) => R.skin || (BEIGE() ? (R.skinTone || '#f6d2b0') : SKIN);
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
  // série « Le monstre » (01/12) : père négligé (le héros réincarné), mère épuisée et amaigrie, petite fille très maigre
  wreck:    { top: 'tee', color: '#e2d8bc', pants: '#4a4a52', shoes: '#5a4a3a', hair: 'messy', hairColor: '#2a1d14', acc: ['stubble'], stains: true, bags: true, redEyes: true, skinTone: '#f0c4a0' },
  wreck_clean: { top: 'shirt', color: '#e8eef4', pants: '#2f3a52', shoes: '#3a2a1f', hair: 'short', hairColor: '#2a1d14', acc: ['stubble'], skinTone: '#f0c4a0' },
  // identités bien distinctes (retour de Bryan, 01/12) : mère = longs cheveux NOIRS + foulard bordeaux + gilet vert-gris ;
  // fille = couettes CHÂTAIN CLAIR + gros nœuds rouges + t-shirt jaune moutarde, petite et très maigre
  poor_mom: { top: 'cardigan', color: '#4f6f66', pants: '#3a3a44', shoes: '#4a3a2a', hair: 'long', hairColor: '#120c0a', girl: true, thin: 0.75, bags: true, holes: true, acc: ['headscarf'], accColor: '#8a2a3a', skinTone: '#f6d4b4' },
  thin_girl:{ top: 'tee', color: '#e8b23a', pants: '#4a5470', shoes: '#c8c0b8', hair: 'pigtails', hairColor: '#a8642a', girl: true, kid: true, thin: 0.55, holes: true, acc: ['bows'], accColor: '#e83a3a', skinTone: '#fbe0c8' },
  // « Le monstre » partie 3 (02/12) : hommes de main de Karim, chef de chantier, journaliers, vieux collègue, piliers de bar
  thug:     { top: 'hoodie', color: '#2a2a30', pants: '#1a1a1e', shoes: '#111', hair: 'bald', hairColor: '#1a1a1a', acc: ['stubble'] },
  thug2:    { top: 'jacket', color: '#3a1a1a', pants: '#1a1a1e', shoes: '#111', hair: 'short', hairColor: '#1a1a1a', acc: ['beard'] },
  foreman:  { top: 'jacket', color: '#f08a24', pants: '#3a4a6a', shoes: '#5a3a1a', hair: 'short', hairColor: '#3a2416', acc: ['hardhat', 'beard'], hatColor: '#e8482a' },
  worker:   { top: 'tee', color: '#c8a83a', pants: '#4a4a52', shoes: '#5a3a1a', hair: 'short', hairColor: '#1a1a1a', acc: ['hardhat'], hatColor: '#f2c12e' },
  old_worker: { top: 'jacket', color: '#5a7a9a', pants: '#3a3a3a', shoes: '#3a2a1a', hair: 'short', hairColor: '#e8e8ee', acc: ['hardhat', 'beard'], beardColor: '#e8e8ee', hatColor: '#f2c12e' },
  hero_work: { top: 'tee', color: '#9aa0a8', pants: '#2f3a52', shoes: '#3a2a1f', hair: 'short', hairColor: '#2a1d14', acc: ['stubble', 'hardhat'], hatColor: '#f2c12e', stains: true, skinTone: '#f0c4a0' },
  barfly:   { top: 'tee', color: '#c84a3a', pants: '#3a3a44', shoes: '#3a2a1f', hair: 'messy', hairColor: '#4a3a2a', acc: ['stubble'], stains: true, bags: true, redEyes: true },
  barfly2:  { top: 'jacket', color: '#3a5a3a', pants: '#2b2b33', shoes: '#222', hair: 'bald', hairColor: '#1a1a1a', acc: ['beard'], beardColor: '#6a5a4a', bags: true, redEyes: true },
  creditor: { top: 'jacket', color: '#1a1a1e', pants: '#1a1a1e', shoes: '#111', hair: 'bald', hairColor: '#1a1a1a', acc: ['chain'] },
  cashier:  { top: 'shirt', color: '#3aa85a', pants: '#2b2b33', shoes: '#222', hair: 'ponytail', hairColor: '#e8c23a', girl: true, acc: ['badge'] },
  snowplow: { top: 'jacket', color: '#f08a24', pants: '#2b2b33', shoes: '#222', hair: 'none', acc: ['hat'], hatColor: '#d8433a' },
  // série « Tu te réveilles dans le corps de… » ép. 1 (02/12) : Lucas, 12 ans, harcelé (le héros, bleus + pansement) ;
  // les 3 harceleurs bien distincts : Dylan le chef (survêt ROUGE, casquette noire, chaîne, plus grand), Kevin (sweat VERT, cheveux
  // bouclés noirs), Sami (t-shirt gris, cheveux BLONDS en bataille) ; sa mère infirmière de nuit (blouse turquoise, cernes)
  lucas:    { top: 'hoodie', color: '#5a6a8a', pants: '#2c3a5a', shoes: '#c8c8c8', hair: 'short', hairColor: '#6a4024', kid: true, thin: 0.85, bruise: true, acc: ['bandage'], skinTone: '#f6d2b0' },
  dylan:    { top: 'jacket', color: '#c8302a', pants: '#1a1a22', shoes: '#ffffff', hair: 'short', hairColor: '#1a1a1a', acc: ['cap', 'chain'], accColor: '#1a1a1a', big: 1.12, skinTone: '#e8b890' },
  kevin:    { top: 'hoodie', color: '#2f8a4a', pants: '#2b2b33', shoes: '#1a1a1a', hair: 'curly', hairColor: '#1a1a1a', big: 1.05, skinTone: '#c8906a' },
  sami:     { top: 'tee', color: '#7a7a84', pants: '#3a4a6a', shoes: '#e8e8e8', hair: 'messy', hairColor: '#e8c23a', big: 0.95, skinTone: '#f8d8b8' },
  nurse_mom:{ top: 'tee', color: '#4ab0a8', pants: '#4ab0a8', shoes: '#ffffff', hair: 'ponytail', hairColor: '#5a3218', girl: true, bags: true, acc: ['badge'], skinTone: '#f6d4b4' },
  // série « Le patron tyran » (02/12) : le patron riche (héros réincarné), son assistante, l'employé viré et sa petite fille
  ceo:      { top: 'suit', color: '#1c2236', pants: '#1c2236', shoes: '#0c0c10', hair: 'slick', hairColor: '#2a2420', templeColor: '#b8b4ae', acc: ['tie', 'gold_watch', 'pocket'], tieColor: '#8a1a2a', skinTone: '#f0c8a4' },
  assistant:{ top: 'jacket', color: '#6a2a52', pants: '#22222c', shoes: '#1a1a1a', hair: 'bun', hairColor: '#141010', girl: true, acc: ['glasses', 'pearls'], skinTone: '#d8a47a' },
  laid_off: { top: 'cardigan', color: '#6a6f78', pants: '#3a3a44', shoes: '#4a3a2a', hair: 'short', hairColor: '#4a3626', acc: ['stubble'], bags: true, holes: true, skinTone: '#f2caa8' },
  // longue « perdus dans la forêt » (03/12) : Inès, la crush sportive (queue de cheval, veste de rando, sac à dos)
  ines:     { top: 'jacket', color: '#2f8a6a', pants: '#2a2f45', shoes: '#c8502a', hair: 'ponytail', hairColor: '#4a2a18', girl: true, acc: ['backpack'], skinTone: '#e8bc94' },
  lina:     { top: 'tee', color: '#9a7ae8', pants: '#e87aa8', shoes: '#ffffff', hair: 'curly', hairColor: '#2a1810', girl: true, kid: true, acc: ['bows'], accColor: '#f2c12e', skinTone: '#e8b890' },
};
export function roleDef(role) {
  let r = ROLES[role] || ROLES.boy; let n = 0;   // rôle inconnu : passant neutre (listé « à ajouter »)
  while (r.alias && n++ < 4) r = ROLES[r.alias];
  return r;
}

// ------------------------------------------------------------------ visage (texture canvas sur une calotte de sphère)
function ell(g, x, y, rx, ry, rot = 0) { g.beginPath(); g.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2); g.fill(); }
function drawFace(tex, e, girl, R = {}) {
  const { g, c } = tex.userData; const w = c.width, h = c.height;
  g.clearRect(0, 0, w, h);
  const lx = (e.look || 0) * 46, ly = (e.lookY || 0) * 24;
  for (const s of [-1, 1]) {
    const cx = w / 2 + s * 92 + lx, cy = h * 0.47 + ly;
    const wide = e.eyes === 'wide' ? 1.25 : 1, ry = 40 * wide, rx = 60 * wide;
    if (e.eyes === 'happy') {                     // yeux fermés en arc ^ ^
      g.strokeStyle = LINE(); g.lineWidth = 16; g.lineCap = 'round';
      g.beginPath(); g.arc(cx, cy + 14, 40, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke();
    } else if (e.eyes === 'closed') {
      g.strokeStyle = LINE(); g.lineWidth = 14; g.lineCap = 'round';
      g.beginPath(); g.arc(cx, cy - 6, 40, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
    } else if (e.eyes === 'x') {
      g.strokeStyle = LINE(); g.lineWidth = 14; g.lineCap = 'round';
      g.beginPath(); g.moveTo(cx - 30, cy - 30); g.lineTo(cx + 30, cy + 30); g.moveTo(cx + 30, cy - 30); g.lineTo(cx - 30, cy + 30); g.stroke();
    } else if (e.eyes === 'heart') {
      g.fillStyle = '#ff5a8c';
      g.beginPath(); g.moveTo(cx, cy + 34); g.bezierCurveTo(cx - 70, cy - 10, cx - 30, cy - 60, cx, cy - 22); g.bezierCurveTo(cx + 30, cy - 60, cx + 70, cy - 10, cx, cy + 34); g.fill();
    } else {
      g.save(); g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); g.clip();
      g.fillStyle = R.redEyes ? '#ffe4e0' : '#ffffff'; g.fillRect(cx - 80, cy - 60, 160, 120);
      if (R.redEyes) { g.strokeStyle = '#e0505a'; g.lineWidth = 3; for (const [a, b] of [[-55, -8], [52, 10], [-40, 22]]) { g.beginPath(); g.moveTo(cx + a, cy + b); g.lineTo(cx + a * 0.6, cy + b * 0.3); g.lineTo(cx + a * 0.45, cy + b + 6); g.stroke(); } }
      if (girl) { const px = cx + (e.look || 0) * 18, py = cy + 6; g.fillStyle = '#e0709f'; ell(g, px, py, 22, 26); g.fillStyle = '#fff'; ell(g, px + 7, py - 9, 7, 7); }   // pupilles centrées (avec reflet)
      if (e.pupil || (BEIGE() && !girl)) { const pr = BEIGE() ? 1.9 : 1; g.fillStyle = BEIGE() ? '#3a2416' : '#17171f'; ell(g, cx + (e.look || 0) * 14, cy + 4, 9 * pr, 11 * pr); if (BEIGE()) { g.fillStyle = '#fff'; ell(g, cx + (e.look || 0) * 14 + 6, cy - 6, 5, 5); } }
      const lid = clamp(e.lid || 0);
      g.fillStyle = BEIGE() ? (R.skin || R.skinTone || '#f6d2b0') : '#121218'; g.fillRect(cx - 80, cy - 60, 160, 20 + lid * 90 - (wide - 1) * 60);
      if (BEIGE()) { g.strokeStyle = '#2a1a14'; g.lineWidth = 6; g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); g.stroke(); }
      g.restore();
      if (girl) { g.fillStyle = LINE(); for (let k = 0; k < 3; k++) g.fillRect(cx + s * (44 + k * 6) - 3, cy - 38 + k * 10 - lid * 20, 14, 5); }
    }
    // sourcil
    g.fillStyle = BEIGE() ? (R.hairColor || '#3a2416') : '#ffffff'; g.save(); g.translate(cx, cy - 78 - (e.eyes === 'wide' ? 18 : 0) + (e.browY || 0));
    g.rotate(-s * ((e.brow || 0) * 0.38)); g.beginPath(); g.roundRect(-56, -10, 112, 20, 10); g.fill(); g.restore();
    if (R.bags) { g.strokeStyle = 'rgba(150,120,190,0.9)'; g.lineWidth = 7; g.lineCap = 'round'; for (const d of [50, 62]) { g.beginPath(); g.arc(cx, cy + d - 40, 44, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke(); } }
    if (R.bruise && s < 0) {   // œil au beurre noir (violet) + vieux bleu jaunâtre sur la pommette
      const gr = g.createRadialGradient(cx, cy + 6, 48, cx, cy + 6, 100); gr.addColorStop(0, 'rgba(100,40,135,0.9)'); gr.addColorStop(0.5, 'rgba(130,70,160,0.6)'); gr.addColorStop(1, 'rgba(130,70,160,0)');
      g.fillStyle = gr; g.beginPath(); g.ellipse(cx, cy + 6, 100, 84, 0, 0, Math.PI * 2); g.ellipse(cx, cy, 58, 38, 0, 0, Math.PI * 2, true); g.fill('evenodd');
      const g2 = g.createRadialGradient(cx - 30, cy + 110, 4, cx - 30, cy + 110, 40); g2.addColorStop(0, 'rgba(170,160,60,0.7)'); g2.addColorStop(1, 'rgba(170,160,60,0)'); g.fillStyle = g2; ell(g, cx - 30, cy + 110, 44, 30);
    }
    if (e.blush > 0) { g.fillStyle = `rgba(255,90,140,${0.6 * e.blush})`; ell(g, cx + s * 18, cy + 64, 46, 18); }
    if (e.tears > 0) {   // larmes qui COULENT (01/12 : émotions lisibles sur un petit écran) : traînée + gouttes qui descendent
      const T = e.t || 0, len = 70 + e.tears * 60;
      const gr = g.createLinearGradient(0, cy + 28, 0, cy + 28 + len); gr.addColorStop(0, `rgba(110,195,255,${0.95 * e.tears})`); gr.addColorStop(1, 'rgba(110,195,255,0.15)');
      g.fillStyle = gr; g.beginPath(); g.roundRect(cx - 10 + s * 8, cy + 28, 20, len, 10); g.fill();
      for (let i = 0; i < 2; i++) { const yy = cy + 34 + ((T * 70 + i * 55 + (s > 0 ? 25 : 0)) % len); g.fillStyle = `rgba(150,215,255,${e.tears})`; ell(g, cx + s * 8, yy, 13, 17); g.fillStyle = 'rgba(255,255,255,0.9)'; ell(g, cx + s * 8 - 4, yy - 5, 4, 5); }
      g.fillStyle = `rgba(200,235,255,${0.8 * e.tears})`; ell(g, cx + s * 4, cy + 30, 30, 9);   // œil embué
    }
  }
  // bouche
  g.strokeStyle = BEIGE() ? '#6a2a24' : '#ffffff'; g.fillStyle = BEIGE() ? '#6a2a24' : '#ffffff'; g.lineWidth = 12; g.lineCap = 'round';
  const tr0 = e.tremble ? Math.sin((e.t || 0) * 55) * 4 * e.tremble : 0;   // lèvres qui tremblent (tristesse, peur)
  const mx = w / 2 + lx * 0.8 + tr0 * 0.5, my = h * 0.80 + ly + tr0;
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
  const role = spec.role || 'stranger';
  const R = roleDef(role);
  const skinMat = charMat(skinOf(R));
  const topMat = charMat(outfitColor(spec.outfit) || R.color), pantsMat = charMat(R.pants || '#22263a'), shoeMat = charMat(R.shoes || '#eee');
  const root = new THREE.Group(); root.name = 'char:' + role;
  const body = new THREE.Group(); root.add(body);       // pivot global (couché, chute…)
  const hips = new THREE.Group(); hips.position.y = 0.55; body.add(hips);
  const scale = R.baby ? 0.5 : R.kid ? 0.78 : (R.big || 1); const TH = R.thin || 1;
  root.scale.setScalar(scale);

  // jambes : cuisse + tibia + chaussure
  const legs = [-1, 1].map(s => {
    const th = limb(hips, [s * 0.11, 0, 0], 0.27, 0.085 * TH, pantsMat);
    const sh = limb(th.end, [0, 0, 0], 0.27, 0.08 * TH, pantsMat);
    mesh(sph(0.1, 14, 10), shoeMat, sh.end, [0, -0.0, 0.05], [0, 0, 0], [1, 0.62, 1.55]);
    return { thigh: th.p, shin: sh.p };
  });
  // torse
  const torso = new THREE.Group(); hips.add(torso);
  const dress = R.top === 'dress';
  mesh(cap(0.24, 0.3, 8, 18), topMat, torso, [0, 0.27, 0], [0, 0, 0], [1.08 * (R.thin && !R.kid ? 0.88 : 1), 1, 0.82]);
  if (R.stains) for (const [x, y, r, c] of [[-0.08, 0.32, 0.07, '#a89060'], [0.1, 0.18, 0.05, '#8a7448'], [0.02, 0.45, 0.035, '#b8a070'], [-0.12, 0.08, 0.04, '#9a8458']])
    mesh(new THREE.CircleGeometry(r, 14), basic(c, { transparent: true, opacity: 0.75, depthWrite: false }), torso, [x, y, 0.203], [0, x * 1.2, 0]);
  if (R.holes) for (const [x, y, r] of [[0.11, 0.3, 0.03], [-0.06, 0.12, 0.022], [-0.14, 0.4, 0.018]])
    mesh(new THREE.CircleGeometry(r, 10), basic('#15151a'), torso, [x, y, 0.205], [0, x * 1.2, 0]);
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
    if (a === 'tie') { mesh(box(0.06, 0.26, 0.02), toon(R.tieColor || '#c8302a'), torso, [0, 0.38, 0.215]); if (R.tieColor) mesh(box(0.05, 0.04, 0.03), toon(R.tieColor), torso, [0, 0.53, 0.21]); }
    if (a === 'pocket') { mesh(box(0.08, 0.035, 0.012), toon('#f4f4f4', { ov: false }), torso, [-0.15, 0.47, 0.214]); for (const x of [-0.17, -0.13]) mesh(new THREE.ConeGeometry(0.018, 0.04, 4), toon('#f4f4f4', { ov: false }), torso, [x, 0.5, 0.214]); }
    if (a === 'pearls') for (let k = 0; k < 11; k++) { const a2 = Math.PI * (0.15 + 0.7 * k / 10); mesh(sph(0.018, 8, 6), toon('#fbf6ec', { ov: false }), torso, [Math.cos(a2) * 0.13, 0.6 - Math.sin(a2) * 0.1, 0.2 - Math.abs(Math.cos(a2)) * 0.06]); }
    if (a === 'badge') mesh(box(0.07, 0.05, 0.01), toon('#e8c23a'), torso, [-0.12, 0.42, 0.21]);
    if (a === 'bow') mesh(box(0.12, 0.05, 0.03), toon('#1a1a1a'), torso, [0, 0.56, 0.17]);
    if (a === 'chain') mesh(new THREE.TorusGeometry(0.15, 0.018, 6, 20), toon('#e8c23a'), torso, [0, 0.5, 0.06], [Math.PI / 2.4, 0, 0]);
  }
  // bras : bras + avant-bras + main
  const arms = [-1, 1].map(s => {
    const up = limb(torso, [s * 0.29, 0.5, 0], 0.22, 0.07 * Math.max(TH, 0.7), topMat);
    const fo = limb(up.end, [0, 0, 0], 0.2, 0.065 * TH, TH < 1 ? skinMat : topMat, skinMat, 0.075 * Math.max(TH, 0.8));
    up.p.rotation.z = s * 0.12;
    return { up: up.p, fore: fo.p, hand: fo.end, s };
  });
  if ((R.acc || []).includes('gold_watch')) {   // montre en or au poignet gauche (patron)
    const wr = arms[0].hand; mesh(new THREE.TorusGeometry(0.072, 0.022, 8, 20), toon('#e8b830'), wr, [0, 0.07, 0], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.04, 0.04, 0.02, 16), toon('#e8b830'), wr, [0, 0.07, 0.075], [Math.PI / 2, 0, 0]); mesh(cyl(0.03, 0.03, 0.005, 16), glow('#fff8e0'), wr, [0, 0.07, 0.087], [Math.PI / 2, 0, 0]);
  }
  // tête
  const neck = new THREE.Group(); neck.position.y = 0.62; torso.add(neck);
  const head = new THREE.Group(); const HR = R.baby ? 0.46 : 0.4; head.position.y = HR * 0.88; head.scale.setScalar(HR); neck.add(head);
  mesh(sph(1, 48, 32), charMat(skinOf(R), { ot: 0.011 / HR * 0.4 }), head);
  mesh(sph(0.22, 16, 12), basic('#ffffff', { transparent: true, opacity: BEIGE() ? 0.12 : 0.32, depthWrite: false }), head, [-0.42, 0.55, 0.62], [0, 0, 0.6], [1.3, 0.5, 0.3]);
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
  }
  if (H === 'bun' || H === 'pigtails' || H === 'ponytail') {   // mèches sur le front (évite l'effet « bonnet »)
    for (const [x, rz] of [[-0.5, 0.55], [-0.2, 0.3], [0.15, -0.15], [0.45, -0.45]]) mesh(cap(0.12, 0.28, 6, 10), hairMat, head, [x, 0.78, 0.58], [0.75, 0, rz], [1, 1, 0.5]);
    for (const s2 of [-1, 1]) mesh(cap(0.12, 0.5, 6, 10), hairMat, head, [s2 * 0.92, 0.1, 0.25], [0.1, 0, s2 * 0.1]);
  }
  if (H === 'ponytail') {
    mesh(cap(0.22, 0.9, 6, 12), hairMat, head, [0, -0.2, -1.05], [0.5, 0, 0]);
  } else if (H === 'pigtails') {
    for (const s of [-1, 1]) mesh(cap(0.2, 0.55, 6, 12), hairMat, head, [s * 1.0, -0.25, -0.2], [0, 0, s * 0.5]);
  } else if (H === 'bun') {
    mesh(sph(0.42, 20, 14), hairMat, head, [0, 1.0, -0.45]);
  } else if (H === 'curly') {
    for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2; mesh(sph(0.32, 12, 10), hairMat, head, [Math.cos(a) * 0.75, 0.75 + Math.sin(k * 1.7) * 0.08, Math.sin(a) * 0.75 - 0.15]); }
  } else if (H === 'messy') {   // cheveux en bataille, gras
    mesh(new THREE.SphereGeometry(1.07, 40, 24, 0, Math.PI * 2, 0, 1.0), hairMat, head, [0, 0.04, -0.07], [-0.35, 0, 0]);
    for (let k = 0; k < 11; k++) { const a = k / 11 * Math.PI * 2; mesh(new THREE.ConeGeometry(0.2, 0.55, 6), hairMat, head, [Math.cos(a) * 0.62, 0.82 + Math.sin(k * 2.3) * 0.08, Math.sin(a) * 0.62 - 0.12], [Math.sin(a) * 0.9 + 0.2, 0, -Math.cos(a) * 0.9 + Math.sin(k) * 0.4]); }
  } else if (H === 'slick') {   // cheveux plaqués en arrière, raie sur le côté, tempes grises (patron)
    mesh(new THREE.SphereGeometry(1.06, 40, 24, 0, Math.PI * 2, 0, 1.0), hairMat, head, [0, 0.06, -0.1], [-0.45, 0, 0]);
    mesh(cap(0.22, 0.6, 6, 12), hairMat, head, [0.05, 0.9, 0.3], [Math.PI / 2 - 0.25, 0, -0.1], [1.7, 1, 0.45]);   // houppe vers l'arrière
    for (const s2 of [-1, 1]) mesh(sph(0.3, 12, 10), charMat(R.templeColor || R.hairColor), head, [s2 * 0.93, 0.25, -0.15], [0, 0, 0], [0.45, 0.8, 1]);   // tempes grises
  } else if (H === 'bald') {
    for (const s of [-1, 1]) mesh(sph(0.32, 12, 10), hairMat, head, [s * 0.95, 0.0, -0.25], [0, 0, 0], [0.5, 0.9, 1]);
  }
  for (const a of R.acc || []) {
    if (a === 'bows') { const bm = charMat(R.accColor || '#e83a3a'); for (const s of [-1, 1]) { mesh(sph(0.13, 12, 10), bm, head, [s * 0.98, 0.08, -0.2]); for (const t of [-1, 1]) mesh(new THREE.ConeGeometry(0.16, 0.3, 10), bm, head, [s * 0.98, 0.08 + t * 0.2, -0.2], [t > 0 ? 0 : Math.PI, 0, s * 0.3]); } }
    if (a === 'headscarf') { const hm = charMat(R.accColor || '#8a2a3a'); mesh(new THREE.TorusGeometry(1.02, 0.12, 10, 32, Math.PI * 1.15), hm, head, [0, 0.12, -0.05], [-1.2, 0, Math.PI * -0.075 + Math.PI / 2 - Math.PI * 0.5]); mesh(sph(0.2, 12, 10), hm, head, [0, 0.35, -1.0]); mesh(cap(0.08, 0.35, 6, 8), hm, head, [0.1, 0.0, -1.1], [0.4, 0, -0.3]); }
    if (a === 'glasses') { const gm = toon('#e8e8ee', { ov: false }); for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.27, 0.035, 8, 20), gm, head, [s * 0.36, 0.06, 0.95]); mesh(box(0.2, 0.04, 0.04), gm, head, [0, 0.08, 1.0]); }
    if (a === 'cap') { const cm = charMat(R.accColor || '#1c1c28'); mesh(new THREE.SphereGeometry(1.06, 32, 16, 0, Math.PI * 2, 0, 1.15), cm, head, [0, 0.08, 0], [-0.25, 0, 0]); mesh(cyl(0.7, 0.7, 0.06, 24), cm, head, [0, 0.62, 0.75], [0.35, 0, 0], [1, 1, 0.6]); }
    if (a === 'hardhat') { const hm = charMat(R.hatColor || '#f2c12e'); mesh(new THREE.SphereGeometry(1.12, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), hm, head, [0, 0.3, -0.02]); mesh(cyl(1.28, 1.28, 0.07, 28), hm, head, [0, 0.32, 0.1], [0, 0, 0], [1, 1, 1.08]); mesh(box(0.2, 0.16, 1.7, 0.05), hm, head, [0, 1.38, -0.02]); }
    if (a === 'hat') { const hm = charMat(R.hatColor || '#1f2a4a'); mesh(cyl(0.75, 0.85, 0.5, 24), hm, head, [0, 0.95, 0]); mesh(cyl(1.15, 1.15, 0.07, 24), hm, head, [0, 0.72, 0.15]); }
    if (a === 'beard') mesh(new THREE.SphereGeometry(1.03, 32, 16, 0, Math.PI * 2, 2.1, 1.0), charMat(R.beardColor || R.hairColor || '#2a1d14'), head, [0, -0.02, 0.05]);
    if (a === 'stubble') { const st = basic('#2c2420'); for (let k = 0; k < 160; k++) { const th = 2.1 + (k % 9) / 9 * 0.8, ph = (k * 0.618) % 1 * 2.3 - 1.15 + Math.PI / 2; mesh(sph(0.017, 4, 3), st, head, [Math.cos(ph) * Math.sin(th) * 1.01, Math.cos(th) * 1.01, Math.sin(ph) * Math.sin(th) * 1.01]); } }
    if (a === 'chain') { const cm = toon('#e8c23a', { ov: false }); }
    if (a === 'antenna') { mesh(cyl(0.04, 0.04, 0.6), toon('#ccc'), head, [0, 1.25, 0]); mesh(sph(0.12), basic('#ff4a4a'), head, [0, 1.58, 0]); }
    if (a === 'bandage') { const bm = toon('#f0c8a0', { ov: false }); const b = mesh(box(0.55, 0.16, 0.06, 0.05), bm, head, [0.38, 0.62, 0.72], [0, 0.45, -0.35]); mesh(box(0.18, 0.12, 0.065, 0.03), toon('#f8e8d8', { ov: false }), b, [0, 0, 0.01]); }
    if (a === 'party_hat') mesh(new THREE.ConeGeometry(0.3, 0.75, 20), charMat('#f0c23a'), head, [0.55, 1.05, 0.1], [0, 0, -0.5]);
  }
  if (spec.hat === 'party') mesh(new THREE.ConeGeometry(0.3, 0.75, 20), charMat('#f0c23a'), head, [0.55, 1.05, 0.1], [0, 0, -0.5]);

  return { root, body, hips, torso, neck, head, legs, arms, faceTex, R, role, idx, scale,
    seed: idx * 1.37 + (role.length * 0.31), girl: !!R.girl };
}

// ------------------------------------------------------------------ poses
// Chaque action donne : angles des membres + expression. t = temps absolu, u = avancement du plan (0..1).
const EXPR = {
  idle: { mouth: 'line', brow: 0, lid: 0.15 }, snap: { eyes: 'happy', mouth: 'grin', brow: -0.3 }, talk: { mouth: 'talk', brow: 0.1 }, sit_talk: { mouth: 'talk' },
  shock: { eyes: 'wide', mouth: 'O', brow: -0.6 }, scared: { eyes: 'wide', mouth: 'wave', brow: -0.9, sweat: 1, tremble: 0.8 },
  laugh: { eyes: 'happy', mouth: 'grin', brow: -0.2 }, celebrate: { eyes: 'happy', mouth: 'grin' }, cheer: { eyes: 'happy', mouth: 'open' },
  cry: { eyes: 'closed', mouth: 'sad', brow: -1.0, tears: 1, tremble: 1 }, sad: { mouth: 'sad', brow: -0.9, lid: 0.45, lookY: 0.6, tears: 0.45, tremble: 0.6 },
  think: { mouth: 'smirk', brow: 0.3, look: 0.6, lookY: -0.6 }, angry: { mouth: 'wave', brow: 0.9, lid: 0.25 },
  love: { eyes: 'heart', mouth: 'smile', blush: 1 }, sleep: { eyes: 'closed', mouth: 'o' }, lie: { eyes: 'closed', mouth: 'line' },
  // couché mais : en larmes / qui se réveille en sursaut / triste qui chuchote (01/12)
  lie_cry: { eyes: 'closed', mouth: 'sad', brow: -1.0, tears: 1, tremble: 1 }, lie_awake: { eyes: 'wide', mouth: 'O', brow: -0.6 }, lie_sad: { mouth: 'sad', brow: -0.8, lid: 0.4, tears: 0.4, tremble: 0.5 },
  tired: { lid: 0.65, mouth: 'wave', brow: -0.4 }, facepalm: { eyes: 'closed', mouth: 'wave', brow: -0.6 }, shrug: { mouth: 'smirk', brow: -0.5 },
  wave: { mouth: 'smile', eyes: 'happy' }, point: { mouth: 'open', brow: 0.2 }, jump: { eyes: 'happy', mouth: 'grin' },
  dance: { eyes: 'happy', mouth: 'grin' }, eat: { mouth: 'chew', eyes: 'happy' }, drink: { mouth: 'o', lid: 0.3 },
  phone: { mouth: 'line', lookY: 0.6, lid: 0.3 }, read: { lookY: 0.7, lid: 0.35 }, write: { lookY: 0.8, lid: 0.4 },
  type: { lookY: 0.4, lid: 0.3, pupil: false }, play: { mouth: 'grin', brow: 0.4 }, sneak: { mouth: 'wave', look: 0.6, brow: 0.3 },
  run: { mouth: 'open', brow: 0.4 }, walk: { mouth: 'line' }, clap: { eyes: 'happy', mouth: 'grin' }, hug: { eyes: 'happy', mouth: 'smile', blush: 0.6 },
  push: { mouth: 'wave', brow: 0.8 }, look_around: { mouth: 'o' }, bow: { eyes: 'closed', mouth: 'smile' }, strong: { mouth: 'grin', brow: 0.6 },
  fall: { eyes: 'x', mouth: 'O' }, fly: { eyes: 'happy', mouth: 'open' }, float: { mouth: 'o' }, shrink: { eyes: 'wide', mouth: 'o' }, grow: { mouth: 'grin' },
  sit: { mouth: 'line', lid: 0.2 }, cower: { eyes: 'wide', mouth: 'wave', brow: -0.9, look: -0.3, tremble: 0.8 }, cook: { mouth: 'line', lookY: 0.6, lid: 0.25 },
  devour: { mouth: 'chew', eyes: 'happy' }, comfort: { mouth: 'sad', brow: -0.6, lid: 0.35, lookY: 0.5 }, carry: { mouth: 'line', lid: 0.25 }, crack: { mouth: 'line', lookY: 0.7, lid: 0.3 }, place: { mouth: 'line', lookY: 0.6, lid: 0.2, brow: -0.2 }, pack: { mouth: 'wave', brow: -0.8, look: 0.6, sweat: 1 }, tremble: { mouth: 'wave', brow: -0.8, lid: 0.3, lookY: 0.5, tremble: 1, tears: 0.3 }, whisper: { mouth: 'o', brow: -0.5, look: 0.5 }, shield: { eyes: 'wide', mouth: 'wave', brow: -0.9 }, blush: { mouth: 'wave', blush: 1, look: -0.4, lookY: 0.4 }, kiss: { eyes: 'closed', mouth: 'o', blush: 1 }, give: { mouth: 'smile', eyes: 'happy', blush: 0.4 }, give_cold: { mouth: 'wave', brow: 0.75, lid: 0.35, look: -0.5 }, nervous: { mouth: 'wave', brow: -0.6, sweat: 1, blush: 0.4 },
};
export const SITTING = new Set(['sit', 'sit_talk', 'devour', 'write', 'type', 'play', 'eat_sit', 'drive', 'sit_fire', 'crouch', 'blow_fire', 'write_ground', 'wrap_blanket']);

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
    // série « TA crush » (01/12) : baiser (yeux fermés, penché en avant), tendre un objet (le mot)
    case 'kiss': raise(L, 0.5, -0.1, 0.6); raise(Rr, 0.5, -0.1, 0.6); torso.rotation.x = 0.14; neck.rotation.x = -0.12; break;
    case 'give': case 'give_cold': raise(Rr, 1.3, 0.0, 0.25); raise(L, 0.2, 0, 0.2); torso.rotation.x = 0.06; break;
    case 'hug': case 'comfort': raise(L, 1.4, 0.1, 0.8); raise(Rr, 1.4, 0.1, 0.8); if (action === 'comfort') { neck.rotation.x = 0.3; torso.rotation.x = 0.1; } break;
    // gestes visibles (01/12) : porter le sac, casser un œuf, poser une assiette, préparer un sac en cachette
    case 'carry': raise(L, 0.9, -0.15, 1.4); raise(Rr, 0.9, -0.15, 1.4); torso.rotation.x = -0.05; break;
    case 'crack': { const tap = Math.max(0, Math.sin(k * 7)); raise(Rr, 1.0 + tap * 0.25, 0.05, 1.3 - tap * 0.4); raise(L, 0.95, -0.05, 1.2); neck.rotation.x = 0.4; break; }
    case 'place': { const d = 0.5 + 0.5 * Math.sin(k * 2.5); raise(L, 0.9 + d * 0.5, 0.05, 0.5); raise(Rr, 0.9 + d * 0.5, 0.05, 0.5); torso.rotation.x = 0.1 + d * 0.25; neck.rotation.x = 0.3; break; }
    case 'pack': { const d = Math.sin(k * 3); torso.rotation.x = 0.55; raise(L, 1.3 + d * 0.15, 0.1, 0.3); raise(Rr, 1.3 - d * 0.15, 0.1, 0.3); neck.rotation.y = Math.sin(k * 0.9) > 0.6 ? 0.7 : 0; break; }
    case 'push': raise(L, 1.5, 0.15, 0.2); raise(Rr, 1.5, 0.15, 0.2); torso.rotation.x = 0.3; break;
    case 'look_around': neck.rotation.y = Math.sin(k * 2.2) * 0.8; break;
    case 'bow': torso.rotation.x = 0.7 * ease(u * 3); break;
    case 'strong': raise(L, 0.1, 1.6, 2.4); raise(Rr, 0.1, 1.6, 2.4); break;
    case 'dance': { body.position.y = Math.abs(Math.sin(k * 6)) * 0.08; torso.rotation.z = Math.sin(k * 6) * 0.15; raise(L, 0.3, 1.5 + Math.sin(k * 6) * 0.6, 1.2); raise(Rr, 0.3, 1.5 - Math.sin(k * 6) * 0.6, 1.2); break; }
    case 'phone': raise(Rr, 1.0, -0.15, 2.0); neck.rotation.x = 0.25; break;
    case 'read': raise(L, 0.9, -0.25, 1.3); raise(Rr, 0.9, -0.25, 1.3); neck.rotation.x = 0.3; break;
    case 'eat': case 'drink': { const b = (Math.sin(k * 4) + 1) / 2; raise(Rr, 0.8 + b * 0.4, -0.1, 1.6 + b * 0.8); break; }
    case 'type': case 'write': case 'play': raise(L, 1.0, 0.0, 0.8); raise(Rr, 1.0, 0.0, 0.8); L.fore.rotation.x += Math.sin(k * 15) * 0.05; neck.rotation.x = 0.2; break;
    case 'cower': hips.position.y = 0.4; for (const Lg of legs) { Lg.thigh.rotation.x = -0.9; Lg.shin.rotation.x = 1.5; } torso.rotation.x = 0.35; raise(L, 2.3, 0.3, 1.9); raise(Rr, 2.3, 0.3, 1.9); body.position.x = Math.sin(k * 40) * 0.006; break;
    case 'shield': raise(L, 1.2, -0.4, 1.0); raise(Rr, 1.2, -0.4, 1.0); torso.rotation.x = 0.15; body.position.x = Math.sin(k * 40) * 0.005; break;
    case 'tremble': neck.rotation.x = 0.3; torso.rotation.x = 0.1; raise(L, 0.5, -0.1, 1.4); raise(Rr, 0.5, -0.1, 1.4); body.position.x = Math.sin(k * 45) * 0.006; break;
    case 'cook': { const c = k * 5; raise(Rr, 0.9 + Math.sin(c) * 0.1, 0.1, 0.9 + Math.cos(c) * 0.15); raise(L, 0.8, 0.0, 0.7); neck.rotation.x = 0.35; break; }
    case 'devour': { const b = Math.abs(Math.sin(k * 9)); raise(Rr, 1.0 + b * 0.5, -0.1, 1.7 + b * 0.6); raise(L, 0.9, -0.2, 1.2); neck.rotation.x = 0.25 - b * 0.1; break; }
    case 'whisper': raise(Rr, 1.2, -0.2, 2.4); neck.rotation.z = -0.15; torso.rotation.z = -0.08; break;
    case 'drive': raise(L, 1.1, 0.1, 0.5); raise(Rr, 1.1, 0.1, 0.5); break;
    case 'tired': neck.rotation.x = 0.25; torso.rotation.x = 0.15; for (const A of arms) A.up.rotation.z = A.s * 0.05; break;
    case 'sleep': case 'lie': case 'lie_cry': case 'lie_awake': case 'lie_sad': body.rotation.x = -Math.PI / 2; body.position.set(0, opts.lieY ?? 0.2, opts.lieZ ?? -0.75); neck.rotation.set(0, 0.3, 0); break;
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
  e.t = k;
  drawFace(ch.faceTex, e, ch.girl, ch.R);
  return e;
}

/** Point du monde de la tête (pour la caméra / bulles). */
export function headPos(ch) { const v = new THREE.Vector3(); ch.head.getWorldPosition(v); return v; }
export function handOf(ch, side = 1) { return ch.arms[side > 0 ? 1 : 0].hand; }

export const isLying = (a) => a === 'sleep' || a === 'lie' || (a || '').startsWith('lie_');
