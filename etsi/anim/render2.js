/* ------------------------------------------------------------------ plans : cadrage, déplacements, objets, effets, sous-titres */
const SLOTS = { far_left: .14, left: .3, center: .5, right: .7, far_right: .86 };
const DEFAULT_POS = [['center'], ['left', 'right'], ['far_left', 'center', 'far_right'], ['far_left', 'left', 'right', 'far_right']];
const EMOJI2ITEM = { '🎮': 'console', '🕹️': 'console', '🚌': 'bus', '📱': 'phone', '💰': 'money', '💵': 'money', '💸': 'money', '❤️': 'heart', '💖': 'heart', '💔': 'heart_broken', '🧠': 'brain', '💡': 'bulb', '⭐': 'star', '🌟': 'star', '✨': 'star', '🍕': 'pizza', '📚': 'book', '📖': 'book', '📝': 'paper', '📄': 'paper', '⏰': 'alarm_clock', '🕐': 'clock', '⌚': 'clock', '🏆': 'trophy', '🎁': 'gift', '👑': 'crown', '🔥': 'fire', '👻': 'ghost', '💀': 'skull', '🌍': 'earth', '🌎': 'earth', '🪐': 'planet', '🚀': 'rocket', '✈️': 'plane', '🚗': 'car', '🚲': 'bike', '⛵': 'boat', '🐱': 'cat', '🐈': 'cat', '🐶': 'dog', '🐕': 'dog', '🍔': 'burger', '🍟': 'fries', '☕': 'cup', '🥤': 'glass', '🥛': 'glass', '🎂': 'cake', '🍰': 'cake', '🍪': 'cookie', '🍎': 'apple', '🔑': 'key', '☁️': 'cloud', '🌙': 'moon', '☀️': 'sun', '🏠': 'house', '🌳': 'tree', '⚽': 'ball', '🎸': 'guitar', '🎤': 'mic', '💻': 'laptop', '📺': 'tv', '✉️': 'envelope', '📅': 'calendar', '🪙': 'coin', '👛': 'wallet', '🎒': 'backpack', '☂️': 'umbrella', '🎧': 'headphones', '💉': 'syringe', '🚪': 'door', '🛏️': 'bed', '🛋️': 'sofa', '🪑': 'chair', '💊': 'syringe', '🍽️': 'bowl', '🥣': 'bowl' };
const itemName = n => EMOJI2ITEM[n] || n;
const SITTERS = new Set(['sit', 'sit_talk', 'write', 'type', 'play']);
const DESK_ACTIONS = { type: 'laptop', write: 'paper', play: 'tv' };
const TRANSITIONS = ['cut', 'cut', 'cut', 'whip', 'cut', 'zoom', 'cut', 'whip', 'drop', 'cut', 'zoom', 'spin'];
const FRAMING_CS = { wide: 1.04, medium: 1.8, closeup: 3.0, extreme: 5.4, over_shoulder: 1.9, insert: 1.25 };
const BG_USES = {};
(SPEC.shots || []).forEach((s, i) => { const b = BG_ALIASES[s.bg] || s.bg || 'plain'; s._v = BG_USES[b] = (BG_USES[b] ?? -1) + 1; s._i = i; });

const charUnit = ch => ch.scale * U;
function headWorld(ch) {
  const sc = charUnit(ch), P = ch.P || { dx: 0, dy: 0, rot: 0 }, f = ch.curFace || ch.facing, x0 = ch.curX ?? ch.x;
  if (P.lie) return [x0 - f * (HIP + NECK + 60 - 140) * sc, GY - 140 * sc];   // allongé : la tête est côté -x (rotate(-90))
  const a = P.rot * DEG, hx = 10, hy = -(HIP + NECK + 100);
  return [x0 + f * sc * (P.dx + hx * Math.cos(a) - hy * Math.sin(a)), GY + sc * (P.dy + hx * Math.sin(a) + hy * Math.cos(a))];
}

function chairUnder(g, x, sc, facing, col = '#8a5a3c') {
  const c = el('g', { transform: `translate(${x},${GY}) scale(${sc * facing},${sc})` }, g);
  el('rect', { x: -78, y: -128, width: 156, height: 24, rx: 8, fill: col, stroke: INK, 'stroke-width': 6 }, c);
  el('rect', { x: -96, y: -400, width: 26, height: 300, rx: 10, fill: col, stroke: INK, 'stroke-width': 6 }, c);
  for (const lx of [-66, 58]) el('rect', { x: lx, y: -104, width: 16, height: 104, fill: shade(col, -0.3) }, c);
}
function deskFront(g, x, sc, facing, onTop, label) {
  const d = el('g', { transform: `translate(${x + facing * 190 * sc},${GY}) scale(${sc * facing},${sc})` }, g);
  el('rect', { x: -40, y: -214, width: 330, height: 28, rx: 6, fill: '#a0704a', stroke: INK, 'stroke-width': 6 }, d);
  el('rect', { x: 230, y: -186, width: 26, height: 186, fill: '#7a5236' }, d); el('rect', { x: -20, y: -186, width: 26, height: 186, fill: '#7a5236' }, d);
  if (onTop) { const it = el('g', { transform: `translate(${onTop === 'tv' ? 170 : 90},-214) scale(${onTop === 'tv' ? .7 : .55})` }, d); drawThing(it, onTop, 1, label); }
  return d;
}
function starburst(g, r, n, c1, c2) { let d = ''; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * 6.283, rr = i % 2 ? r * .55 : r; d += (i ? 'L' : 'M') + (Math.cos(a) * rr).toFixed(1) + ' ' + (Math.sin(a) * rr).toFixed(1); } el('path', { d: d + 'Z', fill: c1, stroke: INK, 'stroke-width': 10 }, g); el('circle', { r: r * .42, fill: c2 }, g); }
function bubble(g, w, h) { el('ellipse', { cx: 0, cy: 0, rx: w / 2, ry: h / 2, fill: '#fff', stroke: INK, 'stroke-width': 8 }, g); for (const [x, y, r] of [[-w * .3, h * .62, 26], [-w * .42, h * .95, 15]]) el('circle', { cx: x, cy: y, r, fill: '#fff', stroke: INK, 'stroke-width': 6 }, g); }

let built = null;
function buildShot(shot, idx) {
  const world = $('world'), overlay = $('overlay');
  world.innerHTML = ''; overlay.innerHTML = ''; world.removeAttribute('filter');
  const R = rnd(idx * 7 + 3);
  const bgName = BG_ALIASES[shot.bg] || shot.bg || 'plain';
  const big = shot.big ? String(shot.big) : '';
  const bgKey = big && !BG[bgName] ? 'black' : (BG[bgName] ? bgName : 'plain');
  const farWrap = el('g', {}, world), far = el('g', { id: 'far' + idx }, farWrap);
  const nearWrap = el('g', {}, world), near = el('g', { id: 'near' + idx }, nearWrap);
  BG[bgKey](far, near, shot._v || 0, shot.bg_color);
  const scroll = shot.camera === 'scroll' || shot.camera === 'scroll_left';
  const farScroll = !!far._scroll || bgKey === 'bus';
  if (scroll || farScroll) { el('use', { href: '#far' + idx, x: XW }, farWrap); el('use', { href: '#far' + idx, x: -XW }, farWrap); }
  if (scroll) { el('use', { href: '#near' + idx, x: XW }, nearWrap); el('use', { href: '#near' + idx, x: -XW }, nearWrap); }
  const backG = el('g', {}, world), furnG = el('g', {}, world), charsG = el('g', {}, world), frontG = el('g', {}, world);

  // personnages
  const specs = (shot.chars || []).slice(0, 6);
  const n = specs.length;
  const defs = DEFAULT_POS[Math.min(n, 4) - 1] || [];
  const chars = specs.map((c, i) => {
    const ch = makeChar(c, i, idx);
    const dup = specs.filter(o => o.pos === c.pos).length > 1;
    let pos = c.pos && SLOTS[c.pos] !== undefined && !dup ? c.pos : defs[i] || ['far_left', 'far_right'][i % 2];
    if (n === 1 && (!c.pos || c.pos === 'center')) pos = ['center', 'left', 'right', 'center'][Math.floor(R() * 4)];
    ch.x = W * SLOTS[pos] + (n > 4 ? (i - n / 2) * 40 : 0);
    ch.seed = (hash(c.role) + idx * 3 + i) % 4;
    ch.idx = i;
    return ch;
  });
  chars.forEach((ch, i) => {
    const f = ch.spec.facing;
    if (f === 'left') ch.facing = -1; else if (f === 'right') ch.facing = 1;
    else if (chars.length > 1) { const others = chars.filter(o => o !== ch); const m = others.reduce((a, o) => a + o.x, 0) / others.length; ch.facing = m >= ch.x ? 1 : -1; }
    else ch.facing = ch.x > W * .55 ? -1 : ch.x < W * .45 ? 1 : (R() < .5 ? 1 : -1);
    const act = ch.spec.action || 'idle', sc = charUnit(ch);
    if (SITTERS.has(act) || ch.spec.seat) chairUnder(furnG, ch.x, sc, ch.facing, ['#8a5a3c', '#3e64a8', '#d9463d', '#5a8f5a'][(idx + i) % 4]);
    if (DESK_ACTIONS[act]) deskFront(frontG, ch.x, sc, ch.facing, ch.spec.holding && act !== 'play' ? null : (act === 'play' ? 'tv' : DESK_ACTIONS[act]), ch.spec.label);
    if (act === 'play' && !ch.spec.holding) drawThing(ch.L.held, 'controller', .42);
    if ((act === 'eat' || act === 'drink') && ch.spec.table !== false) { const tb = el('g', { transform: `translate(${ch.x + ch.facing * 210 * sc},${GY}) scale(${sc * ch.facing},${sc})` }, frontG); el('rect', { x: -120, y: -230, width: 240, height: 26, rx: 6, fill: '#e2ddd2', stroke: INK, 'stroke-width': 6 }, tb); el('rect', { x: -12, y: -204, width: 24, height: 204, fill: '#9aa1ab' }, tb); drawThing(el('g', { transform: 'translate(0,-230) scale(.5)' }, tb), act === 'eat' ? 'bowl' : 'cup'); }
    charsG.appendChild(ch.g);
  });
  const fi = clamp(shot.focus ?? (chars.findIndex(c => c.spec.role === 'hero') >= 0 ? chars.findIndex(c => c.spec.role === 'hero') : 0), 0, Math.max(0, chars.length - 1));
  const focus = chars[fi] || null;
  if (shot.framing === 'over_shoulder' && focus && chars.length > 1) frontG.appendChild(focus.g);

  // objets dessinés en contexte
  const items = [];
  const legacy = (shot.props || []).map(p => ({ name: itemName(p.emoji), place: ({ fly_across: 'fly_across', fly_across_left: 'fly_across_left', fall: 'fall', rise: 'rise', orbit: 'orbit', pop: 'pop', grow: 'pop', shake: 'pop', behind: 'behind', ground: 'ground', above_head: 'above_head', float: 'float' })[p.motion] || 'float', count: p.count || 1 }));
  const occupied = chars.map(c => c.x);
  const freeX = () => { const cand = [.5, .3, .7, .15, .85].map(f => W * f); return cand.sort((a, b) => Math.min(...occupied.map(o => Math.abs(o - b)), 1e9) - Math.min(...occupied.map(o => Math.abs(o - a)), 1e9))[0]; };
  for (const it of [...(shot.items || []), ...legacy].slice(0, 5)) {
    const name = itemName(it.name || it.emoji || 'star');
    let place = it.place || 'ground';
    if (place === 'hand' && focus && !focus.spec.holding) { drawThing(focus.L.held, name, .42, it.label); continue; }
    const cnt = clamp(it.count || 1, 1, 8);
    for (let j = 0; j < cnt; j++) {
      const screen = ['pop', 'big', 'fall', 'rise', 'float', 'fly_across', 'fly_across_left'].includes(place) && shot.framing !== 'insert';
      const layer = place === 'behind' || place === 'wall' ? backG : screen ? null : frontG;
      const g = el('g', {}, layer || overlay);
      const key = drawThing(g, name, 1, it.label);
      const q = { g, name: key || name, place, j, n: cnt, o: R(), x: freeX() + (cnt > 1 ? (j - (cnt - 1) / 2) * 150 * U : 0), screen: !layer, label: it.label };
      if (place === 'on_desk' || place === 'on_table') { const t = el('g', {}, furnG); const s = U * 1.1; const dx = q.x; const top = place === 'on_desk' ? 214 : 230; el('rect', { x: dx - 190 * s, y: GY - top * s, width: 380 * s, height: 28 * s, rx: 6, fill: place === 'on_desk' ? '#a0704a' : '#e2ddd2', stroke: INK, 'stroke-width': 6 * s }, t); for (const lx of [-170, 150]) el('rect', { x: dx + lx * s, y: GY - (top - 28) * s, width: 22 * s, height: (top - 28) * s, fill: '#7a5236' }, t); q.top = top * s; }
      q.spin = [...g.querySelectorAll('.spin')]; q.flame = [...g.querySelectorAll('.flame')];
      items.push(q);
    }
  }
  if (!focus && !items.length && !big && shot.label) { /* plan carton seul */ }

  // effets
  const fx = new Set(shot.fx || []);
  const parts = [];
  const fxG = el('g', {}, overlay);
  if (fx.has('speed_lines')) for (let i = 0; i < 26; i++) parts.push({ kind: 'speed', e: el('rect', { x: 0, y: R() * H, width: 200 + R() * 400, height: 10, rx: 5, fill: '#fff', opacity: .7 }, fxG), o: R() });
  if (fx.has('rain')) for (let i = 0; i < 90; i++) parts.push({ kind: 'rain', e: el('rect', { width: 5, height: 46, fill: '#9fd6f2', opacity: .7 }, fxG), x: R() * W, o: R() });
  if (fx.has('snow')) for (let i = 0; i < 70; i++) parts.push({ kind: 'fallp', e: el('circle', { r: 6 + R() * 8, fill: '#fff' }, fxG), x: R() * W, o: R(), sp: 260 });
  if (fx.has('leaves') || fx.has('wind')) for (let i = 0; i < 16; i++) parts.push({ kind: 'leaf', e: el('path', { d: 'M0 0 Q30 -40 60 0 Q30 40 0 0Z', fill: ['#e8742a', '#d9a21b', '#c2512f'][i % 3] }, fxG), o: R(), y: R() * H * .8 });
  if (fx.has('confetti')) for (let i = 0; i < 60; i++) parts.push({ kind: 'fallp', e: el('rect', { width: 16, height: 26, fill: ['#ff4fb4', '#ffd23f', '#4ff0ff', '#7ae582', '#ff7a1a', '#b07ad6'][i % 6] }, fxG), x: R() * W, o: R(), spin: 1, sp: 420 });
  if (fx.has('stars') || fx.has('sparkles')) for (let i = 0; i < 18; i++) { const g = el('g', { transform: `translate(${R() * W},${R() * H * .8}) scale(${.15 + R() * .15})` }, fxG); drawThing(g, 'star'); parts.push({ kind: 'twinkle', e: g, o: R() }); }
  if (fx.has('hearts')) for (let i = 0; i < 10; i++) { const g = el('g', {}, fxG); drawThing(g, 'heart', .35); parts.push({ kind: 'rise', e: g, x: R() * W, o: R() }); }
  if (fx.has('money')) for (let i = 0; i < 16; i++) { const g = el('g', {}, fxG); drawThing(g, 'money', .45); parts.push({ kind: 'fallp', e: g, x: R() * W, o: R(), spin: 1, sp: 520 }); }
  if (fx.has('fire')) for (let i = 0; i < 9; i++) { const g = el('g', {}, fxG); drawThing(g, 'fire', 1.1); parts.push({ kind: 'flame', e: g, x: (i / 8) * W, o: R() }); }
  if (fx.has('explosion')) { const g = el('g', {}, fxG); starburst(g, 420, 12, '#ff7a1a', '#ffe066'); parts.push({ kind: 'boom', e: g }); }
  if (fx.has('zzz')) parts.push({ kind: 'zzz', e: txt(fxG, 0, 0, 'Z z z', 90, '#fff', { stroke: INK, 'stroke-width': 10, 'paint-order': 'stroke' }) });
  if (fx.has('question')) parts.push({ kind: 'mark', e: txt(fxG, 0, 0, '?', 230, '#ffd23f', { stroke: INK, 'stroke-width': 14, 'paint-order': 'stroke' }) });
  if (fx.has('exclamation')) parts.push({ kind: 'mark', e: txt(fxG, 0, 0, '!', 250, '#e8504a', { stroke: INK, 'stroke-width': 14, 'paint-order': 'stroke' }) });
  if (fx.has('idea')) { const g = el('g', {}, fxG); drawThing(g, 'bulb', .7); parts.push({ kind: 'mark', e: g }); }
  if (fx.has('clock')) { const g = el('g', {}, fxG); drawThing(g, 'clock', .9); parts.push({ kind: 'clock', e: g }); }
  if (fx.has('sweat') && focus) focus.forceSweat = 1;

  // pensée (bulle au-dessus du personnage principal)
  let thought = null;
  if (shot.thought && focus) {
    thought = el('g', {}, overlay); bubble(thought, 420, 300);
    const key = ITEMS[itemName(shot.thought)] || ITEM_ALIASES[String(shot.thought).toLowerCase()];
    if (key) { const g = el('g', { transform: `translate(0,${itemHeight(itemName(shot.thought)) * .55 * .36}) scale(.55)` }, thought); drawThing(g, itemName(shot.thought), 1); }
    else txt(thought, 0, 18, String(shot.thought).slice(0, 14), 60, INK, { 'dominant-baseline': 'middle' });
  }

  // ambiance / lumière
  const mood = shot.mood || (bgKey === 'bedroom_night' || bgKey === 'city_night' || fx.has('night') ? 'night' : bgKey === 'dark_room' ? 'lamp' : '');
  const moodG = el('g', {}, overlay);
  let pulse = null;
  if (mood === 'night') el('rect', { x: 0, y: 0, width: W, height: H, fill: '#121a52', opacity: .38, style: 'mix-blend-mode:multiply' }, moodG);
  if (mood === 'lamp') { el('rect', { x: 0, y: 0, width: W, height: H, fill: '#0a0a1c', opacity: .55, style: 'mix-blend-mode:multiply' }, moodG); }
  if (mood === 'sunset') el('rect', { x: 0, y: 0, width: W, height: H, fill: '#ff8a4a', opacity: .22, style: 'mix-blend-mode:multiply' }, moodG);
  if (mood === 'flashback' || mood === 'memory') { world.setAttribute('filter', 'url(#mono)'); el('rect', { x: 0, y: 0, width: W, height: H, fill: '#3a7bd5', opacity: .22, style: 'mix-blend-mode:screen' }, moodG); el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#whitev)' }, moodG); }
  if (mood === 'dream') { el('rect', { x: 0, y: 0, width: W, height: H, fill: '#b07ad6', opacity: .2, style: 'mix-blend-mode:screen' }, moodG); el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#whitev)' }, moodG); }
  if (mood === 'danger' || fx.has('red_alert')) pulse = el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#redv)' }, moodG);
  const lampHaloG = mood === 'lamp' ? el('circle', { r: 520, fill: 'url(#halo)', opacity: .45, style: 'mix-blend-mode:screen' }, moodG) : null;
  let flash = fx.has('flash') ? el('rect', { x: 0, y: 0, width: W, height: H, fill: '#fff' }, overlay) : null;
  el('rect', { x: 0, y: 0, width: W, height: H, fill: 'url(#vign)', opacity: .55 }, overlay);

  // plan « insert » : objet en très gros plan sur décor flou
  let insert = null;
  if (shot.framing === 'insert') {
    world.setAttribute('filter', 'url(#soft)');
    const nm = items[0] ? items[0].name : (focus && focus.spec.holding) || 'star';
    items.forEach(q => q.g.remove()); items.length = 0;
    insert = el('g', {}, overlay); const s = Math.min(W * .7, H * .42) / Math.max(itemHeight(nm), 200);
    const ig = el('g', { transform: `scale(${s})` }, insert); drawThing(ig, nm, 1, (shot.items && shot.items[0] && shot.items[0].label) || undefined);
    insert._h = itemHeight(nm) * s; insert.setAttribute('filter', 'url(#glow)');
  }

  // grand chiffre choc, carton, étiquette de coin
  let bigG = null, card = null, tag = null;
  if (big) { bigG = el('g', {}, overlay); txt(bigG, 0, 0, big.toUpperCase(), Math.min(PORTRAIT ? 520 : 420, W * .82 / Math.max(1, big.length * .72)), '#ff2a2a', { filter: 'url(#textglow)', 'dominant-baseline': 'middle' }); }
  if (shot.label) {
    card = el('g', {}, overlay); const lines = String(shot.label).toUpperCase().split(/\s*\/\s*|\n/).slice(0, 3);
    const mx = Math.max(...lines.map(l => l.length)), fs = Math.min(PORTRAIT ? 96 : 78, (W * .8 - 80) / (mx * .78)), wdt = Math.min(W * .9, mx * fs * .78 + 90), hgt = lines.length * fs * 1.12 + 60;
    el('rect', { x: -wdt / 2, y: -hgt / 2, width: wdt, height: hgt, rx: 26, fill: big ? '#ffffff' : '#fff8e7', stroke: INK, 'stroke-width': 10 }, card);
    lines.forEach((l, k) => txt(card, 0, -hgt / 2 + 30 + fs * .95 + k * fs * 1.12, l, fs, k === 0 ? '#d9463d' : INK));
  }
  if (shot.tag) { tag = el('g', {}, overlay); const s = String(shot.tag).toUpperCase(); const w = s.length * 46 + 70; el('rect', { x: 0, y: 0, width: w, height: 104, rx: 18, fill: '#d9463d', stroke: INK, 'stroke-width': 8 }, tag); txt(tag, w / 2, 74, s, 72, '#fff'); }

  const tr = shot.transition || (idx === 0 ? 'cut' : big ? 'zoom' : TRANSITIONS[(idx * 5 + hash(shot.bg || '')) % TRANSITIONS.length]);
  built = { idx, shot, chars, focus, items, parts, thought, pulse, flash, lampHaloG, insert, bigG, card, tag, nearWrap, farWrap, scroll, farScroll, tr, bgKey };
}

/* ------------------------------------------------------------------ HUD : titre (début seulement) + sous-titres en phrases */
const hud = $('hud');
const titleG = el('g', {}, hud);
(function buildTitle() {
  const title = (SPEC.title || '').toUpperCase().replace(/\s+([?!:;»])/g, ' $1').replace(/([«])\s+/g, '$1 ');
  if (!title) return;
  const wrap = maxChars => { const lines = []; let cur = ''; for (const w of title.split(' ')) { if ((cur + ' ' + w).trim().length > maxChars && cur) { lines.push(cur); cur = w; } else cur = (cur + ' ' + w).trim(); } if (cur) lines.push(cur); return lines; };
  let maxChars = PORTRAIT ? 18 : 36, lines = wrap(maxChars);
  while (lines.length > 3 && maxChars < (PORTRAIT ? 32 : 64)) lines = wrap(++maxChars);
  const fs = Math.round((PORTRAIT ? 84 : 62) * Math.min(1, (PORTRAIT ? 18 : 36) / maxChars)), y0 = PORTRAIT ? 250 : 110;
  lines.forEach((l, i) => txt(titleG, W / 2, y0 + i * fs * 1.14, l, fs, i === lines.length - 1 && lines.length > 1 ? '#ffd23f' : '#fff', { class: 'cap', 'stroke-width': 16 }));
})();
const TITLE_END = SPEC.title_end || 3.2;
const subG = el('g', {}, hud);
const WORDS = SPEC.words || [];
let lastSub = -2;
function buildSub(ph) {
  subG.innerHTML = '';
  if (!ph) return;
  const keys = Array.isArray(ph.k) ? new Set(ph.k) : null;
  const toks = ph.w.split(/\s+/).filter(Boolean);
  const fs = PORTRAIT ? 92 : 70, maxC = PORTRAIT ? 17 : 30;
  const lines = [[]]; let len = 0;
  toks.forEach((w, i) => { if (len + w.length > maxC && lines[lines.length - 1].length) { lines.push([]); len = 0; } lines[lines.length - 1].push([w, keys ? keys.has(i) : !!ph.k]); len += w.length + 1; });
  lines.forEach((ln, li) => {
    const t = el('text', { x: 0, y: li * fs * 1.12, 'font-size': fs, 'text-anchor': 'middle', class: 'cap', 'stroke-width': 18, fill: '#fff' }, subG);
    ln.forEach(([w, k], j) => { const s = el('tspan', { fill: k ? '#ffd23f' : '#fff' }, t); s.textContent = (j ? ' ' : '') + (k ? w.toUpperCase() : w); });
  });
  subG._n = lines.length; subG._fs = fs;
}

/* ------------------------------------------------------------------ rendu d'une image */
let lastShot = -1;
window.render = function (t) {
  const shots = SPEC.shots;
  let si = shots.findIndex(s => t >= s.start && t < s.end); if (si < 0) si = t < (shots[0]?.start ?? 0) ? 0 : shots.length - 1;
  const shot = shots[si];
  if (si !== lastShot) { buildShot(shot, si); lastShot = si; }
  const B = built;
  const lt = t - shot.start, dur = Math.max(.5, shot.end - shot.start), p = clamp(lt / dur, 0, 1);

  // personnages : pose + déplacement
  B.chars.forEach((ch, i) => {
    const act = ch.spec.action || 'idle', mv = ch.spec.move || '';
    const sc = charUnit(ch);
    let x = ch.x, moving = false, yOff = 0, face = ch.facing;
    const T = Math.min(1.0, dur * .45);
    if (mv === 'enter_left' || mv === 'enter_right') { const k = clamp(lt / T, 0, 1); const from = mv === 'enter_left' ? -W * .35 : W * 1.35; x = lerp(from, ch.x, easeOut(k)); moving = k < 1; face = mv === 'enter_left' ? 1 : -1; if (!moving) face = ch.facing; }
    if (mv === 'exit_left' || mv === 'exit_right') { const k = clamp((lt - dur * .45) / (dur * .5), 0, 1); const to = mv === 'exit_left' ? -W * .4 : W * 1.4; x = lerp(ch.x, to, k * k); moving = k > 0; if (moving) face = mv === 'exit_left' ? -1 : 1; }
    if (mv === 'cross') { face = ch.facing; x = lerp(face > 0 ? -W * .3 : W * 1.3, face > 0 ? W * 1.3 : -W * .3, p); moving = true; }
    if (mv === 'approach') { const k = clamp(lt / (dur * .6), 0, 1); x = ch.x + ch.facing * W * .16 * easeOut(k) - ch.facing * W * .16; moving = k < 1; }
    if (mv === 'drop_in') { const k = clamp(lt / .45, 0, 1); yOff = -(1 - easeBack(k)) * H * .9; }
    const P = pose(moving ? (act === 'run' || act === 'scared' ? 'run' : 'walk') : act, lt, moving ? 0 : ch.seed, i + 1 + B.idx);
    if (ch.forceSweat) P.sweat = 1;
    ch.P = P; ch.curX = x;
    let inner;
    if (P.lie) inner = `translate(140,${-HIP * .5 + P.dy}) rotate(-90)`;
    else inner = `translate(${P.dx},${P.dy}) rotate(${P.rot}) scale(1,${P.squash})`;
    ch.g.setAttribute('transform', `translate(${x},${GY + yOff}) scale(${sc * face},${sc})`);
    ch.inner.setAttribute('transform', `${inner} translate(0,${-HIP})`);
    ch.curFace = face;
    drawChar(ch, P, t, i);
  });

  // caméra : cadrage + mouvement + transition + caméra à l'épaule
  const fr = B.shot.framing || (B.bgKey === 'black' || B.bigG ? 'wide' : 'wide');
  const F = B.focus;
  let cs = FRAMING_CS[fr] || 1.04, fx0 = W / 2, fy0 = H / 2;
  if (F) {
    const sc = charUnit(F), fx = F.curX, face = F.curFace, dyP = F.P.dy * sc;
    if (fr === 'medium') { fx0 = fx + face * (W / 6) / cs; fy0 = GY - 430 * sc + dyP * .5; }
    else if (fr === 'closeup') { const hw = headWorld(F); fx0 = hw[0] + face * (W / 14) / cs; fy0 = hw[1] + 50 * sc; }
    else if (fr === 'extreme') { const hw = headWorld(F); fx0 = hw[0] + face * 50 * sc; fy0 = hw[1] - 10 * sc; }
    else if (fr === 'over_shoulder') { const other = B.chars.find(c => c !== F) || F; const so = charUnit(other); fx0 = other.curX - other.curFace * (W / 9) / cs; fy0 = GY - 470 * so;
      if (other !== F) { const fx2 = fx0 - other.curFace * (W * .4) / cs, s2 = sc * 1.7; F.g.setAttribute('transform', `translate(${fx2},${GY + 330 * sc}) scale(${s2 * other.curFace},${s2})`); F.g.setAttribute('filter', 'url(#darken)'); } }
    else if (fr === 'wide') { const xs = B.chars.map(c => c.curX); fx0 = clamp((Math.min(...xs) + Math.max(...xs)) / 2, W * .4, W * .6); fy0 = H / 2 + 20; }
    // personnage allongé : on cadre le milieu du corps (sinon la tête ou les pieds sortent du champ)
    // plusieurs personnages en plan moyen / rapproché : on cadre le groupe pour ne couper personne au bord
    if ((fr === 'medium' || fr === 'closeup') && B.chars.length > 1 && !F.P.lie) {
      const xs = B.chars.map(c => c.curX), span = Math.max(...xs) - Math.min(...xs), need = span + 640 * sc;
      if (need * cs > W) { cs = Math.max(FRAMING_CS.wide, W / need); fx0 = (Math.min(...xs) + Math.max(...xs)) / 2; if (fr === 'closeup') fy0 = Math.max(fy0, GY - 520 * sc); } }
    if (F.P.lie && (fr === 'medium' || fr === 'closeup' || fr === 'extreme')) { const hw = headWorld(F); fx0 = (fx + face * 140 * sc + hw[0]) / 2; fy0 = GY - 260 * sc; if (fr !== 'medium') cs = Math.min(cs, 2.2); }
  }
  const cam = shot.camera || 'static';
  let cx = 0, cy = 0, rot = 0, zoom = 1;
  if (cam === 'static') zoom = 1 + .035 * p;
  if (cam === 'zoom_in') zoom = 1 + .28 * easeInOut(p);
  if (cam === 'zoom_out') zoom = 1.28 - .28 * easeInOut(p);
  if (cam === 'pan_left') cx = lerp(80, -80, easeInOut(p));
  if (cam === 'pan_right') cx = lerp(-80, 80, easeInOut(p));
  if (cam === 'shake') { cx = Math.sin(t * 70) * 18; cy = Math.cos(t * 55) * 14; rot = Math.sin(t * 40) * 1.2; }
  if (cam === 'tilt_up') cy = lerp(-160, 160, easeInOut(p));
  cx += Math.sin(t * .9 + si) * 7; cy += Math.cos(t * .7 + si * 2) * 6; rot += Math.sin(t * .5 + si) * .35;   // à l'épaule
  // transition d'entrée
  const k = clamp(lt / .22, 0, 1), ke = 1 - easeOut(k);
  let blur = 0;
  if (B.tr === 'cut') zoom *= 1 + .07 * ke;
  if (B.tr === 'whip') { cx += (si % 2 ? 1 : -1) * W * .9 * ke; blur = 60 * ke; }
  if (B.tr === 'zoom') zoom *= 1 + .5 * ke;
  if (B.tr === 'drop') cy -= H * .5 * ke;
  if (B.tr === 'spin') { rot += 14 * ke; zoom *= 1 + .2 * ke; }
  $('mblurv').setAttribute('stdDeviation', `${blur.toFixed(1)} 0`);
  $('cam').setAttribute('filter', blur > .5 ? 'url(#mblur)' : '');
  cs *= zoom;
  $('cam').setAttribute('transform', `translate(${W / 2 + cx},${H / 2 + cy}) rotate(${rot}) scale(${cs}) translate(${-fx0},${-fy0})`);
  const toScreen = (x, y) => { const a = rot * DEG, dx = (x - fx0) * cs, dy = (y - fy0) * cs; return [W / 2 + cx + dx * Math.cos(a) - dy * Math.sin(a), H / 2 + cy + dx * Math.sin(a) + dy * Math.cos(a)]; };
  // parallaxe du fond lointain + défilement
  const par = (fx0 - W / 2) * .35;
  const farOff = B.farScroll ? -((lt * 900) % XW) : 0;
  B.farWrap.setAttribute('transform', `translate(${par + farOff},${(fy0 - H / 2) * .25})`);
  if (B.scroll) { const sp = shot.camera === 'scroll_left' ? -1 : 1; B.nearWrap.setAttribute('transform', `translate(${-sp * ((lt * 1800) % XW)},0)`); }
  document.querySelectorAll('#world .rays').forEach(r => r.setAttribute('transform', `rotate(${t * 18} ${W / 2} ${H / 2})`));

  // objets
  const head = F ? toScreen(...headWorld(F)) : [W / 2, H * .4];
  B.items.forEach(q => {
    const { place, j, n, o } = q; let x = q.x, y = GY, r = 0, s = U, op = 1;
    switch (place) {
      case 'ground': s = U; y = GY; break;
      case 'on_desk': case 'on_table': y = GY - q.top; s = U * .62; break;
      case 'wall': y = GY - 760 * U; s = U * .7; break;
      case 'behind': y = GY - 140 * U; s = U * 1.5; break;
      case 'drive_across': { const sp = W * 1.9 / Math.max(1.2, dur); x = -W * .6 + lt * sp + j * 500; y = GY + 40 * U; s = U * (q.name === 'bus' ? 1.25 : 1); q.spin.forEach(w => w.setAttribute('transform', `rotate(${lt * 900})`)); break; }
      case 'above_head': { const hw = F ? headWorld(F) : [W / 2, GY - 800 * U]; x = hw[0]; y = hw[1] - 170 * U + Math.sin(lt * 4) * 10; s = U * .6; break; }
      case 'orbit': { const hw = F ? headWorld(F) : [W / 2, GY - 800 * U]; const a = lt * 2.4 + j / n * 6.283; x = hw[0] + Math.cos(a) * 300 * U; y = hw[1] + 40 + Math.sin(a) * 120 * U; s = U * .5; break; }
      case 'fly_across': x = -200 + ((lt * 1000 + o * 900 + j * 380) % (W + 400)); y = H * (.3 + .3 * o) + Math.sin(lt * 5 + j) * 40; r = Math.sin(lt * 6 + j) * 20; s = .55; break;
      case 'fly_across_left': x = W + 200 - ((lt * 1000 + o * 900 + j * 380) % (W + 400)); y = H * (.3 + .3 * o) + Math.sin(lt * 5 + j) * 40; r = Math.sin(lt * 6 + j) * 20; s = .55; break;
      case 'fall': x = W * (.12 + .76 * (n > 1 ? j / (n - 1) : .5)) + Math.sin(lt * 3 + j) * 30; y = -200 + ((lt * 850 + o * 700) % (H + 400)); r = lt * 160 + j * 40; s = .5; break;
      case 'rise': x = W * (.15 + .7 * (n > 1 ? j / (n - 1) : .5)); y = H + 200 - ((lt * 480 + o * 600) % (H + 400)); s = .5; break;
      case 'pop': case 'big': { const kk = clamp((lt - j * .12) / .3, 0, 1); x = W / 2 + (n > 1 ? (j / (n - 1) - .5) * W * .55 : 0); y = (B.chars.length ? H * .3 : H * .5) + itemHeight(q.name) * .5; s = easeBack(kk) * (place === 'big' ? 1.5 : 1) * Math.min(1.1, 520 / Math.max(200, itemHeight(q.name))) * (1 + Math.sin(lt * 5 + j) * .03); break; }
      default: x = W * (.2 + .6 * (n > 1 ? j / (n - 1) : .5)); y = H * (.45 + .06 * Math.sin(lt * 2 + j * 2)); r = Math.sin(lt * 2 + j) * 10; s = .55;   // float
    }
    q.flame.forEach(f => f.setAttribute('transform', `scale(${1 + Math.sin(lt * 14 + j) * .06},${1 + Math.sin(lt * 11 + j) * .1})`));
    q.g.setAttribute('transform', `translate(${x},${y}) rotate(${r}) scale(${s})`); q.g.setAttribute('opacity', op);
  });
  // effets
  B.parts.forEach((q, i) => {
    switch (q.kind) {
      case 'speed': q.e.setAttribute('transform', `translate(${W - ((lt * 3600 + q.o * 3000) % (W + 800))},0)`); break;
      case 'rain': q.e.setAttribute('transform', `translate(${q.x},${(lt * 1800 + q.o * H) % H}) rotate(12)`); break;
      case 'fallp': q.e.setAttribute('transform', `translate(${q.x + Math.sin(lt * 2 + i) * 30},${(lt * q.sp + q.o * (H + 200)) % (H + 200) - 100}) rotate(${q.spin ? lt * 200 + i * 30 : 0})`); break;
      case 'leaf': q.e.setAttribute('transform', `translate(${W + 100 - ((lt * 900 + q.o * 1800) % (W + 300))},${q.y + Math.sin(lt * 6 + i) * 60}) rotate(${lt * 500 + i * 40}) scale(1.5)`); break;
      case 'twinkle': q.e.setAttribute('opacity', .3 + .7 * Math.abs(Math.sin(lt * 4 + q.o * 6))); break;
      case 'rise': q.e.setAttribute('transform', `translate(${q.x + Math.sin(lt * 3 + i) * 20},${H + 100 - ((lt * 300 + q.o * H) % (H + 200))})`); break;
      case 'flame': q.e.setAttribute('transform', `translate(${q.x},${H + 30}) scale(${1 + Math.sin(lt * 10 + i) * .1},${1 + Math.sin(lt * 13 + i) * .14})`); break;
      case 'boom': { const kk = clamp(lt / .3, 0, 1); q.e.setAttribute('transform', `translate(${W / 2},${H * .45}) scale(${easeBack(kk) * (1 + Math.sin(lt * 30) * .03)}) rotate(${lt * 30})`); q.e.setAttribute('opacity', lt > dur - .2 ? 0 : 1); break; }
      case 'zzz': q.e.setAttribute('transform', `translate(${head[0] + 160},${head[1] - 140 - (lt * 40) % 60})`); q.e.setAttribute('opacity', .6 + .4 * Math.sin(lt * 4)); break;
      case 'mark': { const kk = clamp(lt / .25, 0, 1); q.e.setAttribute('transform', `translate(${clamp(head[0] + 200 * U * cs * .5, 120, W - 120)},${clamp(head[1] - 230 * U * cs * .5, 260, H)}) scale(${easeBack(kk) * (1 + Math.sin(lt * 8) * .05)})`); break; }
      case 'clock': { q.e.setAttribute('transform', `translate(${W * .78},${H * (PORTRAIT ? .3 : .28)}) scale(${1 + Math.sin(lt * 9) * .03})`); const hs = q.e.querySelectorAll('.hand'); hs.forEach((h, k2) => h.setAttribute('transform', `rotate(${lt * (k2 ? 720 : 60)})`)); break; }
    }
  });
  if (B.thought) { const kk = clamp((lt - .15) / .3, 0, 1); const side = F && F.curFace > 0 ? 1 : -1; B.thought.setAttribute('transform', `translate(${clamp(head[0] + side * 230, 230, W - 230)},${clamp(head[1] - 330, 200, H * .6)}) scale(${easeBack(kk)})`); }
  if (B.pulse) B.pulse.setAttribute('opacity', .55 + .45 * Math.abs(Math.sin(lt * 5)));
  if (B.flash) B.flash.setAttribute('opacity', Math.max(0, .6 * (1 - lt / .18)));
  if (B.lampHaloG) { B.lampHaloG.setAttribute('cx', clamp(head[0] + 320, 0, W)); B.lampHaloG.setAttribute('cy', head[1] + 260); } // lumière à côté du visage, pas dessus
  if (B.insert) { const kk = clamp(lt / .3, 0, 1); B.insert.setAttribute('transform', `translate(${W / 2},${H * .5 + B.insert._h / 2}) scale(${easeBack(kk) * (1 + .04 * p)}) rotate(${Math.sin(lt * 2) * 3})`); }
  if (B.bigG) { const kk = clamp(lt / .28, 0, 1); B.bigG.setAttribute('transform', `translate(${W / 2},${H * .42}) scale(${easeBack(kk) * (1 + .05 * p)})`); }
  if (B.card) { const kk = clamp((lt - (B.bigG ? .35 : 0)) / .3, 0, 1); B.card.setAttribute('transform', `translate(${W / 2},${B.bigG ? H * .62 : H * .25}) scale(${easeBack(kk)}) rotate(${-3 + Math.sin(lt * 2) * 1})`); }
  if (B.tag) B.tag.setAttribute('transform', `translate(${PORTRAIT ? 60 : 50},${PORTRAIT ? (t < TITLE_END ? 520 : 150) : 60})`);

  // titre : uniquement au début
  titleG.setAttribute('opacity', SPEC.hide_title ? 0 : clamp((TITLE_END - t) / .3, 0, 1));
  // sous-titres en petites phrases
  const wi = WORDS.findIndex(w => t >= w.s && t < w.e);
  if (wi !== lastSub) { buildSub(WORDS[wi]); lastSub = wi; }
  if (wi >= 0) {
    const ph = WORDS[wi], pop = 1 + .12 * Math.max(0, 1 - (t - ph.s) / .12);
    const yBase = B.bigG || B.card && !F ? H * .8 : (fr === 'closeup' || fr === 'extreme' ? H * .82 : H * (PORTRAIT ? .72 : .86));
    subG.setAttribute('transform', `translate(${W / 2},${yBase - (subG._n - 1) * subG._fs * .5}) scale(${pop})`);
  }
};
window.render(0);
window.ENGINE_READY = true;
