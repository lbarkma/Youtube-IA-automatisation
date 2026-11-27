/* ------------------------------------------------------------------ objets dessinés (style plat, même échelle que les personnages)
   Chaque objet est dessiné avec le bas au point (0,0), centré en x. Hauteur ≈ taille réelle (personnage ≈ 600). */
const O = { stroke: INK, 'stroke-width': 6, 'stroke-linejoin': 'round' };
const f = (fill, extra = {}) => Object.assign({ fill }, O, extra);
function R(g, x, y, w, h, fill, rx = 8, extra) { return el('rect', Object.assign({ x, y, width: w, height: h, rx }, f(fill), extra || {}), g); }
function C(g, cx, cy, r, fill, extra) { return el('circle', Object.assign({ cx, cy, r }, f(fill), extra || {}), g); }
function Pth(g, d, fill, extra) { return el('path', Object.assign({ d }, f(fill), extra || {}), g); }
function T(g, x, y, s, size, fill = INK, extra = {}) { return txt(g, x, y, s, size, fill, Object.assign({ 'dominant-baseline': 'middle' }, extra)); }

const ITEMS = {
  console(g) { Pth(g, 'M-110 -20 Q-140 -20 -130 -60 Q-118 -110 -70 -110 L70 -110 Q118 -110 130 -60 Q140 -20 110 -20 Q86 -20 70 -46 L-70 -46 Q-86 -20 -110 -20Z', '#3b3f4e'); R(g, -88, -84, 34, 12, '#cfd3da', 3); R(g, -77, -96, 12, 36, '#cfd3da', 3); C(g, 72, -90, 9, '#e84a4a'); C(g, 92, -72, 9, '#3fb6e8'); C(g, 52, -72, 9, '#ffd23f'); C(g, 72, -56, 9, '#5ad17c'); },
  console_broken(g) { ITEMS.console(g); el('path', { d: 'M-30 -110 L-10 -80 L-24 -64 L4 -46', stroke: '#fff', 'stroke-width': 5, fill: 'none' }, g); },
  tv(g) { R(g, -190, -300, 380, 240, '#2b2f3a', 14); R(g, -172, -284, 344, 206, '#4fc3f7', 4); el('path', { d: 'M-172 -150 L-100 -200 L-40 -150 L40 -230 L172 -120 L172 -78 L-172 -78Z', fill: '#3fa76b' }, g); C(g, 110, -240, 22, '#ffd23f', { stroke: 'none' }); R(g, -20, -60, 40, 40, '#2b2f3a', 2); R(g, -90, -24, 180, 24, '#2b2f3a', 6); },
  laptop(g) { Pth(g, 'M-120 -150 L120 -150 L110 -16 L-110 -16Z', '#c7ccd4'); R(g, -104, -138, 208, 112, '#3a7bd5', 4); Pth(g, 'M-140 -16 L140 -16 L150 0 L-150 0Z', '#9aa1ab'); },
  phone(g) { R(g, -38, -150, 76, 150, '#1d1f27', 14); R(g, -30, -140, 60, 120, '#4fc3f7', 6); C(g, 0, -12, 5, '#555', { stroke: 'none' }); },
  phone_cracked(g) { ITEMS.phone(g); el('path', { d: 'M-24 -130 L0 -90 L-14 -70 L18 -40 M0 -90 L24 -110', stroke: '#fff', 'stroke-width': 4, fill: 'none' }, g); },
  desk(g) { R(g, -230, -190, 460, 30, '#b5764a', 6); R(g, -210, -160, 24, 160, '#8a5a3c', 4); R(g, 186, -160, 24, 160, '#8a5a3c', 4); R(g, 60, -160, 130, 110, '#a06a42', 6); el('rect', { x: 110, y: -112, width: 30, height: 8, rx: 4, fill: INK }, g); },
  table(g) { R(g, -220, -200, 440, 28, '#c98d55', 8); R(g, -190, -172, 22, 172, '#8a5a3c', 4); R(g, 168, -172, 22, 172, '#8a5a3c', 4); },
  chair(g) { R(g, -60, -330, 22, 330, '#3b5fa8', 6); R(g, -60, -130, 130, 22, '#3b5fa8', 6); R(g, 48, -110, 20, 110, '#3b5fa8', 6); },
  stool(g) { R(g, -60, -126, 120, 20, '#b5764a', 8); R(g, -50, -108, 16, 108, '#8a5a3c', 4); R(g, 34, -108, 16, 108, '#8a5a3c', 4); },
  bus(g, k) {
    R(g, -560, -470, 1120, 400, '#f2b632', 40); R(g, -560, -190, 1120, 40, '#e3502f', 0);
    for (let i = 0; i < 5; i++) R(g, -480 + i * 190, -420, 160, 150, '#a9dcf2', 12);
    R(g, 470, -420, 70, 300, '#a9dcf2', 10); R(g, -80, -26, 0, 0, '#000');
    T(g, -380, -110, 'BUS 12', 46, INK);
    for (const x of [-360, 340]) { const w = el('g', { transform: `translate(${x},-70)` }, g); C(w, 0, 0, 70, '#2b2b33'); C(w, 0, 0, 30, '#cfd3da'); el('path', { d: 'M-30 0 L30 0 M0 -30 L0 30', stroke: INK, 'stroke-width': 6, class: 'spin' }, w); }
  },
  car(g) {
    Pth(g, 'M-300 -70 L-300 -170 Q-290 -200 -240 -206 L-160 -210 L-90 -300 Q-70 -320 -30 -320 L120 -320 Q160 -318 180 -290 L240 -210 L290 -200 Q320 -190 320 -150 L320 -70Z', '#d94a3d');
    Pth(g, 'M-80 -290 L-40 -290 L-40 -216 L-140 -214Z', '#a9dcf2'); Pth(g, 'M-20 -290 L120 -290 L200 -216 L-20 -216Z', '#a9dcf2');
    for (const x of [-180, 200]) { const w = el('g', { transform: `translate(${x},-70)` }, g); C(w, 0, 0, 66, '#2b2b33'); C(w, 0, 0, 28, '#cfd3da'); el('path', { d: 'M-28 0 L28 0 M0 -28 L0 28', stroke: INK, 'stroke-width': 6, class: 'spin' }, w); }
  },
  bike(g) { for (const x of [-120, 120]) { C(g, x, -90, 86, 'none', { 'stroke-width': 12 }); } el('path', { d: 'M-120 -90 L-30 -200 L90 -200 L120 -90 M-30 -200 L0 -90 L90 -200 M90 -200 L80 -250 L120 -260', stroke: '#e3502f', 'stroke-width': 12, fill: 'none', 'stroke-linejoin': 'round' }, g); },
  cat(g) { Pth(g, 'M-70 0 Q-90 -110 -40 -130 L40 -130 Q90 -110 70 0Z', '#f08a24'); C(g, 0, -170, 62, '#f08a24'); Pth(g, 'M-54 -200 L-58 -258 L-14 -222Z', '#f08a24'); Pth(g, 'M54 -200 L58 -258 L14 -222Z', '#f08a24'); C(g, -22, -178, 11, '#fff', { 'stroke-width': 3 }); C(g, 22, -178, 11, '#fff', { 'stroke-width': 3 }); C(g, -20, -178, 5, INK, { stroke: 'none' }); C(g, 24, -178, 5, INK, { stroke: 'none' }); el('path', { d: 'M70 -20 Q140 -40 120 -120', stroke: '#f08a24', 'stroke-width': 20, fill: 'none', 'stroke-linecap': 'round' }, g); el('path', { d: 'M-6 -150 L6 -150 L0 -142Z', fill: '#ff8aa0' }, g); },
  dog(g) { R(g, -110, -150, 220, 100, '#b98a5a', 50); R(g, -90, -60, 24, 60, '#b98a5a', 10); R(g, 66, -60, 24, 60, '#b98a5a', 10); C(g, 120, -190, 64, '#b98a5a'); Pth(g, 'M80 -230 Q50 -170 80 -140 Q100 -190 100 -230Z', '#7a5a3a'); C(g, 140, -200, 10, INK, { stroke: 'none' }); C(g, 180, -176, 13, INK, { stroke: 'none' }); el('path', { d: 'M-110 -130 Q-160 -170 -150 -210', stroke: '#b98a5a', 'stroke-width': 18, fill: 'none', 'stroke-linecap': 'round' }, g); },
  pizza(g) { Pth(g, 'M-80 -10 L0 -170 L80 -10 Q0 10 -80 -10Z', '#f7c75a'); Pth(g, 'M-80 -10 Q0 10 80 -10 L72 6 Q0 28 -72 6Z', '#d9913a'); for (const [x, y] of [[-20, -60], [20, -40], [0, -110]]) C(g, x, y, 12, '#d9463d', { 'stroke-width': 3 }); },
  burger(g) { Pth(g, 'M-90 -70 Q-90 -150 0 -150 Q90 -150 90 -70Z', '#e0a24a'); R(g, -96, -72, 192, 18, '#5ac06b', 8); R(g, -92, -56, 184, 26, '#7a3f1f', 10); R(g, -90, -32, 180, 32, '#e0a24a', 12); },
  fries(g) { for (let i = -3; i <= 3; i++) R(g, i * 16 - 7, -190 + Math.abs(i) * 12, 14, 120, '#ffd23f', 3, { 'stroke-width': 3 }); Pth(g, 'M-70 -110 L70 -110 L56 0 L-56 0Z', '#e8463a'); },
  bowl(g) { Pth(g, 'M-110 -80 L110 -80 Q100 0 0 0 Q-100 0 -110 -80Z', '#f2f2f2'); el('ellipse', { cx: 0, cy: -80, rx: 104, ry: 18, fill: '#e8b45a', stroke: INK, 'stroke-width': 5 }, g); },
  glass(g) { Pth(g, 'M-34 -150 L34 -150 L28 0 L-28 0Z', '#e9f6fb'); Pth(g, 'M-31 -100 L31 -100 L28 0 L-28 0Z', '#ffad33', { 'stroke-width': 0 }); el('path', { d: 'M-34 -150 L34 -150 L28 0 L-28 0Z', fill: 'none', stroke: INK, 'stroke-width': 6 }, g); },
  cup(g) { Pth(g, 'M-50 -110 L50 -110 L40 0 L-40 0Z', '#f2f2f2'); el('path', { d: 'M48 -90 Q90 -80 46 -36', stroke: INK, 'stroke-width': 10, fill: 'none' }, g); el('path', { d: 'M-16 -130 Q-26 -160 -10 -186 M14 -130 Q4 -160 20 -186', stroke: '#ccc', 'stroke-width': 6, fill: 'none' }, g); },
  cookie(g) { C(g, 0, -60, 60, '#d9a15a'); for (const [x, y] of [[-20, -80], [18, -50], [-10, -36], [24, -90]]) C(g, x, y, 8, '#5a3a1f', { stroke: 'none' }); },
  cake(g) { R(g, -110, -130, 220, 130, '#f7b5c8', 14); Pth(g, 'M-110 -100 Q-80 -70 -55 -100 Q-30 -70 0 -100 Q30 -70 55 -100 Q80 -70 110 -100 L110 -130 L-110 -130Z', '#fff'); for (const x of [-50, 0, 50]) { R(g, x - 6, -190, 12, 60, '#7ad0ff', 3); el('path', { d: `M${x} -196 q-10 -16 0 -30 q10 14 0 30`, fill: '#ffb020' }, g); } },
  apple(g) { Pth(g, 'M0 -110 Q-80 -150 -80 -60 Q-70 10 0 0 Q70 10 80 -60 Q80 -150 0 -110Z', '#e84a4a'); el('path', { d: 'M0 -110 Q6 -140 20 -150', stroke: INK, 'stroke-width': 6, fill: 'none' }, g); Pth(g, 'M6 -126 Q40 -150 50 -126 Q30 -116 6 -126Z', '#5ac06b'); },
  book(g) { R(g, -90, -130, 180, 130, '#3e64a8', 8); R(g, -80, -120, 10, 110, '#fff', 2, { 'stroke-width': 0 }); T(g, 10, -70, '?', 70, '#ffd23f', { stroke: INK, 'stroke-width': 4, 'paint-order': 'stroke' }); },
  paper(g, label) { R(g, -80, -220, 160, 220, '#fff', 4); for (let i = 0; i < 5; i++) el('rect', { x: -60, y: -190 + i * 30, width: 100, height: 8, rx: 4, fill: '#b9c0ca' }, g); if (label) T(g, 0, -40, label, 46, '#e8463a', { 'font-family': 'DejaVu Sans' }); },
  envelope(g) { R(g, -110, -140, 220, 140, '#fff', 6); el('path', { d: 'M-110 -140 L0 -60 L110 -140', stroke: INK, 'stroke-width': 6, fill: 'none' }, g); C(g, 0, -60, 16, '#e84a4a', { 'stroke-width': 3 }); },
  backpack(g) { R(g, -90, -240, 180, 240, '#e3502f', 50); R(g, -60, -130, 120, 90, '#c9432a', 20); el('path', { d: 'M-40 -240 Q0 -290 40 -240', stroke: INK, 'stroke-width': 10, fill: 'none' }, g); },
  clock(g) { C(g, 0, -110, 110, '#fff', { 'stroke-width': 12 }); for (let i = 0; i < 12; i++) el('rect', { x: -4, y: -206, width: 8, height: 20, fill: INK, transform: `rotate(${i * 30} 0 -110)` }, g); el('path', { d: 'M0 -110 L0 -180', stroke: INK, 'stroke-width': 10, 'stroke-linecap': 'round', class: 'hand1' }, g); el('path', { d: 'M0 -110 L50 -110', stroke: '#e84a4a', 'stroke-width': 8, 'stroke-linecap': 'round', class: 'hand2' }, g); },
  alarm_clock(g) { C(g, -70, -190, 30, '#e84a4a'); C(g, 70, -190, 30, '#e84a4a'); C(g, 0, -110, 100, '#e84a4a'); C(g, 0, -110, 76, '#fff'); el('path', { d: 'M0 -110 L0 -166 M0 -110 L40 -110', stroke: INK, 'stroke-width': 8, 'stroke-linecap': 'round' }, g); R(g, -70, -20, 20, 20, INK, 4); R(g, 50, -20, 20, 20, INK, 4); },
  money(g) { for (let i = 0; i < 3; i++) { R(g, -110 + i * 8, -80 - i * 22, 220, 100, '#6cc07a', 8); C(g, i * 8, -30 - i * 22, 26, '#4ea05c', { 'stroke-width': 4 }); } },
  coin(g) { C(g, 0, -60, 60, '#ffd23f'); C(g, 0, -60, 42, 'none', { 'stroke-width': 4 }); T(g, 0, -58, '€', 50, '#c99a1a'); },
  trophy(g) { Pth(g, 'M-80 -260 L80 -260 Q80 -140 0 -120 Q-80 -140 -80 -260Z', '#ffd23f'); el('path', { d: 'M-80 -240 Q-130 -230 -90 -170 M80 -240 Q130 -230 90 -170', stroke: INK, 'stroke-width': 10, fill: 'none' }, g); R(g, -16, -124, 32, 70, '#ffd23f', 2); R(g, -60, -56, 120, 56, '#5a3a1f', 6); },
  gift(g) { R(g, -100, -170, 200, 170, '#e84a4a', 8); R(g, -16, -170, 32, 170, '#ffd23f', 0); R(g, -110, -200, 220, 40, '#e84a4a', 8); el('path', { d: 'M0 -200 Q-60 -270 -50 -210 M0 -200 Q60 -270 50 -210', stroke: '#ffd23f', 'stroke-width': 14, fill: 'none' }, g); },
  crown(g) { Pth(g, 'M-110 0 L-120 -150 L-60 -80 L0 -170 L60 -80 L120 -150 L110 0Z', '#ffd23f'); C(g, 0, -40, 14, '#e84a4a', { 'stroke-width': 3 }); },
  heart(g) { Pth(g, 'M0 0 Q-120 -80 -100 -150 Q-80 -210 0 -160 Q80 -210 100 -150 Q120 -80 0 0Z', '#ff4f7a'); },
  heart_broken(g) { ITEMS.heart(g); el('path', { d: 'M0 -160 L-20 -110 L14 -80 L-10 -30', stroke: INK, 'stroke-width': 8, fill: 'none' }, g); },
  brain(g) { Pth(g, 'M-110 -60 Q-140 -140 -70 -170 Q-40 -220 20 -190 Q90 -220 110 -150 Q150 -100 110 -50 Q90 0 20 -10 Q-40 10 -70 -20 Q-120 -10 -110 -60Z', '#ffa3c0'); el('path', { d: 'M0 -190 Q-20 -120 10 -20 M-80 -120 Q-40 -110 -40 -70 M60 -150 Q50 -110 90 -90', stroke: '#d9708f', 'stroke-width': 7, fill: 'none' }, g); },
  bulb(g) { C(g, 0, -150, 80, '#ffe066'); R(g, -36, -80, 72, 60, '#b0b6bf', 6); el('path', { d: 'M-20 -150 L0 -120 L20 -150', stroke: '#e0a020', 'stroke-width': 6, fill: 'none' }, g); },
  star(g) { Pth(g, 'M0 -200 L28 -130 L100 -126 L44 -80 L62 -8 L0 -48 L-62 -8 L-44 -80 L-100 -126 L-28 -130Z', '#ffd23f'); },
  rocket(g) { Pth(g, 'M0 -320 Q70 -240 60 -80 L-60 -80 Q-70 -240 0 -320Z', '#eef1f5'); C(g, 0, -210, 30, '#3fb6e8'); Pth(g, 'M-60 -140 L-110 -40 L-60 -80Z', '#e84a4a'); Pth(g, 'M60 -140 L110 -40 L60 -80Z', '#e84a4a'); Pth(g, 'M-40 -80 Q0 20 40 -80Z', '#ffb020', { class: 'flame' }); },
  plane(g) { Pth(g, 'M-260 -80 Q-280 -110 -240 -116 L200 -120 Q270 -110 270 -80 Q260 -56 200 -54 L-240 -50 Q-270 -54 -260 -80Z', '#eef1f5'); Pth(g, 'M-40 -110 L60 -230 L100 -230 L60 -110Z', '#3e64a8'); Pth(g, 'M-40 -60 L60 40 L100 40 L60 -60Z', '#3e64a8'); Pth(g, 'M-240 -110 L-260 -190 L-200 -190 L-170 -114Z', '#3e64a8'); },
  house(g) { R(g, -200, -300, 400, 300, '#f2d6a8', 4); Pth(g, 'M-240 -290 L0 -470 L240 -290Z', '#c9432a'); R(g, -40, -150, 80, 150, '#8a5a3c', 4); R(g, -160, -240, 90, 80, '#a9dcf2', 4); R(g, 70, -240, 90, 80, '#a9dcf2', 4); },
  tree(g) { R(g, -24, -260, 48, 260, '#8a5a3c', 6); C(g, 0, -330, 130, '#4fae5f'); C(g, -90, -260, 90, '#4fae5f'); C(g, 90, -260, 90, '#4fae5f'); },
  sun(g) { for (let i = 0; i < 12; i++) el('rect', { x: -8, y: -260, width: 16, height: 40, rx: 8, fill: '#ffb020', transform: `rotate(${i * 30} 0 -130)` }, g); C(g, 0, -130, 90, '#ffd23f'); },
  moon(g) { Pth(g, 'M30 -240 Q-80 -200 -60 -90 Q-20 -10 70 -30 Q-30 -60 -20 -150 Q-10 -220 30 -240Z', '#ffe9a8'); },
  earth(g) { C(g, 0, -150, 150, '#3a7bd5'); Pth(g, 'M-90 -230 Q-30 -260 10 -220 Q30 -170 -40 -150 Q-110 -150 -90 -230Z M30 -120 Q100 -150 120 -100 Q110 -30 40 -40 Q0 -70 30 -120Z', '#5ac06b', { 'stroke-width': 4 }); },
  planet(g) { el('ellipse', { cx: 0, cy: -150, rx: 220, ry: 40, fill: 'none', stroke: '#e0b070', 'stroke-width': 18 }, g); C(g, 0, -150, 120, '#e8a05a'); el('path', { d: 'M-220 -150 Q0 -100 220 -150', stroke: '#e0b070', 'stroke-width': 18, fill: 'none' }, g); },
  cloud(g) { Pth(g, 'M-150 0 Q-200 0 -190 -50 Q-180 -100 -120 -90 Q-100 -160 -20 -150 Q50 -200 100 -130 Q170 -140 180 -80 Q220 -30 160 0Z', '#fff'); },
  ball(g) { C(g, 0, -70, 70, '#fff'); Pth(g, 'M0 -100 L28 -80 L18 -48 L-18 -48 L-28 -80Z', INK); },
  guitar(g) { Pth(g, 'M0 -120 Q-90 -140 -80 -70 Q-90 0 0 0 Q90 0 80 -70 Q90 -140 0 -120Z', '#d9813a'); C(g, 0, -70, 22, INK); R(g, -10, -340, 20, 230, '#5a3a1f', 4); },
  umbrella(g) { Pth(g, 'M-200 -300 Q0 -470 200 -300 Q150 -330 100 -300 Q50 -330 0 -300 Q-50 -330 -100 -300 Q-150 -330 -200 -300Z', '#e84a4a'); el('path', { d: 'M0 -390 L0 -30 Q0 0 -30 0', stroke: INK, 'stroke-width': 10, fill: 'none' }, g); },
  trash(g) { Pth(g, 'M-80 -200 L80 -200 L66 0 L-66 0Z', '#7a8a96'); R(g, -96, -224, 192, 26, '#5f6e79', 6); },
  door(g) { R(g, -110, -440, 220, 440, '#8a5a3c', 6); C(g, 70, -220, 12, '#ffd23f'); },
  lamp(g) { R(g, -10, -300, 20, 300, '#555', 4); Pth(g, 'M-70 -300 L70 -300 L40 -380 L-40 -380Z', '#ffcf5a'); },
  traffic_light(g) { R(g, -12, -760, 24, 760, '#2b2b33', 4); R(g, -50, -900, 100, 240, '#2b2b33', 14); C(g, 0, -860, 30, '#5a1a1a'); C(g, 0, -790, 30, '#3a3a1a'); C(g, 0, -720, 30, '#3fd17c', { class: 'tl' }); },
  pedestrian_light(g) { R(g, -12, -640, 24, 640, '#2b2b33', 4); R(g, -60, -820, 120, 190, '#2b2b33', 14); R(g, -44, -806, 88, 76, '#1a2a1a', 8); R(g, -44, -722, 88, 76, '#173a22', 8); el('path', { d: 'M0 -706 m-6 0 a8 8 0 1 0 12 0 M0 -696 L-10 -670 L-20 -656 M0 -690 L12 -668 M-4 -676 L8 -660', stroke: '#3fd17c', 'stroke-width': 6, fill: 'none' }, g); },
  mic(g) { C(g, 0, -170, 34, '#555'); R(g, -12, -140, 24, 140, INK, 6); },
  controller(g) { ITEMS.console(g); },
  wallet(g) { R(g, -90, -110, 180, 110, '#7a4a2a', 14); R(g, 30, -80, 70, 50, '#5a3a1f', 10); },
  key(g) { C(g, -60, -40, 36, '#ffd23f', { 'stroke-width': 5 }); R(g, -26, -48, 120, 16, '#ffd23f', 4, { 'stroke-width': 4 }); R(g, 60, -48, 14, 40, '#ffd23f', 2, { 'stroke-width': 4 }); },
  syringe(g) { R(g, -16, -200, 32, 160, '#e9f6fb', 6); R(g, -4, -40, 8, 40, '#999', 2); R(g, -30, -214, 60, 16, '#999', 4); },
  bed(g) { R(g, -260, -150, 520, 80, '#fff', 16); R(g, -260, -230, 30, 230, '#8a5a3c', 8); R(g, -150, -170, 410, 100, '#f0a33a', 24); el('ellipse', { cx: -170, cy: -170, rx: 70, ry: 30, fill: '#fff', stroke: INK, 'stroke-width': 6 }, g); R(g, -260, -80, 520, 30, '#8a5a3c', 6); },
  sofa(g) { R(g, -260, -300, 520, 180, '#2f8f87', 40); R(g, -290, -200, 580, 140, '#2f8f87', 40); R(g, -260, -70, 26, 70, '#5b4636', 4); R(g, 234, -70, 26, 70, '#5b4636', 4); },
  fridge(g) { R(g, -110, -520, 220, 520, '#e9eef2', 16); el('path', { d: 'M-110 -330 L110 -330', stroke: INK, 'stroke-width': 6 }, g); R(g, 70, -470, 12, 90, '#9aa1ab', 4); R(g, 70, -300, 12, 120, '#9aa1ab', 4); },
  plant(g) { Pth(g, 'M-50 0 L50 0 L60 -90 L-60 -90Z', '#d9734a'); for (let i = -2; i <= 2; i++) el('ellipse', { cx: i * 22, cy: -170 + Math.abs(i) * 18, rx: 18, ry: 66, fill: '#3e9e5e', stroke: INK, 'stroke-width': 5, transform: `rotate(${i * 18} ${i * 22} -110)` }, g); },
  boat(g) { Pth(g, 'M-260 -100 L260 -100 L200 0 L-200 0Z', '#c9432a'); R(g, -8, -420, 16, 320, '#5a3a1f', 4); Pth(g, 'M8 -410 L200 -130 L8 -130Z', '#fff'); },
  fire(g) { Pth(g, 'M0 0 Q-110 -40 -70 -150 Q-50 -110 -30 -120 Q-60 -220 20 -280 Q10 -200 60 -170 Q70 -210 90 -220 Q140 -100 80 -20 Q50 0 0 0Z', '#ff7a1a', { class: 'flame' }); Pth(g, 'M0 -10 Q-50 -40 -30 -100 Q0 -80 10 -140 Q60 -90 40 -30Z', '#ffd23f', { 'stroke-width': 0 }); },
  ghost(g) { Pth(g, 'M-90 0 L-90 -160 Q-90 -260 0 -260 Q90 -260 90 -160 L90 0 L60 -30 L30 0 L0 -30 L-30 0 L-60 -30Z', '#f4f4f8'); C(g, -30, -170, 14, INK, { stroke: 'none' }); C(g, 30, -170, 14, INK, { stroke: 'none' }); },
  skull(g) { C(g, 0, -140, 100, '#f4f4f8'); R(g, -50, -70, 100, 70, '#f4f4f8', 10); C(g, -38, -140, 26, INK, { stroke: 'none' }); C(g, 38, -140, 26, INK, { stroke: 'none' }); },
  calendar(g, label) { R(g, -120, -260, 240, 260, '#fff', 10); R(g, -120, -260, 240, 70, '#e84a4a', 10); T(g, 0, -100, label || '13', 110, INK); },
  school_bag(g) { ITEMS.backpack(g); },
  headphones(g) { el('path', { d: 'M-90 -60 Q-100 -220 0 -220 Q100 -220 90 -60', stroke: INK, 'stroke-width': 18, fill: 'none' }, g); R(g, -120, -110, 50, 90, '#e84a4a', 16); R(g, 70, -110, 50, 90, '#e84a4a', 16); },
};
const ITEM_ALIASES = { manette: 'console', gamepad: 'console', game_controller: 'console', playstation: 'console', ps5: 'console', telephone: 'phone', smartphone: 'phone', ordinateur: 'laptop', computer: 'laptop', television: 'tv', voiture: 'car', velo: 'bike', chat: 'cat', chien: 'dog', livre: 'book', copie: 'paper', exam: 'paper', test: 'paper', sheet: 'paper', argent: 'money', cash: 'money', piece: 'coin', horloge: 'clock', reveil: 'alarm_clock', cerveau: 'brain', idee: 'bulb', lightbulb: 'bulb', fusee: 'rocket', avion: 'plane', maison: 'house', arbre: 'tree', soleil: 'sun', lune: 'moon', terre: 'earth', planete: 'planet', nuage: 'cloud', ballon: 'ball', coeur: 'heart', cadeau: 'gift', gateau: 'cake', verre: 'glass', juice: 'glass', tasse: 'cup', coffee: 'cup', bol: 'bowl', cereal: 'bowl', frites: 'fries', bureau: 'desk', chaise: 'chair', sac: 'backpack', porte: 'door', poubelle: 'trash', lettre: 'envelope', letter: 'envelope' };
const ITEM_H = { bus: 470, car: 320, house: 470, traffic_light: 900, pedestrian_light: 820, tree: 460, door: 440, fridge: 520, plane: 230, rocket: 320, boat: 420, desk: 190, table: 200, chair: 330, bed: 230, sofa: 300, tv: 300, lamp: 380 };

function drawThing(g, name, scale = 1, label) {
  const key = ITEMS[name] ? name : ITEM_ALIASES[String(name).toLowerCase()];
  const inner = el('g', { transform: `scale(${scale})` }, g);
  if (key && ITEMS[key]) { ITEMS[key](inner, label); return key; }
  // repli : un emoji (objet inconnu)
  el('text', { x: 0, y: -10, 'font-size': 170, class: 'emo', 'text-anchor': 'middle' }, inner).textContent = name;
  return null;
}
function itemHeight(name) { const k = ITEMS[name] ? name : ITEM_ALIASES[String(name).toLowerCase()]; return ITEM_H[k] || 180; }
