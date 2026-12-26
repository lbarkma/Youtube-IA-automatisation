// Personnages 2D dessinés posés dans le décor 3D (« cartes » tournées vers la caméra), comme les Shorts de Mr omi.
// Style PAR DÉFAUT depuis le 03/12 (validé par Bryan) ; SPEC.char_style = '3d' pour revenir aux persos 3D. Même interface que chars.js (root, head, arms[i].hand, scale) pour que director.js
// les place, les cadre et leur donne des objets sans rien changer d'autre. Le dessin est refait à chaque image
// (expression, clignement, marche, larmes…) avec toon2d.js, puis appliqué comme texture sur la carte.
import * as THREE from 'three';
import { Pen, bodyFront, INK, mix, FACE } from './toon2d.js';
import { roleDef, SITTING, isLying } from './chars.js';
import { drawTOI, drawSwimmer, extraOutfit, toiHeadY } from './toi2d.js';
const LOOK_TOI = (window.SPEC || {}).look === 'toi';   // 09/12 style de la longue modèle TOI (toi2d.js)

const SU = 0.00216;   // mètres par unité de dessin : 1000 unités = 2,16 m (semelles à y = 975)
const PAD = 120;   // 11/12 marge de chaque côté du dessin : un bras tendu (donner une pièce) n'est plus coupé au bord de la carte
const CARD = (() => { const g = new THREE.PlaneGeometry((600 + 2 * PAD) * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();   // semelles à y = 0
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
  if (R.top === 'dress') x.plainTop = true;
  if (['uniform', 'zip', 'puffer', 'shirt', 'sweater'].includes(R.top)) { x.topStyle = R.top; if (R.tie2) x.tie2 = R.tie2; if (R.inner) x.inner = R.inner; }   // 13/12 tenue d'un rôle (mère en doudoune, hôtesse en uniforme)
  if (R.neckScarf) x.neckScarf = R.neckScarf;
  if (R.cheekRing) x.cheekRing = R.cheekRing;
  if (R.headband) x.headband = R.headband;
  if (R.glassesUp) x.glassesUp = true;   // robe / haut uni : ni capuche ni poche
  if (acc.includes('headscarf')) x.scarf = R.accColor || '#8a2a3a';
  if (acc.includes('antenna')) x.antenna = true;
  if (acc.includes('backpack')) x.backpack = R.packColor || '#c8502a';
  // 11/12 détails TOI (SPEC.roles) : coiffure, lunettes, boucles d'oreilles, barrette, gilet, robe longue, cordons, yeux pailletés
  if (['bob', 'spiky'].includes(hair)) x.hairStyle = hair;
  if (R.bigGlasses) x.bigGlasses = R.bigGlasses; if (R.earrings) x.earrings = true; if (R.clip) x.clip = R.clip; if (R.strings) x.strings = R.strings;
  if (R.inner) { x.cardigan = true; x.top = R.inner; } if (R.ribbon) x.ribbon = R.ribbon; if (R.eyeDots) x.eyeDots = true; if (R.longDress) o.longDress = true;
  if (R.bruise) x.bruise = true;
  if (R.beard) x.stubble = R.beard === true ? true : R.beard; if (R.mustache) x.mustache = R.mustache; if (R.wrinkles) x.wrinkles = true; if (R.oldHair) x.oldHair = R.oldHair;   // 13/12 âges              // série « corps » ép. 1 : œil au beurre noir (Lucas)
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
    case 'bise': { const k = Math.abs(Math.sin(t * 2.2)); P.expr = 'smile_closed'; P.bend = 14 * k; P.headTilt = 10 * k; break; }   // 14/12 fait la bise : se penche, joue tendue (deux fois)
    case 'elbow': P.expr = 'grin'; P.tilt = 4; break;   // 14/12 check du coude
    case 'head_down': P.expr = 'tired'; P.headTilt = 22; P.bend = 18; break;   // 14/12 tête posée sur la table (découragé)
    case 'hum': P.expr = Math.sin(t * 6 + seed) > 0 ? 'smile_closed' : 'talk'; P.headTilt = Math.sin(t * 4) * 6; P.notes = true; break;   // 14/12 fredonne : notes au-dessus de la tête
    case 'look_hand': P.expr = 'think'; P.look = 0.8; P.headTilt = 5; break;
    case 'piano': case 'guitar': P.expr = Math.sin(t * 2 + seed) > 0 ? 'smile_closed' : 'smile'; P.headTilt = Math.sin(t * 3) * 5; P.notes = true; break;
    case 'chop': case 'wipe_apron': P.expr = 'neutral'; P.look = 0.4; P.headTilt = 6; break;
    case 'raise_hand': P.expr = 'grin'; break;
    case 'film': P.expr = 'grin'; P.phone = true; break;
    case 'swim': { const ph = t * 5.0 + seed; P.tilt = Math.sin(ph) * 9; P.headTilt = Math.sin(ph) * 10; P.expr = Math.sin(ph) > 0.55 ? 'shock' : 'neutral'; break; }   // 13/12 crawl : le corps roule d'un côté à l'autre, la bouche s'ouvre pour respirer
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
    case 'doze': P.sleep = true; P.expr = 'neutral'; P.headTilt = 12 + Math.sin(t * 0.8) * 2; P.tilt = 2; break;   // endormi assis en classe (TOI)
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
  desk: [0.3, 0.34, 0.16, 0.5, 1], clasp: [0.28, 0.36, -0.04, 0.42, 1], palms_low: [0.16, 0.44, 0.36, 0.74], pen: [0.3, 0.36, 0.0, 0.08, 1], give_far: [0.4, 0.12, 0.92, 0.1, 1],
  pen_up: [0.36, 0.3, 0.06, -0.12, 1], coin_up: [0.4, 0.24, 0.42, -0.1, 1], pen_chest: [0.3, 0.4, -0.08, 0.2, 1], coin_look: [0.38, 0.26, 0.26, -0.18, 1], desk_give: [0.3, 0.34, 0.58, 0.62, 1],
};
const lerpA = (a, b, k) => Array.from({ length: Math.max(a.length, b.length) }, (_, i) => i < 4 ? a[i] + (b[i] - a[i]) * k : (k < 0.5 ? a[i] : b[i]));
const wob = (g, t, f, amp) => [g[0], g[1] + Math.sin(t * f) * amp, g[2] + Math.sin(t * f + 1) * amp * 0.6, g[3] + Math.sin(t * f) * amp, g[4]];
// 12/12 mains qui s'occupent (élèves assis, TOI) : chaque perso a sa suite de petites poses, qui glissent de l'une à l'autre
const FIDGET = {
  desk: (t) => [wob(G.desk, t, 2, 0.012), wob(G.desk, t + 1, 2, 0.012)],
  strings: (t) => { const a = Math.sin(t * 3.1), b = Math.sin(t * 3.1 + 2.2); return [[0.26, 0.42, 0.06, 0.2 + a * 0.07, 1, 1], [0.26, 0.42, 0.06, 0.22 + b * 0.07, 1, 1]]; },
  rub: (t) => { const a = Math.sin(t * 5); return [[0.28, 0.38, 0.02 + a * 0.05, 0.46, 1, 1], [0.28, 0.38, 0.02 - a * 0.05, 0.48, 1, 1]]; },
  phone: (t) => [[0.26, 0.4, 0.02, 0.34 + Math.sin(t * 2) * 0.01, 1, 1], [0.26, 0.4, 0.04, 0.3 + Math.sin(t * 9) * 0.012, 1, 1, 'phone']],
  chin: (t) => [wob(G.desk, t, 2, 0.01), [0.3, 0.38, 0.02, -0.14 + Math.sin(t * 1.5) * 0.01, 1, 1]],
  tap: (t) => [wob(G.desk, t, 2, 0.01), [0.3, 0.34, 0.16, 0.5 - Math.max(0, Math.sin(t * 14)) * 0.04, 1]],
  cross: (t) => [wob([0.22, 0.44, -0.22, 0.42, 1], t, 2, 0.01), wob([0.22, 0.44, -0.2, 0.36, 1], t + 1, 2, 0.01)],
  pen: (t) => [wob(G.desk, t, 2, 0.01), [0.3, 0.36, 0.08 + Math.sin(t * 4) * 0.04, 0.42, 1, 1, 'pen']],
};
const FIDGET_SETS = [['strings', 'desk', 'strings', 'rub'], ['phone', 'phone', 'desk', 'chin'], ['tap', 'chin', 'desk', 'rub'], ['cross', 'desk', 'pen', 'tap'], ['rub', 'strings', 'chin', 'desk'], ['pen', 'tap', 'phone', 'desk']];
function fidget(t, seed) {
  const set = FIDGET_SETS[Math.abs(Math.floor(seed * 7.3)) % FIDGET_SETS.length], per = 1.3 + (Math.abs(seed * 3.7) % 1) * 0.9;
  const u = t / per + (Math.abs(seed * 1.9) % 1) * set.length, i = Math.floor(u), f = u - i;
  const cur = FIDGET[set[((i % set.length) + set.length) % set.length]](t), prev = FIDGET[set[(((i - 1) % set.length) + set.length) % set.length]](t);
  const k = Math.min(1, f * per / 0.35), e = k * k * (3 - 2 * k);
  return [0, 1].map(j => lerpA(prev[j], cur[j], e));
}
// geste -> [bras gauche, bras droit] (null = bras normal)
function gesture(name, t, seed) {
  const k = 0.5 + 0.5 * Math.sin(t * 7);
  switch (name) {
    case 'talk': {   // gestes de la parole : change de geste toutes les ~1,6 s (main ouverte, montrer, mains sur les hanches…)
      const seq = ['palm', 'chest', 'point', 'hips', 'palm', 'shrug', 'chin'], i = (gesture.beat != null ? Math.floor(gesture.beat / 2) + seed : Math.floor(t / 1.6 + seed)) % seq.length;
      const n = gesture.noPoint && (seq[i] === 'point' || seq[i] === 'palm') ? (i % 2 ? 'shrug' : 'chest') : seq[i];   // 15/12 personne à montrer dans l'image : pas de doigt pointé vers le vide   // « pro » : nouveau geste tous les 2 mots
      const R = wob(G[n], t, 5, 0.035), L = n === 'open' || n === 'shrug' || n === 'hips' ? wob(G[n], t + 0.4, 5, 0.03) : null;
      return [L, R];
    }
    case 'point': return [null, G.point];
    case 'climb': { const a = Math.sin(t * 3.2 + seed); const hi = [0.28, -0.22, 0.16, -0.74], lo = [0.3, 0.12, 0.2, -0.12];   // 13/12 grimpe à l'échelle : une main au-dessus de l'autre, en alternance
      return [lerpA(lo, hi, 0.5 + 0.5 * a), lerpA(lo, hi, 0.5 - 0.5 * a)]; }
    case 'cling': { const tr = Math.sin(t * 31 + seed) * 0.006; return [[0.28, -0.12, 0.16, -0.62 + tr], [0.36, 0.06, 0.42, -0.1 - tr]]; }   // 13/12 accroché à l'échelle (mains sur les barreaux), tremble un peu
    case 'ear_tug': { const u = t % 1.4, k = u < 0.8 ? Math.max(0, Math.sin(u * Math.PI / 0.4)) : 0; return [[0.28, -0.12, 0.16, -0.62], [0.3, 0.24, 0.3 + 0.07 * k, -0.56 + 0.03 * k]]; }   // 13/12 tire deux fois sur son oreille (code secret)
    case 'desk_still': return [wob(G.desk, t, 2, 0.012), wob(G.desk, t + 1, 2, 0.012)];
    case 'desk_hands': case 'fidget': return fidget(t, seed);
    case 'fid_strings': case 'fid_phone': case 'fid_rub': case 'fid_chin': case 'fid_tap': case 'fid_cross': case 'fid_pen': return FIDGET[name.slice(4)](t);   // 12/12 Bryan : chez TOI les élèves assis bougent les mains (cordons, téléphone, menton, doigts qui tapotent)
    case 'swim': {   // 13/12 Bryan : les nageurs NAGENT (crawl) : chaque bras sort de l'eau, passe au-dessus de la tête et replonge devant
      const arm = (ph) => { const sn = Math.sin(ph), cs = Math.cos(ph); const hx = 0.22 + 0.34 * cs, hy = 0.05 - 0.95 * sn;
        return [0.3 + 0.12 * cs, -0.1 - 0.42 * sn, hx, hy, sn > 0 ? 1 : 0]; };
      const ph = t * 5.0 + seed; return [arm(ph), arm(ph + Math.PI)]; }
    case 'clasp': return [wob(G.clasp, t, 3, 0.01), wob(G.clasp, t + 0.5, 3, 0.01)];
    case 'present': { const seq = ['palms_low', 'chest', 'pen', 'palm'], n = seq[Math.floor(t / 0.9) % seq.length]; return [n === 'palm' ? null : wob(G[n], t, 3, 0.02), wob(G[n], t + 0.3, 3, 0.02)]; }   // prof qui explique
    case 'hold_pen': return [null, wob(G.pen, t, 2, 0.015)];
    case 'give_far': return [null, G.give_far];
    case 'palms_low': return [wob(G.palms_low, t, 2, 0.01), wob(G.palms_low, t + 0.7, 2, 0.01)];
    case 'pen_hip': return [G.hips, wob(G.pen_up, t, 2, 0.012)];
    case 'pen_coin': return [wob(G.coin_up, t, 2, 0.012), wob(G.pen_up, t + 0.5, 2, 0.012)];
    case 'give_desk': case 'desk_push': return [null, wob(G.desk_give, t, 2, 0.006)];   // TOI 2:23 : main posée sur le bureau de la prof (pièce glissée)
    case 'point_board': return [wob(G.hips, t + 0.5, 2, 0.008), wob([0.38, 0.32, 0.74, 0.5], t, 2, 0.01)];   // TOI 2:28 : main ouverte vers le tableau, l'autre sur la hanche
    case 'pen_l': return [wob(G.pen, t, 2, 0.01), null];
    case 'take_desk': case 'take_coin': return [wob(G.pen, t + 0.5, 2, 0.01), wob(G.desk_give, t, 2, 0.006)];   // la prof prend la pièce sur le bureau, stylo dans l'autre main
    case 'pen_chest': return [wob([0.22, 0.44, -0.2, 0.34, 1], t + 0.3, 2, 0.008), wob(G.pen_chest, t, 2, 0.01)];   // TOI : bras croisé sous celui qui tient le stylo (la pièce est rangée dans le poing)
    case 'coin_look': return [wob(G.pen_chest, t, 2, 0.01), wob(G.coin_look, t + 0.4, 2, 0.01)];   // regarde la pièce qu'on vient de lui donner
    case 'hips': case 'angry': return [G.hips, G.hips];
    case 'head': case 'panic': return [wob(G.head, t, 9, 0.02), wob(G.head, t + 1, 9, 0.02)];
    case 'shock': return [G.cheek, G.cheek];
    case 'cry': return Math.sin(t * 0.9 + seed) > -0.2 ? [G.face, G.face] : [null, G.wipe];
    case 'facepalm': return [null, G.face];
    // 14/12 bibliothèque de gestes relevés chez TOI (répertoire seulement, nos dessins)
    case 'show_obj': return [G.hips, [0.38, 0.2, 0.52, 0.04, 1]];   // 14/12 montre l'objet tenu, bras tendu à hauteur de poitrine
    case 'scratch_head': return [null, [0.46, -0.34, 0.1 + 0.04 * Math.sin(t * 14), -0.66]];
    case 'thumbs_up': return [null, [0.34, 0.1, 0.5, -0.12, 1]];
    case 'hand_mouth': return [null, wob(G.mouth, t, 3, 0.01)];
    case 'point_self': return [null, [0.3, 0.34, -0.12, 0.16]];
    case 'rub_hands': { const r = Math.sin(t * 9) * 0.04; return [[0.26, 0.38, 0.02 + r, 0.24, 1], [0.26, 0.38, 0.02 - r, 0.26, 1]]; }
    case 'cheeks': return [G.cheek, G.cheek];
    case 'peace': return [null, [0.34, -0.05, 0.42, -0.52]];
    case 'fan': return [null, [0.32, 0.2, 0.2 + 0.06 * Math.sin(t * 12), -0.36]];
    case 'stretch': return [G.up, G.up];
    case 'salute': return [null, [0.36, -0.1, 0.18, -0.62]];
    case 'hands_up': return [[0.4, -0.1, 0.45, -0.55], [0.4, -0.1, 0.45, -0.55]];
    case 'count': return [null, [0.34, 0.14, 0.36, -0.06]];
    case 'beckon': return [null, [0.34, 0.16, 0.5 - 0.05 * Math.abs(Math.sin(t * 6)), 0.0]];
    // 14/12 manques relevés par le réalisateur
    case 'elbow': { const k = Math.min(1, ((t % 1.4) / 0.4)); return [null, [0.52, -0.04 + 0.06 * k, 0.06, 0.14]]; }   // coude levé vers l'autre, main ramenée sur la poitrine
    case 'bise': return [null, [0.3, 0.3, 0.3, 0.1]];
    case 'head_down': return [[0.3, 0.36, 0.06, 0.2, 1], [0.3, 0.36, 0.06, 0.2, 1]];
    case 'raise_hand': return [null, [0.34, -0.36, 0.3 + 0.03 * Math.sin(t * 5), -1.0]];   // lève la main pour répondre
    case 'hand_out': return [null, [0.36, 0.24, 0.66, 0.1]];   // tend la main paume ouverte (demande, attend)
    case 'look_hand': return [null, [0.32, 0.22, 0.3 + 0.03 * Math.sin(t * 2), -0.22]];   // regarde sa propre main
    case 'piano': { const a = Math.sin(t * 13) * 0.03, b = Math.sin(t * 11 + 1) * 0.03; return [[0.26, 0.36, 0.26 + a, 0.34 + Math.abs(b), 1], [0.26, 0.36, 0.26 - b, 0.34 + Math.abs(a), 1]]; }
    case 'guitar': return [[0.36, 0.2, 0.62, 0.06, 1], [0.26, 0.4, 0.06, 0.4 + Math.sin(t * 14) * 0.06, 1]];   // manche à gauche, gratte à droite
    case 'chop': return [[0.26, 0.4, 0.12, 0.42, 1], [0.3, 0.3, 0.14, 0.3 + Math.abs(Math.sin(t * 9)) * 0.14, 1]];   // tient le légume, couteau qui monte et descend
    case 'throw_up': { const k = (t % 1.6) / 1.6; return [null, k < 0.35 ? [0.3, 0.36, 0.2, 0.4] : [0.3, -0.36, 0.34, -1.0]]; }   // lance vers le plafond
    case 'wipe_apron': { const r = Math.sin(t * 8) * 0.06; return [[0.24, 0.42, 0.04 + r, 0.5, 1], [0.24, 0.42, 0.04 - r, 0.52, 1]]; }
    case 'film': return [null, [0.36, 0.1, 0.6, -0.3, 1]];   // tend son téléphone pour filmer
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
    case 'write_back': return [[0.44, -0.06, 0.34 + Math.sin(t * 9) * 0.05, -0.42 + Math.sin(t * 13) * 0.03, 1], wob(G.hips, t, 2, 0.008)];   // 12/12 vue de dos au tableau (TOI) : une main sur la hanche, l'autre écrit devant elle
    case 'write_board': return [null, [0.44, -0.06, 0.34 + Math.sin(t * 7) * 0.06, -0.46 + Math.sin(t * 11) * 0.03, 1]];   // écrit au tableau (bras levé, petits mouvements)
    case 'hold_hands_walk': return [null, [0.2, 0.45, 0.42, 0.72]];
    case 'wave': return null;
    case 'tired': return [G.hang, G.hang];
    case 'doze': return [[0.3, 0.42, -0.2, 0.5, 1], [0.3, 0.42, -0.22, 0.46, 1]];   // bras croisés sur la table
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

// 14/12 valeur animée [[t, v], …] (t en s depuis le début du plan), lissée
function keyAt(K, t) { let v = K[0][1]; for (let j = 0; j < K.length; j++) { if (t >= K[j][0]) v = K[j][1]; if (j + 1 < K.length && t >= K[j][0] && t < K[j + 1][0]) { const q = (t - K[j][0]) / (K[j + 1][0] - K[j][0]); return K[j][1] + (K[j + 1][1] - K[j][1]) * q * q * (3 - 2 * q); } } return v; }
export const DRAWN_HELD = new Set(['juice_bottle']);
// 14/12 n'importe quel objet de la bibliothèque tenu par un perso dessiné est DESSINÉ dans sa main (image de l'objet 3D),
// jamais un objet 3D accroché à côté de la main (il « flottait »). window.__propSprite est fourni par director.js.
export const drawnHeld = (n) => !!n && (DRAWN_HELD.has(n) || ['pen', 'phone', 'coin', 'alarm_clock'].includes(n) || !!(typeof window !== 'undefined' && window.__propSprite && window.__propSprite.has(n)));
export function makeChar2d(spec, idx) {
  const role = spec.role || 'hero';
  const seed = 3 + idx * 7 + role.length * 13 + (spec.extraSeed || 0) * 101;
  const { o, x, R } = spec.extra ? { ...extraOutfit(seed), R: {} } : outfitOf(role);
  if (spec.swim) {   // 13/12 nageur : torse nu (blanc comme la tête, style TOI), bonnet de bain coloré, pas de vêtement
    o.jacket = '#f6f6f8'; o.hat = 'cap'; o.dress = false; x.plainTop = true; x.topStyle = undefined; x.cardigan = false; x.tie = false; x.stripe = undefined;
    x.swimcap = true; x.cap = o.cap = ['#e03a2e', '#2a6ad8', '#f2d23a', '#3ab86a', '#f08a24', '#1a1a2a', '#e04a8a'][seed % 7]; x.longHair = x.bun = x.pigtails = x.curls = false; }
  const root = new THREE.Group(); root.name = 'char2d:' + role;
  const cv = document.createElement('canvas'); cv.width = (600 + 2 * PAD) * K; cv.height = 1000 * K;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide });
  // 11/12 la carte 2D se comporte comme une figurine plate à sa position : une seule profondeur (celle du corps) pour toute la carte,
  // donc plus de bras / jambes / corps tranchés par une table ou un bureau quand la caméra est de côté
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = 'varying float vSprZ;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  { vec4 sc = projectionMatrix * modelViewMatrix * vec4(0.0, 0.75, 0.0, 1.0); vSprZ = sc.z / sc.w; }');
    sh.fragmentShader = 'varying float vSprZ;\n' + sh.fragmentShader.replace(/}\s*$/, '  gl_FragDepth = clamp(vSprZ * 0.5 + 0.5, 0.0, 1.0);\n}');
  };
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
  const P = ch.P = look(action, t, ch.seed); ch.t = t; ch.act = action;
  if (opts.beat) act(ch, action, P, opts.beat, opts.env || 0);
  const gname = ch.gesture || (action === 'sit_talk' ? 'talk' : action);
  gesture.noPoint = !!ch.noPoint;
  if (opts.beat && opts.beat.i > 0) {   // « pro » : les bras glissent d'un geste au suivant (0,3 s) au lieu de sauter
    gesture.beat = opts.beat.i - 1; const A = gesture(gname, t, ch.seed);
    gesture.beat = opts.beat.i; const Bp = gesture(gname, t, ch.seed);
    const kb = easeInOut(clamp01(opts.beat.k / 0.3));
    P.arms = (A || Bp) ? [0, 1].map(j => { const a0 = (A && A[j]) || G.hang, b0 = (Bp && Bp[j]) || G.hang; return lerpA(a0, b0, kb); }) : null;
  } else { gesture.beat = opts.beat ? opts.beat.i : null; P.arms = gesture(gname, t, ch.seed); }
  gesture.beat = null; gesture.noPoint = false;
  if (opts.beat && P.arms) P.arms = P.arms.map((g, j) => g && wob(g, t + j * 0.7 + ch.seed, 3.2, 0.03));   // « pro » : les mains ne sont jamais figées
  // 17/12 « tête basse » DEBOUT : pas de table où poser les bras → bras le long du corps, tête penchée (les bras tendus « sur la table »
  // passaient devant le visage du voisin et donnaient un geste « stop »)
  if (action === 'head_down' && !(opts.seated || SITTING.has(action))) { P.arms = null; P.bend = Math.min(P.bend || 0, 6); P.headTilt = 14; }
  if (P.arms && gname !== 'wave') P.wave = undefined;
  // 11/12 visage vivant (TOI) : expression imposée par le plan (ou sa frise « faces »), transition douce, coups d'œil et sourcils qui bougent
  if (opts.expr) P.expr = opts.expr; else if (ch.spec && ch.spec.expr) P.expr = ch.spec.expr;
  if (opts.talkOpen !== undefined) { P.talkOpen = opts.talkOpen; if (P.expr === 'talk') P.expr = 'neutral'; }   // voix réelle : la bouche suit l'audio, l'expression reste
  const jump = ch._lastT === undefined || t < ch._lastT || t - ch._lastT > 0.12; ch._lastT = t;   // image isolée (aperçu) : pas de transition
  if (jump) { ch._exprPrev = null; ch._armLast = null; }
  if (ch._expr !== P.expr || t < (ch._exprT0 ?? -1)) { ch._exprPrev = ch._expr; ch._expr = P.expr; ch._exprT0 = t; }
  P.exprPrev = ch._exprPrev; P.exprK = Math.min(1, (t - ch._exprT0) / 0.22);
  if (LOOK_TOI && !P.sleep) { const gi = Math.floor((t + ch.seed * 0.37) / 1.15), r1 = Math.sin(gi * 12.9898 + ch.seed) * 43758.5453 % 1;
    P.look = (P.look || 0) + (Math.abs(r1) > 0.55 ? (r1 > 0 ? 0.45 : -0.45) : 0);
    const bl = Math.sin(t * 0.83 + ch.seed * 1.7); if (bl > 0.9) P.browLift = -7 * (bl - 0.9) / 0.1; }
  // transition des bras d'une pose à l'autre (~0,28 s) au lieu d'un saut
  if (LOOK_TOI && P.wave === undefined) {
    const sitM = (opts.seated || SITTING.has(action)) && action !== 'walk' && action !== 'run';
    const DEF = sitM ? [0.16, 0.42, 0.3, 0.72, 0] : [0.14, 0.46, 0.17, 0.88, 0];
    let cur = [0, 1].map(i => (P.arms && P.arms[i]) ? P.arms[i].slice() : DEF.slice());
    if (sitM && ch.spec && drawnHeld(ch.spec.holding) && !ch._holdOff && !ch.reachNow) cur[1] = DEF.slice();   // 14/12 assis, bouteille dessinée en main : la main reste basse (sinon la bouteille passe devant le visage en plan serré)
    if (ch._armKey !== gname || t < (ch._armT0 ?? -1)) { ch._armFrom = ch._armLast && t >= (ch._armT0 ?? -1) ? ch._armLast : null; ch._armT0 = t; ch._armKey = gname; }
    const kb = Math.min(1, (t - ch._armT0) / 0.28), e = kb * kb * (3 - 2 * kb);
    if (ch._armFrom && kb < 1) cur = cur.map((c, i) => c.map((v, j) => j < 4 ? ch._armFrom[i][j] + (v - ch._armFrom[i][j]) * e : (e < 0.5 ? ch._armFrom[i][j] : v)));
    P.arms = cur; ch._armLast = cur; }
  if (ch.held) { ch.held.visible = !P.phone && !ch._holdOff; }
  const a = action || 'idle', k = t * 1.0, card = ch.card;
  ch.lying = isLying(a);
  if ((opts.seated || SITTING.has(a) || a === 'doze') && a !== 'walk' && a !== 'run') P.mode = 'sit';
  if (LOOK_TOI) ch.head.position.y = toiHeadY(ch.o.build === 'kid', P.mode === 'sit');
  card.position.set(0, 0, 0); card.scale.setScalar(1); card.rotation.set(0, card.rotation.y, 0);
  if (P.pop || P.breath != null) { const br = (P.breath || 0) * 0.012; card.scale.set(1 - 0.035 * (P.pop || 0) - br * 0.5, 1 + 0.05 * (P.pop || 0) + br, 1); }
  if (opts.beat && (P.mode === 'stroll' || P.mode === 'march')) { const st = Math.abs(Math.sin((P.phase || 0) * Math.PI * 2)); card.position.y += st * 0.035; card.scale.y *= 1 + 0.03 * st; }   // marche : rebond à chaque pas   // « pop » sur le mot (étirement vers le haut puis retour)
  if (a === 'jump') card.position.y = Math.abs(Math.sin(k * 4)) * 0.35;
  else if (a === 'celebrate' || a === 'cheer' || a === 'dance') card.position.y = Math.abs(Math.sin(k * 5)) * 0.1;
  else if (a === 'fly') card.position.y = 0.6 + Math.sin(k * 2) * 0.1;
  else if (a === 'float') card.position.y = 0.3 + Math.sin(k * 1.5) * 0.12;
  else if (a === 'shrink') { const q = Math.min(1, (opts.u || 0) * 1.8), e = q * q * (3 - 2 * q); card.scale.setScalar(1 - (1 - (opts.shrinkTo ?? 0.4)) * e); }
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
  g.filter = 'none';
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, ch.cv.width, ch.cv.height); g.setTransform(K, 0, 0, K, PAD * K, 0);
  if (ch.swimDraw) {   // 13/12 nageur : dessin dédié (crawl vu de côté, de face ou de dos selon la caméra), rien sous la ligne d'eau sauf le corps deviné
    const dx = camera.position.x - wp.x, dz = camera.position.z - wp.z, n = Math.hypot(dx, dz) || 1, d = ch.swimDir || 1;
    const wl = (ch.clipY ?? 520) - 6;
    drawSwimmer(g, { t: ch.t, seed: ch.seed, side: d * (-dx / n), front: d * (dz / n), wl, cap: (ch.x && ch.x.cap) || '#2a6ad8', white: !!(window.SPEC || {}).real });
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, Math.max(0, (wl + 6) * K), ch.cv.width, ch.cv.height); g.setTransform(K, 0, 0, K, PAD * K, 0);
    g.save(); g.globalAlpha = 0.2; g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(300 + d * (dx / n) * 80, wl + 48, 90 + 160 * Math.abs(dx / n), 38, 0, 0, Math.PI * 2); g.fill(); g.restore();
    (ch.arms || []).forEach(h => { if (h && h.hand) h.hand.visible = false; });
    ch.tex.needsUpdate = true; if (tint) ch.mat.color.copy(tint); return; }
  if (LOOK_TOI) {
    const white = ch.spec && (ch.spec.white ?? ((window.SPEC || {}).real || (window.SPEC || {}).all_white || ['hero', 'toi', 'you'].includes(ch.role)));   // 11/12 TOI : têtes blanches pour TOUS
    const back = ch.spec && typeof ch.spec.back === 'boolean' ? ch.spec.back : Math.abs(rel) > 2.0 && !ch.lying && !ch.noBack && !(ch.spec && ch.spec.face_to && P.mode === 'sit');   // 15/12 celui que le plan filme (le sujet) n'est jamais vu de dos   // 14/12 assis qui parle à son voisin : jamais de dos, 3/4 vers lui   // spec.back : forcer la vue de dos (se retourne vers le tableau)
    let turn = ch.spec && Array.isArray(ch.spec.turn) ? keyAt(ch.spec.turn, ch.tShot ?? 0) : ch.spec && typeof ch.spec.turn === 'number' ? ch.spec.turn : Math.max(-1, Math.min(1, Math.sin(rel) * 1.25 * (back ? -1 : 1)));   // 11/12 rotation de tête continue
    // 14/12 TOI : la tête TOURNE pendant le plan (regarde l'autre, revient vers nous, insiste) au lieu de rester fixe.
    // Sans "turn" imposé : toutes les ~1,6 s un nouveau regard (×1 / ×0,3 vers nous / ×1,35), atteint en 0,25 s.
    if (ch.spec && ch.spec.turn == null && !ch.spec.still && !back && !ch.lying && (window.SPEC || {}).life !== false) {
      const ts = ch.tShot ?? 0, sd = (ch.seed || 0) * 5.1, per = 2.5 + (sd % 1) * 0.7, k = Math.floor(ts / per);   // 14/12 regard qui change moins souvent (TOI tient)
      const hk2 = ch.spec.holding || (ch.spec.hold && Object.values(ch.spec.hold).some(Boolean)), f = (j) => j <= 0 ? 1 : Math.min(hk2 ? 1 : 9, [1, 0.4, 1.15, 0.4, 1][Math.floor(Math.abs(Math.sin(j * 37.7 + sd)) * 1e4) % 5]);   // objet en main : la tête ne va pas se coller dessus
      const q = Math.min(1, (ts - k * per) / 0.25), e = q * q * (3 - 2 * q), m = f(k - 1) + (f(k) - f(k - 1)) * e;
      turn = Math.max(-1, Math.min(1, turn * m));
    }
    if (ch._mir === undefined || back !== ch._mirBack) { ch._mir = !back && turn < -0.12; ch._mirBack = back; }   // décidé une fois (pas de perso qui se retourne en miroir pendant un travelling)
    const mir = LOOK_TOI && (window.SPEC || {}).real ? ch._mir : (!back && turn < -0.12 && ['give_far', 'give', 'point', 'hold_pen', 'reach', 'phone'].includes(ch.act));   // réaliste : tout le perso en miroir quand il regarde à gauche (pas de bras qui change de côté)   // geste d'un seul bras : du côté où il regarde
    // 12/12 le CORPS tourne aussi (profil / 3/4 comme TOI), pas seulement la tête ; spec.body_turn force, spec.bend penche le haut du corps
    if ((window.SPEC || {}).debug) console.warn('DBG', ch.role, rel.toFixed(2), ch.root.rotation.y.toFixed(2));
    let bodyTurn = ch.spec && typeof ch.spec.body_turn === 'number' ? ch.spec.body_turn : (back || ch.lying || P.mode === 'sit' ? 0 : Math.max(-1, Math.min(1, Math.sin(rel) * 1.1)) * (P.mode === 'stroll' || P.mode === 'march' ? 1 : 0.7));   // 13/12 Bryan : debout, au plus 3/4 (de vrai profil un bras passait derrière un corps qui paraît de face)
    if (mir) { g.translate(600, 0); g.scale(-1, 1); turn = -turn; bodyTurn = -bodyTurn; }
    const bend = ch.bendNow ?? (ch.spec && ch.spec.bend) ?? P.bend ?? ((ch.R && ch.R.stoop) || 0);   // 13/12 vieux : dos voûté par défaut
    const HELD = { hold_pen: [null, 'pen'], pen_hip: [null, 'pen'], pen_coin: ['coin', 'pen'], pen_chest: [null, 'pen'], coin_look: ['pen', 'coin'], give_desk: [null, 'coin'], desk_push: [null, null], pen_l: ['pen', null], take_desk: ['pen', null], take_coin: ['pen', 'coin'], give_far: [null, null] }[ch.act] || [null, null];
    const hs = ch.holdNow || (ch.spec && ch.act !== 'idle' && ch.spec.hold); const held = [hs && hs.left !== undefined ? hs.left : HELD[0], hs && hs.right !== undefined ? hs.right : HELD[1]];
    if (ch.spec && drawnHeld(ch.spec.holding) && !ch._holdOff && !held[1]) held[1] = ch.spec.holding;   // 14/12 objet dessiné DANS la main (pas un objet 3D qui flotte devant)
    if (ch._heldAct !== ch.act) { ch._heldPrev = ch._heldCur || held; ch._heldAct = ch.act; }
    ch._heldCur = held.slice(); if (ch._armT0 !== undefined && ch.act !== 'desk_push' && ch.act !== 'idle' && (ch._lastT ?? ch.t) - ch._armT0 < 0.3 && ch._heldPrev) for (const i of [0, 1]) if (!held[i]) held[i] = ch._heldPrev[i];   // l'objet reste dans la main pendant que le bras bouge (pas de pièce qui disparaît)   // objet tenu pendant le geste (lâché au repos)
    let reach = null;   // 12/12 main qui va à un point du monde (échange de la pièce : les mains se touchent)
    if (ch.reachNow && ch.reachNow.w > 0) { ch.card.updateWorldMatrix(true, false); const lp = ch.card.worldToLocal(new THREE.Vector3(...ch.reachNow.at));
      let dx = lp.x / SU + 300; const dy = 975 - lp.y / SU; if (mir) dx = 600 - dx; reach = { i: ch.reachNow.auto ? (dx > 300 ? 1 : 0) : ch.reachNow.i, x: dx, y: dy, w: ch.reachNow.w }; }   // 14/12 arm 'auto' : le bras du côté de l'autre (jamais le bras caché derrière la tête)
    if (ch.fgBlur > 0.5) g.filter = `blur(${ch.fgBlur.toFixed(1)}px)`;   // 13/12 mode film : perso au premier plan = amorce floue (TOI)
    // 14/12 Bryan : « les persos de TOI bougent plus ». VIE CONTINUE : la tête se penche et se balance doucement, et le haut du corps
    // se penche peu à peu vers celui qu'on regarde (TOI : le héros se rapproche de sa mère pendant le plan). spec.still = true pour couper.
    let PL = P;
    if (!(ch.spec && ch.spec.still) && !back && !ch.lying && (window.SPEC || {}).life !== false) {
      const ts = ch.tShot ?? 0, sd = (ch.seed || 0) * 7.3, ramp = Math.min(1, ts / 1.6), rr = ramp * ramp * (3 - 2 * ramp);
      const toward = Math.max(-1, Math.min(1, turn * 1.6)) * (ch.spec && ch.spec.face_to ? 1 : 0.35);   // vers où il regarde
      const sway = Math.sin(ts * 1.15 + sd) * 0.6 + Math.sin(ts * 2.3 + sd * 1.7) * 0.4;
      // 14/12 « temps de jeu » de la tête : toutes les ~1,1 s une nouvelle inclinaison (hoche, penche, se redresse), atteinte en 0,3 s, comme TOI
      const hp = 1.9 + (sd % 1) * 0.5, hk = Math.floor(ts / hp), hf = Math.min(1, (ts - hk * hp) / 0.3), he = hf * hf * (3 - 2 * hf);
      const hr = (k) => k <= 0 ? 0 : Math.sin(k * 78.233 + sd * 3.1) * 43758.5453 % 1;
      const hb = hr(hk - 1) + (hr(hk) - hr(hk - 1)) * he, lb = hr(hk + 17 - 1) + (hr(hk + 17) - hr(hk + 16)) * he;
      PL = Object.assign({}, P, { headTilt: (P.headTilt || 0) + 3 * sway + 7 * toward * rr + 7 * hb, tilt: (P.tilt || 0) + 1.5 * sway + 9 * toward * rr + 4 * lb });
    }
    drawTOI(g, ch.o, ch.x, PL, { headProp: ch.spec && ch.spec.head_prop, armOff: ch.armOff, flush: ch.flushNow, reach, bodyTurn, bend, t: ch.t, seed: ch.seed, facing: back ? -facing : facing, turn, back, white, held, hairOnWhite: !['hero', 'toi', 'you'].includes(ch.role), blink: P.sleep ? 1 : blink(ch.t, ch.seed),
      armPose: P.arms ? (side) => P.arms[side < 0 ? 0 : 1] : undefined,
      onHead: (x, y, r) => { ch.head2d = { x: ((mir ? 600 - x : x) - 300) * SU, y: (975 - y) * SU, r: r * SU }; },
      onArms: (arms) => arms.forEach((a, i) => { const [hx0, hy] = a.pts[2], hx = mir ? 600 - hx0 : hx0, hd = ch.arms[i] && ch.arms[i].hand; if (hd) { hd.position.set((hx - 300) * SU, (975 - hy) * SU, 0.06); const [sx0, sy] = a.pts[0]; hd.userData.sh = [((mir ? 600 - sx0 : sx0) - 300) * SU, (975 - sy) * SU]; hd.userData.mir = mir; } }) });   // 18/12 épaule + miroir : lus par export_blender.js
    if (ch.clipY != null) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, Math.max(0, ch.clipY * K), ch.cv.width, ch.cv.height); }
    ch.tex.needsUpdate = true; if (tint) ch.mat.color.copy(tint); return;
  }
  bodyFront(new Pen(g), ch.o, { phase: P.phase || 0, expr: P.expr, mode: P.mode, look: P.look * (facing || 1), blink: P.sleep ? 1 : blink(ch.t, ch.seed), tilt: P.tilt, headTilt: P.headTilt,
    wave: P.wave, facing, seed: ch.seed, light: -2.2, ...drawExtras(ch.o, ch.x, P, ch.t),
    armPose: P.arms ? (side) => P.arms[side < 0 ? 0 : 1] : undefined,
    onArms: (arms) => arms.forEach((a, i) => { const [hx, hy] = a.pts[2], hd = ch.arms[i] && ch.arms[i].hand; if (hd) { hd.position.set((hx - 300) * SU, (975 - hy) * SU, 0.06); const [sx0, sy] = a.pts[0]; hd.userData.sh = [(sx0 - 300) * SU, (975 - sy) * SU]; hd.userData.mir = false; } }) });   // 18/12 épaule + miroir : lus par export_blender.js
  ch.tex.needsUpdate = true;
  if (tint) ch.mat.color.copy(tint);
}
