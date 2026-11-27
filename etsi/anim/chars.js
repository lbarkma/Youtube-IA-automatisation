/* ------------------------------------------------------------------ personnages (vue 3/4 profil, style Nexor) */
// Repère d'un personnage : origine au sol sous ses pieds ; +x = vers où il regarde ; y vers le bas.
// Le groupe « inner » a son origine aux hanches (HIP au-dessus du sol).
const HIP = 238, NECK = 262, ARM = [94, 92], LEG = [122, 118];
const ROLES = {
  hero: { body: '#1f9a92', type: 'hood' },
  friend: { body: '#e9b130', type: 'person', hair: ['cap'], cap: '#d93b30' },
  mom: { body: '#c75a82', type: 'person', hair: ['bun'], dress: true },
  dad: { body: '#3e64a8', type: 'person', hair: ['short'], beard: true },
  sister: { body: '#8d6bd0', type: 'person', hair: ['pigtails'], kid: true, dress: true },
  brother: { body: '#ef8a2a', type: 'person', hair: ['short'], kid: true },
  girl: { body: '#d9463d', type: 'person', hair: ['ponytail'] },
  boy: { body: '#4a78e0', type: 'person', hair: ['short'] },
  grandma: { body: '#8e5bb0', type: 'person', hair: ['bun', 'grey'], glasses: true, dress: true },
  grandpa: { body: '#7c8a63', type: 'person', hair: ['grey'], glasses: true },
  teacher: { body: '#3a8f5c', type: 'person', hair: ['short'], glasses: true },
  boss: { body: '#2c3142', type: 'person', hair: ['short'], tie: true },
  doctor: { body: '#f2f4f5', type: 'person', hair: ['short'], glasses: true, coat: true },
  scientist: { body: '#f2f4f5', type: 'person', hair: ['spiky'], glasses: true, coat: true },
  police: { body: '#25386b', type: 'person', hair: ['policecap'] },
  baby: { body: '#f6c3d2', type: 'person', hair: [], kid: true, baby: true },
  alien: { body: '#6fd17c', type: 'person', hair: ['antenna'], head: '#3a9e4f' },
  robot: { body: '#9aa5b1', type: 'person', hair: ['antenna'], head: '#4b5563', robot: true },
  stranger: { body: '#2b2438', type: 'hood', danger: true },
  crowd: { body: '#888', type: 'person', hair: ['short'] },
};
const CROWD = ['#c9705a', '#5a8fc9', '#8fb45a', '#b45a9c', '#d6a33a', '#5ab4a5', '#7a6ad6'];

function ik(sx, sy, tx, ty, a, b, prefer) {
  let dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy) || 1;
  const dd = clamp(d, Math.abs(a - b) + 1, a + b - 0.5);
  const phi = Math.atan2(dy, dx), al = Math.acos(clamp((a * a + dd * dd - b * b) / (2 * a * dd), -1, 1));
  const e1 = [sx + a * Math.cos(phi + al), sy + a * Math.sin(phi + al)], e2 = [sx + a * Math.cos(phi - al), sy + a * Math.sin(phi - al)];
  const E = prefer(e1, e2) ? e1 : e2;
  const hx = sx + dx / d * dd, hy = sy + dy / d * dd;
  return [E, [hx, hy]];
}
const elbowDown = (a, b) => a[1] + a[0] * -0.25 >= b[1] + b[0] * -0.25;   // coude vers le bas et l'arrière
const kneeFwd = (a, b) => a[0] >= b[0];

function makeChar(spec, idx, shotSeed) {
  const role = ROLES[spec.role] || ROLES.crowd;
  const body = spec.color || (spec.role === 'crowd' ? CROWD[(idx + shotSeed) % CROWD.length] : role.body);
  const kid = role.kid, baby = role.baby;
  const g = el('g', {});
  const inner = el('g', {}, g);
  const L = {};
  const limb = (w) => { const lg = el('g', {}, inner); const p = el('path', { d: '', stroke: INK, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', fill: 'none' }, lg); return { g: lg, p }; };
  L.armB = limb(19); L.armB.hand = el('circle', { r: 15, fill: INK }, L.armB.g);
  L.legB = limb(21); L.legB.foot = el('ellipse', { rx: 30, ry: 15, fill: INK }, L.legB.g);
  L.bodyG = el('g', {}, inner);
  const B = L.bodyG;
  if (role.type === 'hood') {
    el('path', { d: 'M-70 -230 Q-92 -110 -78 10 Q0 34 78 10 Q92 -110 70 -230 Q0 -262 -70 -230Z', fill: body }, B);
    el('path', { d: 'M-60 -60 L64 -60', stroke: '#000', 'stroke-opacity': .12, 'stroke-width': 8 }, B);
    el('path', { d: 'M40 -200 Q56 -150 40 -100', stroke: '#000', 'stroke-opacity': .12, 'stroke-width': 6, fill: 'none' }, B);
  } else {
    if (role.coat) el('path', { d: 'M-74 -246 Q-92 -80 -80 60 L84 60 Q96 -80 78 -246 Q0 -270 -74 -246Z', fill: '#fff', stroke: '#c9ced3', 'stroke-width': 4 }, B);
    if (role.dress) el('path', { d: 'M-62 -246 Q-70 -120 -96 40 Q0 58 100 40 Q74 -120 64 -246 Q0 -268 -62 -246Z', fill: body }, B);
    else el('path', { d: 'M-62 -246 Q-76 -100 -66 12 Q0 26 68 12 Q78 -100 64 -246 Q0 -268 -62 -246Z', fill: role.coat ? '#7ab8d9' : body }, B);
    if (role.tie) el('path', { d: 'M44 -244 L34 -200 L48 -110 L60 -200Z', fill: '#d9463d' }, B);
    if (role.robot) { el('rect', { x: -30, y: -200, width: 70, height: 50, rx: 8, fill: '#5ad1f2' }, B); el('circle', { cx: 20, cy: -110, r: 10, fill: '#e84a4a' }, B); }
  }
  L.legF = limb(21); L.legF.foot = el('ellipse', { rx: 30, ry: 15, fill: INK }, L.legF.g);
  // tête
  const head = el('g', {}, inner); L.head = head;
  const hc = role.head || '#0c0c10';
  const hair = (spec.hair || role.hair || []);
  const grey = hair.includes('grey');
  if (role.type === 'hood') el('circle', { cx: -14, cy: -96, r: 126, fill: body }, head);
  if (hair.includes('ponytail')) el('path', { d: 'M-80 -120 Q-190 -110 -170 40 Q-150 -40 -70 -60Z', fill: INK }, head);
  if (hair.includes('pigtails')) { el('circle', { cx: -96, cy: -150, r: 36, fill: INK }, head); el('circle', { cx: -40, cy: -200, r: 30, fill: INK }, head); }
  if (hair.includes('bun')) el('circle', { cx: -54, cy: -194, r: 42, fill: grey ? '#d8d8dc' : INK }, head);
  el('circle', { cx: 10, cy: -100, r: 98, fill: hc }, head);
  if (role.type === 'hood') el('path', { d: 'M-60 -186 Q10 -214 92 -150', stroke: body, 'stroke-width': 26, fill: 'none', 'stroke-linecap': 'round' }, head);
  if (grey) el('path', { d: 'M-86 -60 Q-104 -170 4 -198 Q90 -204 104 -140 Q40 -170 -20 -150 Q-60 -130 -86 -60Z', fill: '#d8d8dc' }, head);
  if (hair.includes('short')) el('path', { d: 'M-84 -80 Q-92 -186 14 -198 Q96 -198 108 -136 Q50 -176 -10 -160 Q-56 -146 -84 -80Z', fill: '#2a1d14' }, head);
  if (hair.includes('spiky')) el('path', { d: 'M-80 -120 L-120 -200 L-50 -170 L-30 -240 L20 -184 L70 -236 L80 -170 L140 -190 L96 -130Z', fill: '#eee' }, head);
  if (hair.includes('cap')) { el('path', { d: 'M-88 -120 Q-80 -214 14 -212 Q102 -206 108 -126Z', fill: role.cap || '#d93b30' }, head); el('path', { d: 'M60 -138 Q150 -150 176 -122 Q120 -112 60 -118Z', fill: role.cap || '#d93b30' }, head); }
  if (hair.includes('policecap')) { el('path', { d: 'M-90 -140 L-70 -226 L100 -226 L110 -140Z', fill: '#1d2a50' }, head); el('path', { d: 'M40 -140 L150 -128 L110 -116 L40 -122Z', fill: INK }, head); el('circle', { cx: 20, cy: -186, r: 14, fill: '#ffd23f' }, head); }
  if (hair.includes('antenna')) { el('path', { d: 'M-20 -190 L-50 -270 M40 -190 L70 -270', stroke: hc, 'stroke-width': 10 }, head); el('circle', { cx: -50, cy: -274, r: 14, fill: '#ffd23f' }, head); el('circle', { cx: 70, cy: -274, r: 14, fill: '#ffd23f' }, head); }
  L.eyes = []; L.pupils = []; L.lids = [];
  [[38, -112, 26], [84, -108, 22]].forEach(([x, y, r], k) => {
    const eg = el('g', {}, head);
    el('ellipse', { rx: r, ry: r * 1.08, fill: '#fff' }, eg);
    const p = el('circle', { r: r * .46, fill: '#0c0c10' }, eg);
    const lid = el('path', { d: '', fill: hc }, eg);
    L.eyes.push({ g: eg, x, y, r }); L.pupils.push(p); L.lids.push(lid);
  });
  L.happy = el('path', { d: 'M18 -108 Q38 -136 58 -108 M68 -106 Q84 -128 100 -106', stroke: '#fff', 'stroke-width': 8, fill: 'none', 'stroke-linecap': 'round', opacity: 0 }, head);
  if (role.glasses) { el('circle', { cx: 38, cy: -112, r: 36, fill: 'none', stroke: '#e9e9ee', 'stroke-width': 7 }, head); el('circle', { cx: 88, cy: -108, r: 30, fill: 'none', stroke: '#e9e9ee', 'stroke-width': 7 }, head); el('path', { d: 'M2 -114 L-60 -120', stroke: '#e9e9ee', 'stroke-width': 6 }, head); }
  L.brows = el('path', { d: '', stroke: '#fff', 'stroke-width': 7, 'stroke-linecap': 'round', fill: 'none' }, head);
  L.mouth = el('path', { d: '', stroke: '#fff', 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, head);
  if (role.beard) el('path', { d: 'M-20 -40 Q30 30 104 -50 Q60 -20 30 -30 Q0 -26 -20 -40Z', fill: '#3a2a1a' }, head);
  L.tears = el('g', { opacity: 0 }, head); el('path', { d: 'M40 -84 q-8 34 0 50 q8 -16 0 -50', fill: '#6fd0ff' }, L.tears); el('path', { d: 'M86 -80 q-8 34 0 50 q8 -16 0 -50', fill: '#6fd0ff' }, L.tears);
  L.blush = el('g', { opacity: 0 }, head); el('ellipse', { cx: 30, cy: -62, rx: 20, ry: 10, fill: '#ff6b8a' }, L.blush); el('ellipse', { cx: 98, cy: -60, rx: 14, ry: 9, fill: '#ff6b8a' }, L.blush);
  L.sweat = el('path', { d: 'M-20 -196 q-14 26 0 36 q14 -10 0 -36', fill: '#7fd4ff', opacity: 0 }, head);
  L.armF = limb(19); L.armF.hand = el('circle', { r: 15, fill: INK }, L.armF.g);
  L.held = el('g', {}, inner);
  if (spec.holding) drawThing(L.held, spec.holding, 0.42);
  const scale = (kid ? (baby ? 0.52 : 0.74) : 1) * (spec.scale || 1);
  const danger = role.danger || spec.danger;
  g.setAttribute('filter', danger ? 'url(#glowred)' : 'url(#glow)');
  return { g, inner, L, spec, scale, kid, role };
}

/* Poses : chaque action a plusieurs variantes (choisies par le « seed » du personnage dans le plan). */
const STAND = () => ({ dx: 0, dy: 0, rot: 0, head: 0, hF: [28, -58], hB: [-22, -60], fF: [16, HIP - 4], fB: [-16, HIP - 4], eyes: 'open', es: 1, mouth: 'smile', brows: '', look: [6, 0], tears: 0, blush: 0, sweat: 0, squash: 1, walk: 0, holdUp: false });
function walkLegs(P, ph, stride, lift) {
  P.fF = [stride * Math.sin(ph), HIP - 4 - lift * Math.max(0, Math.cos(ph))];
  P.fB = [-stride * Math.sin(ph), HIP - 4 - lift * Math.max(0, -Math.cos(ph))];
  P.hF = [-stride * .7 * Math.sin(ph) + 10, -64]; P.hB = [stride * .7 * Math.sin(ph) - 10, -64];
  P.dy -= Math.abs(Math.sin(ph * 2)) * lift * .15;
}
function pose(action, lt, v, seed) {
  const P = STAND(), s = Math.sin, c = Math.cos, ph = seed * 1.37;
  const br = s(lt * 2.6 + ph);
  P.dy = br * 2.5; P.hF[0] += br * 4; P.hB[0] -= br * 3; P.head = s(lt * 1.3 + ph) * 3;
  P.look = [6 + s(lt * .7 + ph) * 3, s(lt * .9 + ph) * 2];
  switch (action) {
    case 'idle': default:
      if (v === 1) { P.hF = [20, -20]; P.hB = [-12, -22]; P.head += s(lt * 2) * 3; }                        // mains dans les poches
      else if (v === 2) { P.hF = [44, -150]; P.hB = [36, -138]; P.fF[0] += 10; }                           // bras croisés
      else if (v === 3) { P.head = s(lt * 1.6) * 14; P.look = [s(lt * 1.6) * 12, 0]; }                    // regarde autour
      break;
    case 'walk': case 'run': {
      const run = action === 'run', f = run ? 15 : 8.5;
      walkLegs(P, lt * f + ph, run ? 82 : 52, run ? 70 : 38);
      P.rot = run ? 12 : 3; if (run) { P.hF = [60 * s(lt * f + ph) + 40, -150 + 40 * c(lt * f)]; P.hB = [-60 * s(lt * f + ph), -110]; P.mouth = 'open'; P.eyes = v ? 'wide' : 'open'; }
      P.walk = run ? 1 : .42; break;
    }
    case 'sneak': walkLegs(P, lt * 5 + ph, 40, 50); P.dy += 40; P.rot = 14; P.hF = [70, -160]; P.hB = [40, -170]; P.walk = .2; P.look = [10, 0]; P.mouth = 'flat'; break;
    case 'talk': case 'sit_talk': {
      if (v === 1) { P.hF = [112, -190 + 50 * s(lt * 7 + ph)]; }
      else if (v === 2) { P.hF = [100, -130 + 14 * s(lt * 5)]; P.hB = [64, -124 + 14 * s(lt * 5 + 1)]; }
      else { P.hF = [104 + 20 * s(lt * 4), -170 + 40 * s(lt * 5 + ph)]; P.hB = [72, -120 + 30 * c(lt * 4)]; }
      P.mouth = s(lt * 17 + ph) > -.2 ? 'open' : 'smile'; P.head += s(lt * 4) * 4;
      if (action === 'sit_talk') sitDown(P);
      break;
    }
    case 'wave': P.hF = [70 + 34 * s(lt * 11), -440]; P.mouth = 'big'; P.eyes = 'happy'; break;
    case 'point': P.hF = [206, -262]; P.hB = v ? [-10, -40] : [30, -60]; P.mouth = 'open'; P.look = [12, -2]; P.head = -4; break;
    case 'jump': case 'celebrate': {
      if (v === 1 && action === 'celebrate') { P.hF = [40, -470 + 40 * Math.abs(s(lt * 9))]; P.mouth = 'big'; P.eyes = 'happy'; P.dy -= Math.abs(s(lt * 4.5)) * 40; break; }
      const j = Math.abs(s(lt * 5.5)); P.dy = -j * 150; P.hF = [60, -470]; P.hB = [-40, -460]; P.fF = [30, HIP - 40 * j]; P.fB = [-26, HIP - 50 * j]; P.mouth = 'big'; P.eyes = 'happy'; P.squash = 1 + (1 - j) * .03; break;
    }
    case 'cheer': P.hF = [50 + 20 * s(lt * 9), -480]; P.hB = [-40 - 20 * s(lt * 9), -470]; P.mouth = 'big'; P.eyes = 'happy'; P.dy -= Math.abs(s(lt * 9)) * 18; break;
    case 'shock': case 'surprised': {
      const k = easeOut(clamp(lt / .18, 0, 1));
      P.eyes = 'wide'; P.mouth = 'o'; P.brows = 'up';
      if (v === 1) { P.hF = [92, -336]; P.hB = [-30, -336]; }
      else if (v === 2) { P.rot = -14 * k; P.dx = -30 * k; P.hF = [140, -210]; P.hB = [110, -180]; }
      else { P.hF = [70, -470 * k + -60 * (1 - k)]; P.hB = [-50, -460 * k - 60 * (1 - k)]; P.dy = -30 * k; }
      P.dx += s(lt * 55) * 4 * k; break;
    }
    case 'scared': {
      P.eyes = 'wide'; P.mouth = 'wobble'; P.brows = 'worried'; P.dx = s(lt * 60) * 5;
      if (v === 1) { P.dy += 56; P.fF = [44, HIP - 60]; P.fB = [-30, HIP - 60]; P.hF = [40, -470]; P.hB = [10, -460]; P.rot = 8; }
      else if (v === 2) { walkLegs(P, -lt * 6, 40, 26); P.walk = -.25; P.hF = [120, -230]; P.hB = [100, -210]; P.rot = -8; }
      else { P.hF = [96, -330]; P.hB = [74, -300]; }
      P.sweat = 1; break;
    }
    case 'laugh': {
      P.mouth = 'big'; P.eyes = 'happy'; P.blush = .8;
      if (v === 1) { P.rot = 22; P.hF = [96, 60 + 20 * Math.abs(s(lt * 10))]; P.hB = [50, -100]; P.dy += 20; }
      else if (v === 2) { P.hF = [200, -250]; P.hB = [40, -90]; P.rot = -6 + s(lt * 12) * 3; }
      else { P.rot = -10 + s(lt * 12) * 4; P.hF = [70, -96]; P.hB = [40, -110]; P.dy -= Math.abs(s(lt * 12)) * 14; }
      break;
    }
    case 'sad': case 'cry': {
      P.head = 18; P.mouth = 'sad'; P.brows = 'worried'; P.look = [4, 8]; P.hF = [16, -40]; P.hB = [-10, -40]; P.dy += 6;
      if (action === 'cry') { P.tears = 1; P.dy += s(lt * 14) * 3; if (v) P.hF = [76, -372]; }
      else if (v === 1) { P.hF = [84, -330]; P.hB = [60, -320]; }
      else if (v === 2) { P.fF = [40 + 20 * s(lt * 3), HIP - 10]; }
      break;
    }
    case 'think': {
      P.mouth = 'flat'; P.brows = 'think'; P.look = [4, -8];
      if (v === 1) { P.hF = [36, -428]; P.head = -8; }
      else if (v === 2) { P.hF = [10 + 12 * s(lt * 14), -478]; P.look = [0, -10]; P.mouth = 'wobble'; }
      else { P.hF = [72, -296]; P.hB = [46, -170]; P.head = -6 + s(lt * 1.5) * 3; }
      break;
    }
    case 'angry': {
      P.brows = 'angry'; P.mouth = 'angry'; P.eyes = 'angry';
      if (v === 1) { P.hF = [96 + 10 * s(lt * 20), -380]; P.hB = [-10, -70]; }
      else if (v === 2) { P.hF = [44, -150]; P.hB = [36, -138]; P.fF = [40 + 8 * Math.abs(s(lt * 10)), HIP - 10 * Math.abs(s(lt * 10))]; }
      else { P.hF = [40, -70]; P.hB = [-30, -66]; P.dx = s(lt * 50) * 3; }
      break;
    }
    case 'love': P.mouth = 'big'; P.eyes = 'happy'; P.blush = 1; P.head = s(lt * 3) * 9; P.hF = v ? [86, -330] : [84, -196]; P.hB = v ? [60, -330] : [70, -186]; break;
    case 'sit': sitDown(P); P.hF = v === 1 ? [80, -170] : [92, -26]; P.hB = [70, -30]; if (v === 2) { P.hF = [70, -296]; P.look = [4, -6]; } break;
    case 'sleep': case 'lie': P.lie = 1; P.eyes = action === 'sleep' ? 'closed' : 'open'; P.mouth = 'flat'; P.dy = s(lt * 2) * 3; P.hF = [60, -40]; break;
    case 'fly': P.rot = 72 + s(lt * 6) * 4; P.dy = -260 + s(lt * 4) * 22; P.hF = [80, -470]; P.hB = [60, -460]; P.fF = [-30 + s(lt * 20) * 20, HIP]; P.fB = [-60, HIP - 20]; P.eyes = 'wide'; P.mouth = 'big'; break;
    case 'fall': P.rot = lt * 380; P.dy = -180 + s(lt * 5) * 40; P.hF = [120 + s(lt * 20) * 40, -360]; P.hB = [-120, -330 + s(lt * 18) * 40]; P.fF = [80, HIP - 50]; P.fB = [-70, HIP - 30]; P.eyes = 'wide'; P.mouth = 'o'; break;
    case 'float': P.dy = -220 + s(lt * 2) * 30; P.rot = s(lt * 1.2) * 18; P.hF = [110 + 20 * s(lt * 2), -200]; P.hB = [-90, -210]; P.fF = [30, HIP - 30]; P.fB = [-30, HIP - 20]; P.eyes = 'wide'; P.mouth = 'o'; break;
    case 'dance': { const k = s(lt * 7 + ph); P.dx = k * 22; P.rot = k * 6; P.hF = v ? [60, k > 0 ? -470 : -60] : [90 + 30 * k, -300 - 120 * k]; P.hB = [-40 - 30 * k, -300 + 120 * k]; P.fF = [24 + 20 * k, HIP - 20 * Math.max(0, k)]; P.mouth = 'big'; P.eyes = 'happy'; P.dy -= Math.abs(k) * 12; break; }
    case 'eat': case 'drink': { const k = (s(lt * 6) + 1) / 2; P.hF = [lerp(100, 82, k), lerp(-190, -318, k)]; P.mouth = k > .7 ? 'o' : 'smile'; P.blush = .5; P.holdUp = true; break; }
    case 'phone': P.hF = [128, -322]; P.head = 8; P.look = [10, 6]; P.mouth = 'flat'; P.holdUp = true; if (v === 1) { P.hF = [62, -340]; P.mouth = s(lt * 15) > 0 ? 'open' : 'smile'; } break;
    case 'read': P.hF = [120, -230]; P.hB = [100, -224]; P.head = 12; P.look = [10, 8]; P.mouth = 'flat'; P.holdUp = true; break;
    case 'write': case 'type': case 'play': sitDown(P); P.hF = [140 + 10 * s(lt * (action === 'type' ? 24 : 10)), -110]; P.hB = [120, -112 + 6 * s(lt * 20)]; P.head = 12; P.look = [10, 8]; P.mouth = action === 'play' ? 'big' : 'flat'; if (action === 'play') { P.hF = [118, -170 + 6 * s(lt * 20)]; P.hB = [100, -168]; P.eyes = 'wide'; P.holdUp = true; } break;
    case 'tired': P.head = 18; P.eyes = 'half'; P.mouth = 'flat'; P.dy += 10 + s(lt * 1.5) * 4; P.hF = [10, -30]; P.hB = [-6, -30]; P.rot = 6; break;
    case 'strong': P.hF = [80, -360 + 10 * s(lt * 8)]; P.hB = [-60, -350]; P.mouth = 'big'; P.brows = 'angry'; P.squash = 1.03; break;
    case 'facepalm': P.hF = [78, -350]; P.head = 16; P.eyes = 'closed'; P.mouth = 'flat'; break;
    case 'shrug': P.hF = [96, -150]; P.hB = [-70, -150]; P.head = 10 * s(lt * 2); P.mouth = 'flat'; P.brows = 'up'; P.dy -= 6; break;
    case 'clap': { const k = Math.abs(s(lt * 11)); P.hF = [140 - 30 * k, -210]; P.hB = [100 + 20 * k, -210]; P.mouth = 'big'; P.eyes = 'happy'; break; }
    case 'hug': P.hF = [170, -200]; P.hB = [150, -210]; P.eyes = 'happy'; P.mouth = 'smile'; P.rot = 6; P.blush = .7; break;
    case 'push': P.hF = [220, -230]; P.hB = [210, -210]; P.rot = 16; P.fB = [-70, HIP - 4]; P.brows = 'angry'; P.mouth = 'angry'; break;
    case 'look_around': P.head = s(lt * 2.2) * 18; P.look = [s(lt * 2.2) * 14, 0]; P.mouth = 'flat'; P.brows = 'worried'; break;
    case 'bow': P.rot = 30; P.hF = [30, -40]; P.eyes = 'closed'; break;
    case 'shrink': { const k = clamp(lt / 1.2, 0, 1); P.squash = 1 - .55 * k; P.eyes = 'wide'; P.mouth = 'o'; break; }
    case 'grow': { const k = clamp(lt / 1.2, 0, 1); P.squash = 1 + .55 * k; P.eyes = 'wide'; P.mouth = 'big'; break; }
  }
  return P;
}
function sitDown(P) { P.sit = 1; P.dy += 118; P.fF = [104, HIP - 118 - 4]; P.fB = [84, HIP - 118 - 4]; }

function mouthPath(kind) {
  switch (kind) {
    case 'open': return ['M48 -58 Q64 -66 80 -58 Q66 -34 48 -58Z', '#fff'];
    case 'big': return ['M40 -62 Q66 -64 92 -60 Q82 -20 60 -22 Q44 -26 40 -62Z', '#fff'];
    case 'o': return ['M54 -48 a12 15 0 1 0 24 0 a12 15 0 1 0 -24 0', '#fff'];
    case 'sad': return ['M46 -40 Q64 -58 84 -42', 'none'];
    case 'flat': return ['M48 -50 L82 -50', 'none'];
    case 'angry': return ['M46 -42 Q64 -56 84 -44', 'none'];
    case 'wobble': return ['M42 -48 q6 -8 11 0 t11 0 t11 0 t11 0', 'none'];
    default: return ['M46 -58 Q64 -42 84 -58', 'none'];
  }
}
function browsPath(kind) {
  switch (kind) {
    case 'up': return 'M12 -160 Q38 -176 60 -160 M68 -156 Q86 -170 104 -154';
    case 'worried': return 'M14 -150 L56 -164 M70 -162 L104 -148';
    case 'angry': return 'M14 -164 L58 -142 M68 -142 L106 -162';
    case 'think': return 'M14 -150 L56 -150 M70 -164 Q88 -172 104 -158';
    default: return '';
  }
}

/* Dessine un personnage pour la pose P (coordonnées « vers l'avant » = +x). */
function drawChar(ch, P, t, i) {
  const L = ch.L;
  const sF = [10, -236], sB = [-8, -236], hipF = [8, -2], hipB = [-8, -2];
  const legs = (leg, hip, f) => { const [K, Fo] = ik(hip[0], hip[1], f[0], f[1], LEG[0], LEG[1], kneeFwd); leg.p.setAttribute('d', `M${hip[0]} ${hip[1]} L${K[0]} ${K[1]} L${Fo[0]} ${Fo[1]}`); leg.foot.setAttribute('cx', Fo[0] + 12); leg.foot.setAttribute('cy', Fo[1] + 6); };
  const arms = (arm, sh, h) => { const [E, Ha] = ik(sh[0], sh[1], h[0], h[1], ARM[0], ARM[1], elbowDown); arm.p.setAttribute('d', `M${sh[0]} ${sh[1]} L${E[0]} ${E[1]} L${Ha[0]} ${Ha[1]}`); arm.hand.setAttribute('cx', Ha[0]); arm.hand.setAttribute('cy', Ha[1]); return Ha; };
  legs(L.legB, hipB, P.fB); legs(L.legF, hipF, P.fF);
  arms(L.armB, sB, P.hB); const hand = arms(L.armF, sF, P.hF);
  L.held.setAttribute('transform', `translate(${hand[0] + 6},${hand[1] - (P.holdUp ? 26 : -10)})`);
  L.head.setAttribute('transform', `translate(0,${-NECK}) rotate(${P.head})`);
  const blink = ((t + i * 1.13) % 3.4) < .1;
  L.eyes.forEach((e, k) => {
    let sx = 1, sy = 1; const kind = P.eyes;
    if (kind === 'wide') { sx = sy = 1.3; } if (kind === 'half') sy = .45; if (kind === 'angry') sy = .78;
    if (blink && kind !== 'closed' && kind !== 'happy') sy = .1;
    const hide = kind === 'closed' || kind === 'happy';
    e.g.setAttribute('transform', `translate(${e.x},${e.y}) scale(${sx},${sy})`); e.g.setAttribute('opacity', hide ? 0 : 1);
    L.pupils[k].setAttribute('cx', clamp(P.look[0], -12, 12)); L.pupils[k].setAttribute('cy', clamp(P.look[1], -12, 12));
    L.pupils[k].setAttribute('r', e.r * (kind === 'wide' ? .36 : .46));
    L.lids[k].setAttribute('d', kind === 'angry' ? `M${-e.r - 4} ${-e.r - 6} L${e.r + 4} ${-e.r * .1} L${e.r + 4} ${-e.r - 6}Z` : kind === 'sad' ? `M${-e.r - 4} ${-e.r * .1} L${e.r + 4} ${-e.r - 6} L${-e.r - 4} ${-e.r - 6}Z` : '');
  });
  L.happy.setAttribute('opacity', P.eyes === 'happy' ? 1 : 0);
  L.happy.setAttribute('d', P.eyes === 'closed' ? 'M18 -106 Q38 -94 58 -106 M68 -104 Q84 -94 100 -104' : 'M18 -108 Q38 -136 58 -108 M68 -106 Q84 -128 100 -106');
  if (P.eyes === 'closed') L.happy.setAttribute('opacity', 1);
  const [md, mf] = mouthPath(P.mouth); L.mouth.setAttribute('d', md); L.mouth.setAttribute('fill', mf);
  L.brows.setAttribute('d', browsPath(P.brows));
  L.tears.setAttribute('opacity', P.tears); L.tears.setAttribute('transform', `translate(0,${(t * 90) % 40})`);
  L.blush.setAttribute('opacity', P.blush);
  L.sweat.setAttribute('opacity', P.sweat ? .9 : 0); L.sweat.setAttribute('transform', `translate(0,${(t * 50) % 30})`);
}
