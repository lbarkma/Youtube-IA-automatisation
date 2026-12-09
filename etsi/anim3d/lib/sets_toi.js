// Décors « style TOI » (09/12, longue modèle de Bryan) : des pièces PLEINES comme un décor 3D du commerce — beaucoup de
// meubles et d'objets, affiches, étagères, lumière chaude du jour par les fenêtres — et des places pour des figurants
// (info.extras). Même convention que sets.js : sol y = 0, les persos regardent vers +z (côté caméra).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel } from './core.js';
import { put } from './sets.js';
import { rng, sh, wallTex, floorTex, wood } from './paint.js';

const M = (t) => toon('#ffffff', { map: t, cache: false });

function poster(g, pos, rot, w, h, draw) {
  const t = canvasTex(Math.round(w * 400), Math.round(h * 400), draw);
  mesh(new THREE.PlaneGeometry(w, h), M(t), g, pos, rot);
}
function books(g, x0, y, z, len, seed, rotY = 0) {   // rangée de livres colorés sur une étagère
  const r = rng(seed), COLS = ['#d8433a', '#3a7ad8', '#e8b030', '#4aa86a', '#8a5ad8', '#e87a3a', '#2a3a6a', '#f4f0e0', '#3ab0b8'];
  const grp = new THREE.Group(); grp.position.set(x0, y, z); grp.rotation.y = rotY; g.add(grp);
  let x = 0;
  while (x < len - 0.05) {
    const w = 0.03 + r() * 0.035, h = 0.2 + r() * 0.1, lean = r() < 0.1 ? 0.25 : 0;
    mesh(box(w, h, 0.17), toon(COLS[Math.floor(r() * COLS.length)]), grp, [x + w / 2, h / 2, 0], [0, 0, lean]);
    x += w + 0.004 + (lean ? 0.04 : 0);
  }
}
function shelf(g, x, z, rotY, seed, { w = 1.6, h = 1.9, levels = 4, col = '#c8955a' } = {}) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.y = rotY; g.add(grp);
  const W = toon('#ffffff', { map: wood(col, seed), cache: false });
  mesh(box(w, h, 0.04), W, grp, [0, h / 2, -0.17]);
  for (const s of [-1, 1]) mesh(box(0.04, h, 0.36), W, grp, [s * (w / 2 - 0.02), h / 2, 0]);
  for (let i = 0; i <= levels; i++) mesh(box(w, 0.035, 0.36), W, grp, [0, 0.04 + i * (h - 0.08) / levels, 0]);
  for (let i = 0; i < levels; i++) books(grp, -w / 2 + 0.05, 0.06 + i * (h - 0.08) / levels, 0, w - 0.1, seed * 7 + i);
  return grp;
}
function chairPlastic(g, x, z, rotY, col) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.y = rotY; g.add(grp);
  mesh(box(0.42, 0.04, 0.4, 0.015), toon(col), grp, [0, 0.45, 0]);
  mesh(box(0.42, 0.34, 0.035, 0.015), toon(col), grp, [0, 0.72, -0.2], [-0.08, 0, 0]);
  for (const [a, b] of [[-0.18, -0.17], [0.18, -0.17], [-0.18, 0.17], [0.18, 0.17]]) mesh(cyl(0.012, 0.012, 0.45, 6), toon('#3a3a44'), grp, [a, 0.225, b]);
}
function desk2(g, x, z, seed) {   // table d'élève double (plateau bois clair, pieds métal) + affaires dessus
  const r = rng(seed);
  mesh(box(1.3, 0.04, 0.56, 0.01), toon('#ffffff', { map: wood('#d8b07a', seed), cache: false }), g, [x, 0.74, z]);
  mesh(box(1.22, 0.12, 0.04), toon('#8a8f9a'), g, [x, 0.66, z - 0.24]);
  for (const s of [-1, 1]) for (const dz of [-0.22, 0.22]) mesh(cyl(0.016, 0.016, 0.72, 6), toon('#5a5f6a'), g, [x + s * 0.6, 0.36, z + dz]);
  const top = 0.76, PAP = ['#ffffff', '#fff6d8', '#e8f4ff'];
  for (let i = 0; i < 2; i++) {
    const sx = x + (i ? 0.33 : -0.33);
    if (r() < 0.8) mesh(box(0.21, 0.004, 0.29), toon(PAP[Math.floor(r() * 3)], { ov: false }), g, [sx + (r() - 0.5) * 0.08, top, z + 0.04], [0, (r() - 0.5) * 0.5, 0]);
    if (r() < 0.6) put(g, 'pencil_case', [sx + 0.12, top, z - 0.12], r() * 2);
    if (r() < 0.5) put(g, 'book', [sx - 0.14, top + 0.004, z - 0.1], r());
  }
}

// pièce fermée (sol, plafond, 4 murs peints) : base commune des décors intérieurs ajoutés le 09/12
function room(g, w, d, h, { top, dado, dadoH = 1.0, floor, ceil = '#f4f0e8', seed = 1, lights = [] }) {
  mesh(new THREE.PlaneGeometry(w, d), M(floor), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
  mesh(new THREE.PlaneGeometry(w, d), toon(ceil), g, [0, h, 0], [Math.PI / 2, 0, 0]);
  const wl = wallTex(w, h, { top, dado, dadoH, seed, cracks: 0, damp: 0, dark: 0.15, lights });
  const ws = wallTex(d, h, { top, dado, dadoH, seed: seed + 1, cracks: 0, damp: 0, dark: 0.15 });
  mesh(new THREE.PlaneGeometry(w, h), M(wl), g, [0, h / 2, -d / 2]); mesh(new THREE.PlaneGeometry(w, h), M(wl), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
  mesh(new THREE.PlaneGeometry(d, h), M(ws), g, [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(d, h), M(ws), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
}
// rangée de casiers métalliques colorés contre un mur (x0 → x0 + n*0.42), face +z
function lockers(g, x0, z, n, seed, cols = ['#3a7ad8', '#e8502a', '#f2b230', '#4aa86a']) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) { const x = x0 + i * 0.42, col = cols[Math.floor(i / 3) % cols.length];
    mesh(box(0.37, 1.8, 0.45, 0.01), toon(col), g, [x, 0.92, z]); mesh(box(0.05, 1.8, 0.4), toon('#2a2a34'), g, [x + 0.21, 0.92, z - 0.02]);
    for (const y of [1.55, 1.48, 1.41]) mesh(box(0.22, 0.02, 0.01), toon(sh(col, 0.6)), g, [x, y, z + 0.23]);
    mesh(box(0.03, 0.12, 0.02), toon('#c8ccd4'), g, [x + 0.13, 1.0, z + 0.235]);
    if (r() < 0.25) poster(g, [x, 1.15, z + 0.232], [0, 0, (r() - 0.5) * 0.2], 0.22, 0.28, (c, W, H) => { c.fillStyle = ['#fff6a0', '#ffd0e0', '#d0f0ff'][i % 3]; c.fillRect(0, 0, W, H); c.fillStyle = '#e8402a'; c.font = `bold ${W * 0.3}px sans-serif`; c.fillText(['♥', '★', '!'][i % 3], W * 0.35, H * 0.6); });
  }
}

export const SETS_TOI = {
  // salle de classe de collège (comme la référence) : 3 colonnes de tables doubles sur 3 rangs, tableau vert, liège
  // couvert de feuilles, étagères de livres, affiches, grandes fenêtres lumineuses à gauche, néons, horloge, plantes.
  classroom_toi(g, v = 0) {
    const w = 10, d = 9, h = 3.2;
    const SUN = 'rgba(255,226,170,A)';
    const back = wallTex(w, h, { top: '#f6efe0', dado: '#9fc4c8', dadoH: 0.95, seed: 31, cracks: 0, damp: 0, dark: 0.18,
      lights: [{ x: 1.6, y: 1.6, r: 2.2, col: SUN, a: 0.25 }, { x: 4.2, y: 1.3, r: 1.8, col: SUN, a: 0.18 }] });
    const side = wallTex(d, h, { top: '#f2eadb', dado: '#98bcc0', dadoH: 0.95, seed: 32, cracks: 0, damp: 0, dark: 0.16 });
    const fl = floorTex(w, d, { c1: '#c9cdd2', c2: '#bcc0c6', tile: 0.6, seed: 9,
      pools: [{ x: 1.2, z: 3.2, r: 1.4, sx: 1.6, col: SUN, a: 0.36 }, { x: 1.2, z: 6.0, r: 1.4, sx: 1.6, col: SUN, a: 0.32 }] });
    mesh(new THREE.PlaneGeometry(w, d), M(fl), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#f2eee6'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, h), M(back), g, [0, h / 2, -d / 2]);
    mesh(new THREE.PlaneGeometry(w, h), M(back), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(side), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    // mur gauche : grandes fenêtres (ciel + arbres) entre trumeaux
    const sky = basic('#bfe4ff'); const skyMats = [sky];
    const outside = canvasTex(512, 384, (c, W, H) => { const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#9fd4ff'); gr.addColorStop(1, '#e8f6ff'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
      const r = rng(5); for (let i = 0; i < 14; i++) { c.fillStyle = ['#5aa84a', '#4a983a', '#78c05a'][i % 3]; c.beginPath(); c.arc(r() * W, H * 0.62 + r() * H * 0.2, 40 + r() * 50, 0, 7); c.fill(); }
      c.fillStyle = '#8a7a6a'; c.fillRect(0, H * 0.86, W, H * 0.14); });
    const winM = glow('#ffffff', { map: outside });
    const wallL = M(side);
    mesh(new THREE.PlaneGeometry(d, 0.9), wallL, g, [-w / 2, 0.45, 0], [0, Math.PI / 2, 0]);
    mesh(new THREE.PlaneGeometry(d, 0.5), wallL, g, [-w / 2, h - 0.25, 0], [0, Math.PI / 2, 0]);
    const wins = [-3.0, 0, 3.0];
    for (const z of wins) mesh(new THREE.PlaneGeometry(2.2, 1.8), winM, g, [-w / 2 + 0.01, 1.8, z], [0, Math.PI / 2, 0]);
    for (const z of [-4.5, -1.5, 1.5, 4.5]) mesh(new THREE.PlaneGeometry(0.8, 1.8), wallL, g, [-w / 2, 1.8, z], [0, Math.PI / 2, 0]);
    const frame = toon('#f4f4f0');
    for (const z of wins) { for (const dz of [-1.1, 0, 1.1]) mesh(box(0.08, 1.85, 0.06), frame, g, [-w / 2 + 0.04, 1.8, z + dz]);
      for (const y of [0.9, 1.8, 2.7]) mesh(box(0.08, 0.06, 2.25), frame, g, [-w / 2 + 0.04, y, z]);
      mesh(box(0.25, 0.05, 2.3), frame, g, [-w / 2 + 0.12, 0.9, z]); }
    for (const z of wins) for (let i = 0; i < 2; i++) put(g, 'plant', [-w / 2 + 0.2, 0.93, z - 0.6 + i * 1.2], 0, '', 0.8);
    // rayons de soleil (plans lumineux additifs)
    const ray = basic('#fff0c8', { transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    for (const z of wins) for (let i = 0; i < 3; i++) mesh(new THREE.PlaneGeometry(4.2, 0.7), ray, g, [-w / 2 + 1.9, 1.5 - i * 0.1, z - 0.5 + i * 0.5], [0, 0.3, -0.45]);
    // mur du fond : liège couvert de feuilles, affiches, étagères, horloge, casiers
    const z0 = -d / 2 + 0.01;
    const cork = canvasTex(700, 400, (c, W, H) => { c.fillStyle = '#c8955a'; c.fillRect(0, 0, W, H); const r = rng(3);
      for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '120,80,40' : '230,190,130'},0.35)`; c.fillRect(r() * W, r() * H, 3, 3); }
      const P = ['#ffffff', '#fff27a', '#ffb0c8', '#b0e0ff', '#c8ffb0', '#ffd090'];
      for (let i = 0; i < 16; i++) { const x = 20 + r() * (W - 120), y = 20 + r() * (H - 130), pw = 70 + r() * 50, ph = 80 + r() * 40; c.save(); c.translate(x + pw / 2, y + ph / 2); c.rotate((r() - 0.5) * 0.25);
        c.fillStyle = P[i % P.length]; c.fillRect(-pw / 2, -ph / 2, pw, ph); c.fillStyle = 'rgba(40,40,60,0.55)'; for (let k = 0; k < 5; k++) c.fillRect(-pw / 2 + 8, -ph / 2 + 14 + k * 13, pw - 16 - (k % 2) * 18, 4);
        c.fillStyle = ['#e83a3a', '#3a7ad8', '#2aa84a'][i % 3]; c.beginPath(); c.arc(0, -ph / 2 + 6, 6, 0, 7); c.fill(); c.restore(); }
      c.strokeStyle = '#8a5a2a'; c.lineWidth = 18; c.strokeRect(0, 0, W, H); });
    mesh(new THREE.PlaneGeometry(2.8, 1.6), M(cork), g, [-2.2, 1.75, z0 + 0.01]);
    shelf(g, 1.4, z0 + 0.2, 0, 41, { w: 1.7, h: 1.95 });
    shelf(g, 3.3, z0 + 0.2, 0, 43, { w: 1.7, h: 1.95, col: '#b8854a' });
    poster(g, [0.0, 2.15, z0 + 0.01], [0, 0, 0.02], 0.7, 0.95, (c, W, H) => { c.fillStyle = '#2a5ab8'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = `bold ${W * 0.18}px Montserrat, DejaVu Sans`; c.textAlign = 'center'; c.fillText('π', W / 2, H * 0.32);
      c.font = `bold ${W * 0.09}px Montserrat, DejaVu Sans`; c.fillText('3,14159…', W / 2, H * 0.5); c.fillText('a² + b² = c²', W / 2, H * 0.68); c.fillStyle = '#ffd84a'; c.fillRect(W * 0.1, H * 0.8, W * 0.8, H * 0.05); });
    poster(g, [4.45, 2.35, z0 + 0.01], [0, 0, -0.03], 0.8, 0.55, (c, W, H) => { c.fillStyle = '#7ac8ff'; c.fillRect(0, 0, W, H); const r = rng(8); c.fillStyle = '#4aa84a';
      for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(r() * W, r() * H, 30 + r() * 60, 20 + r() * 40, r(), 0, 7); c.fill(); } c.strokeStyle = '#fff'; c.lineWidth = 10; c.strokeRect(0, 0, W, H); });
    put(g, 'clock', [-0.2, 2.75, z0 + 0.05]);
    // casiers colorés sous le liège
    const LK = ['#e8503a', '#3a7ad8', '#f2b230', '#4aa86a'];
    for (let i = 0; i < 7; i++) { mesh(box(0.38, 0.8, 0.4, 0.02), toon(LK[i % 4]), g, [-3.4 + i * 0.4, 0.4, z0 + 0.22]); mesh(box(0.1, 0.03, 0.01), toon('#1a1a22', { ov: false }), g, [-3.4 + i * 0.4, 0.6, z0 + 0.43]); }
    // mur droit : tableau vert + bureau du prof
    const board = canvasTex(1100, 420, (c, W, H) => { c.fillStyle = '#2f5a42'; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.06)'; const rr = rng(77); for (let i = 0; i < 30; i++) c.fillRect(rr() * W, rr() * H, 160, 30);
      c.fillStyle = '#f4f4ec'; c.font = 'bold 54px Caveat, Montserrat, DejaVu Sans'; c.fillText(v % 2 ? 'Contrôle de maths' : 'Fractions', 60, 90);
      c.font = '44px Caveat, Montserrat, DejaVu Sans'; c.fillText('3/4 + 1/4 = 1', 80, 180); c.fillText('½ × 8 = 4', 80, 250); c.fillText('x + 3 = 7  →  x = 4', 520, 180);
      c.strokeStyle = '#f4f4ec'; c.lineWidth = 4; c.beginPath(); c.arc(800, 300, 60, 0, 7); c.stroke(); c.beginPath(); c.moveTo(740, 300); c.lineTo(860, 300); c.stroke(); });
    mesh(new THREE.PlaneGeometry(4.2, 1.6), M(board), g, [w / 2 - 0.02, 1.65, -0.5], [0, -Math.PI / 2, 0]);
    mesh(box(0.08, 0.06, 4.3), toon('#a08060'), g, [w / 2 - 0.06, 0.84, -0.5]);
    const tdesk = new THREE.Group(); tdesk.position.set(w / 2 - 1.4, 0, -1.8); tdesk.rotation.y = -Math.PI / 2; g.add(tdesk);
    mesh(box(1.6, 0.05, 0.8, 0.01), toon('#ffffff', { map: wood('#8a5a34', 21), cache: false }), tdesk, [0, 0.76, 0]);
    mesh(box(1.55, 0.7, 0.04), toon('#7a4e2c'), tdesk, [0, 0.38, -0.35]);
    for (const s of [-1, 1]) mesh(box(0.05, 0.74, 0.76), toon('#7a4e2c'), tdesk, [s * 0.76, 0.37, 0]);
    put(tdesk, 'book', [0.3, 0.79, 0], 0.3); put(tdesk, 'book', [0.32, 0.83, 0.02], -0.2); put(tdesk, 'cup', [-0.5, 0.79, 0.1]);
    // néons au plafond
    for (const x of [-2.5, 0, 2.5]) for (const z of [-2.5, 0.5, 3.0]) { mesh(box(1.3, 0.05, 0.3), glow('#fffbea'), g, [x, h - 0.03, z]); mesh(box(1.36, 0.03, 0.36), toon('#d8d8d8'), g, [x, h - 0.01, z]); }
    // tables doubles + chaises colorées (3 colonnes × 3 rangs)
    const CH = ['#e8823a', '#f2b230', '#e8823a', '#3a8ad8'];
    const cols = [-2.7, 0, 2.7], rows = [0.9, -0.7, -2.3];
    const seats = [];
    let k = 0;
    for (const z of rows) for (const x of cols) {
      desk2(g, x, z + 0.45, 100 + k);
      for (const s of [-1, 1]) { chairPlastic(g, x + s * 0.36, z - 0.08, 0, CH[(k + (s > 0 ? 1 : 0)) % CH.length]); seats.push([x + s * 0.36, z]); }
      if (k % 3 === 1) put(g, 'backpack', [x + 0.72, 0, z + 0.1], 0.6, '', 0.9);
      k++;
    }
    // places des personnages : hero au centre du 1er rang, voisin(e) à droite ; allées pour ceux qui sont debout
    const slots = { far_left: [-3.06, 0.9], left: [-1.35, 1.35], center: [-0.36, 0.9], right: [0.36, 0.9], far_right: [1.35, 1.35] };
    const used = [slots.far_left, slots.center, slots.right];
    const extras = seats.filter(([x, z]) => !used.some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1));
    // vraie lumière chaude du jour (fenêtres) + appoint
    const sun = new THREE.PointLight('#ffe0a8', 1.6, 12, 1.4); sun.position.set(-w / 2 + 1.2, 2.4, 0.5); g.add(sun);
    const fill = new THREE.PointLight('#fff4e0', 0.6, 10, 1.6); fill.position.set(1.5, 2.8, 2.5); g.add(fill);
    return { room: { w, d, h }, sky: skyMats, slots, seated: { far_left: true, center: true, right: true }, seatY: 0.45, surfaceY: 0.76, desks: true,
      extras, interior: true, mood: 'class_day' };
  },
  // gymnase : parquet verni avec lignes de terrain, grandes baies hautes, paniers de basket, tapis bleus, gradins,
  // ballons, espaliers, néons ; figurants debout en tenue de sport.
  gym_toi(g) {
    const w = 16, d = 12, h = 6;
    const floor = canvasTex(1600, 1200, (c, W, H) => { const r = rng(4);
      for (let i = 0; i < 60; i++) { c.fillStyle = sh('#d8a868', 0.92 + r() * 0.14); c.fillRect(0, i * H / 60, W, H / 60 + 1); }
      c.globalAlpha = 0.18; c.fillStyle = '#fff6e0'; c.beginPath(); c.ellipse(W * 0.3, H * 0.4, W * 0.25, H * 0.2, 0, 0, 7); c.fill(); c.globalAlpha = 1;
      c.strokeStyle = '#2a6ad8'; c.lineWidth = 10; c.strokeRect(W * 0.08, H * 0.1, W * 0.84, H * 0.8); c.beginPath(); c.moveTo(W / 2, H * 0.1); c.lineTo(W / 2, H * 0.9); c.stroke();
      c.beginPath(); c.arc(W / 2, H / 2, H * 0.14, 0, 7); c.stroke(); c.strokeStyle = '#e8402a'; c.strokeRect(W * 0.2, H * 0.2, W * 0.6, H * 0.6); });
    mesh(new THREE.PlaneGeometry(w, d), M(floor), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const wall = wallTex(w, h, { top: '#e8e0d0', dado: '#3a6ab8', dadoH: 2.0, seed: 51, cracks: 0, damp: 0, dark: 0.14 });
    const side = wallTex(d, h, { top: '#e4dccb', dado: '#3a6ab8', dadoH: 2.0, seed: 52, cracks: 0, damp: 0, dark: 0.14 });
    mesh(new THREE.PlaneGeometry(w, h), M(wall), g, [0, h / 2, -d / 2]); mesh(new THREE.PlaneGeometry(w, h), M(wall), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(side), g, [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(d, h), M(side), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#c8ccd4'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    for (let i = -3; i <= 3; i++) mesh(box(0.25, 0.4, d), toon('#8a8f9a'), g, [i * 2.2, h - 0.2, 0]);   // charpente
    const sky = basic('#cfeaff'); for (let i = 0; i < 6; i++) mesh(new THREE.PlaneGeometry(2.0, 1.4), sky, g, [-6 + i * 2.4, 4.6, -d / 2 + 0.02]);
    for (let i = 0; i < 6; i++) for (const dx of [-1, 0, 1]) mesh(box(0.06, 1.45, 0.05), toon('#f4f4f0'), g, [-6 + i * 2.4 + dx * 1.0, 4.6, -d / 2 + 0.04]);
    for (const x of [-6, 6]) for (const z of [-3, 0, 3]) { mesh(box(1.6, 0.06, 0.4), glow('#fffdf0'), g, [x * 0.8, h - 0.45, z]); }
    // paniers de basket aux deux bouts (côtés gauche/droit)
    for (const sgn of [-1, 1]) { const x = sgn * (w / 2 - 0.4);
      mesh(box(0.08, 1.05, 1.8), toon('#ffffff'), g, [x, 3.3, 0]); mesh(box(0.09, 0.45, 0.6), toon('#ffffff', { ov: true }), g, [x - sgn * 0.01, 3.1, 0]);
      mesh(new THREE.TorusGeometry(0.23, 0.025, 8, 20), toon('#e8502a'), g, [x - sgn * 0.3, 2.95, 0], [Math.PI / 2, 0, 0]); mesh(box(0.6, 0.06, 0.06), toon('#4a4a52'), g, [x - sgn * 0.3, 3.0, 0]); }
    // espaliers au fond + tapis bleus + gradins à droite + ballons
    for (let i = 0; i < 8; i++) { const x = -5 + i * 0.55; for (const dx of [-0.25, 0.25]) mesh(box(0.06, 2.6, 0.06), toon('#c8955a'), g, [x + dx, 1.3, -d / 2 + 0.2]); for (let k = 0; k < 12; k++) mesh(cyl(0.02, 0.02, 0.5, 6), toon('#c8955a'), g, [x, 0.2 + k * 0.2, -d / 2 + 0.2], [0, 0, Math.PI / 2]); }
    for (let i = 0; i < 4; i++) mesh(box(2.0, 0.1 + (i % 2) * 0.05, 1.0, 0.04), toon('#3a6ad8'), g, [1.5 + (i % 2) * 0.3, 0.05 + Math.floor(i / 2) * 0.12, -4.4 + (i % 2) * 0.2]);
    for (let k = 0; k < 4; k++) mesh(box(4, 0.45, 0.9 * (4 - k)), toon(k % 2 ? '#e8b030' : '#d8a028'), g, [5.2, 0.22 + k * 0.45, -4.4 + 0.45 * k]);   // gradins
    const BAL = ['#e8702a', '#f4f4f4', '#e8402a', '#3a7ad8']; for (let i = 0; i < 6; i++) mesh(sph(0.12, 16, 12), toon(BAL[i % 4]), g, [-2 + i * 0.35, 0.12, -4.6 + (i % 2) * 0.3]);
    const extras = []; for (let i = 0; i < 12; i++) extras.push([-5 + (i % 6) * 1.9 + (i > 5 ? 0.9 : 0), -2.4 - (i > 5 ? 1.6 : 0)]);
    const sun = new THREE.PointLight('#fff2d8', 1.4, 20, 1.2); sun.position.set(0, 4.5, 1); g.add(sun);
    return { room: { w, d, h }, sky: [sky], slots: { far_left: [-2.2, 0.6], left: [-0.9, 0.8], center: [0, 0.9], right: [0.9, 0.8], far_right: [2.2, 0.6] },
      extras, extrasStand: true, interior: true, mood: 'class_day' };
  },
  // rue de nuit : immeubles à fenêtres éclairées, réverbères chauds, trottoir, passage piéton, voitures garées,
  // vitrine de boulangerie fermée, poubelles, arbre ; lumière froide + flaques chaudes.
  street_night_toi(g) {
    const W2 = 30, D2 = 20;
    mesh(new THREE.PlaneGeometry(W2, D2), toon('#3a3f52'), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(box(W2, 0.15, 3.0), toon('#7a7a88'), g, [0, 0.075, -3.2]);   // trottoir du fond
    mesh(box(W2, 0.15, 2.2), toon('#7a7a88'), g, [0, 0.075, 4.6]);
    for (let i = 0; i < 8; i++) mesh(box(0.5, 0.01, 2.6), toon('#e8e8e8', { ov: false }), g, [-2 + i * 0.75, 0.005, 0.8]);
    for (let i = 0; i < 12; i++) mesh(box(1.2, 0.01, 0.12), toon('#e8d84a', { ov: false }), g, [-14 + i * 2.6, 0.006, 0.8]);
    const COLS = ['#c8846a', '#8a9ab8', '#d8b88a', '#a86a5a', '#7a8a6a', '#b89aa8'];
    for (let b = 0; b < 7; b++) {   // façades
      const x = -12 + b * 4.1, hb = 8 + (b % 3) * 2.2, col = COLS[b % COLS.length];
      const fac = canvasTex(256, Math.round(256 * hb / 4), (c, W, H) => { c.fillStyle = col; c.fillRect(0, 0, W, H); const r = rng(b * 7 + 1);
        const rowsN = Math.floor(hb / 1.6); for (let yy = 0; yy < rowsN; yy++) for (let xx = 0; xx < 3; xx++) { const lit = r() < 0.55;
          c.fillStyle = lit ? (r() < 0.5 ? '#ffd890' : '#ffe8b8') : '#1e2a44'; const wx = 22 + xx * 78, wy = 30 + yy * H / rowsN; c.fillRect(wx, wy, 50, H / rowsN * 0.55);
          c.strokeStyle = 'rgba(0,0,0,0.5)'; c.lineWidth = 4; c.strokeRect(wx, wy, 50, H / rowsN * 0.55); } });
      mesh(box(4.0, hb, 3), toon('#ffffff', { map: fac, cache: false }), g, [x, hb / 2, -6.2]);
      mesh(box(4.1, 0.25, 3.1), toon(sh(col, 0.7)), g, [x, hb, -6.2]);
    }
    // boulangerie fermée au rez-de-chaussée (vitrine éclairée faiblement + store rayé)
    const vit = canvasTex(320, 180, (c, W, H) => { c.fillStyle = '#5a3a28'; c.fillRect(0, 0, W, H); const gr = c.createRadialGradient(W / 2, H * 0.3, 10, W / 2, H / 2, W * 0.6); gr.addColorStop(0, 'rgba(255,200,120,0.9)'); gr.addColorStop(1, 'rgba(120,70,40,0.2)'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
      c.fillStyle = '#3a2418'; for (const y of [0.42, 0.75]) c.fillRect(0, H * y, W, 6); const r = rng(9); for (let i = 0; i < 18; i++) { c.fillStyle = r() < 0.5 ? '#d89a50' : '#c07a38'; c.beginPath(); c.ellipse(20 + (i % 9) * 34, H * (i < 9 ? 0.36 : 0.69), 13, 8, 0, 0, 7); c.fill(); }
      c.strokeStyle = '#1a1010'; c.lineWidth = 8; c.strokeRect(0, 0, W, H); c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.stroke(); });
    mesh(new THREE.PlaneGeometry(3.2, 1.8), basic('#ffffff', { map: vit }), g, [0.1, 1.2, -4.68]);
    const store = canvasTex(256, 64, (c, W, H) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? '#e8402a' : '#f4f0e8'; c.fillRect(i * W / 16, 0, W / 16, H); } });
    mesh(box(3.6, 0.05, 1.0), toon('#ffffff', { map: store, cache: false }), g, [0.1, 2.4, -4.2], [0.3, 0, 0]);
    textPanel(g, 'BOULANGERIE', 2.4, 0.35, { bg: '#2a2a3a', fg: '#ffd890', pos: [0.1, 2.85, -4.66], size: 0.7, glowing: true });
    // réverbères + halos
    for (const x of [-6, 0, 6]) { mesh(cyl(0.06, 0.08, 4.2, 10), toon('#2a2e3a'), g, [x + 2.5, 2.1, -2.2]); mesh(box(0.8, 0.06, 0.1), toon('#2a2e3a'), g, [x + 2.2, 4.2, -2.2]);
      mesh(sph(0.2, 14, 10), glow('#ffe0a0'), g, [x + 1.85, 4.05, -2.2]);
      const l = new THREE.PointLight('#ffb860', 2.2, 9, 1.4); l.position.set(x + 1.85, 3.8, -2.0); g.add(l);
      mesh(new THREE.CircleGeometry(1.6, 24), basic('#ffb860', { transparent: true, opacity: 0.22, depthWrite: false }), g, [x + 1.85, 0.16, -1.9], [-Math.PI / 2, 0, 0]); }
    put(g, 'car', [-7, 0, 2.6], Math.PI / 2, '', 1); put(g, 'car', [7.5, 0, 2.6], -Math.PI / 2, '', 1);
    put(g, 'tree', [-3.5, 0.15, -2.6], 0, '', 0.9); put(g, 'trash', [3.6, 0.15, -2.4]); put(g, 'trash', [4.1, 0.15, -2.5]);
    const sky = basic('#141c40', { side: THREE.BackSide }); mesh(sph(40, 16, 10), sky, g);
    for (let i = 0; i < 40; i++) { const r = rng(i + 3); mesh(sph(0.06, 6, 4), glow('#ffffff'), g, [(r() - 0.5) * 60, 14 + r() * 10, -30 + (r() - 0.5) * 10]); }
    const extras = [[-4, -2.9], [-2.6, -3.4], [3.0, -3.0], [5.2, -3.5], [-8, -3.2]];
    return { outdoor: true, room: { w: 26, d: 14, h: 12 }, sky: [sky], slots: { far_left: [-2.2, -1.4], left: [-0.8, -1.2], center: [0, -1.1], right: [0.8, -1.2], far_right: [2.2, -1.4] },
      extras, extrasStand: true, mood: 'night' };
  },
  // marché couvert le soir : charpente métal verte, guirlandes d'ampoules, étals (fruits, fromages, crêpes),
  // tables à nappe à carreaux, chaises dépareillées ; beaucoup de monde.
  market_toi(g) {
    const w = 16, d = 12, h = 6;
    mesh(new THREE.PlaneGeometry(w, d), M(floorTex(w, d, { c1: '#8a8478', c2: '#7e786c', tile: 0.8, seed: 61, pools: [{ x: w / 2, z: d / 2, r: 4, col: 'rgba(255,200,120,A)', a: 0.3 }] })), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const night = basic('#1a2048', { side: THREE.BackSide }); mesh(sph(30, 16, 10), night, g);
    const brick = canvasTex(1024, 384, (c, W, H) => { c.fillStyle = '#9a5a40'; c.fillRect(0, 0, W, H); const r = rng(63);
      for (let y = 0; y < 24; y++) for (let x = 0; x < 32; x++) { c.fillStyle = sh('#b06a48', 0.85 + r() * 0.3); c.fillRect(x * 32 + (y % 2) * 16, y * 16, 30, 14); }
      for (let i = 0; i < 6; i++) { const x = 60 + i * 165; c.fillStyle = '#1e2a58'; c.beginPath(); c.moveTo(x, H * 0.75); c.lineTo(x, H * 0.3); c.arc(x + 50, H * 0.3, 50, Math.PI, 0); c.lineTo(x + 100, H * 0.75); c.fill();
        c.strokeStyle = '#2e6a4a'; c.lineWidth = 8; c.stroke(); c.beginPath(); c.moveTo(x + 50, H * 0.2); c.lineTo(x + 50, H * 0.75); c.moveTo(x, H * 0.5); c.lineTo(x + 100, H * 0.5); c.stroke(); } });
    mesh(new THREE.PlaneGeometry(w, h), M(brick), g, [0, h / 2, -5.6]);
    for (const sx of [-1, 1]) mesh(new THREE.PlaneGeometry(d, h), M(brick), g, [sx * w / 2, h / 2, 0], [0, -sx * Math.PI / 2, 0]);
    for (let i = -3; i <= 3; i++) for (const z of [-5, 5]) mesh(box(0.18, h, 0.18), toon('#2e6a4a'), g, [i * 2.4, h / 2, z]);
    for (let i = -3; i <= 3; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(5, 0.08, 6, 24, Math.PI), toon('#2e6a4a')); a.position.set(i * 2.4, h - 0.2, 0); a.rotation.y = Math.PI / 2; a.scale.set(1, 0.35, 1); g.add(a); }
    mesh(new THREE.PlaneGeometry(w, d), basic('#2a3050', { side: THREE.DoubleSide, transparent: true, opacity: 0.6 }), g, [0, h + 1.5, 0], [Math.PI / 2, 0, 0]);
    // guirlandes d'ampoules
    for (const z of [-3, 0, 3]) for (let i = 0; i < 24; i++) { const x = -8 + i * 0.7; mesh(sph(0.07, 8, 6), glow(i % 3 ? '#ffd890' : '#ffb060'), g, [x, 4.2 - 0.35 * Math.sin(Math.PI * (i % 6) / 6), z]); }
    const warm = new THREE.PointLight('#ffb870', 2.4, 16, 1.2); warm.position.set(0, 3.6, 0); g.add(warm);
    // étals au fond
    const STALL = [['FRUITS', '#e8402a', ['#e8402a', '#f2b230', '#4aa84a', '#e8702a']], ['FROMAGES', '#2a6ad8', ['#f2d890', '#e8c870', '#f4e8b0']], ['CRÊPES', '#e8a030', ['#e8c070', '#d8a050']], ['VOLAILLE', '#4a8a4a', ['#e8b890', '#d8a070']]];
    STALL.forEach(([name, col, goods], i) => { const x = -6 + i * 4;
      mesh(box(3.2, 0.9, 1.0, 0.03), toon('#ffffff', { map: wood('#a8754a', 70 + i), cache: false }), g, [x, 0.45, -4.2]);
      const aw = canvasTex(256, 64, (c, W, H) => { for (let k = 0; k < 12; k++) { c.fillStyle = k % 2 ? col : '#f4f0e8'; c.fillRect(k * W / 12, 0, W / 12, H); } });
      mesh(box(3.4, 0.05, 1.3), toon('#ffffff', { map: aw, cache: false }), g, [x, 2.3, -4.0], [0.25, 0, 0]);
      textPanel(g, name, 2.0, 0.4, { bg: '#2a2a2a', fg: '#ffe8a0', pos: [x, 2.75, -4.62], size: 0.75 });
      for (let k = 0; k < 14; k++) { const r = rng(i * 30 + k); mesh(sph(0.09 + r() * 0.04, 10, 8), toon(goods[k % goods.length]), g, [x - 1.4 + r() * 2.8, 0.98, -4.5 + r() * 0.6]); }
    });
    // tables à nappe à carreaux + chaises dépareillées
    const nappe = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#f8f4ec'; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(220,50,50,0.85)'; for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if ((x + y) % 2) c.fillRect(x * 32, y * 32, 32, 32); });
    const CH = ['#e8823a', '#3a7ad8', '#f2b230', '#4aa86a', '#d8433a'];
    [[-2.6, 0.2], [2.4, -0.4], [0, -1.9]].forEach(([x, z], i) => { mesh(box(1.6, 0.04, 1.0, 0.01), toon('#ffffff', { map: nappe, cache: false }), g, [x, 0.75, z]); mesh(box(1.5, 0.3, 0.9), toon('#d8d0c0'), g, [x, 0.6, z]);
      for (const s of [-1, 1]) mesh(cyl(0.03, 0.03, 0.74, 6), toon('#3a3a44'), g, [x + s * 0.65, 0.37, z]); for (let k = 0; k < 4; k++) chairPlastic(g, x - 0.55 + (k % 2) * 1.1, z + (k < 2 ? -0.75 : 0.75), k < 2 ? 0 : Math.PI, CH[(i + k) % 5]); });
    const extras = []; for (let i = 0; i < 14; i++) { const r = rng(i + 90); extras.push([-7 + r() * 14, -3.3 + r() * 1.0]); }
    return { room: { w, d, h }, sky: [night], slots: { far_left: [-2.2, 1.2], left: [-0.9, 1.3], center: [0, 1.4], right: [0.9, 1.3], far_right: [2.2, 1.2] },
      extras, extrasStand: true, interior: true, mood: 'warm' };
  },
  // cuisine de maison chaleureuse le soir : carrelage, placards, frigo couvert de magnets/dessins, table ronde,
  // suspension chaude, fenêtre nuit, plantes.
  home_kitchen_toi(g) {
    const w = 7, d = 6, h = 2.7;
    const fl = floorTex(w, d, { c1: '#d8c8a8', c2: '#c8b898', tile: 0.4, seed: 71, pools: [{ x: w / 2, z: d / 2, r: 1.8, col: 'rgba(255,210,140,A)', a: 0.35 }] });
    mesh(new THREE.PlaneGeometry(w, d), M(fl), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, d), toon('#f4ece0'), g, [0, h, 0], [Math.PI / 2, 0, 0]);
    const wl = wallTex(w, h, { top: '#f2dcb8', dado: '#e8c898', dadoH: 0.9, seed: 72, cracks: 0, damp: 0, dark: 0.15, lights: [{ x: w / 2, y: 1.8, r: 2, col: 'rgba(255,210,150,A)', a: 0.3 }] });
    const ws = wallTex(d, h, { top: '#f0d8b0', dado: '#e4c494', dadoH: 0.9, seed: 73, cracks: 0, damp: 0, dark: 0.15 });
    mesh(new THREE.PlaneGeometry(w, h), M(wl), g, [0, h / 2, -d / 2]); mesh(new THREE.PlaneGeometry(w, h), M(wl), g, [0, h / 2, d / 2], [0, Math.PI, 0]);
    mesh(new THREE.PlaneGeometry(d, h), M(ws), g, [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(d, h), M(ws), g, [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    const z0 = -d / 2;
    // plan de travail + placards hauts + crédence carrelée
    const cred = canvasTex(512, 128, (c, W, H) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 16; x++) { c.fillStyle = (x + y) % 2 ? '#e8f0f4' : '#bcd8e4'; c.fillRect(x * 32, y * 32, 31, 31); } });
    mesh(new THREE.PlaneGeometry(4.6, 0.6), M(cred), g, [-0.6, 1.2, z0 + 0.01]);
    mesh(box(4.6, 0.88, 0.62, 0.02), toon('#ffffff', { map: wood('#c8956a', 74), cache: false }), g, [-0.6, 0.44, z0 + 0.32]); mesh(box(4.7, 0.05, 0.66), toon('#e8e4dc'), g, [-0.6, 0.9, z0 + 0.33]);
    for (let i = 0; i < 6; i++) { mesh(box(0.72, 0.7, 0.35, 0.02), toon('#ffffff', { map: wood('#d8a878', 75 + i), cache: false }), g, [-2.5 + i * 0.76, 1.95, z0 + 0.18]); mesh(box(0.04, 0.12, 0.02), toon('#3a3a3a'), g, [-2.25 + i * 0.76, 1.75, z0 + 0.37]); }
    put(g, 'frying_pan', [-1.2, 0.93, z0 + 0.3]); put(g, 'bowl', [0.2, 0.93, z0 + 0.3]); put(g, 'bread_basket', [0.9, 0.93, z0 + 0.3]);
    // frigo avec dessins + fenêtre nuit
    put(g, 'fridge', [2.6, 0, z0 + 0.4]);
    for (let i = 0; i < 5; i++) { const r = rng(i + 5); poster(g, [2.35 + (i % 2) * 0.35, 1.2 + Math.floor(i / 2) * 0.32, z0 + 0.78], [0, 0, (r() - 0.5) * 0.3], 0.24, 0.3, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.strokeStyle = ['#e8402a', '#3a7ad8', '#4aa84a'][i % 3]; c.lineWidth = 6; c.beginPath(); c.arc(W / 2, H / 2, W * 0.25, 0, 7); c.stroke(); c.beginPath(); c.moveTo(W * 0.2, H * 0.85); c.lineTo(W * 0.8, H * 0.85); c.stroke(); }); }
    mesh(new THREE.PlaneGeometry(1.3, 1.0), basic('#1a2450'), g, [-w / 2 + 0.01, 1.6, -0.8], [0, Math.PI / 2, 0]);
    for (const [a, b] of [[0, 0.52], [0, -0.52]]) mesh(box(0.06, 0.06, 1.35), toon('#f4f4f0'), g, [-w / 2 + 0.03, 1.6 + b, -0.8]);
    for (const dz of [-0.65, 0, 0.65]) mesh(box(0.06, 1.05, 0.06), toon('#f4f4f0'), g, [-w / 2 + 0.03, 1.6, -0.8 + dz]);
    put(g, 'plant', [-w / 2 + 0.25, 1.05, -0.4], 0, '', 0.7);
    // table ronde + suspension
    mesh(cyl(0.7, 0.7, 0.05, 32), toon('#ffffff', { map: wood('#b8855a', 77), cache: false }), g, [0.2, 0.75, -0.9]); mesh(cyl(0.06, 0.12, 0.74, 10), toon('#6a4a30'), g, [0.2, 0.37, -0.9]);
    put(g, 'cup', [0.4, 0.78, -1.0]); put(g, 'plate_eggs', [-0.1, 0.78, -0.8]);
    mesh(cyl(0.01, 0.01, 0.5, 4), toon('#2a2a2a'), g, [0.2, h - 0.25, -0.9]); mesh(new THREE.ConeGeometry(0.28, 0.22, 20, 1, true), toon('#e8b030', { side: THREE.DoubleSide }), g, [0.2, h - 0.58, -0.9]); mesh(sph(0.09, 10, 8), glow('#fff0c0'), g, [0.2, h - 0.66, -0.9]);
    const l = new THREE.PointLight('#ffc880', 2.0, 7, 1.4); l.position.set(0.2, h - 1.0, -0.3); g.add(l);
    return { room: { w, d, h }, sky: [], slots: { far_left: [-1.6, 0.6], left: [-0.6, 0.9], center: [0.2, 0.0], right: [0.9, 1.0], far_right: [1.8, 0.8] }, surfaceY: 0.78, interior: true, mood: 'warm' };
  },
  // couloir du collège : casiers colorés des deux côtés, affiches, panneau d'affichage, portes de classes vitrées,
  // fenêtres au fond, néons ; figurants debout qui discutent devant les casiers.
  hallway_toi(g) {
    const w = 5, d = 16, h = 3.0;
    room(g, w, d, h, { top: '#f2ead8', dado: '#e8a848', dadoH: 1.0, seed: 81,
      floor: floorTex(w, d, { c1: '#d8d4cc', c2: '#c4c0b8', tile: 0.5, seed: 82, pools: [{ x: w / 2, z: 2, r: 2.5, col: 'rgba(255,240,210,A)', a: 0.35 }] }) });
    for (const sx of [-1, 1]) {   // casiers sur les murs latéraux (tournés vers le couloir)
      const grp = new THREE.Group(); grp.position.set(sx * (w / 2 - 0.25), 0, 0); grp.rotation.y = -sx * Math.PI / 2; g.add(grp);
      lockers(grp, -6, 0, 10, 85 + sx);
      lockers(grp, 2.4, 0, 8, 87 + sx, ['#8a5ad8', '#3ab0b8', '#e8502a']);
      // porte de classe vitrée entre deux rangées
      mesh(box(1.0, 2.2, 0.08), toon('#c8955a'), grp, [-0.6 + 0.6, 1.1, -0.02]); mesh(new THREE.PlaneGeometry(0.5, 0.6), basic('#bfe4ff'), grp, [0, 1.55, 0.03]);
      textPanel(grp, sx < 0 ? 'SALLE 12' : 'SALLE 14', 0.6, 0.18, { bg: '#2a3a6a', fg: '#fff', pos: [0, 2.35, 0.05], size: 0.6 });
    }
    // fond : grande fenêtre lumineuse + panneau d'affichage
    mesh(new THREE.PlaneGeometry(3.6, 1.6), basic('#cfeaff'), g, [0, 1.8, -d / 2 + 0.02]);
    for (const dx of [-1.2, 0, 1.2]) mesh(box(0.06, 1.65, 0.05), toon('#f4f4f0'), g, [dx, 1.8, -d / 2 + 0.05]);
    poster(g, [-2.49, 1.5, -6.6], [0, Math.PI / 2, 0], 0.9, 0.6, (c, W, H) => { c.fillStyle = '#c89a62'; c.fillRect(0, 0, W, H); const r = rng(5); for (let i = 0; i < 6; i++) { c.fillStyle = ['#fff', '#fff6a0', '#d0f0ff', '#ffd0e0'][i % 4]; c.fillRect(10 + (i % 3) * W / 3, 10 + Math.floor(i / 3) * H / 2, W / 3 - 20, H / 2 - 20); } });
    for (let z = -6; z <= 6; z += 3) mesh(box(1.2, 0.05, 0.3), glow('#fffdf0'), g, [0, h - 0.04, z]);
    const l = new THREE.PointLight('#fff4e0', 1.2, 10, 1.3); l.position.set(0, 2.6, 0); g.add(l);
    const extras = [[-1.6, -4.5], [-1.1, -5.6], [1.5, -3.6], [1.2, -6.2], [-1.7, -1.8], [1.7, -0.8], [0.2, -6.8]];
    return { room: { w, d, h }, sky: [], slots: { far_left: [-1.5, 1.6], left: [-0.7, 2.0], center: [0, 2.2], right: [0.7, 2.0], far_right: [1.5, 1.6] },
      extras, extrasStand: true, interior: true, mood: 'class_day' };
  },
  // cour de récré : bitume avec marelle et terrain dessiné, grand platane, bancs, préau, façade du collège à fenêtres,
  // grillage, paniers ; plein soleil ; beaucoup d'élèves debout.
  schoolyard_toi(g) {
    const yard = canvasTex(1600, 1200, (c, W, H) => { c.fillStyle = '#8a8c94'; c.fillRect(0, 0, W, H); const r = rng(91);
      for (let i = 0; i < 3000; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '60,60,70' : '170,170,180'},0.25)`; c.fillRect(r() * W, r() * H, 3, 3); }
      c.strokeStyle = '#f4f0e0'; c.lineWidth = 8; c.strokeRect(W * 0.55, H * 0.15, W * 0.4, H * 0.45); c.beginPath(); c.moveTo(W * 0.75, H * 0.15); c.lineTo(W * 0.75, H * 0.6); c.stroke();
      const hop = [[0, 0], [0, 1], [-0.5, 2], [0.5, 2], [0, 3], [-0.5, 4], [0.5, 4], [0, 5]]; c.strokeStyle = '#f2d84a'; c.lineWidth = 7;
      for (const [a, b] of hop) c.strokeRect(W * 0.22 + a * 70, H * 0.85 - b * 70, 70, 70);
      c.fillStyle = '#f2d84a'; c.font = 'bold 44px sans-serif'; c.fillText('CIEL', W * 0.22 - 30, H * 0.85 - 6 * 70 + 40); });
    mesh(new THREE.PlaneGeometry(26, 20), M(yard), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    // façade du collège au fond
    const fac = canvasTex(1600, 500, (c, W, H) => { c.fillStyle = '#e8c89a'; c.fillRect(0, 0, W, H); c.fillStyle = '#c8a070'; c.fillRect(0, H * 0.46, W, 10);
      for (let r2 = 0; r2 < 2; r2++) for (let i = 0; i < 12; i++) { const x = 30 + i * 132, y = 40 + r2 * H * 0.48; c.fillStyle = '#9ad0f0'; c.fillRect(x, y, 90, 120); c.strokeStyle = '#f4f4f0'; c.lineWidth = 8; c.strokeRect(x, y, 90, 120); c.beginPath(); c.moveTo(x + 45, y); c.lineTo(x + 45, y + 120); c.stroke(); } });
    mesh(box(26, 7, 1), toon('#ffffff', { map: fac, cache: false }), g, [0, 3.5, -9]);
    textPanel(g, 'COLLÈGE JEAN MOULIN', 5, 0.6, { bg: '#2a4a8a', fg: '#fff', pos: [0, 6.2, -8.45], size: 0.6 });
    // préau à gauche (toit sur poteaux)
    mesh(box(6, 0.2, 3.5), toon('#b84a3a'), g, [-8, 3.0, -6]); for (const x of [-10.8, -8, -5.2]) mesh(cyl(0.1, 0.1, 3, 8), toon('#f4f4f0'), g, [x, 1.5, -4.4]);
    // platane + banc circulaire, bancs, panier, grillage
    put(g, 'tree', [3.5, 0, -4.5], 0, '', 2.2); mesh(cyl(1.2, 1.2, 0.45, 24, true), toon('#a8754a'), g, [3.5, 0.22, -4.5]);
    for (const [x, z, ry] of [[-3.5, -5, 0], [-1, -6.5, 0], [7, -3, -1.2]]) { mesh(box(1.8, 0.06, 0.4), toon('#3a8a5a'), g, [x, 0.45, z], [0, ry, 0]); for (const s of [-0.75, 0.75]) mesh(box(0.06, 0.45, 0.35), toon('#3a3a44'), g, [x + s * Math.cos(ry), 0.22, z - s * Math.sin(ry)], [0, ry, 0]); }
    mesh(cyl(0.08, 0.08, 3, 8), toon('#4a4a52'), g, [9, 1.5, -6]); mesh(box(1.2, 0.8, 0.06), toon('#ffffff'), g, [9, 3.1, -5.9]); mesh(new THREE.TorusGeometry(0.22, 0.025, 8, 20), toon('#e8502a'), g, [9, 2.8, -5.6], [Math.PI / 2, 0, 0]);
    const fence = canvasTex(256, 128, (c, W, H) => { c.strokeStyle = '#3a5a3a'; c.lineWidth = 3; for (let i = -H; i < W; i += 16) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + H, H); c.moveTo(i + H, 0); c.lineTo(i, H); c.stroke(); } }, [8, 1]);
    for (const sx of [-1, 1]) mesh(new THREE.PlaneGeometry(20, 2.2), basic('#ffffff', { map: fence, transparent: true, side: THREE.DoubleSide }), g, [sx * 12.5, 1.1, 0], [0, Math.PI / 2, 0]);
    put(g, 'ball', [6.5, 0, -2]); put(g, 'backpack', [-3.2, 0, -4.6]); put(g, 'backpack', [-2.7, 0, -4.7], 1);
    const sky = basic('#8fd0ff', { side: THREE.BackSide }); mesh(sph(40, 16, 10), sky, g);
    const extras = []; for (let i = 0; i < 14; i++) { const r = rng(i + 140); extras.push([-8 + r() * 16, -2.5 - r() * 4]); }
    return { outdoor: true, room: { w: 24, d: 18, h: 10 }, sky: [sky], slots: { far_left: [-2.2, 0.6], left: [-0.9, 0.9], center: [0, 1.0], right: [0.9, 0.9], far_right: [2.2, 0.6] },
      extras, extrasStand: true, mood: 'class_day' };
  },
  // cantine : longues tables avec plateaux, chaises colorées, comptoir self avec bacs, menu au mur, grandes baies ;
  // figurants assis qui mangent.
  cafeteria_toi(g) {
    const w = 14, d = 11, h = 3.4;
    room(g, w, d, h, { top: '#f4ead4', dado: '#5ab0a0', dadoH: 1.1, seed: 101,
      floor: floorTex(w, d, { c1: '#e0d4c0', c2: '#c8bca8', tile: 0.5, seed: 102, pools: [{ x: 3, z: 4, r: 3, col: 'rgba(255,236,200,A)', a: 0.35 }] }) });
    for (let i = 0; i < 5; i++) { mesh(new THREE.PlaneGeometry(1.8, 1.7), basic('#cfeaff'), g, [-w / 2 + 0.02, 1.8, -4 + i * 2], [0, Math.PI / 2, 0]); mesh(box(0.06, 1.75, 0.06), toon('#f4f4f0'), g, [-w / 2 + 0.05, 1.8, -4 + i * 2]); }
    // comptoir self au fond
    mesh(box(7, 0.95, 0.8, 0.03), toon('#c8ccd4'), g, [1.5, 0.48, -4.9]); mesh(box(7.2, 0.05, 0.4), toon('#9aa0a8'), g, [1.5, 0.98, -4.4]);
    const FOOD = ['#e8c070', '#4aa84a', '#e8402a', '#f2e8c8', '#c87a3a'];
    for (let i = 0; i < 6; i++) { mesh(box(0.9, 0.08, 0.5), toon('#e8eaee'), g, [-1.2 + i * 1.05, 0.99, -4.9]); mesh(box(0.8, 0.05, 0.42), toon(FOOD[i % 5]), g, [-1.2 + i * 1.05, 1.02, -4.9]); }
    mesh(box(7, 0.04, 0.5), basic('#e8f4ff', { transparent: true, opacity: 0.45 }), g, [1.5, 1.45, -4.6], [0.4, 0, 0]);
    textPanel(g, 'MENU DU JOUR', 2.2, 0.35, { bg: '#2a3a2a', fg: '#ffe8a0', pos: [1.5, 2.55, -d / 2 + 0.03], size: 0.7 });
    poster(g, [1.5, 2.0, -d / 2 + 0.03], [0, 0, 0], 2.2, 0.7, (c, W, H) => { c.fillStyle = '#2a3a2a'; c.fillRect(0, 0, W, H); c.fillStyle = '#f4f0e0'; c.font = `${H * 0.2}px Caveat, cursive`; ['Carottes râpées', 'Frites / poisson pané', 'Yaourt ou fruit'].forEach((t, i) => c.fillText(t, 20, H * (0.3 + i * 0.28))); });
    // longues tables + plateaux + chaises
    const CH = ['#e8823a', '#3a7ad8', '#f2b230', '#4aa86a', '#d8433a'];
    const extras = [];
    [[-3.6, -1.6], [-3.6, 1.2], [2.6, -1.6], [2.6, 1.2]].forEach(([x, z], ti) => {
      mesh(box(3.6, 0.05, 0.9, 0.01), toon('#f2ece0'), g, [x, 0.74, z]); for (const s of [-1, 1]) mesh(box(0.06, 0.72, 0.7), toon('#8a8f9a'), g, [x + s * 1.6, 0.36, z]);
      for (let k = 0; k < 4; k++) { const cx = x - 1.35 + k * 0.9;
        for (const sz of [-1, 1]) { chairPlastic(g, cx, z + sz * 0.68, sz < 0 ? 0 : Math.PI, CH[(ti + k + (sz > 0)) % 5]);
          mesh(box(0.42, 0.02, 0.3), toon(['#e8a030', '#3a7ad8', '#e85a7a'][(k + ti) % 3]), g, [cx, 0.775, z + sz * 0.22]);
          mesh(cyl(0.1, 0.09, 0.02, 16), toon('#ffffff'), g, [cx, 0.795, z + sz * 0.22]); mesh(cyl(0.07, 0.07, 0.015, 12), toon(FOOD[(k * 2 + ti) % 5]), g, [cx, 0.81, z + sz * 0.22]); }
        if (ti < 2 || k < 2) extras.push([cx, z - 0.68]); }
    });
    const l = new THREE.PointLight('#fff4e0', 1.3, 14, 1.2); l.position.set(0, 3, 0); g.add(l);
    return { room: { w, d, h }, sky: [], slots: { far_left: [-1.9, 2.6], left: [-0.8, 2.8], center: [-0.2, 2.9], right: [0.6, 2.8], far_right: [1.8, 2.6] },
      extras: extras.slice(0, 14), surfaceY: 0.78, interior: true, mood: 'class_day' };
  },
  // chambre d'ado : lit avec couette, bureau avec ordi, posters, guirlande lumineuse, étagère, fenêtre de nuit, linge
  // par terre ; lampe de bureau chaude.
  teen_bedroom_toi(g) {
    const w = 5.5, d = 5, h = 2.6;
    room(g, w, d, h, { top: '#9ac4f0', dado: '#f2c25a', dadoH: 0.9, seed: 111, ceil: '#f4f4fa',
      floor: floorTex(w, d, { c1: '#c8955a', c2: '#b8854a', tile: 0.3, seed: 112, pools: [{ x: 1.2, z: 1.5, r: 1.5, col: 'rgba(255,200,130,A)', a: 0.35 }] }) });
    const z0 = -d / 2;
    // lit à droite
    mesh(box(1.1, 0.35, 2.0, 0.04), toon('#ffffff', { map: wood('#a8754a', 113), cache: false }), g, [1.9, 0.18, -1.3]);
    mesh(box(1.05, 0.18, 1.95, 0.08), toon('#f4f4f8'), g, [1.9, 0.44, -1.3]);
    mesh(box(1.08, 0.12, 1.3, 0.06), toon('#e8502a'), g, [1.9, 0.56, -0.95]); mesh(box(0.7, 0.14, 0.35, 0.07), toon('#ffffff'), g, [1.9, 0.6, -2.0]);
    mesh(box(1.1, 0.9, 0.06), toon('#ffffff', { map: wood('#a8754a', 114), cache: false }), g, [1.9, 0.45, z0 + 0.05]);
    // bureau à gauche avec ordi + lampe
    mesh(box(1.4, 0.05, 0.65, 0.01), toon('#ffffff', { map: wood('#e8d0a8', 115), cache: false }), g, [-1.6, 0.74, z0 + 0.4]);
    for (const s of [-1, 1]) mesh(box(0.05, 0.72, 0.6), toon('#f4f4f4'), g, [-1.6 + s * 0.66, 0.36, z0 + 0.4]);
    put(g, 'laptop', [-1.6, 0.77, z0 + 0.4]); put(g, 'cup', [-1.1, 0.77, z0 + 0.5]); put(g, 'headphones', [-2.1, 0.77, z0 + 0.45]);
    mesh(cyl(0.02, 0.02, 0.4, 6), toon('#2a2a2a'), g, [-2.15, 0.96, z0 + 0.25]); mesh(new THREE.ConeGeometry(0.12, 0.14, 14, 1, true), toon('#f2c230', { side: THREE.DoubleSide }), g, [-2.1, 1.15, z0 + 0.3], [0.5, 0, 0]);
    const dl = new THREE.PointLight('#ffc070', 1.6, 4, 1.5); dl.position.set(-2.0, 1.05, z0 + 0.45); g.add(dl);
    chairPlastic(g, -1.6, z0 + 0.95, Math.PI, '#2a2a3a');
    // posters + guirlande + étagère + fenêtre
    const PCOL = [['#e8402a', '#f2d84a'], ['#2a2a6a', '#8ad0ff'], ['#4aa84a', '#f4f4f0'], ['#8a5ad8', '#ffd0e0']];
    PCOL.forEach(([a, b], i) => poster(g, [-2.2 + i * 0.75, 1.75, z0 + 0.02], [0, 0, (i % 2 ? 0.04 : -0.03)], 0.55, 0.75, (c, W, H) => { c.fillStyle = a; c.fillRect(0, 0, W, H); c.fillStyle = b; c.beginPath(); c.arc(W / 2, H * 0.42, W * 0.28, 0, 7); c.fill(); c.fillRect(W * 0.15, H * 0.78, W * 0.7, H * 0.08); }));
    for (let i = 0; i < 22; i++) { const x = -2.6 + i * 0.25; mesh(sph(0.035, 8, 6), glow(['#ffd890', '#ff9ad0', '#9ad8ff'][i % 3]), g, [x, 2.35 - 0.12 * Math.sin(Math.PI * (i % 7) / 7), z0 + 0.06]); }
    shelf(g, w / 2 - 0.2, 0.9, -Math.PI / 2, 116, { w: 1.0, h: 1.4, levels: 3 });
    mesh(new THREE.PlaneGeometry(1.2, 1.0), basic('#1a2450'), g, [-w / 2 + 0.01, 1.55, 0.2], [0, Math.PI / 2, 0]);
    for (let i = 0; i < 6; i++) { const r = rng(i + 7); mesh(sph(0.015, 6, 4), glow('#ffffff'), g, [-w / 2 + 0.02, 1.2 + r() * 0.7, -0.3 + r() * 1.0]); }
    for (const dz of [-0.6, 0, 0.6]) mesh(box(0.05, 1.05, 0.05), toon('#f4f4f0'), g, [-w / 2 + 0.03, 1.55, 0.2 + dz]);
    // tapis + linge par terre
    mesh(new THREE.CircleGeometry(0.9, 28), toon('#e8a0c0', { ov: false }), g, [0, 0.01, 0.2], [-Math.PI / 2, 0, 0]);
    mesh(box(0.4, 0.06, 0.3, 0.03), toon('#3a7ad8'), g, [0.9, 0.03, 0.6], [0, 0.6, 0]); put(g, 'backpack', [-0.4, 0, -1.6], 0.5);
    return { room: { w, d, h }, sky: [], bed: [1.9, 0.52, -1.3], bedZ: 0, slots: { far_left: [-1.6, 0.9], left: [-0.7, 0.9], center: [0, 0.7], right: [0.7, 0.9], far_right: [1.4, 1.0] }, interior: true, mood: 'warm' };
  },
  // plateau télé (pour les finales) : estrade, grand écran LED bleu, projecteurs, gradins de public, logo, sol brillant.
  tv_studio_toi(g) {
    const w = 18, d = 14, h = 7;
    mesh(new THREE.PlaneGeometry(w, d), toon('#1a1e3a'), g, [0, 0, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.CircleGeometry(3.2, 48), toon('#2a3a8a'), g, [0, 0.21, -0.6], [-Math.PI / 2, 0, 0]); mesh(cyl(3.2, 3.3, 0.2, 48), toon('#e8e8f4'), g, [0, 0.1, -0.6]);
    mesh(new THREE.TorusGeometry(3.15, 0.04, 8, 64), glow('#8ad0ff'), g, [0, 0.22, -0.6], [Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(w, h), basic('#121838'), g, [0, h / 2, -d / 2]);
    for (const sx of [-1, 1]) mesh(new THREE.PlaneGeometry(d, h), basic('#121838'), g, [sx * w / 2, h / 2, 0], [0, -sx * Math.PI / 2, 0]);
    for (let i = 0; i < 14; i++) mesh(new THREE.PlaneGeometry(0.08, h * 0.8), glow(i % 2 ? '#3a6aff' : '#8ad0ff'), g, [-8.5 + i * 1.3, h * 0.45, -d / 2 + 0.02]);
    mesh(new THREE.PlaneGeometry(w, 0.1), glow('#8ad0ff'), g, [0, 0.4, -d / 2 + 0.03]);
    // écran géant + logo
    const scr = canvasTex(1024, 512, (c, W, H) => { const gr = c.createRadialGradient(W / 2, H / 2, 20, W / 2, H / 2, W * 0.6); gr.addColorStop(0, '#5ab8ff'); gr.addColorStop(1, '#2a3ac8'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
      c.fillStyle = '#fff'; c.font = 'bold 120px sans-serif'; c.textAlign = 'center'; c.fillText('LE GRAND', W / 2, H * 0.45); c.fillStyle = '#ffd84a'; c.fillText('DÉFI', W / 2, H * 0.75); });
    mesh(box(6.4, 3.4, 0.2), toon('#1a1a2a'), g, [0, 2.6, -6.5]); mesh(new THREE.PlaneGeometry(6.1, 3.1), glow('#ffffff', { map: scr }), g, [0, 2.6, -6.38]);
    // pupitres des candidats
    for (const x of [-1.6, 1.6]) { mesh(box(1.0, 1.0, 0.6, 0.05), toon('#e8e8f4'), g, [x, 0.7, -1.6]); mesh(new THREE.PlaneGeometry(0.8, 0.3), glow(x < 0 ? '#e8402a' : '#3a7ad8'), g, [x, 0.8, -1.29]); }
    // projecteurs + faisceaux
    for (let i = 0; i < 6; i++) { const x = -7.5 + i * 3; mesh(cyl(0.25, 0.3, 0.5, 12), toon('#2a2a2a'), g, [x, h - 0.6, -2], [0.7, 0, 0]);
      const beam = new THREE.Mesh(new THREE.ConeGeometry(1.4, h - 0.6, 20, 1, true), basic(['#8ad0ff', '#ffd84a', '#ff8ad0'][i % 3], { transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide }));
      beam.position.set(x * 0.6, (h - 0.6) / 2, -1.2); beam.rotation.z = -x * 0.04; g.add(beam); }
    const key = new THREE.PointLight('#ffffff', 2.4, 14, 1.2); key.position.set(0, 4, 3); g.add(key);
    const blue = new THREE.PointLight('#5a8aff', 2.0, 12, 1.2); blue.position.set(0, 3, -5); g.add(blue);
    // gradins du public sur les côtés + public
    for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) mesh(box(3.5, 0.4, 0.9), toon('#2a2e4a'), g, [sx * (5.8 + k * 0.9), 0.2 + k * 0.4, -0.4]);
    const extras = [[-5.8, -0.6], [-6.7, -0.6], [-7.6, -0.6], [5.8, -0.6], [6.7, -0.6], [7.6, -0.6], [-4.8, 0.6], [4.8, 0.6]];
    return { room: { w, d, h }, sky: [], slots: { far_left: [-2.4, 0.4], left: [-1.6, -1.0], center: [0, -0.4], right: [1.6, -1.0], far_right: [2.4, 0.4] },
      extras, extrasStand: true, interior: true, mood: 'night' };
  },
};
export const SET_ALIASES_TOI = { classe_toi: 'classroom_toi', school_toi: 'classroom_toi', gymnase_toi: 'gym_toi', rue_nuit_toi: 'street_night_toi', marche_toi: 'market_toi', cuisine_toi: 'home_kitchen_toi', couloir_toi: 'hallway_toi', cour_toi: 'schoolyard_toi', cantine_toi: 'cafeteria_toi', chambre_toi: 'teen_bedroom_toi', plateau_tele_toi: 'tv_studio_toi', tv_toi: 'tv_studio_toi' };
