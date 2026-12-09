// Personnages 2D dessinés posés dans le décor 3D (« cartes » tournées vers la caméra), comme les Shorts de Mr omi.
// Style PAR DÉFAUT depuis le 03/12 (validé par Bryan) ; SPEC.char_style = '3d' pour revenir aux persos 3D. Même interface que chars.js (root, head, arms[i].hand, scale) pour que director.js
// les place, les cadre et leur donne des objets sans rien changer d'autre. Le dessin est refait à chaque image
// (expression, clignement, marche, larmes…) avec toon2d.js, puis appliqué comme texture sur la carte.
import * as THREE from 'three';
import { Pen, bodyFront, INK, mix, FACE } from './toon2d.js';
import { roleDef, SITTING, isLying } from './chars.js';

const SU = 0.00216;   // mètres par unité de dessin : 1000 unités = 2,16 m (semelles à y = 975)
const CARD = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();   // semelles à y = 0
const K = 1.0;        // résolution du dessin (600 × 1000 px)

// tenues : d'après ROLES (couleurs, coiffure, accessoires de la série), avec quelques détails dessinés en plus.
// Règle (Bryan, 03/12) : une fille doit se lire fille de loin → cheveux longs ou couettes, robe pour les petites.
const EXTRA = {
  ceo: { tie: '#a81e2e', shirt: '#f4f4f4', watch: true },
  lina: { bows: '#f2c12e', curls: true, pigtails: true },
};
function outfitOf(role) {
  const R = roleDef(role) || {};
  const acc = R.acc || [], hair = R.hair || 'short';
  const o = { jacket: R.color || '#3f6fb5', pants: R.pants || '#3b3f52', boots: R.shoes || '#4a3426', hat: 'hair', hair: R.hairColor || '#3a2416',
    skin: R.skinTone || R.skin || '#f2caa8', build: R.kid || R.baby ? 'kid' : 'adult' };
  if (hair === 'bald' || hair === 'none') o.hat = null;
  if (acc.includes('cap') || acc.includes('hat')) { o.hat = 'cap'; o.cap = R.accColor || R.hatColor || '#3a4a6a'; }
  if (R.girl && R.kid) o.dress = R.pants || '#e87aa8';   // petite fille : robe (lisible de loin)
  const x = { ...(EXTRA[role] || {}) };
  if (R.girl) { x.lashes = true; if (hair === 'bun') x.bun = true; else if (hair === 'ponytail') x.ponytail = true; else x.longHair = true;
    if (hair === 'pigtails' || (R.kid && !x.bun)) x.pigtails = true; }
  if (hair === 'curly' && !R.girl) x.curls = true;
  if (acc.includes('glasses')) x.glasses = true;
  if (acc.includes('stubble') || acc.includes('beard')) x.stubble = true;
  if (acc.includes('pearls')) x.pearls = true;
  if (acc.includes('bows')) x.bows = x.bows || R.accColor || '#e83a3a';
  if (acc.includes('tie') && !x.tie) { x.tie = R.tieColor || '#a81e2e'; x.shirt = '#f4f4f4'; }
  if (R.top === 'cardigan') x.cardigan = true;
  if (acc.includes('headscarf')) x.scarf = R.accColor || '#8a2a3a';
  if (acc.includes('antenna')) x.antenna = true;
  if (acc.includes('backpack')) x.backpack = R.packColor || '#c8502a';
  if (R.bruise) x.bruise = true;              // série « corps » ép. 1 : œil au beurre noir (Lucas)
  if (acc.includes('bandage')) x.bandage = true;
  return { o, x, R };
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
    case 'celebrate': case 'cheer': case 'dance': case 'jump': case 'strong': P.expr = 'laugh'; P.wave = 0.5 + 0.5 * Math.sin(t * 9); P.tilt = Math.sin(t * 8) * 4; break;
    case 'love': case 'kiss': P.expr = 'smile_closed'; P.headTilt = Math.sin(t * 2) * 6; break;
    case 'facepalm': P.expr = 'tired'; P.headTilt = 8; break;
    case 'shrug': P.expr = 'nervous'; break;
    case 'clap': P.expr = 'grin'; break;
    case 'point': case 'whisper': case 'give': P.expr = 'talk'; break;
    case 'give_cold': P.expr = 'stern'; break;
    case 'tremble': case 'shield': P.expr = 'scared'; P.tilt = Math.sin(t * 40) * 1.2; break;
    case 'hug': case 'comfort': P.expr = 'sad'; P.headTilt = 6; break;
    case 'eat': case 'drink': case 'devour': case 'eat_sit': P.expr = Math.sin(t * 9) > 0 ? 'talk' : 'smile_closed'; break;
    case 'fall': P.expr = 'shock'; P.tilt = Math.sin(t * 3) * 25; break;
    case 'snap': P.expr = 'grin'; P.wave = 0.9; break;
    case 'sleep': case 'lie': case 'lie_awake': P.expr = a === 'lie_awake' ? 'tired' : 'neutral'; P.sleep = a !== 'lie_awake'; break;
    case 'lie_cry': P.expr = 'cry'; P.tears = 1; break;
    case 'lie_sad': P.expr = 'sad'; break;
    case 'drive': case 'type': case 'write': case 'play': case 'read': case 'cook': case 'crack': case 'place': case 'pack': case 'carry': P.expr = 'neutral'; P.look = 0.3; break;
    case 'sneak': P.mode = 'stroll'; P.phase = (t * 0.9) % 1; P.expr = 'nervous'; P.tilt = 6; break;
    case 'carry_back': P.expr = 'tired'; P.tilt = 7; P.mode = 'stroll'; P.phase = (t * 1.2) % 1; break;
    case 'carried': P.expr = 'pained'; P.headTilt = 8; break;
    case 'back_away': P.expr = 'scared'; P.mode = 'stroll'; P.phase = 1 - (t * 1.2) % 1; P.tilt = -5; break;
    case 'shiver': P.expr = 'tired'; P.tilt = Math.sin(t * 45) * 1.5; P.headTilt = 4; break;
    case 'wrap_blanket': P.expr = 'smile_closed'; P.blanket = true; P.tilt = Math.sin(t * 40) * 0.8; break;
    case 'sit_fire': case 'crouch': P.expr = 'neutral'; P.look = 0.2; break;
    case 'blow_fire': P.expr = 'whistle'; P.tilt = 6; break;
    case 'write_ground': P.expr = 'think'; P.headTilt = 8; break;
    case 'hold_hands_walk': P.mode = 'stroll'; P.phase = (t * 1.7) % 1; P.expr = 'smile'; break;
    case 'nervous': case 'look_around': P.expr = 'nervous'; P.look = Math.sin(t * 2.2); break;
    default: break;
  }
  return P;
}

// ------------------------------------------------------------------ JEU D'ACTEUR « pro » (09/12)
// Modèle : Shorts Ricks Clips (10-36 M vues). Mesure image par image : l'expression change toutes les 0,1-0,3 s,
// à chaque mot de la voix, avec un petit « pop » du corps ; les yeux bougent ; la bouche suit le volume de la voix.
// Activé par SPEC.motion = 'pro' : opts.beat = {i, k, kw} (n° du mot en cours, temps depuis son début, mot-clé ?)
// et opts.env = volume de la voix (0-1) à cet instant.
const ACT = {
  talk:    ['talk', 'stern', 'shock', 'think', 'nervous', 'stern'],
  scared:  ['scared', 'shock', 'nervous', 'pained', 'shock', 'scared'],
  shock:   ['shock', 'scared', 'shock', 'pained', 'nervous'],
  nervous: ['nervous', 'smile', 'scared', 'think', 'nervous', 'shock'],
  think:   ['think', 'nervous', 'stern', 'think', 'smile'],
  smile:   ['smile', 'smile_closed', 'grin', 'think', 'smile'],
  angry:   ['angry', 'stern', 'angry', 'pained', 'shock'],
  sad:     ['sad', 'cry', 'sad', 'pained', 'tired'],
  happy:   ['laugh', 'grin', 'smile_closed', 'relief_open'],
  sneak:   ['nervous', 'stern', 'think', 'smile'],
  neutral: ['neutral', 'think', 'smile', 'stern', 'nervous'],
};
const ACT_OF = { talk: 'talk', sit_talk: 'talk', point: 'talk', give: 'talk', whisper: 'scared', give_cold: 'angry',
  scared: 'scared', cower: 'scared', tremble: 'scared', shield: 'scared', back_away: 'scared', run: 'scared',
  shock: 'shock', surprised: 'shock', fall: 'shock', nervous: 'nervous', look_around: 'nervous', shrug: 'nervous',
  think: 'think', smile: 'smile', love: 'smile', angry: 'angry', fist: 'angry', sad: 'sad', cry: 'sad', tired: 'sad',
  happy: 'happy', laugh: 'happy', celebrate: 'happy', cheer: 'happy', dance: 'happy', wave: 'happy', sneak: 'sneak' };
export const SPEAKING = new Set(['talk', 'sit_talk', 'point', 'give', 'whisper', 'give_cold']);
const prnd = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function act(ch, action, P, beat, env) {
  const a = action || 'idle'; if (P.sleep || isLying(a)) return;
  const pal = ACT[ACT_OF[a] || 'neutral'];
  const i = beat.i + ch.idx * 3, r = prnd(i * 7 + ch.seed);
  // émotion du mot (la 1re de la palette revient souvent : l'émotion du plan reste lisible)
  const e = r < 0.4 || beat.i < 0 ? pal[0] : pal[1 + Math.floor(prnd(i * 13 + ch.seed) * (pal.length - 1))];
  const F = FACE[e] || FACE.neutral;
  let m = F.mouth;
  if (SPEAKING.has(a)) m = env > 0.55 ? 'O' : env > 0.3 ? (F.mouth === 'teeth' ? 'teeth' : 'grin') : env > 0.1 ? 'o' : F.mouth;   // bouche calée sur la voix
  P.expr = { eye: F.eye, brow: F.brow, mouth: m };
  P.exprName = e; P.env = env; P.mouthOpen = SPEAKING.has(a) ? Math.min(1, env * 1.6) : 0;   // pour les autres dessinateurs (toi2d.js, PR 60) : nom d'expression + ouverture de bouche 0-1
  if (e === 'nervous') P.expr = 'nervous';   // goutte de sueur dessinée
  // les yeux filent d'un côté à l'autre, la tête et le corps changent d'inclinaison à chaque mot (avec rebond)
  // FLUIDE (09/12, Bryan : « chez nous ce sont plusieurs images, chez lui c'est fluide ») : rien ne saute d'une valeur
  // à l'autre ; regard, tête et corps glissent de la pose du mot précédent à celle du mot en cours (0,22 s, avec dépassement)
  const k = clamp01(beat.k / 0.14), bk = 1 - k, sm = easeOutBack(clamp01(beat.k / 0.22));
  const tw = (f) => f(i - 1) + (f(i) - f(i - 1)) * sm;
  P.look = tw(j => (prnd(j * 3.1) - 0.5) * 1.6);
  P.headTilt = (P.headTilt || 0) + tw(j => (prnd(j * 5.3 + 1) - 0.5) * 12);
  P.tilt = (P.tilt || 0) + tw(j => (prnd(j * 9.7 + 2) - 0.5) * 5);
  // le corps vit en continu (respiration, balancement, hochement de tête quand il parle)
  const t = ch.t;
  P.tilt += Math.sin(t * 2.3 + ch.seed) * 2.2;
  P.headTilt += Math.sin(t * 3.1 + ch.seed * 2) * 2.5 + (SPEAKING.has(a) ? env * 5 * Math.sin(t * 9) : 0);
  P.breath = Math.sin(t * 2.6 + ch.seed);
  P.pop = beat.kw ? bk * 1.6 : bk;   // mot-clé : rebond plus fort
}
const easeOutBack = (x) => { const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const easeInOut = (x) => x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;

// GESTES (03/12, Bryan : « trouve un moyen pour les gestes ») : bras dessinés par pose, [coudeX, coudeY, mainX, mainY, devant]
// en hauteur de tête (HH) depuis l'épaule, X vers l'extérieur, Y vers le bas. Bras pendant ≈ [0.12, 0.48, 0.14, 0.92].
const G = {
  hang: [0.12, 0.48, 0.14, 0.92], point: [0.34, -0.02, 0.78, -0.12], hips: [0.42, 0.32, 0.12, 0.66], head: [0.46, -0.34, 0.1, -0.66],
  face: [0.3, 0.3, -0.1, -0.5], cheek: [0.32, 0.18, 0.08, -0.48], reach: [0.32, 0.22, 0.62, 0.18], carry: [0.3, 0.42, -0.02, 0.58],
  up: [0.3, -0.32, 0.4, -0.8], open: [0.46, 0.14, 0.78, 0.02], shrug: [0.38, 0.28, 0.6, 0.02], chin: [0.3, 0.38, 0.0, -0.2],
  cross: [0.22, 0.44, -0.26, 0.4], ear: [0.32, 0.3, 0.26, -0.52], warm: [0.24, 0.38, 0.06, 0.34], defend: [0.3, 0.16, 0.16, -0.22],
  mouth: [0.3, 0.32, 0.02, -0.3], chest: [0.24, 0.42, -0.04, 0.22], palm: [0.32, 0.3, 0.5, 0.12], fist: [0.34, -0.1, 0.36, -0.52],
  book: [0.26, 0.4, 0.02, 0.36], wipe: [0.3, 0.26, -0.02, -0.4],
};
const lerpA = (a, b, k) => a.map((v, i) => i < 4 ? v + (b[i] - v) * k : (k < 0.5 ? a[i] : b[i]));
const wob = (g, t, f, amp) => [g[0], g[1] + Math.sin(t * f) * amp, g[2] + Math.sin(t * f + 1) * amp * 0.6, g[3] + Math.sin(t * f) * amp, g[4]];
// geste -> [bras gauche, bras droit] (null = bras normal)
function gesture(name, t, seed) {
  const k = 0.5 + 0.5 * Math.sin(t * 7);
  switch (name) {
    case 'talk': {   // gestes de la parole : change de geste toutes les ~1,6 s (main ouverte, montrer, mains sur les hanches…)
      const seq = ['palm', 'open', 'point', 'hips', 'chest', 'shrug', 'palm'], i = (gesture.beat != null ? Math.floor(gesture.beat / 2) + seed : Math.floor(t / 1.6 + seed)) % seq.length, n = seq[i];   // « pro » : nouveau geste tous les 2 mots
      const R = wob(G[n], t, 5, 0.035), L = n === 'open' || n === 'shrug' || n === 'hips' ? wob(G[n], t + 0.4, 5, 0.03) : null;
      return [L, R];
    }
    case 'point': return [null, G.point];
    case 'hips': case 'angry': return [G.hips, G.hips];
    case 'head': case 'panic': return [wob(G.head, t, 9, 0.02), wob(G.head, t + 1, 9, 0.02)];
    case 'shock': return [G.cheek, G.cheek];
    case 'cry': return Math.sin(t * 0.9 + seed) > -0.2 ? [G.face, G.face] : [null, G.wipe];
    case 'facepalm': return [null, G.face];
    case 'scared': case 'cower': case 'shield': return [wob(G.defend, t, 30, 0.01), wob(G.defend, t + 2, 30, 0.01)];
    case 'tremble': return [wob(G.cross, t, 40, 0.01), wob(G.cross, t, 40, 0.01)];
    case 'cheer': case 'celebrate': case 'jump': case 'strong': return [wob(G.up, t, 9, 0.06), wob(G.up, t + 1.5, 9, 0.06)];
    case 'dance': return [wob(G.up, t, 6, 0.12), wob(G.open, t + 1, 6, 0.1)];
    case 'shrug': return [G.shrug, G.shrug];
    case 'think': return [G.cross, G.chin];
    case 'carry': case 'pack': case 'place': case 'cook': return [G.carry, G.carry];
    case 'give': case 'give_cold': return [null, G.reach];
    case 'push': return [G.reach, G.reach];
    case 'hug': return [G.open, G.open];
    case 'comfort': return [null, G.reach];
    case 'love': case 'kiss': return [G.chest, G.chest];
    case 'phone': return [null, G.ear];
    case 'read': case 'type': case 'write': case 'play': return [G.book, G.book];
    case 'eat': case 'drink': case 'devour': case 'eat_sit': return [null, lerpA(G.carry, G.mouth, k)];
    case 'clap': { const c = Math.abs(Math.sin(t * 10)); return [[0.28, 0.32, 0.06 + 0.12 * c, 0.2, 1], [0.28, 0.32, 0.06 + 0.12 * c, 0.2, 1]]; }
    case 'warm': return [wob(G.warm, t, 3, 0.02), wob(G.warm, t + 1, 3, 0.02)];
    case 'arms_crossed': case 'cross': case 'sulk': return [G.cross, G.cross];
    case 'fist': return [null, wob(G.fist, t, 12, 0.03)];
    case 'carry_back': return [[0.3, 0.42, 0.1, 0.78], [0.3, 0.42, 0.1, 0.78]];
    case 'sneak': return [[0.3, 0.3, 0.32, 0.5], [0.3, 0.2, 0.1, -0.3]];
    case 'carried': return [[0.3, 0.1, -0.1, 0.3, 1], [0.3, 0.1, -0.1, 0.3, 1]];
    case 'back_away': return [G.defend, G.open];
    case 'shiver': case 'wrap_blanket': return [wob(G.cross, t, 40, 0.012), wob(G.cross, t + 1, 40, 0.012)];
    case 'sit_fire': case 'crouch': return [G.warm, G.warm];
    case 'blow_fire': return [[0.24, 0.3, 0.05, 0.12, 1], [0.24, 0.3, 0.05, 0.12, 1]];
    case 'write_ground': return [null, [0.32, 0.4, 0.5, 0.7 + Math.sin(t * 6) * 0.04]];
    case 'hold_hands_walk': return [null, [0.2, 0.45, 0.42, 0.72]];
    case 'wave': return null;
    case 'tired': return [G.hang, G.hang];
    default: return null;
  }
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
      if (x.backpack) for (const sd of [-1, 1]) p.line([[tcx + sd * 14 * u, chin + 2 * u], [tcx + sd * 18 * u, chin + 0.5 * HH]], mix(x.backpack, INK, 0.35), 5 * u, false);
      if (P.blanket) { const T2 = b.T || { a: 0.3 * b.W }; p.poly([[tcx - 1.25 * T2.a, chin - 0.05 * HH], [tcx + 1.25 * T2.a, chin - 0.05 * HH], [tcx + 1.4 * T2.a, chin + 1.2 * HH], [tcx - 1.4 * T2.a, chin + 1.2 * HH]], '#e8b830', 3 * u);
        for (let i = 0; i < 5; i++) p.line([[tcx - T2.a + i * 0.5 * T2.a, chin + 0.1 * HH], [tcx - T2.a + i * 0.5 * T2.a + 6 * u, chin + 1.1 * HH]], 'rgba(255,250,200,0.8)', 2 * u, false); }
      if (x.cardigan) for (let i = 0; i < 3; i++) p.dot(tcx + 9 * u, chin + 0.2 * HH + i * 0.16 * HH, 2.4 * u, '#d8d0c0');
      if (x.pearls) for (let i = 0; i < 9; i++) { const a = Math.PI * (0.15 + 0.7 * i / 8); p.dot(tcx + Math.cos(a) * 16 * u, chin + 3 * u + Math.sin(a) * 9 * u, 2.6 * u, '#fbf6ec'); }
    },
    behindHead: (p, b) => {   // cheveux longs derrière la tête (filles) : masse jusqu'aux épaules + deux couettes
      if (x.ponytail) { const { hc, u, H, facing } = b, s = facing || 1, sw = Math.sin(t * 4) * 4 * u, bx = 300 - s * H.a * 0.7, by = hc - H.b * 0.55;
        p.poly([[bx, by - 12 * u], [bx - s * 40 * u + sw, by + 10 * u], [bx - s * 46 * u + sw, by + 70 * u], [bx - s * 26 * u + sw, by + 110 * u], [bx - s * 14 * u, by + 50 * u], [bx + s * 6 * u, by + 6 * u]], o.hair, 2.6 * u); }
      if (!x.longHair) return;
      const { hc, u, H, facing } = b, col = o.hair, sx = 300 + 3 * u * facing;
      const pts = [];
      for (let i = 0; i <= 20; i++) { const a = Math.PI * (1 + i / 20); pts.push([sx + Math.cos(a) * H.a * 1.12, hc + Math.sin(a) * H.b * 1.1]); }
      pts.push([sx + H.a * 1.18, hc + H.b * 1.25], [sx + H.a * 0.8, hc + H.b * 1.3], [sx + H.a * 0.3, hc + H.b * 1.0], [sx - H.a * 0.3, hc + H.b * 1.0], [sx - H.a * 0.8, hc + H.b * 1.3], [sx - H.a * 1.18, hc + H.b * 1.25]);
      p.poly(pts, col, 2.8 * u);
      if (x.pigtails) for (const s of [-1, 1]) {
        const bx = sx + s * H.a * 1.08, by = hc + H.b * 0.15, sw = Math.sin(t * 3 + s) * 3 * u;
        p.poly([[bx, by - 10 * u], [bx + s * 30 * u + sw, by + 18 * u], [bx + s * 34 * u + sw, by + 62 * u], [bx + s * 20 * u + sw, by + 92 * u], [bx + s * 6 * u, by + 60 * u], [bx - s * 4 * u, by + 14 * u]], col, 2.6 * u);
      }
    },
    extraHead: (p, b) => {
      const { hc, W, u, H, arms, facing } = b, fx = 300 + 7 * u * facing;
      if (x.stubble) for (let i = 0; i < 26; i++) { const a = Math.PI * (0.15 + 0.7 * ((i * 0.618) % 1)), r = 0.72 + 0.2 * ((i * 0.37) % 1); p.dot(fx + Math.cos(a) * H.a * r * 0.85, hc + Math.sin(a) * H.b * r * 0.95, 1.4 * u, mix(o.hair, INK, 0.3)); }
      if (x.bows) for (const s of [-1, 1]) { const bx = x.pigtails ? 300 + s * 1.1 * H.a : 300 + s * 0.86 * H.a, by = x.pigtails ? hc + 0.05 * H.b : hc - 0.55 * H.b; p.poly([[bx, by], [bx - 14 * u, by - 10 * u], [bx - 14 * u, by + 10 * u]], x.bows, 2.4 * u); p.poly([[bx, by], [bx + 14 * u, by - 10 * u], [bx + 14 * u, by + 10 * u]], x.bows, 2.4 * u); p.ell(bx, by, 4.5 * u, 4.5 * u, x.bows, 2.2 * u); }
      if (x.curls) for (let i = 0; i < 9; i++) { const a = Math.PI * (1.08 + 0.84 * i / 8); p.ell(300 + Math.cos(a) * H.a * 1.0, hc + Math.sin(a) * H.b * 1.02, 13 * u, 12 * u, o.hair, 2.6 * u); }
      if (x.bun) p.ell(300, hc - H.b * 1.05, 22 * u, 18 * u, o.hair, 3 * u);
      if (x.scarf) p.poly([[300 - H.a * 1.02, hc - 0.1 * H.b], [300 - H.a * 0.8, hc - 0.95 * H.b], [300, hc - 1.12 * H.b], [300 + H.a * 0.8, hc - 0.95 * H.b], [300 + H.a * 1.02, hc - 0.1 * H.b], [300 + H.a * 0.7, hc - 0.6 * H.b], [300 - H.a * 0.7, hc - 0.6 * H.b]], x.scarf, 2.6 * u);
      if (x.antenna) { p.line([[300, hc - H.b], [300, hc - H.b - 30 * u]], INK, 3 * u, false); p.ell(300, hc - H.b - 34 * u, 7 * u, 7 * u, '#ff5a5a', 2.4 * u); }
      if (x.lashes) for (const s of [-1, 1]) { const ex = fx + s * 13 * u, ey = hc - 5 * u; for (const k of [-1, 0, 1]) p.line([[ex + s * (4 + 3 * k) * u, ey], [ex + s * (7 + 4 * k) * u, ey - 6 * u]], INK, 1.8 * u, false); }
      if (x.bruise) {   // œil au beurre noir (violet) autour de l'œil gauche + vieux bleu jaunâtre sur la pommette
        const ex = fx - 13 * u; p.ell(ex, hc + 2 * u, 19 * u, 16 * u, 'rgba(150,80,190,0.32)', 0); p.ell(ex, hc + 4 * u, 14 * u, 11 * u, 'rgba(110,40,150,0.38)', 0);
        p.dot(ex - 6 * u, hc + 22 * u, 7 * u, 'rgba(190,170,60,0.55)');
      }
      if (x.bandage) { const bx = fx + 16 * u, by = hc - 0.62 * H.b, c = Math.cos(-0.5), s2 = Math.sin(-0.5), q = (dx, dy) => [bx + dx * c - dy * s2, by + dx * s2 + dy * c];
        p.poly([q(-20 * u, -6 * u), q(20 * u, -6 * u), q(20 * u, 6 * u), q(-20 * u, 6 * u)], '#f2cfa6', 2 * u); p.poly([q(-6 * u, -5 * u), q(6 * u, -5 * u), q(6 * u, 5 * u), q(-6 * u, 5 * u)], '#fbe8d6', 1.2 * u); }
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
  const hand = (s) => { const h = new THREE.Object3D(); h.position.set(s * (kid ? 0.28 : 0.34), kid ? 0.62 : 0.86, 0.06); card.add(h); return { hand: h }; };   // suit la main dessinée (draw2d)
  // porté sur le dos (03/12) : spec.carrying = rôle porté (ou holding « <rôle>_back ») → 2e perso dessiné derrière, action carried
  const carrying = spec.carrying || (/_back$/.test(spec.holding || '') ? spec.holding.replace(/_back$/, '') : null);
  let passenger = null;
  if (carrying) { passenger = makeChar2d({ role: carrying }, idx + 50); passenger.root.position.set(0.04, 0, -0.06); root.add(passenger.root); }
  return { is2d: true, gesture: spec.gesture, passenger, root, body: card, card, head, arms: [hand(-1), hand(1)], R, role, idx, scale: 1, o, x, seed, cv, tex, mat, P: look('idle', 0, seed), t: 0 };
}

export function pose2d(ch, action, t, opts = {}) {
  if (ch.passenger) { if (action === 'idle' || action === 'walk' || action === 'carry') action = 'carry_back'; pose2d(ch.passenger, 'carried', t + 0.7); }
  const P = ch.P = look(action, t, ch.seed); ch.t = t;
  if (opts.beat) act(ch, action, P, opts.beat, opts.env || 0);
  const gname = ch.gesture || (action === 'sit_talk' ? 'talk' : action);
  if (opts.beat && opts.beat.i > 0) {   // « pro » : les bras glissent d'un geste au suivant (0,3 s) au lieu de sauter
    gesture.beat = opts.beat.i - 1; const A = gesture(gname, t, ch.seed);
    gesture.beat = opts.beat.i; const Bp = gesture(gname, t, ch.seed);
    const kb = easeInOut(clamp01(opts.beat.k / 0.3));
    P.arms = (A || Bp) ? [0, 1].map(j => { const a0 = (A && A[j]) || G.hang, b0 = (Bp && Bp[j]) || G.hang; return lerpA(a0, b0, kb); }) : null;
  } else { gesture.beat = opts.beat ? opts.beat.i : null; P.arms = gesture(gname, t, ch.seed); }
  gesture.beat = null;
  if (opts.beat && P.arms) P.arms = P.arms.map((g, j) => g && wob(g, t + j * 0.7 + ch.seed, 3.2, 0.03));   // « pro » : les mains ne sont jamais figées
  if (P.arms && gname !== 'wave') P.wave = undefined;
  if (ch.held) { ch.held.visible = !P.phone; }
  const a = action || 'idle', k = t * 1.0, card = ch.card;
  ch.lying = isLying(a);
  if ((opts.seated || SITTING.has(a)) && a !== 'walk' && a !== 'run') P.mode = 'sit';
  {   // repère de tête (cadrage) : assis, le dessin descend de (jambes - 0,2) hauteurs de tête -> la caméra suit (03/12, gros plans assis coupés)
    const B = { adult: [1.1, 1.4], stout: [1.15, 1.32], kid: [0.85, 1] }[ch.o.build || 'adult'] || [1.1, 1.4];
    if (ch.headY0 === undefined) ch.headY0 = ch.head.position.y;
    ch.head.position.y = P.mode === 'sit' ? ch.headY0 * (1 - (B[1] - 0.2) / (B[0] + B[1] + 0.5)) : ch.headY0; }
  card.position.set(0, 0, 0); card.scale.setScalar(1); card.rotation.set(0, card.rotation.y, 0);
  if (P.pop || P.breath != null) { const br = (P.breath || 0) * 0.012; card.scale.set(1 - 0.035 * (P.pop || 0) - br * 0.5, 1 + 0.05 * (P.pop || 0) + br, 1); }
  if (opts.beat && (P.mode === 'stroll' || P.mode === 'march')) { const st = Math.abs(Math.sin((P.phase || 0) * Math.PI * 2)); card.position.y += st * 0.035; card.scale.y *= 1 + 0.03 * st; }   // marche : rebond à chaque pas   // « pop » sur le mot (étirement vers le haut puis retour)
  if (a === 'jump') card.position.y = Math.abs(Math.sin(k * 4)) * 0.35;
  else if (a === 'celebrate' || a === 'cheer' || a === 'dance') card.position.y = Math.abs(Math.sin(k * 5)) * 0.1;
  else if (a === 'fly') card.position.y = 0.6 + Math.sin(k * 2) * 0.1;
  else if (a === 'float') card.position.y = 0.3 + Math.sin(k * 1.5) * 0.12;
  else if (a === 'shrink') card.scale.setScalar(1 - 0.6 * Math.min(1, (opts.u || 0) * 2));
  else if (a === 'grow') card.scale.setScalar(1 + 0.6 * Math.min(1, (opts.u || 0) * 2));
  else if (a === 'fall') card.position.y = Math.max(0, 1.2 - (opts.u || 0) * 1.4);
  else if (a === 'carried') { card.position.set(0, 0.55, -0.12); card.scale.setScalar(0.92); }
  else if (a === 'shiver') card.position.x = Math.sin(k * 40) * 0.008;
  if (ch.lying) {   // couché : carte à plat, tête vers le haut de l'image (la caméra regarde d'au-dessus)
    card.rotation.set(-Math.PI / 2, 0, 0); card.position.set(0, (opts.lieY ?? 0.12) + 0.22, -0.2); card.scale.setScalar(0.85); }
}

/** Tourne la carte vers la caméra et redessine le perso (appelé après le placement de la caméra). */
export function draw2d(ch, camera, tint) {
  if (ch.passenger) draw2d(ch.passenger, camera, tint);
  const wp = new THREE.Vector3(); ch.root.getWorldPosition(wp);
  const a = Math.atan2(camera.position.x - wp.x, camera.position.z - wp.z);
  if (!ch.lying) ch.card.rotation.y = a - ch.root.rotation.y;
  let rel = ch.root.rotation.y - a; rel = Math.atan2(Math.sin(rel), Math.cos(rel));
  const facing = rel > 0.3 ? 1 : rel < -0.3 ? -1 : 0;
  const P = ch.P, g = ch.cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, ch.cv.width, ch.cv.height); g.setTransform(K, 0, 0, K, 0, 0);
  bodyFront(new Pen(g), ch.o, { phase: P.phase || 0, expr: P.expr, mode: P.mode, look: P.look * (facing || 1), blink: P.sleep ? 1 : blink(ch.t, ch.seed), tilt: P.tilt, headTilt: P.headTilt,
    wave: P.wave, facing, seed: ch.seed, light: -2.2, ...drawExtras(ch.o, ch.x, P, ch.t),
    armPose: P.arms ? (side) => P.arms[side < 0 ? 0 : 1] : undefined,
    onArms: (arms) => arms.forEach((a, i) => { const [hx, hy] = a.pts[2], hd = ch.arms[i] && ch.arms[i].hand; if (hd) hd.position.set((hx - 300) * SU, (975 - hy) * SU, 0.06); }) });
  ch.tex.needsUpdate = true;
  if (tint) ch.mat.color.copy(tint);
}
