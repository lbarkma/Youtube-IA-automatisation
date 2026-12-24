// Calque 2D au-dessus de la 3D : sous-titres, titre, cartons (big/label/tag), bulles de pensée, effets (fx).
import { clamp, ease, easeBack, rnd, tr } from './core.js';
import { drawPovHands } from './toi2d.js';
import { drawInsert2d } from './inserts2d.js';

const FONT = 'Montserrat, DejaVu Sans, "Noto Sans JP", sans-serif';
// bulles de pensée : mots-clés (souvent écrits en anglais par le script) → émoji, sinon le texte en majuscules
const THOUGHT_EMOJI = { heart: '❤️', love: '😍', heart_broken: '💔', broken_heart: '💔', heartbreak: '💔', cookie: '🍪', cookies: '🍪', food: '🍔', pizza: '🍕', burger: '🍔',
  money: '💰', idea: '💡', question: '❓', '?': '❓', '??': '❓', '???': '❓', '!': '❗', '!!!': '‼️', sleep: '💤', zzz: '💤', phone: '📱', battery: '🔋', low_battery: '🪫',
  music: '🎵', flute: '🎶', fire: '🔥', cold: '🥶', hot: '🥵', angry: '😡', sad: '😢', cry: '😭', scared: '😱', fear: '😱', kiss: '💋', ring: '💍', star: '⭐',
  skull: '💀', dead: '💀', clock: '⏰', time: '⏰', school: '🏫', home: '🏠', fish: '🐟', dinosaur: '🦖', rabbit: '🐰', bird: '🐦', gift: '🎁', cake: '🎂', toilet: '🚽', water: '💧', light: '💡', dark: '🌑',
  calendar: '📅', boat: '⛵', ship: '🚢', cat: '🐱', dog: '🐶', ghost: '👻', gratin: '🥘', cinema: '🎬', movie: '🎬', 'île': '🏝️', ile: '🏝️', island: '🏝️',
  ours: '🐻', bear: '🐻', car: '🚗', bus: '🚌', plane: '✈️', rocket: '🚀', book: '📚', controller: '🎮', game: '🎮', tv: '📺', laptop: '💻',
  key: '🔑', crown: '👑', trophy: '🏆', ball: '⚽', guitar: '🎸', mic: '🎤', apple: '🍎', fries: '🍟', cup: '☕', coffee: '☕', bed: '🛏️',
  house: '🏠', tree: '🌳', sun: '☀️', moon: '🌙', earth: '🌍', cloud: '☁️', umbrella: '☂️', brain: '🧠', bulb: '💡', envelope: '✉️',
  letter: '✉️', paper: '📄', photo: '📷', camera: '📷', alarm_clock: '⏰', door: '🚪', elevator: '🛗', stairs: '🪜', sandwich: '🥪', chocolate: '🍫',
  candy: '🍬', chewing_gum: '🍬', gum: '🍬', bottle: '🍼', ring_box: '💍', flower: '🌹', rose: '🌹', police: '🚓', doctor: '👨‍⚕️', baby: '👶',
  hug: '🤗', laugh: '😂', shock: '😱', blush: '😳', cool: '😎', sick: '🤢', rain: '🌧️', snow: '❄️', wind: '💨' };
export function makeOverlay(W, H) {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  c.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;pointer-events:none`;
  document.body.appendChild(c);
  return { c, g: c.getContext('2d'), W, H };
}

function stroked(g, s, x, y, size, fill, stroke = '#000', lw) {
  g.font = `900 ${size}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = lw ?? size * 0.22; g.strokeStyle = stroke; g.strokeText(s, x, y); g.fillStyle = fill; g.fillText(s, x, y);
}
function heart(g, x, y, s, col) { g.fillStyle = col; g.beginPath(); g.moveTo(x, y + s * 0.35); g.bezierCurveTo(x - s, y - s * 0.3, x - s * 0.45, y - s, x, y - s * 0.4); g.bezierCurveTo(x + s * 0.45, y - s, x + s, y - s * 0.3, x, y + s * 0.35); g.fill(); }
function drop(g, x, y, s) { g.fillStyle = '#7fd3ff'; g.strokeStyle = '#1b3f9b'; g.lineWidth = s * 0.12; g.beginPath(); g.moveTo(x, y - s); g.bezierCurveTo(x - s * 0.7, y, x - s * 0.6, y + s * 0.7, x, y + s * 0.7); g.bezierCurveTo(x + s * 0.6, y + s * 0.7, x + s * 0.7, y, x, y - s); g.fill(); g.stroke(); }

/** Dessine le calque pour l'instant t. ctx : {shot, u, tShot, focusScreen: [x,y] | null, spec} */
export function drawOverlay(O, ctx) {
  const { g, W, H } = O; const { shot, u, t, tShot, spec, heads } = ctx;
  // 21/12 : sur GitHub (Chrome logiciel, ~30 s par image) le calque n'était plus effacé d'une image à l'autre :
  // panneaux « 214 » empilés et sous-titres superposés. On remet le canevas à zéro (taille + état + transformation).
  O.c.width = W; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none';
  g.clearRect(0, 0, W, H);
  const P = W < H;   // vertical 9:16 (Shorts)
  const S = P ? W / 1080 * 1.5 : H / 1080;
  const fs = shot.fx || [];
  const focus = ctx.focusScreen;
  if (shot.insert2d) drawInsert2d(g, W, H, shot.insert2d, clamp(tShot / Math.max(0.3, shot.end - shot.start)), t, { color: shot.insert_color, sleeve: shot.sleeve, tShot, ...(shot.insert_opts || {}) });   // 11/12 insert dessiné plein écran

  // ambiances plein écran
  if (shot.mood === 'danger' || fs.includes('red_alert')) { g.fillStyle = `rgba(200,0,0,${0.18 + 0.12 * Math.sin(t * 8)})`; g.fillRect(0, 0, W, H); }
  if (shot.mood === 'flashback') { const gr = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.9); gr.addColorStop(0, 'rgba(255,240,200,0)'); gr.addColorStop(1, 'rgba(255,240,200,0.75)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
  if (shot.mood === 'frozen') {   // temps figé : bords givrés bleutés
    const gr = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); gr.addColorStop(0, 'rgba(120,210,255,0)'); gr.addColorStop(1, 'rgba(120,210,255,0.45)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
  if (shot.mood === 'dream') { g.fillStyle = 'rgba(255,200,255,0.12)'; g.fillRect(0, 0, W, H); }
  // badges au-dessus des têtes (11/12) : pastille sombre (ou rouge) + icône + nombre
  // badges qui se chevauchent : on ne garde que le plus proche (TOI n'empile jamais deux pastilles)
  const keep = [], bs = ctx.badges || [];
  for (let i = bs.length - 1; i >= 0; i--) { const b = bs[i], fs = Math.max(14 * S, Math.min(110 * S, b.size * 0.36)), w = fs * (1.9 + 0.62 * String(b.text).length), h = fs * 1.45;
    const r = { x0: b.x - w / 2, x1: b.x + w / 2, y0: b.y - h, y1: b.y };
    if (keep.some(o => Math.min(o.r.x1, r.x1) - Math.max(o.r.x0, r.x0) > -fs * 0.15 && Math.min(o.r.y1, r.y1) - Math.max(o.r.y0, r.y0) > -fs * 0.1)) continue;
    keep.push({ b, r }); }
  for (const k of keep.reverse()) drawBadge(g, k.b, S);
  // 14/12 ÉTIQUETTE de pouvoir (longue « copier un talent ») au-dessus de la main du perso : icône + nom + jauge d'heures qui descend
  for (const L of ctx.labels || []) drawTalentLabel(g, L, S, tShot);
  // vue subjective : tes mains en bas de l'image (09/12)
  if (ctx.pov) drawPovHands(g, W, H, { ...ctx.pov, t });
  // vignette légère (cinéma)
  { const gr = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.0); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }

  const R = rnd(shot._i * 13 + 5);
  for (const f of fs) {
    if (f === 'flash') { const a = clamp(1 - tShot * 3); if (a > 0) { g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(0, 0, W, H); } }
    else if (f === 'hearts' || f === 'love') { for (let i = 0; i < 9; i++) { const p = (tShot * 0.35 + i / 9) % 1; heart(g, W * (0.1 + R() * 0.8), H * (1.05 - p * 1.1), (30 + R() * 30) * S, `rgba(255,80,140,${1 - p})`); } }
    else if (f === 'stars' || f === 'sparkle') { for (let i = 0; i < 14; i++) { const a = Math.abs(Math.sin(t * 3 + i)); g.fillStyle = `rgba(255,230,120,${a})`; const x = W * R(), y = H * R() * 0.7, s = 10 * S * (0.5 + a); g.beginPath(); for (let k = 0; k < 8; k++) { const r = k % 2 ? s * 0.4 : s * 1.6, an = k / 8 * Math.PI * 2; g.lineTo(x + Math.cos(an) * r, y + Math.sin(an) * r); } g.fill(); } }
    else if (f === 'confetti') { const cols = ['#ff5a8c', '#5ab8ff', '#ffd84a', '#7aff8a', '#c88aff']; for (let i = 0; i < 70; i++) { const x0 = W * R(), sp = 0.3 + R() * 0.5, y = ((tShot * sp + R()) % 1) * H * 1.1 - H * 0.05; g.save(); g.translate(x0 + Math.sin(t * 3 + i) * 20 * S, y); g.rotate(t * 4 + i); g.fillStyle = cols[i % 5]; g.fillRect(-6 * S, -10 * S, 12 * S, 20 * S); g.restore(); } }
    else if (f === 'rain') { g.strokeStyle = 'rgba(180,210,255,0.55)'; g.lineWidth = 2 * S; for (let i = 0; i < 120; i++) { const x = W * R(), y = ((t * 1.8 + R()) % 1) * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 8 * S, y + 40 * S); g.stroke(); } }
    else if (f === 'snow') { g.fillStyle = 'rgba(255,255,255,0.9)'; for (let i = 0; i < 110; i++) { const x = (W * R() + Math.sin(t + i) * 30 * S), y = ((t * 0.15 + R()) % 1) * H, r = (2 + R() * 5) * S; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } }
    else if (f === 'leaves') { for (let i = 0; i < 18; i++) { const x = W * R() + Math.sin(t * 2 + i) * 60 * S, y = ((t * 0.2 + R()) % 1) * H; g.fillStyle = ['#e8903a', '#d8603a', '#e8c23a'][i % 3]; g.beginPath(); g.ellipse(x, y, 14 * S, 7 * S, t + i, 0, 7); g.fill(); } }
    else if (f === 'money') { for (let i = 0; i < 16; i++) { const x = W * R(), y = ((t * 0.3 + R()) % 1) * H; g.save(); g.translate(x, y); g.rotate(Math.sin(t * 2 + i) * 0.6); g.fillStyle = '#6ac86a'; g.fillRect(-36 * S, -18 * S, 72 * S, 36 * S); g.fillStyle = '#2a7a2a'; g.font = `900 ${24 * S}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', 0, 0); g.restore(); } }
    else if (f === 'speed_lines') { g.strokeStyle = 'rgba(255,255,255,0.7)'; for (let i = 0; i < 40; i++) { const a = R() * Math.PI * 2, r0 = H * (0.45 + ((t * 2 + R()) % 1) * 0.3); g.lineWidth = (2 + R() * 4) * S; g.beginPath(); g.moveTo(W / 2 + Math.cos(a) * r0, H / 2 + Math.sin(a) * r0); g.lineTo(W / 2 + Math.cos(a) * H, H / 2 + Math.sin(a) * H); g.stroke(); } }
    else if (f === 'explosion' || f === 'fire') { const a = f === 'explosion' ? clamp(1 - tShot * 1.5) : 0.6; if (a > 0) { const gr = g.createRadialGradient(W / 2, H * 0.6, 0, W / 2, H * 0.6, H * 0.8); gr.addColorStop(0, `rgba(255,240,120,${a})`); gr.addColorStop(0.4, `rgba(255,120,20,${a * 0.7})`); gr.addColorStop(1, 'rgba(255,60,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); } }
    else if (f === 'freeze') {   // onde de choc qui fige le temps (part du centre, 0,7 s)
      for (let i = 0; i < 3; i++) { const p = clamp((tShot - i * 0.12) / 0.7); if (p <= 0 || p >= 1) continue; const r = p * Math.hypot(W, H) * 0.6;
        g.strokeStyle = `rgba(160,230,255,${(1 - p) * 0.9})`; g.lineWidth = (26 - i * 6) * S * (1 - p * 0.5); g.beginPath(); g.arc(W / 2, H * 0.45, r, 0, 7); g.stroke(); }
      const a = clamp(1 - tShot * 2.5); if (a > 0) { g.fillStyle = `rgba(200,240,255,${a * 0.6})`; g.fillRect(0, 0, W, H); } }
    else if (f === 'unfreeze') { const a = clamp(1 - tShot * 3); if (a > 0) { g.fillStyle = `rgba(255,255,255,${a * 0.5})`; g.fillRect(0, 0, W, H); } }
    else if (f === 'steam') { for (let i = 0; i < 7; i++) { const p = (tShot * 0.45 + i / 7) % 1; g.strokeStyle = `rgba(255,255,255,${0.55 * (1 - p)})`; g.lineWidth = 14 * S; g.lineCap = 'round'; const x0 = W * (0.32 + (i % 4) * 0.12); g.beginPath(); for (let k = 0; k <= 8; k++) { const y = H * (0.62 - p * 0.35 - k * 0.025); const x = x0 + Math.sin(k * 0.9 + t * 3 + i) * 18 * S; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); } }
    else if (f === 'buzz') { const a = Math.abs(Math.sin(t * 30)); g.strokeStyle = `rgba(255,255,255,${0.5 + a * 0.5})`; g.lineWidth = 8 * S; for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(W / 2, H * 0.5, (120 + i * 50) * S, sd > 0 ? -0.5 : Math.PI - 0.5, sd > 0 ? 0.5 : Math.PI + 0.5); g.stroke(); } stroked(g, 'BZZZ', W / 2, H * 0.3 + Math.sin(t * 40) * 4 * S, 70 * S, '#fff', '#1a1a22'); }
    else if (f === 'lightning') {   // éclairs : 2 flashs blancs bleutés irréguliers par seconde environ + zigzag
      const ph = (t * 0.9) % 1.7, a = ph < 0.06 ? 0.85 : ph > 0.12 && ph < 0.16 ? 0.55 : 0; if (a) { g.fillStyle = `rgba(220,230,255,${a})`; g.fillRect(0, 0, W, H);
        g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = 6 * S; g.beginPath(); let x = W * (0.2 + ((Math.floor(t * 0.9 / 1.7) * 0.37) % 0.6)), y = 0; g.moveTo(x, y); while (y < H * 0.45) { x += (R() - 0.5) * 80 * S; y += 40 * S; g.lineTo(x, y); } g.stroke(); } }
    else if (f === 'night') { g.fillStyle = 'rgba(10,15,50,0.35)'; g.fillRect(0, 0, W, H); }
    else if (f === 'whip') {   // « pro » (09/12) : traînées de vitesse pendant le coup de caméra d'arrivée (0,3 s)
      const a = shot.whip || 0, dx = shot.whipDir || 1; g.lineCap = 'round';
      for (let i = 0; i < 26; i++) { const y = H * R(), len = W * (0.25 + R() * 0.5) * a, x = W * R(); g.strokeStyle = `rgba(255,255,255,${0.55 * a * (0.4 + R() * 0.6)})`; g.lineWidth = (3 + R() * 7) * S;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x - dx * len, y); g.stroke(); } }
  }
  // effets accrochés à la tête du personnage cadré
  if (focus) {
    const [hx, hy, hr] = focus; const s = Math.max(24, hr) ;
    for (const f of fs) {
      if (f === 'sweat') { const p = (tShot * 0.8) % 1; drop(g, hx + s * 0.75, hy - s * 0.5 + p * s * 0.5, s * 0.16); }
      if (f === 'snap') { const p = clamp((tShot - 0.18) / 0.35); if (p > 0 && p < 1) { const cx = hx + s * 1.05, cy = hy - s * 0.15; g.strokeStyle = `rgba(255,230,80,${1 - p})`; g.lineWidth = 7 * S;
        for (let i = 0; i < 8; i++) { const an = i / 8 * Math.PI * 2, r0 = s * (0.15 + p * 0.35), r1 = s * (0.35 + p * 0.6); g.beginPath(); g.moveTo(cx + Math.cos(an) * r0, cy + Math.sin(an) * r0); g.lineTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); g.stroke(); }
        stroked(g, tr('CLAC', 'SNAP'), cx, cy - s * 0.9, s * 0.45 * easeBack(clamp(p * 3)), '#ffe03a', '#1a1a22'); } }
      if (f === 'growl') { const k = easeBack(clamp(tShot * 3)); stroked(g, 'GRRROOUU…', clamp(hx / W, 0.3, 0.7) * W, Math.max(H * 0.2, hy - s * 1.5) + Math.sin(t * 20) * 4 * S, Math.min(s * 0.42, W * 0.08) * k, '#ffd84a', '#1a1a22'); }   /* au-dessus de la tête : jamais sur les sous-titres */
      const bk = ctx.beat ? clamp(1 - ctx.beat.k / 0.25) : 0;   // « pro » : les effets réagissent à chaque mot
      if (f === 'tremble') { g.strokeStyle = '#1a1a22'; g.lineWidth = 5 * S; g.lineCap = 'round'; const j = Math.sin(t * 40) * 3 * S;
        for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) { const x = hx + sd * s * (1.05 + i * 0.16) + j, y = hy - s * 0.2 + i * s * 0.22; g.beginPath(); g.moveTo(x, y - s * 0.12); g.quadraticCurveTo(x + sd * s * 0.08, y, x, y + s * 0.12); g.stroke(); } }
      if (f === 'shock_rays') { const p = 0.6 + 0.4 * bk; g.strokeStyle = '#1a1a22'; g.lineWidth = 6 * S; g.lineCap = 'round';
        for (let i = 0; i < 9; i++) { const an = -Math.PI / 2 + (i - 4) * 0.33, r0 = s * (1.15 + 0.1 * bk), r1 = s * (1.15 + 0.45 * p); g.beginPath(); g.moveTo(hx + Math.cos(an) * r0, hy + Math.sin(an) * r0); g.lineTo(hx + Math.cos(an) * r1, hy + Math.sin(an) * r1); g.stroke(); } }
      if (f === 'steam_head') for (const sd of [-1, 1]) for (let i = 0; i < 2; i++) { const p = (tShot * 1.4 + i * 0.5 + (sd > 0 ? 0.25 : 0)) % 1, r = s * (0.18 + p * 0.22);
        g.fillStyle = `rgba(255,255,255,${0.95 * (1 - p)})`; g.strokeStyle = `rgba(26,26,34,${0.9 * (1 - p)})`; g.lineWidth = 4 * S;
        const cx = hx + sd * s * (0.9 + p * 0.5), cy = hy - s * (0.7 + p * 0.5); g.beginPath(); g.arc(cx, cy, r, 0, 7); g.arc(cx + sd * r * 0.8, cy - r * 0.3, r * 0.7, 0, 7); g.fill(); g.stroke(); }
      if (f === 'zzz') for (let i = 0; i < 3; i++) { const p = (tShot * 0.5 + i / 3) % 1; stroked(g, 'Z', hx + s * (0.6 + p * 0.8), hy - s * (0.6 + p * 1.2), s * (0.25 + p * 0.25), '#fff', '#1a1a3a'); }
      if (f === 'question' || f === 'exclamation') { const k = easeBack(clamp(tShot * 3)); stroked(g, f === 'question' ? '?' : '!', hx + s * 0.8, hy - s * 1.1 + Math.sin(t * 6) * 6 * S, s * 0.9 * k, f === 'question' ? '#ffd84a' : '#ff4a4a', '#1a1a22'); }
      if (f === 'idea') { const k = easeBack(clamp(tShot * 3)); g.save(); g.translate(hx, hy - s * 1.5); g.scale(k, k); const gr = g.createRadialGradient(0, 0, 0, 0, 0, s * 0.6); gr.addColorStop(0, 'rgba(255,240,140,0.9)'); gr.addColorStop(1, 'rgba(255,240,140,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, s * 0.6, 0, 7); g.fill(); g.fillStyle = '#ffe75a'; g.beginPath(); g.arc(0, 0, s * 0.25, 0, 7); g.fill(); g.restore(); }
      if (f === 'clock') { g.save(); g.translate(hx + s, hy - s); g.fillStyle = '#fff'; g.strokeStyle = '#1a1a22'; g.lineWidth = 5 * S; g.beginPath(); g.arc(0, 0, s * 0.35, 0, 7); g.fill(); g.stroke(); g.rotate(t * 4); g.fillStyle = '#1a1a22'; g.fillRect(-2 * S, -s * 0.28, 4 * S, s * 0.28); g.restore(); }
    }
    // bulle de pensée
    if (shot.thought) {
      const k = easeBack(clamp(tShot * 2.5)); const bx = clamp(hx + s * 1.6, W * 0.15, W * 0.85), by = clamp(hy - s * 1.7, H * 0.14, H * 0.6);
      g.save(); g.translate(bx, by); g.scale(k, k);
      const raw = String(shot.thought).toLowerCase().trim(); const emo = THOUGHT_EMOJI[raw] || THOUGHT_EMOJI[raw.replace(/[ -]/g, '_')];
      const txt = emo || String(shot.thought).replace(/_/g, ' ').toUpperCase(); g.font = emo ? `${64 * S}px Noto Color Emoji, ${FONT}` : `900 ${46 * S}px ${FONT}`;
      const tw = Math.max(160 * S, g.measureText(txt).width + 80 * S), th = 120 * S;
      g.fillStyle = '#fff'; g.strokeStyle = '#1a1a22'; g.lineWidth = 6 * S;
      g.beginPath(); g.ellipse(0, 0, tw / 2, th / 2, 0, 0, 7); g.fill(); g.stroke();
      for (const [x, y, r] of [[-tw * 0.3, th * 0.62, 16], [-tw * 0.42, th * 0.95, 9]]) { g.beginPath(); g.arc(x, y, r * S, 0, 7); g.fill(); g.stroke(); }
      g.fillStyle = '#1a1a22'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 2 * S);
      g.restore();
    }
  }

  // plan choc : grand chiffre rouge sur fond noir
  if (shot.big) {
    g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
    const k = easeBack(clamp(tShot * 3)); g.save(); g.translate(W / 2, H / 2); g.scale(k, k);
    g.shadowColor = '#ff2a2a'; g.shadowBlur = 40 * S; stroked(g, String(shot.big), 0, 0, Math.min(H * 0.42, W * 1.3 / Math.max(2, String(shot.big).length)), '#ff2a2a', '#300', 10 * S);
    g.restore();
  }
  // gros plan papier plein écran (style TOI, 09/12) : feuille à petits carreaux, marge rouge, texte manuscrit, léger zoom
  // 13/12 bulle de TRADUCTION (TOI « toutes les langues ») : drapeau + VO en petit + VF en gros, accrochée à la tête de celui qui parle
  if (shot.bubble) { const bl = Array.isArray(shot.bubble) ? shot.bubble : [shot.bubble];   // 13/12 plusieurs bulles possibles ; "anchor" [x, y] (0-1) = point visé sans perso (objet en gros plan)
    for (const bb of bl) { const an = bb.anchor ? [bb.anchor[0] * W, bb.anchor[1] * H, (bb.anchor[2] ?? 0.06) * H] : (ctx.speakers && (ctx.speakers[bb.who || ctx.focusRole])) || focus; if (an) drawTransBubble(g, bb, an, W, H, S, tShot, shot.end - shot.start); } }
  if (shot.paper) {
    const k = clamp(tShot / Math.max(0.5, (shot.end || 0) - (shot.start || 0) || 2)), z = 1.04 + 0.06 * k;
    g.save(); g.translate(W / 2, H / 2); g.rotate(-0.025 + 0.012 * k); g.scale(z, z); g.translate(-W / 2, -H / 2);
    g.fillStyle = '#fbf8ef'; g.fillRect(-W * 0.1, -H * 0.1, W * 1.2, H * 1.2);
    const c = 34 * S; g.strokeStyle = 'rgba(90,140,220,0.22)'; g.lineWidth = 1.5 * S;
    for (let x = -W * 0.1; x < W * 1.1; x += c) { g.beginPath(); g.moveTo(x, -H * 0.1); g.lineTo(x, H * 1.1); g.stroke(); }
    for (let y = -H * 0.1; y < H * 1.1; y += c) { g.beginPath(); g.moveTo(-W * 0.1, y); g.lineTo(W * 1.1, y); g.stroke(); }
    g.strokeStyle = 'rgba(220,60,60,0.55)'; g.lineWidth = 3 * S; g.beginPath(); g.moveTo(W * 0.12, -H * 0.1); g.lineTo(W * 0.12, H * 1.1); g.stroke();
    const lines = String(shot.paper).split('/').map(s => s.trim());
    let size = Math.min(H * 0.13, H * 0.7 / Math.max(3, lines.length) / 1.25);
    g.font = `700 ${size}px Caveat, ${FONT}`;
    const tw = Math.max(...lines.map(l => g.measureText(l).width));   // 14/12 « 31 décen… » coupé : la ligne la plus longue tient TOUJOURS dans la feuille
    if (tw > W * 0.7) { size *= W * 0.7 / tw; g.font = `700 ${size}px Caveat, ${FONT}`; } g.fillStyle = '#23284a'; g.textAlign = 'left'; g.textBaseline = 'middle';
    const shown = shot.paper_reveal === false ? 1 : clamp(tShot * 1.8 / Math.max(1, lines.length) + 0.25);
    lines.forEach((l, i) => { const vis = clamp(shown * lines.length - i); if (vis <= 0) return; const txt = l.slice(0, Math.ceil(l.length * vis));
      g.fillText(txt, W * 0.19, H * 0.46 + (i - (lines.length - 1) / 2) * size * 1.3); });
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(40,30,20,0.35)'); g.fillStyle = vg; g.fillRect(-W * 0.1, -H * 0.1, W * 1.2, H * 1.2);
    g.restore();
  }
  // carton texte
  if (shot.label) {
    const lines = String(shot.label).split('/').map(s => s.trim());
    const k = easeBack(clamp(tShot * 3.5));
    g.save(); g.translate(W / 2, H * 0.17 + lines.length * 40 * S); g.scale(k, k); g.rotate(-0.03);
    let size = 80 * S; g.font = `900 ${size}px ${FONT}`;
    const tw = Math.max(...lines.map(l => g.measureText(l).width));
    if (tw + 90 * S > W * 0.92) { size *= (W * 0.92 - 90 * S) / tw; g.font = `900 ${size}px ${FONT}`; }  // carton toujours dans l'écran
    const w = Math.max(...lines.map(l => g.measureText(l).width)) + 90 * S, h = lines.length * size * 1.15 + 50 * S;
    g.fillStyle = '#ffd84a'; g.strokeStyle = '#1a1a22'; g.lineWidth = 8 * S; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 24 * S); g.fill(); g.stroke();
    lines.forEach((l, i) => { g.fillStyle = '#1a1a22'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(l, 0, (i - (lines.length - 1) / 2) * size * 1.15); });
    g.restore();
  }
  // étiquette de coin (« JOUR 3 », « 19h12 »)
  if (shot.tag && !(P && shot.label)) {  // vertical : le carton prend la place de l'étiquette
    const size = (P ? 38 : 54) * S; g.font = `900 ${size}px ${FONT}`; const w = g.measureText(shot.tag).width + 50 * S;
    const x0 = W - (P ? 28 : 40) * S - w;
    g.fillStyle = '#ffffff'; g.strokeStyle = '#1a1a22'; g.lineWidth = 5 * S; const TY = P ? 26 * S : 40 * S; /* vertical : petit, coin haut droit (ne cache pas l'histoire) */ g.beginPath(); g.roundRect(x0, TY, w, size * 1.5, 16 * S); g.fill(); g.stroke();
    g.fillStyle = '#d8302a'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(shot.tag, x0 + 25 * S, TY + size * 0.78);
  }
  // titre au début
  if (spec.title && !spec.hide_title && t < (spec.title_end || 3.2)) {
    const a = clamp((spec.title_end || 3.2) - t) * clamp(t * 4);
    g.globalAlpha = a;
    if (P) {   // vertical : titre sur 2-3 lignes, en haut
      const words = spec.title.split(' '); const size = W * 0.085; g.font = `900 ${size}px ${FONT}`; const lines = [''];
      for (const w of words) { const tr = (lines[lines.length - 1] + ' ' + w).trim(); if (g.measureText(tr).width > W * 0.88 && lines[lines.length - 1]) lines.push(w); else lines[lines.length - 1] = tr; }
      lines.forEach((l, i) => stroked(g, l, W / 2, H * 0.13 + i * size * 1.15, size, '#ffffff', '#000', size * 0.2));
    } else stroked(g, spec.title, W / 2, H * 0.2, Math.min(72 * S, W * 1.6 / Math.max(10, spec.title.length)), '#ffffff', '#000', 14 * S);
    g.globalAlpha = 1;
  }
  // sous-titres (groupes de 2-3 mots, mots-clés en jaune majuscules)
  if (spec.captions !== false) {
    const cur = (spec.words || []).find(w => t >= w.s && t < w.e);
    if (cur) {
      const toks = cur.w.replace(/[«»"“”]/g, '').replace(/\s+/g, ' ').trim().split(' '); let size = (P ? 72 : 64) * S; g.font = `900 ${size}px ${FONT}`;
      const disp = toks.map((tk, i) => cur.k.includes(i) ? tk.toUpperCase() : tk);
      let widths = disp.map(d => g.measureText(d + ' ').width); let total = widths.reduce((a, b) => a + b, 0);
      if (total > W * 0.92) { const f = W * 0.92 / total; size *= f; g.font = `900 ${size}px ${FONT}`; widths = widths.map(w => w * f); total *= f; }
      const CY = P ? 0.7 : 0.86;
      let x = W / 2 - total / 2; const pop = easeBack(clamp((t - cur.s) * 8));
      g.save(); g.translate(W / 2, H * CY); g.scale(0.85 + 0.15 * pop, 0.85 + 0.15 * pop); g.translate(-W / 2, -H * CY);
      disp.forEach((d, i) => { g.textAlign = 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size * 0.24; g.strokeStyle = '#000'; g.strokeText(d, x, H * CY); g.fillStyle = cur.k.includes(i) ? '#ffe03a' : '#ffffff'; g.fillText(d, x, H * CY); x += widths[i]; });
      g.restore();
    }
  }
}

// pastille « compteur » au-dessus d'un perso (style TOI) : fond bleu nuit translucide ou rouge, icône blanche, nombre gras
function drawBadge(g, b, S) {
  const fs = Math.max(14 * S, Math.min(110 * S, b.size * 0.36));
  { const sc = parseScore(b.text); if (sc && b.icon === 'score') return drawScorePanel(g, b.x, b.y, fs * 1.15, sc, sc.v, 0, b.W || 1e9, b.H || 1e9, S); }   // 21/12 note de la foule (style « la NOTE »)
  g.save(); g.font = `800 ${fs}px Montserrat, DejaVu Sans, sans-serif`;
  const tw = g.measureText(b.text).width, ic = fs * 1.05, padX = fs * 0.42, w = padX * 2 + ic + fs * 0.25 + tw, h = fs * 1.45;
  const x = b.x - w / 2, y = Math.max(b.delta ? fs * 2.7 : fs * 0.5, b.y - h);   // gros plan : reste dans l'image (13/12 : avec un « +delta », on garde sa place au-dessus du badge)
  const rr = (x0, y0, ww, hh, r) => { g.beginPath(); g.moveTo(x0 + r, y0); g.arcTo(x0 + ww, y0, x0 + ww, y0 + hh, r); g.arcTo(x0 + ww, y0 + hh, x0, y0 + hh, r); g.arcTo(x0, y0 + hh, x0, y0, r); g.arcTo(x0, y0, x0 + ww, y0, r); g.closePath(); };
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = fs * 0.3; g.shadowOffsetY = fs * 0.08;
  rr(x, y, w, h, h * 0.3); g.fillStyle = b.red ? '#e23a3a' : 'rgba(28,24,64,0.92)'; g.fill();
  g.shadowColor = 'transparent'; g.lineWidth = Math.max(1.5, fs * 0.07); g.strokeStyle = b.red ? '#ff8a80' : 'rgba(150,140,230,0.55)'; g.stroke();
  // icône
  const ix = x + padX, iy = y + h / 2; g.strokeStyle = b.red ? '#fff' : '#9fd6ff'; g.fillStyle = b.red ? '#fff' : '#9fd6ff';   // icône bleu clair (TOI) g.lineCap = 'round'; g.lineWidth = fs * 0.12;
  if (b.icon === 'breath' || b.icon === 'wind') { for (const [dy, l] of [[-0.28, 0.9], [0, 1.0], [0.28, 0.7]]) { g.beginPath(); g.moveTo(ix, iy + dy * ic); g.lineTo(ix + ic * l * 0.75, iy + dy * ic); if (dy < 0.1) g.arc(ix + ic * l * 0.75, iy + dy * ic - ic * 0.12, ic * 0.12, Math.PI / 2, -Math.PI / 2 * 1.6, true); g.stroke(); } }
  else if (b.icon === 'money' || b.icon === 'euro') { g.font = `900 ${ic}px Montserrat, DejaVu Sans, sans-serif`; g.textBaseline = 'middle'; g.fillText('€', ix + ic * 0.08, iy + ic * 0.04); }
  else if (b.icon === 'heart') { const s = ic * 0.42; g.beginPath(); g.moveTo(ix + s, iy + s * 0.9); g.bezierCurveTo(ix - s * 0.6, iy - s * 0.2, ix + s * 0.2, iy - s * 1.3, ix + s, iy - s * 0.45); g.bezierCurveTo(ix + s * 1.8, iy - s * 1.3, ix + s * 2.6, iy - s * 0.2, ix + s, iy + s * 0.9); g.fill(); }
  else if (b.icon === 'hurt' || b.icon === 'broken') {   // 16/12 cœur brisé (Short « Dans ta ville » : le mal qu'on a fait)
    const s = ic * 0.42; g.beginPath(); g.moveTo(ix + s, iy + s * 0.9); g.bezierCurveTo(ix - s * 0.6, iy - s * 0.2, ix + s * 0.2, iy - s * 1.3, ix + s, iy - s * 0.45); g.bezierCurveTo(ix + s * 1.8, iy - s * 1.3, ix + s * 2.6, iy - s * 0.2, ix + s, iy + s * 0.9); g.fill();
    g.save(); g.strokeStyle = b.red ? '#e23a3a' : 'rgb(28,24,64)'; g.lineWidth = fs * 0.11; g.lineJoin = 'miter'; g.beginPath(); g.moveTo(ix + s * 1.05, iy - s * 0.5); g.lineTo(ix + s * 0.8, iy - s * 0.05); g.lineTo(ix + s * 1.2, iy + s * 0.25); g.lineTo(ix + s * 0.95, iy + s * 0.85); g.stroke(); g.restore(); }
  else if (b.icon === 'clock' || b.icon === 'time') { g.beginPath(); g.arc(ix + ic * 0.45, iy, ic * 0.42, 0, 7); g.stroke(); g.beginPath(); g.moveTo(ix + ic * 0.45, iy - ic * 0.25); g.lineTo(ix + ic * 0.45, iy); g.lineTo(ix + ic * 0.65, iy + ic * 0.1); g.stroke(); }
  else if (b.icon === 'bolt' || b.icon === 'speed') { g.beginPath(); g.moveTo(ix + ic * 0.55, iy - ic * 0.5); g.lineTo(ix + ic * 0.15, iy + ic * 0.05); g.lineTo(ix + ic * 0.45, iy + ic * 0.05); g.lineTo(ix + ic * 0.3, iy + ic * 0.5); g.lineTo(ix + ic * 0.75, iy - ic * 0.08); g.lineTo(ix + ic * 0.45, iy - ic * 0.08); g.closePath(); g.fill(); }
  else if (b.icon === 'star' || b.icon === 'level') { g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? ic * 0.2 : ic * 0.48, a = -Math.PI / 2 + k * Math.PI / 5; g.lineTo(ix + ic * 0.45 + Math.cos(a) * r, iy + Math.sin(a) * r); } g.closePath(); g.fill(); }
  g.font = `800 ${fs}px Montserrat, DejaVu Sans, sans-serif`; g.textBaseline = 'middle'; g.fillStyle = '#fff';
  if (b.roll && b.roll.k < 1) {   // 11/12 compteur qui défile (TOI : 1 210 → 1 209, les chiffres qui changent glissent vers le haut)
    const { from, to, k } = b.roll, tx = ix + ic + fs * 0.25, e = k * k * (3 - 2 * k); let same = 0; while (same < Math.min(from.length, to.length) && from[same] === to[same]) same++;
    const pre = to.slice(0, same); g.fillText(pre, tx, iy + fs * 0.04); const px = tx + g.measureText(pre).width;
    g.save(); g.beginPath(); g.rect(px - 2, y + h * 0.08, w, h * 0.84); g.clip();
    g.fillText(from.slice(same), px, iy + fs * 0.04 - e * fs * 1.1); g.fillText(to.slice(same), px, iy + fs * 0.04 + (1 - e) * fs * 1.1); g.restore();
  } else g.fillText(b.text, ix + ic + fs * 0.25, iy + fs * 0.04);
  if (b.delta) {   // gain / perte qui monte au-dessus du badge (« +100 » vert, « -1 » rouge), comme chez TOI
    const k = b.k ?? 1, neg = String(b.delta).trim().startsWith('-'); g.globalAlpha = Math.min(1, k * 4) * (k > 0.85 ? (1 - k) / 0.15 : 1);
    g.font = `900 ${fs * 1.15}px Montserrat, DejaVu Sans, sans-serif`; g.textAlign = 'center'; g.lineWidth = fs * 0.16; g.strokeStyle = 'rgba(20,20,40,0.85)';
    let dx = b.x, dy = y - fs * 0.6 - k * fs * 0.8;
    g.strokeText(b.delta, dx, dy); g.fillStyle = (b.bad ? !neg : neg) ? '#ff5a4e' : '#7dff7a';   // 16/12 badge_bad : « +1 » de mal = rouge
    g.fillText(b.delta, dx, dy); g.globalAlpha = 1; g.textAlign = 'left'; }
  g.restore();
}


const FLAGS = { ja: '🇯🇵', en: '🇬🇧', us: '🇺🇸', es: '🇪🇸', de: '🇩🇪', it: '🇮🇹', zh: '🇨🇳', ko: '🇰🇷', ar: '🇸🇦', ru: '🇷🇺', pt: '🇧🇷', fr: '🇫🇷', hi: '🇮🇳', tr: '🇹🇷', nl: '🇳🇱', pl: '🇵🇱', dog: '🐶', cat: '🐱', bird: '🐦', baby: '👶' };
export function drawFlag(g, lang, x, y, w, h) {   // drapeaux dessinés (pas de police emoji sur les machines de rendu)
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = '#ffffff'; g.fillRect(x, y, w, h);
  const bands = (cols, vert) => cols.forEach((c, i) => { g.fillStyle = c; if (vert) g.fillRect(x + i * w / cols.length, y, w / cols.length + 0.5, h); else g.fillRect(x, y + i * h / cols.length, w, h / cols.length + 0.5); });
  if (lang === 'ja') { g.fillStyle = '#d8262a'; g.beginPath(); g.arc(x + w / 2, y + h / 2, h * 0.3, 0, 7); g.fill(); }
  else if (lang === 'de') bands(['#1a1a1a', '#dd1f26', '#ffce00']); else if (lang === 'fr') bands(['#2a4aa8', '#ffffff', '#e8302a'], true);
  else if (lang === 'it') bands(['#1f9a4a', '#ffffff', '#e8302a'], true); else if (lang === 'es') bands(['#c8202a', '#f8c400', '#f8c400', '#c8202a']); else if (lang === 'ru') bands(['#ffffff', '#2a4aa8', '#e8302a']);
  else { g.fillStyle = '#5a8ad8'; g.fillRect(x, y, w, h); }
  g.restore(); g.lineWidth = 1.5; g.strokeStyle = 'rgba(0,0,0,0.25)'; g.strokeRect(x, y, w, h);
}
function drawTransBubble(g, b, focus, W, H, S, tShot, dur) {
  const [hx, hy, hr] = focus, a = Math.min(1, Math.max(0, (tShot - (b.at ?? 0.15)) / 0.18));
  if (a <= 0) return;
  const pop = a < 1 ? 0.6 + 0.4 * a + 0.12 * Math.sin(a * Math.PI) : 1;
  const vf = String(b.vf || ''), vo = String(b.vo || ''), flag = FLAGS[b.lang] || b.flag || '🌐';
  const big = (W < H ? 50 : 40) * S, small = 25 * S, pad = 24 * S, maxW = W < H ? W * 0.7 : W * 0.36, head = 38 * S;   // 14/12 vertical : bulle plus large (lisible sur téléphone)   // 13/12 calé sur TOI : bulle plus petite, en-tête drapeau + langue
  g.save(); g.font = `900 ${big}px ${FONT}`;
  const wrap = (txt, f) => { g.font = f; const out = []; let cur = ''; for (const w of txt.split(' ')) { const t = cur ? cur + ' ' + w : w; if (g.measureText(t).width > maxW && cur) { out.push(cur); cur = w; } else cur = t; } if (cur) out.push(cur); return out; };
  const fB = `900 ${big}px ${FONT}`, fS = `italic 600 ${small}px ${FONT}`;
  const lB = wrap(vf, fB), lS = vo ? wrap(vo, fS) : [];
  g.font = fB; let w = Math.max(...lB.map(l => g.measureText(l).width)); g.font = fS; if (lS.length) w = Math.max(w, ...lS.map(l => g.measureText(l).width) .map(x => x + 64 * S));
  const LANG = { ja: 'JAPONAIS', de: 'ALLEMAND', en: 'ANGLAIS', es: 'ESPAGNOL', it: 'ITALIEN', zh: 'CHINOIS', ko: 'CORÉEN', ru: 'RUSSE', ar: 'ARABE', pt: 'PORTUGAIS' }[b.lang] || String(b.lang || '').toUpperCase();
  g.font = fB; w = Math.max(...lB.map(l => g.measureText(l).width)); g.font = fS; if (lS.length) w = Math.max(w, ...lS.map(l => g.measureText(l).width)); w = Math.max(w, 230 * S);
  const bw = w + pad * 2, bh = pad * 2 + head + lB.length * big * 1.12 + (lS.length ? lS.length * small * 1.25 + 8 * S : 0);
  // à côté de la tête, du côté où il y a le plus de place ; jamais hors cadre
  const right = hx < W / 2, gap = hr * 1.1 + 20 * S;
  let x0 = right ? hx + gap : hx - gap - bw, y0 = hy - hr * 1.4 - bh * 0.5;
  const yAbove = hy - hr * 1.25 - bh - 60 * S;   // 14/12 comme TOI : bulle au-dessus de la tête qui parle quand il y a la place (la queue ne peut pas viser un voisin)
  if (b.place !== 'side' && yAbove > 20 * S) { x0 = Math.max(20 * S, Math.min(W - bw - 20 * S, hx - bw * 0.5)); y0 = yAbove; }
  if (b.pos) { x0 = b.pos[0] * W; y0 = b.pos[1] * H; }   // position imposée (coin haut gauche, 0-1)
  x0 = Math.max(20 * S, Math.min(W - bw - 20 * S, x0)); y0 = Math.max(20 * S, Math.min(H - bh - 20 * S, y0));
  // 14/12 la queue part du bord le plus proche et finit SUR la tête qui parle (Bryan : à 18 s elle visait la mère)
  const below = y0 + bh < hy - hr * 0.5, ax = Math.max(x0 + 50 * S, Math.min(x0 + bw - 50 * S, hx)), ay = below ? y0 + bh : y0;
  const tip = [hx, below ? hy - hr * 1.02 : hy + hr * 0.85];   // 14/12 la pointe s'arrête au bord du crâne, pas au milieu du visage
  g.translate(ax, ay); g.scale(pop, pop); g.translate(-ax, -ay); g.globalAlpha = Math.min(1, a * 1.5);
  // queue vers la bouche
  { const dx = tip[0] - ax, dy = tip[1] - ay, L = Math.max(1, Math.hypot(dx, dy)), k = L > 600 * S ? 600 * S / L : 1, mn = 40 * S, ex = ax + dx * k, ey = ay + (Math.abs(dy * k) < mn ? (below ? mn : -mn) : dy * k), nx = -(ey - ay), ny = ex - ax, nl = Math.max(1, Math.hypot(nx, ny)) / (28 * S);
    g.beginPath(); g.moveTo(ax - nx / nl, ay - ny / nl); g.lineTo(ex, ey); g.lineTo(ax + nx / nl, ay + ny / nl); g.closePath(); }   // base perpendiculaire : queue toujours bien large
  g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 6 * S; g.strokeStyle = '#2b1f5c'; g.stroke();
  g.beginPath(); const r = 30 * S; g.moveTo(x0 + r, y0); g.arcTo(x0 + bw, y0, x0 + bw, y0 + bh, r); g.arcTo(x0 + bw, y0 + bh, x0, y0 + bh, r); g.arcTo(x0, y0 + bh, x0, y0, r); g.arcTo(x0, y0, x0 + bw, y0, r); g.closePath();
  g.fillStyle = '#ffffff'; g.fill(); g.stroke();
  g.fillStyle = '#ffffff'; g.fillRect(ax - 26 * S, ay - 4 * S, 52 * S, 8 * S);   // efface le trait sous la queue
  let y = y0 + pad; g.textAlign = 'left'; g.textBaseline = 'top';
  { g.font = `800 ${20 * S}px ${FONT}`; const lw = g.measureText(LANG).width, px = x0 + pad, py = y - 4 * S, ph = 28 * S;   // en-tête : petit drapeau dessiné + nom de la langue dans une pastille sombre (TOI)
    g.beginPath(); g.roundRect(px, py, lw + 58 * S, ph, 8 * S); g.fillStyle = '#2b2550'; g.fill();
    drawFlag(g, b.lang, px + 7 * S, py + 6 * S, 26 * S, 16 * S); g.fillStyle = '#ffffff'; g.textBaseline = 'middle'; g.fillText(LANG, px + 42 * S, py + ph / 2 + 1 * S); g.textBaseline = 'top'; y += head; }
  if (lS.length) { g.font = fS; g.fillStyle = '#6a6680';
    lS.forEach((l, i) => g.fillText(l, x0 + pad, y + i * small * 1.25)); y += lS.length * small * 1.25 + 8 * S; }
  g.font = fB; g.fillStyle = '#1f1a3a'; lB.forEach((l, i) => g.fillText(l, x0 + pad, y + i * big * 1.12));
  g.restore();
}

// icônes DESSINÉES (pas de police emoji sur les machines de rendu GitHub)
function drawIcon(g, name, x, y, r) {
  g.save(); g.translate(x, y); g.lineJoin = 'round'; g.lineCap = 'round'; const ink = '#1a1a22', lw = r * 0.14; g.lineWidth = lw; g.strokeStyle = ink;
  const circ = (cx, cy, rr, f) => { g.beginPath(); g.arc(cx, cy, rr, 0, Math.PI * 2); g.fillStyle = f; g.fill(); g.stroke(); };
  const rect = (x0, y0, w, h, f) => { g.beginPath(); g.roundRect(x0, y0, w, h, r * 0.12); g.fillStyle = f; g.fill(); g.stroke(); };
  switch (name) {
    case 'piano': rect(-r, -r * 0.7, 2 * r, 1.4 * r, '#fff'); for (let i = 1; i < 5; i++) { g.beginPath(); g.moveTo(-r + i * 0.4 * r, -r * 0.7); g.lineTo(-r + i * 0.4 * r, r * 0.7); g.stroke(); }
      g.fillStyle = ink; for (const i of [0, 1, 3]) g.fillRect(-r + (i + 0.72) * 0.4 * r, -r * 0.7, 0.24 * r, 0.8 * r); break;
    case 'chef': case 'cook': rect(-r * 0.6, r * 0.1, 1.2 * r, 0.6 * r, '#fff'); circ(-r * 0.45, -r * 0.2, r * 0.42, '#fff'); circ(r * 0.45, -r * 0.2, r * 0.42, '#fff'); circ(0, -r * 0.45, r * 0.5, '#fff'); g.fillStyle = '#fff'; g.fillRect(-r * 0.55, -r * 0.1, 1.1 * r, 0.3 * r); break;
    case 'guitar': g.save(); g.rotate(-0.7); rect(-r * 0.1, -r * 1.1, 0.2 * r, r, '#8a5a2a'); circ(0, r * 0.15, r * 0.48, '#e08a3a'); circ(0, r * 0.6, r * 0.42, '#e08a3a'); circ(0, r * 0.25, r * 0.14, ink); g.restore(); break;
    case 'ball': case 'foot': circ(0, 0, r * 0.95, '#fff'); g.beginPath(); for (let i = 0; i < 5; i++) { const an = -Math.PI / 2 + i * Math.PI * 2 / 5; g.lineTo(Math.cos(an) * r * 0.35, Math.sin(an) * r * 0.35); } g.closePath(); g.fillStyle = ink; g.fill(); break;
    case 'basket': circ(0, 0, r * 0.95, '#ef7f2a'); g.beginPath(); g.moveTo(-r * 0.95, 0); g.lineTo(r * 0.95, 0); g.moveTo(0, -r * 0.95); g.lineTo(0, r * 0.95); g.stroke(); break;
    case 'mic': case 'sing': rect(-r * 0.1, 0, 0.2 * r, r, '#555'); circ(0, -r * 0.35, r * 0.5, '#bbb'); break;
    case 'brush': case 'paint': g.save(); g.rotate(0.6); rect(-r * 0.12, -r * 0.2, 0.24 * r, 1.2 * r, '#c8843a'); g.beginPath(); g.moveTo(-r * 0.2, -r * 0.2); g.quadraticCurveTo(0, -r * 1.2, r * 0.2, -r * 0.2); g.closePath(); g.fillStyle = '#e8473a'; g.fill(); g.stroke(); g.restore(); break;
    case 'book': rect(-r, -r * 0.7, r, 1.4 * r, '#4a7adf'); rect(0, -r * 0.7, r, 1.4 * r, '#4a7adf'); break;
    case 'letter': rect(-r, -r * 0.65, 2 * r, 1.3 * r, '#f4e8c8'); g.beginPath(); g.moveTo(-r, -r * 0.65); g.lineTo(0, r * 0.1); g.lineTo(r, -r * 0.65); g.stroke(); break;
    case 'mouth': g.beginPath(); g.ellipse(0, 0, r, r * 0.62, 0, 0, Math.PI * 2); g.fillStyle = '#c0283a'; g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, r * 0.18, r * 0.55, r * 0.28, 0, 0, Math.PI * 2); g.fillStyle = '#ff8a9a'; g.fill(); g.fillStyle = '#fff'; g.fillRect(-r * 0.6, -r * 0.55, 1.2 * r, r * 0.22); break;
    case 'calc': rect(-r * 0.75, -r, 1.5 * r, 2 * r, '#5a6070'); g.fillStyle = '#bfe8b0'; g.fillRect(-r * 0.55, -r * 0.8, 1.1 * r, r * 0.45); g.fillStyle = '#fff'; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) g.fillRect(-r * 0.55 + i * r * 0.4, -r * 0.15 + j * r * 0.38, r * 0.28, r * 0.26); break;
    case 'eye': g.beginPath(); g.moveTo(-r, 0); g.quadraticCurveTo(0, -r * 1.1, r, 0); g.quadraticCurveTo(0, r * 1.1, -r, 0); g.closePath(); g.fillStyle = '#fff'; g.fill(); g.stroke(); circ(0, 0, r * 0.38, '#3a7adf'); g.beginPath(); g.arc(0, 0, r * 0.16, 0, Math.PI * 2); g.fillStyle = ink; g.fill(); break;
    case 'yarn': circ(0, 0, r * 0.85, '#e85a9a'); for (const o of [-0.4, 0, 0.4]) { g.beginPath(); g.ellipse(0, 0, r * 0.85, r * Math.abs(o) + r * 0.15, 0.7, 0, Math.PI * 2); g.stroke(); } g.beginPath(); g.moveTo(-r * 0.2, -r * 1.1); g.lineTo(r * 0.9, r * 0.9); g.lineWidth = lw * 0.8; g.strokeStyle = '#c8c8c8'; g.stroke(); break;
    case 'club': g.save(); g.rotate(0.5); g.beginPath(); g.moveTo(-r * 0.12, r); g.lineTo(-r * 0.15, r * 0.1); g.quadraticCurveTo(-r * 0.5, -r * 0.5, 0, -r); g.quadraticCurveTo(r * 0.5, -r * 0.5, r * 0.15, r * 0.1); g.lineTo(r * 0.12, r); g.closePath(); g.fillStyle = '#f6f4ee'; g.fill(); g.stroke(); g.fillStyle = '#e33b3b'; g.fillRect(-r * 0.3, -r * 0.35, r * 0.6, r * 0.18); g.restore(); break;
    default: g.beginPath(); for (let i = 0; i < 10; i++) { const an = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } g.closePath(); g.fillStyle = '#ffd84a'; g.fill(); g.stroke();
  }
  g.restore();
}
// 21/12 (Short « la NOTE » : 56 k vues, +177 abonnés) : un pouvoir CHIFFRÉ (« 2/10 », « 75 % », « -3 ») se lit sans le son
// sur un grand panneau blanc au-dessus de la tête, chiffre coloré (rouge bas, orange moyen, vert haut) qui DÉFILE quand il change.
const SCORE_RE = /^\s*([+-]?\d+(?:[.,]\d+)?)\s*(\/\s*(\d+)|%)?\s*$/;
export function parseScore(txt) { const m = SCORE_RE.exec(String(txt || '')); if (!m) return null;
  const v = parseFloat(m[1].replace(',', '.')), den = m[3] ? parseFloat(m[3]) : (m[2] === '%' ? 100 : null);
  return { v, den, pct: m[2] === '%', dec: /[.,]/.test(m[1]) }; }
function scoreColor(v, den) { if (den == null) return '#2b2b3a'; const r = v / den; return r < 0.35 ? '#e8443a' : r < 0.65 ? '#f0a020' : '#3cb043'; }
function drawScorePanel(g, cx, bottom, fs, sc, val, pop, W, H, S) {
  const num = sc.dec ? val.toFixed(1).replace('.', ',') : String(Math.round(val)), tail = sc.pct ? ' %' : sc.den != null ? '/' + sc.den : '';
  g.save(); g.font = `900 ${fs}px Montserrat, DejaVu Sans, sans-serif`; const nw = g.measureText(num).width;
  g.font = `800 ${fs * 0.48}px Montserrat, DejaVu Sans, sans-serif`; const tw = g.measureText(tail).width;
  const w = nw + tw + fs * 0.75, h = fs * 1.28, k = 1 + 0.18 * pop;
  let x = Math.max(w / 2 + 12 * S, Math.min(W - w / 2 - 12 * S, cx)), y = Math.max(h / 2 + 12 * S, Math.min(H - h / 2 - 12 * S, bottom - h / 2));
  g.translate(x, y); g.scale(k, k);
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = fs * 0.25; g.shadowOffsetY = fs * 0.06;
  g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, fs * 0.22); g.fill();
  g.shadowColor = 'transparent'; g.lineWidth = Math.max(2, fs * 0.08); g.strokeStyle = '#2a2a33'; g.stroke();
  g.textBaseline = 'alphabetic'; g.textAlign = 'left'; const base = fs * 0.36, x0 = -w / 2 + fs * 0.36;
  g.font = `900 ${fs}px Montserrat, DejaVu Sans, sans-serif`; g.fillStyle = scoreColor(val, sc.den); g.fillText(num, x0, base);
  g.font = `800 ${fs * 0.48}px Montserrat, DejaVu Sans, sans-serif`; g.fillStyle = '#6a6a78'; g.fillText(tail, x0 + nw + fs * 0.06, base);
  g.restore(); }
function drawScoreLabel(g, L, S, tShot, sc) {
  const ap = L.at != null ? clamp((tShot - L.at) / 0.3) : 1, prev = parseScore(L.prev);
  const fs = 150 * S * (L.scale || 1), o = L.own;   // grand comme dans « la NOTE » (~1/4 de la largeur)
  // la valeur DÉFILE de l'ancienne à la nouvelle (10 → 0 : on voit la note de Théo s'effondrer)
  const kv = L.at != null && prev ? clamp((tShot - L.at) / 0.9) : 1, e = kv * kv * (3 - 2 * kv);
  const val = prev ? prev.v + (sc.v - prev.v) * e : sc.v;
  if (!prev && ap <= 0) return;
  const pop = L.at != null ? Math.max(0, 1 - Math.abs(tShot - L.at - (prev ? 0.9 : 0.15)) / 0.3) : 0;
  const cx = o ? o[0] : L.x, bottom = o ? o[1] - o[2] * 1.15 : L.y - 40 * S;
  g.save(); if (!prev) g.globalAlpha = ap; drawScorePanel(g, cx, bottom, fs, sc, val, pop, L.W, L.H, S); g.restore(); }
function drawTalentLabel(g, L, S, tShot) {
  { const sc = parseScore(L.text); if (sc && !L.off_at) return drawScoreLabel(g, L, S, tShot, sc); }
  const ap = L.at != null ? clamp((tShot - L.at) / 0.35) : 1; if (ap <= 0) return;
  const off = L.off_at != null ? clamp((tShot - L.off_at) / 0.9) : 0; if (off >= 1) return;   // 14/12 talent qui s'efface : l'étiquette pâlit, se fissure et part en miettes
  const k = (ap < 1 ? easeBack(ap) : 1) * (1 - 0.25 * off), txt = String(L.text || '');
  let fs = 50 * S * (L.scale || 1);
  g.save(); g.font = `900 ${fs}px ${FONT}`;
  { const room = (L.W || 1e9) - 40 * S, need = g.measureText(txt).width + fs * 2.5; if (need > room) { fs *= room / need; g.font = `900 ${fs}px ${FONT}`; } }   // 15/12 étiquette coupée au bord du 9:16 : elle rétrécit pour tenir en entier
  const tw = g.measureText(txt).width, hasG = L.hours != null, w = tw + fs * 2.5, h = fs * (hasG ? 2.4 : 1.7);
  let x = L.x, y = L.y - h * 0.5 - 70 * S;   // au-dessus de la main, sans la cacher
  const inside = (cx, cy) => [Math.max(w / 2 + 16 * S, Math.min(L.W - w / 2 - 16 * S, cx)), Math.max(h / 2 + 16 * S, Math.min(L.H - h / 2 - 16 * S, cy))];
  [x, y] = inside(x, y);   // main hors champ : l'étiquette reste dans l'image
  // 16/12 règle générale : l'étiquette ne couvre JAMAIS un visage (le sien ou celui d'un autre). Sinon on essaie, dans l'ordre :
  // au-dessus de la tête du perso, à côté de sa tête (côté le plus libre), sur le buste, puis les coins bas de l'image.
  const hits = (cx, cy) => (L.faces || []).some(([fx, fy, fr]) => { const dx = Math.max(Math.abs(fx - cx) - w / 2, 0), dy = Math.max(Math.abs(fy - cy) - h / 2, 0); return dx * dx + dy * dy < fr * fr; });
  if (hits(x, y)) {
    const o = L.own, c = [];
    if (o) { const [hx, hy, hr] = o; c.push([hx, hy - hr * 1.25 - h / 2 - 10 * S], [hx + hr * 1.2 + w / 2, hy], [hx - hr * 1.2 - w / 2, hy], [hx, hy + hr * 2.4 + h / 2]); }
    c.push([L.x, L.y + h * 0.5 + 70 * S], [w / 2 + 24 * S, L.H - h / 2 - 24 * S], [L.W - w / 2 - 24 * S, L.H - h / 2 - 24 * S], [w / 2 + 24 * S, h / 2 + 24 * S], [L.W - w / 2 - 24 * S, h / 2 + 24 * S]);
    for (const [cx, cy] of c) { const [ix, iy] = inside(cx, cy); if (!hits(ix, iy)) { x = ix; y = iy; break; } }
  }
  if (L.at != null && tShot - L.at < 0.6) {   // éclair d'apparition (la bague brille au moment de la poignée de main)
    const f = clamp((tShot - L.at) / 0.6), r = (60 + 260 * f) * S; g.save(); g.globalAlpha = 1 - f; g.fillStyle = '#fff6b0';
    g.translate(L.x, L.y); g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, rr = i % 2 ? r * 0.35 : r; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fill(); g.restore(); }
  if (off > 0) { g.save(); for (let i = 0; i < 18; i++) { const a = i * 2.4, r = (20 + 220 * off) * S * (0.5 + (i % 5) / 5); g.globalAlpha = 1 - off; g.fillStyle = i % 2 ? '#ffd84a' : '#bcb6d0';
      g.fillRect(x + Math.cos(a) * r, y + Math.sin(a) * r + 120 * S * off * off, 9 * S, 9 * S); } g.restore(); }
  g.translate(x, y); g.scale(k, k); g.globalAlpha = 1 - off; if (off > 0) g.filter = `grayscale(${Math.min(1, off * 2)})`;
  g.fillStyle = 'rgba(20,16,40,0.92)'; g.strokeStyle = '#ffd84a'; g.lineWidth = 5 * S; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, fs * 0.5); g.fill(); g.stroke();
  const top = hasG ? -h / 2 + fs * 0.9 : 0;
  drawIcon(g, L.icon, -w / 2 + fs * 0.95, top, fs * 0.5);
  g.textBaseline = 'middle'; g.textAlign = 'left'; g.font = `900 ${fs}px ${FONT}`; g.fillStyle = '#ffffff'; g.fillText(txt, -w / 2 + fs * 1.75, top);
  if (hasG) { const gv = clamp(L.gauge ?? 1), bw = w - fs * 3.2, bx = -w / 2 + fs * 0.6, by = h / 2 - fs * 0.85, bh = fs * 0.4;
    g.fillStyle = 'rgba(255,255,255,0.18)'; g.beginPath(); g.roundRect(bx, by, bw, bh, bh / 2); g.fill();
    g.fillStyle = gv > 0.25 ? '#7ae05a' : '#ff5a4a'; g.beginPath(); g.roundRect(bx, by, Math.max(bh, bw * gv), bh, bh / 2); g.fill();
    g.font = `900 ${fs * 0.62}px ${FONT}`; g.fillStyle = '#ffd84a'; g.textAlign = 'right'; g.fillText(Math.max(0, Math.ceil(L.hours * gv)) + ' h', w / 2 - fs * 0.5, by + bh / 2); }
  g.restore();
}
