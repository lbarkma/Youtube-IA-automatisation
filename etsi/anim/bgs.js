/* ------------------------------------------------------------------ décors détaillés (palette douce façon Nexor)
   Chaque décor reçoit (far, near, v) : far = arrière-plan lointain (parallaxe), near = décor principal, v = variante. */
const X0 = -W * 1.2, XW = W * 3.4;                     // étendue horizontale du monde
const TOP = -H, FLOOR_BOTTOM = H * 2;
const shade = (hex, k) => { const n = parseInt(hex.slice(1), 16); let r = n >> 16, g2 = n >> 8 & 255, b = n & 255; const m = v => clamp(Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k), 0, 255); return '#' + [m(r), m(g2), m(b)].map(v => v.toString(16).padStart(2, '0')).join(''); };
const WALLS = ['#c79a86', '#8fb2a6', '#9db0c9', '#d8b98a', '#b7a2c8', '#a9c29a'];
function wallFloor(g, wall, floorCol, opts = {}) {
  el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: wall }, g);
  if (opts.wainscot !== false) { el('rect', { x: X0, y: GY - 330, width: XW, height: 330, fill: shade(wall, -0.12) }, g); el('rect', { x: X0, y: GY - 340, width: XW, height: 14, fill: shade(wall, 0.2) }, g); }
  if (opts.tiles) { for (let x = X0; x < X0 + XW; x += 90) for (let y = GY - 720; y < GY - 360; y += 90) el('rect', { x: x + 3, y: y + 3, width: 84, height: 84, fill: ((x + y) / 90) % 2 ? shade(wall, 0.25) : shade(wall, 0.12) }, g); }
  el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM - GY, fill: floorCol }, g);
  el('rect', { x: X0, y: GY, width: XW, height: 18, fill: shade(floorCol, -0.25) }, g);
  if (opts.planks) for (let y = GY + 70; y < GY + 700; y += 70) el('rect', { x: X0, y, width: XW, height: 4, fill: shade(floorCol, -0.12) }, g);
}
function win(g, x, y, w, h, sky = 'url(#skyday)', curtains = '#d6604f') {
  el('rect', { x: x - 16, y: y - 16, width: w + 32, height: h + 32, fill: '#f4f1ea' }, g);
  el('rect', { x, y, width: w, height: h, fill: sky }, g);
  if (sky.includes('day')) { el('ellipse', { cx: x + w * .3, cy: y + h * .3, rx: w * .16, ry: h * .05, fill: '#fff', opacity: .9 }, g); el('rect', { x, y: y + h * .72, width: w, height: h * .28, fill: '#9cc9a0', opacity: .7 }, g); }
  if (sky.includes('night')) { el('circle', { cx: x + w * .72, cy: y + h * .3, r: Math.min(w, h) * .1, fill: '#ffe9a8' }, g); for (let i = 0; i < 6; i++) el('circle', { cx: x + w * (.1 + i * .15), cy: y + h * (.2 + (i % 3) * .2), r: 3, fill: '#fff' }, g); }
  el('rect', { x: x + w / 2 - 6, y, width: 12, height: h, fill: '#f4f1ea' }, g); el('rect', { x, y: y + h / 2 - 6, width: w, height: 12, fill: '#f4f1ea' }, g);
  el('rect', { x: x - 20, y: y + h + 12, width: w + 40, height: 18, rx: 4, fill: '#e2ddd2' }, g);
  if (curtains) { el('path', { d: `M${x - 40} ${y - 40} L${x + w * .18} ${y - 40} Q${x + w * .1} ${y + h * .5} ${x + w * .16} ${y + h + 30} L${x - 40} ${y + h + 30}Z`, fill: curtains }, g); el('path', { d: `M${x + w + 40} ${y - 40} L${x + w * .82} ${y - 40} Q${x + w * .9} ${y + h * .5} ${x + w * .84} ${y + h + 30} L${x + w + 40} ${y + h + 30}Z`, fill: curtains }, g); el('rect', { x: x - 60, y: y - 50, width: w + 120, height: 12, rx: 6, fill: '#5b4636' }, g); }
}
function frame(g, x, y, w, h, c1, c2) { el('rect', { x, y, width: w, height: h, fill: '#4a3a2e' }, g); el('rect', { x: x + 12, y: y + 12, width: w - 24, height: h - 24, fill: c1 }, g); el('circle', { cx: x + w * .5, cy: y + h * .5, r: Math.min(w, h) * .22, fill: c2 }, g); }
function poster(g, x, y, w, h, col, sym) { el('rect', { x, y, width: w, height: h, fill: '#f4f1ea' }, g); el('rect', { x: x + 14, y: y + 14, width: w - 28, height: h * .55, fill: col }, g); txt(g, x + w / 2, y + 14 + h * .38, sym, h * .36, '#fff', { 'font-family': 'DejaVu Serif' }); for (let i = 0; i < 2; i++) el('rect', { x: x + 20, y: y + h * .72 + i * 26, width: w - 40, height: 10, fill: '#3a3a3a' }, g); }
function shelf(g, x, y, w, items) { el('rect', { x, y, width: w, height: 16, fill: '#8a5a3c' }, g); items.forEach((c, i) => el('rect', { x: x + 14 + i * 34, y: y - 70 - (i % 2) * 14, width: 26, height: 70 + (i % 2) * 14, fill: c }, g)); }
function lampHalo(g, x, y, r = 260) { el('circle', { cx: x, cy: y, r, fill: 'url(#halo)' }, g); }
function ceilingLamp(g, x, y) { el('rect', { x: x - 3, y: TOP, width: 6, height: y - TOP, fill: '#333' }, g); el('path', { d: `M${x - 70} ${y + 50} L${x + 70} ${y + 50} L${x + 34} ${y} L${x - 34} ${y}Z`, fill: '#2b2b33' }, g); el('ellipse', { cx: x, cy: y + 52, rx: 40, ry: 10, fill: '#ffe7a0' }, g); }
function place(g, name, x, y = GY, s = 1, label) { const gg = el('g', { transform: `translate(${x},${y}) scale(${s})` }, g); drawThing(gg, name, 1, label); return gg; }
function bldRow(g, y, n, h0, cols, winCol, seed) { const r = rnd(seed); for (let i = 0; i < n; i++) { const w = 260 + r() * 200, h = h0 + r() * 500, x = X0 + i * (XW / n); el('rect', { x, y: y - h, width: w, height: h, fill: cols[i % cols.length] }, g); for (let yy = y - h + 40; yy < y - 80; yy += 90) for (let xx = x + 30; xx < x + w - 50; xx += 70) el('rect', { x: xx, y: yy, width: 36, height: 50, fill: winCol, opacity: r() > .3 ? .85 : .35 }, g); } }
function shopFront(g, x, w, name, awn, glass = '#bfe3ef') {
  el('rect', { x, y: GY - 640, width: w, height: 640, fill: '#efe6d8' }, g);
  for (let k = 0; k < 8; k++) el('rect', { x: x + k * w / 8, y: GY - 560, width: w / 8, height: 80, fill: k % 2 ? awn : '#fff' }, g);
  el('rect', { x: x + 30, y: GY - 470, width: w - 60, height: 380, fill: glass }, g);
  el('path', { d: `M${x + 50} ${GY - 440} L${x + 140} ${GY - 440} L${x + 60} ${GY - 300}Z`, fill: '#fff', opacity: .35 }, g);
  el('rect', { x: x + 30, y: GY - 120, width: w - 60, height: 30, fill: shade(awn, -0.2) }, g);
  el('rect', { x: x + w * .18, y: GY - 640, width: w * .64, height: 70, rx: 8, fill: '#1d2142' }, g);
  txt(g, x + w / 2, GY - 590, name, 42, '#fff');
}
function crosswalk(g) { el('rect', { x: X0, y: GY + 60, width: XW, height: H, fill: '#3a3d46' }, g); for (let i = 0; i < 40; i++) el('rect', { x: X0 + i * 140, y: GY + 110, width: 80, height: 420, fill: '#f2f2f2', transform: `skewX(-18)` }, g); el('rect', { x: X0, y: GY - 10, width: XW, height: 70, fill: '#cfc8bd' }, g); el('rect', { x: X0, y: GY + 50, width: XW, height: 14, fill: '#a39a8c' }, g); }

const BG = {
  bedroom(far, g, v, night) {
    const wall = night ? '#4a4f7d' : ['#d8b98a', '#b7a2c8', '#9db0c9'][v % 3];
    wallFloor(g, wall, '#a8754f', { planks: true });
    win(g, W * .52, GY - 1120, 380, 300, night ? 'url(#skynight)' : 'url(#skyday)', '#5a7fb0');
    frame(g, W * .1, GY - 1060, 200, 160, '#f2c75a', '#e8504a'); poster(g, W * .1, GY - 820, 160, 200, '#3e64a8', '★');
    place(g, 'bed', W * .26, GY, 1); el('rect', { x: W * .72, y: GY - 170, width: 170, height: 170, fill: '#8a5a3c' }, g); place(g, 'lamp', W * .78, GY - 170, .55);
    shelf(g, W * .66, GY - 700, 260, ['#e84a4a', '#3fb6e8', '#ffd23f', '#5ac06b', '#b07ad6', '#e88a3a']);
    if (night) lampHalo(g, W * .78, GY - 360, 300);
  },
  bedroom_night(far, g, v) { BG.bedroom(far, g, v, true); },
  kitchen(far, g, v) {
    const wall = ['#8fb2a6', '#d8c29a', '#a9c29a'][v % 3];
    wallFloor(g, wall, '#d9cdb8', { wainscot: false, tiles: true });
    el('rect', { x: X0, y: GY - 360, width: XW, height: 360, fill: '#3f8f8a' }, g); el('rect', { x: X0, y: GY - 380, width: XW, height: 34, fill: '#efe9df' }, g);
    for (let x = X0; x < X0 + XW; x += 240) { el('rect', { x: x + 10, y: GY - 330, width: 220, height: 300, rx: 6, fill: shade('#3f8f8a', .08) }, g); el('rect', { x: x + 100, y: GY - 300, width: 40, height: 10, rx: 5, fill: '#e9e2d8' }, g); }
    for (let x = X0; x < X0 + XW; x += 300) el('rect', { x: x + 20, y: GY - 1200, width: 260, height: 300, rx: 6, fill: '#3f8f8a' }, g);
    win(g, W * .3, GY - 860, 320, 240, 'url(#skyday)', null);
    place(g, 'fridge', W * .86, GY, 1); place(g, 'glass', W * .14, GY - 380, .8); place(g, 'cup', W * .6, GY - 380, .7);
    el('rect', { x: W * .44, y: GY - 400, width: 160, height: 22, rx: 6, fill: '#9aa1ab' }, g);
  },
  living_room(far, g, v) {
    const wall = ['#c79a86', '#9db0c9', '#a9c29a'][v % 3];
    wallFloor(g, wall, '#9a6a44', { planks: true });
    frame(g, W * .12, GY - 1120, 230, 300, '#3e64a8', '#8fd3f5'); frame(g, W * .46, GY - 1040, 210, 210, '#f2c75a', '#5ac06b'); frame(g, W * .1, GY - 760, 150, 150, '#5ac06b', '#fff');
    place(g, 'sofa', W * .5, GY, 1.05); place(g, 'plant', W * .9, GY, 1.3); place(g, 'lamp', W * .08, GY, 1);
    el('rect', { x: W * .3, y: GY - 120, width: 400, height: 30, rx: 8, fill: '#6a4a32' }, g);
  },
  street(far, g, v) {
    el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skyday)' }, far);
    bldRow(far, GY - 500, 14, 600, ['#c9a7a0', '#a9b4c9', '#d8c29a', '#b7c4a9'], '#6a7fa8', 3 + v);
    const names = SPEC.lang === 'fr' ? ['CAFÉ', 'BOULANGERIE', 'FLEURISTE', 'PHARMACIE', 'LIBRAIRIE', 'SUPÉRETTE']
      : ['CAFE', 'BAKERY', 'FLORIST', 'PHARMACY', 'BOOKS', 'MARKET'];
    const awns = ['#e8742a', '#7a5cd6', '#e8504a', '#3fb6a8'];
    for (let i = 0; i < 7; i++) shopFront(g, X0 + i * XW / 7, XW / 7 - 30, names[(i + v) % names.length], awns[(i + v) % 4]);
    crosswalk(g); place(g, 'pedestrian_light', W * .58, GY + 20, 1); place(g, 'traffic_light', W * 1.3, GY + 20, 1);
  },
  city_night(far, g, v) {
    el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skynight)' }, far);
    for (let i = 0; i < 80; i++) { const r = rnd(i + 1); el('circle', { cx: X0 + r() * XW, cy: TOP + r() * (GY - 900 - TOP), r: 2 + r() * 3, fill: '#fff', opacity: .7 }, far); }
    bldRow(far, GY - 200, 14, 900, ['#2b2f5c', '#353a6e', '#25284f'], '#ffd36b', 9 + v);
    el('rect', { x: X0, y: GY - 10, width: XW, height: 80, fill: '#3a3a4a' }, g); el('rect', { x: X0, y: GY + 60, width: XW, height: H, fill: '#22232c' }, g);
    for (let i = 0; i < 6; i++) { place(g, 'lamp', X0 + 200 + i * 700, GY + 10, 1.8); lampHalo(g, X0 + 200 + i * 700, GY - 680, 260); }
    place(g, 'car', W * 1.2, GY + 140, .9);
  },
  school(far, g, v) {
    wallFloor(g, ['#8fb2a6', '#9db0c9', '#c9c08a'][v % 3], '#b9a88f');
    win(g, W * .02, GY - 1180, 300, 420, 'url(#skyday)', null); win(g, W * 1.05, GY - 1180, 300, 420, 'url(#skyday)', null);
    el('rect', { x: W * .36, y: GY - 1130, width: 560, height: 330, fill: '#2f5d50', stroke: '#8a5a3c', 'stroke-width': 18 }, g);
    txt(g, W * .36 + 280, GY - 960, ['E = mc²', '2 + 2 = 4', 'a² + b² = c²'][v % 3], 72, '#fff', { 'font-family': 'DejaVu Sans' });
    poster(g, W * .82, GY - 1100, 170, 230, '#d9463d', 'π'); poster(g, W * 1.0 - 20, GY - 840, 150, 200, '#3e64a8', 'Σ');
    for (const x of [W * .18, W * .62, W * 1.06, -W * .26]) { place(g, 'chair', x - 120, GY, .9); place(g, 'table', x + 40, GY, .9); }
    el('circle', { cx: W * .2, cy: GY - 980, r: 56, fill: '#fff', stroke: '#333', 'stroke-width': 8 }, g);
  },
  hallway(far, g, v) {
    wallFloor(g, ['#c9c08a', '#9db0c9'][v % 2], '#8f8a80', { wainscot: false });
    for (let x = X0; x < X0 + XW; x += 120) { el('rect', { x: x + 6, y: GY - 640, width: 108, height: 640, fill: ['#3e64a8', '#3a8f8a', '#d9463d'][v % 3] }, g); el('rect', { x: x + 20, y: GY - 600, width: 80, height: 8, fill: '#000', opacity: .3 }, g); el('rect', { x: x + 20, y: GY - 580, width: 80, height: 8, fill: '#000', opacity: .3 }, g); el('rect', { x: x + 90, y: GY - 360, width: 10, height: 40, fill: '#ccc' }, g); }
    for (let x = X0; x < X0 + XW; x += 600) { el('rect', { x: x + 200, y: GY - 1100, width: 200, height: 40, rx: 8, fill: '#f4f1ea' }, g); }
  },
  cafeteria(far, g, v) {
    wallFloor(g, '#e2c99a', '#c9b8a0', { tiles: false });
    el('rect', { x: X0, y: GY - 1200, width: XW, height: 360, fill: '#f4f1ea' }, g);
    for (let x = X0; x < X0 + XW; x += 360) { place(g, 'table', x + 180, GY, 1); place(g, 'stool', x + 40, GY, 1); place(g, 'stool', x + 320, GY, 1); place(g, 'burger', x + 120, GY - 200, .5); place(g, 'fries', x + 230, GY - 200, .5); }
    txt(g, W * .5, GY - 1000, SPEC.lang === 'fr' ? 'CANTINE' : 'CAFETERIA', 90, '#d9463d');
  },
  office(far, g, v) {
    wallFloor(g, '#dfe6ee', '#9aa5b1', { wainscot: false });
    for (let i = 0; i < 3; i++) win(g, W * (.04 + i * .36), GY - 1200, W * .3, 520, 'url(#skyday)', null);
    place(g, 'desk', W * .5, GY, 1.2); place(g, 'laptop', W * .46, GY - 228, .9); place(g, 'cup', W * .66, GY - 228, .5); place(g, 'plant', W * .1, GY, 1.3);
    shelf(g, W * .8, GY - 700, 220, ['#e84a4a', '#3fb6e8', '#ffd23f', '#5ac06b', '#b07ad6']);
  },
  bus(far, g, v) {
    el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skyday)' }, far);
    bldRow(far, GY - 400, 14, 500, ['#c9a7a0', '#a9b4c9', '#d8c29a'], '#6a7fa8', 21);
    const bodyCol = '#f2b632';
    el('rect', { x: X0, y: TOP, width: XW, height: GY - 1120 - TOP, fill: '#e8e2d6' }, g);
    for (let x = X0; x < X0 + XW; x += 560) { el('rect', { x, y: GY - 1120, width: 60, height: 520, fill: bodyCol }, g); }
    el('rect', { x: X0, y: GY - 600, width: XW, height: 600, fill: '#d8d2c6' }, g); el('rect', { x: X0, y: GY - 610, width: XW, height: 20, fill: bodyCol }, g);
    for (let x = X0; x < X0 + XW; x += 280) { el('rect', { x: x + 20, y: GY - 420, width: 200, height: 240, rx: 30, fill: '#3e64a8' }, g); el('rect', { x: x + 20, y: GY - 200, width: 230, height: 70, rx: 20, fill: '#3557a0' }, g); }
    for (let x = X0; x < X0 + XW; x += 400) el('rect', { x: x + 180, y: GY - 1180, width: 14, height: 1180, fill: '#cfd3da' }, g);
    el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#5f6670' }, g);
    far._scroll = 1;
  },
  bus_stop(far, g, v) { BG.street(far, g, v); place(g, 'bus', W * 1.4, GY + 30, 1); },
  park(far, g, v) {
    el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skyday)' }, far);
    el('circle', { cx: W * .8, cy: GY - 1250, r: 90, fill: '#ffe066' }, far);
    for (let i = 0; i < 4; i++) place(far, 'cloud', X0 + 300 + i * 900, GY - 1100 + (i % 2) * 150, .9);
    el('ellipse', { cx: W * .1, cy: GY - 40, rx: W * 1.2, ry: 260, fill: '#8fc98a' }, far); el('ellipse', { cx: W * 1.4, cy: GY - 20, rx: W * 1.1, ry: 300, fill: '#7cbf7a' }, far);
    for (let i = 0; i < 9; i++) place(g, 'tree', X0 + 200 + i * 480, GY - 40, 1.3 + (i % 2) * .3);
    el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#7cbf7a' }, g); el('rect', { x: X0, y: GY + 60, width: XW, height: 160, fill: '#e2c792' }, g);
    el('rect', { x: W * .3, y: GY - 150, width: 360, height: 26, rx: 8, fill: '#8a5a3c' }, g); el('rect', { x: W * .3, y: GY - 220, width: 360, height: 20, rx: 8, fill: '#8a5a3c' }, g);
  },
  beach(far, g, v) {
    el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: '#8fd3f5' }, far); el('circle', { cx: W * .75, cy: GY - 1200, r: 100, fill: '#ffe066' }, far);
    el('rect', { x: X0, y: GY - 380, width: XW, height: 380, fill: '#2f9fd6' }, far);
    for (let i = 0; i < 30; i++) el('path', { d: `M${X0 + i * 160} ${GY - 380} q40 -26 80 0 t80 0`, fill: '#8fd3f5' }, far);
    el('rect', { x: X0, y: GY - 40, width: XW, height: FLOOR_BOTTOM, fill: '#f3d89b' }, g);
    place(g, 'umbrella', W * .2, GY + 40, 1.2); place(g, 'ball', W * .75, GY + 40, .8);
  },
  forest(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: '#bfe7d0' }, far); for (let i = 0; i < 16; i++) place(far, 'tree', X0 + i * 300, GY - 80, 1.6, null); for (let i = 0; i < 10; i++) place(g, 'tree', X0 + 120 + i * 460, GY + 10, 2); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#5f9e4f' }, g); },
  snow(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: '#cfe6f5' }, far); for (let i = -2; i < 9; i++) el('path', { d: `M${X0 + i * 500} ${GY} L${X0 + i * 500 + 320} ${GY - 800} L${X0 + i * 500 + 640} ${GY}Z`, fill: '#a7c4da' }, far); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#fff' }, g); for (let i = 0; i < 8; i++) el('path', { d: `M${X0 + 100 + i * 520} ${GY} l90 -340 l90 340z`, fill: '#2f7d5e' }, g); },
  desert(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: '#ffcf8a' }, far); el('circle', { cx: W * .5, cy: GY - 1100, r: 140, fill: '#fff3b0' }, far); el('ellipse', { cx: W * .2, cy: GY, rx: W, ry: 260, fill: '#e8a85c' }, far); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#f0b96c' }, g); },
  space(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: '#0b0d2a' }, far); const r = rnd(7); for (let i = 0; i < 260; i++) el('circle', { cx: X0 + r() * XW, cy: TOP + r() * (FLOOR_BOTTOM - TOP), r: 1.5 + r() * 4, fill: '#fff', opacity: .4 + r() * .6 }, far); place(far, 'planet', W * .85, GY - 1000, 1.2); place(g, 'earth', W * .5, GY + 900, 6); },
  earth(far, g, v) { BG.space(far, g, v); },
  ocean(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: '#1f6fb2' }, far); for (let i = 0; i < 10; i++) el('rect', { x: X0, y: TOP + i * 300, width: XW, height: 300, fill: '#000', opacity: i * .025 }, far); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#e3c792' }, g); for (let i = 0; i < 12; i++) el('path', { d: `M${X0 + i * 330} ${GY} q-30 -160 10 -320 q30 -110 -10 -220`, stroke: '#3e9e5e', 'stroke-width': 24, fill: 'none' }, g); },
  hospital(far, g, v) { wallFloor(g, '#e4f3f2', '#bcd9d6', { wainscot: false }); win(g, W * .1, GY - 1150, 300, 360, 'url(#skyday)', '#9fd0c9'); el('rect', { x: W * .6, y: GY - 1100, width: 160, height: 160, rx: 20, fill: '#fff' }, g); el('rect', { x: W * .6 + 55, y: GY - 1080, width: 50, height: 120, fill: '#e8504a' }, g); el('rect', { x: W * .6 + 20, y: GY - 1045, width: 120, height: 50, fill: '#e8504a' }, g); place(g, 'bed', W * .62, GY, 1); },
  lab(far, g, v) { wallFloor(g, '#dbe7f5', '#9aa5b1', { wainscot: false }); el('rect', { x: X0, y: GY - 360, width: XW, height: 360, fill: '#6b7a8f' }, g); el('rect', { x: X0, y: GY - 380, width: XW, height: 28, fill: '#e9eef2' }, g); for (let i = 0; i < 8; i++) { const x = X0 + 300 + i * 420; el('rect', { x: x - 24, y: GY - 560, width: 48, height: 100, fill: '#bfe9ff', stroke: INK, 'stroke-width': 5 }, g); el('path', { d: `M${x - 24} ${GY - 460} L${x - 70} ${GY - 384} L${x + 70} ${GY - 384} L${x + 24} ${GY - 460}Z`, fill: ['#7ae582', '#ff7ab6', '#7ad0ff', '#ffd23f'][i % 4], stroke: INK, 'stroke-width': 5 }, g); } },
  supermarket(far, g, v) { wallFloor(g, '#eef1f5', '#d9dde2', { wainscot: false }); const cols = ['#e84a4a', '#3fb6e8', '#ffd23f', '#5ac06b', '#f08a24', '#b07ad6']; for (let x = X0; x < X0 + XW; x += 520) { el('rect', { x: x + 20, y: GY - 900, width: 480, height: 900, fill: '#c9ced6' }, g); for (let k = 0; k < 4; k++) { el('rect', { x: x + 20, y: GY - 900 + k * 220 + 200, width: 480, height: 16, fill: '#8a919c' }, g); for (let j = 0; j < 9; j++) el('rect', { x: x + 34 + j * 52, y: GY - 900 + k * 220 + 110, width: 42, height: 90, rx: 6, fill: cols[(j + k) % 6] }, g); } } },
  bathroom(far, g, v) { wallFloor(g, '#cfe6ef', '#e9eef2', { wainscot: false, tiles: true }); el('rect', { x: W * .3, y: GY - 1150, width: 420, height: 420, rx: 30, fill: '#bfe3ef', stroke: '#9aa1ab', 'stroke-width': 14 }, g); el('rect', { x: W * .32, y: GY - 560, width: 380, height: 120, rx: 20, fill: '#fff', stroke: INK, 'stroke-width': 6 }, g); el('rect', { x: W * .32 + 150, y: GY - 440, width: 80, height: 440, fill: '#fff', stroke: INK, 'stroke-width': 6 }, g); },
  party(far, g, v) { wallFloor(g, '#3b2f5c', '#2b2240', { wainscot: false }); for (let i = 0; i < 26; i++) { const x = X0 + i * 150; el('path', { d: `M${x} ${GY - 1200} L${x + 75} ${GY - 1100} L${x + 150} ${GY - 1200}Z`, fill: ['#ff4fb4', '#ffd23f', '#4ff0ff', '#7ae582'][i % 4] }, g); } for (let i = 0; i < 6; i++) { place(g, 'heart', X0 + 300 + i * 700, GY - 800, .5); } lampHalo(g, W * .5, GY - 900, 600); },
  rooftop(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skysunset)' }, far); bldRow(far, GY - 100, 16, 400, ['#3b3474', '#4a3f86', '#2f2a60'], '#ffd36b', 31); el('rect', { x: X0, y: GY - 120, width: XW, height: 120, fill: '#6b6f7a' }, g); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#545862' }, g); },
  road(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: 'url(#skyday)' }, far); el('ellipse', { cx: W * .2, cy: GY - 100, rx: W * 1.4, ry: 300, fill: '#8fc98a' }, far); el('rect', { x: X0, y: GY - 60, width: XW, height: FLOOR_BOTTOM, fill: '#4a4d57' }, g); for (let i = 0; i < 30; i++) el('rect', { x: X0 + i * 260, y: GY + 120, width: 140, height: 18, fill: '#fff' }, g); },
  cinema(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: '#20141f' }, far); el('rect', { x: W * .05, y: GY - 1300, width: W * .9, height: 560, fill: '#e8f4ff', opacity: .92 }, far); for (let r = 0; r < 3; r++) for (let i = 0; i < 16; i++) el('rect', { x: X0 + i * 240 + r * 60, y: GY - 260 + r * 170, width: 200, height: 260, rx: 30, fill: '#a3302a' }, g); },
  stage(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: '#2b1a3d' }, far); for (let i = 0; i < 5; i++) el('path', { d: `M${W * (.1 + i * .2)} ${GY - 1400} L${W * (.1 + i * .2) - 220} ${GY} L${W * (.1 + i * .2) + 220} ${GY}Z`, fill: '#ffe08a', opacity: .12 }, g); el('rect', { x: X0, y: TOP, width: W * .14 - X0, height: GY - TOP, fill: '#a3302a' }, g); el('rect', { x: W * .86, y: TOP, width: XW, height: GY - TOP, fill: '#a3302a' }, g); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#6a3f22' }, g); },
  future_city(far, g, v) { el('rect', { x: X0, y: TOP, width: XW, height: GY - TOP, fill: '#2a1f5c' }, far); bldRow(far, GY - 100, 14, 900, ['#3b2f7a', '#2f2566'], '#4ff0ff', 41); el('rect', { x: X0, y: GY, width: XW, height: FLOOR_BOTTOM, fill: '#1a1240' }, g); el('rect', { x: X0, y: GY, width: XW, height: 12, fill: '#4ff0ff' }, g); },
  dark_room(far, g, v) { wallFloor(g, '#2c2a35', '#1d1c24', { wainscot: false }); place(g, 'door', W * .62, GY, 1.6); ceilingLamp(g, W * .45, GY - 1250); lampHalo(g, W * .45, GY - 1180, 420); },
  plain(far, g, v, col) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: col || '#f2c75a' }, far); },
  black(far, g) { el('rect', { x: X0, y: TOP, width: XW, height: FLOOR_BOTTOM - TOP, fill: '#050507' }, far); },
  rays(far, g, v, col) { BG.plain(far, g, v, col || '#f2c75a'); const rg = el('g', { class: 'rays' }, far); for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, b = (i + .5) / 18 * 6.283, Rr = Math.max(W, H) * 2.2; el('path', { d: `M${W / 2} ${H / 2} L${W / 2 + Rr * Math.cos(a)} ${H / 2 + Rr * Math.sin(a)} L${W / 2 + Rr * Math.cos(b)} ${H / 2 + Rr * Math.sin(b)}Z`, fill: '#fff', opacity: .22 }, rg); } },
  red_alert(far, g, v) { BG.rays(far, g, v, '#d9463d'); },
  blue_rays(far, g, v) { BG.rays(far, g, v, '#3fa6d8'); },
  dark(far, g, v) { BG.plain(far, g, v, '#14162e'); const r = rnd(3); for (let i = 0; i < 80; i++) el('circle', { cx: X0 + r() * XW, cy: TOP + r() * (FLOOR_BOTTOM - TOP), r: 2 + r() * 4, fill: '#8890c8', opacity: .6 }, far); },
};
const BG_ALIASES = { chambre: 'bedroom', cuisine: 'kitchen', salon: 'living_room', rue: 'street', ville_nuit: 'city_night', ecole: 'school', classroom: 'school', classe: 'school', couloir: 'hallway', cantine: 'cafeteria', bureau: 'office', espace: 'space', terre: 'earth', parc: 'park', plage: 'beach', neige: 'snow', underwater: 'ocean', hopital: 'hospital', labo: 'lab', foret: 'forest', scene: 'stage', ville_futur: 'future_city', city: 'street', supermarche: 'supermarket', salle_de_bain: 'bathroom', fete: 'party', toit: 'rooftop', route: 'road', arret_bus: 'bus_stop' };
const OUTDOOR = new Set(['street', 'city_night', 'park', 'beach', 'forest', 'snow', 'desert', 'space', 'earth', 'ocean', 'rooftop', 'road', 'future_city', 'bus_stop']);
const GRAPHIC = new Set(['plain', 'black', 'rays', 'red_alert', 'blue_rays', 'dark']);
